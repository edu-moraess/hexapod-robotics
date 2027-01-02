import hashlib
import json
import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from onshape_evidence_package import (  # noqa: E402
    EvidencePackageError, SCHEMA, validate_evidence_package,
)


class RawEvidencePackageTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.root = Path(self.temp.name)
        self.raw = b'{"fixture":"TEST_ONLY","count":1}'
        (self.root / "responses").mkdir()
        (self.root / "responses" / "r-001.json").write_bytes(self.raw)
        digest = hashlib.sha256(self.raw).hexdigest()
        self.observation = {
            "extraction": {"all_requests_get": True, "request_count": 1},
            "request_audit": [{
                "request_id": "r-001",
                "method": "GET",
                "http_status": 200,
                "response_bytes": len(self.raw),
                "response_sha256": digest,
            }],
        }
        self.manifest = {
            "schema": SCHEMA,
            "files": [{
                "request_id": "r-001",
                "path": "responses/r-001.json",
                "byte_count": len(self.raw),
                "sha256": digest,
                "content_type": "application/json",
            }],
        }

    def tearDown(self):
        self.temp.cleanup()

    def test_complete_synthetic_package_passes(self):
        report = validate_evidence_package(self.observation, self.manifest, self.root)
        self.assertEqual(report["status"], "PASS")
        self.assertEqual(report["verified_response_count"], 1)
        self.assertEqual(report["verified_total_bytes"], len(self.raw))

    def test_tampered_raw_bytes_are_rejected(self):
        (self.root / "responses" / "r-001.json").write_bytes(b'{"tampered":true}')
        with self.assertRaisesRegex(EvidencePackageError, "byte_count|SHA-256"):
            validate_evidence_package(self.observation, self.manifest, self.root)


    def test_same_size_raw_tampering_is_caught_by_recomputed_hash(self):
        tampered = self.raw.replace(b"TEST_ONLY", b"BEST_ONLY")
        self.assertEqual(len(tampered), len(self.raw))
        (self.root / "responses" / "r-001.json").write_bytes(tampered)
        with self.assertRaisesRegex(EvidencePackageError, "SHA-256 does not match"):
            validate_evidence_package(self.observation, self.manifest, self.root)

    def test_missing_raw_artifact_is_rejected(self):
        (self.root / "responses" / "r-001.json").unlink()
        with self.assertRaisesRegex(EvidencePackageError, "missing or escapes"):
            validate_evidence_package(self.observation, self.manifest, self.root)

    def test_manifest_must_cover_exact_audit_ids(self):
        self.manifest["files"] = []
        with self.assertRaisesRegex(EvidencePackageError, "IDs differ"):
            validate_evidence_package(self.observation, self.manifest, self.root)

    def test_path_traversal_is_rejected(self):
        self.manifest["files"][0]["path"] = "../r-001.json"
        with self.assertRaisesRegex(EvidencePackageError, "safe relative path"):
            validate_evidence_package(self.observation, self.manifest, self.root)

    def test_duplicate_manifest_path_is_rejected(self):
        second = dict(self.manifest["files"][0], request_id="r-002")
        self.manifest["files"].append(second)
        self.observation["request_audit"].append(dict(
            self.observation["request_audit"][0], request_id="r-002"
        ))
        # Keep the fixture internally consistent so validation reaches the
        # duplicate-path invariant rather than failing at the request-count gate.
        self.observation["extraction"]["request_count"] = len(
            self.observation["request_audit"]
        )
        with self.assertRaisesRegex(EvidencePackageError, "duplicate artifact path"):
            validate_evidence_package(self.observation, self.manifest, self.root)

    def test_non_get_audit_is_rejected(self):
        self.observation["request_audit"][0]["method"] = "POST"
        with self.assertRaisesRegex(EvidencePackageError, "is not GET"):
            validate_evidence_package(self.observation, self.manifest, self.root)

    def test_non_json_response_is_rejected(self):
        (self.root / "responses" / "r-001.json").write_bytes(b"not-json")
        raw = b"not-json"
        digest = hashlib.sha256(raw).hexdigest()
        self.observation["request_audit"][0].update(
            response_bytes=len(raw), response_sha256=digest
        )
        self.manifest["files"][0].update(
            byte_count=len(raw), sha256=digest
        )
        with self.assertRaisesRegex(EvidencePackageError, "not valid UTF-8 JSON"):
            validate_evidence_package(self.observation, self.manifest, self.root)


    def test_audit_requires_successful_http_status(self):
        self.observation["request_audit"][0]["http_status"] = 500
        with self.assertRaisesRegex(EvidencePackageError, "successful 2xx"):
            validate_evidence_package(self.observation, self.manifest, self.root)

    def test_declared_request_count_must_match_audit(self):
        self.observation["extraction"]["request_count"] = 2
        with self.assertRaisesRegex(EvidencePackageError, "request_count"):
            validate_evidence_package(self.observation, self.manifest, self.root)

    def test_audit_boolean_byte_count_is_rejected(self):
        self.observation["request_audit"][0]["response_bytes"] = True
        with self.assertRaisesRegex(EvidencePackageError, "response_bytes"):
            validate_evidence_package(self.observation, self.manifest, self.root)

    def test_symlink_artifact_is_rejected(self):
        target = self.root / "outside.json"
        target.write_bytes(self.raw)
        link = self.root / "responses" / "linked.json"
        link.symlink_to(target)
        self.manifest["files"][0]["path"] = "responses/linked.json"
        with self.assertRaisesRegex(EvidencePackageError, "symlinks"):
            validate_evidence_package(self.observation, self.manifest, self.root)


if __name__ == "__main__":
    unittest.main()
