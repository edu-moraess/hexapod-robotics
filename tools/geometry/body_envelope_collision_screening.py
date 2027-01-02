#!/usr/bin/env python3
"""Sampled link-capsule versus axis-aligned body-envelope screening."""
from __future__ import annotations

import math

from collision_screening import (
    LEG_IDS, LINK_NAMES, _positive_radii, build_link_segments,
)


def segment_aabb_distance(start, end, minimum, maximum) -> float:
    """Exact segment-to-AABB distance via piecewise-quadratic minimization."""
    vectors = (start, end, minimum, maximum)
    if any(not isinstance(v, (list, tuple)) or len(v) != 3 for v in vectors):
        raise ValueError("Segment endpoints and box bounds must be 3-vectors.")
    p = tuple(float(v) for v in start)
    q = tuple(float(v) for v in end)
    lo = tuple(float(v) for v in minimum)
    hi = tuple(float(v) for v in maximum)
    if not all(math.isfinite(x) for v in (p, q, lo, hi) for x in v):
        raise ValueError("Segment and box coordinates must be finite.")
    if any(lo[i] >= hi[i] for i in range(3)):
        raise ValueError("Each AABB minimum must be below its maximum.")

    d = tuple(q[i] - p[i] for i in range(3))
    breaks = {0.0, 1.0}
    for i in range(3):
        if abs(d[i]) > 1e-15:
            for bound in (lo[i], hi[i]):
                t = (bound - p[i]) / d[i]
                if 0.0 < t < 1.0:
                    breaks.add(t)
    ordered = sorted(breaks)
    candidates = set(ordered)

    for left, right in zip(ordered[:-1], ordered[1:]):
        mid = 0.5 * (left + right)
        a = 0.0
        b = 0.0
        for i in range(3):
            value = p[i] + mid * d[i]
            if value < lo[i]:
                offset = p[i] - lo[i]
            elif value > hi[i]:
                offset = p[i] - hi[i]
            else:
                continue
            a += d[i] * d[i]
            b += d[i] * offset
        if a > 0.0:
            t_star = min(right, max(left, -b / a))
            candidates.add(t_star)

    def distance_sq(t):
        total = 0.0
        for i in range(3):
            value = p[i] + t * d[i]
            delta = max(lo[i] - value, 0.0, value - hi[i])
            total += delta * delta
        return total

    return math.sqrt(max(0.0, min(distance_sq(t) for t in candidates)))


def screen_body_envelope_collisions(
    geometries: dict,
    trajectory_result: dict,
    link_radii_m: dict,
    body_min_xyz_m,
    body_max_xyz_m,
    *,
    clearance_m: float = 0.0,
    checked_links: tuple[str, ...] = ("femur", "tibia"),
) -> dict:
    """Screen selected leg links against a body-frame AABB envelope.

    Default excludes coxa because its attachment may intentionally intersect
    the body boundary. Caller must explicitly choose which links to screen.
    """
    if not isinstance(geometries, dict) or set(geometries) != set(LEG_IDS):
        raise ValueError(f"geometries must define exactly: {', '.join(LEG_IDS)}")
    radii = _positive_radii(link_radii_m)
    lo, hi = tuple(body_min_xyz_m), tuple(body_max_xyz_m)
    # Validate the box even if a sample is incomplete.
    segment_aabb_distance(lo, hi, lo, hi)
    clearance = float(clearance_m)
    if not math.isfinite(clearance) or clearance < 0:
        raise ValueError("clearance_m must be finite and >= 0.")
    if not checked_links or len(set(checked_links)) != len(checked_links) or any(
        name not in LINK_NAMES for name in checked_links
    ):
        raise ValueError("checked_links must be unique valid link names.")
    samples = trajectory_result.get("samples")
    if not isinstance(samples, list) or not samples:
        raise ValueError("trajectory_result must contain a non-empty samples list.")

    reports = []
    for sample in samples:
        per_leg = sample.get("per_leg", {})
        complete = all(
            isinstance(per_leg.get(leg), dict)
            and isinstance(per_leg[leg].get("selected_joint_angles_rad"), dict)
            for leg in LEG_IDS
        )
        if not complete:
            reports.append({
                "sample_index": sample.get("sample_index"),
                "time_s": sample.get("time_s"),
                "complete": False,
                "collision_free": None,
                "checked_pair_count": 0,
                "collisions": [],
                "minimum_clearance_m": None,
            })
            continue

        collisions = []
        minimum_margin = math.inf
        checked = 0
        for leg in LEG_IDS:
            segments = build_link_segments(
                geometries[leg], per_leg[leg]["selected_joint_angles_rad"]
            )
            for segment in segments:
                name = segment["link"]
                if name not in checked_links:
                    continue
                checked += 1
                distance = segment_aabb_distance(
                    segment["start_body_xyz_m"], segment["end_body_xyz_m"], lo, hi
                )
                margin = distance - radii[name] - clearance
                minimum_margin = min(minimum_margin, margin)
                if margin < 0.0:
                    collisions.append({
                        "leg_id": leg,
                        "link": name,
                        "centerline_distance_m": distance,
                        "required_separation_m": radii[name] + clearance,
                        "penetration_estimate_m": -margin,
                    })
        reports.append({
            "sample_index": sample.get("sample_index"),
            "time_s": sample.get("time_s"),
            "complete": True,
            "collision_free": not collisions,
            "checked_pair_count": checked,
            "collisions": collisions,
            "minimum_clearance_m": minimum_margin if checked else None,
        })

    all_complete = all(item["complete"] for item in reports)
    return {
        "model": "sampled_leg_link_capsule_vs_body_aabb",
        "body_frame_aabb_min_xyz_m": list(lo),
        "body_frame_aabb_max_xyz_m": list(hi),
        "checked_links": list(checked_links),
        "link_radii_m": radii,
        "clearance_m": clearance,
        "sample_count": len(reports),
        "complete_sample_count": sum(item["complete"] for item in reports),
        "all_complete_samples_collision_free": (
            all(item["collision_free"] is True for item in reports)
            if all_complete else None
        ),
        "samples": reports,
        "limitations": [
            "The body is represented by one axis-aligned box in the body frame, not its CAD surface.",
            "Coxa is excluded by default because its body attachment may be intentional.",
            "Only selected links and supplied trajectory samples are evaluated.",
            "Actuator housings, brackets, cables, fasteners, feet, terrain, and between-sample motion are omitted.",
            "Caller-supplied dimensions and radii must be measured or CAD-derived for project-specific conclusions.",
        ],
    }
