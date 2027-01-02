# Onshape Raw Response Evidence Package Contract

**Stage:** 1.12A — Raw response byte-integrity gate  
**Status:** IMPLEMENTED — SYNTHETIC TESTS PENDING COLAB EXECUTION  
**Scope:** Offline verification of preserved raw JSON response artifacts against the request audit.

## 1. Purpose and claim boundary

The normalized observation validator can compare hash strings declared in two JSON locations, but that alone does not prove the bytes on disk match either declaration. This contract closes that specific gap.

The verifier in `tools/geometry/onshape_evidence_package.py` reads preserved response files, recomputes SHA-256 from the actual bytes, checks byte counts, parses UTF-8 JSON, and binds each artifact one-to-one to a GET request audit entry.

A PASS establishes package-level byte integrity only. It does not establish that the API response truthfully represents the CAD document, that the normalized interpretation is semantically correct, or that the robot is mechanically feasible.

## 2. Package layout

The evidence package is expected to contain:

```text
evidence/
  observation.json
  raw-response-manifest.json
  responses/
    request-0001.json
    request-0002.json
```

The manifest schema is `hexapod_onshape_raw_evidence/1.0`:

```json
{
  "schema": "hexapod_onshape_raw_evidence/1.0",
  "files": [
    {
      "request_id": "request-0001",
      "path": "responses/request-0001.json",
      "byte_count": 1234,
      "sha256": "64-character lowercase SHA-256",
      "content_type": "application/json"
    }
  ]
}
```

Each corresponding `request_audit` record in `observation.json` must include the same unique `request_id`, `method: GET`, successful `http_status` (2xx), `response_bytes`, and `response_sha256`. `extraction.request_count` must equal the number of audit records and `all_requests_get` must be true.

## 3. Fail-closed checks

The verifier enforces:

- exact one-to-one request ID coverage between audit and manifest;
- unique request IDs and unique artifact paths;
- GET-only request audit;
- matching request count;
- relative POSIX paths only; no absolute paths, traversal segments, backslashes, or symlinks;
- artifact containment within the supplied evidence root;
- regular files only;
- maximum 50 MiB per response and 250 MiB per package;
- actual file size equals manifest and audit byte counts;
- SHA-256 recomputed from raw file bytes equals both manifest and audit declarations;
- declared content type is JSON and raw bytes decode as UTF-8 JSON.

The verifier does not make network calls and does not require credentials.

## 4. Execution

From the repository root:

```bash
python -m unittest discover -s tools/geometry/tests -p test_onshape_evidence_package.py -v
python tools/geometry/onshape_evidence_package.py \
  --observation evidence/observation.json \
  --manifest evidence/raw-response-manifest.json \
  --evidence-root evidence
```

The CLI emits a deterministic JSON report. The source evidence must remain immutable during validation. Do not commit private raw API responses to the public repository; retain them only in approved access-controlled remote storage.

## 5. Current implementation status

| Item | Status |
|---|---|
| Raw-byte SHA-256 recomputation | Implemented |
| Manifest/audit one-to-one binding | Implemented |
| Path traversal and symlink rejection | Implemented |
| File/package size limits | Implemented |
| UTF-8 JSON validation | Implemented |
| Synthetic tests | 13 tests added; pending Colab execution |
| Real Onshape response evidence | None |
| API integration or credentials | Not implemented / not requested |

## 6. Next engineering gates

1. Execute focused and full test suites in Colab against the exact branch HEAD.
2. Review occurrence hierarchy and dependency closure against a versioned, independently specified fixture model.
3. Only then revise the normalized observation schema where native API semantics require it.

No real robot dimensions or geometry are introduced by this stage.
