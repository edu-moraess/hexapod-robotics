import math
import unittest

from hexapod_workspace import LegGeometry
from collision_screening import LEG_IDS
from intra_leg_collision_screening import screen_intra_leg_self_collisions


def geometry():
    return LegGeometry(
        base_x=0.0, base_y=0.0, base_z=0.0, azimuth=0.0,
        coxa=0.02, femur=0.08, tibia=0.10,
        yaw_limits=(-math.pi, math.pi),
        hip_limits=(-1.5, 1.5),
        knee_limits=(-2.5, 2.5),
    )


def trajectory():
    return {
        "samples": [{
            "sample_index": 0,
            "time_s": 0.0,
            "per_leg": {
                leg: {"selected_joint_angles_rad": {
                    "yaw": 0.0, "hip": -0.3, "knee": 0.8
                }}
                for leg in LEG_IDS
            },
        }]
    }


def geometries():
    return {leg: geometry() for leg in LEG_IDS}


class IntraLegCollisionTests(unittest.TestCase):
    def test_all_six_legs_have_non_adjacent_pair_checked(self):
        result = screen_intra_leg_self_collisions(
            geometries(), trajectory(),
            {"coxa": 1e-5, "femur": 1e-5, "tibia": 1e-5},
        )
        sample = result["samples"][0]
        self.assertTrue(sample["complete"])
        self.assertEqual(sample["checked_pair_count"], 6)

    def test_small_radii_report_no_non_adjacent_self_collision(self):
        result = screen_intra_leg_self_collisions(
            geometries(), trajectory(),
            {"coxa": 1e-5, "femur": 1e-5, "tibia": 1e-5},
        )
        self.assertTrue(result["samples"][0]["self_collision_free"])
        self.assertEqual(result["samples"][0]["collisions"], [])

    def test_large_radii_report_non_adjacent_self_collision(self):
        result = screen_intra_leg_self_collisions(
            geometries(), trajectory(),
            {"coxa": 0.5, "femur": 0.5, "tibia": 0.5},
        )
        self.assertFalse(result["samples"][0]["self_collision_free"])
        self.assertGreater(len(result["samples"][0]["collisions"]), 0)

    def test_incomplete_sample_is_not_claimed_collision_free(self):
        data = trajectory()
        data["samples"][0]["per_leg"]["RR"]["selected_joint_angles_rad"] = None
        result = screen_intra_leg_self_collisions(
            geometries(), data,
            {"coxa": 0.01, "femur": 0.01, "tibia": 0.01},
        )
        sample = result["samples"][0]
        self.assertFalse(sample["complete"])
        self.assertIsNone(sample["self_collision_free"])
        self.assertEqual(sample["checked_pair_count"], 0)

    def test_invalid_geometry_keys_rejected(self):
        with self.assertRaises(ValueError):
            screen_intra_leg_self_collisions(
                {"FL": geometry()}, trajectory(),
                {"coxa": 0.01, "femur": 0.01, "tibia": 0.01},
            )

    def test_negative_clearance_rejected(self):
        with self.assertRaises(ValueError):
            screen_intra_leg_self_collisions(
                geometries(), trajectory(),
                {"coxa": 0.01, "femur": 0.01, "tibia": 0.01},
                clearance_m=-0.001,
            )


if __name__ == "__main__":
    unittest.main()
