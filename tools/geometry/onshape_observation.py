#!/usr/bin/env python3
"""Fail-closed validator for normalized, read-only Onshape POC observations.

This module validates evidence shape and integrity only. It does not call the
Onshape API, infer CAD semantics, or establish mechanical feasibility.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import math
from datetime import datetime
from pathlib import Path
from typing import Any

SCHEMA = "hexapod_onshape_observation/0.1"
REPORT_SCHEMA = "hexapod_onshape_observation_validation/0.1"
HEX = set("0123456789abcdef")


class ObservationError(ValueError):
    """Malformed or unsafe observation evidence."""


def _object(value: Any, label: str) -> dict:
    if not isinstance(value, dict):
        raise ObservationError(f"{label} must be an object")
    return value


def _array(value: Any, label: str) -> list:
    if not isinstance(value, list):
        raise ObservationError(f"{label} must be an array")
    return value


def _string(value: Any, label: str) -> str:
    if not isinstance(value, str) or not value.strip():
        raise ObservationError(f"{label} must be a non-empty string")
    return value.strip()


def _sha(value: Any, label: str) -> str:
    raw = _string(value, label).lower()
    if len(raw) != 64 or any(char not in HEX for char in raw):
        raise ObservationError(f"{label} must be a 64-character SHA-256 hex digest")
    return raw


def _utc(value: Any, label: str) -> datetime:
    raw = _string(value, label)
    try:
        parsed = datetime.fromisoformat(raw.replace("Z", "+00:00"))
    except ValueError as exc:
        raise ObservationError(f"{label} must be RFC3339 date-time") from exc
    if parsed.tzinfo is None or parsed.utcoffset() is None:
        raise ObservationError(f"{label} must include a UTC offset")
    if parsed.utcoffset().total_seconds() != 0:
        raise ObservationError(f"{label} must be expressed in UTC (Z or +00:00)")
    return parsed


def _canonical(value: Any) -> bytes:
    try:
        return json.dumps(
            value, sort_keys=True, separators=(",", ":"),
            ensure_ascii=False, allow_nan=False,
        ).encode("utf-8")
    except (TypeError, ValueError) as exc:
        raise ObservationError(f"observation is not canonical finite JSON: {exc}") from exc


def _unique_ids(items: list, label: str, key: str) -> None:
    seen: set[str] = set()
    for index, item in enumerate(items):
        record = _object(item, f"{label}[{index}]")
        identifier = _string(record.get(key), f"{label}[{index}].{key}")
        if identifier in seen:
            raise ObservationError(f"{label} contains duplicate {key}: {identifier}")
        seen.add(identifier)


def _validate_transform(value: Any, label: str) -> None:
    transform = _object(value, label)
    matrix = _array(transform.get("matrix"), f"{label}.matrix")
    if len(matrix) != 4 or any(not isinstance(row, list) or len(row) != 4 for row in matrix):
        raise ObservationError(f"{label}.matrix must be a 4x4 array")
    numbers: list[list[float]] = []
    for r, row in enumerate(matrix):
        converted = []
        for c, item in enumerate(row):
            if isinstance(item, bool) or not isinstance(item, (int, float)) or not math.isfinite(item):
                raise ObservationError(f"{label}.matrix[{r}][{c}] must be finite numeric")
            converted.append(float(item))
        numbers.append(converted)
    if any(abs(numbers[3][i] - expected) > 1e-10
           for i, expected in enumerate((0.0, 0.0, 0.0, 1.0))):
        raise ObservationError(f"{label}.matrix must use homogeneous last row [0,0,0,1]")
    _string(transform.get("translation_unit"), f"{label}.translation_unit")
    _string(transform.get("rotation_unit"), f"{label}.rotation_unit")
    direction = _string(transform.get("direction"), f"{label}.direction")
    if direction not in {"child_to_parent", "parent_to_child"}:
        raise ObservationError(f"{label}.direction is unsupported")
    handedness = _string(transform.get("handedness"), f"{label}.handedness")
    if handedness != "right":
        raise ObservationError(f"{label}.handedness must be right for the normalized frame contract")
    _string(transform.get("rotation_representation"), f"{label}.rotation_representation")
    rotation = [row[:3] for row in numbers[:3]]
    for i in range(3):
        for j in range(3):
            dot = sum(rotation[i][k] * rotation[j][k] for k in range(3))
            expected = 1.0 if i == j else 0.0
            if abs(dot - expected) > 1e-10:
                raise ObservationError(f"{label}.matrix rotation block is not orthonormal")
    determinant = (
        rotation[0][0] * (rotation[1][1] * rotation[2][2] - rotation[1][2] * rotation[2][1])
        - rotation[0][1] * (rotation[1][0] * rotation[2][2] - rotation[1][2] * rotation[2][0])
        + rotation[0][2] * (rotation[1][0] * rotation[2][1] - rotation[1][1] * rotation[2][0])
    )
    if abs(determinant - 1.0) > 1e-10:
        raise ObservationError(f"{label}.matrix rotation block must be proper right-handed rotation")


def _validate_records(assembly: dict) -> None:
    instances = _array(assembly.get("instances"), "assembly.instances")
    mates = _array(assembly.get("mates"), "assembly.mates")
    connectors = _array(assembly.get("mate_connectors"), "assembly.mate_connectors")
    subassemblies = _array(assembly.get("subassemblies"), "assembly.subassemblies")
    dependencies = _array(assembly.get("dependencies"), "assembly.dependencies")
    _unique_ids(instances, "assembly.instances", "native_id")
    _unique_ids(mates, "assembly.mates", "native_id")
    _unique_ids(connectors, "assembly.mate_connectors", "native_id")

    for i, instance in enumerate(instances):
        label = f"assembly.instances[{i}]"
        for field in ("definition_id", "source_element_id", "source_reference"):
            _string(instance.get(field), f"{label}.{field}")
        path = _array(instance.get("occurrence_path"), f"{label}.occurrence_path")
        if not path or any(not isinstance(part, str) or not part.strip() for part in path):
            raise ObservationError(f"{label}.occurrence_path must contain non-empty strings")
        state = _object(instance.get("state"), f"{label}.state")
        allowed_states = {
            "suppression": {"suppressed", "unsuppressed", "unknown"},
            "visibility": {"visible", "hidden", "unknown"},
            "load": {"loaded", "unloaded", "unknown"},
        }
        for field, allowed in allowed_states.items():
            value = _string(state.get(field), f"{label}.state.{field}")
            if value not in allowed:
                raise ObservationError(f"{label}.state.{field} has unsupported value {value!r}")
        _object(instance.get("raw_transform"), f"{label}.raw_transform")
        _validate_transform(instance.get("normalized_transform"), f"{label}.normalized_transform")

    for i, connector in enumerate(connectors):
        label = f"assembly.mate_connectors[{i}]"
        _string(connector.get("instance_native_id"), f"{label}.instance_native_id")
        _validate_transform(connector.get("frame"), f"{label}.frame")

    connector_ids = {item["native_id"] for item in connectors}
    instance_ids = {item["native_id"] for item in instances}
    for i, connector in enumerate(connectors):
        if connector["instance_native_id"] not in instance_ids:
            raise ObservationError(
                f"assembly.mate_connectors[{i}] references an unknown instance"
            )
    for i, mate in enumerate(mates):
        label = f"assembly.mates[{i}]"
        _string(mate.get("mate_type"), f"{label}.mate_type")
        sides = _array(mate.get("connector_native_ids"), f"{label}.connector_native_ids")
        if len(sides) != 2 or any(not isinstance(item, str) or not item.strip() for item in sides):
            raise ObservationError(f"{label}.connector_native_ids must contain exactly two IDs")
        if any(item not in connector_ids for item in sides):
            raise ObservationError(f"{label} references an unknown mate connector")
        _string(mate.get("source_reference"), f"{label}.source_reference")
    for i, record in enumerate(subassemblies):
        _object(record, f"assembly.subassemblies[{i}]")
    for i, record in enumerate(dependencies):
        _object(record, f"assembly.dependencies[{i}]")


def _semantic_payload(observation: dict) -> dict:
    """Exclude volatile execution timestamps/audit while retaining CAD semantics."""
    source = observation["source"]
    assembly = observation["assembly"]
    geometry = observation["geometry"]
    return {
        "schema": observation["schema"],
        "source": source,
        "assembly": {
            key: sorted(value, key=lambda item: item.get("native_id", ""))
            if key in {"instances", "mates", "mate_connectors"}
            else value
            for key, value in assembly.items()
        },
        "geometry": geometry,
    }


def validate_observation(observation: dict) -> dict:
    root = _object(observation, "observation")
    if root.get("schema") != SCHEMA:
        raise ObservationError(f"schema must be {SCHEMA!r}")

    source = _object(root.get("source"), "source")
    for field in ("server", "document_id", "element_id", "api_version"):
        _string(source.get(field), f"source.{field}")
    ref_type = _string(source.get("immutable_reference_type"), "source.immutable_reference_type")
    if ref_type not in {"version", "microversion"}:
        raise ObservationError("source.immutable_reference_type must be version or microversion")
    _string(source.get("immutable_reference_id"), "source.immutable_reference_id")

    extraction = _object(root.get("extraction"), "extraction")
    for field in ("adapter", "adapter_commit"):
        _string(extraction.get(field), f"extraction.{field}")
    started = _utc(extraction.get("started_at_utc"), "extraction.started_at_utc")
    completed = _utc(extraction.get("completed_at_utc"), "extraction.completed_at_utc")
    if completed < started:
        raise ObservationError("extraction.completed_at_utc precedes start")
    count = extraction.get("request_count")
    if isinstance(count, bool) or not isinstance(count, int) or count < 0:
        raise ObservationError("extraction.request_count must be a non-negative integer")
    if extraction.get("all_requests_get") is not True:
        raise ObservationError("all_requests_get must be true")
    for field in ("warnings", "unsupported_capabilities"):
        _array(extraction.get(field), f"extraction.{field}")

    audit = _array(root.get("request_audit"), "request_audit")
    if len(audit) != count:
        raise ObservationError("request_audit length must equal extraction.request_count")
    response_hashes = []
    for i, request in enumerate(audit):
        label = f"request_audit[{i}]"
        request = _object(request, label)
        method = _string(request.get("method"), f"{label}.method")
        if method != "GET":
            raise ObservationError(f"{label}.method must be GET")
        _string(request.get("endpoint"), f"{label}.endpoint")
        status = request.get("http_status")
        if isinstance(status, bool) or not isinstance(status, int) or not 200 <= status < 300:
            raise ObservationError(f"{label}.http_status must be a successful 2xx status")
        size = request.get("response_bytes")
        if isinstance(size, bool) or not isinstance(size, int) or size < 0:
            raise ObservationError(f"{label}.response_bytes must be non-negative")
        response_hashes.append(_sha(request.get("response_sha256"), f"{label}.response_sha256"))

    assembly = _object(root.get("assembly"), "assembly")
    _validate_records(assembly)
    geometry = _object(root.get("geometry"), "geometry")
    _array(geometry.get("observations"), "geometry.observations")
    _array(geometry.get("limitations"), "geometry.limitations")

    integrity = _object(root.get("integrity"), "integrity")
    declared_hashes = [_sha(item, "integrity.raw_response_sha256[]")
                       for item in _array(integrity.get("raw_response_sha256"),
                                          "integrity.raw_response_sha256")]
    if sorted(response_hashes) != sorted(declared_hashes):
        raise ObservationError("raw response hashes do not match request audit")
    calculated = hashlib.sha256(_canonical(_semantic_payload(root))).hexdigest()
    declared = _sha(integrity.get("normalized_snapshot_sha256"),
                    "integrity.normalized_snapshot_sha256")
    if calculated != declared:
        raise ObservationError("normalized_snapshot_sha256 does not match semantic payload")

    return {
        "schema": REPORT_SCHEMA,
        "status": "PASS",
        "source_pinned": True,
        "read_only_request_audit": True,
        "request_count": count,
        "instance_count": len(assembly["instances"]),
        "mate_count": len(assembly["mates"]),
        "mate_connector_count": len(assembly["mate_connectors"]),
        "normalized_snapshot_sha256": calculated,
        "solver_invoked": False,
        "physical_feasibility_claimed": False,
        "claim_boundary": (
            "PASS validates the normalized observation contract and declared "
            "request/hash integrity only. It does not prove the API response "
            "truthfully represents CAD semantics or establish physical feasibility."
        ),
    }


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--input", required=True, type=Path)
    parser.add_argument("--output", type=Path)
    args = parser.parse_args()
    try:
        observation = json.loads(args.input.read_text(encoding="utf-8"))
        report = validate_observation(observation)
    except (OSError, json.JSONDecodeError, ObservationError) as exc:
        parser.exit(2, f"INVALID_INPUT: {exc}\n")
    rendered = json.dumps(report, indent=2, sort_keys=True, allow_nan=False) + "\n"
    if args.output:
        args.output.parent.mkdir(parents=True, exist_ok=True)
        args.output.write_text(rendered, encoding="utf-8")
    else:
        print(rendered, end="")
    return 0 if report["status"] == "PASS" else 3


if __name__ == "__main__":
    raise SystemExit(main())
