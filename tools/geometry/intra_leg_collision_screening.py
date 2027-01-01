#!/usr/bin/env python3
"""Sampled non-adjacent self-collision screening within each hexapod leg.

Adjacent links are intentionally excluded because their capsules meet at
designed joints. Only the non-adjacent coxa/tibia pair is tested.
"""
from __future__ import annotations

import math

from collision_screening import (
    LEG_IDS, LINK_NAMES, _positive_radii, _joint_angles,
    build_link_segments, segment_segment_distance,
)

NON_ADJACENT_PAIR = ("coxa", "tibia")


def screen_intra_leg_self_collisions(
    geometries: dict,
    trajectory_result: dict,
    link_radii_m: dict,
    *,
    clearance_m: float = 0.0,
) -> dict:
    """Check coxa/tibia capsule separation within each leg at supplied samples."""
    if not isinstance(geometries, dict) or set(geometries) != set(LEG_IDS):
        raise ValueError(f"geometries must define exactly: {', '.join(LEG_IDS)}")
    radii = _positive_radii(link_radii_m)
    clearance = float(clearance_m)
    if not math.isfinite(clearance) or clearance < 0:
        raise ValueError("clearance_m must be finite and >= 0.")
    samples = trajectory_result.get("samples")
    if not isinstance(samples, list) or not samples:
        raise ValueError("trajectory_result must contain a non-empty samples list.")

    results = []
    for sample in samples:
        per_leg = sample.get("per_leg", {})
        complete = all(
            isinstance(per_leg.get(leg), dict)
            and isinstance(per_leg[leg].get("selected_joint_angles_rad"), dict)
            for leg in LEG_IDS
        )
        if not complete:
            results.append({
                "sample_index": sample.get("sample_index"),
                "time_s": sample.get("time_s"),
                "complete": False,
                "self_collision_free": None,
                "checked_pair_count": 0,
                "collisions": [],
                "minimum_clearance_m": None,
            })
            continue

        collisions = []
        minimum_margin = math.inf
        checked = 0
        for leg_id in LEG_IDS:
            segments = build_link_segments(
                geometries[leg_id],
                per_leg[leg_id]["selected_joint_angles_rad"],
            )
            by_name = {segment["link"]: segment for segment in segments}
            coxa, tibia = by_name["coxa"], by_name["tibia"]
            checked += 1
            distance = segment_segment_distance(
                coxa["start_body_xyz_m"], coxa["end_body_xyz_m"],
                tibia["start_body_xyz_m"], tibia["end_body_xyz_m"],
            )
            required = radii["coxa"] + radii["tibia"] + clearance
            margin = distance - required
            minimum_margin = min(minimum_margin, margin)
            if margin < 0.0:
                collisions.append({
                    "leg_id": leg_id,
                    "link_a": "coxa",
                    "link_b": "tibia",
                    "centerline_distance_m": distance,
                    "required_separation_m": required,
                    "penetration_estimate_m": -margin,
                })

        results.append({
            "sample_index": sample.get("sample_index"),
            "time_s": sample.get("time_s"),
            "complete": True,
            "self_collision_free": not collisions,
            "checked_pair_count": checked,
            "collisions": collisions,
            "minimum_clearance_m": minimum_margin,
        })

    all_complete = all(item["complete"] for item in results)
    return {
        "model": "sampled_intra_leg_non_adjacent_capsule_screening",
        "sample_count": len(results),
        "complete_sample_count": sum(item["complete"] for item in results),
        "all_complete_samples_self_collision_free": (
            all(item["self_collision_free"] is True for item in results)
            if all_complete else None
        ),
        "tested_link_pairs": [list(NON_ADJACENT_PAIR)],
        "link_radii_m": radii,
        "clearance_m": clearance,
        "samples": results,
        "limitations": [
            "Only the non-adjacent coxa/tibia pair is tested; adjacent joint-connected pairs are intentionally excluded.",
            "Actuator housings, brackets, cables, fasteners, feet, body, and terrain are not modeled.",
            "Links are ideal capsules with caller-supplied constant radii.",
            "Only supplied trajectory samples are evaluated; collisions between samples may be missed.",
            "The screen is geometric and does not establish structural or physical safety.",
        ],
    }
