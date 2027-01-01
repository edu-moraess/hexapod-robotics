#!/usr/bin/env python3
"""Fail-closed intake gate for the LC-001 six-contact static case.

This module validates provenance and physical-input completeness. It does not
run the contact solver or establish mechanical/physical feasibility.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import math
import re
from datetime import date
from pathlib import Path
from typing import Any

SCHEMA_VERSION = "1.0"
ARTIFACT_GROUPS = {
    "case_definition", "geometry", "mass_properties", "gravity", "contacts"
}
REQUIRED_FIELDS = {
    "case_definition": {"case_id", "revision", "candidate", "configuration_revision",
                        "status", "owner", "reviewer", "intended_claim",
                        "acceptance_criteria"},
    "geometry": {"body_frame", "six_foot_datums"},
    "mass_properties": {"mass_kg", "com_world_m"},
    "gravity": {"gravity_world_m_s2"},
    "contacts": {"contacts"},
}


class IntakeError(ValueError):
    """Raised for malformed intake documents; incomplete evidence is a blocker."""


def _mapping(value: Any, label: str) -> dict:
    if not isinstance(value, dict):
        raise IntakeError(f"{label} must be an object.")
    return value


def _text(value: Any, label: str) -> str:
    if not isinstance(value, str) or not value.strip():
        raise IntakeError(f"{label} must be a non-empty string.")
    return value.strip()


def _number(value: Any, label: str, *, positive: bool = False,
            non_negative: bool = False) -> float:
    if isinstance(value, bool) or not isinstance(value, (int, float)):
        raise IntakeError(f"{label} must be a finite number.")
    result = float(value)
    if not math.isfinite(result):
        raise IntakeError(f"{label} must be finite.")
    if positive and result <= 0:
        raise IntakeError(f"{label} must be > 0.")
    if non_negative and result < 0:
        raise IntakeError(f"{label} must be >= 0.")
    return result


def _vector3(value: Any, label: str) -> list[float]:
    if not isinstance(value, list) or len(value) != 3:
        raise IntakeError(f"{label} must contain exactly three numbers.")
    return [_number(v, f"{label}[{i}]") for i, v in enumerate(value)]


def _dot(a, b):
    return sum(x * y for x, y in zip(a, b))


def _cross(a, b):
    return [a[1] * b[2] - a[2] * b[1],
            a[2] * b[0] - a[0] * b[2],
            a[0] * b[1] - a[1] * b[0]]


def _norm(a):
    return math.sqrt(_dot(a, a))


def _iso_date(value: Any, label: str) -> str:
    if not isinstance(value, str):
        raise IntakeError(f"{label} must be an ISO date.")
    try:
        parsed = date.fromisoformat(value)
    except ValueError as exc:
        raise IntakeError(f"{label} must be an ISO date.") from exc
    if parsed.isoformat() != value:
        raise IntakeError(f"{label} must use canonical YYYY-MM-DD.")
    return value


def _verify_artifact(root: Path, record: dict, group: str, blockers: list[str]) -> None:
    prefix = f"artifacts.{group}"
    if record.get("status") != "released":
        blockers.append(f"{prefix}.status must be released.")
    if record.get("field_mapping_reviewed") is not True:
        blockers.append(f"{prefix}.field_mapping_reviewed must be true.")
    owner = record.get("source_owner")
    reviewer = record.get("reviewer")
    if not isinstance(owner, str) or not owner.strip():
        blockers.append(f"{prefix}.source_owner is missing.")
    if not isinstance(reviewer, str) or not reviewer.strip():
        blockers.append(f"{prefix}.reviewer is missing.")
    elif isinstance(owner, str) and reviewer.strip() == owner.strip():
        blockers.append(f"{prefix}.reviewer must be independent of source_owner.")
    try:
        _iso_date(record.get("review_date"), f"{prefix}.review_date")
    except IntakeError as exc:
        blockers.append(str(exc))
    revision = record.get("revision")
    if not isinstance(revision, str) or not revision.strip():
        blockers.append(f"{prefix}.revision is missing.")
    relative = record.get("path")
    digest = record.get("sha256")
    if not isinstance(relative, str) or not relative.strip():
        blockers.append(f"{prefix}.path is missing.")
        return
    relative_path = Path(relative)
    if relative_path.is_absolute() or ".." in relative_path.parts:
        blockers.append(f"{prefix}.path must be a normalized package-relative path.")
        return
    if not isinstance(digest, str) or not re.fullmatch(r"[0-9a-fA-F]{64}", digest):
        blockers.append(f"{prefix}.sha256 must be a 64-character hexadecimal digest.")
        return
    try:
        root_real = root.resolve(strict=True)
        artifact = (root_real / relative).resolve(strict=True)
        artifact.relative_to(root_real)
        if not artifact.is_file():
            raise OSError("not a regular file")
        actual = hashlib.sha256(artifact.read_bytes()).hexdigest()
    except (OSError, ValueError) as exc:
        blockers.append(f"{prefix}.path is missing, inaccessible, or escapes the case package: {exc}")
        return
    if actual.lower() != digest.lower():
        blockers.append(f"{prefix}.sha256 does not match artifact bytes.")


def validate_lc001_intake(data: dict, package_root: str | Path) -> dict:
    """Return BLOCKED_INPUTS_INCOMPLETE or READY_FOR_SOLVER_ADAPTER.

    READY means only that this intake contract passed. The caller must still
    perform independent review and must not interpret it as physical approval.
    """
    root = _mapping(data, "intake")
    if root.get("schema_version") != SCHEMA_VERSION:
        raise IntakeError(f"schema_version must be {SCHEMA_VERSION!r}.")
    blockers: list[str] = []
    identity = _mapping(root.get("case"), "case")
    for field in ("case_id", "revision", "candidate", "configuration_revision",
                  "owner", "reviewer", "intended_claim"):
        if not isinstance(identity.get(field), str) or not identity[field].strip():
            blockers.append(f"case.{field} is required.")
    if identity.get("case_id") != "LC-001":
        blockers.append("case.case_id must be LC-001.")
    if identity.get("status") != "released":
        blockers.append("case.status must be released.")
    if identity.get("owner") and identity.get("reviewer") == identity.get("owner"):
        blockers.append("case.reviewer must be independent of case.owner.")
    criteria = identity.get("acceptance_criteria")
    if not isinstance(criteria, list) or not criteria or any(
            not isinstance(item, str) or not item.strip() for item in criteria):
        blockers.append("case.acceptance_criteria must contain predeclared, non-empty criteria.")

    artifacts = _mapping(root.get("artifacts"), "artifacts")
    if set(artifacts) != ARTIFACT_GROUPS:
        missing = sorted(ARTIFACT_GROUPS - set(artifacts))
        extra = sorted(set(artifacts) - ARTIFACT_GROUPS)
        blockers.append(f"artifacts groups mismatch; missing={missing}, extra={extra}.")
    for group in sorted(ARTIFACT_GROUPS & set(artifacts)):
        record = _mapping(artifacts[group], f"artifacts.{group}")
        _verify_artifact(Path(package_root), record, group, blockers)
        covers = record.get("covers_fields")
        if (not isinstance(covers, list)
                or any(not isinstance(item, str) for item in covers)
                or not REQUIRED_FIELDS[group].issubset(set(covers))):
            blockers.append(
                f"artifacts.{group}.covers_fields must include {sorted(REQUIRED_FIELDS[group])}."
            )

    model = _mapping(root.get("model_inputs"), "model_inputs")
    try:
        mass = _number(model.get("mass_kg"), "model_inputs.mass_kg", positive=True)
        com = _vector3(model.get("com_world_m"), "model_inputs.com_world_m")
        gravity = _vector3(model.get("gravity_world_m_s2"),
                           "model_inputs.gravity_world_m_s2")
        if _norm(gravity) <= 1e-12:
            blockers.append("model_inputs.gravity_world_m_s2 must be non-zero.")
    except IntakeError as exc:
        blockers.append(str(exc))
        mass, com, gravity = None, None, None

    contacts = model.get("contacts")
    parsed_contacts = []
    if not isinstance(contacts, list) or len(contacts) != 6:
        blockers.append("model_inputs.contacts must contain exactly six explicit foot contacts.")
        contacts = []
    seen = set()
    for index, contact in enumerate(contacts):
        label = f"model_inputs.contacts[{index}]"
        if not isinstance(contact, dict):
            blockers.append(f"{label} must be an object.")
            continue
        cid = contact.get("id")
        if not isinstance(cid, str) or not cid.strip() or cid in seen:
            blockers.append(f"{label}.id must be unique and non-empty.")
            continue
        seen.add(cid)
        if contact.get("state") != "active":
            blockers.append(f"{label}.state must be explicitly active for LC-001.")
        try:
            point = _vector3(contact.get("point_world_m"), f"{label}.point_world_m")
            normal = _vector3(contact.get("normal_world"), f"{label}.normal_world")
            tangent_u = _vector3(contact.get("tangent_u_world"), f"{label}.tangent_u_world")
            tangent_v = _vector3(contact.get("tangent_v_world"), f"{label}.tangent_v_world")
            mu = _number(contact.get("mu"), f"{label}.mu", non_negative=True)
            if any(abs(_norm(v) - 1.0) > 1e-8 for v in (normal, tangent_u, tangent_v)):
                blockers.append(f"{label} basis vectors must be unit length.")
            if max(abs(_dot(normal, tangent_u)), abs(_dot(normal, tangent_v)),
                   abs(_dot(tangent_u, tangent_v))) > 1e-8:
                blockers.append(f"{label} basis vectors must be mutually orthogonal.")
            if _norm([a-b for a, b in zip(_cross(tangent_u, tangent_v), normal)]) > 1e-8:
                blockers.append(f"{label} basis must satisfy tangent_u cross tangent_v = normal.")
            evidence = contact.get("friction_evidence")
            if not isinstance(evidence, dict):
                blockers.append(f"{label}.friction_evidence is required.")
            else:
                for field in ("source_id", "test_method", "conditions", "revision"):
                    if not isinstance(evidence.get(field), str) or not evidence[field].strip():
                        blockers.append(f"{label}.friction_evidence.{field} is required.")
                contact_source = artifacts.get("contacts", {}).get("revision")
                if evidence.get("source_id") != contact_source:
                    blockers.append(f"{label}.friction_evidence.source_id must match the released contacts artifact revision.")
                if evidence.get("revision") != contact_source:
                    blockers.append(f"{label}.friction_evidence.revision must match the released contacts artifact revision.")
            parsed_contacts.append({
                "id": cid, "state": contact.get("state"),
                "point_world_m": point, "normal_world": normal,
                "tangent_u_world": tangent_u, "tangent_v_world": tangent_v, "mu": mu,
            })
        except IntakeError as exc:
            blockers.append(str(exc))

    solver = _mapping(root.get("solver"), "solver")
    for field in ("feasibility_tolerance", "step_tolerance", "rank_tolerance"):
        try:
            _number(solver.get(field), f"solver.{field}", positive=True)
        except IntakeError as exc:
            blockers.append(str(exc))
    iterations = solver.get("max_iterations")
    if isinstance(iterations, bool) or not isinstance(iterations, int) or iterations < 1:
        blockers.append("solver.max_iterations must be a positive integer.")

    if blockers:
        return {
            "schema": "hexapod_lc001_intake_report/1.0",
            "status": "BLOCKED_INPUTS_INCOMPLETE",
            "case_id": identity.get("case_id"),
            "blockers": sorted(set(blockers)),
            "solver_invoked": False,
            "physical_feasibility_claimed": False,
        }

    # Adapter payload is emitted only after every evidence gate has passed.
    source_revisions = sorted({artifacts[group]["revision"] for group in ARTIFACT_GROUPS})
    payload = {
        "schema_version": "1.0",
        "mass_kg": mass,
        "com_world_m": com,
        "gravity_world_m_s2": gravity,
        "contacts": [{
            "id": c["id"], "state": "active",
            "point_world_m": c["point_world_m"],
            "normal_world": c["normal_world"],
            "tangent_u_world": c["tangent_u_world"],
            "tangent_v_world": c["tangent_v_world"], "mu": c["mu"],
        } for c in parsed_contacts],
        "solver": dict(solver),
        "provenance": {
            "source": f"LC-001/{identity['revision']}",
            "revision": identity["revision"],
            "artifact_revisions": source_revisions,
        },
    }
    return {
        "schema": "hexapod_lc001_intake_report/1.0",
        "status": "READY_FOR_SOLVER_ADAPTER",
        "case_id": "LC-001",
        "blockers": [],
        "solver_invoked": False,
        "physical_feasibility_claimed": False,
        "solver_payload": payload,
        "limitations": [
            "Intake completeness is not solver feasibility or physical validation.",
            "Artifact hashes prove byte integrity, not correctness of extracted values.",
            "Field mapping still depends on the explicit independent review recorded per artifact.",
        ],
    }


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--input", required=True, type=Path)
    parser.add_argument("--package-root", required=True, type=Path)
    parser.add_argument("--output", type=Path)
    args = parser.parse_args()
    try:
        data = json.loads(args.input.read_text(encoding="utf-8"))
        report = validate_lc001_intake(data, args.package_root)
    except (OSError, json.JSONDecodeError, IntakeError) as exc:
        report = {
            "schema": "hexapod_lc001_intake_report/1.0",
            "status": "BLOCKED_INPUTS_INCOMPLETE",
            "blockers": [str(exc)],
            "solver_invoked": False,
            "physical_feasibility_claimed": False,
        }
    rendered = json.dumps(report, indent=2, sort_keys=True, allow_nan=False) + "\n"
    if args.output:
        args.output.parent.mkdir(parents=True, exist_ok=True)
        args.output.write_text(rendered, encoding="utf-8")
    print(rendered, end="")
    return 0 if report["status"] == "READY_FOR_SOLVER_ADAPTER" else 2


if __name__ == "__main__":
    raise SystemExit(main())
