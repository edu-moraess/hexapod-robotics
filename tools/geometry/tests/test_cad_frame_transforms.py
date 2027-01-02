import copy
import math
import unittest

from cad_frame_transforms import (
    evaluate_frame_transforms,
    rotation_from_xyz,
    transform_point,
)
from cad_manifest import ManifestError


LEGS = (
    "front_left", "middle_left", "rear_left",
    "front_right", "middle_right", "rear_right",
)


def synthetic_manifest():
    """Synthetic fixture only; no project dimensions or CAD geometry."""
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
        "schema_version": "1.0",
        "status": "released",
        "assembly": {
            "id": "SYNTHETIC_FIXTURE_NOT_PROJECT",
            "revision": "TEST_ONLY",
            "source": {
                "file": "synthetic.step", "format": "step",
                "sha256": "0" * 64,
            },
            "units": {"length": "m", "angle": "rad", "mass": "kg"},
            "rotation_convention": "extrinsic_xyz",
        },
        "frames": frames,
        "components": components,
        "collision_pair_rules": [],
    }


def frame(data, frame_id):
    return next(item for item in data["frames"] if item["id"] == frame_id)


def assert_vector_close(test, actual, expected, places=12):
    for a, e in zip(actual, expected):
        test.assertAlmostEqual(a, e, places=places)


class CadFrameTransformTests(unittest.TestCase):
    def test_all_frames_receive_assembly_and_body_transforms(self):
        data = synthetic_manifest()
        result = evaluate_frame_transforms(data)
        self.assertTrue(result["valid"])
        self.assertEqual(result["frame_count"], 31)
        self.assertEqual(set(result["frames"]), {item["id"] for item in data["frames"]})
        self.assertEqual(result["output_units"], {"length": "m", "angle": "rad"})

    def test_body_frame_is_identity_in_body_relative_coordinates(self):
        data = synthetic_manifest()
        frame(data, "body")["translation"] = [2.0, -1.0, 0.5]
        frame(data, "body")["rotation_xyz"] = [0.2, -0.3, 0.4]
        result = evaluate_frame_transforms(data)
        body_transform = result["frames"]["body"]["body_T_frame_m"]
        assert_vector_close(self, [body_transform[i][j] for i in range(4) for j in range(4)],
                            [1, 0, 0, 0, 0, 1, 0, 0, 0, 0, 1, 0, 0, 0, 0, 1])

    def test_nested_translations_compose_in_parent_orientation(self):
        data = synthetic_manifest()
        root = frame(data, "front_left_root")
        yaw = frame(data, "front_left_yaw")
        hip = frame(data, "front_left_hip")
        root["translation"] = [1, 0, 0]
        yaw["translation"] = [1, 0, 0]
        yaw["rotation_xyz"] = [0, 0, math.pi / 2]
        hip["translation"] = [1, 0, 0]
        result = evaluate_frame_transforms(data)
        assert_vector_close(
            self,
            result["frames"]["front_left_hip"]["origin_body_xyz_m"],
            [2, 1, 0],
        )

    def test_body_relative_transform_removes_root_assembly_pose(self):
        data = synthetic_manifest()
        frame(data, "body")["translation"] = [4, -2, 1]
        frame(data, "body")["rotation_xyz"] = [0, 0, math.pi / 2]
        frame(data, "front_left_root")["translation"] = [1, 0, 0]
        result = evaluate_frame_transforms(data)
        assert_vector_close(
            self,
            result["frames"]["front_left_root"]["origin_body_xyz_m"],
            [1, 0, 0],
        )
        assert_vector_close(
            self,
            [result["frames"]["front_left_root"]["assembly_T_frame_m"][i][3]
             for i in range(3)],
            [4, -1, 1],
        )

    def test_millimetres_and_degrees_are_normalized(self):
        data = synthetic_manifest()
        data["assembly"]["units"].update({"length": "mm", "angle": "deg"})
        frame(data, "front_left_root")["translation"] = [100, 0, 0]
        frame(data, "front_left_root")["rotation_xyz"] = [0, 0, 90]
        frame(data, "front_left_yaw")["translation"] = [100, 0, 0]
        result = evaluate_frame_transforms(data)
        assert_vector_close(
            self,
            result["frames"]["front_left_yaw"]["origin_body_xyz_m"],
            [0.1, 0.1, 0],
        )

    def test_intrinsic_and_extrinsic_xyz_are_distinct_for_noncommuting_angles(self):
        angles = (0.4, -0.7, 1.1)
        intrinsic = rotation_from_xyz(angles, "intrinsic_xyz")
        extrinsic = rotation_from_xyz(angles, "extrinsic_xyz")
        self.assertNotEqual(intrinsic, extrinsic)

    def test_rotation_matrices_are_orthonormal_and_proper(self):
        for convention in ("intrinsic_xyz", "extrinsic_xyz"):
            rotation = rotation_from_xyz((0.3, -0.8, 1.2), convention)
            for i in range(3):
                for j in range(3):
                    dot = sum(rotation[k][i] * rotation[k][j] for k in range(3))
                    self.assertAlmostEqual(dot, 1.0 if i == j else 0.0, places=12)
            determinant = (
                rotation[0][0] * (rotation[1][1] * rotation[2][2] - rotation[1][2] * rotation[2][1])
                - rotation[0][1] * (rotation[1][0] * rotation[2][2] - rotation[1][2] * rotation[2][0])
                + rotation[0][2] * (rotation[1][0] * rotation[2][1] - rotation[1][1] * rotation[2][0])
            )
            self.assertAlmostEqual(determinant, 1.0, places=12)

    def test_transform_point_applies_rotation_and_translation(self):
        rotation = rotation_from_xyz((0, 0, math.pi / 2), "extrinsic_xyz")
        matrix = (
            (rotation[0][0], rotation[0][1], rotation[0][2], 2.0),
            (rotation[1][0], rotation[1][1], rotation[1][2], 3.0),
            (rotation[2][0], rotation[2][1], rotation[2][2], 4.0),
            (0, 0, 0, 1),
        )
        assert_vector_close(self, transform_point(matrix, (1, 0, 0)), (2, 4, 4))

    def test_frame_input_order_does_not_change_composition(self):
        data = synthetic_manifest()
        frame(data, "front_left_root")["translation"] = [0.3, -0.2, 0.1]
        baseline = evaluate_frame_transforms(data)
        shuffled = copy.deepcopy(data)
        shuffled["frames"].reverse()
        reordered = evaluate_frame_transforms(shuffled)
        self.assertEqual(
            baseline["frames"]["front_left_foot"]["body_T_frame_m"],
            reordered["frames"]["front_left_foot"]["body_T_frame_m"],
        )

    def test_invalid_manifest_is_rejected_before_composition(self):
        data = synthetic_manifest()
        data["assembly"]["units"]["length"] = "inch"
        with self.assertRaisesRegex(ManifestError, "length"):
            evaluate_frame_transforms(data)

    def test_unknown_rotation_convention_is_rejected(self):
        with self.assertRaisesRegex(ManifestError, "rotation convention"):
            rotation_from_xyz((0, 0, 0), "ambiguous_xyz")

    def test_point_requires_finite_three_vector(self):
        identity = (
            (1, 0, 0, 0), (0, 1, 0, 0),
            (0, 0, 1, 0), (0, 0, 0, 1),
        )
        with self.assertRaises(ManifestError):
            transform_point(identity, (1, 2))
        with self.assertRaises(ManifestError):
            transform_point(identity, (1, math.inf, 3))


if __name__ == "__main__":
    unittest.main()
