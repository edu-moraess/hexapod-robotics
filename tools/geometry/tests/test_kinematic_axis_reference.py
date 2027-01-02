import math
import unittest

from hexapod_workspace import LegGeometry, forward_kinematics
from kinematic_axis_reference import derive_joint_axis_reference


def geometry():
    # Synthetic test fixture only; not project dimensions.
    return LegGeometry(
        base_x=0.12, base_y=-0.08, base_z=0.03, azimuth=0.4,
        coxa=0.05, femur=0.11, tibia=0.13,
        yaw_limits=(-1.2, 1.2), hip_limits=(-0.9, 0.9),
        knee_limits=(-2.0, 2.0),
    )


def cross(a, b):
    return [
        a[1] * b[2] - a[2] * b[1],
        a[2] * b[0] - a[0] * b[2],
        a[0] * b[1] - a[1] * b[0],
    ]


def add(a, b):
    return [a[i] + b[i] for i in range(3)]


def subtract(a, b):
    return [a[i] - b[i] for i in range(3)]


class KinematicAxisReferenceTests(unittest.TestCase):
    def test_neutral_yaw_axis_and_origin(self):
        report = derive_joint_axis_reference(geometry())
        self.assertEqual(report["reference_pose"], "neutral")
        self.assertEqual(report["axes"]["yaw"]["origin_body_xyz_m"],
                         [0.12, -0.08, 0.03])
        self.assertEqual(report["axes"]["yaw"]["direction_body_unit"],
                         [0.0, 0.0, 1.0])

    def test_neutral_hip_and_knee_origins_follow_link_chain(self):
        g = geometry()
        report = derive_joint_axis_reference(g)
        axes = report["axes"]
        ca, sa = math.cos(g.azimuth), math.sin(g.azimuth)
        expected_hip = [g.base_x + g.coxa * ca,
                        g.base_y + g.coxa * sa, g.base_z]
        expected_knee = [expected_hip[0] + g.femur * ca,
                         expected_hip[1] + g.femur * sa, g.base_z]
        for actual, expected in zip(axes["hip"]["origin_body_xyz_m"], expected_hip):
            self.assertAlmostEqual(actual, expected, places=12)
        for actual, expected in zip(axes["knee"]["origin_body_xyz_m"], expected_knee):
            self.assertAlmostEqual(actual, expected, places=12)

    def test_hip_and_knee_axes_are_tangent_to_yawed_sagittal_plane(self):
        g = geometry()
        report = derive_joint_axis_reference(g, q0=0.37, q1=-0.2, q2=0.6)
        expected = [-math.sin(g.azimuth + 0.37),
                    math.cos(g.azimuth + 0.37), 0.0]
        for joint in ("hip", "knee"):
            for actual, target in zip(
                report["axes"][joint]["direction_body_unit"], expected
            ):
                self.assertAlmostEqual(actual, target, places=12)

    def test_knee_origin_moves_with_hip_angle(self):
        g = geometry()
        a = derive_joint_axis_reference(g, q1=0.0)["axes"]["knee"]["origin_body_xyz_m"]
        b = derive_joint_axis_reference(g, q1=0.3)["axes"]["knee"]["origin_body_xyz_m"]
        self.assertNotEqual(a, b)

    def test_yaw_axis_cross_product_matches_fk_yaw_derivative(self):
        g = geometry()
        q = (0.21, -0.31, 0.72)
        report = derive_joint_axis_reference(g, *q)
        axis = report["axes"]["yaw"]
        foot = forward_kinematics(g, *q)
        predicted = cross(axis["direction_body_unit"],
                          subtract(foot, axis["origin_body_xyz_m"]))
        h = 1e-6
        plus = forward_kinematics(g, q[0] + h, q[1], q[2])
        minus = forward_kinematics(g, q[0] - h, q[1], q[2])
        numeric = [(plus[i] - minus[i]) / (2*h) for i in range(3)]
        for actual, expected in zip(numeric, predicted):
            self.assertAlmostEqual(actual, expected, places=8)

    def test_hip_and_knee_cross_products_match_fk_derivatives(self):
        g = geometry()
        q = (0.21, -0.31, 0.72)
        report = derive_joint_axis_reference(g, *q)
        foot = forward_kinematics(g, *q)
        h = 1e-6
        for index, joint in ((1, "hip"), (2, "knee")):
            axis = report["axes"][joint]
            predicted = cross(axis["direction_body_unit"],
                              subtract(foot, axis["origin_body_xyz_m"]))
            qp, qm = list(q), list(q)
            qp[index] += h
            qm[index] -= h
            plus = forward_kinematics(g, *qp)
            minus = forward_kinematics(g, *qm)
            numeric = [(plus[i] - minus[i]) / (2*h) for i in range(3)]
            for actual, expected in zip(numeric, predicted):
                self.assertAlmostEqual(actual, expected, places=8)

    def test_non_finite_joint_coordinates_rejected(self):
        with self.assertRaisesRegex(ValueError, "finite"):
            derive_joint_axis_reference(geometry(), q1=float("nan"))

    def test_pose_is_marked_instantaneous_when_non_neutral(self):
        report = derive_joint_axis_reference(geometry(), q0=0.1)
        self.assertEqual(report["reference_pose"], "instantaneous")


if __name__ == "__main__":
    unittest.main()
