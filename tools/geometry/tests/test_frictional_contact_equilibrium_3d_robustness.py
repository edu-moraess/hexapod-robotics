"""Numerical robustness regressions for the 3D frictional contact solver.

All fixtures are synthetic and dimensionally explicit. These tests do not
represent released robot geometry, measured mass, or terrain properties.
"""
import copy
import math
import unittest

from frictional_contact_equilibrium_3d import solve_frictional_contact_equilibrium


def contact(cid, point, mu=0.0):
    return {
        "id": cid,
        "point_world_m": list(point),
        "normal_world": [0.0, 0.0, 1.0],
        "tangent_u_world": [1.0, 0.0, 0.0],
        "tangent_v_world": [0.0, 1.0, 0.0],
        "mu": mu,
        "state": "active",
    }


def fixture(scale=1.0, mass=2.0):
    points = [(-1.0, -1.0, 0.0), (1.0, -1.0, 0.0), (0.0, 2.0, 0.0)]
    return {
        "schema_version": "1.0",
        "mass_kg": mass,
        "com_world_m": [0.0, 0.0, 0.0],
        "gravity_world_m_s2": [0.0, 0.0, -9.81],
        "provenance": {
            "source": "synthetic numerical robustness fixture",
            "revision": "TEST-ONLY",
        },
        "solver": {
            "feasibility_tolerance": 1e-8,
            "step_tolerance": 1e-9,
            "rank_tolerance": 1e-12,
            "max_iterations": 100000,
        },
        "contacts": [
            contact(chr(65 + i), tuple(scale * value for value in point))
            for i, point in enumerate(points)
        ],
    }


class FrictionalContactEquilibrium3DRobustnessTests(unittest.TestCase):
    def assert_feasible(self, result):
        self.assertEqual(result["status"], "FEASIBLE_UNDER_MODEL", result)
        residuals = result["equilibrium_residuals"]
        self.assertLess(residuals["force_norm_n"], 1e-6)
        self.assertLess(residuals["moment_norm_n_m"], 1e-6)

    def reactions_by_id(self, result):
        return {
            item["id"]: item["force_world_n"]
            for item in result["contact_reactions"]
        }

    def test_uniform_geometry_scaling_preserves_reaction_forces(self):
        baseline = solve_frictional_contact_equilibrium(fixture(1.0))
        self.assert_feasible(baseline)
        baseline_forces = self.reactions_by_id(baseline)

        for scale in (1e-3, 1e3):
            with self.subTest(geometry_scale=scale):
                result = solve_frictional_contact_equilibrium(fixture(scale))
                self.assert_feasible(result)
                forces = self.reactions_by_id(result)
                for cid in baseline_forces:
                    for actual, expected in zip(forces[cid], baseline_forces[cid]):
                        self.assertAlmostEqual(actual, expected, delta=1e-5)

    def test_mass_scaling_scales_all_contact_forces_linearly(self):
        baseline = solve_frictional_contact_equilibrium(fixture(mass=2.0))
        scaled = solve_frictional_contact_equilibrium(fixture(mass=14.0))
        self.assert_feasible(baseline)
        self.assert_feasible(scaled)
        first = self.reactions_by_id(baseline)
        second = self.reactions_by_id(scaled)
        for cid in first:
            for actual, expected in zip(second[cid], first[cid]):
                self.assertAlmostEqual(actual, 7.0 * expected, delta=1e-5)

    def test_tighter_tolerances_preserve_solution_within_declared_residuals(self):
        data = fixture()
        data["solver"]["feasibility_tolerance"] = 1e-10
        data["solver"]["step_tolerance"] = 1e-11
        result = solve_frictional_contact_equilibrium(data)
        self.assert_feasible(result)
        self.assertLessEqual(result["equality_residual"], 1e-10)
        self.assertLessEqual(result["inequality_violation"], 1e-10)
        self.assertLessEqual(result["step_norm"], 1e-11)
        self.assertLessEqual(result["optimality_residual"], 1e-11)

    def test_nearly_collinear_support_does_not_accept_com_outside_support(self):
        data = fixture()
        epsilon = 1e-7
        data["contacts"] = [
            contact("A", (-1.0, 0.0, 0.0)),
            contact("B", (1.0, 0.0, 0.0)),
            contact("C", (0.0, epsilon, 0.0)),
        ]
        data["com_world_m"] = [0.0, 2.0 * epsilon, 0.0]
        result = solve_frictional_contact_equilibrium(data)
        self.assertNotEqual(result["status"], "FEASIBLE_UNDER_MODEL")
        self.assertIn(
            result["status"],
            {"INFEASIBLE_UNDER_MODEL", "SOLVER_INDETERMINATE"},
        )

    def test_solver_reports_indeterminate_when_iteration_budget_is_insufficient(self):
        data = fixture()
        data["solver"]["max_iterations"] = 1
        result = solve_frictional_contact_equilibrium(data)
        self.assertEqual(result["status"], "SOLVER_INDETERMINATE")
        self.assertNotIn("contact_reactions", result)


if __name__ == "__main__":
    unittest.main()
