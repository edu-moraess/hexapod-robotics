#!/usr/bin/env python3
"""Validate a CAD assembly manifest without importing or modifying CAD geometry.

This module validates metadata and frame/component references only. It does not
parse STEP files, inspect solids, prove assembly completeness, or run collisions.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import math
import re
from pathlib import Path
from typing import Any

SCHEMA_VERSION = "1.0"
LENGTH_UNITS = {"m", "mm"}
ANGLE_UNITS = {"rad", "deg"}
MASS_UNITS = {"kg", "g"}
FORMATS = {"step", "stp", "fcstd", "sldasm", "iges", "igs"}
ROLES = {
    "body", "coxa", "femur", "tibia", "foot", "bracket", "bearing",
    "shaft", "fastener", "actuator", "transmission", "sensor",
    "cable", "connector", "guard", "other",
}
FRAME_KINDS = {"body", "leg_root", "joint_axis", "foot_contact", "component"}
LEG_IDS = {"front_left", "middle_left", "rear_left",
           "front_right", "middle_right", "rear_right"}
JOINT_IDS = {"yaw", "hip", "knee"}


class ManifestError(ValueError):
    """Raised when a CAD manifest is malformed or internally inconsistent."""


def _mapping(value: Any, label: str) -> dict:
    if not isinstance(value, dict):
        raise ManifestError(f"{label} must be an object.")
    return value


def _text(value: Any, label: str) -> str:
    if not isinstance(value, str) or not value.strip():
        raise ManifestError(f"{label} must be a non-empty string.")
    return value.strip()


def _finite_vector(value: Any, size: int, label: str) -> tuple[float, ...]:
    if not isinstance(value, list) or len(value) != size:
        raise ManifestError(f"{label} must contain exactly {size} numeric values.")
    try:
        numbers = tuple(float(v) for v in value)
    except (TypeError, ValueError):
        raise ManifestError(f"{label} must contain numeric values.") from None
    if not all(math.isfinite(v) for v in numbers):
        raise ManifestError(f"{label} must contain only finite values.")
    return numbers


def validate_manifest(data: dict, *, verify_source: bool = False,
                      base_dir: Path | None = None) -> dict:
    """Return a deterministic validation summary or raise ManifestError.

    A draft can be structurally valid but incomplete. A released manifest must
    contain the six leg-root frames, 18 joint-axis frames, six foot-contact
    frames, and at least one component record for each leg/link role.
    """
    root = _mapping(data, "manifest")
    if root.get("schema_version") != SCHEMA_VERSION:
        raise ManifestError(f"schema_version must be {SCHEMA_VERSION!r}.")
    status = root.get("status")
    if status not in {"draft", "released"}:
        raise ManifestError("status must be 'draft' or 'released'.")

    assembly = _mapping(root.get("assembly"), "assembly")
    assembly_id = _text(assembly.get("id"), "assembly.id")
    revision = _text(assembly.get("revision"), "assembly.revision")

    source = _mapping(assembly.get("source"), "assembly.source")
    source_file = _text(source.get("file"), "assembly.source.file")
    source_format = _text(source.get("format"), "assembly.source.format").lower().lstrip(".")
    if source_format not in FORMATS:
        raise ManifestError(f"Unsupported source format: {source_format}.")
    digest = _text(source.get("sha256"), "assembly.source.sha256").lower()
    if not re.fullmatch(r"[0-9a-f]{64}", digest):
        raise ManifestError("assembly.source.sha256 must be a 64-character hex SHA256.")

    units = _mapping(assembly.get("units"), "assembly.units")
    if units.get("length") not in LENGTH_UNITS:
        raise ManifestError("assembly.units.length must be 'm' or 'mm'.")
    if units.get("angle") not in ANGLE_UNITS:
        raise ManifestError("assembly.units.angle must be 'rad' or 'deg'.")
    if units.get("mass") not in MASS_UNITS:
        raise ManifestError("assembly.units.mass must be 'kg' or 'g'.")

    frames = root.get("frames")
    if not isinstance(frames, list) or not frames:
        raise ManifestError("frames must be a non-empty array.")
    frame_map = {}
    for index, item in enumerate(frames):
        frame = _mapping(item, f"frames[{index}]")
        frame_id = _text(frame.get("id"), f"frames[{index}].id")
        if frame_id in frame_map:
            raise ManifestError(f"Duplicate frame id: {frame_id}.")
        kind = frame.get("kind")
        if kind not in FRAME_KINDS:
            raise ManifestError(f"Invalid frame kind for {frame_id}: {kind!r}.")
        parent = frame.get("parent")
        if parent is not None:
            parent = _text(parent, f"frame {frame_id}.parent")
            if parent == frame_id:
                raise ManifestError(f"Frame {frame_id} cannot parent itself.")
        leg = frame.get("leg")
        joint = frame.get("joint")
        if kind in {"leg_root", "joint_axis", "foot_contact"}:
            if leg not in LEG_IDS:
                raise ManifestError(f"Frame {frame_id} requires a valid leg identifier.")
        if kind == "joint_axis" and joint not in JOINT_IDS:
            raise ManifestError(f"Joint-axis frame {frame_id} requires yaw, hip, or knee.")
        translation = _finite_vector(frame.get("translation"), 3,
                                      f"frame {frame_id}.translation")
        rotation = _finite_vector(frame.get("rotation_xyz"), 3,
                                  f"frame {frame_id}.rotation_xyz")
        frame_map[frame_id] = {
            "kind": kind, "parent": parent, "leg": leg, "joint": joint,
            "translation": translation, "rotation": rotation,
        }

    for frame_id, frame in frame_map.items():
        parent = frame["parent"]
        if parent is not None and parent not in frame_map:
            raise ManifestError(f"Frame {frame_id} references missing parent {parent}.")
    for frame_id in frame_map:
        seen = set()
        current = frame_id
        while current is not None:
            if current in seen:
                raise ManifestError(f"Frame hierarchy contains a cycle at {current}.")
            seen.add(current)
            current = frame_map[current]["parent"]

    body_frames = [f for f in frame_map.values() if f["kind"] == "body"]
    if len(body_frames) != 1 or body_frames[0]["parent"] is not None:
        raise ManifestError("Exactly one root body frame with no parent is required.")

    components = root.get("components")
    if not isinstance(components, list):
        raise ManifestError("components must be an array.")
    component_ids = set()
    component_roles_by_leg = {leg: set() for leg in LEG_IDS}
    for index, item in enumerate(components):
        component = _mapping(item, f"components[{index}]")
        component_id = _text(component.get("id"), f"components[{index}].id")
        if component_id in component_ids:
            raise ManifestError(f"Duplicate component id: {component_id}.")
        component_ids.add(component_id)
        if component.get("role") not in ROLES:
            raise ManifestError(f"Invalid role for component {component_id}.")
        _text(component.get("source_instance"), f"component {component_id}.source_instance")
        frame_ref = _text(component.get("frame"), f"component {component_id}.frame")
        if frame_ref not in frame_map:
            raise ManifestError(f"Component {component_id} references missing frame {frame_ref}.")
        leg = component.get("leg")
        if leg is not None and leg not in LEG_IDS:
            raise ManifestError(f"Component {component_id} has invalid leg identifier.")
        if leg is not None:
            component_roles_by_leg[leg].add(component["role"])

    exclusions = root.get("collision_pair_rules", [])
    if not isinstance(exclusions, list):
        raise ManifestError("collision_pair_rules must be an array.")
    pair_ids = set()
    for index, rule in enumerate(exclusions):
        rule = _mapping(rule, f"collision_pair_rules[{index}]")
        pair_id = _text(rule.get("id"), f"collision_pair_rules[{index}].id")
        if pair_id in pair_ids:
            raise ManifestError(f"Duplicate collision-pair rule id: {pair_id}.")
        pair_ids.add(pair_id)
        if rule.get("classification") not in {
            "prohibited", "intentional_interface", "excluded_by_rule"
        }:
            raise ManifestError(f"Invalid collision-pair classification in {pair_id}.")
        _text(rule.get("component_a"), f"rule {pair_id}.component_a")
        _text(rule.get("component_b"), f"rule {pair_id}.component_b")
        if rule["component_a"] not in component_ids or rule["component_b"] not in component_ids:
            raise ManifestError(f"Rule {pair_id} references an unknown component.")
        if rule["component_a"] == rule["component_b"]:
            raise ManifestError(f"Rule {pair_id} must reference two distinct components.")
        _text(rule.get("rationale"), f"rule {pair_id}.rationale")

    missing = []
    required = {
        ("leg_root", leg, None) for leg in LEG_IDS
    } | {
        ("joint_axis", leg, joint) for leg in LEG_IDS for joint in JOINT_IDS
    } | {
        ("foot_contact", leg, None) for leg in LEG_IDS
    }
    present = {(f["kind"], f["leg"], f["joint"]) for f in frame_map.values()}
    for item in sorted(required - present):
        missing.append(f"frame:{item[0]}:{item[1]}:{item[2] or '-'}")

    required_roles = {"coxa", "femur", "tibia", "foot"}
    for leg, roles in component_roles_by_leg.items():
        for role in sorted(required_roles - roles):
            missing.append(f"component:{leg}:{role}")

    source_verified = None
    if verify_source:
        root_dir = base_dir or Path.cwd()
        source_path = (root_dir / source_file).resolve()
        if not source_path.is_file():
            raise ManifestError(f"CAD source file not found: {source_path}")
        hasher = hashlib.sha256()
        with source_path.open("rb") as stream:
            for chunk in iter(lambda: stream.read(1024 * 1024), b""):
                hasher.update(chunk)
        source_verified = hasher.hexdigest() == digest
        if not source_verified:
            raise ManifestError("CAD source SHA256 does not match manifest.")

    if status == "released" and missing:
        raise ManifestError("Released manifest is incomplete: " + ", ".join(missing))

    return {
        "valid": True,
        "status": status,
        "assembly_id": assembly_id,
        "revision": revision,
        "frame_count": len(frames),
        "component_count": len(components),
        "collision_pair_rule_count": len(exclusions),
        "missing_release_requirements": missing,
        "source_verified": source_verified,
        "release_ready": status == "released" and not missing,
        "limitations": [
            "Metadata validation only; CAD solids are not imported or geometrically inspected.",
            "No collision, clearance, tolerance-stack, mass-property, or motion analysis is performed.",
            "A valid draft manifest is not evidence of a complete or physically feasible assembly.",
        ],
    }


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("manifest", type=Path)
    parser.add_argument("--verify-source", action="store_true")
    args = parser.parse_args()
    try:
        data = json.loads(args.manifest.read_text(encoding="utf-8"))
        result = validate_manifest(
            data, verify_source=args.verify_source,
            base_dir=args.manifest.parent,
        )
    except (OSError, json.JSONDecodeError, ManifestError) as exc:
        parser.exit(2, f"INVALID: {exc}\n")
    print(json.dumps(result, indent=2, sort_keys=True))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
