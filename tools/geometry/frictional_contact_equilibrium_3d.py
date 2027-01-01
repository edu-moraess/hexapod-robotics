#!/usr/bin/env python3
"""Static 3D contact equilibrium with unilateral forces and an inscribed friction polygon.

The solver projects the origin onto the intersection of the equilibrium affine
space and linear half-spaces using Dykstra's algorithm. This computes the
minimum Euclidean norm in contact-local force coordinates when convergence is
achieved. Non-convergence is INDETERMINATE, never silently called infeasible.
"""
from __future__ import annotations

import argparse
import json
import math
from pathlib import Path

MODEL = "three_dimensional_frictional_contact_static_equilibrium"
MODEL_VERSION = "1.0"
FRICTION_FACETS = 8


def _finite(value, name):
    try:
        result = float(value)
    except (TypeError, ValueError) as exc:
        raise ValueError(f"{name} must be numeric.") from exc
    if not math.isfinite(result):
        raise ValueError(f"{name} must be finite.")
    return result


def _vector(value, name):
    if not isinstance(value, (list, tuple)) or len(value) != 3:
        raise ValueError(f"{name} must contain exactly three numbers.")
    return [_finite(value[i], f"{name}[{i}]") for i in range(3)]


def _dot(a, b):
    return sum(x * y for x, y in zip(a, b))


def _norm(a):
    return math.sqrt(_dot(a, a))


def _cross(a, b):
    return [a[1]*b[2] - a[2]*b[1],
            a[2]*b[0] - a[0]*b[2],
            a[0]*b[1] - a[1]*b[0]]


def _sub(a, b):
    return [x-y for x, y in zip(a, b)]


def _add_scaled(a, b, scale):
    return [x + scale*y for x, y in zip(a, b)]


def _validate_inputs(data):
    if not isinstance(data, dict):
        raise ValueError("Input document must be an object.")
    if data.get("schema_version") != "1.0":
        raise ValueError("schema_version must be '1.0'.")
    mass = _finite(data.get("mass_kg"), "mass_kg")
    if mass <= 0:
        raise ValueError("mass_kg must be > 0.")
    com = _vector(data.get("com_world_m"), "com_world_m")
    gravity = _vector(data.get("gravity_world_m_s2"), "gravity_world_m_s2")
    if _norm(gravity) <= 1e-12:
        raise ValueError("gravity_world_m_s2 must be nonzero.")
    provenance = data.get("provenance")
    if not isinstance(provenance, dict):
        raise ValueError("provenance must be an object.")
    if not isinstance(provenance.get("revision"), str) or not provenance["revision"].strip():
        raise ValueError("provenance.revision must be a non-empty string.")
    if not isinstance(provenance.get("source"), str) or not provenance["source"].strip():
        raise ValueError("provenance.source must be a non-empty string.")
    contacts = data.get("contacts")
    if not isinstance(contacts, list) or not 3 <= len(contacts) <= 6:
        raise ValueError("Between three and six active contacts are required.")
    settings = data.get("solver")
    if not isinstance(settings, dict):
        raise ValueError("solver settings are required.")
    feasibility_tol = _finite(settings.get("feasibility_tolerance"), "solver.feasibility_tolerance")
    step_tol = _finite(settings.get("step_tolerance"), "solver.step_tolerance")
    rank_tol = _finite(settings.get("rank_tolerance"), "solver.rank_tolerance")
    max_iterations = settings.get("max_iterations")
    if any(v <= 0 for v in (feasibility_tol, step_tol, rank_tol)):
        raise ValueError("All solver tolerances must be positive.")
    if isinstance(max_iterations, bool) or not isinstance(max_iterations, int) or max_iterations < 1:
        raise ValueError("solver.max_iterations must be a positive integer.")

    ids = set()
    parsed = []
    for index, item in enumerate(contacts):
        prefix = f"contacts[{index}]"
        if not isinstance(item, dict):
            raise ValueError(f"{prefix} must be an object.")
        cid = item.get("id")
        if not isinstance(cid, str) or not cid.strip() or cid in ids:
            raise ValueError(f"{prefix}.id must be unique and non-empty.")
        ids.add(cid)
        point = _vector(item.get("point_world_m"), f"{prefix}.point_world_m")
        normal = _vector(item.get("normal_world"), f"{prefix}.normal_world")
        tangent_u = _vector(item.get("tangent_u_world"), f"{prefix}.tangent_u_world")
        tangent_v = _vector(item.get("tangent_v_world"), f"{prefix}.tangent_v_world")
        mu = _finite(item.get("mu"), f"{prefix}.mu")
        if mu < 0:
            raise ValueError(f"{prefix}.mu must be >= 0.")
        for name, vec in (("normal", normal), ("tangent_u", tangent_u), ("tangent_v", tangent_v)):
            if abs(_norm(vec) - 1.0) > 1e-8:
                raise ValueError(f"{prefix}.{name} must be unit length; malformed bases are not normalized.")
        if max(abs(_dot(normal, tangent_u)), abs(_dot(normal, tangent_v)),
               abs(_dot(tangent_u, tangent_v))) > 1e-8:
            raise ValueError(f"{prefix} contact basis must be orthogonal.")
        handed = _cross(tangent_u, tangent_v)
        if _norm(_sub(handed, normal)) > 1e-8:
            raise ValueError(f"{prefix} basis must be right-handed: u cross v = n.")
        if item.get("state") != "active":
            raise ValueError(f"{prefix} must be active; swing/transition contacts are unsupported.")
        parsed.append({"id": cid, "point": point, "n": normal, "u": tangent_u,
                       "v": tangent_v, "mu": mu})
    return mass, com, gravity, parsed, provenance, feasibility_tol, step_tol, rank_tol, max_iterations


def _project_affine_basis(matrix, rhs, rank_tolerance, consistency_tolerance):
    """Modified Gram-Schmidt row reduction; returns orthonormal equations q.x=beta."""
    basis, offsets = [], []
    # Rank decisions depend on the coefficient matrix, not on load magnitude.
    scale = max(1.0, *(_norm(row) for row in matrix))
    for original, original_rhs in zip(matrix, rhs):
        row = list(original)
        value = original_rhs
        for q, beta in zip(basis, offsets):
            coefficient = _dot(row, q)
            row = _add_scaled(row, q, -coefficient)
            value -= coefficient * beta
        length = _norm(row)
        if length <= rank_tolerance * scale:
            if abs(value) > consistency_tolerance * max(1.0, abs(original_rhs), scale):
                return None, "Inconsistent equilibrium equalities: no exact affine solution."
            continue
        basis.append([v / length for v in row])
        offsets.append(value / length)
    return (basis, offsets), None


def _project_halfspace(point, normal, bound):
    violation = _dot(normal, point) - bound
    norm_sq = _dot(normal, normal)
    if violation > 0.0 and norm_sq > 0.0:
        return _add_scaled(point, normal, -violation / norm_sq)
    return point[:]


def _solve_dykstra(matrix, rhs, inequalities, feasibility_tol, step_tol,
                    rank_tol, max_iterations):
    affine, error = _project_affine_basis(matrix, rhs, rank_tol, feasibility_tol)
    if error:
        return {"status": "INFEASIBLE_UNDER_MODEL", "termination_reason": error,
                "iterations": 0}
    basis, offsets = affine
    dimension = len(matrix[0])
    x = [0.0] * dimension
    correction_affine = [0.0] * dimension
    corrections = [[0.0] * dimension for _ in inequalities]

    def project_affine(point):
        result = point[:]
        for q, beta in zip(basis, offsets):
            result = _add_scaled(result, q, beta - _dot(q, result))
        return result

    for iteration in range(1, max_iterations + 1):
        previous_cycle = x[:]
        y = _add_scaled(x, correction_affine, 1.0)
        projected = project_affine(y)
        correction_affine = _sub(y, projected)
        x = projected
        for j, (normal, bound) in enumerate(inequalities):
            y = _add_scaled(x, corrections[j], 1.0)
            projected = _project_halfspace(y, normal, bound)
            corrections[j] = _sub(y, projected)
            x = projected

        eq_residual = max((abs(_dot(q, x) - beta)
                           for q, beta in zip(basis, offsets)), default=0.0)
        ineq_residual = max((max(0.0, _dot(a, x) - b)
                             for a, b in inequalities), default=0.0)
        step = _norm(_sub(x, previous_cycle))
        correction_sum = correction_affine[:]
        for correction in corrections:
            correction_sum = _add_scaled(correction_sum, correction, 1.0)
        optimality_residual = _norm(_add_scaled(x, correction_sum, 1.0))
        if (max(eq_residual, ineq_residual) <= feasibility_tol
                and step <= step_tol and optimality_residual <= step_tol):
            return {"status": "FEASIBLE_UNDER_MODEL", "x": x,
                    "iterations": iteration, "equality_residual": eq_residual,
                    "inequality_violation": ineq_residual,
                    "step_norm": step, "optimality_residual": optimality_residual,
                    "termination_reason": "Dykstra feasibility and projection optimality checks converged."}
    return {"status": "SOLVER_INDETERMINATE", "iterations": max_iterations,
            "equality_residual": eq_residual, "inequality_violation": ineq_residual,
            "step_norm": step, "optimality_residual": optimality_residual,
            "termination_reason": "Maximum iterations reached without certified convergence."}


def solve_frictional_contact_equilibrium(data):
    mass, com, gravity, contacts, provenance, feasibility_tol, step_tol, rank_tol, max_iterations = _validate_inputs(data)
    count = len(contacts)
    dimension = 3 * count
    equality = [[0.0] * dimension for _ in range(6)]
    rhs = [-mass * gravity[0], -mass * gravity[1], -mass * gravity[2], 0.0, 0.0, 0.0]
    inequalities = []
    for i, contact in enumerate(contacts):
        offset = 3 * i
        point_arm = _sub(contact["point"], com)
        for local_index, direction in enumerate((contact["n"], contact["u"], contact["v"])):
            col = offset + local_index
            for axis in range(3):
                equality[axis][col] = direction[axis]
                equality[axis + 3][col] = _cross(point_arm, direction)[axis]
        # Unilateral normal force: -N <= 0.
        unilateral = [0.0] * dimension
        unilateral[offset] = -1.0
        inequalities.append((unilateral, 0.0))
        # Inscribed regular 8-gon: d_k.T T <= mu*cos(pi/8)*N.
        for facet in range(FRICTION_FACETS):
            theta = 2.0 * math.pi * facet / FRICTION_FACETS
            row = [0.0] * dimension
            row[offset] = -contact["mu"] * math.cos(math.pi / FRICTION_FACETS)
            row[offset + 1] = math.cos(theta)
            row[offset + 2] = math.sin(theta)
            inequalities.append((row, 0.0))

    solved = _solve_dykstra(equality, rhs, inequalities, feasibility_tol,
                            step_tol, rank_tol, max_iterations)
    base = {
        "model": MODEL, "model_version": MODEL_VERSION,
        "solver": "Dykstra cyclic projections onto affine equalities and halfspaces",
        "objective": "minimize 0.5 * sum_i (N_i^2 + T_u_i^2 + T_v_i^2)",
        "objective_interpretation": "Mathematical minimum-norm selection only; not physical compliance or stiffness.",
        "friction_model": {"type": "regular_inscribed_polygon", "facets": FRICTION_FACETS,
                           "conservative_inner_approximation": True},
        "units": {"position": "m", "force": "N", "moment": "N m", "mass": "kg",
                  "gravity": "m/s^2", "friction_coefficient": "dimensionless"},
        "frames": {"world": "right-handed", "contact_basis": "u cross v = n",
                   "normal_direction": "terrain toward robot"},
        "provenance": provenance,
        "inputs": data,
        "limitations": [
            "Static rigid-body point-contact model only.",
            "Eight-facet inscribed friction polygon is conservative, not the exact circular Coulomb cone.",
            "Minimum-norm force selection is not a contact compliance or stiffness model.",
            "No dynamics, impacts, contact transitions, external wrenches, finite foot patches, soil mechanics, actuator torque, structural stress, or physical validation."
        ]
    }
    base.update({k: v for k, v in solved.items() if k != "x"})
    if solved["status"] != "FEASIBLE_UNDER_MODEL":
        return base

    x = solved["x"]
    reactions = []
    total_force = [0.0, 0.0, 0.0]
    total_moment = [0.0, 0.0, 0.0]
    objective = 0.0
    for i, contact in enumerate(contacts):
        normal_force, tangent_u, tangent_v = x[3*i:3*i+3]
        force = [normal_force*contact["n"][j] +
                 tangent_u*contact["u"][j] + tangent_v*contact["v"][j]
                 for j in range(3)]
        total_force = _add_scaled(total_force, force, 1.0)
        moment = _cross(_sub(contact["point"], com), force)
        total_moment = _add_scaled(total_moment, moment, 1.0)
        objective += 0.5 * (normal_force**2 + tangent_u**2 + tangent_v**2)
        denom = contact["mu"] * math.cos(math.pi / FRICTION_FACETS) * normal_force
        facet_load = max(math.cos(2*math.pi*k/FRICTION_FACETS)*tangent_u +
                         math.sin(2*math.pi*k/FRICTION_FACETS)*tangent_v
                         for k in range(FRICTION_FACETS))
        utilization = (0.0 if abs(facet_load) <= feasibility_tol else
                       (math.inf if denom <= feasibility_tol else facet_load / denom))
        reactions.append({
            "id": contact["id"], "normal_force_n": normal_force,
            "tangential_force_u_n": tangent_u, "tangential_force_v_n": tangent_v,
            "force_world_n": force, "friction_polygon_utilization": utilization,
            "active_unilateral_contact": normal_force > feasibility_tol
        })
    total_force = _add_scaled(total_force, gravity, mass)
    residuals = {"force_world_n": total_force, "moment_world_n_m": total_moment,
                 "force_norm_n": _norm(total_force), "moment_norm_n_m": _norm(total_moment)}
    base.update({"objective_value": objective, "contact_reactions": reactions,
                 "equilibrium_residuals": residuals})
    return base


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--input", required=True, help="Input JSON file.")
    parser.add_argument("--output", help="Optional output JSON file.")
    args = parser.parse_args()
    data = json.loads(Path(args.input).read_text(encoding="utf-8"))
    result = solve_frictional_contact_equilibrium(data)
    rendered = json.dumps(result, indent=2, sort_keys=True, allow_nan=False)
    if args.output:
        Path(args.output).write_text(rendered + "\n", encoding="utf-8")
    print(rendered)
    return 0 if result["status"] == "FEASIBLE_UNDER_MODEL" else 2


if __name__ == "__main__":
    raise SystemExit(main())
