import copy
import unittest
from pathlib import Path

from cad_manifest import ManifestError, validate_manifest


def synthetic_manifest():
    """Synthetic fixture only; contains no Hexapod project dimensions or CAD."""
    frames = [{
        "id": "body", "kind": "body", "parent": None,
        "translation": [0, 0, 0], "rotation_xyz": [0, 0, 0],
    }]
    components = []
    legs = ("front_left", "middle_left", "rear_left",
            "front_right", "middle_right", "rear_right")
    for leg in legs:
        root = f"{leg}_root"
        frames.append({
            "id": root, "kind": "leg_root", "parent": "body", "leg": leg,
            "translation": [0, 0, 0], "rotation_xyz": [0, 0, 0],
        })
        parent = root
        for joint in ("yaw", "hip", "knee"):
            frame_id = f"{leg}_{joint}"
            frames.append({
                "id": frame_id, "kind": "joint_axis",
                "parent": parent, "leg": leg, "joint": joint,
                "translation": [0, 0, 0], "rotation_xyz": [0, 0, 0],
            })
            parent = frame_id
        foot = f"{leg}_foot"
        frames.append({
            "id": foot, "kind": "foot_contact", "parent": parent, "leg": leg,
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
            "rotation_convention": "intrinsic_xyz",
        },
        "frames": frames,
        "components": components,
        "collision_pair_rules": [],
    }


class CadManifestTests(unittest.TestCase):
    def test_complete_synthetic_manifest_is_release_ready(self):
        result = validate_manifest(synthetic_manifest())
        self.assertTrue(result["release_ready"])
        self.assertEqual(result["frame_count"], 31)
        self.assertEqual(result["component_count"], 24)

    def test_draft_reports_missing_release_requirements(self):
        data = synthetic_manifest()
        data["status"] = "draft"
        data["frames"] = data["frames"][:1]
        data["components"] = []
        result = validate_manifest(data)
        self.assertTrue(result["valid"])
        self.assertFalse(result["release_ready"])
        self.assertTrue(result["missing_release_requirements"])

    def test_released_manifest_rejects_missing_leg_frame(self):
        data = synthetic_manifest()
        data["frames"] = [f for f in data["frames"] if f["id"] != "front_left_foot"]
        with self.assertRaisesRegex(ManifestError, "Released manifest is incomplete"):
            validate_manifest(data)

    def test_duplicate_frame_ids_rejected(self):
        data = synthetic_manifest()
        data["frames"].append(copy.deepcopy(data["frames"][0]))
        with self.assertRaisesRegex(ManifestError, "Duplicate frame id"):
            validate_manifest(data)

    def test_missing_parent_rejected(self):
        data = synthetic_manifest()
        data["frames"][1]["parent"] = "missing"
        with self.assertRaisesRegex(ManifestError, "missing parent"):
            validate_manifest(data)

    def test_frame_cycle_rejected(self):
        data = synthetic_manifest()
        data["frames"][1]["parent"] = "front_left_yaw"
        with self.assertRaisesRegex(ManifestError, "cycle"):
            validate_manifest(data)

    def test_non_finite_transform_rejected(self):
        data = synthetic_manifest()
        data["frames"][1]["translation"][0] = float("nan")
        with self.assertRaisesRegex(ManifestError, "finite"):
            validate_manifest(data)

    def test_unknown_component_frame_rejected(self):
        data = synthetic_manifest()
        data["components"][0]["frame"] = "unknown"
        with self.assertRaisesRegex(ManifestError, "missing frame"):
            validate_manifest(data)

    def test_duplicate_component_ids_rejected(self):
        data = synthetic_manifest()
        data["components"][1]["id"] = data["components"][0]["id"]
        with self.assertRaisesRegex(ManifestError, "Duplicate component id"):
            validate_manifest(data)

    def test_collision_rule_requires_known_distinct_components(self):
        data = synthetic_manifest()
        data["collision_pair_rules"] = [{
            "id": "pair-1", "classification": "excluded_by_rule",
            "component_a": "front_left_coxa",
            "component_b": "front_left_coxa",
            "rationale": "Synthetic test only",
        }]
        with self.assertRaisesRegex(ManifestError, "distinct components"):
            validate_manifest(data)

    def test_units_are_explicit_and_supported(self):
        data = synthetic_manifest()
        data["assembly"]["units"]["length"] = "inch"
        with self.assertRaisesRegex(ManifestError, "length"):
            validate_manifest(data)

    def test_sha256_format_is_enforced(self):
        data = synthetic_manifest()
        data["assembly"]["source"]["sha256"] = "not-a-hash"
        with self.assertRaisesRegex(ManifestError, "SHA256"):
            validate_manifest(data)

    def test_joint_axis_parent_chain_is_enforced(self):
        data = synthetic_manifest()
        data["frames"][2]["parent"] = "body"
        with self.assertRaisesRegex(ManifestError, "must be parented"):
            validate_manifest(data)

    def test_duplicate_semantic_joint_frame_rejected(self):
        data = synthetic_manifest()
        duplicate = copy.deepcopy(next(
            f for f in data["frames"]
            if f.get("kind") == "joint_axis"
            and f.get("leg") == "front_left" and f.get("joint") == "yaw"
        ))
        duplicate["id"] = "front_left_yaw_duplicate"
        data["frames"].append(duplicate)
        with self.assertRaisesRegex(ManifestError, "Duplicate semantic frame"):
            validate_manifest(data)

    def test_component_leg_must_match_frame_leg(self):
        data = synthetic_manifest()
        data["components"][0]["leg"] = "front_right"
        with self.assertRaisesRegex(ManifestError, "does not match"):
            validate_manifest(data)

    def test_exclusion_requires_owner_and_valid_review_date(self):
        data = synthetic_manifest()
        data["collision_pair_rules"] = [{
            "id": "pair-1", "classification": "excluded_by_rule",
            "component_a": "front_left_coxa",
            "component_b": "front_left_femur",
            "rationale": "Synthetic fixture",
        }]
        with self.assertRaisesRegex(ManifestError, "owner"):
            validate_manifest(data)
        data["collision_pair_rules"][0].update({
            "owner": "test-owner", "review_date": "2027-02-30",
        })
        with self.assertRaisesRegex(ManifestError, "valid calendar date"):
            validate_manifest(data)

    def test_intentional_interface_requires_interface_identifier(self):
        data = synthetic_manifest()
        data["collision_pair_rules"] = [{
            "id": "pair-1", "classification": "intentional_interface",
            "component_a": "front_left_coxa",
            "component_b": "front_left_femur",
            "rationale": "Synthetic fixture",
        }]
        with self.assertRaisesRegex(ManifestError, "interface_id"):
            validate_manifest(data)

    def test_duplicate_collision_pair_definition_rejected(self):
        data = synthetic_manifest()
        rule = {
            "id": "pair-1", "classification": "prohibited",
            "component_a": "front_left_coxa",
            "component_b": "front_left_femur",
            "rationale": "Synthetic fixture",
        }
        data["collision_pair_rules"] = [rule, {
            **rule, "id": "pair-2",
            "component_a": "front_left_femur",
            "component_b": "front_left_coxa",
        }]
        with self.assertRaisesRegex(ManifestError, "Duplicate collision-pair"):
            validate_manifest(data)

    def test_unhashable_enum_values_return_manifest_error(self):
        data = synthetic_manifest()
        data["status"] = []
        with self.assertRaisesRegex(ManifestError, "status"):
            validate_manifest(data)

    def test_rotation_convention_must_be_explicit(self):
        data = synthetic_manifest()
        del data["assembly"]["rotation_convention"]
        with self.assertRaisesRegex(ManifestError, "rotation_convention"):
            validate_manifest(data)

    def test_transform_values_must_be_numeric_json_values(self):
        data = synthetic_manifest()
        data["frames"][1]["translation"][0] = "0.25"
        with self.assertRaisesRegex(ManifestError, "numeric values"):
            validate_manifest(data)

    def test_source_path_cannot_escape_manifest_directory(self):
        data = synthetic_manifest()
        data["assembly"]["source"]["file"] = "../outside.step"
        with self.assertRaisesRegex(ManifestError, "must not escape"):
            validate_manifest(
                data, verify_source=True,
                base_dir=Path("/tmp/manifest-root"),
            )


if __name__ == "__main__":
    unittest.main()
