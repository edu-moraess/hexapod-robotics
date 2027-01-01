import math
import unittest

from hexapod_workspace import LegGeometry, forward_kinematics
from collision_screening import (
    LEG_IDS,
    build_link_segments,
    screen_inter_leg_collisions,
    segment_segment_distance,
)


def geometry(base_x=0.0, base_y=0.0, azimuth=0.0):
    return LegGeometry(
        base_x=base_x, base_y=base_y, base_z=0.0, azimuth=azimuth,
        coxa=0.02, femur=0.08, tibia=0.10,
        yaw_limits=(-math.pi, math.pi),
        hip_limits=(-1.5, 1.5),
        knee_limits=(-2.5, 2.5),
    )


def trajectory(angles_by_leg=None):
    angles_by_leg = angles_by_leg or {
        leg_id: {"yaw": 0.0, "hip": -0.3, "knee": 0.8}
        for leg_id in LEG_IDS
    }
    return {
        "samples": [{
            "sample_index": 0,
            "time_s": 0.0,
            "per_leg": {
                leg_id: {"selected_joint_angles_rad": angles_by_leg[leg_id]}
                for leg_id in LEG_IDS
            },
        }]
    }


RADII = {"coxa": 0.005, "femur": 0.005, "tibia": 0.005}


class CollisionScreeningTests(unittest.TestCase):
    def test_segment_distance_parallel_segments(self):
        distance = segment_segment_distance(
            (0, 0, 0), (1, 0, 0), (0, 0.25, 0), (1, 0.25, 0)
        )
        self.assertAlmostEqual(distance, 0.25)

    def test_segment_distance_degenerate_point_segment(self):
        distance = segment_segment_distance(
            (0, 0, 0), (0, 0, 0), (1, 0, 0), (1, 1, 0)
        )
        self.assertAlmostEqual(distance, 1.0)

    def test_link_endpoint_matches_forward_kinematics(self):
        g = geometry()
        q = {"yaw": 0.2, "hip": -0.4, "knee": 0.9}
        links = build_link_segments(g, q)
        foot = tuple(links[-1]["end_body_xyz_m"])
        expected = forward_kinematics(g, q["yaw"], q["hip"], q["knee"])
        for actual, reference in zip(foot, expected):
            self.assertAlmostEqual(actual, reference, places=10)

    def test_overlapping_leg_capsules_are_reported(self):
        geometries = {leg_id: geometry() for leg_id in LEG_IDS}
        result = screen_inter_leg_collisions(
            geometries, trajectory(), RADII
        )
        sample = result["samples"][0]
        self.assertTrue(sample["complete"])
        self.assertFalse(sample["collision_free"])
        self.assertGreater(len(sample["collisions"]), 0)
        self.assertEqual(sample["checked_pair_count"], 135)

    def test_separated_leg_capsules_are_collision_free(self):
        geometries = {
            leg_id: geometry(base_x=10.0 * index)
            for index, leg_id in enumerate(LEG_IDS)
        }
        result = screen_inter_leg_collisions(
            geometries, trajectory(), RADII
        )
        sample = result["samples"][0]
        self.assertTrue(sample["collision_free"])
        self.assertEqual(sample["collisions"], [])

    def test_incomplete_ik_sample_is_not_claimed_collision_free(self):
        data = trajectory()
        data["samples"][0]["per_leg"]["FL"]["selected_joint_angles_rad"] = None
        result = screen_inter_leg_collisions(
            {leg_id: geometry() for leg_id in LEG_IDS}, data, RADII
        )
        sample = result["samples"][0]
        self.assertFalse(sample["complete"])
        self.assertIsNone(sample["collision_free"])
        self.assertEqual(sample["checked_pair_count"], 0)

    def test_invalid_radius_is_rejected(self):
        with self.assertRaises(ValueError):
            screen_inter_leg_collisions(
                {leg_id: geometry() for leg_id in LEG_IDS},
                trajectory(),
                {"coxa": 0.0, "femur": 0.005, "tibia": 0.005},
            )


if __name__ == "__main__":
    unittest.main()
