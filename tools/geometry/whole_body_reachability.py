#!/usr/bin/env python3
"""Six-leg body-frame foothold reachability screening for Candidate C.

Each pose supplies a distinct body-frame foothold for each leg. IK is still
solved independently; this is not a contact, collision, or dynamics solver.
Lengths are metres and angles are radians.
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
    poses = data.get("poses")
    if not isinstance(legs_data, dict) or set(legs_data) != set(LEG_IDS):
        raise ValueError(f"Configuration must define exactly these six legs: {', '.join(LEG_IDS)}")
    if not isinstance(poses, list) or not poses:
        raise ValueError("Configuration must contain a non-empty poses list.")
    legs = {leg_id: LegGeometry.from_dict(legs_data[leg_id]) for leg_id in LEG_IDS}
    seen = set()
    clean_poses = []
    for pose in poses:
        if not isinstance(pose, dict):
            raise ValueError("Every pose must be an object.")
        pose_id = str(pose.get("id", "")).strip()
        feet = pose.get("feet_body_xyz_m")
        if not pose_id or pose_id in seen:
            raise ValueError("Every pose must have a unique, non-empty id.")
        if not isinstance(feet, dict) or set(feet) != set(LEG_IDS):
            raise ValueError(f"Pose {pose_id!r} must define exactly six feet: {', '.join(LEG_IDS)}")
        clean_feet = {}
        for leg_id in LEG_IDS:
            point = feet[leg_id]
            if not isinstance(point, list) or len(point) != 3:
                raise ValueError(f"Pose {pose_id!r}, leg {leg_id}: expected [x,y,z].")
            xyz = tuple(float(v) for v in point)
            if not all(math.isfinite(v) for v in xyz):
                raise ValueError(f"Pose {pose_id!r}, leg {leg_id}: coordinates must be finite.")
            clean_feet[leg_id] = xyz
        seen.add(pose_id)
        clean_poses.append({"id": pose_id, "feet_body_xyz_m": clean_feet})
    return legs, clean_poses


def joint_limit_margin(solution: tuple[float, float, float], geometry: LegGeometry) -> dict:
    limits = (geometry.yaw_limits, geometry.hip_limits, geometry.knee_limits)
    names = ("yaw", "hip", "knee")
    margins = {}
    for name, value, (lo, hi) in zip(names, solution, limits):
        distance = min(value - lo, hi - value)
        margins[name] = {
            "min_distance_rad": distance,
            "normalized_distance": distance / (hi - lo),
        }
    return {
        "by_joint": margins,
        "minimum_rad": min(v["min_distance_rad"] for v in margins.values()),
        "minimum_normalized": min(v["normalized_distance"] for v in margins.values()),
    }


def evaluate(legs: dict[str, LegGeometry], poses: list[dict]) -> dict:
    pose_results = []
    for pose in poses:
        per_leg = {}
        reachable = 0
        for leg_id in LEG_IDS:
            geometry = legs[leg_id]
            xyz = pose["feet_body_xyz_m"][leg_id]
            solutions = inverse_kinematics(geometry, xyz)
            if solutions:
                reachable += 1
            per_leg[leg_id] = {
                "target_body_xyz_m": list(xyz),
                "reachable": bool(solutions),
                "solution_count": len(solutions),
                "solutions": [
                    {
                        "joint_angles_rad": {"yaw": q[0], "hip": q[1], "knee": q[2]},
                        "joint_limit_margin": joint_limit_margin(q, geometry),
                        "normalized_manipulability": normalized_manipulability(geometry, *q),
                    }
                    for q in solutions
                ],
            }
        pose_results.append({
            "pose_id": pose["id"],
            "reachable_leg_count": reachable,
            "all_six_footholds_reachable": reachable == 6,
            "per_leg": per_leg,
        })
    return {
        "model": "six_leg_independent_foothold_ik",
        "leg_ids": list(LEG_IDS),
        "pose_count": len(pose_results),
        "poses": pose_results,
        "limitations": [
            "Each leg is solved independently; simultaneous contact and gait constraints are not enforced.",
            "Footholds are expressed in the body frame; body/world pose transforms are not applied.",
            "No body, link, actuator, cable, foot, ground, or neighboring-leg collision checks.",
            "No support polygon, contact-force, friction, stability, torque, speed, current, thermal, or power analysis.",
            "Point-foot geometry is used; foot offsets and CAD-derived joint transforms are not represented.",
            "A kinematically reachable six-foot pose is not proof that the robot can safely support or move its body."
        ],
    }


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--config", required=True, type=Path)
    parser.add_argument("--out", required=True, type=Path)
    args = parser.parse_args()
    data = json.loads(args.config.read_text(encoding="utf-8"))
    legs, poses = load_config(data)
    result = evaluate(legs, poses)
    args.out.parent.mkdir(parents=True, exist_ok=True)
    args.out.write_text(json.dumps(result, indent=2) + "\n", encoding="utf-8")
    print(f"Wrote six-leg reachability report for {len(poses)} poses to {args.out}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
