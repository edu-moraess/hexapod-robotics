#!/usr/bin/env python3
"""Derive joint-axis origins and directions implied by the analytical 3R leg.

This is a mathematical reference derived from hexapod_workspace.forward_kinematics.
It does not read CAD or supply project geometry. Coordinates are body-frame metres;
joint coordinates are radians.
"""
from __future__ import annotations

import math
from typing import Any

from hexapod_workspace import LegGeometry


def _finite_angles(q0: float, q1: float, q2: float) -> tuple[float, float, float]:
    values = tuple(float(value) for value in (q0, q1, q2))
    if not all(math.isfinite(value) for value in values):
        raise ValueError("Joint coordinates must be finite.")
    return values


def derive_joint_axis_reference(
    geometry: LegGeometry,
    q0: float = 0.0,
    q1: float = 0.0,
    q2: float = 0.0,
) -> dict[str, Any]:
    """Return the instantaneous yaw/hip/knee axes implied by the 3R FK model.

    Axes use the right-hand rule and are expressed in the body frame.
    The yaw origin is the leg attachment; the hip origin is the coxa endpoint;
    the knee origin is the femur endpoint. Hip and knee axes are parallel to
    the local tangential direction of the yawed sagittal plane.

    This reference is configuration-dependent: q0 rotates the hip/knee axes,
    while q1 moves the knee origin. At q=(0,0,0), it is suitable for comparison
    with a neutral-pose static CAD datum manifest, subject to independent review.
    """
    q0, q1, q2 = _finite_angles(q0, q1, q2)
    geometry.validate()

    azimuth = geometry.azimuth + q0
    ca, sa = math.cos(azimuth), math.sin(azimuth)
    tangent = [-sa, ca, 0.0]

    yaw_origin = [geometry.base_x, geometry.base_y, geometry.base_z]
    hip_origin = [
        geometry.base_x + geometry.coxa * ca,
        geometry.base_y + geometry.coxa * sa,
        geometry.base_z,
    ]
    knee_origin = [
        hip_origin[0] + geometry.femur * math.cos(q1) * ca,
        hip_origin[1] + geometry.femur * math.cos(q1) * sa,
        hip_origin[2] - geometry.femur * math.sin(q1),
    ]

    return {
        "schema": "analytical_3r_joint_axis_reference/1.0",
        "valid": True,
        "joint_coordinates_rad": {"yaw": q0, "hip": q1, "knee": q2},
        "reference_pose": "neutral" if (q0, q1, q2) == (0.0, 0.0, 0.0) else "instantaneous",
        "axes": {
            "yaw": {
                "origin_body_xyz_m": yaw_origin,
                "direction_body_unit": [0.0, 0.0, 1.0],
                "positive_rotation": "right_hand_rule",
            },
            "hip": {
                "origin_body_xyz_m": hip_origin,
                "direction_body_unit": tangent,
                "positive_rotation": "right_hand_rule",
            },
            "knee": {
                "origin_body_xyz_m": knee_origin,
                "direction_body_unit": tangent,
                "positive_rotation": "right_hand_rule",
            },
        },
        "limitations": [
            "Derived from the ideal analytical point-foot FK equations, not CAD geometry.",
            "Requires real attachment datums, link dimensions, neutral pose, and joint signs for physical reconciliation.",
            "No joint limits, collisions, contact, stability, dynamics, or actuator feasibility are evaluated.",
        ],
    }
