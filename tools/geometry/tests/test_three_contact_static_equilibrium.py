import math
import unittest
from three_contact_static_equilibrium import solve_three_contact_vertical

TRIANGLE = [
    {"id": "A", "xy_m": [0.0, 0.0]},
    {"id": "B", "xy_m": [1.0, 0.0]},
    {"id": "C", "xy_m": [0.0, 1.0]},
]

class ThreeContactStaticEquilibriumTests(unittest.TestCase):
    def test_centroid_equal_reactions_and_equilibrium(self):
        r = solve_three_contact_vertical(TRIANGLE, (1/3, 1/3), 6.0)
        self.assertEqual(r["status"], "FEASIBLE_UNDER_MODEL")
        for c in r["contact_reactions"]:
            self.assertAlmostEqual(c["normal_reaction_n"], 6*9.80665/3)
        for value in r["equilibrium_residuals"].values():
            self.assertAlmostEqual(value, 0.0)

    def test_off_centre_com_changes_reactions(self):
        r = solve_three_contact_vertical(TRIANGLE, (0.5, 0.25), 2.0)
        n = {c["id"]: c["normal_reaction_n"] for c in r["contact_reactions"]}
        self.assertAlmostEqual(n["A"], 0.25*2*9.80665)
        self.assertAlmostEqual(n["B"], 0.50*2*9.80665)
        self.assertAlmostEqual(n["C"], 0.25*2*9.80665)

    def test_com_outside_support_is_unilateral_infeasible(self):
        r = solve_three_contact_vertical(TRIANGLE, (1.2, 0.2), 1.0)
        self.assertEqual(r["status"], "INFEASIBLE_UNDER_MODEL")
        self.assertLess(r["minimum_reaction_n"], 0)

    def test_rejects_four_contacts(self):
        with self.assertRaises(ValueError):
            solve_three_contact_vertical(TRIANGLE+[{"id":"D","xy_m":[1,1]}], (0.2,0.2), 1)

    def test_rejects_collinear_contacts(self):
        pts = [{"id":"A","xy_m":[0,0]}, {"id":"B","xy_m":[1,0]}, {"id":"C","xy_m":[2,0]}]
        with self.assertRaises(ValueError):
            solve_three_contact_vertical(pts, (1,1), 1)

    def test_rejects_duplicate_ids_and_nonfinite_com(self):
        pts = [dict(x) for x in TRIANGLE]
        pts[2]["id"] = "A"
        with self.assertRaises(ValueError):
            solve_three_contact_vertical(pts, (0.2,0.2), 1)
        with self.assertRaises(ValueError):
            solve_three_contact_vertical(TRIANGLE, (math.nan,0.2), 1)

    def test_rejects_invalid_mass_and_contact_count(self):
        with self.assertRaises(ValueError):
            solve_three_contact_vertical(TRIANGLE, (0.2,0.2), 0)
        with self.assertRaises(ValueError):
            solve_three_contact_vertical(TRIANGLE[:1], (0,0), 1)

if __name__ == "__main__":
    unittest.main()
