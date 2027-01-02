# CAD Extraction Adapter — Architecture and Evidence Contract

## Status

- Decision: architecture baseline only; no production CAD adapter is approved yet.
- Parent baseline: `8686dcde07f180c75816c97d499ae9b664e12148`.
- Scope: define how native CAD evidence is acquired, normalized, audited, and reconciled without confusing declared engineering intent with observed CAD data.
- Non-goal: select a CAD authoring platform by convenience or implement a parser against an unconfirmed source format.

## 1. Engineering decision

The extraction pipeline MUST separate four distinct data products:

1. **Native source package** — immutable CAD document(s), referenced dependencies, application/export metadata, and source hashes.
2. **Observed extraction snapshot** — facts read from the CAD application/kernel, with explicit source object identity and coordinate-frame semantics.
3. **Engineering manifest** — reviewed design intent: canonical component roles, frame hierarchy, joint datums, units, conventions, and assembly identity.
4. **Reconciliation report** — comparison of observed snapshot against the engineering manifest, including omissions, ambiguity, unsupported features, and review state.

The extractor MUST NOT generate the engineering manifest by copying it and then compare the copy to itself. That would be circular evidence. The observed snapshot and engineering manifest must have independently traceable origins.

The current `cad_semantic_inventory/1.0` gate is retained as a metadata reconciliation gate. It is not silently redefined as a geometric-kernel validator. A future adapter may produce its inventory only after a reviewed mapping from native CAD entities to the existing semantic schema is established. If the current schema cannot express an observed fact without loss, version the schema rather than discard the fact.

## 2. Source package and provenance

A source package MUST be closed over all files needed to resolve the assembly. It MUST include:

- the top-level native assembly or neutral exchange file;
- all referenced part documents and external linked documents;
- an explicit dependency manifest with relative paths, byte sizes, and SHA-256 digests;
- source application name, exact version/build, operating environment, and export/import settings where applicable;
- source document identity/revision as represented by the authoring system;
- units and coordinate conventions as declared by the source document and independently confirmed;
- an extraction run record containing adapter version, adapter source commit, invocation, start/end timestamps, exit status, warnings, and output hashes.

Unresolved external references, missing components, unloaded/suppressed instances, proxy objects, unsupported entities, or ambiguous units MUST be reported explicitly. They MUST NOT be silently skipped or replaced with defaults.

Paths in a package are package-relative. Path traversal, absolute paths, and symlinks escaping the package root are rejected. Hashes are computed from bytes, not trusted from metadata. A package is immutable once an extraction run begins; changes require a new package identity and run.

## 3. Occurrence identity and assembly structure

The adapter MUST distinguish a **document/definition** from an **assembly occurrence/instance**. A part reused in multiple locations is one definition but multiple occurrences.

Each observed occurrence should preserve, where the CAD API exposes them:

- stable native persistent reference or document-scoped object identifier;
- full occurrence path from the root assembly;
- referenced document/part identity and revision;
- native object name separately from display label;
- parent occurrence;
- suppression, visibility, load, and reference-resolution state;
- native placement and the frame in which that placement is expressed;
- multiplicity and pattern/array membership where applicable.

Display labels, tree row indices, transient object pointers, and export ordering are not stable identifiers and MUST NOT be used as sole identity keys. If the CAD platform offers no persistent IDs, the adapter must construct a documented composite identity and mark its stability limitations.

The extraction must preserve repeated instances and assembly hierarchy. Flattening an assembly into a list of unique part files is not acceptable.

## 4. Coordinate frames, units, and transformations

Every extracted transform MUST state:

- parent frame and child frame;
- source coordinate system;
- translation unit;
- rotation representation and convention;
- handedness;
- transform direction (for example, parent_T_child);
- whether it is a native placement, a derived placement, or a reviewed datum mapping.

Use homogeneous transforms internally with a single documented composition convention. The adapter must not infer Euler conventions from numeric values. It must obtain the convention from authoritative API/documentation or require an explicit reviewed configuration.

Normalize length to metres and angles to radians only at the boundary to the existing engineering evaluators. Preserve original values and source units in the raw snapshot. Reject non-finite values, singular/invalid rotations, reflections where a proper rigid transform is required, and unit ambiguity.

Do not infer joint axes from arbitrary faces, edges, cylinders, or tessellated meshes without an explicit, reviewed feature-mapping rule. Prefer native datum axes, coordinate systems, joint objects, or constrained references. Record axis origin, signed direction, source entity reference, local frame, and right-hand-rule meaning. An axis direction without sign semantics is insufficient for kinematic reconciliation.

The existing six-leg/18-axis contract is a project-level expectation, not a reason to fabricate missing CAD datums. Missing or ambiguous axes block release.

## 5. Geometry evidence (separate from semantic metadata)

A real extraction adapter must report kernel-level geometry facts separately from semantic roles. At minimum, for each solid-bearing occurrence, capture:

- shape/solid count and null/empty state;
- kernel validity result and reported validation errors;
- source unit context;
- volume, surface area, and axis-aligned bounding box in declared units;
- center of mass only when the kernel reports a valid closed solid and the result is explicitly identified as geometric center of mass;
- whether the object is a solid, shell, compound, surface, mesh, or non-geometric assembly object.

These are diagnostic geometry properties, not approved physical mass properties. Geometric volume is not mass; mass requires reviewed material/density assignments and treatment of fasteners, voids, cables, actuators, and other omitted components.

The adapter must preserve the kernel/application version and validation method. It must not claim universal geometric validity from one kernel's validity flag. Exact B-rep signatures may be recorded as opaque version-scoped diagnostics, but MUST NOT be treated as stable cross-version identities unless demonstrated by controlled tests. Tessellation hashes are not substitutes for exact geometry identity.

Collision, clearance, tolerance stack, interference fit, structural stress, and manufacturability remain separate analyses with their own assumptions and evidence.

## 6. Mapping and review model

Mapping native entities to project semantics MUST be explicit and reviewable. For each mapping retain:

- native source reference and occurrence path;
- target manifest component/frame identifier;
- mapping rule and rule version;
- mapping method (native property, explicit configuration, or manual reviewed);
- source owner and independent reviewer;
- review date and review record;
- unresolved ambiguity and disposition.

The adapter may automate extraction of native facts. It must not autonomously decide that an arbitrary component is a femur, tibia, foot, actuator, or sensor based only on a filename or display label. Role classification requires authoritative CAD metadata or reviewed mapping.

Independent review must inspect both the source CAD application and the generated evidence. Merely approving the JSON output without checking the native source is insufficient.

## 7. Adapter architecture

Implement a platform-neutral core plus platform-specific adapters:

- **Core contract layer:** schemas, canonical serialization, package closure, path safety, hashing, deterministic reports, and status model.
- **CAD backend adapter:** thin integration with one confirmed CAD application/API; reads native document/assembly entities and emits the raw observed snapshot.
- **Mapping layer:** reviewed configuration mapping native identities to project component/frame semantics.
- **Evidence builder:** packages source closure, raw snapshot, execution record, mapping record, and hashes.
- **Reconciliation layer:** feeds only reviewed normalized facts into the existing manifest and semantic gate; never calls a load solver.

Do not create a generic parser that claims to support STEP, IGES, FCStd, and SolidWorks assemblies equally. Neutral formats can lose constraints, datum semantics, persistent identities, suppression state, and native assembly structure. Each supported format/backend requires a declared capability matrix and conformance tests.

The first backend is selected only after the actual authoring application, version, and representative native assembly are known. A backend that cannot recover required semantics must report unsupported capability and block the gate rather than approximate.

## 8. Determinism and failure semantics

The extraction output must be deterministic for identical source bytes, adapter version, configuration, and declared environment, except for explicitly isolated run metadata such as timestamps and run IDs.

Canonical evidence serialization must define key ordering, numeric encoding/precision policy, Unicode normalization, array ordering rules, and treatment of negative zero. Never round geometry or transform values before validation merely to make snapshots compare equal.

Statuses must distinguish at least:

- `PASS`: all required extraction, mapping, geometry-evidence, and review gates pass within declared scope;
- `BLOCKED`: missing source closure, unsupported CAD feature, unresolved mapping, missing review, or incomplete evidence;
- `MISMATCH`: observed source facts conflict with the engineering manifest;
- `INVALID`: malformed package, unsafe path, invalid transform/unit, corrupted source, or schema violation;
- `INDETERMINATE`: the backend/kernel cannot establish a required property.

An inability to inspect a feature is not a pass and is not automatically a mismatch.

## 9. Verification strategy

Before using a real robot assembly, the adapter must pass:

1. **API contract tests:** known native API objects, version detection, units, transform direction, and error handling.
2. **Controlled CAD fixtures:** deliberately authored small assemblies with known nested occurrences, repeated parts, rotations, translations, datums, missing references, suppressed instances, and invalid solids.
3. **Metamorphic tests:** equivalent placements represented through nested transforms, reordered tree entries, repeated instances, and unit conversions must preserve normalized results.
4. **Round-trip checks:** compare extracted placements and geometry diagnostics with independently obtained CAD application measurements or a second trusted path.
5. **Negative tests:** missing dependencies, ambiguous units, unsupported objects, stale mappings, mirrored transforms, invalid shapes, and altered source bytes must fail closed.
6. **Reproducibility:** repeat extraction from identical immutable packages and compare canonical outputs.
7. **Independent engineering review:** verify role mapping, datums, signed axes, occurrence completeness, and source traceability in the native CAD application.

Synthetic fixtures validate adapter software only. They are never project geometry evidence.

## 10. Staged implementation and exit criteria

### 1.11A — Architecture and source-platform qualification
- Confirm authoring application, exact version, source format, and dependency packaging.
- Build a backend capability matrix against the requirements above.
- Select the first backend based on native API access and semantic fidelity, not convenience.
- Exit: a documented decision record and a representative source package can be opened reproducibly.

### 1.11B — Raw extraction contract and fixture corpus
- Define versioned raw snapshot and run-record schemas.
- Build controlled CAD fixtures and expected observations.
- Exit: schema, fixture source, expected results, and negative cases reviewed.

### 1.11C — First native adapter
- Implement read-only extraction; no writes or mutation of source CAD documents.
- Preserve occurrences, native references, placements, units, datums, geometry diagnostics, and warnings.
- Exit: adapter conformance suite passes and output is reproducible.

### 1.11D — Reviewed semantic mapping
- Map observed native occurrences/datums to project component/frame IDs.
- Record provenance and independent review.
- Exit: all required six-leg components and 18 signed joint axes are traceable to source entities, or the report remains BLOCKED.

### 1.11E — Gate integration
- Build the reviewed `cad_semantic_inventory` from observed snapshot plus approved mapping.
- Run existing semantic gate and separate geometry-evidence checks.
- Exit: independent reviewer accepts the evidence package; no solver is invoked.

Only after these exits should the project proceed to mass-property evidence, geometric collision/clearance, and LC-001 integration. Those remain distinct engineering gates.

## 11. Explicitly deferred

- Choosing FreeCAD, SolidWorks, Onshape, or another platform without knowing the actual source.
- Guessing dimensions, link lengths, material, density, mass, center of mass, tolerances, or actuator data.
- Treating STEP/IGES export as guaranteed preservation of native assembly semantics.
- Inferring component roles from names alone.
- Generating a production inventory from synthetic fixtures.
- Invoking LC-001 or any load solver from the extraction adapter.
- Claiming physical feasibility, manufacturability, or design release from extraction success.

## 12. Current blocker

The actual CAD authoring application, exact version, and representative native assembly/dependency package have not yet been established in project evidence. Therefore implementation of a platform-specific extractor is intentionally gated. The next technical action is source-platform qualification, not writing a speculative parser.
