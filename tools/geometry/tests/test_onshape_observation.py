import copy
import hashlib
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from onshape_observation import (  # noqa: E402
    ObservationError, _canonical, _semantic_payload, validate_observation,
)


def transform():
    return {
        "matrix": [[1, 0, 0, 0], [0, 1, 0, 0], [0, 0, 1, 0], [0, 0, 0, 1]],
        "translation_unit": "m",
        "rotation_unit": "rad",
        "direction": "child_to_parent",
        "handedness": "right",
        "rotation_representation": "matrix",
    }


def fixture():
    raw = b'{"synthetic":"TEST_ONLY"}'
    digest = hashlib.sha256(raw).hexdigest()
    data = {
        "schema": "hexapod_onshape_observation/0.1",
        "source": {
            "server": "https://cad.onshape.com",
            "document_id": "TEST_ONLY_DOC",
            "element_id": "TEST_ONLY_ELEMENT",
            "immutable_reference_type": "microversion",
            "immutable_reference_id": "TEST_ONLY_MICROVERSION",
            "api_version": "TEST_ONLY_API_VERSION",
        },
        "extraction": {
            "adapter": "synthetic-poc",
            "adapter_commit": "0" * 40,
            "started_at_utc": "2027-01-02T12:00:00Z",
            "completed_at_utc": "2027-01-02T12:00:01Z",
            "request_count": 1,
            "all_requests_get": True,
            "warnings": [],
            "unsupported_capabilities": [],
        },
        "request_audit": [{
            "method": "GET",
            "endpoint": "/TEST_ONLY/assembly",
            "http_status": 200,
            "response_bytes": len(raw),
            "response_sha256": digest,
        }],
        "assembly": {
            "instances": [{
                "native_id": "instance-1",
                "definition_id": "part-definition-1",
                "occurrence_path": ["root", "instance-1"],
                "source_element_id": "element-1",
                "source_reference": "TEST_ONLY_MICROVERSION",
                "state": {"suppression": "unsuppressed", "visibility": "visible", "load": "loaded"},
                "raw_transform": {"raw": "TEST_ONLY"},
                "normalized_transform": transform(),
            }],
            "mates": [],
            "mate_connectors": [],
            "subassemblies": [],
            "dependencies": [],
        },
        "geometry": {"observations": [], "limitations": ["TEST_ONLY: geometry not evaluated"]},
        "integrity": {"raw_response_sha256": [digest], "normalized_snapshot_sha256": ""},
    }
    data["integrity"]["normalized_snapshot_sha256"] = hashlib.sha256(
        _canonical(_semantic_payload(data))
    ).hexdigest()
    return data


class OnshapeObservationTests(unittest.TestCase):
    def setUp(self):
        self.data = fixture()

    def test_complete_synthetic_observation_passes(self):
        report = validate_observation(self.data)
        self.assertEqual(report["status"], "PASS")
        self.assertEqual(report["instance_count"], 1)
        self.assertTrue(report["read_only_request_audit"])
        self.assertFalse(report["solver_invoked"])
        self.assertFalse(report["physical_feasibility_claimed"])

    def test_non_get_request_is_rejected(self):
        data = copy.deepcopy(self.data)
        data["request_audit"][0]["method"] = "POST"
        with self.assertRaisesRegex(ObservationError, "must be GET"):
            validate_observation(data)

    def test_all_requests_get_flag_is_mandatory(self):
        data = copy.deepcopy(self.data)
        data["extraction"]["all_requests_get"] = False
        with self.assertRaises(ObservationError):
            validate_observation(data)

    def test_mutable_workspace_reference_is_rejected(self):
        data = copy.deepcopy(self.data)
        data["source"]["immutable_reference_type"] = "workspace"
        with self.assertRaisesRegex(ObservationError, "version or microversion"):
            validate_observation(data)

    def test_request_count_must_match_audit(self):
        data = copy.deepcopy(self.data)
        data["extraction"]["request_count"] = 2
        with self.assertRaisesRegex(ObservationError, "length must equal"):
            validate_observation(data)

    def test_raw_response_hashes_must_match_audit(self):
        data = copy.deepcopy(self.data)
        data["integrity"]["raw_response_sha256"] = ["f" * 64]
        with self.assertRaisesRegex(ObservationError, "do not match"):
            validate_observation(data)

    def test_snapshot_hash_is_recomputed(self):
        data = copy.deepcopy(self.data)
        data["assembly"]["instances"][0]["definition_id"] = "tampered"
        with self.assertRaisesRegex(ObservationError, "does not match"):
            validate_observation(data)

    def test_duplicate_occurrence_ids_are_rejected(self):
        data = copy.deepcopy(self.data)
        data["assembly"]["instances"].append(copy.deepcopy(data["assembly"]["instances"][0]))
        data["integrity"]["normalized_snapshot_sha256"] = hashlib.sha256(
            _canonical(_semantic_payload(data))
        ).hexdigest()
        with self.assertRaisesRegex(ObservationError, "duplicate native_id"):
            validate_observation(data)

    def test_transform_must_be_homogeneous_4x4(self):
        data = copy.deepcopy(self.data)
        data["assembly"]["instances"][0]["normalized_transform"]["matrix"][3] = [0, 0, 1, 1]
        data["integrity"]["normalized_snapshot_sha256"] = hashlib.sha256(
            _canonical(_semantic_payload(data))
        ).hexdigest()
        with self.assertRaisesRegex(ObservationError, "homogeneous last row"):
            validate_observation(data)

    def test_non_finite_transform_is_rejected(self):
        data = copy.deepcopy(self.data)
        data["assembly"]["instances"][0]["normalized_transform"]["matrix"][0][0] = float("nan")
        with self.assertRaises(ObservationError):
            validate_observation(data)

    def test_reflection_transform_is_rejected(self):
        data = copy.deepcopy(self.data)
        data["assembly"]["instances"][0]["normalized_transform"]["matrix"][0][0] = -1
        data["integrity"]["normalized_snapshot_sha256"] = hashlib.sha256(
            _canonical(_semantic_payload(data))
        ).hexdigest()
        with self.assertRaisesRegex(ObservationError, "proper right-handed rotation"):
            validate_observation(data)

    def test_mate_must_reference_existing_connectors(self):
        data = copy.deepcopy(self.data)
        data["assembly"]["mates"] = [{
            "native_id": "mate-1",
            "mate_type": "REVOLUTE",
            "connector_native_ids": ["missing-a", "missing-b"],
            "source_reference": "TEST_ONLY_MICROVERSION",
        }]
        data["integrity"]["normalized_snapshot_sha256"] = hashlib.sha256(
            _canonical(_semantic_payload(data))
        ).hexdigest()
        with self.assertRaisesRegex(ObservationError, "unknown mate connector"):
            validate_observation(data)

    def test_non_utc_timestamp_offset_is_rejected(self):
        data = copy.deepcopy(self.data)
        data["extraction"]["started_at_utc"] = "2027-01-02T15:00:00+03:00"
        with self.assertRaisesRegex(ObservationError, "must be expressed in UTC"):
            validate_observation(data)

    def test_non_right_handed_declaration_is_rejected(self):
        data = copy.deepcopy(self.data)
        data["assembly"]["instances"][0]["normalized_transform"]["handedness"] = "left"
        data["integrity"]["normalized_snapshot_sha256"] = hashlib.sha256(
            _canonical(_semantic_payload(data))
        ).hexdigest()
        with self.assertRaisesRegex(ObservationError, "must be right"):
            validate_observation(data)

    def test_timestamp_order_is_enforced(self):
        data = copy.deepcopy(self.data)
        data["extraction"]["started_at_utc"] = "2027-01-03T12:00:00Z"
        with self.assertRaisesRegex(ObservationError, "precedes start"):
            validate_observation(data)


if __name__ == "__main__":
    unittest.main()
