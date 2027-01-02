# HR-MEC-003 — Geometry, Joint and Datum Definition Register

**Revision:** 0.1-draft  
**Date:** 2027-01-02  
**Status:** Controlled extraction template only. No project dimensions or joint geometry have been extracted, reconciled, approved, or released in this revision.

## 1. Purpose

Establish the controlled parameter register and evidence procedure required to convert the owner's existing conceptual drawings/model into a traceable mechanical geometry definition.

HR-MEC-003 is deliberately a **blank engineering register**, not a guessed reconstruction. It defines what must be measured or extracted, how each value is classified, and what evidence is required before a parameter can drive CAD, kinematics, structural analysis, actuator sizing, or manufacturing.

## 2. Source artifact register

The following artifacts are known from project history. Their native files, exact paths, formats, and current revisions have not been supplied or inspected in this work step.

| Source ID | Artifact | Known representation | Current evidence status | Required action |
|---|---|---|---|---|
| SRC-ME-001 | HR-ME-001 — Mechanical Engineering Drawing | Raster drawing | Known to exist; dimensions not independently inspected here | Obtain original image/PDF and inspect every view, dimension, scale and note |
| SRC-AS-002 | HR-AS-002 — Exploded Assembly Drawing | Raster drawing | Known to exist; component boundaries not independently reconciled | Obtain original and map callouts/parts to HR-MEC-002 |
| SRC-KN-003 | HR-KN-003 — Kinematic Architecture Drawing | Raster drawing | Known to exist; joint axes and dimensions not independently reconciled | Obtain original and compare chain, axes, zero references and link definitions |
| SRC-3D-001 | HR-3D-001 — Conceptual 3D Model | Native format/location unknown | Existence reported; no file inspected | Obtain native file or neutral export (STEP/STP preferred where available) and inspect model tree/units |
| SRC-POSTER-001 | Scientific poster and supplemental boards | Multi-page document/images | Reported to exist; not treated as dimensional authority | Use only for cross-reference unless it contains explicit traceable dimensions |

A filename or visual resemblance is not sufficient source identity. On receipt, record the exact filename, file hash, format, size, source revision/date if present, and acquisition date. Preserve original artifacts unchanged.

## 3. Parameter evidence states

Each parameter shall carry exactly one current evidence state:

| State | Meaning | Downstream use |
|---|---|---|
| UNKNOWN | No defensible value or source | No numerical use |
| DRAFT | Proposed value or interpretation | Discussion only |
| EXTRACTED | Read from a specific source using a recorded method | Controlled exploratory analysis only; uncertainty mandatory |
| RECONCILED | Independently compared with other views/sources and discrepancies dispositioned | Engineering review; not yet authoritative |
| RELEASED | Explicitly approved with source, units, uncertainty/tolerance, owner and revision | May feed controlled CAD and calculations |
| REJECTED | Source interpretation or value rejected with reason | Retain for audit; exclude from active model |
| SUPERSEDED | Replaced by a newer controlled parameter | Retain history; use current released revision only |

No parameter in this initial register is beyond UNKNOWN. A value inferred from image pixels or visual proportions must never be marked RELEASED.

## 4. Geometry parameter catalogue

All quantities use SI units. Angles use radians internally; source degrees may be retained in the extraction record with explicit conversion. Coordinate frames must be right-handed and named.

### 4.1 Body and global datum

| Parameter ID | Definition | Unit | Initial state |
|---|---|---:|---|
| GEO-BDY-001 | Body datum origin and definition | frame | UNKNOWN |
| GEO-BDY-002 | Body +X forward / +Y left / +Z up datum confirmation | convention | DRAFT project convention |
| GEO-BDY-003 | Body outer envelope (X/Y/Z extents) | m | UNKNOWN |
| GEO-BDY-004 | Structural reference planes/surfaces | geometry | UNKNOWN |
| GEO-BDY-005 | Body height and ground-clearance reference | m | UNKNOWN |
| GEO-BDY-006 | Body shell/frame part boundaries | count/geometry | UNKNOWN |
| GEO-BDY-007 | Internal equipment mounting datums | frame/geometry | UNKNOWN |
| GEO-BDY-008 | Payload mounting datum and pattern | geometry | UNKNOWN |

The current +X forward, +Y left, +Z up convention is a working project convention, not a released datum realization.

### 4.2 Six leg attachment stations

For each station (i \in \{FL,FR,ML,MR,RL,RR\}\):

| Parameter ID pattern | Definition | Unit | Initial state |
|---|---|---:|---|
| GEO-LEG-i-001 | J1 yaw-axis origin in body frame | m | UNKNOWN |
| GEO-LEG-i-002 | J1 yaw-axis unit direction in body frame | unit vector | UNKNOWN |
| GEO-LEG-i-003 | Neutral radial azimuth / mounting orientation | rad | UNKNOWN |
| GEO-LEG-i-004 | Leg mounting interface geometry | geometry | UNKNOWN |
| GEO-LEG-i-005 | Local leg frame origin and orientation | frame | UNKNOWN |

The six station transforms must be independently recorded. Symmetry or mirroring may be used only after the source geometry confirms it; left/right sign changes must be represented by explicit transforms.

### 4.3 Candidate C working-reference joint chain

For each leg, the Candidate C working-reference chain has three nominal revolute axes. This table does not freeze the physical topology.

| Parameter ID pattern | Definition | Unit | Initial state |
|---|---|---:|---|
| GEO-JNT-i-001 | J1 axis origin and direction | m / unit vector | UNKNOWN |
| GEO-JNT-i-002 | J1 zero reference, positive direction and travel limits | rad | UNKNOWN |
| GEO-JNT-i-003 | Fixed yaw-to-hip offset / coxa geometry | m / geometry | UNKNOWN |
| GEO-JNT-i-004 | J2 axis origin and direction | m / unit vector | UNKNOWN |
| GEO-JNT-i-005 | J2 zero reference, positive direction and travel limits | rad | UNKNOWN |
| GEO-JNT-i-006 | J2-to-J3 pivot distance (femur reference length) | m | UNKNOWN |
| GEO-JNT-i-007 | J3 axis origin and direction | m / unit vector | UNKNOWN |
| GEO-JNT-i-008 | J3 zero reference, positive direction and travel limits | rad | UNKNOWN |
| GEO-JNT-i-009 | J3-to-foot reference distance (tibia/foot chain) | m | UNKNOWN |
| GEO-JNT-i-010 | Hard-stop geometry and travel limits | geometry / rad | UNKNOWN |
| GEO-JNT-i-011 | Joint support, bearing and shaft arrangement | geometry | UNKNOWN |
| GEO-JNT-i-012 | Actuator output-to-joint transmission interface | geometry | UNKNOWN |

The actual axis origins, offsets and link lengths must be derived from the native model or dimensioned drawings. Do not assume that visible exterior surfaces coincide with joint axes or link centerlines.

### 4.4 Links, feet and distal junction

| Parameter ID pattern | Definition | Unit | Initial state |
|---|---|---:|---|
| GEO-LNK-i-001 | Coxa/offset structural part boundary and centerline | geometry | UNKNOWN |
| GEO-LNK-i-002 | Femur link centerline, cross-section and endpoints | geometry | UNKNOWN |
| GEO-LNK-i-003 | Tibia link centerline, cross-section and endpoints | geometry | UNKNOWN |
| GEO-FOT-i-001 | Foot/contact reference point and local frame | frame | UNKNOWN |
| GEO-FOT-i-002 | Foot contact surface geometry | geometry | UNKNOWN |
| GEO-FOT-i-003 | Foot compliance or passive mobility, if any | function/geometry | UNKNOWN |
| GEO-DST-i-001 | Function of distal foot-adjacent junction | classification | UNKNOWN |
| GEO-DST-i-002 | Distal junction axis/DOF, only if source evidence confirms one | geometry / count | UNKNOWN |

The distal junction must remain unclassified until the source model/drawing establishes whether it is a rigid connector, bearing, passive compliance element, ankle, foot mount, or other feature. Do not add a fourth joint to the kinematic model based on appearance.

### 4.5 Actuator, bracket, bearing and cable envelopes

| Parameter ID pattern | Definition | Unit | Initial state |
|---|---|---:|---|
| GEO-ACT-i-001 | Actuator external envelope and mounting datums | m / geometry | UNKNOWN |
| GEO-ACT-i-002 | Output shaft axis and interface | frame / geometry | UNKNOWN |
| GEO-BRG-i-001 | Bearing/support envelope and load orientation | geometry | UNKNOWN |
| GEO-BRK-i-001 | Bracket/housing envelope and attachment datums | geometry | UNKNOWN |
| GEO-CBL-i-001 | Cable exit, bend allowance and moving envelope | geometry | UNKNOWN |

No actuator or bearing model is selected. Supplier CAD may be added only after exact manufacturer, part number, revision and source authenticity are recorded.

## 5. Parameter record template

Every extracted parameter must have an individual record with these fields:

| Field | Required content |
|---|---|
| Parameter ID | Stable identifier from Section 4 or approved extension |
| Value | Numeric value or controlled geometry reference |
| Unit | SI unit; no implicit units |
| Frame/reference | Named frame, origin, axis, datum or feature |
| Source artifact | Source ID, exact filename and revision |
| Source location | Drawing sheet/view/dimension or CAD object/feature path |
| Extraction method | Native parameter, dimension annotation, calibrated image, measurement, or visual estimate |
| Uncertainty/tolerance | Source tolerance or extraction uncertainty; UNKNOWN if unavailable |
| Cross-check | Independent view, dimension, CAD feature or measurement used |
| Status | UNKNOWN / DRAFT / EXTRACTED / RECONCILED / RELEASED / REJECTED / SUPERSEDED |
| Reviewer/decision | Person, date, decision and rationale |
| Downstream dependencies | CAD, FK/IK, collision, loads, stability, actuator sizing, manufacturing |

Visual estimates must be explicitly labelled as estimates and may not be promoted to RELEASED without independent dimensional evidence.

## 6. Reconciliation procedure

1. Identify and preserve the original source artifact.
2. Confirm units, projection method, drawing scale, revision and completeness.
3. Identify datums and coordinate frames before extracting coordinates.
4. Extract dimensions and joint references without assuming symmetry.
5. Compare front/top/side/section/exploded views and native CAD features.
6. Reconcile HR-ME-001, HR-AS-002, HR-KN-003 and HR-3D-001 against one another.
7. Compare the resulting joint chain with the Candidate C working-reference equations and transforms.
8. Record each discrepancy, ambiguity, and unsupported inference as an issue.
9. Independently review the parameter records and uncertainty.
10. Release only explicitly approved parameters with revision traceability.

If a source lacks a dimension, scale, or unambiguous feature reference, the parameter remains UNKNOWN/TBD. Do not back-calculate a dimension from a render unless a calibrated, independently verified reference makes that method defensible; such a value remains EXTRACTED with uncertainty until review.

## 7. Downstream release gates

A geometry parameter is not automatically suitable for every use. Its intended downstream use must be reviewed.

- **CAD placement gate:** released body datum, attachment transforms, joint axes and mating interfaces.
- **Kinematics gate:** released joint origins/axes, link pivot distances, foot reference and joint zero/sign conventions.
- **Collision gate:** complete link/actuator/bracket/cable envelopes, tolerances and swept motion.
- **Structural gate:** cross-sections, materials, joints, fasteners, load cases and allowable criteria.
- **Actuator gate:** link/actuator mass properties, lever arms, contact loads, transmission and supplier ratings.
- **Stability gate:** body/leg geometry, mass distribution, center of mass, contact locations and friction assumptions.
- **Manufacturing gate:** dimensions, tolerances, materials, process, surface/fit requirements, inspection and assembly definition.

A parameter released for visualization is not necessarily released for structural sizing or manufacturing. Any restricted use must be stated in its record.

## 8. Relationship to requirements and architecture

- HR-MEC-002 defines the mechanical assembly and interface decomposition.
- HR-SYS-003 SYS-REQ-006 through SYS-REQ-011 require controlled leg attachment, joint/link/foot definition, load cases, hazard-aware geometry, payload interfaces and sufficient geometry/mass-property data.
- HR-LOC-001 through HR-LOC-005 depend on released geometry, reachable workspaces, contact references and collision constraints.
- HR-NAV-003 traversability depends on the released robot envelope and swept volume.
- HR-SAF-002 through HR-SAF-006 require mechanical hazard controls, fault response and evidence appropriate to the actual design.
- The Phase 1 project gate requires geometry/interference checks, force and actuator calculations, component evidence, uncertainty and owner/reviewer approval.

This register provides traceability structure only. It does not satisfy those requirements or gates.

## 9. Current status and next evidence needed

**Parameters released:** 0 in this register.  
**Parameters extracted in this step:** 0.  
**Parameters reconciled in this step:** 0.  
**Native CAD inspected in this step:** NO.  
**Raster drawings inspected in this step:** NO.  
**Numerical geometry calculations performed in this step:** NONE.  
**Physical measurements or validation:** NONE.

The next evidence-bearing action is to obtain the original HR-3D-001 native file or a neutral CAD export and the original HR-ME-001 / HR-AS-002 / HR-KN-003 files. Only then can parameter records be populated from source evidence. Until those artifacts are available, all dimensional fields remain UNKNOWN.

This document does not approve Candidate C, freeze the 18-DOF topology, release any geometry or interface, authorize procurement/fabrication, or authorize physical activity.

## 10. Related documents

- [HR-MEC-002 — Mechanical Architecture and Design Decomposition](HR-MEC-002-mechanical-architecture-and-design-decomposition.md)
- [Phase 1 overview](phase-1-overview.md)
- [Mechanical Reference Architecture — 18-DOF Hexapod](mechanical-reference-architecture.md)
- [Candidate C — Parametric Geometry Design Space](geometry-design-space.md)
- [HR-SYS-003 — System Requirements and Interface Definition](../system/HR-SYS-003-system-requirements-and-interface-definition.md)
- [Project Plan](../project-plan.md)
