#!/usr/bin/env python3
"""Three-contact vertical static equilibrium screening.

Rigid body, exactly three non-collinear point contacts on a common horizontal
plane, vertical gravity and vertical-only reactions. No friction, dynamics,
compliance, actuator torque or redundant-contact load sharing.
Units: metres, kilograms, seconds, newtons.
"""
from __future__ import annotations
import argparse
import json
import math
from pathlib import Path


def _finite(value, name):
    try:
        result = float(value)
    except (TypeError, ValueError) as exc:
        raise ValueError(f"{name} must be numeric.") from exc
    if not math.isfinite(result):
        raise ValueError(f"{name} must be finite.")
    return result


def _point(value, name):
    if not isinstance(value, (list, tuple)) or len(value) != 2:
        raise ValueError(f"{name} must be [x, y] in metres.")
    return (_finite(value[0], f"{name}[0]"), _finite(value[1], f"{name}[1]"))


def _cross2(a, b):
    return a[0] * b[1] - a[1] * b[0]


def solve_three_contact_vertical(contacts, com_xy_m, mass_kg,
                                 gravity_m_s2=9.80665, tolerance_n=1e-9):
    """Return unique vertical reactions; reject redundant or degenerate support."""
    if not isinstance(contacts, list) or len(contacts) != 3:
        raise ValueError("Exactly three contacts are required; redundant sets are not solved.")
    mass = _finite(mass_kg, "mass_kg")
    gravity = _finite(gravity_m_s2, "gravity_m_s2")
    tol = _finite(tolerance_n, "tolerance_n")
    if mass <= 0 or gravity <= 0 or tol <= 0:
        raise ValueError("mass, gravity and tolerance must be > 0.")
    com = _point(com_xy_m, "com_xy_m")
    ids, points = [], []
    for i, item in enumerate(contacts):
        if not isinstance(item, dict):
            raise ValueError(f"contacts[{i}] must be an object.")
        cid = item.get("id")
        if not isinstance(cid, str) or not cid.strip():
            raise ValueError(f"contacts[{i}].id must be a non-empty string.")
        ids.append(cid)
        points.append(_point(item.get("xy_m"), f"contacts[{i}].xy_m"))
    if len(set(ids)) != 3:
        raise ValueError("Contact IDs must be unique.")
    a, b, c = points
    ab = (b[0]-a[0], b[1]-a[1])
    ac = (c[0]-a[0], c[1]-a[1])
    ap = (com[0]-a[0], com[1]-a[1])
    det = _cross2(ab, ac)
    scale = max(1.0, *(abs(v) for p in points for v in p), *(abs(v) for v in com))
    if abs(det) <= 1e-12 * scale * scale:
        raise ValueError("Contact triangle is degenerate or near-collinear.")
    beta = _cross2(ap, ac) / det
    gamma = _cross2(ab, ap) / det
    weights = (1.0-beta-gamma, beta, gamma)
    total = mass * gravity
    reactions = [w * total for w in weights]
    residuals = {
        "vertical_force_n": sum(reactions)-total,
        "moment_x_n_m": sum(reactions[i]*points[i][1] for i in range(3))-total*com[1],
        "moment_y_n_m": sum(reactions[i]*points[i][0] for i in range(3))-total*com[0],
    }
    minimum = min(reactions)
    feasible = minimum >= -tol
    return {
        "model": "three_contact_vertical_static_equilibrium",
        "status": "FEASIBLE_UNDER_MODEL" if feasible else "INFEASIBLE_UNDER_MODEL",
        "assumptions": {
            "rigid_body": True, "exactly_three_point_contacts": True,
            "common_horizontal_contact_plane": True, "vertical_reactions_only": True,
            "friction_modeled": False, "compliance_modeled": False,
            "dynamic_effects_modeled": False
        },
        "inputs": {"mass_kg": mass, "gravity_m_s2": gravity,
                   "com_xy_m": list(com),
                   "contacts": [{"id": ids[i], "xy_m": list(points[i])} for i in range(3)]},
        "contact_reactions": [
            {"id": ids[i], "normal_reaction_n": reactions[i],
             "barycentric_weight": weights[i],
             "active_unilateral_contact": reactions[i] > tol}
            for i in range(3)
        ],
        "equilibrium_residuals": residuals,
        "minimum_reaction_n": minimum,
        "support_projection_inside_triangle": min(weights) >= -tol/total,
        "limitations": [
            "Only vertical static equilibrium for exactly three non-collinear point contacts.",
            "No tangential forces or friction-cone feasibility.",
            "No inclined terrain, compliance, impact or dynamic effects.",
            "Four or more contacts are redundant and are rejected without a load-sharing rule.",
            "No joint torque, actuator, structural, stability-margin or physical-feasibility result."
        ]
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--config", required=True, type=Path)
    parser.add_argument("--out", required=True, type=Path)
    args = parser.parse_args()
    data = json.loads(args.config.read_text(encoding="utf-8"))
    result = solve_three_contact_vertical(
        data.get("contacts"), data.get("com_xy_m"), data.get("mass_kg"),
        data.get("gravity_m_s2", 9.80665), data.get("tolerance_n", 1e-9))
    args.out.parent.mkdir(parents=True, exist_ok=True)
    args.out.write_text(json.dumps(result, indent=2) + "\n", encoding="utf-8")
    print(f"{result['status']}: wrote equilibrium report to {args.out}")
    return 0 if result["status"] == "FEASIBLE_UNDER_MODEL" else 2


if __name__ == "__main__":
    raise SystemExit(main())
