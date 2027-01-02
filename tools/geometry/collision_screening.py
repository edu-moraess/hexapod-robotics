#!/usr/bin/env python3
"""Conservative inter-leg link-capsule collision screening.

Consumes selected joint angles from a sampled trajectory report. All geometry
and radii are caller-supplied; no project dimensions are assumed. This checks
only link capsules belonging to different legs at the supplied samples.
"""
from __future__ import annotations

import math
from typing import Iterable

from hexapod_workspace import LegGeometry

LEG_IDS = ("FL", "ML", "RL", "FR", "MR", "RR")
LINK_NAMES = ("coxa", "femur", "tibia")
JOINT_NAMES = ("yaw", "hip", "knee")


def _vec3(values, name: str) -> tuple[float, float, float]:
    if not isinstance(values, (list, tuple)) or len(values) != 3:
        raise ValueError(f"{name} must contain exactly three coordinates.")
    result = tuple(float(value) for value in values)
    if not all(math.isfinite(value) for value in result):
        raise ValueError(f"{name} coordinates must be finite.")
    return result


def _positive_radii(radii: dict) -> dict[str, float]:
    if not isinstance(radii, dict) or set(radii) != set(LINK_NAMES):
        raise ValueError(f"link_radii_m must define exactly: {', '.join(LINK_NAMES)}")
    result = {name: float(radii[name]) for name in LINK_NAMES}
    if not all(math.isfinite(value) and value > 0 for value in result.values()):
        raise ValueError("Every link capsule radius must be finite and > 0.")
    return result


def _joint_angles(data: dict, leg_id: str) -> tuple[float, float, float]:
    if not isinstance(data, dict) or set(data) != set(JOINT_NAMES):
        raise ValueError(f"{leg_id} selected angles must define yaw, hip, and knee.")
    values = tuple(float(data[name]) for name in JOINT_NAMES)
    if not all(math.isfinite(value) for value in values):
        raise ValueError(f"{leg_id} selected joint angles must be finite.")
    return values


def build_link_segments(
    geometry: LegGeometry, joint_angles_rad: dict
) -> list[dict]:
    """Build body-frame centerline segments for coxa, femur, and tibia."""
    yaw, hip, knee = _joint_angles(joint_angles_rad, "leg")
    azimuth = geometry.azimuth + yaw
    radial = (math.cos(azimuth), math.sin(azimuth), 0.0)
    base = (geometry.base_x, geometry.base_y, geometry.base_z)
    coxa_end = tuple(base[i] + geometry.coxa * radial[i] for i in range(3))
    femur_end = (
        coxa_end[0] + geometry.femur * math.cos(hip) * radial[0],
        coxa_end[1] + geometry.femur * math.cos(hip) * radial[1],
        coxa_end[2] - geometry.femur * math.sin(hip),
    )
    foot = (
        femur_end[0] + geometry.tibia * math.cos(hip + knee) * radial[0],
        femur_end[1] + geometry.tibia * math.cos(hip + knee) * radial[1],
        femur_end[2] - geometry.tibia * math.sin(hip + knee),
    )
    points = (base, coxa_end, femur_end, foot)
    return [
        {"link": name, "start_body_xyz_m": list(points[i]),
         "end_body_xyz_m": list(points[i + 1])}
        for i, name in enumerate(LINK_NAMES)
    ]


def segment_segment_distance(
    p1: Iterable[float], q1: Iterable[float],
    p2: Iterable[float], q2: Iterable[float],
) -> float:
    """Shortest Euclidean distance between two finite 3-D line segments."""
    p1, q1, p2, q2 = (_vec3(v, "segment endpoint") for v in (p1, q1, p2, q2))
    d1 = tuple(q1[i] - p1[i] for i in range(3))
    d2 = tuple(q2[i] - p2[i] for i in range(3))
    r = tuple(p1[i] - p2[i] for i in range(3))
    a = sum(v * v for v in d1)
    e = sum(v * v for v in d2)
    f = sum(d2[i] * r[i] for i in range(3))
    eps = 1e-15

    if a <= eps and e <= eps:
        return math.dist(p1, p2)
    if a <= eps:
        s, t = 0.0, min(1.0, max(0.0, f / e))
    else:
        c = sum(d1[i] * r[i] for i in range(3))
        if e <= eps:
            t, s = 0.0, min(1.0, max(0.0, -c / a))
        else:
            b = sum(d1[i] * d2[i] for i in range(3))
            denom = a * e - b * b
            s = min(1.0, max(0.0, (b * f - c * e) / denom)) if denom > eps else 0.0
            t = (b * s + f) / e
            if t < 0.0:
                t = 0.0
                s = min(1.0, max(0.0, -c / a))
            elif t > 1.0:
                t = 1.0
                s = min(1.0, max(0.0, (b - c) / a))
    c1 = tuple(p1[i] + s * d1[i] for i in range(3))
    c2 = tuple(p2[i] + t * d2[i] for i in range(3))
    return math.dist(c1, c2)


def screen_inter_leg_collisions(
    geometries: dict[str, LegGeometry],
    trajectory_result: dict,
    link_radii_m: dict,
    *,
    clearance_m: float = 0.0,
) -> dict:
    """Screen different-leg capsule pairs at each supplied trajectory sample.

    A collision is reported when centerline distance is strictly less than
    radius_a + radius_b + clearance_m. Tangency is reported as zero margin,
    not penetration. Samples without a selected IK solution for all six legs
    are marked incomplete and are not represented as collision-free.
    """
    if not isinstance(geometries, dict) or set(geometries) != set(LEG_IDS):
        raise ValueError(f"geometries must define exactly: {', '.join(LEG_IDS)}")
    radii = _positive_radii(link_radii_m)
    clearance = float(clearance_m)
    if not math.isfinite(clearance) or clearance < 0:
        raise ValueError("clearance_m must be finite and >= 0.")
    samples = trajectory_result.get("samples")
    if not isinstance(samples, list) or not samples:
        raise ValueError("trajectory_result must contain a non-empty samples list.")

    output = []
    for sample in samples:
        per_leg = sample.get("per_leg", {})
        complete = all(
            isinstance(per_leg.get(leg_id), dict)
            and isinstance(per_leg[leg_id].get("selected_joint_angles_rad"), dict)
            for leg_id in LEG_IDS
        )
        if not complete:
            output.append({
                "sample_index": sample.get("sample_index"),
                "time_s": sample.get("time_s"),
                "complete": False,
                "collision_free": None,
                "checked_pair_count": 0,
                "collisions": [],
                "minimum_clearance_m": None,
            })
            continue

        segments = {
            leg_id: build_link_segments(
                geometries[leg_id], per_leg[leg_id]["selected_joint_angles_rad"]
            )
            for leg_id in LEG_IDS
        }
        collisions = []
        checked = 0
        minimum_margin = math.inf
        for first_index, first_leg in enumerate(LEG_IDS):
            for second_leg in LEG_IDS[first_index + 1:]:
                for first in segments[first_leg]:
                    for second in segments[second_leg]:
                        checked += 1
                        distance = segment_segment_distance(
                            first["start_body_xyz_m"], first["end_body_xyz_m"],
                            second["start_body_xyz_m"], second["end_body_xyz_m"],
                        )
                        required = radii[first["link"]] + radii[second["link"]] + clearance
                        margin = distance - required
                        minimum_margin = min(minimum_margin, margin)
                        if margin < 0.0:
                            collisions.append({
                                "leg_a": first_leg, "link_a": first["link"],
                                "leg_b": second_leg, "link_b": second["link"],
                                "centerline_distance_m": distance,
                                "required_separation_m": required,
                                "penetration_estimate_m": -margin,
                            })
        output.append({
            "sample_index": sample.get("sample_index"),
            "time_s": sample.get("time_s"),
            "complete": True,
            "collision_free": not collisions,
            "checked_pair_count": checked,
            "collisions": collisions,
            "minimum_clearance_m": minimum_margin if checked else None,
        })

    return {
        "model": "sampled_inter_leg_link_capsule_screening",
        "sample_count": len(output),
        "complete_sample_count": sum(item["complete"] for item in output),
        "all_complete_samples_collision_free": (
            all(item["collision_free"] is True for item in output)
            if all(item["complete"] for item in output) else None
        ),
        "link_radii_m": radii,
        "clearance_m": clearance,
        "samples": output,
        "limitations": [
            "Only links belonging to different legs are checked; same-leg self-collision is not checked.",
            "The body, actuators, cables, fasteners, feet, terrain, and ground are not modeled.",
            "Links are ideal capsules with caller-supplied constant radii; real link shapes are not represented.",
            "Only supplied trajectory samples are checked; collisions between samples may be missed.",
            "The result depends entirely on the supplied geometry and radii and is not project-specific until measured or CAD-derived.",
            "A collision-free sampled result is not proof of a collision-free physical gait.",
        ],
    }
