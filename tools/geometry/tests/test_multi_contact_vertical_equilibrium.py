import math
import unittest

from multi_contact_vertical_equilibrium import solve_vertical_contact_equilibrium


class MultiContactVerticalEquilibriumTests(unittest.TestCase):
    def setUp(self):
        self.square = [
            {"id": "A", "xy_m": [-1.0, -1.0]},
            {"id": "B", "xy_m": [1.0, -1.0]},
            {"id": "C", "xy_m": [1.0, 1.0]},
            {"id": "D", "xy_m": [-1.0, 1.0]},
        ]

    def solve(self, contacts=None, com=(0.0, 0.0), mass=2.0):
        return solve_vertical_contact_equilibrium(
            self.square if contacts is None else contacts,
            com, mass, gravity_m_s2=10.0
        )

    def test_four_symmetric_contacts_get_equal_minimum_norm_reactions(self):
        result = self.solve()
        forces = [x["normal_reaction_n"] for x in result["contact_reactions"]]
        self.assertEqual(result["status"], "FEASIBLE_UNDER_MODEL")
        for force in forces:
            self.assertAlmostEqual(force, 5.0)
        self.assertAlmostEqual(result["load_sharing_objective"], 0.25)

    def test_off_centre_com_changes_reactions_and_preserves_moments(self):
        result = self.solve(com=(0.5, 0.0))
        forces = {x["id"]: x["normal_reaction_n"]
                  for x in result["contact_reactions"]}
        self.assertAlmostEqual(sum(forces.values()), 20.0)
        self.assertGreater(forces["B"] + forces["C"],
                           forces["A"] + forces["D"])
        for residual in result["equilibrium_residuals"].values():
            self.assertAlmostEqual(residual, 0.0, places=8)

    def test_three_contact_case_matches_unique_barycentric_solution(self):
        contacts = [
            {"id": "A", "xy_m": [0.0, 0.0]},
            {"id": "B", "xy_m": [2.0, 0.0]},
            {"id": "C", "xy_m": [0.0, 2.0]},
        ]
        result = self.solve(contacts, com=(0.5, 0.5))
        forces = [x["normal_reaction_n"] for x in result["contact_reactions"]]
        self.assertAlmostEqual(forces[0], 10.0)
        self.assertAlmostEqual(forces[1], 5.0)
        self.assertAlmostEqual(forces[2], 5.0)

    def test_six_contact_symmetric_hexagonal_layout_is_feasible(self):
        points = []
        for i in range(6):
            angle = i * math.pi / 3
            points.append({
                "id": f"L{i+1}",
                "xy_m": [math.cos(angle), math.sin(angle)]
            })
        result = self.solve(points, com=(0.0, 0.0))
        forces = [x["normal_reaction_n"] for x in result["contact_reactions"]]
        for force in forces:
            self.assertAlmostEqual(force, 20.0 / 6.0, places=8)

    def test_com_outside_support_polygon_is_rejected(self):
        with self.assertRaisesRegex(ValueError, "No nonnegative"):
            self.solve(com=(2.0, 0.0))

    def test_com_on_support_edge_allows_two_active_contacts(self):
        result = self.solve(com=(0.0, -1.0))
        active = [x for x in result["contact_reactions"]
                  if x["active_unilateral_contact"]]
        self.assertEqual({x["id"] for x in active}, {"A", "B"})
        self.assertAlmostEqual(sum(x["normal_reaction_n"] for x in active), 20.0)

    def test_collinear_contact_geometry_is_rejected(self):
        contacts = [
            {"id": "A", "xy_m": [0.0, 0.0]},
            {"id": "B", "xy_m": [1.0, 0.0]},
            {"id": "C", "xy_m": [2.0, 0.0]},
        ]
        with self.assertRaisesRegex(ValueError, "collinear"):
            self.solve(contacts, com=(1.0, 0.0))

    def test_duplicate_ids_and_nonfinite_coordinates_are_rejected(self):
        contacts = [dict(x) for x in self.square]
        contacts[1]["id"] = "A"
        with self.assertRaisesRegex(ValueError, "unique"):
            self.solve(contacts)
        contacts = [dict(x) for x in self.square]
        contacts[0]["xy_m"] = [float("nan"), 0.0]
        with self.assertRaisesRegex(ValueError, "finite"):
            self.solve(contacts)

    def test_invalid_contact_count_and_mass_are_rejected(self):
        with self.assertRaisesRegex(ValueError, "three and six"):
            self.solve(self.square[:2])
        with self.assertRaisesRegex(ValueError, "mass"):
            self.solve(mass=0.0)

    def test_translation_of_world_frame_does_not_change_reactions(self):
        base = self.solve(com=(0.25, -0.2))
        offset = (1_000_000.0, -2_000_000.0)
        translated_contacts = [
            {"id": item["id"],
             "xy_m": [item["xy_m"][0] + offset[0],
                      item["xy_m"][1] + offset[1]]}
            for item in self.square
        ]
        translated = self.solve(
            translated_contacts,
            com=(0.25 + offset[0], -0.2 + offset[1])
        )
        base_map = {
            x["id"]: x["normal_reaction_n"]
            for x in base["contact_reactions"]
        }
        translated_map = {
            x["id"]: x["normal_reaction_n"]
            for x in translated["contact_reactions"]
        }
        for contact_id in base_map:
            self.assertAlmostEqual(
                base_map[contact_id], translated_map[contact_id], places=6
            )

    def test_input_order_does_not_change_id_to_reaction_mapping(self):
        a = self.solve()
        b = self.solve(list(reversed(self.square)))
        map_a = {x["id"]: x["normal_reaction_n"] for x in a["contact_reactions"]}
        map_b = {x["id"]: x["normal_reaction_n"] for x in b["contact_reactions"]}
        self.assertEqual(map_a, map_b)


if __name__ == "__main__":
    unittest.main()
