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
    if any(isinstance(v, bool) or not isinstance(v, (int, float)) for v in value):
        raise ManifestError(f"{label} must contain numeric values, not strings or booleans.")
    numbers = tuple(float(v) for v in value)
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
    if not isinstance(status, str) or status not in {"draft", "released"}:
        raise ManifestError("status must be 'draft' or 'released'.")

    assembly = _mapping(root.get("assembly"), "assembly")
    assembly_id = _text(assembly.get("id"), "assembly.id")
    revision = _text(assembly.get("revision"), "assembly.revision")

    source = _mapping(assembly.get("source"), "assembly.source")
    source_file = _text(source.get("file"), "assembly.source.file")
    source_format = _text(source.get("format"), "assembly.source.format").lower().lstrip(".")
    if not isinstance(source_format, str) or source_format not in FORMATS:
        raise ManifestError(f"Unsupported source format: {source_format}.")
    digest = _text(source.get("sha256"), "assembly.source.sha256").lower()
    if not re.fullmatch(r"[0-9a-f]{64}", digest):
        raise ManifestError("assembly.source.sha256 must be a 64-character hex SHA256.")

    units = _mapping(assembly.get("units"), "assembly.units")
    if not isinstance(units.get("length"), str) or units.get("length") not in LENGTH_UNITS:
        raise ManifestError("assembly.units.length must be 'm' or 'mm'.")
    if not isinstance(units.get("angle"), str) or units.get("angle") not in ANGLE_UNITS:
        raise ManifestError("assembly.units.angle must be 'rad' or 'deg'.")
    if not isinstance(units.get("mass"), str) or units.get("mass") not in MASS_UNITS:
        raise ManifestError("assembly.units.mass must be 'kg' or 'g'.")

    convention = assembly.get("rotation_convention")
    if not isinstance(convention, str) or convention not in {"intrinsic_xyz", "extrinsic_xyz"}:
        raise ManifestError(
            "assembly.rotation_convention must be 'intrinsic_xyz' or 'extrinsic_xyz'."
        )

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
        if not isinstance(kind, str) or kind not in FRAME_KINDS:
            raise ManifestError(f"Invalid frame kind for {frame_id}: {kind!r}.")
        parent = frame.get("parent")
        if parent is not None:
            parent = _text(parent, f"frame {frame_id}.parent")
            if parent == frame_id:
                raise ManifestError(f"Frame {frame_id} cannot parent itself.")
        leg = frame.get("leg")
        joint = frame.get("joint")
        if leg is not None and (not isinstance(leg, str) or leg not in LEG_IDS):
            raise ManifestError(f"Frame {frame_id} has an invalid leg identifier.")
        if joint is not None and (not isinstance(joint, str) or joint not in JOINT_IDS):
            raise ManifestError(f"Frame {frame_id} has an invalid joint identifier.")
        if kind in {"leg_root", "joint_axis", "foot_contact"} and leg is None:
            raise ManifestError(f"Frame {frame_id} requires a valid leg identifier.")
        if kind == "joint_axis" and joint is None:
            raise ManifestError(f"Joint-axis frame {frame_id} requires yaw, hip, or knee.")
        if kind != "joint_axis" and joint is not None:
            raise ManifestError(f"Non-joint frame {frame_id} must not declare a joint identifier.")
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
    body_id = next(frame_id for frame_id, frame in frame_map.items()
                   if frame["kind"] == "body")
    semantic_frames = {}
    for frame_id, frame in frame_map.items():
        kind, leg, joint = frame["kind"], frame["leg"], frame["joint"]
        if kind in {"leg_root", "joint_axis", "foot_contact"}:
            key = (kind, leg, joint)
            if key in semantic_frames:
                raise ManifestError(
                    f"Duplicate semantic frame for {kind}, leg {leg}, joint {joint}."
                )
            semantic_frames[key] = frame_id
        if kind == "leg_root" and frame["parent"] != body_id:
            raise ManifestError(f"Leg-root frame {frame_id} must be parented to the body frame.")
        if kind == "joint_axis":
            parent_spec = {
                "yaw": ("leg_root", None),
                "hip": ("joint_axis", "yaw"),
                "knee": ("joint_axis", "hip"),
            }[joint]
            expected_parent = next((
                candidate_id for candidate_id, candidate in frame_map.items()
                if candidate["kind"] == parent_spec[0]
                and candidate["leg"] == leg
                and candidate["joint"] == parent_spec[1]
            ), None)
            if expected_parent is None or frame["parent"] != expected_parent:
                raise ManifestError(
                    f"Joint frame {frame_id} must be parented to the {parent_spec[1] or 'leg-root'} frame for {leg}."
                )
        if kind == "foot_contact":
            knee_id = next((
                candidate_id for candidate_id, candidate in frame_map.items()
                if candidate["kind"] == "joint_axis"
                and candidate["leg"] == leg and candidate["joint"] == "knee"
            ), None)
            if knee_id is None or frame["parent"] != knee_id:
                raise ManifestError(
                    f"Foot-contact frame {frame_id} must be parented to the knee frame for {leg}."
                )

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
        if not isinstance(component.get("role"), str) or component.get("role") not in ROLES:
            raise ManifestError(f"Invalid role for component {component_id}.")
        _text(component.get("source_instance"), f"component {component_id}.source_instance")
        frame_ref = _text(component.get("frame"), f"component {component_id}.frame")
        if frame_ref not in frame_map:
            raise ManifestError(f"Component {component_id} references missing frame {frame_ref}.")
        leg = component.get("leg")
        if leg is not None and (not isinstance(leg, str) or leg not in LEG_IDS):
            raise ManifestError(f"Component {component_id} has invalid leg identifier.")
        frame_leg = frame_map[frame_ref]["leg"]
        if frame_leg is not None and leg != frame_leg:
            raise ManifestError(
                f"Component {component_id} leg does not match its referenced frame."
            )
        if component["role"] in {"coxa", "femur", "tibia", "foot"} and leg is None:
            raise ManifestError(
                f"Leg-specific component {component_id} requires a leg identifier."
            )
        if leg is not None:
            component_roles_by_leg[leg].add(component["role"])

    exclusions = root.get("collision_pair_rules", [])
    if not isinstance(exclusions, list):
        raise ManifestError("collision_pair_rules must be an array.")
    pair_ids = set()
    pair_keys = set()
    for index, rule in enumerate(exclusions):
        rule = _mapping(rule, f"collision_pair_rules[{index}]")
        pair_id = _text(rule.get("id"), f"collision_pair_rules[{index}].id")
        if pair_id in pair_ids:
            raise ManifestError(f"Duplicate collision-pair rule id: {pair_id}.")
        pair_ids.add(pair_id)
        classification = rule.get("classification")
        if not isinstance(classification, str) or classification not in {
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
        pair_key = frozenset((rule["component_a"], rule["component_b"]))
        if pair_key in pair_keys:
            raise ManifestError(f"Duplicate collision-pair definition in {pair_id}.")
        pair_keys.add(pair_key)
        if classification == "excluded_by_rule":
            _text(rule.get("owner"), f"rule {pair_id}.owner")
            review_date = _text(rule.get("review_date"), f"rule {pair_id}.review_date")
            if not re.fullmatch(r"\d{4}-\d{2}-\d{2}", review_date):
                raise ManifestError(f"rule {pair_id}.review_date must use YYYY-MM-DD.")
            try:
                from datetime import date
                date.fromisoformat(review_date)
            except ValueError:
                raise ManifestError(f"rule {pair_id}.review_date is not a valid calendar date.") from None
        if classification == "intentional_interface":
            _text(rule.get("interface_id"), f"rule {pair_id}.interface_id")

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
        root_dir = (base_dir or Path.cwd()).resolve()
        relative_source = Path(source_file)
        if relative_source.is_absolute():
            raise ManifestError("assembly.source.file must be relative to the manifest directory.")
        source_path = (root_dir / relative_source).resolve()
        if root_dir not in source_path.parents:
            raise ManifestError("assembly.source.file must not escape the manifest directory.")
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
