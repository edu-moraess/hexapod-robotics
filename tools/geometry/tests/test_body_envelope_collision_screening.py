import math
import unittest

from collision_screening import LEG_IDS
from hexapod_workspace import LegGeometry
from body_envelope_collision_screening import (
    screen_body_envelope_collisions, segment_aabb_distance,
)


def geometry(base_x=0.0, base_y=0.0, azimuth=0.0):
    return LegGeometry(
        base_x=base_x, base_y=base_y, base_z=0.0, azimuth=azimuth,
        coxa=0.02, femur=0.08, tibia=0.10,
        yaw_limits=(-math.pi, math.pi),
        hip_limits=(-1.5, 1.5),
        knee_limits=(-2.5, 2.5),
    )


def trajectory():
    return {"samples": [{
        "sample_index": 0, "time_s": 0.0,
        "per_leg": {
            leg: {"selected_joint_angles_rad": {
                "yaw": 0.0, "hip": -0.3, "knee": 0.8
            }} for leg in LEG_IDS
        },
    }]}


def geoms():
    return {leg: geometry(base_x=1.0 + i) for i, leg in enumerate(LEG_IDS)}


RADII = {"coxa": 0.005, "femur": 0.005, "tibia": 0.005}


class BodyEnvelopeCollisionTests(unittest.TestCase):
    def test_segment_aabb_intersection_is_zero(self):
        self.assertAlmostEqual(
            segment_aabb_distance((-1, 0, 0), (1, 0, 0),
                                  (-0.2, -0.2, -0.2), (0.2, 0.2, 0.2)),
            0.0,
        )

    def test_segment_aabb_outside_distance(self):
        self.assertAlmostEqual(
            segment_aabb_distance((-1, 1, 0), (1, 1, 0),
                                  (-0.2, -0.2, -0.2), (0.2, 0.2, 0.2)),
            0.8,
        )

    def test_degenerate_segment_distance(self):
        self.assertAlmostEqual(
            segment_aabb_distance((1, 0, 0), (1, 0, 0),
                                  (-0.2, -0.2, -0.2), (0.2, 0.2, 0.2)),
            0.8,
        )

    def test_links_intersecting_body_envelope_are_reported(self):
        result = screen_body_envelope_collisions(
            geoms(), trajectory(), RADII,
            (1.03, -0.1, -0.1), (1.10, 0.1, 0.1),
        )
        self.assertFalse(result["samples"][0]["collision_free"])
        self.assertGreater(len(result["samples"][0]["collisions"]), 0)

    def test_far_body_envelope_is_collision_free(self):
        result = screen_body_envelope_collisions(
            geoms(), trajectory(), RADII,
            (100, 100, 100), (101, 101, 101),
        )
        self.assertTrue(result["samples"][0]["collision_free"])
        self.assertEqual(result["samples"][0]["collisions"], [])

    def test_coxa_excluded_by_default(self):
        result = screen_body_envelope_collisions(
            geoms(), trajectory(), RADII,
            (-0.1, -0.1, -0.1), (0.1, 0.1, 0.1),
        )
        self.assertEqual(result["checked_links"], ["femur", "tibia"])
        self.assertTrue(all(item["link"] != "coxa"
                            for item in result["samples"][0]["collisions"]))

    def test_incomplete_sample_not_claimed_collision_free(self):
        data = trajectory()
        data["samples"][0]["per_leg"]["FL"]["selected_joint_angles_rad"] = None
        result = screen_body_envelope_collisions(
            geoms(), data, RADII, (-1, -1, -1), (1, 1, 1)
        )
        sample = result["samples"][0]
        self.assertFalse(sample["complete"])
        self.assertIsNone(sample["collision_free"])

    def test_invalid_box_rejected(self):
        with self.assertRaises(ValueError):
            screen_body_envelope_collisions(
                geoms(), trajectory(), RADII, (1, 0, 0), (0, 1, 1)
            )


if __name__ == "__main__":
    unittest.main()
