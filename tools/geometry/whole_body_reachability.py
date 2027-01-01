#!/usr/bin/env python3
"""Six-leg body-frame foothold reachability screening for Candidate C.

This evaluates each leg's point-foot IK independently for a shared set of
body-frame targets. It is not a whole-body stability, collision, or dynamics
solver. Lengths are metres and angles are radians.
"""
from __future__ import annotations

import argparse
import json
import math
from pathlib import Path

from hexapod_workspace import LegGeometry, inverse_kinematics, normalized_manipulability

LEG_IDS = ("FL", "ML", "RL", "FR", "MR", "RR")


def load_config(data: dict) -> tuple[dict[str, LegGeometry], list[dict]]:
    legs_data = data.get("legs")
    targets = data.get("targets")
    if not isinstance(legs_data, dict) or set(legs_data) != set(LEG_IDS):
        raise ValueError(f"Configuration must define exactly these six legs: {', '.join(LEG_IDS)}")
    if not isinstance(targets, list) or not targets:
        raise ValueError("Configuration must contain a non-empty targets list.")
    legs = {leg_id: LegGeometry.from_dict(legs_data[leg_id]) for leg_id in LEG_IDS}
    seen = set()
    clean_targets = []
    for target in targets:
        target_id = str(target.get("id", "")).strip()
        point = target.get("body_xyz_m")
        if not target_id or target_id in seen:
            raise ValueError("Every target must have a unique, non-empty id.")
        if not isinstance(point, list) or len(point) != 3:
            raise ValueError(f"Target {target_id!r} must have body_xyz_m=[x,y,z].")
        xyz = tuple(float(v) for v in point)
        if not all(math.isfinite(v) for v in xyz):
            raise ValueError(f"Target {target_id!r} coordinates must be finite.")
        seen.add(target_id)
        clean_targets.append({"id": target_id, "body_xyz_m": xyz})
    return legs, clean_targets


def joint_limit_margin(solution: tuple[float, float, float], geometry: LegGeometry) -> dict:
    limits = (geometry.yaw_limits, geometry.hip_limits, geometry.knee_limits)
    names = ("yaw", "hip", "knee")
    margins = {}
    for name, value, (lo, hi) in zip(names, solution, limits):
        margins[name] = {
            "min_distance_rad": min(value - lo, hi - value),
            "normalized_distance": min(value - lo, hi - value) / (hi - lo),
        }
    return {
        "by_joint": margins,
        "minimum_rad": min(v["min_distance_rad"] for v in margins.values()),
        "minimum_normalized": min(v["normalized_distance"] for v in margins.values()),
    }


def evaluate(legs: dict[str, LegGeometry], targets: list[dict]) -> dict:
    target_results = []
    for target in targets:
        xyz = target["body_xyz_m"]
        per_leg = {}
        reachable = 0
        for leg_id in LEG_IDS:
            geometry = legs[leg_id]
            solutions = inverse_kinematics(geometry, xyz)
            if solutions:
                reachable += 1
            per_leg[leg_id] = {
                "reachable": bool(solutions),
                "solution_count": len(solutions),
                "solutions": [
                    {
                        "joint_angles_rad": {
                            "yaw": q[0], "hip": q[1], "knee": q[2]
                        },
                        "joint_limit_margin": joint_limit_margin(q, geometry),
                        "normalized_manipulability": normalized_manipulability(geometry, *q),
                    }
                    for q in solutions
                ],
            }
        target_results.append({
            "target_id": target["id"],
            "body_xyz_m": list(xyz),
            "reachable_leg_count": reachable,
            "all_six_legs_reachable": reachable == 6,
            "per_leg": per_leg,
        })
    return {
        "model": "independent_six_leg_point_foot_reachability",
        "leg_ids": list(LEG_IDS),
        "target_count": len(target_results),
        "targets": target_results,
        "limitations": [
            "Each leg is solved independently; no simultaneous gait or contact constraints are enforced.",
            "Targets are expressed in the body frame; body/world pose transforms are not applied.",
            "No body, link, actuator, cable, foot, ground, or neighboring-leg collision checks.",
            "No support polygon, contact-force, friction, stability, torque, speed, current, thermal, or power analysis.",
            "Point-foot geometry is used; foot offsets and CAD-derived joint transforms are not represented.",
            "A reachable target is a kinematic result only, not proof that the robot can safely realize it."
        ],
    }


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--config", required=True, type=Path)
    parser.add_argument("--out", required=True, type=Path)
    args = parser.parse_args()
    data = json.loads(args.config.read_text(encoding="utf-8"))
    legs, targets = load_config(data)
    result = evaluate(legs, targets)
    args.out.parent.mkdir(parents=True, exist_ok=True)
    args.out.write_text(json.dumps(result, indent=2) + "\n", encoding="utf-8")
    print(f"Wrote six-leg reachability report for {len(targets)} targets to {args.out}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
