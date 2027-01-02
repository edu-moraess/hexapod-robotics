# CAD Source Platform Qualification — Hexapod Robotics

**Document ID:** HR-MECH-CAD-QUAL-001  
**Stage:** 1.11A — Source-platform qualification  
**Status:** OPEN — platform not yet nominated; no native adapter authorized  
**Baseline:** `10427a27f79e06325587cbdbb8cbd9ad8bb33edc`  
**Scope:** Read-only extraction source for the mechanical assembly and its engineering evidence.

## 1. Purpose and decision

This qualification establishes whether a nominated CAD authoring platform, exact application version/build, and native project structure can serve as the authoritative source for the Hexapod Robotics mechanical assembly.

The output is a controlled platform decision, not a popularity ranking. No platform is approved by this document. No production adapter may be implemented until the qualification gates in Section 8 pass.

The current project reference is a yaw-pitch-pitch, 18-DOF, six-leg development candidate. That reference is not a released mechanical design and must not be used to fabricate missing geometry, joints, dimensions, masses, materials, or physical properties.

## 2. Decision principles

1. **Native evidence first.** The source of truth is the actual authoring document and its dependency closure, not a neutral export alone.
2. **Read-only extraction.** Qualification and extraction must not modify, recompute-and-save, repair, migrate, or otherwise mutate the source package.
3. **No circular evidence.** The extractor must observe native CAD state independently. It must never copy the Engineering Manifest into an inventory and then compare the copy with the manifest.
4. **Occurrence identity matters.** A part definition and each assembly occurrence are distinct entities. Repeated instances must remain distinct.
5. **Joint semantics must be explicit.** A visual cylinder, edge, face, or inferred geometric axis is not automatically a mechanical joint axis.
6. **Units and frames are contractual.** Raw native values and conventions must be preserved; normalized SI values are derived evidence with explicit conversion provenance.
7. **Unknown is not pass.** Unsupported, ambiguous, unavailable, unresolved, or unverified fields produce BLOCKED or INDETERMINATE outcomes, not guessed values.
8. **Software evidence is not physical validation.** Passing this qualification does not establish structural strength, actuator adequacy, stability, manufacturability, or physical feasibility.

## 3. Required source-platform declaration

The following facts must be supplied before a platform can be qualified:

- CAD application and edition.
- Exact version, build, and service pack/update.
- Operating system and architecture used to open the source.
- Native document format and all referenced/dependent files or cloud-linked documents.
- Assembly document identity and revision/version/microversion.
- Whether the assembly is native, imported, or mixed.
- Which assembly, joint, datum/coordinate-system, and configuration mechanisms are actually used.
- Whether the source can be opened in a read-only or non-mutating mode.
- Licensing/access constraints for unattended or repeatable extraction.
- One representative native assembly package, including dependencies, suitable for controlled inspection.

A screenshot or neutral STEP export alone is insufficient to qualify native semantic access.

## 4. Capability requirements

The candidate platform must be evaluated against the following requirements. Each result must cite a version-specific official API/help reference and, where indicated, a reproducible fixture observation.

| ID | Capability | Required evidence | Failure disposition |
|---|---|---|---|
| Q-01 | Native document identity | Stable document identity, native format, revision/version and source fingerprint | BLOCKED |
| Q-02 | Dependency closure | Complete enumeration of linked/referenced documents and local dependencies; unresolved references detectable | BLOCKED |
| Q-03 | Assembly hierarchy | Parent-child structure, subassemblies, part definitions and occurrence-level identity | BLOCKED |
| Q-04 | Repeated instances | Two or more instances of one definition remain independently identifiable | BLOCKED |
| Q-05 | Instance state | Suppressed, unloaded, hidden, lightweight/proxy and error states are observable | BLOCKED |
| Q-06 | Placement transforms | Native occurrence transforms, parent/child direction, units and rotation convention are observable | BLOCKED |
| Q-07 | Joint semantics | Native joint/mate type, participating occurrences, connector frames, axis direction and limits are observable where authored | BLOCKED |
| Q-08 | Datum/reference frames | Explicit coordinate systems and datum axes can be enumerated with persistent references | BLOCKED |
| Q-09 | Geometry validity | Solid/shell/surface/mesh distinction, null/empty state, kernel validity and supported geometric properties are accessible | BLOCKED |
| Q-10 | Mass-property provenance | Geometry-derived volume/centroid can be distinguished from assigned material, density, mass and mass CoM | BLOCKED |
| Q-11 | Configuration state | Active configuration, suppression/configuration effects and referenced component versions are captured | BLOCKED |
| Q-12 | Stable references | Persistent native identifiers or a documented strategy that survives harmless tree reorder/rename operations | BLOCKED |
| Q-13 | Reproducibility | Same immutable source revision and extraction build produce semantically identical normalized output | BLOCKED |
| Q-14 | Read-only safety | Extraction leaves source bytes/version and source state unchanged | BLOCKED |
| Q-15 | Automation feasibility | Supported API, authentication/licensing, runtime and version compatibility documented | BLOCKED |
| Q-16 | Independent review | Extracted mapping and critical joint/frame semantics can be reviewed independently | BLOCKED |

A capability is not PASS merely because it exists in the user interface. It must be accessible through the intended supported API or a documented, reviewable manual evidence process, and it must be demonstrated against the nominated application version.

## 5. Candidate assessment method

Candidates are assessed only after the source platform is declared. Initial candidates may include FreeCAD, SOLIDWORKS, Onshape, or another platform nominated by the project owner. This list is not a recommendation or a preselection.

For each candidate, record:

- Official API documentation URLs and exact API version.
- Supported operating systems and runtime dependencies.
- Authentication, licensing and unattended-execution constraints.
- Native assembly and joint/mate API coverage.
- Stable identity and revision semantics.
- Geometry-kernel access and limitations.
- Export/neutral-format behavior, recorded separately from native extraction.
- Known gaps and explicit manual-review requirements.

Do not collapse different platforms into a fictional common capability. A platform-neutral adapter interface may be defined, but each backend must declare its own capability profile and limitations.

### 5.1 Evidence references reviewed for this baseline

These references establish that the candidate platforms expose materially different native concepts; they do not, by themselves, qualify any platform:

- Onshape Assembly documentation describes hierarchical part/subassembly instances and degrees of freedom/relations: https://cad.onshape.com/help/Content/Assembly/assembly.htm
- Onshape Mates documentation describes mate coordinate systems and degrees of freedom embedded in mates: https://cad.onshape.com/help/Content/Assembly/mates.htm
- Onshape Instances List documentation describes instances, mate connectors, mates, relations, and instance state indicators: https://cad.onshape.com/help/Content/Assembly/instances_list.htm
- Onshape linked-document documentation describes references to specific document versions: https://cad.onshape.com/help/Content/Document/linking_documents.htm
- FreeCAD's generated API documentation exposes Assembly and Joint-related APIs; exact behavior must be verified against the nominated release: https://freecad.github.io/SourceDoc/db/d55/classJointObject_1_1Joint.html
- FreeCAD TopoShape API documentation describes geometric properties such as solids, volume, center of mass, placement, and validity checks; geometric properties must not be misrepresented as physical mass properties: https://github.com/FreeCAD/FreeCAD-documentation/blob/main/wiki/TopoShape_API.md
- SOLIDWORKS API documentation distinguishes presentation transforms from underlying model geometry and assembly positioning: https://help.solidworks.com/2025/English/api/sldworksapiprogguide/Overview/Presentation_Transforms.htm

Documentation is version-sensitive. Re-check the references against the exact installed/released application version during qualification. Community examples and third-party wrappers may inform investigation but are not sufficient as authoritative evidence for a production adapter.

## 6. Controlled reference fixture requirements

Before accepting a backend, build or obtain a small native fixture set in the nominated platform. Each fixture must have independently recorded expected results.

| Fixture | Minimum content | Required observation |
|---|---|---|
| F-01 | One part and one assembly occurrence | Definition identity, occurrence identity and placement |
| F-02 | Same part inserted twice | Two distinct occurrences with correct independent transforms |
| F-03 | Nested subassembly | Correct hierarchy and composed transforms |
| F-04 | Explicit revolute joint/mate | Joint type, participants, connector frames and signed axis |
| F-05 | Explicit prismatic joint/mate | Joint type, participants, axis and translation convention |
| F-06 | Named datum coordinate system | Origin, orientation, parent frame and persistent reference |
| F-07 | Suppressed/unloaded/error component | State is detected and cannot silently disappear from inventory |
| F-08 | Linked/external dependency | Dependency identity, pinned version/revision and missing-reference behavior |
| F-09 | Valid solid plus surface/shell/mesh | Entity type, validity and geometric-property availability |
| F-10 | Unit/configuration variation | Raw units, normalized SI values and active configuration are unambiguous |
| F-11 | Harmless tree reorder/rename | Stable identity strategy remains valid or emits a documented identity change |
| F-12 | Deliberately broken reference | Extraction blocks with a specific, traceable diagnostic |

Fixtures are test artifacts, not robot design evidence. Their dimensions and properties must be labelled TEST-ONLY and must never populate the actual hexapod engineering manifest.

## 7. Extraction contract acceptance criteria

The first backend must produce four separately versioned outputs, consistent with the architecture baseline:

1. **Native Source Package** — immutable source files/documents and dependency closure, or immutable cloud document/version references where the platform is cloud-native.
2. **Observed Extraction Snapshot** — raw observations obtained independently from the native API, including source IDs, occurrence paths, component states, placements, joints, datum frames, geometry descriptors, and extraction diagnostics.
3. **Engineering Manifest** — project-owned semantic mapping and reviewed engineering interpretation; never generated by copying the observed snapshot wholesale.
4. **Reconciliation Report** — explicit comparison, mismatches, blockers, unsupported fields, and provenance.

Every derived field must identify its source observation, conversion/mapping rule, tool version, and review status. Preserve raw native values alongside normalized values.

The extractor must fail closed on unresolved dependencies, unsupported joint types, ambiguous units, non-finite transforms, invalid handedness, missing occurrence identity, or source mutation.

## 8. Qualification gates and exit criteria

### Gate A — Platform declared
- Exact application/version/build and source format recorded.
- Native project/dependency location and access method known.
- Representative source package identified.
- No assumption about platform remains.

### Gate B — API capability evidence
- Q-01 through Q-16 assessed as PASS, PARTIAL, or FAIL with citations and notes.
- Every PARTIAL/FAIL has a mitigation and a clear statement of whether it blocks automated extraction.
- Licensing and runtime constraints are understood.

### Gate C — Native fixture conformance
- Applicable fixtures F-01 through F-12 executed.
- Expected observations independently reviewed.
- Negative cases fail closed.
- Repeated runs on the same immutable source revision produce deterministic semantic output.

### Gate D — Read-only and provenance proof
- Source state is unchanged before/after extraction.
- All dependencies are accounted for.
- Raw snapshot, mapping and reconciliation are distinct artifacts.
- Hashes, version identities, tool build and invocation metadata are recorded.

### Qualification decision
- **QUALIFIED:** all safety-critical requirements pass; remaining non-critical limitations are documented and accepted.
- **QUALIFIED WITH RESTRICTIONS:** only if all limitations are bounded, explicit, independently reviewed, and do not undermine identity, dependency closure, transform or joint semantics.
- **NOT QUALIFIED:** any critical requirement fails or remains unknown.
- **BLOCKED:** required platform/source evidence has not been supplied.

No native production adapter may be designated release-ready before this decision is recorded.

## 9. Explicit exclusions

This qualification does not:
- Select or install a CAD application.
- Create or infer the hexapod CAD assembly.
- Invent dimensions, materials, masses, center of mass, actuator data, tolerances or contact properties.
- Treat STEP/IGES/STL as a complete substitute for native assembly semantics.
- Infer mechanical joints from arbitrary geometric features without reviewed mapping.
- Invoke LC-001 or any static-equilibrium solver.
- Claim mechanical, structural, dynamic, manufacturing or physical feasibility.

## 10. Decision record — currently open

| Field | Current value |
|---|---|
| Platform | NOT DECLARED |
| Edition | UNKNOWN |
| Exact version/build | UNKNOWN |
| Native source format | UNKNOWN |
| Assembly identity/revision | UNKNOWN |
| Dependency closure | NOT PROVIDED |
| Representative native package | NOT PROVIDED |
| API capability assessment | NOT STARTED |
| Fixture conformance | NOT STARTED |
| Qualification result | BLOCKED — SOURCE PLATFORM NOT DECLARED |
| Production adapter authorization | NOT AUTHORIZED |

### Required next input

The project owner must identify the CAD application and exact version/build used for the mechanical assembly. If the assembly has not yet been authored, state that explicitly; the next engineering decision will then be platform selection against this qualification matrix, not adapter implementation.

## 11. Change control

Any change to platform, application version, native format, assembly identity strategy, API version, or extraction backend requires impact assessment and requalification of affected requirements. Qualification evidence is tied to the exact application build and source revision used during testing.
