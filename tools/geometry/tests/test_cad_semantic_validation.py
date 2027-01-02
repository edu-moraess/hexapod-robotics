import copy
import hashlib
import json
import tempfile
import unittest
from pathlib import Path

from cad_semantic_validation import validate_cad_semantics
from test_cad_manifest import synthetic_manifest


def fixture(root):
    cad = root / "synthetic.step"
    cad.write_bytes(b"SYNTHETIC TEST-ONLY CAD bytes; not project geometry.")
    manifest = synthetic_manifest()
    manifest["assembly"]["source"]["sha256"] = hashlib.sha256(cad.read_bytes()).hexdigest()
    for frame in manifest["frames"]:
        if frame["kind"] == "joint_axis":
            frame["axis_vector"] = [0.0, 0.0, 1.0]
    snapshot = {
        "frames": copy.deepcopy(manifest["frames"]),
        "components": copy.deepcopy(manifest["components"]),
    }
    inventory = {
        "schema_version": "1.0",
        "schema": "cad_semantic_inventory/1.0",
        "assembly": {
            "id": manifest["assembly"]["id"],
            "revision": manifest["assembly"]["revision"],
            "source": copy.deepcopy(manifest["assembly"]["source"]),
        },
        "extraction": {
            "mode": "automated",
            "tool": "synthetic-fixture-generator",
            "tool_version": "TEST_ONLY",
            "adapter": "synthetic-adapter",
            "adapter_version": "TEST_ONLY",
            "record_id": "SYNTHETIC-EXTRACTION-001",
            "source_sha256": manifest["assembly"]["source"]["sha256"],
            "execution_record": {"note": "TEST_ONLY; not a real CAD extraction"},
        },
        "semantic_snapshot": snapshot,
        "review": {
            "source_owner": "synthetic-owner",
            "independent_reviewer": "synthetic-independent-reviewer",
            "review_date": "2027-01-02",
            "field_mapping_reviewed": True,
            "review_record": "TEST_ONLY",
        },
    }
    return manifest, inventory


class CadSemanticValidationTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.root = Path(self.temp.name)
        self.manifest, self.inventory = fixture(self.root)

    def tearDown(self):
        self.temp.cleanup()

    def test_complete_synthetic_inventory_passes_with_limited_claim(self):
        report = validate_cad_semantics(self.manifest, self.inventory, self.root)
        self.assertEqual(report["status"], "PASS")
        self.assertEqual(report["frame_count"], 31)
        self.assertEqual(report["component_count"], 24)
        self.assertEqual(report["joint_axis_count"], 18)
        self.assertFalse(report["solver_invoked"])
        self.assertFalse(report["physical_feasibility_claimed"])

    def test_missing_component_is_mismatch(self):
        data = copy.deepcopy(self.inventory)
        data["semantic_snapshot"]["components"].pop()
        report = validate_cad_semantics(self.manifest, data, self.root)
        self.assertEqual(report["status"], "MISMATCH")
        self.assertTrue(any("missing components" in item for item in report["mismatches"]))

    def test_unexpected_frame_is_mismatch(self):
        data = copy.deepcopy(self.inventory)
        extra = copy.deepcopy(data["semantic_snapshot"]["frames"][0])
        extra["id"] = "unexpected-frame"
        data["semantic_snapshot"]["frames"].append(extra)
        report = validate_cad_semantics(self.manifest, data, self.root)
        self.assertEqual(report["status"], "MISMATCH")
        self.assertTrue(any("unexpected frames" in item for item in report["mismatches"]))

    def test_role_or_transform_change_is_mismatch(self):
        data = copy.deepcopy(self.inventory)
        data["semantic_snapshot"]["components"][0]["role"] = "other"
        report = validate_cad_semantics(self.manifest, data, self.root)
        self.assertEqual(report["status"], "MISMATCH")

    def test_source_hash_mismatch_is_mismatch(self):
        data = copy.deepcopy(self.inventory)
        data["assembly"]["source"]["sha256"] = "f" * 64
        report = validate_cad_semantics(self.manifest, data, self.root)
        self.assertEqual(report["status"], "MISMATCH")
        # The CAD bytes still match the manifest; it is the inventory's claim
        # about those bytes that mismatches.
        self.assertTrue(report["source_sha256_verified"])
        self.assertTrue(any("assembly.source.sha256" in item for item in report["mismatches"]))

    def test_missing_independent_review_blocks(self):
        data = copy.deepcopy(self.inventory)
        data["review"]["independent_reviewer"] = data["review"]["source_owner"]
        report = validate_cad_semantics(self.manifest, data, self.root)
        self.assertEqual(report["status"], "BLOCKED")
        self.assertTrue(any("must differ" in item for item in report["blockers"]))

    def test_missing_field_mapping_review_blocks(self):
        data = copy.deepcopy(self.inventory)
        data["review"]["field_mapping_reviewed"] = False
        report = validate_cad_semantics(self.manifest, data, self.root)
        self.assertEqual(report["status"], "BLOCKED")

    def test_unknown_extraction_method_blocks(self):
        data = copy.deepcopy(self.inventory)
        data["extraction"]["mode"] = "unknown"
        report = validate_cad_semantics(self.manifest, data, self.root)
        self.assertEqual(report["status"], "BLOCKED")

    def test_automated_extraction_requires_execution_record(self):
        data = copy.deepcopy(self.inventory)
        data["extraction"].pop("execution_record")
        report = validate_cad_semantics(self.manifest, data, self.root)
        self.assertEqual(report["status"], "BLOCKED")

    def test_manual_extraction_requires_method_description(self):
        data = copy.deepcopy(self.inventory)
        data["extraction"]["mode"] = "manual_reviewed"
        data["extraction"]["manual_method"] = None
        report = validate_cad_semantics(self.manifest, data, self.root)
        self.assertEqual(report["status"], "BLOCKED")

    def test_path_traversal_is_rejected(self):
        data = copy.deepcopy(self.manifest)
        data["assembly"]["source"]["file"] = "../outside.step"
        with self.assertRaises(ValueError):
            validate_cad_semantics(data, self.inventory, self.root)

    def test_inventory_order_does_not_change_result(self):
        first = validate_cad_semantics(self.manifest, self.inventory, self.root)
        data = copy.deepcopy(self.inventory)
        data["semantic_snapshot"]["frames"].reverse()
        data["semantic_snapshot"]["components"].reverse()
        second = validate_cad_semantics(self.manifest, data, self.root)
        self.assertEqual(first, second)

    def test_source_bytes_are_rehashed_not_trusted_from_metadata(self):
        (self.root / "synthetic.step").write_bytes(b"modified TEST-ONLY bytes")
        report = validate_cad_semantics(self.manifest, self.inventory, self.root)
        self.assertEqual(report["status"], "MISMATCH")
        self.assertFalse(report["source_sha256_verified"])


if __name__ == "__main__":
    unittest.main()
