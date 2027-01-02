import math
import unittest
from hexapod_workspace import LegGeometry, forward_kinematics, inverse_kinematics, normalized_manipulability, sample_workspace, summarize


def fixture():
    # Synthetic test values only; not proposed robot dimensions.
    return LegGeometry(
        base_x=0.10, base_y=0.06, base_z=0.0, azimuth=math.pi / 4,
        coxa=0.02, femur=0.08, tibia=0.10,
        yaw_limits=(-1.2, 1.2), hip_limits=(-1.0, 1.0), knee_limits=(-2.2, 2.2),
    )


class WorkspaceTests(unittest.TestCase):
    def test_forward_inverse_round_trip(self):
        g = fixture()
        target = forward_kinematics(g, 0.25, -0.35, 0.9)
        solutions = inverse_kinematics(g, target)
        self.assertTrue(solutions)
        self.assertTrue(any(math.dist(forward_kinematics(g, *s), target) < 1e-8 for s in solutions))

    def test_unreachable_target_returns_no_solution(self):
        g = fixture()
        self.assertEqual(inverse_kinematics(g, (g.base_x + 10.0, g.base_y, g.base_z)), [])

    def test_yaw_limit_violation_returns_no_solution(self):
        g = fixture()
        target = forward_kinematics(g, 1.5, 0.0, 0.8)
        self.assertEqual(inverse_kinematics(g, target), [])

    def test_singular_knee_has_zero_manipulability(self):
        self.assertAlmostEqual(normalized_manipulability(fixture(), 0.0, 0.0, 0.0), 0.0, places=12)

    def test_workspace_sampling_and_summary(self):
        rows = sample_workspace(fixture(), {"yaw": 5, "hip": 7, "knee": 9})
        self.assertGreater(len(rows), 0)
        self.assertLess(len(rows), 315)
        self.assertTrue(all(r["radial_reach_m"] > 0 for r in rows))
        self.assertEqual(summarize(rows)["sample_count"], len(rows))

    def test_folded_through_yaw_axis_samples_are_excluded(self):
        g = LegGeometry(0, 0, 0, 0, 0.02, 0.08, 0.10,
                        (-0.2, 0.2), (3.0, 3.2), (-0.1, 0.1))
        rows = sample_workspace(g, {"yaw": 2, "hip": 3, "knee": 3})
        self.assertEqual(rows, [])

    def test_non_finite_target_rejected(self):
        with self.assertRaises(ValueError):
            inverse_kinematics(fixture(), (math.nan, 0.0, 0.0))

    def test_invalid_link_length_rejected(self):
        g = LegGeometry(0, 0, 0, 0, 0, 0, 0.1, (-1, 1), (-1, 1), (-1, 1))
        with self.assertRaises(ValueError):
            g.validate()


if __name__ == "__main__":
    unittest.main()
