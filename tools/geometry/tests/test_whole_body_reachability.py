import math
import unittest

from whole_body_reachability import LEG_IDS, evaluate, joint_limit_margin, load_config
from hexapod_workspace import LegGeometry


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


def pose(points=None):
    points = points or {leg_id: [0.12, 0.0, 0.0] for leg_id in LEG_IDS}
    return {"id": "pose-a", "feet_body_xyz_m": points}


class WholeBodyReachabilityTests(unittest.TestCase):
    def test_requires_exact_six_named_legs(self):
        data = {"legs": {k: synthetic_geometry() for k in LEG_IDS[:-1]}, "poses": [pose()]}
        with self.assertRaises(ValueError):
            load_config(data)

    def test_distinct_footholds_evaluated_for_all_six_legs(self):
        geom = synthetic_geometry()
        points = {
            "FL": [0.12, 0.01, 0.00], "ML": [0.12, 0.00, 0.00],
            "RL": [0.12, -0.01, 0.00], "FR": [0.13, 0.01, 0.00],
            "MR": [0.13, 0.00, 0.00], "RR": [0.13, -0.01, 0.00]
        }
        data = {"legs": {k: geom for k in LEG_IDS}, "poses": [pose(points)]}
        legs, poses = load_config(data)
        item = evaluate(legs, poses)["poses"][0]
        self.assertEqual(set(item["per_leg"]), set(LEG_IDS))
        self.assertEqual(item["reachable_leg_count"], 6)
        self.assertTrue(item["all_six_footholds_reachable"])
        self.assertEqual(item["per_leg"]["FL"]["target_body_xyz_m"], points["FL"])

    def test_unreachable_foothold_reported_without_hiding_other_legs(self):
        geom = synthetic_geometry()
        points = {k: [0.12, 0.0, 0.0] for k in LEG_IDS}
        points["RR"] = [5.0, 0.0, 0.0]
        data = {"legs": {k: geom for k in LEG_IDS}, "poses": [pose(points)]}
        legs, poses = load_config(data)
        item = evaluate(legs, poses)["poses"][0]
        self.assertEqual(item["reachable_leg_count"], 5)
        self.assertFalse(item["all_six_footholds_reachable"])
        self.assertFalse(item["per_leg"]["RR"]["reachable"])

    def test_joint_margin_zero_at_limit(self):
        g = LegGeometry.from_dict(synthetic_geometry())
        margin = joint_limit_margin((g.yaw_limits[0], 0.0, 0.0), g)
        self.assertAlmostEqual(margin["minimum_rad"], 0.0)
        self.assertAlmostEqual(margin["by_joint"]["yaw"]["normalized_distance"], 0.0)

    def test_duplicate_pose_ids_rejected(self):
        geom = synthetic_geometry()
        data = {"legs": {k: geom for k in LEG_IDS}, "poses": [pose(), pose()]}
        with self.assertRaises(ValueError):
            load_config(data)

    def test_missing_foothold_rejected(self):
        geom = synthetic_geometry()
        points = {k: [0.12, 0.0, 0.0] for k in LEG_IDS[:-1]}
        data = {"legs": {k: geom for k in LEG_IDS}, "poses": [pose(points)]}
        with self.assertRaises(ValueError):
            load_config(data)

    def test_non_finite_foothold_rejected(self):
        geom = synthetic_geometry()
        points = {k: [0.12, 0.0, 0.0] for k in LEG_IDS}
        points["ML"] = [math.nan, 0.0, 0.0]
        data = {"legs": {k: geom for k in LEG_IDS}, "poses": [pose(points)]}
        with self.assertRaises(ValueError):
            load_config(data)


if __name__ == "__main__":
    unittest.main()
