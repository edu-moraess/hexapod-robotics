import copy
import math
import unittest

from frictional_contact_equilibrium_3d import solve_frictional_contact_equilibrium


def _contact(contact_id, point, normal=(0.0, 0.0, 1.0),
             tangent_u=(1.0, 0.0, 0.0), tangent_v=(0.0, 1.0, 0.0),
             mu=0.0):
    return {
        "id": contact_id, "point_world_m": list(point),
        "normal_world": list(normal), "tangent_u_world": list(tangent_u),
        "tangent_v_world": list(tangent_v), "mu": mu, "state": "active"
    }


def _base(contacts, gravity=(0.0, 0.0, -9.81), com=(0.0, 0.0, 0.0), mu=0.0):
    return {
        "schema_version": "1.0", "mass_kg": 2.0,
        "com_world_m": list(com), "gravity_world_m_s2": list(gravity),
        "provenance": {"source": "synthetic unit-test fixture", "revision": "TEST-ONLY"},
        "solver": {"feasibility_tolerance": 1e-8, "step_tolerance": 1e-9,
                   "rank_tolerance": 1e-12, "max_iterations": 100000},
        "contacts": contacts
    }


def _flat_triangle(mu=0.0):
    return [
        _contact("A", (-1.0, -1.0, 0.0), mu=mu),
        _contact("B", (1.0, -1.0, 0.0), mu=mu),
        _contact("C", (0.0, 2.0, 0.0), mu=mu)
    ]


def _sloped_triangle(angle, mu):
    n = (math.sin(angle), 0.0, math.cos(angle))
    u = (math.cos(angle), 0.0, -math.sin(angle))
    v = (0.0, 1.0, 0.0)
    uv_points = [(-1.0, -1.0), (1.0, -1.0), (0.0, 2.0)]
    points = [
        tuple(a*u[j] + b*v[j] for j in range(3))
        for a, b in uv_points
    ]
    return [_contact(chr(65+i), points[i], n, u, v, mu) for i in range(3)]


class FrictionalContactEquilibrium3DTests(unittest.TestCase):
    def assert_feasible_residuals(self, result):
        self.assertEqual(result["status"], "FEASIBLE_UNDER_MODEL", result)
        residuals = result["equilibrium_residuals"]
        self.assertLess(residuals["force_norm_n"], 1e-6)
        self.assertLess(residuals["moment_norm_n_m"], 1e-6)

    def test_flat_three_contact_matches_vertical_equal_share_case(self):
        result = solve_frictional_contact_equilibrium(_base(_flat_triangle()))
        self.assert_feasible_residuals(result)
        for contact in result["contact_reactions"]:
            self.assertAlmostEqual(contact["normal_force_n"], 2*9.81/3, places=5)
            self.assertAlmostEqual(contact["tangential_force_u_n"], 0.0, places=6)
            self.assertAlmostEqual(contact["tangential_force_v_n"], 0.0, places=6)

    def test_inclined_plane_has_analytic_normal_and_tangent_reactions(self):
        angle = math.radians(10.0)
        result = solve_frictional_contact_equilibrium(
            _base(_sloped_triangle(angle, mu=0.5)))
        self.assert_feasible_residuals(result)
        expected_n = 2*9.81*math.cos(angle)/3
        expected_t = -2*9.81*math.sin(angle)/3
        for contact in result["contact_reactions"]:
            self.assertAlmostEqual(contact["normal_force_n"], expected_n, places=5)
            self.assertAlmostEqual(contact["tangential_force_u_n"], expected_t, places=5)
            self.assertAlmostEqual(contact["tangential_force_v_n"], 0.0, places=5)

    def test_zero_friction_required_tangential_reaction_is_not_called_feasible(self):
        angle = math.radians(10.0)
        data = _base(_sloped_triangle(angle, mu=0.0))
        data["solver"]["max_iterations"] = 1000
        result = solve_frictional_contact_equilibrium(data)
        # Dykstra does not provide a Farkas certificate for this inequality
        # infeasibility, so the honest result is indeterminate, not infeasible.
        self.assertEqual(result["status"], "SOLVER_INDETERMINATE")

    def test_exact_inscribed_polygon_boundary_is_feasible(self):
        angle = math.radians(8.0)
        mu = math.tan(angle) / math.cos(math.pi/8)
        result = solve_frictional_contact_equilibrium(
            _base(_sloped_triangle(angle, mu=mu)))
        self.assert_feasible_residuals(result)
        self.assertTrue(all(
            abs(item["friction_polygon_utilization"] - 1.0) < 1e-5
            for item in result["contact_reactions"]
        ))

    def test_just_outside_inscribed_polygon_is_not_reported_feasible(self):
        angle = math.radians(8.0)
        mu = math.tan(angle) / math.cos(math.pi/8) * 0.999
        result = solve_frictional_contact_equilibrium(
            _base(_sloped_triangle(angle, mu=mu)))
        self.assertNotEqual(result["status"], "FEASIBLE_UNDER_MODEL")
        self.assertIn(result["status"], {"SOLVER_INDETERMINATE", "INFEASIBLE_UNDER_MODEL"})

    def test_six_contacts_redundant_symmetric_minimum_norm(self):
        contacts = []
        for i in range(6):
            angle = i*math.pi/3
            contacts.append(_contact(
                f"L{i+1}", (math.cos(angle), math.sin(angle), 0.0), mu=0.0))
        result = solve_frictional_contact_equilibrium(_base(contacts))
        self.assert_feasible_residuals(result)
        for item in result["contact_reactions"]:
            self.assertAlmostEqual(item["normal_force_n"], 2*9.81/6, places=5)

    def test_world_translation_does_not_change_contact_forces(self):
        base = _base(_flat_triangle())
        translated = copy.deepcopy(base)
        shift = (1234.5, -987.25, 41.0)
        translated["com_world_m"] = [base["com_world_m"][i]+shift[i] for i in range(3)]
        for contact in translated["contacts"]:
            contact["point_world_m"] = [
                contact["point_world_m"][i]+shift[i] for i in range(3)]
        first = solve_frictional_contact_equilibrium(base)
        second = solve_frictional_contact_equilibrium(translated)
        self.assert_feasible_residuals(first)
        self.assert_feasible_residuals(second)
        for a, b in zip(first["contact_reactions"], second["contact_reactions"]):
            for key in ("normal_force_n", "tangential_force_u_n", "tangential_force_v_n"):
                self.assertAlmostEqual(a[key], b[key], places=6)

    def test_rigid_world_rotation_preserves_solution(self):
        base = _base(_flat_triangle(mu=0.2))
        angle = 0.63
        ca, sa = math.cos(angle), math.sin(angle)
        def rotate(vec):
            return [ca*vec[0]-sa*vec[1], sa*vec[0]+ca*vec[1], vec[2]]
        rotated = copy.deepcopy(base)
        rotated["com_world_m"] = rotate(base["com_world_m"])
        rotated["gravity_world_m_s2"] = rotate(base["gravity_world_m_s2"])
        for contact in rotated["contacts"]:
            for key in ("point_world_m", "normal_world", "tangent_u_world", "tangent_v_world"):
                contact[key] = rotate(contact[key])
        first = solve_frictional_contact_equilibrium(base)
        second = solve_frictional_contact_equilibrium(rotated)
        self.assert_feasible_residuals(first)
        self.assert_feasible_residuals(second)
        a = {x["id"]: x["force_world_n"] for x in first["contact_reactions"]}
        b = {x["id"]: x["force_world_n"] for x in second["contact_reactions"]}
        for cid in a:
            expected = rotate(a[cid])
            for x, y in zip(expected, b[cid]):
                self.assertAlmostEqual(x, y, places=5)

    def test_contact_order_permutation_preserves_physical_solution(self):
        base = _base(_flat_triangle(mu=0.2))
        permuted = copy.deepcopy(base)
        permuted["contacts"] = list(reversed(permuted["contacts"]))
        first = solve_frictional_contact_equilibrium(base)
        second = solve_frictional_contact_equilibrium(permuted)
        self.assert_feasible_residuals(first)
        self.assert_feasible_residuals(second)
        a = {x["id"]: x["force_world_n"] for x in first["contact_reactions"]}
        b = {x["id"]: x["force_world_n"] for x in second["contact_reactions"]}
        for cid in a:
            for x, y in zip(a[cid], b[cid]):
                self.assertAlmostEqual(x, y, places=5)

    def test_invalid_basis_is_rejected_not_silently_normalized(self):
        data = _base(_flat_triangle())
        data["contacts"][0]["normal_world"] = [0.0, 0.0, 2.0]
        with self.assertRaisesRegex(ValueError, "unit length"):
            solve_frictional_contact_equilibrium(data)

    def test_left_handed_basis_is_rejected(self):
        data = _base(_flat_triangle())
        data["contacts"][0]["tangent_v_world"] = [0.0, -1.0, 0.0]
        with self.assertRaisesRegex(ValueError, "right-handed"):
            solve_frictional_contact_equilibrium(data)

    def test_missing_provenance_is_rejected(self):
        data = _base(_flat_triangle())
        data["provenance"] = {"source": "synthetic"}
        with self.assertRaisesRegex(ValueError, "revision"):
            solve_frictional_contact_equilibrium(data)

    def test_duplicate_contact_ids_are_rejected(self):
        data = _base(_flat_triangle())
        data["contacts"][1]["id"] = "A"
        with self.assertRaisesRegex(ValueError, "unique"):
            solve_frictional_contact_equilibrium(data)

    def test_contact_state_must_be_explicit(self):
        data = _base(_flat_triangle())
        del data["contacts"][0]["state"]
        with self.assertRaisesRegex(ValueError, "must be active"):
            solve_frictional_contact_equilibrium(data)

    def test_provenance_fields_must_be_strings(self):
        data = _base(_flat_triangle())
        data["provenance"]["revision"] = None
        with self.assertRaisesRegex(ValueError, "revision must be a non-empty string"):
            solve_frictional_contact_equilibrium(data)

    def test_swing_contact_is_rejected(self):
        data = _base(_flat_triangle())
        data["contacts"][0]["state"] = "swing"
        with self.assertRaisesRegex(ValueError, "must be active"):
            solve_frictional_contact_equilibrium(data)

    def test_collinear_contacts_with_off_line_com_are_infeasible(self):
        contacts = [
            _contact("A", (-1.0, 0.0, 0.0)),
            _contact("B", (0.0, 0.0, 0.0)),
            _contact("C", (1.0, 0.0, 0.0))
        ]
        result = solve_frictional_contact_equilibrium(
            _base(contacts, com=(0.0, 0.25, 0.0)))
        self.assertEqual(result["status"], "INFEASIBLE_UNDER_MODEL")

    def test_iteration_limit_returns_indeterminate_not_feasible(self):
        data = _base(_flat_triangle())
        data["solver"]["max_iterations"] = 1
        result = solve_frictional_contact_equilibrium(data)
        self.assertEqual(result["status"], "SOLVER_INDETERMINATE")

    def test_lateral_gravity_blocked_by_zero_friction_remains_indeterminate(self):
        data = _base(_flat_triangle(), gravity=(1.0, 0.0, -9.81))
        data["solver"]["max_iterations"] = 1000
        result = solve_frictional_contact_equilibrium(data)
        # The affine equalities admit tangential reactions, but zero-friction
        # half-spaces prohibit them. No inequality-infeasibility certificate
        # is implemented, so do not overstate this as proven infeasible.
        self.assertEqual(result["status"], "SOLVER_INDETERMINATE")

    def test_synthetic_fixture_is_explicitly_not_project_data(self):
        data = _base(_flat_triangle())
        self.assertEqual(data["provenance"]["revision"], "TEST-ONLY")
        result = solve_frictional_contact_equilibrium(data)
        self.assertEqual(result["provenance"]["source"], "synthetic unit-test fixture")


if __name__ == "__main__":
    unittest.main()
