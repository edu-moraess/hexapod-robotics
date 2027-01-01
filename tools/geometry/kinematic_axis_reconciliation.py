#!/usr/bin/env python3
"""Compare analytical neutral-pose joint axes with explicit CAD-manifest datums.

Inputs are caller-supplied six-leg geometry and a CAD metadata manifest.
This compares origins and signed right-hand-rule axis directions in the body
frame. It does not import CAD solids or establish physical feasibility.
"""
from __future__ import annotations

import argparse
import json
import math
from pathlib import Path
from typing import Any

from cad_manifest import LEG_IDS, ManifestError
from kinematic_axis_reference import derive_joint_axis_reference
from kinematic_joint_axes import evaluate_joint_axes
from hexapod_workspace import LegGeometry

JOINTS = ("yaw", "hip", "knee")
REPORT_SCHEMA = "kinematic_axis_reconciliation/1.0"


def _positive_tolerance(value: float, label: str) -> float:
    if isinstance(value, bool) or not isinstance(value, (int, float)):
        raise ValueError(f"{label} must be a finite positive number.")
    result = float(value)
    if not math.isfinite(result) or result <= 0.0:
        raise ValueError(f"{label} must be a finite positive number.")
    return result


def reconcile_joint_axes(
    manifest: dict[str, Any],
    geometry_by_leg: dict[str, Any],
    origin_tolerance_m: float,
    axis_tolerance_rad: float,
) -> dict[str, Any]:
    """Compare all 18 neutral-pose axes using explicit caller tolerances."""
    origin_tol = _positive_tolerance(origin_tolerance_m, "origin_tolerance_m")
    axis_tol = _positive_tolerance(axis_tolerance_rad, "axis_tolerance_rad")
    if not isinstance(geometry_by_leg, dict) or set(geometry_by_leg) != set(LEG_IDS):
        raise ValueError("geometry_by_leg must contain exactly the six canonical leg IDs.")

    cad = evaluate_joint_axes(manifest)
    legs: dict[str, Any] = {}
    failures: list[str] = []

    for leg in sorted(LEG_IDS):
        geometry_data = geometry_by_leg[leg]
        if not isinstance(geometry_data, dict):
            raise ValueError(f"Geometry for {leg} must be an object.")
        geometry = LegGeometry.from_dict(geometry_data)
        analytical = derive_joint_axis_reference(geometry)
        leg_result: dict[str, Any] = {}

        for joint in JOINTS:
            expected = analytical["axes"][joint]
            actual = cad["legs"][leg][joint]
            origin_error = math.dist(
                expected["origin_body_xyz_m"], actual["origin_body_xyz_m"]
            )
            expected_axis = expected["direction_body_unit"]
            actual_axis = actual["axis_body_unit"]
            dot = sum(a * b for a, b in zip(expected_axis, actual_axis))
            dot = max(-1.0, min(1.0, dot))
            # Signed comparison: reversed axes are a 180-degree discrepancy.
            axis_error = math.acos(dot)
            origin_ok = origin_error <= origin_tol
            axis_ok = axis_error <= axis_tol
            passed = origin_ok and axis_ok
            key = f"{leg}.{joint}"
            if not passed:
                failures.append(key)

            leg_result[joint] = {
                "cad_frame_id": actual["frame_id"],
                "origin_error_m": origin_error,
                "axis_angular_error_rad": axis_error,
                "origin_within_tolerance": origin_ok,
                "axis_within_tolerance": axis_ok,
                "passed": passed,
            }
        legs[leg] = leg_result

    return {
        "schema": REPORT_SCHEMA,
        "valid": True,
        "status": "pass" if not failures else "mismatch",
        "comparison_pose": "neutral",
        "comparison_frame": "body",
        "joint_count": len(LEG_IDS) * len(JOINTS),
        "passed_joint_count": len(LEG_IDS) * len(JOINTS) - len(failures),
        "failed_joint_count": len(failures),
        "failed_joints": failures,
        "tolerances": {
            "origin_m": origin_tol,
            "axis_angle_rad": axis_tol,
            "axis_direction_policy": "signed_right_hand_rule",
        },
        "legs": legs,
        "limitations": [
            "Analytical values are derived from the ideal single-leg FK model at neutral joint coordinates.",
            "CAD values are explicit manifest metadata composed into the body frame; CAD solids are not imported.",
            "Geometry and tolerances are caller-supplied and are not approved project dimensions or acceptance limits.",
            "A passing metadata comparison is not proof of CAD completeness, physical alignment, manufacturability, or feasibility.",
            "Euler export semantics, datum definitions, joint signs, and neutral assembly pose require independent review.",
        ],
    }


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("manifest", type=Path)
    parser.add_argument("geometry", type=Path, help="JSON object keyed by the six canonical leg IDs")
    parser.add_argument("--origin-tolerance-m", required=True, type=float)
    parser.add_argument("--axis-tolerance-rad", required=True, type=float)
    parser.add_argument("--out", type=Path)
    args = parser.parse_args()
    try:
        manifest = json.loads(args.manifest.read_text(encoding="utf-8"))
        geometry = json.loads(args.geometry.read_text(encoding="utf-8"))
        report = reconcile_joint_axes(
            manifest, geometry, args.origin_tolerance_m, args.axis_tolerance_rad
        )
    except (OSError, json.JSONDecodeError, ManifestError, ValueError, KeyError) as exc:
        parser.exit(2, f"INVALID: {exc}" + chr(10))
    rendered = json.dumps(report, indent=2, sort_keys=True) + chr(10)
    if args.out:
        args.out.parent.mkdir(parents=True, exist_ok=True)
        args.out.write_text(rendered, encoding="utf-8")
    else:
        print(rendered, end="")
    return 0 if report["status"] == "pass" else 1


if __name__ == "__main__":
    raise SystemExit(main())
