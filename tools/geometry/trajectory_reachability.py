#!/usr/bin/env python3
"""World/body transforms and sampled six-leg trajectory IK screening.

The body pose maps body-frame coordinates into the world frame. Roll, pitch,
and yaw use the Z-Y-X convention: R = Rz(yaw) @ Ry(pitch) @ Rx(roll).
Lengths are metres, angles radians, and time seconds.

This is sampled kinematic screening only. It does not interpolate between
samples, check collisions, solve contact forces, or establish physical stability.
"""
from __future__ import annotations

import argparse
import json
import math
from pathlib import Path

from hexapod_workspace import LegGeometry, inverse_kinematics, normalized_manipulability

LEG_IDS = ("FL", "ML", "RL", "FR", "MR", "RR")
JOINT_NAMES = ("yaw", "hip", "knee")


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


def _candidate_angles(solution: dict) -> tuple[float, float, float]:
    angles = solution["joint_angles_rad"]
    return tuple(float(angles[name]) for name in JOINT_NAMES)


def _transition_cost(
    previous: tuple[float, float, float],
    current: tuple[float, float, float],
    joint_spans: tuple[float, float, float],
) -> float:
    """Squared joint travel normalized by each joint's configured range."""
    return sum(((b - a) / span) ** 2 for a, b, span in zip(previous, current, joint_spans))


def _minimum_travel_path(
    candidate_sets: list[list[dict]],
    joint_spans: tuple[float, float, float],
) -> list[int]:
    """Globally select one candidate per sample by dynamic programming.

    The objective minimizes total squared, range-normalized joint travel.
    Ties are resolved by stable candidate order. No interpolation is implied.
    """
    if not candidate_sets or any(not candidates for candidates in candidate_sets):
        raise ValueError("A continuity segment must contain candidates at every sample.")
    costs = [0.0] * len(candidate_sets[0])
    backpointers: list[list[int]] = []
    previous_angles = [_candidate_angles(item) for item in candidate_sets[0]]

    for candidates in candidate_sets[1:]:
        current_angles = [_candidate_angles(item) for item in candidates]
        next_costs = []
        current_backpointers = []
        for current in current_angles:
            options = [
                (costs[i] + _transition_cost(previous, current, joint_spans), i)
                for i, previous in enumerate(previous_angles)
            ]
            best_cost, best_previous = min(options, key=lambda item: (item[0], item[1]))
            next_costs.append(best_cost)
            current_backpointers.append(best_previous)
        costs = next_costs
        backpointers.append(current_backpointers)
        previous_angles = current_angles

    selected = [min(range(len(costs)), key=lambda i: (costs[i], i))]
    for pointers in reversed(backpointers):
        selected.append(pointers[selected[-1]])
    selected.reverse()
    return selected


def _annotate_continuity(results: list[dict], legs: dict[str, LegGeometry]) -> dict:
    """Select a minimum-travel IK sequence and calculate sampled derivatives."""
    summary = {}
    for leg_id in LEG_IDS:
        geometry = legs[leg_id]
        spans = tuple(
            limits[1] - limits[0]
            for limits in (geometry.yaw_limits, geometry.hip_limits, geometry.knee_limits)
        )
        per_sample = [sample["per_leg"][leg_id] for sample in results]
        times = [sample["time_s"] for sample in results]
        for item in per_sample:
            item.update({
                "selected_solution_index": None,
                "selected_joint_angles_rad": None,
                "continuity_segment_id": None,
                "joint_delta_from_previous_rad": None,
                "joint_velocity_rad_s": None,
                "joint_acceleration_rad_s2": None,
            })

        segments: list[tuple[int, int]] = []
        index = 0
        while index < len(per_sample):
            if not per_sample[index]["solutions"]:
                index += 1
                continue
            start = index
            while index < len(per_sample) and per_sample[index]["solutions"]:
                index += 1
            segments.append((start, index))

        max_velocity = {name: 0.0 for name in JOINT_NAMES}
        max_acceleration = {name: 0.0 for name in JOINT_NAMES}
        for segment_id, (start, stop) in enumerate(segments):
            candidate_sets = [per_sample[i]["solutions"] for i in range(start, stop)]
            selected_indices = _minimum_travel_path(candidate_sets, spans)
            selected_angles = []
            for offset, solution_index in enumerate(selected_indices):
                sample_index = start + offset
                item = per_sample[sample_index]
                angles = _candidate_angles(item["solutions"][solution_index])
                selected_angles.append(angles)
                item["selected_solution_index"] = solution_index
                item["selected_joint_angles_rad"] = dict(zip(JOINT_NAMES, angles))
                item["continuity_segment_id"] = segment_id

            interval_velocities = []
            for offset in range(1, len(selected_angles)):
                sample_index = start + offset
                dt = times[sample_index] - times[sample_index - 1]
                delta = tuple(
                    selected_angles[offset][j] - selected_angles[offset - 1][j]
                    for j in range(3)
                )
                velocity = tuple(value / dt for value in delta)
                item = per_sample[sample_index]
                item["joint_delta_from_previous_rad"] = dict(zip(JOINT_NAMES, delta))
                item["joint_velocity_rad_s"] = dict(zip(JOINT_NAMES, velocity))
                interval_velocities.append(velocity)
                for joint_index, name in enumerate(JOINT_NAMES):
                    max_velocity[name] = max(max_velocity[name], abs(velocity[joint_index]))

            for offset in range(1, len(interval_velocities)):
                sample_index = start + offset + 1
                previous_dt = times[sample_index - 1] - times[sample_index - 2]
                current_dt = times[sample_index] - times[sample_index - 1]
                midpoint_separation = 0.5 * (previous_dt + current_dt)
                acceleration = tuple(
                    (interval_velocities[offset][j] - interval_velocities[offset - 1][j])
                    / midpoint_separation
                    for j in range(3)
                )
                per_sample[sample_index]["joint_acceleration_rad_s2"] = dict(
                    zip(JOINT_NAMES, acceleration)
                )
                for joint_index, name in enumerate(JOINT_NAMES):
                    max_acceleration[name] = max(
                        max_acceleration[name], abs(acceleration[joint_index])
                    )

        reachable_count = sum(bool(item["solutions"]) for item in per_sample)
        summary[leg_id] = {
            "reachable_sample_count": reachable_count,
            "segment_count": len(segments),
            "continuous_across_all_samples": (
                reachable_count == len(per_sample) and len(segments) <= 1
            ),
            "max_abs_joint_velocity_rad_s": max_velocity,
            "max_abs_joint_acceleration_rad_s2": max_acceleration,
        }

    return {
        "selection_method": "dynamic_programming_minimum_range_normalized_joint_travel",
        "derivative_method": (
            "finite_difference_velocity between samples; acceleration between "
            "adjacent interval midpoints using nonuniform sample times"
        ),
        "per_leg": summary,
        "limitations": [
            "Selection is performed independently for each leg.",
            "Only supplied samples are considered; no continuous-time path guarantee.",
            "No actuator velocity or acceleration limits are applied because no validated actuator limits exist.",
            "Finite-difference derivatives are sampled estimates, not motor command profiles.",
        ],
    }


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
                        "joint_angles_rad": dict(zip(JOINT_NAMES, q)),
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
    continuity = _annotate_continuity(results, legs)
    return {
        "model": "sampled_world_frame_six_leg_ik_with_continuity_selection",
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
        "continuity": continuity,
        "samples": results,
        "limitations": [
            "Only supplied time samples are evaluated; motion between samples is not checked.",
            "Each leg is solved independently; simultaneous contact constraints are not enforced.",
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
