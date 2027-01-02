# HR-SAF-003 — Preliminary Safety Requirements and Traceability

**Revision:** 0.1-draft  
**Date:** 2027-01-02  
**Status:** Proposed system-level safety requirements for review; not allocated to selected hardware/software and not implemented or verified.

## 1. Purpose

Translate the preliminary hazards in HR-SAF-002 and the supervisory architecture in HR-SAF-001 into traceable, reviewable safety requirements. Each requirement identifies the intended hazard coverage, responsible design area, and evidence needed for verification.

This document creates a requirements baseline for subsequent engineering. It does not claim that a control exists, that a hazard has been reduced to an acceptable level, or that the robot is safe to operate.

## 2. Governing rules and interpretation

- The word **shall** expresses a proposed requirement for future design acceptance; it does not mean the requirement is currently implemented.
- Every requirement has a stable ID. IDs should not be reused after deletion; retire or supersede requirements with a recorded rationale.
- Requirements are system-level until allocated to specific mechanical, electrical, firmware, software, interface, or operational components.
- A requirement is not verified by the existence of this document, a design intention, a mock, or an uncorrelated simulation.
- Acceptance criteria must be established before the corresponding verification activity and must be based on released design data, hazard analysis, and intended operating conditions.
- No numerical limits, safety integrity/performance levels, risk-acceptance thresholds, or compliance claims are created here.
- If a required input is unknown, the implementation must not silently treat it as valid or healthy.

## 3. Requirement status model

| Status | Meaning |
|---|---|
| PROPOSED | Requirement drafted; awaits engineering review and allocation. |
| APPROVED | Authorized baseline requirement with rationale and owner. |
| IMPLEMENTED | Design or code contains the requirement; not necessarily verified. |
| VERIFIED | Evidence demonstrates the requirement for a named configuration and conditions. |
| RELEASED | Requirement and verification evidence accepted for the declared configuration. |
| DEFERRED | Explicitly postponed with rationale, owner, and conditions for reopening. |
| SUPERSEDED | Replaced by another requirement with preserved traceability. |

All requirements in this revision are **PROPOSED**. No requirement is approved, implemented, verified, or released by this document.

## 4. Proposed system safety requirements

### 4.1 Authorization, startup, and restart

| ID | Requirement | Hazard trace | Allocation | Verification evidence |
|---|---|---|---|---|
| SAF-REQ-001 | The system shall default to a non-motion-authorized state after power-up, reset, watchdog event, firmware restart, or loss and restoration of communications. | HZ-04, HZ-14, HZ-16 | System / firmware / actuator interface | Power-cycle, reset, watchdog, and reconnect tests showing no motion authorization without explicit re-arm. |
| SAF-REQ-002 | The system shall require an explicit, authorized arming action after startup and after any latched critical fault. | HZ-04, HZ-13, HZ-17 | Safety supervisor / operator interface | State-transition tests and operator procedure review. |
| SAF-REQ-003 | The system shall reject motion requests when the robot configuration, firmware identity, command schema, or required calibration identity is absent, invalid, or incompatible. | HZ-04, HZ-08, HZ-09, HZ-15 | Configuration manager / command arbiter | Inject missing, corrupted, and mismatched identifiers; confirm rejection and traceable reason. |
| SAF-REQ-004 | The system shall prevent navigation, gait, and whole-body controllers from clearing or overriding a safety inhibit. | HZ-04, HZ-14 | Safety supervisor / software architecture | Interface and state-machine tests demonstrating authority separation. |
| SAF-REQ-005 | The system shall expose its current operating/safety state, motion permission, active restrictions, and latched faults to the operator or supervisory interface. | HZ-04, HZ-13, HZ-17 | Safety supervisor / operator interface | Interface inspection and state/fault indication tests. |

### 4.2 Commands, feedback, and execution integrity

| ID | Requirement | Hazard trace | Allocation | Verification evidence |
|---|---|---|---|---|
| SAF-REQ-006 | Every motion command shall carry a schema/version, configuration identity, source identity, sequence identity, timestamp/expiry, coordinate frame, units, operating mode, and requested references. | HZ-04, HZ-08, HZ-14 | Command interface / firmware | Serialization and interface contract tests, including invalid and missing fields. |
| SAF-REQ-007 | The command boundary shall reject malformed, non-finite, stale, expired, duplicate, replayed, out-of-order, dimensionally inconsistent, or incompatible commands. | HZ-04, HZ-08, HZ-14 | Command arbiter / firmware | Deterministic fault-injection tests for each invalid command class. |
| SAF-REQ-008 | Feedback used for motion or safety decisions shall expose source identity, timestamp, sequence association, units, validity, and health. | HZ-01, HZ-05, HZ-08, HZ-09, HZ-14 | Sensor/actuator interfaces | Interface tests and data-lineage inspection. |
| SAF-REQ-009 | The system shall not treat missing or stale feedback as a current measurement or silently substitute a previous value without marking it invalid and invoking the defined policy. | HZ-01, HZ-05, HZ-08, HZ-14 | State estimation / firmware / safety supervisor | Dropout, delay, and stale-value injection tests. |
| SAF-REQ-010 | Hard mechanical, kinematic, electrical, thermal, and operational constraints shall be enforced at the closest practical command boundary to the affected actuator or energy source, in addition to upstream planning checks. | HZ-01, HZ-04, HZ-05, HZ-10, HZ-15 | Mechanical / electrical / firmware | Boundary tests against released limits and review of independent enforcement paths. |
| SAF-REQ-011 | A control or scheduling deadline violation shall be detected and reported to the safety supervisor using a monitoring path whose independence is documented. | HZ-04, HZ-08, HZ-14 | Compute / firmware / safety supervisor | Timing analysis and injected overrun/hang tests on selected hardware. |

### 4.3 Locomotion, contact, terrain, and collision

| ID | Requirement | Hazard trace | Allocation | Verification evidence |
|---|---|---|---|---|
| SAF-REQ-012 | The locomotion system shall distinguish commanded stance from confirmed physical contact and shall not count a foot as supporting the robot solely because stance was commanded. | HZ-01, HZ-10 | Locomotion / sensing | Contact-state fault injection and comparison with independent contact evidence selected for the design. |
| SAF-REQ-013 | The system shall detect or explicitly represent loss, uncertainty, or inconsistency of support/contact evidence before relying on the affected foot for load transfer. | HZ-01, HZ-10 | Locomotion / state estimation / safety | Missed-touchdown, slip, and sensor-disagreement tests. |
| SAF-REQ-014 | Every candidate foothold and commanded foot trajectory shall be checked against released joint limits, reachable workspace, self-collision, terrain collision, and applicable actuator/load constraints. | HZ-01, HZ-10, HZ-15 | Kinematics / locomotion / mechanical model | Automated boundary and collision tests using a versioned released model. |
| SAF-REQ-015 | The system shall not authorize robot-specific traversability when required geometry, capability, localization, or terrain evidence is missing, invalid, or unreleased. | HZ-01, HZ-02, HZ-09, HZ-10 | Perception / navigation / configuration | Missing-input and configuration-mismatch tests; traceability to released model identifiers. |
| SAF-REQ-016 | Environment representations shall distinguish observed occupied, observed free, and unknown space; unknown space shall not be treated as observed free space. | HZ-02, HZ-09 | Perception / mapping / navigation | Synthetic map and occlusion tests; planner behavior review. |
| SAF-REQ-017 | Collision checking shall account for the robot's articulated body and leg swept volume over the commanded motion, not only a body-centre point or static footprint. | HZ-02, HZ-03, HZ-15 | Mechanical model / kinematics / planner | Swept-volume tests over representative configurations and trajectories. |
| SAF-REQ-018 | Support and gait transitions shall be evaluated using contact and load-feasibility evidence; a geometric support polygon alone shall not be accepted as proof of dynamic stability. | HZ-01, HZ-10 | Locomotion / whole-body control | Analytical review and simulation/physical tests after model and contact assumptions are released. |
| SAF-REQ-019 | If a planned foothold or trajectory is infeasible, the system shall reject it or invoke a separately validated recovery policy; it shall not silently clamp an unreachable target and continue as if the request were satisfied. | HZ-01, HZ-10, HZ-15 | Kinematics / locomotion / safety supervisor | Unreachable-target and infeasible-plan fault-injection tests. |

### 4.4 Actuators, power, electrical, and thermal protection

| ID | Requirement | Hazard trace | Allocation | Verification evidence |
|---|---|---|---|---|
| SAF-REQ-020 | Actuator commands and operating modes shall remain within manufacturer-supported and project-approved position, velocity, current/torque, and thermal envelopes for the identified configuration. | HZ-01, HZ-05, HZ-11, HZ-15 | Actuator selection / drivers / firmware | Supplier data review, limit tests, and instrumented load/thermal tests. |
| SAF-REQ-021 | The electrical design shall provide protective measures against foreseeable overloads and short circuits independently of high-level motion-planning software. | HZ-05, HZ-06, HZ-07, HZ-16 | Electrical / power distribution | Schematic/design review and protection coordination/fault tests. |
| SAF-REQ-022 | Power and energy-storage components shall be selected and integrated with documented operating, protection, charging, storage, and handling limits. | HZ-06, HZ-07, HZ-16 | Power / electrical / operations | Supplier documentation, compatibility review, and controlled validation of protection and charging procedures. |
| SAF-REQ-023 | The system shall monitor the power-health indicators required by the selected architecture and shall prevent operation outside the approved electrical envelope. | HZ-05, HZ-06, HZ-07, HZ-16 | Power monitor / firmware / safety supervisor | Sensor-fault injection and instrumented power/load tests. |
| SAF-REQ-024 | The fault-response design shall explicitly evaluate actuator holding, backdrive, braking, stored mechanical energy, support state, and electrical isolation consequences before defining torque-removal behavior. | HZ-01, HZ-03, HZ-05, HZ-06, HZ-16 | Mechanical / actuator / electrical / safety | Documented fault-response analysis and restrained physical tests on the selected hardware. |

### 4.5 Structure, payload, access, and environment

| ID | Requirement | Hazard trace | Allocation | Verification evidence |
|---|---|---|---|---|
| SAF-REQ-025 | Load-bearing structures, joints, fasteners, feet, and payload interfaces shall be designed against documented load cases, material/process properties, and applicable failure modes before release. | HZ-01, HZ-11, HZ-12 | Mechanical design | Traceable structural analysis, drawing review, part/assembly tests, and inspection records. |
| SAF-REQ-026 | The design shall identify accessible pinch, crush, shear, and entrapment zones throughout the intended joint workspace and shall reduce or guard unacceptable access hazards. | HZ-03, HZ-13, HZ-17 | Mechanical design / human factors | Workspace/access assessment and physical guard/accessibility inspection. |
| SAF-REQ-027 | A payload shall not be accepted for operation unless its attachment, mass, dimensions, centre-of-mass effect, and configuration compatibility are within the released payload envelope. | HZ-01, HZ-12 | Mechanical / configuration / operations | Payload interface inspection and proof/load tests against the released envelope. |
| SAF-REQ-028 | The system shall define and enforce an intended environmental operating envelope based on verified component and enclosure capabilities. | HZ-06, HZ-07, HZ-09, HZ-18 | Mechanical / electrical / sensors / operations | Component rating traceability and environmental tests appropriate to the declared use. |
| SAF-REQ-029 | The design shall provide documented inspection points and service procedures for detecting structural damage, loosened retention hardware, cable wear, and other service-relevant degradation. | HZ-06, HZ-11, HZ-13, HZ-18 | Mechanical / electrical / maintenance | Inspection-plan review and representative maintenance-task validation. |

### 4.6 Safety response, emergency stop, and recovery

| ID | Requirement | Hazard trace | Allocation | Verification evidence |
|---|---|---|---|---|
| SAF-REQ-030 | For each safety-relevant fault class, the system design shall define a response based on robot motion, confirmed support, actuator behavior, stored energy, electrical condition, and nearby exposure. | HZ-01 through HZ-18 as applicable | System safety / mechanical / electrical / firmware | Fault-response matrix review and fault-injection tests on selected hardware. |
| SAF-REQ-031 | The emergency-stop function shall use a defined high-priority path distinct from ordinary mission/navigation command flow. | HZ-02, HZ-03, HZ-04, HZ-05, HZ-13, HZ-17 | Electrical / firmware / operator interface | Architecture review and tests demonstrating independence from normal command transport. |
| SAF-REQ-032 | Resetting an emergency stop or clearing a latched fault shall not itself initiate motion; a separate deliberate re-arm sequence shall be required. | HZ-04, HZ-13, HZ-17 | Safety supervisor / operator interface | State-machine and physical reset/re-arm tests. |
| SAF-REQ-033 | The emergency-stop and controlled-stop responses shall be separately specified and validated for the selected mechanical and electrical architecture. | HZ-01 through HZ-07, HZ-16 | System safety / electrical / mechanical | Fault-specific response analysis and instrumented stopping/hold tests. |
| SAF-REQ-034 | Degraded operation shall be permitted only for explicitly defined modes with documented preconditions, remaining capability, hard constraints, and exit conditions. | HZ-01, HZ-02, HZ-08, HZ-09, HZ-10, HZ-14, HZ-18 | Safety supervisor / navigation / locomotion | Mode-transition and injected-degradation tests. |
| SAF-REQ-035 | Critical faults shall remain latched until their causes are addressed, required diagnostics pass, and an authorized explicit reset/re-arm action occurs. | HZ-04, HZ-05, HZ-06, HZ-07, HZ-14, HZ-16 | Safety supervisor / firmware | Fault-latch, recovery, reboot, and reconnect tests. |
| SAF-REQ-036 | Maintenance and setup modes shall prevent unintended motion and define how electrical, mechanical, and stored energy is isolated or controlled before personnel access hazardous areas. | HZ-03, HZ-04, HZ-06, HZ-07, HZ-13 | Mechanical / electrical / firmware / operations | Maintenance-mode interlock tests and task-specific isolation procedure validation. |
| SAF-REQ-037 | The operator interface shall distinguish emergency stop, controlled hold/pause, fault, disarmed, ready, and active states without ambiguous indication. | HZ-04, HZ-13, HZ-17 | Human factors / operator interface | Representative-user usability and mode-confusion tests. |

## 5. Hazard-to-requirement traceability

The following matrix is a coverage index, not a claim that the listed requirements fully mitigate each hazard.

| Hazard | Related requirements |
|---|---|
| HZ-01 Loss of support / fall | SAF-REQ-008–010, 012–015, 018–020, 024–025, 030, 033–034 |
| HZ-02 Collision / impact | SAF-REQ-005, 014–017, 030–031, 034, 037 |
| HZ-03 Pinch / crush / entrapment | SAF-REQ-024, 026, 031–033, 036–037 |
| HZ-04 Unexpected motion / restart | SAF-REQ-001–007, 010–011, 031–032, 035–037 |
| HZ-05 Actuator overload / thermal | SAF-REQ-008–011, 020–024, 030, 033–035 |
| HZ-06 Electrical shock / short / fire | SAF-REQ-021–024, 028–029, 030, 033, 036 |
| HZ-07 Energy storage / charging | SAF-REQ-021–024, 030, 033, 035–036 |
| HZ-08 Command / feedback integrity | SAF-REQ-003, 006–011, 030, 034 |
| HZ-09 Localization / perception / map | SAF-REQ-003, 008–009, 013, 015–016, 028, 034 |
| HZ-10 Slip / foothold / terrain failure | SAF-REQ-012–019, 030, 034 |
| HZ-11 Structural / joint / fastener failure | SAF-REQ-020, 025, 029–030 |
| HZ-12 Payload shift / drop | SAF-REQ-025, 027, 030 |
| HZ-13 Maintenance / setup / handling | SAF-REQ-002, 005, 026, 029, 031–032, 036–037 |
| HZ-14 Compute / firmware / watchdog failure | SAF-REQ-001, 004, 006–011, 030, 035 |
| HZ-15 Self-collision / interference | SAF-REQ-003, 010, 014, 017, 019–020 |
| HZ-16 Power loss / brownout | SAF-REQ-001, 021–024, 030, 033, 035 |
| HZ-17 Operator awareness / procedure | SAF-REQ-002, 005, 026, 031–032, 036–037 |
| HZ-18 Environmental exposure | SAF-REQ-023, 028–030, 034 |

A hazard with multiple requirement links is not necessarily controlled: each linked requirement needs allocation, implementation, and verification, and residual risk must still be evaluated.

## 6. Requirement allocation and verification workflow

For each requirement, the project shall maintain:
1. requirement owner and design allocation;
2. source hazard(s), assumptions, and rationale;
3. configuration and interface dependencies;
4. measurable acceptance criteria, or an explicit reason why they remain TBD;
5. verification method and required test/analysis environment;
6. evidence artifact, repository revision, hardware/firmware identity, and reviewer;
7. result, deviations, limitations, and unresolved residual risk.

Recommended verification methods:
- **I — Inspection:** drawings, wiring, assembly, labels, guards, configuration records.
- **A — Analysis:** kinematics, structural/electrical calculations, timing, fault-response reasoning.
- **T — Test:** unit, integration, fault injection, bench, environmental, and physical tests.
- **D — Demonstration:** operator workflow, service procedure, reset/re-arm, and interface behavior.

A requirement may use more than one method. Method selection alone is not verification evidence.

## 7. Change control and baselining

- Requirements remain PROPOSED until reviewed and approved by the project owner/reviewer.
- Changes to geometry, topology, actuators, power, firmware, sensors, payload, operating environment, or autonomy level require impact analysis against affected hazards and requirements.
- Requirement changes must preserve old IDs and record supersession links.
- Verification evidence must identify exact configuration and revision; evidence from one configuration must not be generalized automatically to another.
- A requirement cannot be marked VERIFIED solely because its code compiles or its unit tests pass when physical behavior is part of the requirement.
- Phase 1 remains the active project phase. These safety requirements do not authorize Phase 2–7 implementation, autonomous operation, or physical testing.

## 8. Open decisions and dependencies

- Final mechanical topology, released CAD, joint limits, load paths, mass properties, and payload envelope.
- Actuator/driver selection, holding/backdrive/braking behavior, and manufacturer operating limits.
- Power distribution, energy storage, charging, isolation, and electrical protection.
- Compute/firmware architecture, communications, timing, watchdog, and independent inhibit feasibility.
- Sensor selection, calibration, contact evidence, localization/perception validity, and degraded modes.
- Intended environment, human proximity, operator interface, maintenance tasks, and foreseeable misuse.
- Risk evaluation method, applicable standards/jurisdiction, risk acceptance authority, and residual-risk criteria.

Until these inputs are available, numeric acceptance limits and safety performance allocations remain TBD.

## 9. Current engineering conclusion

A preliminary set of 37 system-level safety requirements has been drafted and linked to 18 preliminary hazards. This establishes a traceability structure for design review; it does not establish risk reduction, requirement approval, implementation, verification, or release.

**The robot remains not cleared by this document for human-proximate operation, autonomous operation, or physical testing.**

## 10. Related documents

- [HR-SAF-001 — Safety Architecture and Supervisory Control](HR-SAF-001-safety-architecture.md)
- [HR-SAF-002 — Preliminary Hazard Analysis](HR-SAF-002-preliminary-hazard-analysis.md)
- [Locomotion Architecture](../locomotion/README.md)
- [Autonomous Navigation Architecture](../navigation/HR-NAV-001-autonomous-navigation.md)
- [Localization and Sensor Fusion](../navigation/HR-NAV-002-localization-sensor-fusion.md)
- [Perception and Environment Mapping](../navigation/HR-NAV-003-perception-environment-mapping.md)
- [Irregular-Terrain Mission Requirements](../mechanical-design/irregular-terrain-requirements.md)
- [Software Architecture](../architecture/software-architecture.md)
- [Project Plan](../project-plan.md)
