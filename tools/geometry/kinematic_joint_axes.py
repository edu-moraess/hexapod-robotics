#!/usr/bin/env python3
"""Extract explicit joint-axis directions in the hexapod body frame.

The manifest must provide axis_vector on each joint_axis frame. The vector is
expressed in that frame's local coordinates and follows the right-hand rule.
This validates metadata and composes directions; it does not inspect CAD solids.
"""
from __future__ import annotations

import argparse
import json
import math
from pathlib import Path
from typing import Any

from cad_manifest import ManifestError, LEG_IDS, JOINT_IDS
from cad_frame_transforms import evaluate_frame_transforms

REPORT_SCHEMA = "kinematic_joint_axis_report/1.0"


def _unit_vector(value: Any, label: str) -> tuple[float, float, float]:
    if not isinstance(value, list) or len(value) != 3:
        raise ManifestError(f"{label} must contain exactly three numeric values.")
    if any(isinstance(v, bool) or not isinstance(v, (int, float)) for v in value):
        raise ManifestError(f"{label} must contain numeric values, not strings or booleans.")
    vector = tuple(float(v) for v in value)
    if not all(math.isfinite(v) for v in vector):
        raise ManifestError(f"{label} must contain only finite values.")
    norm = math.sqrt(sum(v * v for v in vector))
    if norm <= 1e-12:
        raise ManifestError(f"{label} must be non-zero.")
    return tuple(v / norm for v in vector)


def _rotate(rotation: list[list[float]], vector: tuple[float, float, float]):
    return tuple(sum(rotation[i][j] * vector[j] for j in range(3))
                 for i in range(3))


def evaluate_joint_axes(manifest: dict[str, Any]) -> dict[str, Any]:
    """Return all 18 normalized joint axes and origins in body coordinates.

    axis_vector is local to each joint_axis frame. Its sign is meaningful:
    positive joint motion follows the right-hand rule around this vector.
    """
    transforms = evaluate_frame_transforms(manifest)
    frames = manifest["frames"]
    joint_frames = [frame for frame in frames if frame.get("kind") == "joint_axis"]
    expected = {(leg, joint) for leg in LEG_IDS for joint in ("yaw", "hip", "knee")}
    found = {(frame.get("leg"), frame.get("joint")) for frame in joint_frames}
    if found != expected or len(joint_frames) != len(expected):
        raise ManifestError("Exactly one yaw, hip, and knee axis frame is required for each of six legs.")

    axes: dict[str, dict[str, Any]] = {}
    for frame in joint_frames:
        leg, joint, frame_id = frame["leg"], frame["joint"], frame["id"]
        local_axis = _unit_vector(frame.get("axis_vector"), f"frame {frame_id}.axis_vector")
        composed = transforms["frames"][frame_id]
        body_axis = _rotate(composed["rotation_body_matrix"], local_axis)
        body_norm = math.sqrt(sum(v * v for v in body_axis))
        if not math.isfinite(body_norm) or abs(body_norm - 1.0) > 1e-9:
            raise ManifestError(f"Composed axis for frame {frame_id} is not unit length.")
        axes.setdefault(leg, {})[joint] = {
            "frame_id": frame_id,
            "parent_frame_id": frame["parent"],
            "origin_body_xyz_m": composed["origin_body_xyz_m"],
            "axis_local_unit": list(local_axis),
            "axis_body_unit": list(body_axis),
            "positive_rotation": "right_hand_rule",
        }

    return {
        "schema": REPORT_SCHEMA,
        "valid": True,
        "assembly_id": transforms["assembly_id"],
        "revision": transforms["revision"],
        "body_frame_id": transforms["body_frame_id"],
        "leg_count": len(axes),
        "joint_axis_count": sum(len(items) for items in axes.values()),
        "legs": {leg: axes[leg] for leg in LEG_IDS},
        "limitations": [
            "Axis directions are explicit manifest metadata, not inferred from CAD geometry.",
            "The source CAD exporter, datum placement, and positive joint signs require independent reconciliation.",
            "No joint motion, link geometry, collision, contact, stability, dynamics, or actuator feasibility is evaluated.",
        ],
    }


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("manifest", type=Path)
    parser.add_argument("--out", type=Path)
    args = parser.parse_args()
    try:
        manifest = json.loads(args.manifest.read_text(encoding="utf-8"))
        report = evaluate_joint_axes(manifest)
    except (OSError, json.JSONDecodeError, ManifestError) as exc:
        parser.exit(2, f"INVALID: {exc}" + chr(10))
    rendered = json.dumps(report, indent=2, sort_keys=True) + chr(10)
    if args.out:
        args.out.parent.mkdir(parents=True, exist_ok=True)
        args.out.write_text(rendered, encoding="utf-8")
    else:
        print(rendered, end="")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
