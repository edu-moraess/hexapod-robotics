# Onshape Observation Contract and Free-Plan Boundary

**Stage:** 1.11B — Native extraction contract and fixture qualification  
**Status:** SOFTWARE CONTRACT IMPLEMENTED — EXECUTION NOT YET VALIDATED IN COLAB  
**Branch:** `feat/onshape-readonly-poc-protocol`  
**Current implementation head:** `81391e59fb5fa774cd45bc9648fcf643574eae5f`

## 1. Purpose

This document defines the software-side observation contract used to receive a future Onshape extraction snapshot. It is independent of an Onshape account and does not make network calls.

Implementation:
- `tools/geometry/onshape_observation.py`
- `tools/geometry/tests/test_onshape_observation.py`

The validator is standard-library-only. It checks schema shape, immutable source reference declaration, UTC timestamps, GET-only request audit, successful HTTP status declarations, response-hash consistency, occurrence and mate identity uniqueness, reference closure, normalized homogeneous transforms, and the normalized semantic snapshot hash.

It does not verify that the declared response hashes match raw response files unless those bytes are separately preserved and independently hashed in the evidence package. It does not authenticate API responses, validate Onshape signatures, prove the API data is truthful, or infer mechanical meaning from arbitrary geometry.

## 2. Normalized transform contract

The normalized transform uses a 4×4 homogeneous matrix. The contract requires:
- finite numeric entries;
- homogeneous last row `[0, 0, 0, 1]`;
- declared translation and rotation units;
- declared rotation representation;
- explicit transform direction (`child_to_parent` or `parent_to_child`);
- right-handed orthonormal 3×3 rotation block with determinant +1.

The raw native transform payload must be preserved separately. The adapter must establish the native API convention from controlled fixtures; this validator does not infer it.

The numerical checks are serialization/contract checks, not manufacturing tolerances or physical accuracy claims. If API precision cannot satisfy the current threshold, the contract must be revised with evidence before accepting the adapter.

## 3. Identity and reference closure

- Instance, mate and mate-connector IDs must be unique within their respective arrays.
- Every mate connector must refer to an observed instance.
- Every mate must refer to two observed mate connectors.
- Repeated insertions of the same definition must remain distinct instances with distinct native occurrence IDs and paths.
- Names and display labels are not identifiers.
- Unsupported, unresolved or missing states must be explicit; they must not be silently inferred.

## 4. Deterministic semantic hash

The normalized snapshot hash covers:
- schema identifier;
- pinned source identity;
- assembly semantic observations;
- geometry observations and declared limitations.

Volatile extraction timestamps and request audit ordering are excluded from this semantic hash. Request audit and raw response hashes are validated separately. Repeated reads against the same immutable source must still be compared at the evidence-package level, including raw response hashes and API version.

## 5. Onshape Free subscription boundary

The Free subscription is a zero-cost path only for work that complies with its current non-commercial terms and accepts public document visibility. Documents created under Free are public and may be viewed or copied by other Onshape users.

Therefore:
- Do not put proprietary, confidential, security-sensitive, or commercially restricted Hexapod design data in a Free document.
- Do not use a Free document as the authoritative source for future commercial product design.
- Use only a test assembly created and owned by the project owner, containing artificial TEST-ONLY geometry and no real project dimensions or parameters.
- Do not scrape, bulk-harvest, or data-mine other users' public documents.
- Any API interaction must be limited to responsibly accessing the owner's own authorized content, remain within the current API terms, and use documented endpoints.
- If the project's intended use becomes commercial, organizational, or otherwise outside Free-plan eligibility, stop using the Free plan for that work and requalify a suitable plan or switch to a different CAD workflow.

A Free account does not satisfy the private-document precondition in the Read-Only API POC protocol. The API POC therefore remains BLOCKED until the protocol's source-privacy and subscription requirements are reconciled through a documented, terms-compliant test path. The software contract and synthetic tests may proceed independently.

## 6. Current execution status

| Item | Status |
|---|---|
| Observation schema implementation | Created |
| Synthetic unit tests (observation contract) | 15 focused and 216 full-suite tests PASS on commit `734001581e44af956ed3e7dd85e1f6c57f85cbd1` (Colab, 2027-01-02; user-provided execution log) |
| API integration | Not implemented |
| Raw-response package verifier | Implemented on `feat/onshape-raw-evidence-integrity`; new tests pending Colab execution |
| API credentials | Not requested or stored |
| CAD fixture | Not created |
| Raw API evidence | None |
| Independent API semantics review | Pending |
| Production CAD adapter | Not authorized |
| Physical feasibility claim | Not made |

## 7. Acceptance boundary

A software test PASS means only that the validator accepts or rejects the supplied JSON contract as designed. It is not an Onshape API qualification, CAD extraction approval, CAD semantic validation, or mechanical verification.

The observation-contract baseline has been executed: 15 focused tests and 216 complete geometry tests passed on commit `734001581e44af956ed3e7dd85e1f6c57f85cbd1` in Colab on 2027-01-02 (based on the execution log supplied by the project owner). The raw-response package verifier is a subsequent change and has not yet been executed. Run its focused tests and the complete suite in Colab against the exact new branch HEAD before treating that addition as validated. No API credentials are required for software validation.
