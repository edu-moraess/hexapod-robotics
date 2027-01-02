# Onshape Read-Only API Proof of Concept Protocol

**Document ID:** HR-MECH-CAD-POC-001  
**Stage:** 1.11B — Native extraction contract and fixture qualification  
**Status:** SPECIFICATION READY — EXECUTION BLOCKED pending Onshape account/API setup and controlled public TEST-ONLY fixture  
**Parent decision:** `1ecb6be8559549c5804f9f083e17da971f32d2aa`  
**Scope:** Prove whether the nominated Onshape account and supported REST API can provide reliable, reproducible, read-only assembly evidence.

## 1. Purpose

This protocol defines a bounded, non-production proof of concept (POC) for the preferred Onshape candidate. It is deliberately narrower than a production adapter.

The POC must establish:
- lawful and authorized access to a public TEST-ONLY document deliberately created and controlled by the project owner;
- exact source identity and immutable version pinning;
- independent observation of assembly instances, hierarchy, mates, mate connectors and supported component states;
- transform and unit interpretation;
- deterministic semantic output from repeated reads;
- source immutability and credential containment;
- precise declaration of unavailable geometry or metadata.

No robot CAD geometry is created by this protocol. All POC models are artificial conformance fixtures marked TEST-ONLY and must never be imported into the hexapod engineering manifest. Public visibility is explicitly accepted for this synthetic fixture only; it does not authorize publication of real robot geometry, dimensions, parameters, or design intent.

## 2. Safety and authorization preconditions

Execution is prohibited until all preconditions are recorded as PASS:

1. The project owner has confirmed the actual intended use and the selected subscription's permitted purpose.
2. The project owner explicitly accepts that the fixture document is public and may be viewed or copied by other Onshape users.
3. The public document is deliberately created by the project owner for this POC; it contains only synthetic primitives, test names, and arbitrary test transforms, with no real robot design data.
4. The API terms and current account/API limits have been reviewed. Use only supported API endpoints and the owner's designated document; do not perform broad public-document discovery, scraping, or data mining.
5. A dedicated credential has been created for the POC with the minimum supported permissions. If the platform cannot constrain it to read-only operations, this limitation must be explicitly accepted for the POC, and the test harness must enforce GET-only behavior.
6. The credential is stored outside source control and notebook source. It must never appear in Git history, notebook output, exception traces, logs, screenshots, or the evidence bundle.
7. The source document is a disposable, controlled TEST-ONLY fixture and contains no confidential robot design data.

### 2.1 Plan and API budget

The current Onshape API Limits documentation lists annual API call allocations by subscription type and endpoint-specific rate limits. Free, Student and Standard are currently listed at 2,500 calls per user; Professional is listed at 5,000 per user; Enterprise allocations differ. A successful API call may consume quota, and endpoint-specific rate limits can return HTTP 429. Record the account's actual allocation and remaining quota before testing. Keep this POC deliberately small and avoid repeated broad polling.

The POC budget is:
- maximum 60 successful API calls for the entire initial run;
- maximum 20 successful calls for a repeatability run;
- no automatic retries for non-idempotent requests;
- bounded exponential backoff for GET requests on HTTP 429/5xx, respecting Retry-After when present;
- stop immediately if remaining quota or rate-limit behavior is unknown or unexpectedly low.

These are project-imposed POC budgets, not Onshape vendor limits.

## 3. Source identity and pinning contract

Record the following source identity before the first assembly request:

- Onshape server/tenant hostname (do not infer enterprise hostnames).
- Document ID.
- Element ID for the assembly tab.
- Immutable Version ID or Microversion ID used for the entire POC.
- Human-readable version name, if available.
- Document/element names as display metadata only.
- Retrieval timestamp in UTC.
- API version selected and the exact endpoint paths used.

A mutable workspace ID may be used only to discover or create the test fixture. The actual evidence extraction and repeatability comparison must be pinned to an immutable version or microversion.

All reads in one evidence snapshot must use the same immutable source reference. Mixing workspace and version responses is prohibited. If an endpoint does not support the chosen immutable reference, record the limitation and block any claim that requires it.

Do not treat geometry IDs such as Part ID, Face ID or Edge ID as permanent engineering identity without a separately qualified persistent-reference mechanism. Preserve the exact source context in which each geometry ID was observed.

## 4. Controlled fixture model

The fixture assembly must be small, deterministic, and independently inspectable. Use simple primitives and explicit coordinate systems; no real hexapod dimensions, component names, materials, or parameters.

| Fixture ID | TEST-ONLY construction | Expected evidence |
|---|---|---|
| POC-F01 | One simple part inserted once | Definition reference, one occurrence ID, placement |
| POC-F02 | Same part inserted twice at distinct known placements | One definition referenced by two distinct occurrences; placements differ as designed |
| POC-F03 | One subassembly nested under top-level assembly | Occurrence path and parent-child hierarchy |
| POC-F04 | One explicit revolute mate between two mate connectors | Mate type, connector references, participating occurrence paths, axis and origin frames |
| POC-F05 | One explicit slider mate | Mate type, connector references, signed axis and frame |
| POC-F06 | Two explicitly authored mate connectors with non-identity rotations | Correct orientation extraction, transform direction and composition |
| POC-F07 | One suppressed instance, if supported in the fixture | Suppression state visible in API output; no silent omission |
| POC-F08 | One hidden instance | Visibility state distinguished from suppression and existence |
| POC-F09 | One linked/versioned external document, if supported | Referenced document/version identity and dependency behavior |
| POC-F10 | One valid solid and one non-solid or surface body, if the platform/API permits | Geometry type distinction and explicit unsupported states |

Expected values must be written independently before API extraction. Use a separate reviewer to inspect the fixture in the CAD UI and approve the expected values. The expected-results file must not be generated from the API output being tested.

### 4.1 Transform test values

Use intentionally simple TEST-ONLY transforms with known translations and rotations:
- identity transform;
- translation on each coordinate axis;
- rotation of +90 degrees around each principal axis;
- nested transform composition;
- repeated definition with different occurrence transforms;
- a transform whose inverse differs from the forward transform.

The expected convention must be recorded as a homogeneous transform mapping child coordinates into parent coordinates (or the opposite, if the API reports the opposite; never assume). Establish matrix layout, handedness, rotation representation, unit system and multiplication order from evidence. Compare transformed origin and basis vectors, not only Euler-angle triples.

Numerical acceptance tolerances are POC test tolerances only. They are not mechanical design tolerances:
- translation absolute error: <= 1e-9 m after unit normalization;
- rotation angular error: <= 1e-9 rad for exact fixture transforms where representation permits;
- orthogonality residual: <= 1e-10;
- determinant of rotation matrix: within 1e-10 of +1.

If the API serialization precision cannot support these limits, characterize the actual precision and revise the POC tolerance with a written rationale before accepting results. Do not silently loosen tolerances after seeing a failure.

## 5. API request policy

Use only documented, supported endpoints listed in the current Onshape API Explorer and official API documentation. The current official Assembly API guide documents an assembly-definition GET operation and describes the assembly feature model, mate connectors and mate types. Exact endpoint/API version and request schema must be copied from the API Explorer at execution time.

Rules:
- GET only. No POST, DELETE, document modification, feature creation, metadata mutation, release action, export mutation or workspace edit.
- Do not depend on undocumented response fields or internal client-only fields.
- Record endpoint, API version, HTTP status, response content type, response byte count, response hash and relevant rate-limit/deprecation headers.
- Redact Authorization headers, API keys, cookies, signed URLs and personal identifiers from all evidence.
- Handle pagination explicitly; an incomplete page set is not a complete assembly inventory.
- Preserve raw JSON response bytes as evidence, then parse into a normalized snapshot.
- Do not discard unknown fields from raw evidence. The normalized contract may ignore unsupported fields but must report them when they could affect interpretation.
- Respect API deprecation headers and changelog notices.

## 6. Normalized observation contract

The POC snapshot must separate raw observation from interpretation.

Required top-level fields:

```json
{
  "schema": "hexapod_onshape_observation/0.1",
  "source": {
    "server": "declared Onshape tenant",
    "document_id": "source document ID",
    "element_id": "assembly element ID",
    "immutable_reference_type": "version | microversion",
    "immutable_reference_id": "exact immutable ID",
    "api_version": "exact API version"
  },
  "extraction": {
    "adapter": "poc-only",
    "adapter_commit": "exact Git commit",
    "started_at_utc": "RFC3339 timestamp",
    "completed_at_utc": "RFC3339 timestamp",
    "request_count": 0,
    "all_requests_get": true,
    "warnings": [],
    "unsupported_capabilities": []
  },
  "assembly": {
    "instances": [],
    "mates": [],
    "mate_connectors": [],
    "subassemblies": [],
    "dependencies": []
  },
  "geometry": {
    "observations": [],
    "limitations": []
  },
  "integrity": {
    "raw_response_sha256": [],
    "normalized_snapshot_sha256": "SHA-256"
  }
}
```

This is an illustrative shape, not a production schema. The POC must validate actual response fields and refine the schema before production use.

Every instance observation must preserve:
- native occurrence/instance ID;
- referenced part or subassembly definition ID;
- parent occurrence path;
- source element and immutable source reference;
- native name/label separately;
- suppression, visibility, load and error states when exposed;
- raw transform payload and normalized transform;
- source JSON pointer/path or response identifier.

Every mate observation must preserve:
- native mate/feature ID and type;
- both participating mate connector references;
- complete occurrence paths for both sides;
- connector frames and their coordinate-system interpretation;
- suppression/configuration state where exposed;
- raw parameters and normalized interpretation;
- unsupported or unresolved references.

Do not classify a cylindrical face, edge or arbitrary geometry as a mechanical revolute joint. Only an explicit native mate/joint object or separately reviewed mapping may establish joint semantics.

## 7. POC test cases and pass criteria

| Test | Procedure | PASS condition |
|---|---|---|
| T-01 Authorization | Read the project-owner-created public TEST-ONLY document using POC credential | Authorized access succeeds for the designated fixture; no unrelated public-document scraping |
| T-02 Immutable pin | Repeat assembly reads against same Version/Microversion | Every request uses exact same immutable reference |
| T-03 Occurrence identity | Compare POC-F01 and POC-F02 | Repeated part definitions remain distinct occurrences |
| T-04 Hierarchy | Inspect POC-F03 | Parent-child occurrence path matches independent expected result |
| T-05 Mate semantics | Inspect POC-F04 and POC-F05 | Explicit mate types and both connector references resolve correctly |
| T-06 Transform convention | Inspect POC-F06 and transform test values | Matrix direction, units, handedness and composition match independent expected results |
| T-07 Component state | Inspect POC-F07 and POC-F08 | Suppression and visibility are not conflated; missing state is reported unsupported |
| T-08 Dependency closure | Inspect POC-F09 | Linked reference and exact target version are identified, or limitation is explicitly blocking |
| T-09 Geometry scope | Inspect POC-F10 | Solid/non-solid distinctions and unavailable geometry properties are accurately reported |
| T-10 Determinism | Run extraction twice against same immutable source | Canonical semantic snapshots are byte-identical after documented canonicalization |
| T-11 Source immutability | Compare source immutable reference before and after | Source reference unchanged; request audit contains GET only |
| T-12 Secret hygiene | Scan logs, output, notebook and bundle | No API key, auth header, cookie, signed URL or secret value present |

Overall POC result:
- **PASS:** all critical tests pass and limitations are bounded.
- **PASS WITH RESTRICTIONS:** only if restrictions do not affect occurrence identity, hierarchy, joint semantics, transform correctness, immutable source pinning, read-only safety or reproducibility.
- **BLOCKED:** missing permission, designated fixture, API capability or independent expected result.
- **FAIL:** observed behavior contradicts expected results, source mutates, or critical semantics are unreliable.
- **INDETERMINATE:** insufficient evidence to classify.

A missing endpoint or inaccessible field is not a PASS.

## 8. Reproducibility and evidence package

The POC evidence package must include:

1. Source declaration and subscription/use eligibility decision (do not include account secrets).
2. Document/element and immutable version/microversion IDs.
3. Fixture definition and independently reviewed expected-results record.
4. API version, endpoint list, request count and sanitized request audit.
5. Raw response JSON files and SHA-256 manifest.
6. Normalized observation snapshot and SHA-256.
7. Transform comparison report with numerical residuals.
8. Occurrence/mate/dependency reconciliation report.
9. Source immutability evidence.
10. API quota/rate-limit observations.
11. Unsupported capability register.
12. Independent reviewer approval and date.
13. POC outcome with explicit scope and limitations.

The source package must be stored in the project-approved remote backup location. Do not download CAD files or evidence bundles to the user's personal device. Colab may use temporary runtime storage during execution, but persistent artifacts must be sent to the approved remote backup.

## 9. Security controls

- No API key in GitHub, source code, notebook cells, notebook outputs, shell history or ZIP.
- Use a runtime secret facility or another approved secret store.
- Never print environment variables or authentication headers.
- Redact document names and user IDs if they are not needed for public engineering evidence.
- Do not commit raw API responses if they contain account identifiers, personal data, or any non-public information.
- Store any evidence containing account identifiers or non-public metadata in access-controlled storage; commit only sanitized schemas, test reports and non-sensitive metadata.
- Rotate and revoke the POC credential after testing if it is no longer required.
- Treat API response content as untrusted input; validate schemas and size limits.

## 10. Stop conditions

Stop immediately if:
- account purpose/plan eligibility is unclear;
- public visibility acceptance is withdrawn or the designated document is no longer available;
- the document is not owned by or authorized to the project;
- the API terms prohibit the intended operation;
- quota allocation cannot be established;
- a credential with excessive privileges is the only available option and risk has not been accepted;
- source mutation is observed;
- immutable source pinning is unavailable for a critical endpoint;
- instance identity, mate semantics or transforms cannot be independently reconciled;
- any secret is exposed.

Do not work around a stop condition by switching to unrelated public-document scraping, undocumented endpoints, UI scraping, or manual guesses.

## 11. Execution record — open

| Field | Current state |
|---|---|
| Account purpose/use eligibility | CONFIRMED — non-commercial; public synthetic fixture accepted |
| Subscription tier | NOT CONFIRMED |
| Public TEST-ONLY project document | NOT CREATED |
| Dedicated POC credential | NOT CREATED |
| API quota baseline | NOT MEASURED |
| Controlled fixture assembly | NOT CREATED |
| Independent expected results | NOT REVIEWED |
| POC execution | NOT STARTED |
| Production adapter | NOT AUTHORIZED |

## 12. Official references

- Onshape REST API introduction, API versioning, GET/POST semantics and immutable references: https://onshape-public.github.io/docs/api-intro/
- Onshape API architecture, workspaces/versions/microversions, linked documents and assembly structure: https://onshape-public.github.io/docs/api-intro/architecture/
- Onshape Assembly API, assembly definition and mate/mate connector concepts: https://onshape-public.github.io/docs/api-adv/assemblies/
- Onshape API limits, annual quotas, 429 handling and public-document extraction restriction: https://onshape-public.github.io/docs/auth/limits/
- Onshape subscription and privacy terms: https://cad.onshape.com/help/Content/Plans/managing_your_onshape_account_and_subscription.htm
- Onshape pricing and plan details: https://www.onshape.com/en/pricing

Re-check all API endpoint versions, schema definitions, terms, subscription eligibility and quotas in the live API Explorer/account at execution time. Vendor documentation can change.
