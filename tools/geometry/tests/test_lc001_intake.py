import copy
import hashlib
import json
import tempfile
import unittest
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from lc001_intake import validate_lc001_intake


GROUPS = {
    "case_definition": ["case_id", "revision", "candidate", "configuration_revision",
                       "status", "owner", "reviewer", "intended_claim", "acceptance_criteria"],
    "geometry": ["body_frame", "six_foot_datums"],
    "mass_properties": ["mass_kg", "com_world_m"],
    "gravity": ["gravity_world_m_s2"],
    "contacts": ["contacts"],
}


def complete_intake(package_root):
    artifacts = {}
    for group, fields in GROUPS.items():
        filename = f"{group}.source"
        path = Path(package_root) / filename
        path.write_text(f"synthetic TEST-ONLY source for {group}\n", encoding="utf-8")
        artifacts[group] = {
            "path": filename,
            "sha256": hashlib.sha256(path.read_bytes()).hexdigest(),
            "revision": f"{group}-fixture-r1",
            "status": "released",
            "source_owner": f"owner-{group}",
            "reviewer": f"reviewer-{group}",
            "review_date": "2027-01-01",
            "field_mapping_reviewed": True,
            "covers_fields": fields,
        }

    contacts = []
    for index in range(6):
        contacts.append({
            "id": f"foot-{index + 1}",
            "state": "active",
            "point_world_m": [float(index), float(index % 2), 0.0],
            "normal_world": [0.0, 0.0, 1.0],
            "tangent_u_world": [1.0, 0.0, 0.0],
            "tangent_v_world": [0.0, 1.0, 0.0],
            "mu": 0.5,
            "friction_evidence": {
                "source_id": "contacts-fixture-r1",
                "test_method": "synthetic fixture only",
                "conditions": "TEST-ONLY; not terrain characterization",
                "revision": "contacts-fixture-r1",
            },
        })
    return {
        "schema_version": "1.0",
        "case": {
            "case_id": "LC-001",
            "revision": "fixture-r1",
            "candidate": "Candidate C — TEST-ONLY",
            "configuration_revision": "synthetic-configuration-r1",
            "status": "released",
            "owner": "test-owner",
            "reviewer": "independent-test-reviewer",
            "intended_claim": "Contract exercise only; no robot claim.",
            "acceptance_criteria": ["Synthetic contract validation only."],
        },
        "artifacts": artifacts,
        "model_inputs": {
            "mass_kg": 5.0,
            "com_world_m": [0.0, 0.0, 0.2],
            "gravity_world_m_s2": [0.0, 0.0, -9.81],
            "contacts": contacts,
        },
        "solver": {
            "feasibility_tolerance": 1e-8,
            "step_tolerance": 1e-9,
            "rank_tolerance": 1e-10,
            "max_iterations": 1000,
        },
    }


class LC001IntakeTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.root = Path(self.temp.name)
        self.data = complete_intake(self.root)

    def tearDown(self):
        self.temp.cleanup()

    def test_complete_synthetic_fixture_reaches_adapter_gate_only(self):
        report = validate_lc001_intake(self.data, self.root)
        self.assertEqual(report["status"], "READY_FOR_SOLVER_ADAPTER")
        self.assertFalse(report["solver_invoked"])
        self.assertFalse(report["physical_feasibility_claimed"])
        self.assertEqual(len(report["solver_payload"]["contacts"]), 6)

    def test_draft_case_is_blocked(self):
        data = copy.deepcopy(self.data)
        data["case"]["status"] = "draft"
        report = validate_lc001_intake(data, self.root)
        self.assertEqual(report["status"], "BLOCKED_INPUTS_INCOMPLETE")
        self.assertTrue(any("case.status" in item for item in report["blockers"]))

    def test_case_reviewer_must_be_independent(self):
        data = copy.deepcopy(self.data)
        data["case"]["reviewer"] = data["case"]["owner"]
        report = validate_lc001_intake(data, self.root)
        self.assertTrue(any("independent" in item for item in report["blockers"]))

    def test_missing_artifact_group_blocks(self):
        data = copy.deepcopy(self.data)
        data["artifacts"].pop("mass_properties")
        report = validate_lc001_intake(data, self.root)
        self.assertTrue(any("groups mismatch" in item for item in report["blockers"]))

    def test_artifact_hash_mismatch_blocks(self):
        data = copy.deepcopy(self.data)
        data["artifacts"]["geometry"]["sha256"] = "0" * 64
        report = validate_lc001_intake(data, self.root)
        self.assertTrue(any("does not match artifact bytes" in item for item in report["blockers"]))

    def test_artifact_path_traversal_is_rejected(self):
        data = copy.deepcopy(self.data)
        outside = self.root.parent / "outside-lc001-fixture"
        outside.write_text("TEST-ONLY", encoding="utf-8")
        data["artifacts"]["geometry"]["path"] = "../outside-lc001-fixture"
        report = validate_lc001_intake(data, self.root)
        self.assertTrue(any("normalized package-relative path" in item for item in report["blockers"]))
        outside.unlink(missing_ok=True)

    def test_symlink_outside_package_is_rejected(self):
        outside = self.root.parent / "outside-lc001-symlink-fixture"
        outside.write_text("TEST-ONLY", encoding="utf-8")
        link = self.root / "external-link"
        try:
            link.symlink_to(outside)
            data = copy.deepcopy(self.data)
            data["artifacts"]["geometry"]["path"] = "external-link"
            report = validate_lc001_intake(data, self.root)
            self.assertTrue(any("escapes the case package" in item for item in report["blockers"]))
        finally:
            link.unlink(missing_ok=True)
            outside.unlink(missing_ok=True)

    def test_field_mapping_review_is_mandatory(self):
        data = copy.deepcopy(self.data)
        data["artifacts"]["contacts"]["field_mapping_reviewed"] = False
        report = validate_lc001_intake(data, self.root)
        self.assertTrue(any("field_mapping_reviewed" in item for item in report["blockers"]))

    def test_exactly_six_contacts_required(self):
        data = copy.deepcopy(self.data)
        data["model_inputs"]["contacts"].pop()
        report = validate_lc001_intake(data, self.root)
        self.assertTrue(any("exactly six" in item for item in report["blockers"]))

    def test_non_active_contact_is_blocked(self):
        data = copy.deepcopy(self.data)
        data["model_inputs"]["contacts"][2]["state"] = "uncertain"
        report = validate_lc001_intake(data, self.root)
        self.assertTrue(any("must be explicitly active" in item for item in report["blockers"]))

    def test_duplicate_contact_id_is_blocked(self):
        data = copy.deepcopy(self.data)
        data["model_inputs"]["contacts"][1]["id"] = data["model_inputs"]["contacts"][0]["id"]
        report = validate_lc001_intake(data, self.root)
        self.assertTrue(any("unique and non-empty" in item for item in report["blockers"]))

    def test_left_handed_contact_basis_is_blocked(self):
        data = copy.deepcopy(self.data)
        data["model_inputs"]["contacts"][0]["tangent_v_world"] = [0.0, -1.0, 0.0]
        report = validate_lc001_intake(data, self.root)
        self.assertTrue(any("tangent_u cross tangent_v" in item for item in report["blockers"]))

    def test_friction_evidence_is_mandatory_per_contact(self):
        data = copy.deepcopy(self.data)
        data["model_inputs"]["contacts"][0]["friction_evidence"]["test_method"] = ""
        report = validate_lc001_intake(data, self.root)
        self.assertTrue(any("friction_evidence.test_method" in item for item in report["blockers"]))

    def test_friction_evidence_must_bind_to_contacts_artifact_revision(self):
        data = copy.deepcopy(self.data)
        data["model_inputs"]["contacts"][0]["friction_evidence"]["revision"] = "unrelated-revision"
        report = validate_lc001_intake(data, self.root)
        self.assertTrue(any("must match the released contacts artifact revision" in item
                            for item in report["blockers"]))

    def test_boolean_mass_is_not_numeric(self):
        data = copy.deepcopy(self.data)
        data["model_inputs"]["mass_kg"] = True
        report = validate_lc001_intake(data, self.root)
        self.assertTrue(any("mass_kg" in item for item in report["blockers"]))

    def test_zero_gravity_is_rejected(self):
        data = copy.deepcopy(self.data)
        data["model_inputs"]["gravity_world_m_s2"] = [0.0, 0.0, 0.0]
        report = validate_lc001_intake(data, self.root)
        self.assertTrue(any("must be non-zero" in item for item in report["blockers"]))

    def test_invalid_solver_iteration_budget_is_blocked(self):
        data = copy.deepcopy(self.data)
        data["solver"]["max_iterations"] = True
        report = validate_lc001_intake(data, self.root)
        self.assertTrue(any("max_iterations" in item for item in report["blockers"]))

    def test_blocked_report_never_contains_solver_payload(self):
        data = copy.deepcopy(self.data)
        data["case"]["status"] = "draft"
        report = validate_lc001_intake(data, self.root)
        self.assertNotIn("solver_payload", report)
        self.assertFalse(report["solver_invoked"])


if __name__ == "__main__":
    unittest.main()
