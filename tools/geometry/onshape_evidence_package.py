#!/usr/bin/env python3
"""Validate raw Onshape response artifacts against a normalized request audit.

This is an offline evidence-package validator. It performs no network access and
never treats synthetic fixtures as project CAD evidence.
"""
from __future__ import annotations

import argparse
import hashlib
import json
from pathlib import Path, PurePosixPath
from typing import Any


SCHEMA = "hexapod_onshape_raw_evidence/1.0"
MAX_FILE_BYTES = 50 * 1024 * 1024
MAX_TOTAL_BYTES = 250 * 1024 * 1024


class EvidencePackageError(ValueError):
    """Raw evidence package is incomplete, unsafe, or inconsistent."""


def _obj(value: Any, label: str) -> dict:
    if not isinstance(value, dict):
        raise EvidencePackageError(f"{label} must be an object")
    return value


def _arr(value: Any, label: str) -> list:
    if not isinstance(value, list):
        raise EvidencePackageError(f"{label} must be an array")
    return value


def _text(value: Any, label: str) -> str:
    if not isinstance(value, str) or not value.strip():
        raise EvidencePackageError(f"{label} must be a non-empty string")
    return value.strip()


def _digest(value: Any, label: str) -> str:
    result = _text(value, label).lower()
    if len(result) != 64 or any(c not in "0123456789abcdef" for c in result):
        raise EvidencePackageError(f"{label} must be a SHA-256 hex digest")
    return result


def _safe_artifact(root: Path, relative: str) -> Path:
    if "\\" in relative:
        raise EvidencePackageError("artifact path must use POSIX separators")
    rel = PurePosixPath(relative)
    if rel.is_absolute() or not rel.parts or any(p in {"", ".", ".."} for p in rel.parts):
        raise EvidencePackageError("artifact path must be a safe relative path")
    candidate = root
    for part in rel.parts:
        candidate = candidate / part
        if candidate.is_symlink():
            raise EvidencePackageError("artifact path must not traverse symlinks")
    try:
        resolved_root = root.resolve(strict=True)
        resolved = candidate.resolve(strict=True)
        resolved.relative_to(resolved_root)
    except (OSError, ValueError) as exc:
        raise EvidencePackageError("artifact path is missing or escapes evidence root") from exc
    if not resolved.is_file():
        raise EvidencePackageError("artifact path must identify a regular file")
    return resolved


def validate_evidence_package(
    observation: dict, manifest: dict, evidence_root: str | Path
) -> dict:
    """Rehash raw response bytes and bind them one-to-one to GET audit records."""
    root = Path(evidence_root)
    if root.is_symlink() or not root.exists() or not root.is_dir():
        raise EvidencePackageError("evidence_root must be an existing directory")
    manifest = _obj(manifest, "manifest")
    if manifest.get("schema") != SCHEMA:
        raise EvidencePackageError(f"manifest.schema must be {SCHEMA!r}")

    extraction = _obj(_obj(observation, "observation").get("extraction"), "extraction")
    if extraction.get("all_requests_get") is not True:
        raise EvidencePackageError("observation must declare all_requests_get=true")
    audit = _arr(observation.get("request_audit"), "request_audit")
    declared_count = extraction.get("request_count")
    if isinstance(declared_count, bool) or not isinstance(declared_count, int) or declared_count != len(audit):
        raise EvidencePackageError("extraction.request_count must match request_audit length")
    records = _arr(manifest.get("files"), "manifest.files")

    audit_by_id: dict[str, dict] = {}
    for index, raw in enumerate(audit):
        item = _obj(raw, f"request_audit[{index}]")
        request_id = _text(item.get("request_id"), f"request_audit[{index}].request_id")
        if request_id in audit_by_id:
            raise EvidencePackageError(f"duplicate request_id in audit: {request_id}")
        if item.get("method") != "GET":
            raise EvidencePackageError(f"request {request_id} is not GET")
        status = item.get("http_status")
        if isinstance(status, bool) or not isinstance(status, int) or not 200 <= status < 300:
            raise EvidencePackageError(f"request {request_id} must have a successful 2xx status")
        response_size = item.get("response_bytes")
        if isinstance(response_size, bool) or not isinstance(response_size, int) or response_size < 0:
            raise EvidencePackageError(f"request {request_id} response_bytes must be a non-negative integer")
        _digest(item.get("response_sha256"), f"{request_id}.response_sha256")
        audit_by_id[request_id] = item

    files_by_id: dict[str, dict] = {}
    for index, raw in enumerate(records):
        item = _obj(raw, f"manifest.files[{index}]")
        request_id = _text(item.get("request_id"), f"manifest.files[{index}].request_id")
        if request_id in files_by_id:
            raise EvidencePackageError(f"duplicate request_id in manifest: {request_id}")
        files_by_id[request_id] = item

    if set(audit_by_id) != set(files_by_id):
        missing = sorted(set(audit_by_id) - set(files_by_id))
        extra = sorted(set(files_by_id) - set(audit_by_id))
        raise EvidencePackageError(
            f"manifest/audit request IDs differ; missing={missing}, extra={extra}"
        )

    seen_paths: set[str] = set()
    total_bytes = 0
    verified = []
    for request_id in sorted(audit_by_id):
        audit_item = audit_by_id[request_id]
        item = files_by_id[request_id]
        relative = _text(item.get("path"), f"{request_id}.path")
        if relative in seen_paths:
            raise EvidencePackageError(f"duplicate artifact path: {relative}")
        seen_paths.add(relative)
        declared_size = item.get("byte_count")
        if isinstance(declared_size, bool) or not isinstance(declared_size, int) or declared_size < 0:
            raise EvidencePackageError(f"{request_id}.byte_count must be a non-negative integer")
        if declared_size > MAX_FILE_BYTES:
            raise EvidencePackageError(f"{request_id} exceeds per-file size limit")
        declared_hash = _digest(item.get("sha256"), f"{request_id}.sha256")
        content_type = _text(item.get("content_type"), f"{request_id}.content_type").lower()
        if not content_type.startswith("application/json"):
            raise EvidencePackageError(f"{request_id} content_type must be application/json")

        artifact = _safe_artifact(root, relative)
        actual_size = artifact.stat().st_size
        if actual_size > MAX_FILE_BYTES:
            raise EvidencePackageError(f"{request_id} exceeds per-file size limit")
        if total_bytes + actual_size > MAX_TOTAL_BYTES:
            raise EvidencePackageError("evidence package exceeds total size limit")
        payload = artifact.read_bytes()
        if len(payload) != declared_size:
            raise EvidencePackageError(f"{request_id} byte_count does not match raw file")
        if len(payload) > MAX_FILE_BYTES:
            raise EvidencePackageError(f"{request_id} exceeds per-file size limit")
        actual_hash = hashlib.sha256(payload).hexdigest()
        if actual_hash != declared_hash:
            raise EvidencePackageError(f"{request_id} SHA-256 does not match raw file")
        if audit_item.get("response_bytes") != len(payload):
            raise EvidencePackageError(f"{request_id} byte_count does not match request audit")
        if _digest(audit_item.get("response_sha256"), f"{request_id}.response_sha256") != actual_hash:
            raise EvidencePackageError(f"{request_id} raw hash does not match request audit")
        try:
            json.loads(payload.decode("utf-8"))
        except (UnicodeDecodeError, json.JSONDecodeError) as exc:
            raise EvidencePackageError(f"{request_id} raw response is not valid UTF-8 JSON") from exc

        total_bytes += len(payload)
        if total_bytes > MAX_TOTAL_BYTES:
            raise EvidencePackageError("evidence package exceeds total size limit")
        verified.append({"request_id": request_id, "path": relative,
                         "byte_count": len(payload), "sha256": actual_hash})

    return {
        "schema": "hexapod_onshape_raw_evidence_validation/1.0",
        "status": "PASS",
        "verified_response_count": len(verified),
        "verified_total_bytes": total_bytes,
        "verified_files": verified,
        "claim_boundary": (
            "PASS proves the listed raw files match their manifest and request audit "
            "bytes/hashes. It does not prove the server's semantic correctness or "
            "mechanical feasibility."
        ),
    }


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--observation", required=True, type=Path)
    parser.add_argument("--manifest", required=True, type=Path)
    parser.add_argument("--evidence-root", required=True, type=Path)
    parser.add_argument("--output", type=Path)
    args = parser.parse_args()
    try:
        observation = json.loads(args.observation.read_text(encoding="utf-8"))
        manifest = json.loads(args.manifest.read_text(encoding="utf-8"))
        report = validate_evidence_package(observation, manifest, args.evidence_root)
    except (OSError, json.JSONDecodeError, EvidencePackageError) as exc:
        parser.exit(2, f"INVALID_EVIDENCE_PACKAGE: {exc}\n")
    rendered = json.dumps(report, indent=2, sort_keys=True, allow_nan=False) + "\n"
    if args.output:
        args.output.parent.mkdir(parents=True, exist_ok=True)
        args.output.write_text(rendered, encoding="utf-8")
    else:
        print(rendered, end="")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
