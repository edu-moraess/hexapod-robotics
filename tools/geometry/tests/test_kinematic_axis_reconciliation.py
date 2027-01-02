import copy
import math
import unittest

from cad_manifest import LEG_IDS
from kinematic_axis_reconciliation import reconcile_joint_axes
from test_kinematic_joint_axes import synthetic_manifest, get_frame


def fixture():
    manifest = synthetic_manifest()
    geometry = {}
    for index, leg in enumerate(sorted(LEG_IDS)):
        bx = 0.10 + index * 0.01
        by = -0.08 + index * 0.005
        bz = 0.02
        az = -0.7 + index * 0.2
        coxa, femur, tibia = 0.045, 0.105, 0.125
        geometry[leg] = {
            "attachment": {"x": bx, "y": by, "z": bz, "azimuth_rad": az},
            "leg": {
                "coxa_offset_m": coxa,
                "femur_length_m": femur,
                "tibia_length_m": tibia,
                "joint_limits_rad": {
                    "yaw": [-1.0, 1.0], "hip": [-0.8, 0.8], "knee": [-2.0, 2.0]
                },
            },
        }
        get_frame(manifest, f"{leg}_root")["translation"] = [bx, by, bz]
        # Leg azimuth belongs to the yaw/root frame so it rotates downstream
        # translations as well as the hip and knee axes.
        get_frame(manifest, f"{leg}_yaw")["rotation_xyz"] = [0, 0, az]
        get_frame(manifest, f"{leg}_hip")["translation"] = [coxa, 0, 0]
        get_frame(manifest, f"{leg}_hip")["axis_vector"] = [0, 1, 0]
        get_frame(manifest, f"{leg}_knee")["translation"] = [femur, 0, 0]
        get_frame(manifest, f"{leg}_knee")["axis_vector"] = [0, 1, 0]
    return manifest, geometry


class KinematicAxisReconciliationTests(unittest.TestCase):
    def test_matching_synthetic_manifest_passes_all_eighteen_axes(self):
        manifest, geometry = fixture()
        report = reconcile_joint_axes(manifest, geometry, 1e-9, 1e-7)
        self.assertEqual(report["status"], "pass")
        self.assertEqual(report["joint_count"], 18)
        self.assertEqual(report["passed_joint_count"], 18)
        self.assertEqual(report["failed_joint_count"], 0)

    def test_origin_mismatch_is_reported_by_joint(self):
        manifest, geometry = fixture()
        get_frame(manifest, "front_left_hip")["translation"] = [0.2, 0, 0]
        report = reconcile_joint_axes(manifest, geometry, 1e-6, 1e-6)
        self.assertEqual(report["status"], "mismatch")
        self.assertIn("front_left.hip", report["failed_joints"])
        self.assertFalse(report["legs"]["front_left"]["hip"]["origin_within_tolerance"])

    def test_axis_sign_reversal_is_not_treated_as_equivalent(self):
        manifest, geometry = fixture()
        get_frame(manifest, "front_left_yaw")["axis_vector"] = [0, 0, -1]
        report = reconcile_joint_axes(manifest, geometry, 1e-6, 1e-6)
        self.assertAlmostEqual(
            report["legs"]["front_left"]["yaw"]["axis_angular_error_rad"], math.pi
        )
        self.assertIn("front_left.yaw", report["failed_joints"])

    def test_tolerances_are_explicit_and_enforced(self):
        manifest, geometry = fixture()
        get_frame(manifest, "front_left_root")["translation"] = [0.1001, -0.08, 0.02]
        strict = reconcile_joint_axes(manifest, geometry, 1e-5, 1e-6)
        loose = reconcile_joint_axes(manifest, geometry, 2e-4, 1e-6)
        self.assertEqual(strict["status"], "mismatch")
        self.assertEqual(loose["status"], "pass")

    def test_exact_six_leg_geometry_mapping_required(self):
        manifest, geometry = fixture()
        geometry.pop("rear_right")
        with self.assertRaisesRegex(ValueError, "exactly the six"):
            reconcile_joint_axes(manifest, geometry, 1e-6, 1e-6)

    def test_non_positive_or_non_finite_tolerance_rejected(self):
        manifest, geometry = fixture()
        for tolerance in (0, -1, float("nan"), float("inf")):
            with self.subTest(tolerance=tolerance):
                with self.assertRaisesRegex(ValueError, "finite positive"):
                    reconcile_joint_axes(manifest, geometry, tolerance, 1e-6)

    def test_manifest_axis_metadata_validation_is_preserved(self):
        manifest, geometry = fixture()
        del get_frame(manifest, "rear_left_knee")["axis_vector"]
        with self.assertRaises(Exception):
            reconcile_joint_axes(manifest, geometry, 1e-6, 1e-6)

    def test_comparison_is_deterministic(self):
        manifest, geometry = fixture()
        first = reconcile_joint_axes(manifest, geometry, 1e-6, 1e-6)
        reordered = copy.deepcopy(manifest)
        reordered["frames"].reverse()
        second = reconcile_joint_axes(reordered, geometry, 1e-6, 1e-6)
        self.assertEqual(first, second)


if __name__ == "__main__":
    unittest.main()
