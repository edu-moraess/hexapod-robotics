import math
import unittest

from hexapod_workspace import LegGeometry, forward_kinematics
from trajectory_reachability import (
    LEG_IDS,
    _minimum_travel_path,
    body_point_to_world,
    evaluate_trajectory,
)


def geometry():
    return LegGeometry(
        base_x=0.0, base_y=0.0, base_z=0.0, azimuth=0.0,
        coxa=0.02, femur=0.08, tibia=0.10,
        yaw_limits=(-math.pi, math.pi),
        hip_limits=(-1.5, 1.5),
        knee_limits=(-2.5, 2.5),
    )


def candidate(yaw, hip=0.0, knee=0.0):
    return {"joint_angles_rad": {"yaw": yaw, "hip": hip, "knee": knee}}


def sample(time_s, target_world):
    return {
        "time_s": time_s,
        "body_position_world_m": (0.0, 0.0, 0.0),
        "body_rpy_world_rad": (0.0, 0.0, 0.0),
        "feet_world_xyz_m": {leg_id: target_world for leg_id in LEG_IDS},
    }


class TrajectoryContinuityTests(unittest.TestCase):
    def test_dynamic_programming_selects_minimum_total_joint_travel(self):
        candidates = [
            [candidate(0.0), candidate(1.0)],
            [candidate(0.9), candidate(0.1)],
            [candidate(0.2), candidate(1.1)],
        ]
        selected = _minimum_travel_path(candidates, (2.0, 2.0, 2.0))
        self.assertEqual(selected, [1, 0, 1])

    def test_velocity_and_acceleration_are_reported_for_selected_path(self):
        g = geometry()
        joint_samples = [
            (0.0, (0.1, -0.3, 0.8)),
            (1.0, (0.2, -0.3, 0.8)),
            (2.0, (0.4, -0.3, 0.8)),
        ]
        samples = []
        for time_s, q in joint_samples:
            target = forward_kinematics(g, *q)
            samples.append(sample(time_s, target))
        result = evaluate_trajectory({leg_id: g for leg_id in LEG_IDS}, samples)

        for leg_id in LEG_IDS:
            first, second, third = [
                item["per_leg"][leg_id] for item in result["samples"]
            ]
            self.assertIsNone(first["joint_velocity_rad_s"])
            self.assertAlmostEqual(second["joint_velocity_rad_s"]["yaw"], 0.1, places=8)
            self.assertAlmostEqual(third["joint_velocity_rad_s"]["yaw"], 0.2, places=8)
            self.assertAlmostEqual(
                third["joint_acceleration_rad_s2"]["yaw"], 0.1, places=8
            )
            self.assertEqual(result["continuity"]["per_leg"][leg_id]["segment_count"], 1)
            self.assertTrue(
                result["continuity"]["per_leg"][leg_id]["continuous_across_all_samples"]
            )

    def test_unreachable_sample_breaks_continuity_segment(self):
        g = geometry()
        q0 = (0.1, -0.3, 0.8)
        q2 = (0.3, -0.3, 0.8)
        target0 = forward_kinematics(g, *q0)
        target2 = forward_kinematics(g, *q2)
        samples = [
            sample(0.0, target0),
            sample(1.0, (10.0, 0.0, 0.0)),
            sample(2.0, target2),
        ]
        result = evaluate_trajectory({leg_id: g for leg_id in LEG_IDS}, samples)

        for leg_id in LEG_IDS:
            first, middle, last = [
                item["per_leg"][leg_id] for item in result["samples"]
            ]
            self.assertIsNotNone(first["selected_solution_index"])
            self.assertIsNone(middle["selected_solution_index"])
            self.assertIsNone(last["joint_velocity_rad_s"])
            summary = result["continuity"]["per_leg"][leg_id]
            self.assertEqual(summary["segment_count"], 2)
            self.assertFalse(summary["continuous_across_all_samples"])


if __name__ == "__main__":
    unittest.main()
