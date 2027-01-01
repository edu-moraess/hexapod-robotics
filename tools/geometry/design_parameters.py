#!/usr/bin/env python3
"""Validate released hexapod design parameters and adapt them to LegGeometry.

This module validates project input data; it does not infer dimensions, inspect
CAD solids, or establish mechanical/physical feasibility. All lengths are m
and all angles are rad in this schema.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import math
import re
from datetime import date
from pathlib import Path
from typing import Any

from cad_manifest import LEG_IDS
from hexapod_workspace import LegGeometry

SCHEMA_VERSION = "1.0"
JOINTS = ("yaw", "hip", "knee")


class DesignParametersError(ValueError):
    """Raised when design parameters are incomplete or inconsistent."""


def _obj(value: Any, label: str) -> dict:
    if not isinstance(value, dict):
        raise DesignParametersError(f"{label} must be an object.")
    return value


def _number(value: Any, label: str, *, positive: bool = False,
            non_negative: bool = False) -> float:
    if isinstance(value, bool) or not isinstance(value, (int, float)):
        raise DesignParametersError(f"{label} must be a finite numeric value.")
    result = float(value)
    if not math.isfinite(result):
        raise DesignParametersError(f"{label} must be finite.")
    if positive and result <= 0:
        raise DesignParametersError(f"{label} must be > 0.")
    if non_negative and result < 0:
        raise DesignParametersError(f"{label} must be >= 0.")
    return result


def _vector3(value: Any, label: str) -> tuple[float, float, float]:
    if not isinstance(value, list) or len(value) != 3:
        raise DesignParametersError(f"{label} must contain exactly three values.")
    return tuple(_number(v, f"{label}[{i}]") for i, v in enumerate(value))


def _date(value: Any, label: str) -> str:
    if not isinstance(value, str):
        raise DesignParametersError(f"{label} must be an ISO date (YYYY-MM-DD).")
    try:
        parsed = date.fromisoformat(value)
    except ValueError as exc:
        raise DesignParametersError(f"{label} must be an ISO date (YYYY-MM-DD).") from exc
    if parsed.isoformat() != value:
        raise DesignParametersError(f"{label} must use canonical YYYY-MM-DD format.")
    return value


def validate_design_parameters(data: dict, *, require_released: bool = True) -> dict:
    """Validate a complete design configuration and return a compact summary.

    A released configuration must have complete numeric parameters and source
    provenance. Drafts can be inspected with require_released=False, but missing
    values still produce validation errors: null is never treated as a value.
    """
    root = _obj(data, "design parameters")
    if root.get("schema_version") != SCHEMA_VERSION:
        raise DesignParametersError(f"schema_version must be {SCHEMA_VERSION!r}.")
    if root.get("status") not in {"draft", "reviewed", "released"}:
        raise DesignParametersError("status must be draft, reviewed, or released.")
    if require_released and root["status"] != "released":
        raise DesignParametersError("status must be 'released' for analysis use.")

    units = _obj(root.get("units"), "units")
    if units != {"length": "m", "angle": "rad", "mass": "kg"}:
        raise DesignParametersError("units must be exactly m, rad, and kg.")
    body = _obj(root.get("body"), "body")
    if body.get("reference_frame") != "body":
        raise DesignParametersError("body.reference_frame must be 'body'.")
    envelope = _obj(body.get("envelope_xyz_m"), "body.envelope_xyz_m")
    if set(envelope) != {"x", "y", "z"}:
        raise DesignParametersError("body envelope must define exactly x, y, and z.")
    for axis, value in envelope.items():
        _number(value, f"body.envelope_xyz_m.{axis}", positive=True)

    legs = _obj(root.get("legs"), "legs")
    if set(legs) != set(LEG_IDS):
        raise DesignParametersError("legs must contain exactly the six canonical leg IDs.")

    for leg_id in sorted(LEG_IDS):
        leg = _obj(legs[leg_id], f"legs.{leg_id}")
        attachment = _obj(leg.get("attachment"), f"legs.{leg_id}.attachment")
        for field in ("x_m", "y_m", "z_m", "azimuth_rad"):
            _number(attachment.get(field), f"legs.{leg_id}.attachment.{field}")
        chain = _obj(leg.get("chain"), f"legs.{leg_id}.chain")
        _number(chain.get("coxa_offset_m"), f"legs.{leg_id}.chain.coxa_offset_m",
                non_negative=True)
        _number(chain.get("femur_length_m"), f"legs.{leg_id}.chain.femur_length_m",
                positive=True)
        _number(chain.get("tibia_length_m"), f"legs.{leg_id}.chain.tibia_length_m",
                positive=True)
        limits = _obj(leg.get("joint_limits_rad"), f"legs.{leg_id}.joint_limits_rad")
        if set(limits) != set(JOINTS):
            raise DesignParametersError(f"legs.{leg_id}.joint_limits_rad must define yaw, hip, knee.")
        for joint in JOINTS:
            pair = limits[joint]
            if not isinstance(pair, list) or len(pair) != 2:
                raise DesignParametersError(f"legs.{leg_id}.{joint} limits must be [min, max].")
            lo = _number(pair[0], f"legs.{leg_id}.{joint}.min")
            hi = _number(pair[1], f"legs.{leg_id}.{joint}.max")
            if lo >= hi:
                raise DesignParametersError(f"legs.{leg_id}.{joint} limits require min < max.")
        _vector3(leg.get("foot_contact_offset_body_local_m"),
                 f"legs.{leg_id}.foot_contact_offset_body_local_m")

    provenance = _obj(root.get("provenance"), "provenance")
    for field in ("source_cad_file", "source_revision", "source_sha256",
                  "parameter_review_owner", "review_date"):
        value = provenance.get(field)
        if not isinstance(value, str) or not value.strip():
            raise DesignParametersError(f"provenance.{field} must be populated.")
    if not re.fullmatch(r"[0-9a-fA-F]{64}", provenance["source_sha256"]):
        raise DesignParametersError("provenance.source_sha256 must be a SHA-256 hex digest.")
    _date(provenance["review_date"], "provenance.review_date")
    unresolved = provenance.get("unresolved_items")
    if not isinstance(unresolved, list) or unresolved:
        raise DesignParametersError("released configuration must have an empty unresolved_items list.")

    return {
        "schema": "hexapod_design_parameters_validation/1.0",
        "valid": True,
        "status": root["status"],
        "design_id": str(root.get("design_id", "")),
        "revision": str(root.get("revision", "")),
        "leg_count": len(LEG_IDS),
        "joint_count": len(LEG_IDS) * len(JOINTS),
        "units": dict(units),
        "analysis_ready": True,
        "limitations": [
            "Validation checks completeness, numeric domains, joint intervals, and provenance only.",
            "The body envelope is a dimensioned bound, not a CAD solid.",
            "Foot-contact offsets are recorded but are not consumed by the current point-foot FK model.",
            "No CAD import, collision geometry, actuator, structural, contact, stability, or physical-feasibility analysis is performed.",
        ],
    }


def to_leg_geometry_configs(data: dict) -> dict[str, dict]:
    """Adapt validated parameters to the existing LegGeometry.from_dict schema."""
    validate_design_parameters(data, require_released=True)
    result = {}
    for leg_id in sorted(LEG_IDS):
        source = data["legs"][leg_id]
        a, chain, limits = source["attachment"], source["chain"], source["joint_limits_rad"]
        result[leg_id] = {
            "attachment": {
                "x": a["x_m"], "y": a["y_m"], "z": a["z_m"],
                "azimuth_rad": a["azimuth_rad"],
            },
            "leg": {
                "coxa_offset_m": chain["coxa_offset_m"],
                "femur_length_m": chain["femur_length_m"],
                "tibia_length_m": chain["tibia_length_m"],
                "joint_limits_rad": {joint: list(limits[joint]) for joint in JOINTS},
            },
        }
        LegGeometry.from_dict(result[leg_id])
    return result


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("parameters", type=Path)
    parser.add_argument("--geometry-out", type=Path)
    parser.add_argument("--report-out", type=Path)
    args = parser.parse_args()
    try:
        data = json.loads(args.parameters.read_text(encoding="utf-8"))
        report = validate_design_parameters(data, require_released=True)
        geometry = to_leg_geometry_configs(data)
    except (OSError, json.JSONDecodeError, DesignParametersError, ValueError, KeyError) as exc:
        parser.exit(2, f"INVALID: {exc}" + chr(10))
    rendered = json.dumps(report, indent=2, sort_keys=True) + chr(10)
    if args.report_out:
        args.report_out.parent.mkdir(parents=True, exist_ok=True)
        args.report_out.write_text(rendered, encoding="utf-8")
    if args.geometry_out:
        args.geometry_out.parent.mkdir(parents=True, exist_ok=True)
        args.geometry_out.write_text(json.dumps(geometry, indent=2, sort_keys=True) + chr(10),
                                     encoding="utf-8")
    print(f"VALID: {report['leg_count']} legs / {report['joint_count']} joints")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
