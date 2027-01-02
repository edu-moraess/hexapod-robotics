# HR-SYS-003 — System Requirements and Interface Definition

**Revision:** 0.1-draft  
**Date:** 2027-01-02  
**Status:** Proposed system requirements and logical interface baseline. Requirements are not approved, allocated to selected hardware, implemented, verified, or released.

## 1. Purpose

Translate the current mission, ODD, mechanical/locomotion concepts, navigation architecture, and safety obligations into a traceable system-level requirements baseline and a set of logical interface contracts.

This document establishes **what the system must provide and what information must cross subsystem boundaries**. It does not select a leg topology, actuator, motor driver, controller board, battery, sensor, communication bus, connector, material, dimension, or software framework.

It is not a released engineering specification, manufacturing drawing, electrical schematic, wiring plan, or authorization to procure, fabricate, energize, test, or operate hardware.

## 2. System definition and boundary

The candidate system is a six-legged terrestrial mobile robot and its supporting elements. The system boundary includes:

1. **Mechanical platform:** central body, six leg assemblies, joints, links, feet, fasteners, guards, mounting provisions, and payload interfaces.
2. **Actuation and power:** actuators, transmissions, drivers, energy storage/source, distribution, protection, wiring, thermal paths, and energy isolation.
3. **Embedded control:** low-level execution, actuator interface, feedback acquisition, timing, watchdogs, configuration, and fault reporting.
4. **Motion and mathematical software:** coordinate frames, forward/inverse kinematics, joint constraints, gait, foothold, body motion, and collision checks.
5. **State estimation and perception:** inertial/proprioceptive/contact inputs and any future exteroceptive sensing, mapping, uncertainty, and health.
6. **Navigation and mission:** goals, route planning, local motion requests, mission state, and supervision.
7. **Safety supervision:** authorization, hard constraints, inhibit/stop authority, fault handling, and recovery coordination.
8. **Operator interface:** command input, status, warnings, mission context, and intervention.
9. **External support:** charging, configuration/maintenance tools, test fixtures, communications, and recovery equipment.

The exact physical boundary, power topology, compute partition, and safety-channel independence remain TBD. External equipment is not presumed safe merely because it is outside the robot.

## 3. Requirement conventions and status

The word **shall** expresses a proposed requirement for future review. It does not imply current implementation.

Each requirement has a stable ID, rationale, initial allocation, verification intent, and dependency. The allocation names a responsible engineering domain, not a selected component or finalized architecture.

| Status | Meaning |
|---|---|
| PROPOSED | Draft requirement; awaits review and approval |
| APPROVED | Accepted baseline with owner, rationale, and acceptance criteria |
| ALLOCATED | Assigned to controlled subsystem/interface specifications |
| IMPLEMENTED | Present in an identified design or software revision |
| VERIFIED | Acceptance criteria passed for an identified configuration |
| RELEASED | Included in an approved configuration/release baseline |
| DEFERRED | Explicitly postponed with owner and reopening conditions |
| SUPERSEDED | Replaced with traceability preserved |

All HR-SYS-003 requirements in this revision are **PROPOSED**. None is approved, allocated to selected hardware, implemented, verified, or released.

## 4. System-level requirements

### 4.1 Mission, configuration, and operating domain

| ID | Proposed requirement | Initial allocation | Verification intent |
|---|---|---|---|
| SYS-REQ-001 | The system shall be configurable for six-legged ground locomotion within an explicitly defined and configuration-controlled operating domain. | System / mechanical / controls | Configuration inspection and system-level traceability review |
| SYS-REQ-002 | The system shall not claim or authorize a task, terrain class, environment, payload, or operating mode that is outside the approved ODD and operating envelope. | System / safety / mission | Requirements trace and boundary-condition tests |
| SYS-REQ-003 | Every motion-capable configuration shall identify its mechanical, electrical, firmware, software, calibration, payload, and parameter revisions. | Configuration management | Missing, invalid, and mismatched configuration tests |
| SYS-REQ-004 | The system shall expose unresolved, invalid, stale, or incompatible configuration inputs as explicit faults or unavailable states rather than silently substituting assumed values. | Configuration / embedded / safety | Fault-injection and configuration-integrity tests |
| SYS-REQ-005 | The system shall preserve the distinction between candidate, analyzed, simulated, verified, approved, and released capability claims. | System / verification / configuration | Evidence and release-record audit |

### 4.2 Mechanical platform and leg assemblies

| ID | Proposed requirement | Initial allocation | Verification intent |
|---|---|---|---|
| SYS-REQ-006 | The mechanical platform shall provide six identifiable leg-assembly attachment locations whose position, orientation, load path, and datum references are defined in the released mechanical interface specification. | Mechanical design | Drawing/CAD inspection and dimensional verification |
| SYS-REQ-007 | Each leg assembly shall have a controlled definition of its joints, links, feet, fasteners, travel limits, collision envelope, and service interfaces before kinematic or load limits are released. | Mechanical / kinematics | Released CAD/drawing and interface inspection |
| SYS-REQ-008 | The body, leg assemblies, feet, fasteners, and payload attachments shall have documented load cases, allowable loads, structural margins, and failure assumptions before physical operation is authorized. | Mechanical / structural | Analysis, inspection, and configuration-specific tests |
| SYS-REQ-009 | The mechanical design shall define accessible pinch, shear, crush, entanglement, and hot-surface hazards and identify the design controls or restrictions assigned to each. | Mechanical / safety | Design hazard review and inspection |
| SYS-REQ-010 | The system shall provide controlled attachment and retention interfaces for any approved payload or accessory; unqualified attachments shall not be treated as permitted payloads. | Mechanical / system | Interface inspection and approved-load verification |
| SYS-REQ-011 | The mechanical definition shall provide sufficient geometry and mass-property data to support forward/inverse kinematics, collision checking, stability analysis, actuator sizing, and ODD evaluation. | Mechanical / analysis | Model completeness and independent consistency review |

No dimensions, materials, joint count, joint topology, leg-link lengths, foot shape, fastener specification, structural rating, or payload capacity are established by these requirements.

### 4.3 Actuation, power, and energy

| ID | Proposed requirement | Initial allocation | Verification intent |
|---|---|---|---|
| SYS-REQ-012 | Each motion-producing joint shall have a defined command, feedback, limit, fault, and energy interface before actuator integration. | Actuation / embedded | Interface contract tests and component inspection |
| SYS-REQ-013 | Actuator selection and sizing shall be supported by configuration-specific load, speed, duty, thermal, transmission, backdrive/holding, and environmental analyses. | Mechanical / electrical / controls | Calculation review and component/bench evidence |
| SYS-REQ-014 | The power architecture shall define source, storage, distribution, protection, isolation, grounding/reference, connectorization, and charging boundaries. | Electrical / safety | Schematic review, protection analysis, and inspection |
| SYS-REQ-015 | The system shall monitor or otherwise establish the validity of electrical and thermal conditions required to enforce the released operating envelope. | Electrical / embedded / safety | Measurement-path and fault-injection tests |
| SYS-REQ-016 | The design shall define fault-specific energy and actuator responses, including their consequences for support, falling, residual motion, stored energy, and operator access. | Electrical / mechanical / safety | Hazard analysis, fault analysis, and controlled tests |
| SYS-REQ-017 | The system shall prevent motion authorization when required power, actuator, or thermal health information is invalid, stale, or outside approved limits. | Embedded / safety | Fault injection and limit-boundary tests |

No battery chemistry, voltage, current, capacity, actuator model, driver, servo, bus, fuse, breaker, or emergency-stop circuit is selected.

### 4.4 Embedded control and motion computation

| ID | Proposed requirement | Initial allocation | Verification intent |
|---|---|---|---|
| SYS-REQ-018 | The embedded control boundary shall accept only versioned, timestamped, configuration-compatible commands with explicit units, frames, mode, sequence, and validity. | Embedded / interface | Serialization, timing, and invalid-command tests |
| SYS-REQ-019 | The control system shall enforce released joint, actuator, mechanical, collision, and operational constraints at the closest practical execution boundary. | Embedded / controls / safety | Boundary tests and independent enforcement review |
| SYS-REQ-020 | The motion computation shall reject unreachable, non-finite, inconsistent-frame, or otherwise invalid kinematic targets with a traceable reason. | Mathematical core / controls | Unit, property, and boundary tests |
| SYS-REQ-021 | The system shall distinguish requested motion, accepted motion, commanded actuator references, and measured physical feedback. | Embedded / controls / telemetry | Interface and state-transition tests |
| SYS-REQ-022 | The system shall detect and report control execution faults, missed deadlines, watchdog events, and loss of required feedback. | Embedded / safety | Timing analysis and fault injection |
| SYS-REQ-023 | The system shall not resume motion automatically after reset, reboot, communication restoration, or a latched critical fault without the defined authorization and re-arm sequence. | Embedded / safety / operator interface | Reset, reconnect, and recovery tests |

### 4.5 State estimation, perception, and navigation

| ID | Proposed requirement | Initial allocation | Verification intent |
|---|---|---|---|
| SYS-REQ-024 | State-estimation outputs shall identify coordinate frame, timestamp, uncertainty, validity, health, and contributing source provenance. | Estimation / embedded | Interface and synthetic-source tests |
| SYS-REQ-025 | Contact estimation shall distinguish commanded stance from confirmed contact and shall represent uncertainty, slip, and invalid contact evidence. | Locomotion / sensing / estimation | Contact-state and fault-injection tests |
| SYS-REQ-026 | Environment representations shall distinguish occupied, observed-free, and unknown regions and carry frame, timestamp, coverage, and uncertainty metadata. | Perception / mapping | Synthetic map, occlusion, and stale-data tests |
| SYS-REQ-027 | Robot-specific traversability shall depend on the released robot geometry and capability configuration, valid state estimation, terrain evidence, and the applicable ODD. | Perception / navigation / configuration | Configuration mismatch and missing-input tests |
| SYS-REQ-028 | Navigation shall issue bounded motion intent through the locomotion interface and shall not bypass safety supervision or issue direct actuator commands. | Navigation / locomotion / safety | Architecture and interface tests |
| SYS-REQ-029 | The system shall enter a defined degraded, blocked, hold, or inhibit response when required localization, perception, contact, or map validity is lost. | Estimation / navigation / safety | Fault-injection and transition tests |

No sensor modality, sensor model, localization algorithm, map representation, planner algorithm, or autonomy level is selected by these requirements.

### 4.6 Safety, operator interaction, and lifecycle

| ID | Proposed requirement | Initial allocation | Verification intent |
|---|---|---|---|
| SYS-REQ-030 | Motion authorization shall be controlled by the safety supervisor and shall not be granted solely by mission, navigation, gait, or operator motion requests. | Safety / embedded | Authority and state-machine tests |
| SYS-REQ-031 | The operator interface shall clearly communicate system state, motion authorization, active restrictions, degraded conditions, faults, and required intervention. | HMI / safety | Human-factors inspection and state-indication tests |
| SYS-REQ-032 | The system shall provide a defined means to request controlled stopping and a separately assessed emergency intervention path appropriate to the selected hardware. | Safety / electrical / mechanical / HMI | Design inspection and configuration-specific tests |
| SYS-REQ-033 | Setup, inspection, maintenance, charging, transport, and recovery shall have defined system states and energy/motion restrictions. | System / safety / electrical / mechanical | Lifecycle hazard review and procedure verification |
| SYS-REQ-034 | The system shall record safety-relevant commands, state transitions, faults, configuration identity, and operator interventions with traceable time and sequence information. | Embedded / logging / safety | Log integrity and event reconstruction tests |
| SYS-REQ-035 | The system shall support a configuration-specific verification process that links requirements, design allocation, test methods, acceptance criteria, results, anomalies, and approvals. | Systems engineering / verification | Traceability audit and evidence review |

All SYS-REQ requirements are proposed and require allocation/acceptance criteria before verification. HR-SAF-001–006 remain the governing safety-document set; this document does not replace or duplicate their detailed safety requirements.

## 5. Logical subsystem architecture

The following decomposition is a logical reference. It does not imply separate processors, circuit boards, processes, repositories, or selected vendors.

| Logical subsystem | Responsibility | Inputs | Outputs |
|---|---|---|---|
| Mechanical platform | Structure, joints, links, feet, mounts, guards | Loads, geometry, configuration | Mechanical datums, geometry, mass properties, limits |
| Actuation and power | Convert energy and references into joint motion; monitor power/thermal state | Actuator references, enable/inhibit, energy | Joint feedback, health, electrical/thermal status, faults |
| Embedded control | Deterministic command/feedback handling and low-level execution | Motion references, feedback, configuration, safety decisions | Actuator commands, state, timing and fault events |
| Kinematics and motion | Transform body/foot targets into feasible joint references | Geometry, transforms, targets, joint state | FK/IK results, bounded joint references, feasibility |
| Locomotion | Gait, support state, foothold, body/leg motion | Motion intent, state, contact, terrain, constraints | Local motion plan, contact/support state, feasibility |
| State estimation | Estimate pose, velocity, orientation and uncertainty | IMU/proprioception/contact and future aiding | Timestamped estimated state and health |
| Perception and mapping | Build environment/terrain representation | Sensor observations, calibration, estimated state | Map/terrain data with uncertainty and provenance |
| Navigation and mission | Goal, route, local planning and progress | Goal, map, estimated state, ODD | Bounded motion intent, mission state |
| Safety supervisor | Authorize, constrain, inhibit, handle faults | Health, state, commands, limits, operator intervention | Motion permission, restrictions, stop/inhibit decisions |
| Operator interface | Human command, awareness and intervention | System state, alerts, mission and safety status | Authorized requests, acknowledgement, intervention |
| Configuration/evidence | Identify configuration and preserve provenance | Released design/software/calibration/evidence records | Configuration manifest and traceable evidence references |

## 6. Logical interface catalogue

Interfaces below are contracts to be detailed in future Interface Control Documents (ICDs). Their names are descriptive placeholders, not implemented API types or final wire formats.

### 6.1 Mechanical interfaces

| Interface ID | Boundary | Required definition | Current status |
|---|---|---|---|
| IF-MEC-001 | Central body ↔ each leg assembly | Mounting datum, coordinate frame, orientation, fastener pattern, load path, allowable loads, service access | TBD |
| IF-MEC-002 | Joint ↔ adjacent link | Joint axis, origin, travel, mechanical stops, bearing/support, retention, backlash/compliance | TBD |
| IF-MEC-003 | Distal link ↔ foot assembly | Mounting datum, contact geometry, load transfer, replaceability, sensor provisions if selected | TBD |
| IF-MEC-004 | Body ↔ payload/accessory | Datum, attachment/retention, allowable mass properties, electrical/data provisions if selected | TBD |
| IF-MEC-005 | Robot ↔ test/handling/recovery fixture | Support/attachment points, load cases, access and isolation provisions | TBD |

A drawing must identify units, datums, coordinate frames, revision, tolerances, material/process where applicable, and inspection method. A conceptual render or AI-generated raster drawing is not sufficient by itself to release a mechanical interface.

The function and degree of freedom of the previously identified distal foot-adjacent junction remain undefined; IF-MEC-003 must not assign it a joint or DOF without engineering evidence.

### 6.2 Electrical and actuation interfaces

| Interface ID | Boundary | Required definition | Current status |
|---|---|---|---|
| IF-ELC-001 | Energy source ↔ distribution/protection | Voltage/current ranges, transient behavior, protection, isolation, grounding/reference, connectors, fault states | TBD |
| IF-ELC-002 | Distribution ↔ actuator/compute/sensor loads | Load budget, branch protection, sequencing, wiring, connector keying, thermal limits | TBD |
| IF-ACT-001 | Controller ↔ actuator driver | Command semantics, units, scaling, update/timeout behavior, enable/inhibit, fault response | TBD |
| IF-ACT-002 | Actuator/driver ↔ controller | Position/speed/current/temperature or selected feedback, timestamps, validity, fault codes | TBD |
| IF-SAF-001 | Emergency intervention ↔ energy/motion path | Physical/logical separation, priority, latching, reset, energy consequences, support implications | TBD |
| IF-CHG-001 | Charging equipment ↔ robot energy system | Compatibility, interlock, isolation, state indication, fault and thermal behavior | TBD |

No pinout, voltage, current, PWM frequency, protocol, connector, conductor gauge, or protection rating is specified.

### 6.3 Software and data interfaces

| Interface ID | Producer → consumer | Contract content | Current status |
|---|---|---|---|
| IF-DAT-001 | Configuration service → all consumers | Configuration ID, schema/version, hardware/software/calibration identities, parameter revision, validity | Conceptual; schema TBD |
| IF-MOT-001 | Navigation/mission → locomotion | Motion intent, frame, units, mode, bounds, timestamp/expiry, sequence, constraints | Conceptual; schema TBD |
| IF-MOT-002 | Locomotion → kinematics/control | Body/foot targets or bounded joint references, frame, units, limits, validity, feasibility | Conceptual; schema TBD |
| IF-STA-001 | Estimation → locomotion/navigation/safety | Pose, orientation, velocity, covariance/uncertainty, frame, timestamp, health, provenance | Conceptual; schema TBD |
| IF-CON-001 | Contact/locomotion → estimation/safety | Per-leg contact state, confidence/validity, slip indication, timestamp, source | Conceptual; schema TBD |
| IF-MAP-001 | Perception/mapping → navigation/locomotion | Occupancy/elevation/terrain layers, unknown state, frame, resolution, time, uncertainty, provenance | Conceptual; schema TBD |
| IF-SAF-002 | Safety supervisor → command/actuation domains | Permission, inhibit/restriction, reason, fault identity, configuration, validity/sequence | Conceptual; schema TBD |
| IF-OBS-001 | Subsystems → diagnostics/operator/logging | State, health, warnings, faults, timestamp, sequence, configuration identity | Conceptual; schema TBD |

### 6.4 Operator and external interfaces

| Interface ID | Boundary | Required definition | Current status |
|---|---|---|---|
| IF-HMI-001 | Operator ↔ mission/control | Command authority, mode, acknowledgement, cancel/stop, status, warning and fault semantics | TBD |
| IF-COM-001 | Robot ↔ external supervisory station | Authentication, command freshness, sequence, latency, loss behavior, telemetry, recovery | TBD |
| IF-MNT-001 | Maintenance/configuration tool ↔ robot | Authorized functions, safe state, version compatibility, audit trail, update rollback | TBD |
| IF-LOG-001 | Robot ↔ evidence/log export | Timebase, event schema, integrity, configuration provenance, retention/export behavior | TBD |

## 7. Interface Control Document (ICD) minimum template

Each interface must have a controlled ICD containing:

1. Interface ID, title, owner, revision, status, and applicable system configuration.
2. Producer, consumer, boundary, direction, and authority.
3. Physical or logical layer and topology; no topology is presumed before selection.
4. Signal/message names, data types, units, coordinate frames, scaling, valid ranges, and enumerations.
5. Timing: update rate, latency, jitter, timeout, freshness, synchronization, and sequence behavior where applicable.
6. Startup, shutdown, initialization, reset, reconnect, and version negotiation.
7. Invalid, missing, stale, contradictory, saturated, and out-of-range behavior.
8. Fault detection, reporting, inhibit/stop interactions, and recovery.
9. Electrical/mechanical constraints and environmental requirements for physical interfaces.
10. Verification method, acceptance criteria, test configuration, raw evidence, and reviewer approval.
11. Traceability to SYS-REQ, SAF-REQ, hazards, ODD parameters, and source engineering documents.
12. Change-impact assessment and backward-compatibility/deprecation policy.

No interface is released until producer and consumer definitions agree and the boundary has been reviewed for failure behavior and verification.

## 8. Data and coordinate conventions

The project’s current working body convention is +X forward, +Y left, +Z up. This is a project convention, not yet a complete released mechanical datum definition.

All future interface contracts shall explicitly declare:
- frame identifier and transform parent/child;
- right-handedness and axis direction;
- SI units and angle convention;
- reference point and sign convention;
- timestamp clock/source and synchronization status;
- sequence/version/configuration identifiers;
- validity, uncertainty, saturation, and fault representation.

No interface may rely on implicit units, implicit frames, undocumented array ordering, or an unversioned parameter layout. Per-leg identity ordering must be explicit; current labels FL, FR, ML, MR, RL, RR are provisional identifiers until reconciled with released mounting datums.

## 9. Authority and safety partition

The logical authority order is:

1. **Safety supervisor:** motion authorization, hard inhibit/restriction, fault latching and approved recovery authority.
2. **Command validation and low-level execution:** reject invalid or incompatible requests and enforce released local limits.
3. **Locomotion and kinematics:** produce feasible bounded motion references within the authorized envelope.
4. **Navigation and mission:** request bounded motion intent; cannot override lower-level constraints.
5. **Operator/remote mission request:** expresses intent but does not bypass authorization or safety constraints.

This is a proposed logical allocation. It does not prove an independent hardware safety channel or a particular safety integrity level. The detailed safety behavior remains governed by HR-SAF-001–006 and must be reconciled with the selected mechanical and electrical design.

## 10. Requirements traceability and verification strategy

The SYS-REQ set must be traced to:
- mission and ODD obligations in HR-SYS-001 and HR-SYS-002;
- mechanical and irregular-terrain requirements;
- locomotion, navigation, estimation, perception, and software architecture documents;
- hazards and proposed safety requirements in HR-SAF-002 and HR-SAF-003;
- fault response in HR-SAF-004;
- verification gates and evidence levels in HR-SAF-005;
- configuration-specific claims and evidence in HR-SAF-006.

Verification methods may include inspection, analysis, software/interface test, simulation, component/bench test, integrated restrained test, and controlled physical validation. The method and evidence level must match the claim. Numerical acceptance criteria must be set before testing and derived from released geometry, selected components, hazard analysis, and approved ODD.

No test has been run for this document. No requirement is verified by its presence here.

## 11. Open engineering inputs and decisions

The following remain open and block detailed allocation/release:

- released mechanical geometry, datums, link dimensions, joint axes, travel, collision envelope, material, tolerances, mass, center of mass, and inertia;
- final leg topology and number/type of physical joints;
- function of the distal foot-adjacent junction;
- actuator, transmission, driver, feedback, and power architecture;
- energy source, protection, charging, wiring, grounding, and emergency intervention hardware;
- controller/compute partition, scheduling, timing, watchdog, and firmware architecture;
- sensor modalities, mounting, calibration, interfaces, and environmental ratings;
- communication topology, operator interface, and supervision mode;
- approved ODD, payload, site, terrain, environmental and human-exposure limits;
- structural/load analysis, acceptance criteria, verification resources, and release authority.

No component-level interface specification can be finalized until its upstream design inputs are controlled.

## 12. Review and baseline acceptance checklist

Before any requirement or interface is approved:
- confirm source, rationale, unique ID, owner, allocation, and verification method;
- remove ambiguity and define measurable acceptance criteria or explicit TBD ownership;
- reconcile requirement dependencies and conflicts;
- identify physical, software, operator, and external-system failure behavior;
- declare frames, units, timing, sequence, configuration, and validity semantics;
- confirm producer/consumer agreement for each interface;
- trace safety and ODD constraints without duplicating or weakening HR-SAF requirements;
- define evidence and change-impact obligations;
- record reviewer, decision, date, and exact repository revision.

Approval of this document alone does not approve any hardware architecture, interface, component purchase, fabrication, energization, testing, or operation.

## 13. Current engineering conclusion

HR-SYS-003 establishes a proposed system-level requirement set and logical interface catalogue. It makes the central body/leg, joint/link, foot, payload, energy, actuator, compute, sensing, navigation, safety, operator, maintenance, and evidence boundaries explicit enough to guide subsequent design work.

All requirements remain PROPOSED. Logical interface names are placeholders, not implemented APIs or released ICDs. No mechanical dimension, physical joint topology, actuator, battery, sensor, bus, connector, pinout, electrical rating, structural capacity, or operating limit is selected or approved. No implementation, test, simulation, or physical validation is claimed.

This document does not authorize procurement, fabrication, energization, actuator motion, bench testing, integrated testing, physical validation, or operation.

## 14. Related documents

- [System Context Documents](README.md)
- [HR-SYS-001 — Intended Use, Operational Concept and Exposure Definition](HR-SYS-001-intended-use-operational-concept-exposure-definition.md)
- [HR-SYS-002 — Operational Design Domain and Operating Envelope](HR-SYS-002-operational-design-domain-operating-envelope.md)
- [Irregular-Terrain Mission Requirements](../mechanical-design/irregular-terrain-requirements.md)
- [Software Architecture](../architecture/software-architecture.md)
- [Locomotion Architecture](../locomotion/README.md)
- [Autonomous Navigation Architecture](../navigation/HR-NAV-001-autonomous-navigation.md)
- [Localization and Sensor Fusion](../navigation/HR-NAV-002-localization-sensor-fusion.md)
- [Perception and Environment Mapping](../navigation/HR-NAV-003-perception-environment-mapping.md)
- [Safety Engineering Documents](../safety/README.md)
- [HR-SAF-003 — Preliminary Safety Requirements and Traceability](../safety/HR-SAF-003-safety-requirements-traceability.md)
- [HR-SAF-006 — Safety Case and Evidence Argument](../safety/HR-SAF-006-safety-case-evidence-argument.md)
