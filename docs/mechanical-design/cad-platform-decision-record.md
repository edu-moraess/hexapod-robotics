# CAD Platform Decision Record — Hexapod Robotics

**Document ID:** HR-MECH-ADR-CAD-001  
**Decision stage:** 1.11A — Source-platform qualification  
**Status:** CONDITIONAL RECOMMENDATION — Onshape selected as preferred candidate; qualification not yet passed  
**Baseline:** `3025dd4049224d4cb27cbed9c6ed3cba6149b2ea`  
**Decision scope:** Authoritative CAD authoring platform for the Hexapod Robotics mechanical assembly and its downstream evidence extraction.

## 1. Executive decision

Select **Onshape as the preferred CAD platform candidate**, subject to two mandatory conditions:

1. The selected subscription must permit the actual project use. The project owner has confirmed no commercial purpose or revenue generation and explicitly accepts public visibility for a synthetic TEST-ONLY fixture. Onshape Free may be used for this bounded POC, subject to current vendor terms. The fixture must contain no real robot geometry, dimensions, parameters, or confidential data. The Student plan is acceptable only while the work genuinely qualifies as classroom instruction, student learning, school-club activity, or academic research and is not commercial or organizational use. Otherwise, a paid commercial plan is required.
2. The account and API permissions must pass a read-only proof of concept against a public TEST-ONLY document deliberately created and controlled by the project owner, including assembly instances, mates/connectors, transforms, version pinning, and source immutability.

This is a **platform recommendation**, not a qualified backend, approved engineering design, or authorization to claim mechanical feasibility. No production CAD adapter is authorized by this record.

## 2. Why Onshape is the preferred candidate

The project workflow has unusual but explicit constraints:
- No persistent CAD files on the user's personal device.
- GitHub remains the authoritative source for software and engineering contracts.
- Google Drive is used for remote backups.
- Colab is the temporary validation environment.
- The CAD source must be independently inspectable and reproducible by exact revision.
- A future extraction adapter must read native assembly semantics without copying the Engineering Manifest into its own observations.

Onshape is the strongest fit to these constraints because it is cloud-native, uses a document/element model, exposes a documented REST API returning JSON, and distinguishes mutable workspaces from immutable versions and microversions. A read request can be pinned to a specific version or microversion, supporting reproducible evidence snapshots. Its assembly UI explicitly represents instances, subassemblies, mate connectors, mates, relations, suppression states and repeated part instances.

The documented capabilities are directly relevant to the planned evidence adapter. They do not yet prove that every required field is exposed through supported API endpoints or that the project's account tier has sufficient API access and quota. Those questions remain Gate B/C items.

## 3. Comparative assessment

| Dimension | Onshape | FreeCAD | SOLIDWORKS |
|---|---|---|---|
| Assembly semantics | Native assemblies, instances, subassemblies, mate connectors, mates and relations | Built-in Assembly Workbench since v1.0, with explicit joint types | Mature assembly API, components, mates and configuration-dependent state |
| Programmatic access | Documented REST API; JSON; version/microversion-addressable reads | Python scripting/API within desktop application | COM/.NET/C++ API and assembly interfaces |
| Revision reproducibility | Native immutable versions and microversions | Requires an external revision/packaging discipline | Requires file/PDM discipline and configuration control |
| No local CAD installation | Yes; browser/cloud-native | No; desktop application | No; desktop application |
| Project data location | Cloud service | Project-controlled files | Usually local/network/PDM |
| Privacy at entry tier | Free plan documents are public | Project controls file access | Depends on license and storage/PDM |
| Cost fit | Student plan may be free if use is strictly eligible; commercial private use requires paid plan | Open-source/no license fee | Commercial license normally required |
| Fit to current workflow | **Best** | Conditional fallback | Conditional if an existing license/workstation is available |

### 3.1 Onshape — preferred candidate

Strengths:
- Cloud-native authoring avoids requiring a persistent local CAD installation.
- Document, workspace, version, microversion and element identifiers support source pinning.
- REST API provides documented GET/POST/DELETE operations and JSON responses.
- Assembly instances list includes instances, groups, mate connectors, mates and relations; repeated instances are separately represented.
- Suppressed and hidden content can be identified in the assembly UI.
- Browser-based access reduces workstation setup and file-management burden.

Limitations and risks:
- Cloud service dependency, account access, network availability and API quotas.
- API documentation explicitly warns that public-document data mining/extraction by automated means is prohibited. The adapter must interact only with authorized project-owned content and comply with current API terms.
- API keys are credentials and must never be committed to GitHub, embedded in notebooks, or placed in public logs. Use a secret manager/runtime secret mechanism and request the minimum read permissions needed.
- API versioning and endpoint behavior must be pinned and tested.
- A browser-based platform does not make detailed mechanical authoring ergonomically ideal on a smartphone. A larger browser display is strongly preferred for assembly construction; mobile access is suitable for review and light edits.

### 3.2 FreeCAD — technically credible fallback

Strengths:
- Open-source and no commercial subscription cost.
- FreeCAD 1.0 includes a built-in Assembly Workbench using the open-source Ondsel solver.
- Documented joint types include revolute, cylindrical and slider/prismatic joints.
- Broad Python automation capabilities and support for neutral formats such as STEP and IGES.
- Better control over native files and the ability to build an independently controlled extraction pipeline.

Limitations:
- Requires a desktop/managed environment; it does not satisfy the current browser-only/no-local-CAD workflow by itself.
- Assembly workbench/API behavior must be qualified against the exact FreeCAD release. Do not assume compatibility with legacy Assembly2/A2plus/Assembly3/Assembly4 documents or APIs.
- File-based revision control, dependency closure, identity persistence, and reproducibility would need to be engineered around the application.
- A cloud-hosted FreeCAD desktop environment could be evaluated later, but it introduces infrastructure and usability work and is not the lowest-risk path now.

FreeCAD is the recommended fallback if commercial CAD subscription costs are unacceptable and the project owner accepts a controlled desktop or remote-desktop authoring environment.

### 3.3 SOLIDWORKS — not selected as primary

Strengths:
- Mature assembly API with component and mate operations.
- API exposes assembly components, hierarchy traversal, parent/child relationships and configuration-dependent information.
- Strong mechanical CAD ecosystem.

Limitations:
- Desktop-centric authoring and automation conflicts with the no-local-CAD workflow.
- Requires a suitable licensed installation and compatible Windows automation environment.
- API traversal has details that must be handled correctly: for example, GetComponents does not promise hierarchy order; hierarchy must be obtained through component/feature traversal.
- No demonstrated project access to an existing license, workstation or PDM environment.

SOLIDWORKS would become a stronger candidate if the project already had legitimate license access and a dedicated engineering workstation. Neither has been established.

## 4. Licensing and data-governance decision

The account tier is a hard engineering gate, not an administrative detail.

| Subscription | Privacy / permitted use | Decision |
|---|---|---|
| Onshape Free | Documents are public and can be viewed/copied by other Onshape users; non-commercial use | **Accepted for this public synthetic POC only; never place real robot design data here** |
| Onshape Student | Private documents; only classroom instruction, student learning projects, school clubs/organizations, and academic research; not commercial or other organizational use | **Conditional** — use only if the project activity genuinely meets the current terms |
| Onshape Standard | Private documents and commercial use; vendor currently lists US$1,500/user/year billed annually | **Preferred commercial route**, subject to budget approval |
| FreeCAD | Open-source desktop software; project controls file storage | **Fallback** if cloud workflow is not mandatory |
| SOLIDWORKS | Depends on a valid commercial/academic entitlement and storage/PDM arrangement | Not selected without evidence of access |

An academic enrollment by itself does not automatically make every project eligible for an Education subscription. The actual purpose and use of the CAD work must satisfy Onshape's current Education terms. Work performed on behalf of an organization, commercial product development, or profit-generating activity must not be placed under a Student subscription unless Onshape's current terms explicitly permit it.

If the Hexapod Robotics work is purely student learning or academic research, the Student plan may be evaluated after account verification. If it is organizational, proprietary, or commercial, use a paid commercial plan or choose the FreeCAD fallback. Do not use Onshape Free as a workaround for private data.

## 5. API and extraction feasibility — mandatory proof of concept

Before any production adapter, run a bounded proof of concept using a deliberately public, project-owner-created TEST-ONLY document and a deliberately small controlled assembly.

### POC-01 — Account and API authorization
- Confirm the actual subscription tier and its permitted use.
- Confirm individual developer settings and API access.
- Confirm API call allocation/limits.
- Create a dedicated API credential with read-only permission if supported by the account/API workflow.
- Verify the credential can read the project-owned private document.
- Verify write/delete operations are not granted to the extraction credential.
- Store secrets outside source control and notebooks.

**Failure:** BLOCKED. Do not use public-document scraping or broaden permissions as a shortcut.

### POC-02 — Immutable source identity
- Read document ID, element ID, workspace/version/microversion references.
- Pin a version or microversion for extraction.
- Repeat the same GET-only extraction against the pinned source.
- Confirm the same source reference is resolved and semantic output is stable.

**Failure:** BLOCKED.

### POC-03 — Assembly semantics
Construct controlled fixtures for:
- One part inserted once.
- The same part inserted twice as separate occurrences.
- A nested subassembly.
- One explicit revolute mate and one explicit slider mate.
- Mate connectors with known origins and orientations.
- Suppressed and hidden instances.
- A deliberately broken or unavailable linked reference, if supported by the chosen document setup.

For each fixture, compare API observations against independently authored expected values. Do not infer API capability from the UI alone.

**Failure:** BLOCKED for any critical field that cannot be observed or independently reconciled.

### POC-04 — Transform and units
- Establish native transform direction and composition order.
- Record translation units and angular conventions.
- Compare extracted frames against known fixture transforms.
- Verify handedness and orthonormality.
- Preserve raw values and produce SI-normalized values with explicit conversion provenance.

**Failure:** BLOCKED.

### POC-05 — Read-only proof
- Record source version/microversion before extraction.
- Perform GET-only extraction.
- Confirm no write operation was invoked and source revision remains unchanged.
- Record API requests, response hashes, timestamps, adapter build and diagnostics.

**Failure:** BLOCKED.

### POC-06 — Geometry evidence
- Confirm supported endpoints and returned geometry representations.
- Determine whether solid identity, topology, volume, centroid, validity, and bounding boxes are available directly or require a separate export/translation path.
- Distinguish geometric centroid from physical mass CoM and geometric volume from assigned mass.
- Do not infer exact BREP validity or mass properties from a tessellated mesh.

**Failure:** BLOCKED for any downstream claim that depends on unavailable geometry evidence. A restricted metadata-only qualification may be considered, but must not be represented as geometry-kernel validation.

## 6. Proposed architecture after successful qualification

The adapter should be a read-only Onshape backend implementing the platform-neutral contract already defined in the CAD extraction architecture.

- Input: explicit document ID, element ID, immutable version/microversion, and declared configuration.
- Authentication: dedicated least-privilege credential; secret never enters Git history.
- Extraction: GET-only API calls for document identity, assembly instances, mates/connectors, transforms, component state and supported geometry descriptors.
- Normalization: deterministic canonical schema; preserve raw native fields beside normalized SI values.
- Provenance: document/version/microversion/element IDs, endpoint/API version, retrieval time, adapter version/commit, response hashes and diagnostics.
- Output: Observed Extraction Snapshot, separate from Engineering Manifest and Reconciliation Report.
- Reconciliation: compare observations against independently reviewed semantic mapping.
- Failure behavior: fail closed on unsupported/ambiguous/missing critical fields.

The exact endpoint list, response schemas, pagination behavior, rate-limit handling, and transform semantics must be captured from the API Explorer and proven by the POC. No undocumented/internal fields may become contractual dependencies.

## 7. Risks and mitigations

| Risk | Mitigation |
|---|---|
| Education plan used outside permitted purpose | Verify actual project purpose and terms before account selection |
| Public exposure under Free plan | Do not author confidential project design in Free plan |
| API quota/rate limits | Measure POC call count; cache immutable responses by source revision and hash |
| API schema changes | Pin API version; conformance tests; adapter capability profile |
| API credential leakage | Least privilege; secrets manager; redact logs; rotate credentials |
| Smartphone authoring friction | Use mobile for review; use a larger browser display for detailed assembly work |
| Geometry semantics not exposed | Separate metadata qualification from geometry validation; use controlled native export only if independently verified |
| Platform lock-in | Preserve neutral, versioned evidence snapshots and exportable geometry artifacts; retain native source as authoritative |
| Cloud access outage | Keep verified export/backup snapshots and document retrieval/recovery procedure |

## 8. Decision gates and exit criteria

The recommendation becomes a qualified platform decision only when all of the following pass:

1. **Purpose and subscription gate:** actual project use is permitted by the selected plan; privacy requirements are met.
2. **API access gate:** project-owned private document can be read using supported authentication and acceptable API limits.
3. **Assembly conformance gate:** fixtures demonstrate occurrence identity, hierarchy, joints/mates, connectors, suppression state and transforms.
4. **Reproducibility gate:** pinned source version produces stable semantic extraction.
5. **Read-only gate:** source remains unchanged and the credential has no unnecessary write/delete capability.
6. **Geometry scope gate:** supported geometry evidence and unsupported fields are explicitly declared.

Until then, the decision status remains **CONDITIONAL RECOMMENDATION — NOT QUALIFIED**.

## 9. Immediate next action

Do not implement the production Onshape adapter yet.

The project owner has confirmed that Hexapod Robotics currently has no commercial purpose or revenue generation and accepts public visibility for a synthetic test fixture. Create the controlled public TEST-ONLY assembly defined in `onshape-public-test-fixture-specification.md`, verify account/API access, and run the bounded read-only POC. Real robot CAD geometry and engineering parameters must not be placed in this public document.

Only after the POC passes its critical gates may a production backend be considered.

## 10. References

Official documentation reviewed on 2027-01-02:

- Onshape REST API introduction and document/version model: https://onshape-public.github.io/docs/api-intro/
- Onshape API authentication and developer settings: https://cad.onshape.com/help/Content/Plans/my_account_developer.htm
- Onshape API limits and API Terms reminders: https://onshape-public.github.io/docs/auth/limits/
- Onshape Student subscription eligibility and permitted use: https://cad.onshape.com/help/Content/Plans/managing_your_onshape_student_subscription.htm
- Onshape Education eligibility and commercial-use clarification: https://www.onshape.com/en/education/sign-up
- Onshape Free subscription privacy limitations: https://cad.onshape.com/help/Content/Plans/managing_your_onshape_account_and_subscription.htm
- Onshape pricing: https://www.onshape.com/en/pricing
- Onshape Assembly Instances list and mate semantics: https://cad.onshape.com/help/Content/Assembly/instances_list.htm
- FreeCAD Assembly Workbench: https://github.com/FreeCAD/FreeCAD-documentation/blob/main/wiki/Assembly_Workbench.md
- FreeCAD Python capabilities: https://www.freecad.org/features.php
- SOLIDWORKS IAssemblyDoc API: https://help.solidworks.com/2026/english/api/sldworksapi/SolidWorks.Interop.sldworks~SolidWorks.Interop.sldworks.IAssemblyDoc.html
- SOLIDWORKS GetComponents ordering and hierarchy note: https://help.solidworks.com/2026/English/api/sldworksapi/SolidWorks.Interop.sldworks~SolidWorks.Interop.sldworks.IAssemblyDoc~GetComponents.html

Vendor documentation is version-sensitive. The exact application release, account tier, API agreement and API schema must be revalidated at implementation time.
