#!/usr/bin/env python3
"""Three-to-six-contact vertical static equilibrium with explicit load sharing.

Rigid body on one common horizontal plane, vertical gravity, and vertical-only
normal reactions. For redundant supports, selects the feasible reaction vector
with minimum Euclidean norm. This is a declared mathematical load-sharing rule,
not a physical compliance/stiffness model.
"""
from __future__ import annotations

import argparse
import itertools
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
    return (_finite(value[0], f"{name}[0]"),
            _finite(value[1], f"{name}[1]"))


def _solve_square(matrix, vector, tolerance):
    """Small dense Gaussian elimination with partial pivoting."""
    n = len(vector)
    if len(matrix) != n or any(len(row) != n for row in matrix):
        return None
    a = [list(map(float, matrix[i])) + [float(vector[i])] for i in range(n)]
    scale = max(1.0, *(abs(v) for row in matrix for v in row))
    for col in range(n):
        pivot = max(range(col, n), key=lambda r: abs(a[r][col]))
        if abs(a[pivot][col]) <= tolerance * scale:
            return None
        a[col], a[pivot] = a[pivot], a[col]
        divisor = a[col][col]
        for j in range(col, n + 1):
            a[col][j] /= divisor
        for row in range(n):
            if row == col:
                continue
            factor = a[row][col]
            for j in range(col, n + 1):
                a[row][j] -= factor * a[col][j]
    return [a[i][n] for i in range(n)]


def _candidate_for_subset(points, target, indices, tolerance):
    """Minimum-norm exact solution on one candidate active support subset."""
    # A has columns [1, y_i, x_i], so A*w = [1, CoM_y, CoM_x].
    columns = [(1.0, points[i][1], points[i][0]) for i in indices]
    k = len(columns)
    if k <= 3:
        # Full-column-rank least-squares normal equations; exactness is checked below.
        # A has shape (3, k). Build A^T A and A^T b with
        # contact columns indexed explicitly; include all three equilibrium
        # equations even when only one or two contacts are active.
        gram = [[
            sum(columns[j][r] * columns[l][r] for r in range(3))
            for l in range(k)
        ] for j in range(k)]
        rhs = [
            sum(columns[j][r] * target[r] for r in range(3))
            for j in range(k)
        ]
        weights = _solve_square(gram, rhs, tolerance)
        if weights is None:
            return None
    else:
        # Full-row-rank minimum-norm solution w = A^T (A A^T)^-1 b.
        gram = [[sum(col[r] * col[c] for col in columns)
                 for c in range(3)] for r in range(3)]
        dual = _solve_square(gram, target, tolerance)
        if dual is None:
            return None
        weights = [sum(col[r] * dual[r] for r in range(3))
                   for col in columns]

    reconstructed = [
        sum(columns[j][r] * weights[j] for j in range(k))
        for r in range(3)
    ]
    if max(abs(reconstructed[r] - target[r]) for r in range(3)) > tolerance * 100:
        return None
    if min(weights) < -tolerance:
        return None
    weights = [0.0 if -tolerance <= w < 0.0 else w for w in weights]
    total = sum(weights)
    if total <= 0:
        return None
    # Normalize only round-off drift, then recheck exact equilibrium.
    weights = [w / total for w in weights]
    reconstructed = [
        sum(columns[j][r] * weights[j] for j in range(k))
        for r in range(3)
    ]
    if max(abs(reconstructed[r] - target[r]) for r in range(3)) > tolerance * 100:
        return None
    return weights


def solve_vertical_contact_equilibrium(
    contacts, com_xy_m, mass_kg, gravity_m_s2=9.80665,
    tolerance_n=1e-8, geometry_tolerance=1e-12
):
    """Solve 3–6 horizontal-plane vertical reactions using explicit min-norm sharing."""
    if not isinstance(contacts, list) or not 3 <= len(contacts) <= 6:
        raise ValueError("Between three and six contacts are required.")
    mass = _finite(mass_kg, "mass_kg")
    gravity = _finite(gravity_m_s2, "gravity_m_s2")
    tol_n = _finite(tolerance_n, "tolerance_n")
    geom_tol = _finite(geometry_tolerance, "geometry_tolerance")
    if mass <= 0 or gravity <= 0 or tol_n <= 0 or geom_tol <= 0:
        raise ValueError("mass, gravity and tolerances must be > 0.")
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
    if len(set(ids)) != len(ids):
        raise ValueError("Contact IDs must be unique.")

    # Translate the geometry to the first contact before solving. This keeps
    # the linear algebra invariant to a large arbitrary world-frame offset.
    origin = points[0]
    local_points = [(p[0] - origin[0], p[1] - origin[1]) for p in points]
    local_com = (com[0] - origin[0], com[1] - origin[1])
    extent = max(
        max(p[0] for p in local_points) - min(p[0] for p in local_points),
        max(p[1] for p in local_points) - min(p[1] for p in local_points)
    )
    if extent <= 0:
        raise ValueError("Contact geometry is collinear or degenerate.")
    area_scale = extent * extent
    non_collinear = False
    for i, j, k in itertools.combinations(range(len(local_points)), 3):
        a, b, c = local_points[i], local_points[j], local_points[k]
        cross = ((b[0]-a[0])*(c[1]-a[1])
                 - (b[1]-a[1])*(c[0]-a[0]))
        if abs(cross) > geom_tol * area_scale:
            non_collinear = True
            break
    if not non_collinear:
        raise ValueError("Contact geometry is collinear or degenerate.")

    target = (1.0, local_com[1], local_com[0])
    best = None
    best_objective = math.inf
    # Exhaustive active-set enumeration is bounded: at most 63 subsets.
    for size in range(1, len(points) + 1):
        for subset in itertools.combinations(range(len(points)), size):
            candidate = _candidate_for_subset(local_points, target, subset, geom_tol)
            if candidate is None:
                continue
            objective = sum(w*w for w in candidate)
            if objective < best_objective - geom_tol:
                full = [0.0] * len(points)
                for index, weight in zip(subset, candidate):
                    full[index] = weight
                best, best_objective = full, objective

    if best is None:
        raise ValueError(
            "No nonnegative vertical reaction distribution satisfies equilibrium; "
            "the CoM projection may lie outside the support polygon."
        )

    total = mass * gravity
    reactions = [weight * total for weight in best]
    force_residual = sum(reactions) - total
    # Evaluate moments in the translated local frame to avoid cancellation
    # from large arbitrary world-coordinate offsets.
    moment_x_residual = sum(
        reactions[i] * local_points[i][1] for i in range(len(points))
    ) - total * local_com[1]
    moment_y_residual = sum(
        reactions[i] * local_points[i][0] for i in range(len(points))
    ) - total * local_com[0]
    residuals = {
        "vertical_force_n": force_residual,
        "moment_x_n_m": moment_x_residual,
        "moment_y_n_m": moment_y_residual
    }
    if max(abs(v) for v in residuals.values()) > tol_n * max(1.0, extent):
        raise ArithmeticError("Computed reaction distribution exceeds residual tolerance.")

    return {
        "model": "multi_contact_vertical_static_equilibrium_minimum_norm",
        "status": "FEASIBLE_UNDER_MODEL",
        "load_sharing_rule": (
            "Among all nonnegative reaction vectors satisfying vertical force "
            "and moment equilibrium, select the vector minimizing sum((N_i/(m*g))^2)."
        ),
        "assumptions": {
            "rigid_body": True,
            "three_to_six_point_contacts": True,
            "common_horizontal_contact_plane": True,
            "vertical_reactions_only": True,
            "unilateral_normal_reactions": True,
            "friction_modeled": False,
            "compliance_or_stiffness_modeled": False,
            "dynamic_effects_modeled": False
        },
        "inputs": {
            "mass_kg": mass, "gravity_m_s2": gravity,
            "com_xy_m": list(com),
            "contacts": [
                {"id": ids[i], "xy_m": list(points[i])}
                for i in range(len(points))
            ]
        },
        "contact_reactions": [
            {
                "id": ids[i],
                "normal_reaction_n": reactions[i],
                "normalized_load_fraction": best[i],
                "active_unilateral_contact": reactions[i] > tol_n
            }
            for i in range(len(points))
        ],
        "load_sharing_objective": best_objective,
        "equilibrium_residuals": residuals,
        "moment_residual_reference_xy_m": list(origin),
        "minimum_reaction_n": min(reactions),
        "limitations": [
            "Vertical static equilibrium only, on one common horizontal contact plane.",
            "Minimum-norm load sharing is a mathematical selection rule, not a stiffness or compliance model.",
            "No tangential forces, friction-cone feasibility or inclined terrain.",
            "No impact, gait transition, acceleration or dynamic effects.",
            "No joint torque, actuator, structural, stability-margin or physical-feasibility result."
        ]
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--config", required=True, type=Path)
    parser.add_argument("--out", required=True, type=Path)
    args = parser.parse_args()
    data = json.loads(args.config.read_text(encoding="utf-8"))
    result = solve_vertical_contact_equilibrium(
        data.get("contacts"), data.get("com_xy_m"), data.get("mass_kg"),
        data.get("gravity_m_s2", 9.80665),
        data.get("tolerance_n", 1e-8),
        data.get("geometry_tolerance", 1e-12)
    )
    args.out.parent.mkdir(parents=True, exist_ok=True)
    args.out.write_text(json.dumps(result, indent=2) + "\n", encoding="utf-8")
    print(f"{result['status']}: wrote equilibrium report to {args.out}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
