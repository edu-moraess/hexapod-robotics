# HR-MEC-002 — Mechanical Architecture and Design Decomposition

**Revision:** 0.1-draft  
**Date:** 2027-01-02  
**Status:** Proposed mechanical architecture decomposition for Phase 1 review. Not approved, not a released CAD definition, and not authorization to procure, fabricate, assemble, energize, test, or operate hardware.

## 1. Purpose

Decompose the hexapod's mechanical platform into identifiable assemblies, subassemblies, components, and controlled interfaces so that subsequent geometry extraction, parametric CAD, load-path analysis, actuator sizing, manufacturing review, and verification can proceed without inventing missing dimensions.

This document defines a **work breakdown and interface architecture**, not final geometry. It does not claim that the assemblies below already exist as CAD parts or physical hardware.

## 2. Governing inputs and design boundary

This decomposition is subordinate to:
- [Phase 1 overview](phase-1-overview.md);
- [Mechanical Reference Architecture — 18-DOF Hexapod](mechanical-reference-architecture.md);
- [Candidate C — Parametric Geometry Design Space](geometry-design-space.md);
- [Irregular-Terrain Mission Requirements](irregular-terrain-requirements.md);
- [Preliminary Stability and Locomotion Analysis](stability-preliminary-analysis.md);
- [Mechanical Load-Case Input Register](load-case-input-register.md), where applicable;
- [HR-SYS-003 — System Requirements and Interface Definition](../system/HR-SYS-003-system-requirements-and-interface-definition.md);
- [HR-SAF-001 through HR-SAF-006](../safety/README.md).

The initial mission remains low-speed terrestrial locomotion over uneven ground. The operating envelope is not quantified.

Candidate C (nominal serial yaw-pitch-pitch, three actuated revolute joints per leg and 18 actuated DOF total) is the **working reference by project-owner direction** for the next Phase 1 design iteration. It is not a frozen architecture. Candidates A and B remain alternatives until the Phase 1 decision gate is satisfied. No physical joint count, linkage, or distal foot-adjacent feature is released by this decomposition.

## 3. Architecture decomposition

### 3.1 Level 0 — Complete mechanical platform (HR-MEC-ASM-000)

The mechanical platform is provisionally decomposed into:

1. **Central body and structural backbone** (HR-MEC-ASM-100).
2. **Six leg assemblies** (HR-MEC-ASM-200-FL, -FR, -ML, -MR, -RL, -RR).
3. **Foot/contact assemblies** (provisionally within each leg assembly; detailed boundary TBD).
4. **Payload and accessory mounting provisions** (HR-MEC-ASM-300; capability and rating TBD).
5. **Mechanical protection and service provisions** (HR-MEC-ASM-400; guards, cable retention, access and replaceable interfaces, as required by hazard/design review).
6. **Mechanical fasteners and retention features** (controlled at assembly/component level; no fastener series selected).

The identifiers are proposed document/CAD naming conventions. They are not existing part numbers, released BOM entries, or evidence that CAD objects have been created.

### 3.2 Level 1 — Central body and structural backbone (HR-MEC-ASM-100)

Functional decomposition:
- upper/lower body shell or frame elements, if required by the final construction;
- primary structural backbone or load-bearing frame;
- six leg-attachment stations and their local reinforcement/interface features;
- internal mounting provisions for future power, compute, and sensing equipment;
- payload/accessory mounting interface, if approved;
- access openings, covers, cable passages, and service access, where justified;
- datum and reference features for assembly and inspection.

No shell count, frame topology, wall thickness, material, enclosure rating, or body envelope is selected. The current faceted exterior appearance is a visual concept, not proof of the internal load-bearing structure.

The body definition must eventually establish:
- a controlled body coordinate frame and datum scheme;
- six attachment station transforms and their tolerances;
- continuous load paths from each leg station into the central structure;
- actuator/bracket/bearing access and replacement strategy;
- interference and clearance with all leg swept volumes;
- mounting and retention of payload and internal equipment;
- mass, center of mass, and inertia contribution with traceable component data.

### 3.3 Level 1 — Six leg assemblies (HR-MEC-ASM-200-*)

Each leg is an independently identified assembly. Provisional station identifiers are FL, FR, ML, MR, RL, RR. Exact positions, mounting transforms, and mirrored sign conventions must come from controlled geometry, not from labels alone.

For the Candidate C working reference, each leg assembly is decomposed functionally into:

1. **Body attachment interface** — locates and retains the leg module against the central body.
2. **Yaw joint support/module (J1)** — provides the candidate vertical-axis rotation and carries the associated structural loads through a supported mechanical arrangement.
3. **Fixed radial offset / coxa structure** — establishes the geometric offset between the yaw axis and the hip-pitch axis; exact construction and whether it is a separate part remain TBD.
4. **Hip-pitch joint support/module (J2)** — supports the femur pivot and transfers loads into the upstream structure.
5. **Femur link** — structural member between the J2 and J3 reference axes.
6. **Knee-pitch joint support/module (J3)** — supports the tibia pivot and transfers loads through the joint structure.
7. **Tibia link** — structural member between the J3 reference axis and the foot/contact reference.
8. **Foot/contact assembly** — transfers ground reaction into the leg and defines the contact reference geometry.
9. **Bearings, shafts, brackets, fasteners, retention and hard-stop features** — detailed only after loads, actuator package, serviceability, and safety hazards are reviewed.
10. **Cable/signal/power routing provisions** — clear of joint motion, pinch zones, impact exposure, and service interfaces; electrical topology remains outside this mechanical release.

The serial J1-J2-J3 chain is the current working kinematic reference only. The physical implementation of each joint may require multiple components (shaft, bearing pair, housing, actuator mount, output hub, fasteners, stops and guards). An actuator output shaft is not presumed to be the structural bearing or sole load path.

The function of the distal junction visible in the conceptual material adjacent to the foot is **unresolved**. It is not classified as an ankle, passive joint, spring, bearing, or additional degree of freedom without source geometry or explicit design evidence.

### 3.4 Level 1 — Payload/accessory and protection provisions (HR-MEC-ASM-300 / 400)

These are reserved interface domains, not approved hardware:
- payload mounting datum, retention, and load transfer;
- accessory mounting and cable routing;
- guards or covers for pinch, shear, crush, entanglement, impact, and hot-surface hazards;
- access for inspection, fastener service, actuator replacement, and maintenance;
- transport and handling provisions if required by the lifecycle review.

No payload capacity, accessory mass, mounting pattern, guard geometry, or protection rating is established.

## 4. Mechanical interface architecture

The following interfaces must be specified and controlled before detailed CAD release.

| Interface ID | Boundary | Required definition | Current status |
|---|---|---|---|
| MEC-IF-001 | Central body ↔ each leg module | Datum, mounting transform, fastener pattern, load cases, tolerances, access, retention | TBD |
| MEC-IF-002 | Yaw support ↔ coxa/offset | Axis, origin, bearing/support arrangement, torque path, travel, stops | Candidate concept only |
| MEC-IF-003 | Coxa/offset ↔ hip-pitch support | Axis relationship, offset, structural connection, tolerances | TBD |
| MEC-IF-004 | Hip-pitch support ↔ femur | Pivot axis, bearing/shaft support, link attachment, retention | Candidate concept only |
| MEC-IF-005 | Femur ↔ knee-pitch support | Pivot axis, link endpoint, bearing/shaft support, retention | Candidate concept only |
| MEC-IF-006 | Knee-pitch support ↔ tibia | Pivot axis, link attachment, travel, stops, retention | Candidate concept only |
| MEC-IF-007 | Tibia ↔ foot/contact assembly | Contact reference, attachment, compliance decision, impact/load path | TBD |
| MEC-IF-008 | Body ↔ payload/accessory | Datum, retention, load envelope, center-of-mass implications | Unreleased |
| MEC-IF-009 | Mechanical structure ↔ cable/loom | Routing envelope, bend/motion allowance, retention, protection | TBD |
| MEC-IF-010 | Replaceable module ↔ service process | Removal direction, tool access, inspection and reassembly control | TBD |

Each future Interface Control Document (ICD) must specify producer/consumer or mating parts, geometry and datums, coordinate frames, units, tolerances, fasteners and retention, load cases, motion envelope, materials/finish where relevant, assembly sequence, inspection method, failure modes, and verification evidence.

These identifiers are placeholders for future controlled interfaces. They are not released drawings, hole patterns, pinouts, or physical connection definitions.

## 5. Load-path and functional responsibility rules

The mechanical design shall explicitly trace, for each leg:
- ground contact force and moment from foot through tibia, knee support, femur, hip support, offset/yaw support, and body attachment;
- actuator torque transfer separately from structural radial/axial and bending load support;
- impact and transient load paths, including hard-stop and collision cases;
- retention against loosening, pull-out, shaft migration, and unintended separation;
- cable and sensor routing under the full joint travel and service envelope.

Do not assume the servo/motor gearbox output alone carries link bending or foot-impact loads. Bearing and shaft arrangements must be selected from calculated loads and verified supplier limits.

The body structure must be checked for combined loads from all six attachment stations, payload, internal equipment, handling, and foreseeable test/maintenance conditions. Load cases and acceptance criteria are not assigned in this document.

## 6. CAD decomposition and naming convention

The future parametric CAD assembly should preserve a clear hierarchy matching the decomposition:

```text
HEXAPOD_ROBOTICS_MASTER
├── HR-MEC-ASM-100_CENTRAL_BODY
├── HR-MEC-ASM-200-FL_LEG
├── HR-MEC-ASM-200-FR_LEG
├── HR-MEC-ASM-200-ML_LEG
├── HR-MEC-ASM-200-MR_LEG
├── HR-MEC-ASM-200-RL_LEG
├── HR-MEC-ASM-200-RR_LEG
├── HR-MEC-ASM-300_PAYLOAD_INTERFACE [reserved]
└── HR-MEC-ASM-400_GUARDS_SERVICE [reserved]
```

Each leg subassembly should contain named functional components corresponding to the approved topology. Candidate A/B/C configurations must remain distinguishable; do not force all topologies into one ambiguous assembly.

Every CAD component shall eventually carry:
- stable component/assembly ID and revision;
- source/provenance and status;
- coordinate frame and mating references;
- parameter names, units, and evidence class;
- material and manufacturing status (TBD until selected);
- mass-property provenance (measured, supplier-reported, CAD-derived, or estimated);
- drawing/BOM link and change history.

Recommended parameter evidence states:
- **DRAFT:** proposed variable or value, not source-confirmed;
- **EXTRACTED:** read from an identified source artifact with extraction method and uncertainty;
- **RECONCILED:** compared against independent views/sections or another source and discrepancies recorded;
- **RELEASED:** reviewed and approved for downstream design use;
- **REJECTED / SUPERSEDED:** retained in history but excluded from active design.

Only RELEASED parameters may be used as authoritative inputs for component sizing, procurement, manufacturing drawings, or physical test limits. EXTRACTED values may support controlled analysis only when their uncertainty and limitations are explicit.

## 7. Geometry and source reconciliation requirements

The existing HR-ME-001, HR-AS-002, HR-KN-003 raster drawings and HR-3D-001 conceptual model are source artifacts to be inspected and reconciled; they are not presumed dimensionally authoritative or parametric.

For every extracted geometric item, record:
- source artifact ID, revision, file identity, and view/feature reference;
- quantity and unit;
- extraction method (native CAD parameter, dimension annotation, calibrated image measurement, or visual estimate);
- uncertainty and limitations;
- matching views or independent corroboration;
- conflicts with other drawings, the kinematic model, or assembly depiction;
- reviewer and disposition.

Image pixels or visual proportions must not be silently converted into exact dimensions. If a drawing lacks scale or a dimension, mark the value UNKNOWN/TBD. Do not use visual estimates as released dimensions.

The first geometry reconciliation set should cover:
1. body datum and candidate body envelope;
2. six leg station locations and mounting orientations;
3. yaw, hip-pitch, and knee-pitch axis locations and directions;
4. coxa/offset, femur, tibia, and foot reference distances;
5. actuator/bracket/bearing envelopes, if actually represented;
6. distal foot-adjacent junction function;
7. link/body/neighbor-leg clearances and possible interference;
8. mass-property sources, if any.

The geometry must be reconciled against the Candidate C working kinematic chain and the alternatives A/B where source material conflicts. A drawing/model mismatch is an open issue, not permission to choose whichever value appears convenient.

## 8. Required engineering analyses after geometry release

The decomposition enables, but does not itself perform, these analyses:
- single-leg and six-leg kinematic workspace and joint-limit feasibility;
- link/body/actuator/cable collision and swept-volume clearance;
- static, transient, and dynamic load cases and structural stress/deflection;
- bearing, shaft, fastener, bracket, and joint-support sizing;
- actuator torque, speed, thermal, duty-cycle, and transmission sizing;
- body and full-robot mass, center of mass, and inertia;
- contact-force, friction, and support feasibility on declared terrain cases;
- tolerance stack-up, assembly access, serviceability, and manufacturing feasibility.

The relevant inputs and acceptance criteria must be defined before results can be accepted. No calculation or simulation result is claimed by this document.

## 9. Traceability

| Source requirement / obligation | Decomposition response |
|---|---|
| SYS-REQ-006 | Six identified body-to-leg attachment stations and controlled mounting interfaces |
| SYS-REQ-007 | Controlled joints, links, feet, fasteners, travel, collision and service definition per leg |
| SYS-REQ-008 | Load cases, allowable loads, structural margins and failure assumptions required before operation |
| SYS-REQ-009 | Pinch, shear, crush, entanglement and hot-surface hazard review and design controls |
| SYS-REQ-010 | Payload/accessory attachment and retention interface, without an assumed rating |
| SYS-REQ-011 | Geometry and mass-property data required by kinematics, collision, stability and actuator sizing |
| TERR-F-001–006 | Six-leg support geometry, non-coplanar contact accommodation, foothold feasibility and contact-force assessment |
| SAF-REQ-* | Mechanical contribution to motion hazards, retention, collision, support, maintenance and fault response; detailed allocation remains pending |

This is traceability of design intent, not proof that any requirement is satisfied.

## 10. Open decisions and blocking inputs

The following remain unresolved and must not be silently filled:
- source files and native format/location for HR-3D-001 and any editable CAD;
- authoritative body datum, dimensions, mounting coordinates and tolerances;
- final joint topology and confirmation of the physical distal junction function;
- joint axis locations, zero references, limits, stops and calibration method;
- coxa/offset construction and link centerline definitions;
- foot/contact geometry and any passive compliance;
- actuator, transmission, bearing, shaft and bracket packages;
- materials, fabrication processes, wall/section dimensions, fasteners and finishes;
- load cases, allowable stresses/deflections, safety factors and acceptance criteria;
- payload/accessory requirements and mass properties;
- cable routing, guards, service access and assembly sequence;
- manufacturing capability, inspection resources, cost and supplier evidence.

These are Phase 1 engineering inputs. Their absence prevents a released mechanical definition, but does not prevent this decomposition from serving as a structured work breakdown.

## 11. Review and acceptance checklist

Before this document can be approved as a controlled architecture baseline:
- verify the decomposition against the owner's source drawings/model;
- confirm whether the proposed assembly hierarchy matches the intended physical concept;
- resolve or explicitly retain the distal junction as unknown;
- reconcile Candidate C working-reference assumptions with the actual source geometry;
- review every mechanical interface and identify missing boundaries;
- confirm load-path coverage and safety-hazard cross-references;
- assign owners and evidence requirements to all blocking inputs;
- ensure no dimension, material, component, or rating has been inferred from appearance;
- record reviewer, decision, date, and exact repository revision.

## 12. Current conclusion and evidence status

HR-MEC-002 establishes a proposed mechanical work breakdown and interface architecture for the central body, six leg modules, foot/contact assemblies, payload/accessory provisions, and mechanical protection/service provisions.

**Status:** PROPOSED / NOT APPROVED.  
**Implemented CAD:** NOT EVIDENCED.  
**Geometry extracted and reconciled:** NOT RUN / SOURCE FILES NOT INSPECTED IN THIS STEP.  
**Calculations or simulations performed by this document:** NONE.  
**Physical parts, prototype, assembly, and tests:** NOT CLAIMED.  
**Fabrication, procurement, energization, or operation authorization:** NONE.

Phase 1 remains IN PROGRESS. This document does not freeze Candidate C, approve the 18-DOF architecture, release dimensions or interfaces, or authorize fabrication.

## 13. Related documents

- [Phase 1 overview](phase-1-overview.md)
- [Mechanical Reference Architecture — 18-DOF Hexapod](mechanical-reference-architecture.md)
- [Candidate C — Parametric Geometry Design Space](geometry-design-space.md)
- [Irregular-Terrain Mission Requirements](irregular-terrain-requirements.md)
- [Preliminary Stability and Locomotion Analysis](stability-preliminary-analysis.md)
- [HR-SYS-003 — System Requirements and Interface Definition](../system/HR-SYS-003-system-requirements-and-interface-definition.md)
- [Safety Engineering Documents](../safety/README.md)
- [Project Plan](../project-plan.md)
