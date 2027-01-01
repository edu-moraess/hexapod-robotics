import math
import unittest

from whole_body_reachability import LEG_IDS, evaluate, joint_limit_margin, load_config
from hexapod_workspace import LegGeometry, forward_kinematics


def synthetic_geometry():
    return {
        "attachment": {"x": 0.0, "y": 0.0, "z": 0.0, "azimuth_rad": 0.0},
        "leg": {
            "coxa_offset_m": 0.02,
            "femur_length_m": 0.08,
            "tibia_length_m": 0.10,
            "joint_limits_rad": {
                "yaw": [-math.pi, math.pi],
                "hip": [-1.5, 1.5],
                "knee": [-2.5, 2.5]
            }
        }
    }


class WholeBodyReachabilityTests(unittest.TestCase):
    def test_requires_exact_six_named_legs(self):
        data = {"legs": {k: synthetic_geometry() for k in LEG_IDS[:-1]}, "targets": [{"id": "t", "body_xyz_m": [0, 0, 0]}]}
        with self.assertRaises(ValueError):
            load_config(data)

    def test_common_target_evaluated_for_all_six_legs(self):
        geom = synthetic_geometry()
        data = {
            "legs": {k: geom for k in LEG_IDS},
            "targets": [{"id": "stance-a", "body_xyz_m": [0.12, 0.0, 0.0]}]
        }
        legs, targets = load_config(data)
        result = evaluate(legs, targets)
        item = result["targets"][0]
        self.assertEqual(set(item["per_leg"]), set(LEG_IDS))
        self.assertEqual(item["reachable_leg_count"], 6)
        self.assertTrue(item["all_six_legs_reachable"])

    def test_unreachable_target_is_reported_per_leg(self):
        geom = synthetic_geometry()
        data = {
            "legs": {k: geom for k in LEG_IDS},
            "targets": [{"id": "far", "body_xyz_m": [5.0, 0.0, 0.0]}]
        }
        legs, targets = load_config(data)
        item = evaluate(legs, targets)["targets"][0]
        self.assertEqual(item["reachable_leg_count"], 0)
        self.assertFalse(item["all_six_legs_reachable"])

    def test_joint_margin_zero_at_limit(self):
        g = LegGeometry.from_dict(synthetic_geometry())
        margin = joint_limit_margin((g.yaw_limits[0], 0.0, 0.0), g)
        self.assertAlmostEqual(margin["minimum_rad"], 0.0)
        self.assertAlmostEqual(margin["by_joint"]["yaw"]["normalized_distance"], 0.0)

    def test_duplicate_target_ids_rejected(self):
        geom = synthetic_geometry()
        data = {
            "legs": {k: geom for k in LEG_IDS},
            "targets": [
                {"id": "same", "body_xyz_m": [0, 0, 0]},
                {"id": "same", "body_xyz_m": [0.1, 0, 0]}
            ]
        }
        with self.assertRaises(ValueError):
            load_config(data)

    def test_non_finite_target_rejected(self):
        geom = synthetic_geometry()
        data = {
            "legs": {k: geom for k in LEG_IDS},
            "targets": [{"id": "nan", "body_xyz_m": [math.nan, 0, 0]}]
        }
        with self.assertRaises(ValueError):
            load_config(data)


if __name__ == "__main__":
    unittest.main()
