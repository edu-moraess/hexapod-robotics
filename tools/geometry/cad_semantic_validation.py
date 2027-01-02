#!/usr/bin/env python3
"""Fail-closed reconciliation of a reviewed CAD semantic inventory and manifest.

This gate compares an independently reviewed inventory exported from a CAD
assembly with the engineering manifest. It does NOT parse CAD solids. A PASS
means only that the declared inventory and manifest reconcile under the
declared extraction and review process.
"""
from __future__ import annotations

import argparse
import hashlib
import json
from datetime import date
from pathlib import Path
from typing import Any

from cad_manifest import ManifestError, validate_manifest
from cad_frame_transforms import evaluate_frame_transforms
from kinematic_joint_axes import evaluate_joint_axes

SCHEMA_VERSION = "1.0"
INVENTORY_SCHEMA = "cad_semantic_inventory/1.0"
ALLOWED_EXTRACTION_MODES = {"automated", "manual_reviewed"}


class SemanticValidationError(ValueError):
    """Malformed input or an unsafe evidence reference."""


def _obj(value: Any, label: str) -> dict:
    if not isinstance(value, dict):
        raise SemanticValidationError(f"{label} must be an object.")
    return value


def _text(value: Any, label: str) -> str:
    if not isinstance(value, str) or not value.strip():
        raise SemanticValidationError(f"{label} must be a non-empty string.")
    return value.strip()


def _date(value: Any, label: str) -> str:
    if not isinstance(value, str):
        raise SemanticValidationError(f"{label} must be YYYY-MM-DD.")
    try:
        parsed = date.fromisoformat(value)
    except ValueError as exc:
        raise SemanticValidationError(f"{label} must be YYYY-MM-DD.") from exc
    if parsed.isoformat() != value:
        raise SemanticValidationError(f"{label} must be canonical YYYY-MM-DD.")
    return value


def _safe_file(root: Path, relative: Any, label: str) -> Path:
    raw = _text(relative, f"{label}.path")
    candidate = Path(raw)
    if candidate.is_absolute() or ".." in candidate.parts:
        raise SemanticValidationError(f"{label}.path must be package-relative without traversal.")
    root_real = root.resolve(strict=True)
    resolved = (root_real / candidate).resolve(strict=True)
    try:
        resolved.relative_to(root_real)
    except ValueError as exc:
        raise SemanticValidationError(f"{label}.path escapes package root.") from exc
    if not resolved.is_file():
        raise SemanticValidationError(f"{label}.path must resolve to a regular file.")
    return resolved


def _sha256(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as stream:
        for chunk in iter(lambda: stream.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()


def _canonical(value: Any) -> str:
    return json.dumps(value, sort_keys=True, separators=(",", ":"), ensure_ascii=False,
                      allow_nan=False)


def _semantic_snapshot(manifest: dict) -> dict:
    # Include every frame/component field; ordering is normalized by stable IDs.
    frames = sorted(manifest["frames"], key=lambda item: item["id"])
    components = sorted(manifest["components"], key=lambda item: item["id"])
    return {"frames": frames, "components": components}


def validate_cad_semantics(manifest: dict, inventory: dict,
                           package_root: str | Path) -> dict:
    """Return PASS/BLOCKED/MISMATCH; never invokes the LC-001 solver."""
    root = _obj(inventory, "inventory")
    blockers: list[str] = []
    mismatches: list[str] = []

    if root.get("schema_version") != SCHEMA_VERSION:
        raise SemanticValidationError(f"inventory.schema_version must be {SCHEMA_VERSION!r}.")
    if root.get("schema") != INVENTORY_SCHEMA:
        raise SemanticValidationError(f"inventory.schema must be {INVENTORY_SCHEMA!r}.")

    manifest_result = validate_manifest(manifest, verify_source=False)
    if not manifest_result["release_ready"]:
        blockers.append("engineering manifest must be released and complete.")
    assembly = manifest["assembly"]
    inventory_assembly = _obj(root.get("assembly"), "inventory.assembly")
    for field, expected in (("id", manifest_result["assembly_id"]),
                            ("revision", manifest_result["revision"])):
        if inventory_assembly.get(field) != expected:
            mismatches.append(f"assembly.{field}")

    source = _obj(inventory_assembly.get("source"), "inventory.assembly.source")
    manifest_source = assembly["source"]
    for field in ("file", "format", "sha256"):
        if str(source.get(field, "")).lower() != str(manifest_source[field]).lower():
            mismatches.append(f"assembly.source.{field}")

    base = Path(package_root)
    source_path = _safe_file(base, manifest_source["file"], "manifest.assembly.source")
    source_digest = _sha256(source_path)
    if source_digest != manifest_source["sha256"].lower():
        mismatches.append("CAD source SHA-256 does not match manifest bytes.")

    extraction = _obj(root.get("extraction"), "inventory.extraction")
    mode = extraction.get("mode")
    if not isinstance(mode, str) or mode not in ALLOWED_EXTRACTION_MODES:
        blockers.append("extraction.mode must be automated or manual_reviewed.")
    for field in ("tool", "tool_version", "adapter", "adapter_version", "record_id"):
        try:
            _text(extraction.get(field), f"extraction.{field}")
        except SemanticValidationError as exc:
            blockers.append(str(exc))
    if extraction.get("source_sha256") != source_digest:
        mismatches.append("extraction.source_sha256 does not identify the verified CAD bytes.")
    if mode == "automated":
        try:
            _obj(extraction.get("execution_record"), "extraction.execution_record")
        except SemanticValidationError as exc:
            blockers.append(str(exc))
    if mode == "manual_reviewed":
        try:
            _text(extraction.get("manual_method"), "extraction.manual_method")
        except SemanticValidationError as exc:
            blockers.append(str(exc))

    snapshot = _obj(root.get("semantic_snapshot"), "inventory.semantic_snapshot")
    expected_snapshot = _semantic_snapshot(manifest)
    try:
        expected_encoded = _canonical(expected_snapshot)
    except (TypeError, ValueError) as exc:
        raise SemanticValidationError(f"manifest semantic records are not canonical JSON: {exc}") from exc
    actual_frames = snapshot.get("frames")
    actual_components = snapshot.get("components")
    if not isinstance(actual_frames, list) or not isinstance(actual_components, list):
        raise SemanticValidationError("semantic_snapshot.frames/components must be arrays.")
    try:
        actual_snapshot = {
            "frames": sorted(actual_frames, key=lambda item: item["id"]),
            "components": sorted(actual_components, key=lambda item: item["id"]),
        }
        actual_encoded = _canonical(actual_snapshot)
    except (KeyError, TypeError, ValueError) as exc:
        raise SemanticValidationError(f"semantic_snapshot is malformed or non-finite: {exc}") from exc
    if actual_encoded != expected_encoded:
        expected_frame_ids = {item["id"] for item in expected_snapshot["frames"]}
        actual_frame_ids = {item.get("id") for item in actual_frames if isinstance(item, dict)}
        expected_component_ids = {item["id"] for item in expected_snapshot["components"]}
        actual_component_ids = {item.get("id") for item in actual_components if isinstance(item, dict)}
        missing = sorted(expected_frame_ids - actual_frame_ids)
        unexpected = sorted(actual_frame_ids - expected_frame_ids)
        if missing:
            mismatches.append("missing frames: " + ", ".join(missing))
        if unexpected:
            mismatches.append("unexpected frames: " + ", ".join(unexpected))
        missing = sorted(expected_component_ids - actual_component_ids)
        unexpected = sorted(actual_component_ids - expected_component_ids)
        if missing:
            mismatches.append("missing components: " + ", ".join(missing))
        if unexpected:
            mismatches.append("unexpected components: " + ", ".join(unexpected))
        if not mismatches or not any("frames" in item or "components" in item for item in mismatches):
            mismatches.append("semantic frame/component records differ from manifest.")

    review = _obj(root.get("review"), "inventory.review")
    try:
        owner = _text(review.get("source_owner"), "review.source_owner")
        reviewer = _text(review.get("independent_reviewer"), "review.independent_reviewer")
        if owner == reviewer:
            blockers.append("review.independent_reviewer must differ from source_owner.")
        _date(review.get("review_date"), "review.review_date")
        if review.get("field_mapping_reviewed") is not True:
            blockers.append("review.field_mapping_reviewed must be true.")
        _text(review.get("review_record"), "review.review_record")
    except SemanticValidationError as exc:
        blockers.append(str(exc))

    # Structural/metadata evaluation only. Neither function imports CAD solids.
    try:
        transforms = evaluate_frame_transforms(manifest)
        axes = evaluate_joint_axes(manifest)
    except (ManifestError, KeyError, TypeError, ValueError) as exc:
        blockers.append(f"manifest frame/axis evaluation failed: {exc}")
        transforms = {}
        axes = {}

    if transforms and axes:
        if axes.get("leg_count") != 6 or axes.get("joint_axis_count") != 18:
            blockers.append("manifest must resolve exactly six legs and 18 joint axes.")

    status = "MISMATCH" if mismatches else ("BLOCKED" if blockers else "PASS")
    return {
        "schema": "cad_semantic_validation_report/1.0",
        "status": status,
        "assembly_id": manifest_result["assembly_id"],
        "assembly_revision": manifest_result["revision"],
        "source_sha256_verified": source_digest == manifest_source["sha256"].lower(),
        "extraction_mode": mode,
        "frame_count": len(manifest["frames"]),
        "component_count": len(manifest["components"]),
        "leg_count": axes.get("leg_count"),
        "joint_axis_count": axes.get("joint_axis_count"),
        "blockers": sorted(set(blockers)),
        "mismatches": sorted(set(mismatches)),
        "solver_invoked": False,
        "physical_feasibility_claimed": False,
        "claim_boundary": (
            "PASS establishes only reviewed semantic-inventory reconciliation under "
            "the declared extraction method. It does not prove solid geometry, "
            "manufacturing tolerances, mass properties, collision clearance, or "
            "physical feasibility."
        ),
        "limitations": [
            "This gate does not parse STEP/IGES/FCStd/SolidWorks solids.",
            "The inventory must be produced by a separately controlled CAD extraction or review process.",
            "Exact semantic record comparison does not independently prove the inventory is truthful.",
            "No solver, collision analysis, mass-property calculation, or physical test is run.",
        ],
    }


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--manifest", required=True, type=Path)
    parser.add_argument("--inventory", required=True, type=Path)
    parser.add_argument("--package-root", required=True, type=Path)
    parser.add_argument("--output", type=Path)
    args = parser.parse_args()
    try:
        manifest = json.loads(args.manifest.read_text(encoding="utf-8"))
        inventory = json.loads(args.inventory.read_text(encoding="utf-8"))
        report = validate_cad_semantics(manifest, inventory, args.package_root)
    except (OSError, json.JSONDecodeError, ManifestError, SemanticValidationError) as exc:
        parser.exit(2, f"INVALID_INPUT: {exc}\n")
    rendered = json.dumps(report, indent=2, sort_keys=True, allow_nan=False) + "\n"
    if args.output:
        args.output.parent.mkdir(parents=True, exist_ok=True)
        args.output.write_text(rendered, encoding="utf-8")
    else:
        print(rendered, end="")
    return {"PASS": 0, "BLOCKED": 3, "MISMATCH": 4}[report["status"]]


if __name__ == "__main__":
    raise SystemExit(main())
