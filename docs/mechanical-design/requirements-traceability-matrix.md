# Phase 1 — Requirements Traceability and Verification Matrix

## Status and intent

**Status: working traceability baseline; pending project-owner review.** This matrix connects the proposed uneven-terrain mission requirements to the evidence needed to evaluate the mechanical architecture. It does not approve the requirements, assign numeric performance limits, or claim that a verification activity has passed.

The current working reference is Candidate C (yaw-pitch-pitch, 18 actuated DOF) by project-owner direction. Candidate A and B remain comparison alternatives. No geometry, actuator, material, payload, speed, terrain limit, or operating duration is released.

## Status vocabulary

- **TBD** — a required value or decision has not been supplied.
- **Planned** — a verification method or artifact is defined, but evidence has not been produced.
- **Software-screened** — code or mathematical fixtures have been tested; this is not physical or CAD verification.
- **Pending review** — evidence exists but has not received the required engineering approval.
- **Accepted** — may be used only after a revision-specific result and reviewer approval are recorded.

Do not promote a row to Accepted based only on unit tests, synthetic fixtures, a plan, or a successful IK solution.

## Mission-envelope inputs

| Input | Current status | Required evidence before numeric acceptance |
|---|---|---|
| Terrain class and intended surfaces | Proposed: uneven ground; no wall/ceiling climbing | Owner-approved operational description and exclusions |
| Maximum step/obstacle height | TBD; U1/U2/S1/S2 are provisional dimensionless screening points only | Dimensioned requirement with obstacle depth, edge and landing geometry |
| Gap width / unsupported span | TBD | Mission requirement and test geometry |
| Longitudinal slope and cross-slope | TBD | Angles, surface conditions and test method |
| Ground friction range | TBD | Surface/material definition and sourced or measured friction range |
| Payload mass and location | TBD | Payload envelope and mounting datum |
| Walking speed / stride rate | TBD | Required speed range and measurement method |
| Operating duration | TBD | Mission duty cycle and battery/runtime requirement |
| Body clearance / overall envelope | TBD | Packaging, obstacle and ground-clearance requirements |
| Environmental conditions | TBD | Temperature, moisture, dust and ingress assumptions as applicable |

The proposed ratios in [Irregular-Terrain Mission Requirements](irregular-terrain-requirements.md) are screening cases, not accepted capability limits. They must not be converted into millimetres until the reference geometry is approved.

## Requirements-to-evidence matrix

| Requirement ID | Requirement intent | Phase 1 evidence required | Planned verification | Current evidence state |
|---|---|---|---|---|
| TERR-F-001 | Establish valid six-leg support configurations over the approved terrain envelope | Approved terrain envelope, six-leg geometry, support-state definitions | Common scenario evaluation for A/B/C; later whole-body contact analysis | TBD / planned |
| TERR-F-002 | Permit feet to contact different elevations | Foot-contact datum, joint ranges, body-pose and reachability limits | Unequal-height target set; later contact simulation and physical tests | Software screening only; no released geometry |
| TERR-F-003 | Adjust footholds and body posture | Declared body motion, foot-placement directions and posture envelope | Six-leg reachability and body-pose feasibility across common scenarios | Software screening only; contact constraints not enforced |
| TERR-F-004 | Check footholds and trajectories against limits, collision and loads | Joint hard-stops/operating ranges, component envelopes, collision policy, load cases | Joint-limit and collision screening; CAD interference; force/torque analysis | Partial approximate software screens; no CAD/load acceptance |
| TERR-F-005 | Distinguish stance, swing, touchdown and loss of contact | Contact-state concept and sensor/estimation trade study | Later controller and contact-sensing fault-injection tests | Planned; no sensing architecture selected |
| TERR-F-006 | Evaluate support and contact-force feasibility through transitions | Mass/CoM, foot locations, terrain normals, friction and support sequence | Constrained contact-force analysis; later simulation over gait transitions | Not evaluated; inputs TBD |
| TERR-F-007 | Respond safely to unreachable footholds or missed contact | Fault-response requirements and safe-state definition | Unreachable-target and missed-contact fault-injection tests | IK rejects unreachable targets in software; system recovery not implemented |
| TERR-F-008 | Evaluate perception and proprioceptive/contact sensing options | Sensor trade study including mass, power, interfaces and operational limits | Comparative architecture review and later sensor tests | Planned; no sensor selected |

## Mechanical design input traceability

The released design-parameter validator provides a data gate, not the source values. Each populated parameter must link to a specific controlled source.

| Parameter group | Required source | Current status |
|---|---|---|
| Body envelope and body frame | Dimensioned CAD/drawing or reviewed engineering decision | Not supplied / not released |
| Six leg-root attachment datums and azimuths | Assembly datums with named coordinate frames | Not supplied / not released |
| Coxa, femur and tibia effective lengths | Pivot-to-pivot CAD dimensions or controlled measurement | Not supplied / not released |
| Yaw, hip and knee hard-stops | Mechanism design and component limits | Not supplied / not released |
| Software operating limits | Reviewed margin from hard-stops, wiring and collision limits | Not supplied / not released |
| Foot/contact offset and geometry | Foot CAD datum and intended contact surface | Not supplied / not released |
| Actuator/transmission envelope and ratings | Exact part/revision datasheet plus supplier clarification or test | Not selected |
| Mass properties and centre of gravity | CAD mass properties with material assignments, verified against measurements later | Not available |
| Clearances and tolerances | Drawing, tolerance stack or documented engineering requirement | Not specified |
| Materials and structural allowables | Controlled material specification and manufacturing process | Not selected |

The template at [design-parameters.template.json](../../config/mechanical-design/design-parameters.template.json) remains intentionally draft and null-valued. Do not populate it with illustrative values for analysis or mark it released without source and review evidence.

## Verification sequence and exit criteria

1. **Mission definition:** resolve terrain, payload, speed, runtime, environmental and body-envelope requirements. Any unagreed numeric limit remains TBD.
2. **Architecture comparison:** evaluate A/B/C against the same approved target set and constraints. Candidate C remains a working reference, not a frozen decision.
3. **Parametric geometry proposal:** populate the six-leg register only from controlled CAD, drawings, measurements, or explicit reviewed decisions.
4. **Kinematic reconciliation:** reconcile all 18 joint origins and signed axes against the analytical model; record explicit tolerances and source datums.
5. **Geometric interference:** evaluate actual component envelopes, pair-specific interfaces/exclusions, clearances and relevant motion paths. Capsule/AABB screens remain approximate.
6. **Loads and actuation:** solve representative contact-force cases, calculate joint efforts and speed, and compare against verified continuous/peak actuator limits with documented margins.
7. **Mass, power and cost:** close the mass/CoM, current/power/runtime and dated BOM/cost estimates with uncertainty.
8. **Review and release:** record unresolved risks, sensitivity, reviewer and exact revision. Only then may the project owner approve a dimensional baseline or Phase 1 gate.

A row is not accepted merely because its software test passes. Acceptance requires evidence appropriate to the claim: analytical reference, controlled CAD, supplier specification, measurement, simulation, or physical test.

## Current software evidence boundary

The current repository contains mathematical FK/IK, sampled six-leg reachability and trajectory checks, sampled capsule/AABB collision screens, CAD metadata/frame utilities, joint-axis reconciliation, and a released-parameter data validator. The latest reported Colab run passed 127 automated tests at commit `02c21be80cfe3eb8a84618a7f0d82d7bc8556d8e`.

That result establishes software regression status for the tested revision and fixtures only. It does not establish:
- real CAD import, component coverage, interference-free motion or manufacturing clearance;
- physical dimensions, materials, structural strength or tolerance compliance;
- contact-force/friction feasibility, static or dynamic stability;
- actuator torque, speed, current, thermal capability or service life;
- total mass, centre of gravity, battery capacity, runtime or cost;
- simulation, firmware, gait execution or prototype performance.

## Review record

| Field | Value |
|---|---|
| Matrix revision | 0.1 |
| Status | Working baseline — pending owner review |
| Source branch | `feat/phase-1-mechanical-engineering` |
| Source commit | `02c21be80cfe3eb8a84618a7f0d82d7bc8556d8e` |
| Review owner | TBD |
| Review date | TBD |
| Unresolved decisions | Mission envelope, geometry, actuators, loads, mass/CoM, power, cost and manufacturing constraints |

Phase 1 remains in progress. No fabrication, simulation, or physical-validation approval is implied by this matrix.
