import math
import unittest

from hexapod_workspace import LegGeometry, forward_kinematics
from trajectory_reachability import (
    LEG_IDS,
    body_point_to_world,
    evaluate_trajectory,
    load_config,
    rotation_body_to_world,
    world_point_to_body,
)


def synthetic_geometry():
    return LegGeometry(
        base_x=0.0, base_y=0.0, base_z=0.0, azimuth=0.0,
        coxa=0.02, femur=0.08, tibia=0.10,
        yaw_limits=(-math.pi, math.pi),
        hip_limits=(-1.5, 1.5),
        knee_limits=(-2.5, 2.5),
    )


def sample(time_s, position=(0.0, 0.0, 0.0), rpy=(0.0, 0.0, 0.0), feet=None):
    feet = feet or {leg_id: [0.12, 0.0, 0.0] for leg_id in LEG_IDS}
    return {
        "time_s": time_s,
        "body_pose_world": {"position_m": list(position), "rpy_rad": list(rpy)},
        "feet_world_xyz_m": feet,
    }


class TrajectoryReachabilityTests(unittest.TestCase):
    def test_rotation_identity(self):
        rotation = rotation_body_to_world((0.0, 0.0, 0.0))
        self.assertEqual(rotation, ((1.0, 0.0, 0.0), (0.0, 1.0, 0.0), (0.0, 0.0, 1.0)))

    def test_world_body_round_trip_with_translation_and_rotation(self):
        point_body = (0.12, -0.04, 0.03)
        position = (1.2, -0.7, 0.5)
        rpy = (0.2, -0.3, 0.8)
        point_world = body_point_to_world(point_body, position, rpy)
        recovered = world_point_to_body(point_world, position, rpy)
        for actual, expected in zip(recovered, point_body):
            self.assertAlmostEqual(actual, expected, places=12)

    def test_yaw_rotation_maps_body_x_to_world_y(self):
        point_world = body_point_to_world((1.0, 0.0, 0.0), (0.0, 0.0, 0.0), (0.0, 0.0, math.pi / 2))
        self.assertAlmostEqual(point_world[0], 0.0, places=12)
        self.assertAlmostEqual(point_world[1], 1.0, places=12)
        self.assertAlmostEqual(point_world[2], 0.0, places=12)

    def test_all_six_world_targets_reachable_after_body_transform(self):
        geometry = synthetic_geometry()
        q = (0.2, -0.3, 0.8)
        target_body = forward_kinematics(geometry, *q)
        position = (0.4, -0.2, 0.15)
        rpy = (0.1, -0.15, 0.6)
        target_world = body_point_to_world(target_body, position, rpy)
        feet = {leg_id: list(target_world) for leg_id in LEG_IDS}
        data = {
            "legs": {leg_id: {
                "attachment": {"x": 0.0, "y": 0.0, "z": 0.0, "azimuth_rad": 0.0},
                "leg": {
                    "coxa_offset_m": 0.02,
                    "femur_length_m": 0.08,
                    "tibia_length_m": 0.10,
                    "joint_limits_rad": {
                        "yaw": [-math.pi, math.pi],
                        "hip": [-1.5, 1.5],
                        "knee": [-2.5, 2.5],
                    },
                },
            } for leg_id in LEG_IDS},
            "samples": [sample(0.0, position, rpy, feet)],
        }
        legs, samples = load_config(data)
        result = evaluate_trajectory(legs, samples)
        self.assertTrue(result["all_samples_all_six_reachable"])
        self.assertEqual(result["samples"][0]["reachable_leg_count"], 6)
        for leg_id in LEG_IDS:
            recovered = result["samples"][0]["per_leg"][leg_id]["target_body_xyz_m"]
            for actual, expected in zip(recovered, target_body):
                self.assertAlmostEqual(actual, expected, places=12)

    def test_sample_times_must_be_strictly_increasing(self):
        geometry = {
            "attachment": {"x": 0.0, "y": 0.0, "z": 0.0, "azimuth_rad": 0.0},
            "leg": {
                "coxa_offset_m": 0.02, "femur_length_m": 0.08, "tibia_length_m": 0.10,
                "joint_limits_rad": {
                    "yaw": [-math.pi, math.pi], "hip": [-1.5, 1.5], "knee": [-2.5, 2.5]
                },
            },
        }
        data = {
            "legs": {leg_id: geometry for leg_id in LEG_IDS},
            "samples": [sample(0.0), sample(0.0)],
        }
        with self.assertRaises(ValueError):
            load_config(data)

    def test_missing_world_foothold_is_rejected(self):
        geometry = {
            "attachment": {"x": 0.0, "y": 0.0, "z": 0.0, "azimuth_rad": 0.0},
            "leg": {
                "coxa_offset_m": 0.02, "femur_length_m": 0.08, "tibia_length_m": 0.10,
                "joint_limits_rad": {
                    "yaw": [-math.pi, math.pi], "hip": [-1.5, 1.5], "knee": [-2.5, 2.5]
                },
            },
        }
        feet = {leg_id: [0.12, 0.0, 0.0] for leg_id in LEG_IDS[:-1]}
        with self.assertRaises(ValueError):
            load_config({"legs": {leg_id: geometry for leg_id in LEG_IDS},
                         "samples": [sample(0.0, feet=feet)]})

    def test_non_finite_body_pose_is_rejected(self):
        geometry = {
            "attachment": {"x": 0.0, "y": 0.0, "z": 0.0, "azimuth_rad": 0.0},
            "leg": {
                "coxa_offset_m": 0.02, "femur_length_m": 0.08, "tibia_length_m": 0.10,
                "joint_limits_rad": {
                    "yaw": [-math.pi, math.pi], "hip": [-1.5, 1.5], "knee": [-2.5, 2.5]
                },
            },
        }
        with self.assertRaises(ValueError):
            load_config({"legs": {leg_id: geometry for leg_id in LEG_IDS},
                         "samples": [sample(0.0, position=(math.nan, 0.0, 0.0))]})


if __name__ == "__main__":
    unittest.main()
