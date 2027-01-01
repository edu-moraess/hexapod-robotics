#!/usr/bin/env python3
"""World/body frame transforms and sampled six-leg trajectory reachability.

The body pose maps body-frame coordinates into the world frame. Roll, pitch,
and yaw use the Z-Y-X convention: R = Rz(yaw) @ Ry(pitch) @ Rx(roll).
All lengths are metres, angles are radians, and time is seconds.

This is a sampled kinematic screen only. It does not interpolate between
samples, check collisions, solve contact forces, or establish stability.
"""
from __future__ import annotations

import argparse
import json
import math
from pathlib import Path

from hexapod_workspace import LegGeometry, inverse_kinematics, normalized_manipulability

LEG_IDS = ("FL", "ML", "RL", "FR", "MR", "RR")


def _finite_vector(values, length: int, name: str) -> tuple[float, ...]:
    if not isinstance(values, (list, tuple)) or len(values) != length:
        raise ValueError(f"{name} must contain exactly {length} numeric values.")
    result = tuple(float(v) for v in values)
    if not all(math.isfinite(v) for v in result):
        raise ValueError(f"{name} values must be finite.")
    return result


def rotation_body_to_world(rpy_rad: tuple[float, float, float]) -> tuple[tuple[float, ...], ...]:
    """Return Rz(yaw) Ry(pitch) Rx(roll), mapping body vectors to world."""
    roll, pitch, yaw = _finite_vector(rpy_rad, 3, "rpy_rad")
    cr, sr = math.cos(roll), math.sin(roll)
    cp, sp = math.cos(pitch), math.sin(pitch)
    cy, sy = math.cos(yaw), math.sin(yaw)
    return (
        (cy * cp, cy * sp * sr - sy * cr, cy * sp * cr + sy * sr),
        (sy * cp, sy * sp * sr + cy * cr, sy * sp * cr - cy * sr),
        (-sp, cp * sr, cp * cr),
    )


def world_point_to_body(
    point_world_m: tuple[float, float, float],
    body_position_world_m: tuple[float, float, float],
    body_rpy_world_rad: tuple[float, float, float],
) -> tuple[float, float, float]:
    """Transform a world-frame point into the body frame."""
    point = _finite_vector(point_world_m, 3, "point_world_m")
    origin = _finite_vector(body_position_world_m, 3, "body_position_world_m")
    rotation = rotation_body_to_world(body_rpy_world_rad)
    delta = tuple(point[i] - origin[i] for i in range(3))
    # R is orthonormal, therefore R_body_world = R_world_body.T.
    return tuple(sum(rotation[j][i] * delta[j] for j in range(3)) for i in range(3))


def body_point_to_world(
    point_body_m: tuple[float, float, float],
    body_position_world_m: tuple[float, float, float],
    body_rpy_world_rad: tuple[float, float, float],
) -> tuple[float, float, float]:
    """Transform a body-frame point into the world frame."""
    point = _finite_vector(point_body_m, 3, "point_body_m")
    origin = _finite_vector(body_position_world_m, 3, "body_position_world_m")
    rotation = rotation_body_to_world(body_rpy_world_rad)
    return tuple(
        origin[i] + sum(rotation[i][j] * point[j] for j in range(3))
        for i in range(3)
    )


def load_config(data: dict) -> tuple[dict[str, LegGeometry], list[dict]]:
    if not isinstance(data, dict):
        raise ValueError("Configuration root must be an object.")
    legs_data = data.get("legs")
    samples = data.get("samples")
    if not isinstance(legs_data, dict) or set(legs_data) != set(LEG_IDS):
        raise ValueError(f"Configuration must define exactly these six legs: {', '.join(LEG_IDS)}")
    if not isinstance(samples, list) or not samples:
        raise ValueError("Configuration must contain a non-empty samples list.")
    legs = {leg_id: LegGeometry.from_dict(legs_data[leg_id]) for leg_id in LEG_IDS}

    clean_samples = []
    previous_time = -math.inf
    for index, sample in enumerate(samples):
        if not isinstance(sample, dict):
            raise ValueError(f"Sample {index} must be an object.")
        time_s = float(sample.get("time_s", math.nan))
        if not math.isfinite(time_s) or time_s < 0:
            raise ValueError(f"Sample {index}: time_s must be finite and >= 0.")
        if time_s <= previous_time:
            raise ValueError("Sample time_s values must be strictly increasing.")
        pose = sample.get("body_pose_world")
        if not isinstance(pose, dict):
            raise ValueError(f"Sample {index}: body_pose_world must be an object.")
        position = _finite_vector(pose.get("position_m"), 3, "body_pose_world.position_m")
        rpy = _finite_vector(pose.get("rpy_rad"), 3, "body_pose_world.rpy_rad")
        feet = sample.get("feet_world_xyz_m")
        if not isinstance(feet, dict) or set(feet) != set(LEG_IDS):
            raise ValueError(f"Sample {index}: feet_world_xyz_m must define exactly six legs.")
        clean_feet = {
            leg_id: _finite_vector(feet[leg_id], 3, f"feet_world_xyz_m.{leg_id}")
            for leg_id in LEG_IDS
        }
        clean_samples.append({
            "time_s": time_s,
            "body_position_world_m": position,
            "body_rpy_world_rad": rpy,
            "feet_world_xyz_m": clean_feet,
        })
        previous_time = time_s
    return legs, clean_samples


def evaluate_trajectory(legs: dict[str, LegGeometry], samples: list[dict]) -> dict:
    results = []
    for sample_index, sample in enumerate(samples):
        per_leg = {}
        reachable_count = 0
        for leg_id in LEG_IDS:
            target_world = sample["feet_world_xyz_m"][leg_id]
            target_body = world_point_to_body(
                target_world,
                sample["body_position_world_m"],
                sample["body_rpy_world_rad"],
            )
            geometry = legs[leg_id]
            solutions = inverse_kinematics(geometry, target_body)
            if solutions:
                reachable_count += 1
            per_leg[leg_id] = {
                "target_world_xyz_m": list(target_world),
                "target_body_xyz_m": list(target_body),
                "reachable": bool(solutions),
                "solution_count": len(solutions),
                "solutions": [
                    {
                        "joint_angles_rad": {"yaw": q[0], "hip": q[1], "knee": q[2]},
                        "normalized_manipulability": normalized_manipulability(geometry, *q),
                    }
                    for q in solutions
                ],
            }
        results.append({
            "sample_index": sample_index,
            "time_s": sample["time_s"],
            "reachable_leg_count": reachable_count,
            "all_six_footholds_reachable": reachable_count == 6,
            "per_leg": per_leg,
        })

    first_infeasible = next(
        (item["sample_index"] for item in results if not item["all_six_footholds_reachable"]),
        None,
    )
    return {
        "model": "sampled_world_frame_six_leg_ik",
        "coordinate_convention": {
            "body_axes": "+x forward, +y left, +z up",
            "rotation": "Rz(yaw) @ Ry(pitch) @ Rx(roll)",
            "body_pose": "body_pose_world maps body coordinates into world coordinates",
        },
        "sample_count": len(results),
        "all_samples_all_six_reachable": all(
            item["all_six_footholds_reachable"] for item in results
        ),
        "first_infeasible_sample_index": first_infeasible,
        "samples": results,
        "limitations": [
            "Only supplied time samples are evaluated; motion between samples is not checked.",
            "Each leg IK is solved independently; simultaneous contact constraints are not enforced.",
            "No link, body, actuator, cable, foot, terrain, or neighboring-leg collision checks.",
            "No support polygon, contact-force, friction, static/dynamic stability, or disturbance analysis.",
            "No torque, speed, current, thermal, power, structural deflection, or tolerance analysis.",
            "Point-foot geometry is used; CAD-derived transforms and foot offsets are not represented.",
            "A reachable sampled trajectory is not proof of a safe or executable physical gait.",
        ],
    }


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--config", required=True, type=Path)
    parser.add_argument("--out", required=True, type=Path)
    args = parser.parse_args()
    data = json.loads(args.config.read_text(encoding="utf-8"))
    legs, samples = load_config(data)
    result = evaluate_trajectory(legs, samples)
    args.out.parent.mkdir(parents=True, exist_ok=True)
    args.out.write_text(json.dumps(result, indent=2) + "\n", encoding="utf-8")
    print(
        f"Wrote sampled six-leg trajectory report for {len(samples)} samples "
        f"to {args.out}"
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
