import copy
import unittest
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from design_parameters import (
    DesignParametersError,
    validate_design_parameters,
    to_leg_geometry_configs,
)


def complete_config():
    # Explicitly synthetic fixture values; not project dimensions or proposals.
    legs = {}
    for leg_id in (
        "front_left", "middle_left", "rear_left",
        "front_right", "middle_right", "rear_right",
    ):
        legs[leg_id] = {
            "attachment": {"x_m": 0.1, "y_m": 0.1, "z_m": 0.0, "azimuth_rad": 0.0},
            "chain": {
                "coxa_offset_m": 0.02,
                "femur_length_m": 0.1,
                "tibia_length_m": 0.12,
            },
            "joint_limits_rad": {
                "yaw": [-0.5, 0.5],
                "hip": [-0.8, 0.8],
                "knee": [-1.2, 1.2],
            },
            "foot_contact_offset_body_local_m": [0.0, 0.0, 0.0],
        }
    return {
        "schema_version": "1.0",
        "design_id": "synthetic-test-only",
        "revision": "fixture",
        "status": "released",
        "units": {"length": "m", "angle": "rad", "mass": "kg"},
        "body": {
            "reference_frame": "body",
            "envelope_xyz_m": {"x": 0.3, "y": 0.2, "z": 0.1},
            "envelope_definition": "synthetic test fixture",
        },
        "legs": legs,
        "provenance": {
            "source_cad_file": "synthetic-fixture.step",
            "source_revision": "fixture",
            "source_sha256": "a" * 64,
            "parameter_review_owner": "test-fixture",
            "review_date": "2027-01-01",
            "unresolved_items": [],
        },
    }


class DesignParametersTests(unittest.TestCase):
    def test_complete_synthetic_fixture_validates(self):
        report = validate_design_parameters(complete_config())
        self.assertTrue(report["analysis_ready"])
        self.assertEqual(report["leg_count"], 6)
        self.assertEqual(report["joint_count"], 18)

    def test_template_draft_rejected_for_analysis(self):
        template = Path(__file__).resolve().parents[3] / "config/mechanical-design/design-parameters.template.json"
        data = __import__("json").loads(template.read_text())
        with self.assertRaises(DesignParametersError):
            validate_design_parameters(data)

    def test_draft_rejected_even_when_values_complete(self):
        data = complete_config()
        data["status"] = "draft"
        with self.assertRaises(DesignParametersError):
            validate_design_parameters(data)

    def test_exact_six_leg_ids_required(self):
        data = complete_config()
        data["legs"].pop("rear_right")
        with self.assertRaises(DesignParametersError):
            validate_design_parameters(data)

    def test_null_attachment_rejected(self):
        data = complete_config()
        data["legs"]["front_left"]["attachment"]["x_m"] = None
        with self.assertRaises(DesignParametersError):
            validate_design_parameters(data)

    def test_boolean_is_not_numeric(self):
        data = complete_config()
        data["legs"]["front_left"]["chain"]["femur_length_m"] = True
        with self.assertRaises(DesignParametersError):
            validate_design_parameters(data)

    def test_non_finite_length_rejected(self):
        data = complete_config()
        data["legs"]["front_left"]["chain"]["femur_length_m"] = float("inf")
        with self.assertRaises(DesignParametersError):
            validate_design_parameters(data)

    def test_negative_coxa_rejected(self):
        data = complete_config()
        data["legs"]["front_left"]["chain"]["coxa_offset_m"] = -0.01
        with self.assertRaises(DesignParametersError):
            validate_design_parameters(data)

    def test_zero_femur_rejected(self):
        data = complete_config()
        data["legs"]["front_left"]["chain"]["femur_length_m"] = 0
        with self.assertRaises(DesignParametersError):
            validate_design_parameters(data)

    def test_reversed_joint_interval_rejected(self):
        data = complete_config()
        data["legs"]["middle_left"]["joint_limits_rad"]["hip"] = [1.0, -1.0]
        with self.assertRaises(DesignParametersError):
            validate_design_parameters(data)

    def test_equal_joint_interval_rejected(self):
        data = complete_config()
        data["legs"]["middle_left"]["joint_limits_rad"]["knee"] = [0.2, 0.2]
        with self.assertRaises(DesignParametersError):
            validate_design_parameters(data)

    def test_incomplete_provenance_rejected(self):
        data = complete_config()
        data["provenance"]["source_cad_file"] = None
        with self.assertRaises(DesignParametersError):
            validate_design_parameters(data)

    def test_invalid_sha256_rejected(self):
        data = complete_config()
        data["provenance"]["source_sha256"] = "not-a-hash"
        with self.assertRaises(DesignParametersError):
            validate_design_parameters(data)

    def test_invalid_review_date_rejected(self):
        data = complete_config()
        data["provenance"]["review_date"] = "01/01/2027"
        with self.assertRaises(DesignParametersError):
            validate_design_parameters(data)

    def test_unresolved_items_rejected(self):
        data = complete_config()
        data["provenance"]["unresolved_items"] = ["pending CAD datum"]
        with self.assertRaises(DesignParametersError):
            validate_design_parameters(data)

    def test_body_envelope_must_be_positive(self):
        data = complete_config()
        data["body"]["envelope_xyz_m"]["x"] = 0
        with self.assertRaises(DesignParametersError):
            validate_design_parameters(data)

    def test_units_are_not_silently_converted(self):
        data = complete_config()
        data["units"]["length"] = "mm"
        with self.assertRaises(DesignParametersError):
            validate_design_parameters(data)

    def test_adapter_maps_all_six_legs_to_existing_schema(self):
        geometry = to_leg_geometry_configs(complete_config())
        self.assertEqual(len(geometry), 6)
        self.assertEqual(
            set(geometry["front_left"]),
            {"attachment", "leg"},
        )
        self.assertEqual(
            set(geometry["front_left"]["leg"]["joint_limits_rad"]),
            {"yaw", "hip", "knee"},
        )

    def test_adapter_does_not_mutate_input(self):
        data = complete_config()
        before = copy.deepcopy(data)
        to_leg_geometry_configs(data)
        self.assertEqual(data, before)


if __name__ == "__main__":
    unittest.main()
