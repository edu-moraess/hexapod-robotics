import copy
import math
import unittest

from cad_frame_transforms import rotation_from_xyz
from cad_manifest import ManifestError
from kinematic_joint_axes import evaluate_joint_axes

LEGS = (
    "front_left", "middle_left", "rear_left",
    "front_right", "middle_right", "rear_right",
)


def synthetic_manifest():
    """Synthetic fixture only; not project geometry or approved dimensions."""
    frames = [{
        "id": "body", "kind": "body", "parent": None,
        "translation": [0, 0, 0], "rotation_xyz": [0, 0, 0],
    }]
    components = []
    for leg in LEGS:
        root = f"{leg}_root"
        frames.append({
            "id": root, "kind": "leg_root", "parent": "body", "leg": leg,
            "translation": [0, 0, 0], "rotation_xyz": [0, 0, 0],
        })
        parent = root
        for joint in ("yaw", "hip", "knee"):
            frame_id = f"{leg}_{joint}"
            frames.append({
                "id": frame_id, "kind": "joint_axis", "parent": parent,
                "leg": leg, "joint": joint,
                "translation": [0, 0, 0], "rotation_xyz": [0, 0, 0],
                "axis_vector": [0, 0, 1],
            })
            parent = frame_id
        frames.append({
            "id": f"{leg}_foot", "kind": "foot_contact",
            "parent": parent, "leg": leg,
            "translation": [0, 0, 0], "rotation_xyz": [0, 0, 0],
        })
        for role in ("coxa", "femur", "tibia", "foot"):
            components.append({
                "id": f"{leg}_{role}", "role": role,
                "source_instance": f"SYNTHETIC::{leg}::{role}",
                "frame": root, "leg": leg,
            })
    return {
        "schema_version": "1.0", "status": "released",
        "assembly": {
            "id": "SYNTHETIC_FIXTURE_NOT_PROJECT", "revision": "TEST_ONLY",
            "source": {"file": "synthetic.step", "format": "step", "sha256": "0" * 64},
            "units": {"length": "m", "angle": "rad", "mass": "kg"},
            "rotation_convention": "extrinsic_xyz",
        },
        "frames": frames, "components": components, "collision_pair_rules": [],
    }


def get_frame(manifest, frame_id):
    return next(frame for frame in manifest["frames"] if frame["id"] == frame_id)


class KinematicJointAxisTests(unittest.TestCase):
    def test_extracts_exactly_eighteen_axes_for_six_legs(self):
        report = evaluate_joint_axes(synthetic_manifest())
        self.assertTrue(report["valid"])
        self.assertEqual(report["leg_count"], 6)
        self.assertEqual(report["joint_axis_count"], 18)
        for leg in LEGS:
            self.assertEqual(set(report["legs"][leg]), {"yaw", "hip", "knee"})

    def test_identity_frames_preserve_local_axis(self):
        report = evaluate_joint_axes(synthetic_manifest())
        self.assertEqual(
            report["legs"]["front_left"]["yaw"]["axis_body_unit"], [0.0, 0.0, 1.0]
        )

    def test_frame_rotation_maps_local_axis_into_body_frame(self):
        data = synthetic_manifest()
        get_frame(data, "front_left_yaw")["rotation_xyz"] = [0, math.pi / 2, 0]
        report = evaluate_joint_axes(data)
        axis = report["legs"]["front_left"]["yaw"]["axis_body_unit"]
        self.assertAlmostEqual(axis[0], 1.0, places=12)
        self.assertAlmostEqual(axis[1], 0.0, places=12)
        self.assertAlmostEqual(axis[2], 0.0, places=12)

    def test_axis_origin_uses_composed_body_transform(self):
        data = synthetic_manifest()
        get_frame(data, "front_left_root")["translation"] = [0.2, -0.1, 0.3]
        get_frame(data, "front_left_yaw")["translation"] = [0.05, 0, 0]
        report = evaluate_joint_axes(data)
        self.assertEqual(
            report["legs"]["front_left"]["yaw"]["origin_body_xyz_m"],
            [0.25, -0.1, 0.3],
        )

    def test_axis_vector_is_normalized(self):
        data = synthetic_manifest()
        get_frame(data, "front_left_yaw")["axis_vector"] = [0, 0, 5]
        report = evaluate_joint_axes(data)
        self.assertEqual(
            report["legs"]["front_left"]["yaw"]["axis_local_unit"], [0.0, 0.0, 1.0]
        )

    def test_missing_axis_vector_is_rejected(self):
        data = synthetic_manifest()
        del get_frame(data, "front_left_yaw")["axis_vector"]
        with self.assertRaisesRegex(ManifestError, "axis_vector"):
            evaluate_joint_axes(data)

    def test_zero_axis_vector_is_rejected(self):
        data = synthetic_manifest()
        get_frame(data, "front_left_yaw")["axis_vector"] = [0, 0, 0]
        with self.assertRaisesRegex(ManifestError, "non-zero"):
            evaluate_joint_axes(data)

    def test_non_finite_axis_vector_is_rejected(self):
        data = synthetic_manifest()
        get_frame(data, "front_left_yaw")["axis_vector"] = [0, math.inf, 1]
        with self.assertRaisesRegex(ManifestError, "finite"):
            evaluate_joint_axes(data)

    def test_boolean_and_string_axis_values_are_rejected(self):
        for invalid in ([0, True, 1], ["0", 0, 1]):
            data = synthetic_manifest()
            get_frame(data, "front_left_yaw")["axis_vector"] = invalid
            with self.subTest(invalid=invalid):
                with self.assertRaisesRegex(ManifestError, "numeric values"):
                    evaluate_joint_axes(data)

    def test_missing_joint_frame_is_rejected(self):
        data = synthetic_manifest()
        data["frames"] = [f for f in data["frames"] if f["id"] != "rear_right_knee"]
        with self.assertRaises(ManifestError):
            evaluate_joint_axes(data)

    def test_report_is_deterministic_under_frame_order_change(self):
        data = synthetic_manifest()
        baseline = evaluate_joint_axes(data)
        reordered = copy.deepcopy(data)
        reordered["frames"].reverse()
        self.assertEqual(baseline, evaluate_joint_axes(reordered))

    def test_body_pose_is_removed_from_body_relative_axis(self):
        data = synthetic_manifest()
        body = get_frame(data, "body")
        body["translation"] = [3, -2, 1]
        body["rotation_xyz"] = [0.3, -0.2, 0.7]
        baseline = evaluate_joint_axes(synthetic_manifest())
        moved = evaluate_joint_axes(data)
        baseline_axis = baseline["legs"]["middle_left"]["hip"]["axis_body_unit"]
        moved_axis = moved["legs"]["middle_left"]["hip"]["axis_body_unit"]
        for expected, actual in zip(baseline_axis, moved_axis):
            self.assertAlmostEqual(expected, actual, places=12)


if __name__ == "__main__":
    unittest.main()
