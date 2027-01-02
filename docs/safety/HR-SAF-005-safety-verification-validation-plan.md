# HR-SAF-005 — Safety Verification and Validation Plan

**Revision:** 0.1-draft  
**Date:** 2027-01-02  
**Status:** Proposed verification and validation strategy; no verification activity, safety test, or physical validation is claimed as completed.

## 1. Purpose

Define how the project will build objective evidence that approved safety requirements and selected risk controls are correctly designed, implemented, and effective for a precisely identified robot configuration.

This plan establishes:
- evidence levels and the claims each level can support;
- verification methods and test-environment expectations;
- traceability from hazards and requirements to verification cases;
- staged review and test gates;
- configuration, instrumentation, anomaly, and evidence-record controls;
- conditions that must be met before any guarded physical test is considered.

This is a planning document, not an approved test procedure, risk assessment, certification plan, or authorization to energize or operate a prototype. The physical robot, CAD release, actuators, drivers, power architecture, sensors, firmware, operating environment, and exposure conditions remain unresolved.

## 2. Governing principles

1. **Requirement-first:** each verification activity must reference an approved requirement, its acceptance criteria, applicable hazards, and configuration.
2. **Criteria before execution:** acceptance criteria and test procedures must be reviewed and baselined before results are observed. Do not tune criteria after seeing results without a documented change and rerun decision.
3. **Configuration-specific evidence:** every result identifies hardware, CAD, firmware, software, calibration, safety-policy, test-fixture, and procedure revisions as applicable.
4. **Method fit:** inspection, analysis, test, and demonstration answer different questions. A method label alone is not evidence.
5. **No evidence inflation:** compile success, unit tests, synthetic data, simulation, bench tests, and physical trials are distinct and cannot be promoted into one another.
6. **Independent review:** safety-critical acceptance requires a reviewer who did not solely author the design/test evidence, with independence appropriate to the hazard and project scale.
7. **Fail closed under uncertainty:** missing, invalid, or ambiguous evidence is not a pass.
8. **No uncontrolled exposure:** no human-proximate or untethered motion testing is authorized by this plan.
9. **No universal torque rule:** test setup and fault response must account for support, load path, actuator holding/backdrive/braking, stored energy, electrical isolation, and human access.
10. **Stop authority:** any participant may call a test stop; restart requires documented cause review and authorization.

## 3. Evidence levels and permitted claims

| Level | Evidence class | Examples | Claim it may support | What it cannot establish alone |
|---|---|---|---|---|
| E0 | Document/inspection | Requirements review, drawings, interface schemas, supplier ratings, wiring review | Completeness or conformance of documented design features | Runtime behavior or physical effectiveness |
| E1 | Static/software verification | Type checks, lint, compilation, unit tests, property tests, protocol tests | Correctness of bounded software behavior under stated test conditions | Hardware timing, actuator behavior, structural strength, physical safety |
| E2 | Model-based analysis | Kinematic reachability, collision/swept-volume analysis, load-path calculations, timing/power budgets | Analytical properties under explicit model assumptions | Model validity or real-world performance without correlation |
| E3 | Simulation | Dynamics, contact, gait transitions, fault injection, sensor degradation | Behavior in a specified simulated model and scenario set | Physical contact, friction, electrical, thermal, structural, or human factors |
| E4 | Component/bench | Actuator characterization, driver protection, power fault tests, sensor calibration, watchdog tests | Measured component/subsystem behavior in the stated fixture | Integrated robot behavior outside the fixture envelope |
| E5 | Integrated restrained test | Integrated robot in reviewed fixture, guarding/restraint, instrumentation, supervised low-energy checks | Integrated behavior within the exact controlled setup | General outdoor operation or unguarded/human-proximate safety |
| E6 | Controlled physical validation | Reviewed staged tests on a released robot, defined terrain/environment, controlled access and emergency provisions | Performance/safety claims limited to the tested configuration and conditions | Unbounded environments, other configurations, or untested hazards |

A higher evidence level does not automatically validate lower-level assumptions. For example, an E5 pass does not excuse missing requirements, incomplete risk analysis, or an unverified emergency-stop design.

## 4. Verification methods

Use one or more methods per requirement:

- **I — Inspection:** examine CAD/drawings, assembly, wiring, labels, guards, supplier documents, configuration records, and operator interfaces.
- **A — Analysis:** perform traceable kinematic, collision, structural, electrical, thermal, timing, power, support, or fault-response analysis using controlled inputs and stated assumptions.
- **T — Test:** execute a repeatable procedure with identified equipment, instrumentation, calibration status, setup, stimuli, expected results, and recorded observations.
- **D — Demonstration:** show an operator or service workflow under controlled conditions, with objective pass/fail criteria and recorded configuration.

A requirement may need multiple methods and evidence levels. Simulation is recorded as a test environment attribute, not treated as proof of physical behavior.

## 5. Verification lifecycle and gates

### Gate V0 — Requirements and hazard baseline

Entry:
- HR-SAF-002 hazard register reviewed and updated for current system boundary;
- HR-SAF-003 requirements reviewed, unambiguous, uniquely identified, and allocated or explicitly TBD;
- HR-SAF-004 fault responses reconciled with the hazard/requirement baseline;
- operating modes, intended users, environment, payload, and foreseeable misuse described sufficiently for the planned claim.

Exit:
- requirements have an authorized status and owner;
- measurable acceptance criteria are defined or explicitly blocked with rationale;
- each safety requirement has a verification method, planned evidence level, and trace link;
- unresolved hazards and assumptions are visible, with no implicit acceptance.

### Gate V1 — Design and model readiness

Entry:
- released mechanical configuration and coordinate conventions;
- released joint limits, geometry, mass/load assumptions, and collision model;
- selected actuator/driver and supplier limits;
- electrical/power topology, protection, stored-energy handling, and wiring design;
- sensor and compute architecture, calibration identities, timing and communication assumptions.

Exit:
- design reviews and analyses identify assumptions and margins from authoritative data;
- model-to-hardware interfaces are traceable;
- critical hazards have allocated design controls;
- test fixtures, instrumentation, and isolation/guarding concepts are reviewed;
- unresolved design blockers prevent dependent tests from proceeding.

### Gate V2 — Software and subsystem verification

Candidate activities:
- static analysis, compilation, unit/property tests;
- command and feedback schema/sequence/freshness tests;
- state-machine, inhibit, latch, reset, and re-arm tests;
- kinematic, IK, joint-limit, collision, and swept-volume regression tests;
- estimator validity, frame, timestamp, uncertainty, and degraded-state tests;
- watchdog and communication fault injection in a representative environment.

Exit:
- test results meet pre-approved criteria;
- failures and deviations are closed or formally dispositioned;
- no software result is misrepresented as hardware/physical verification;
- exact tested software/configuration artifacts are preserved.

### Gate V3 — Simulation and model correlation

Candidate activities:
- gait/support transitions and contact-loss scenarios;
- terrain/foothold infeasibility and dynamic-obstacle scenarios;
- actuator saturation, tracking error, thermal/power abstractions;
- command, sensor, localization, perception, and compute fault injection;
- sensitivity analysis for uncertain friction, mass, payload, and geometry.

Exit:
- model assumptions, fidelity limitations, and scenario coverage are documented;
- relevant model parameters are correlated against component/bench measurements where possible;
- simulation findings do not override contradictory physical evidence;
- no unmodeled critical fault is silently treated as covered.

### Gate V4 — Component and bench readiness

Before energizing a component:
- approved component-specific procedure and wiring schematic;
- supplier limits and protection arrangements reviewed;
- current-limited/energy-limited supply where suitable;
- physical restraint, guarding, thermal monitoring, and accessible isolation appropriate to the test;
- calibrated instruments and verified measurement ranges;
- defined emergency response and stop authority;
- exclusion zone and personnel roles documented.

Candidate tests:
- actuator position/velocity/current/thermal/holding/backdrive characterization;
- driver overcurrent/overtemperature and fault-output behavior;
- power brownout, protection, isolation, and stored-energy behavior;
- sensor calibration, dropout, saturation, timestamp, and data-integrity tests;
- watchdog, communication-loss, and reset behavior.

Exit:
- measured operating envelopes and limitations are recorded;
- anomalies are dispositioned;
- component data can support the next integration gate;
- no component is accepted outside its documented operating limits.

### Gate V5 — Integrated restrained-system readiness

Entry requires:
- V0–V4 approvals applicable to the planned test;
- assembled configuration inspected against released drawings/BOM;
- mass, payload, fastener retention, cable routing, and guards checked;
- mechanical support/restraint and test fixture reviewed for expected loads;
- power protection and emergency path independently reviewed;
- all participants briefed, exclusion zones established, and stop authority explicit;
- test procedure, abort conditions, instrumentation, and recovery/handling plan approved.

Candidate tests:
- startup/disarmed/ready/arm transitions without locomotion;
- command gating, stale data, feedback loss, watchdog, and emergency path tests;
- restricted single-joint or low-energy checks only when fixture and hazard analysis permit;
- support/holding behavior under controlled and instrumented conditions;
- fault-latch and recovery workflows.

Exit:
- only the tested configuration and conditions may be claimed;
- all aborts, anomalies, and deviations are reviewed;
- physical results are linked to the exact requirements and hazards;
- authorization for any further motion test is a separate decision.

### Gate V6 — Controlled physical validation

This gate is not automatically reached by passing V5. It requires a separate approved test plan based on released geometry, risk review, verified component envelopes, integrated evidence, and a defined environment.

Possible staged progression:
1. static inspection and non-motion checks;
2. restrained low-energy actuator checks;
3. controlled single-leg and support characterization;
4. limited gait transitions on a reviewed test surface;
5. staged terrain variation and perception/localization scenarios;
6. navigation and autonomy only after their own requirements and hazards are verified.

Each stage has its own entry/exit criteria, abort conditions, personnel/access controls, and configuration record. No step authorizes an uncontrolled public, domestic, or human-proximate demonstration.

## 6. Requirement-to-verification planning matrix

The following is an initial mapping of the 37 proposed HR-SAF-003 requirements. It is a planning index, not evidence that any test has run or that the selected method is sufficient. Final methods and acceptance criteria must be approved at V0 and refined after design allocation.

| Requirement IDs | Principal verification focus | Initial methods | Planned evidence level(s) |
|---|---|---|---|
| SAF-REQ-001–005 | Startup/restart default, explicit arming, configuration validity, authority separation, operator state indication | I, T, D | E0–E1; E4/E5 for hardware reset paths |
| SAF-REQ-006–009 | Command/feedback schema, identity, sequence, expiry, validity, stale/missing data handling | I, T | E0–E1; E4 where bus/sensor hardware matters |
| SAF-REQ-010–011 | Hard-limit enforcement and independent deadline/watchdog monitoring | I, A, T | E0–E2; E4/E5 for actual timing/inhibit path |
| SAF-REQ-012–013 | Commanded stance vs confirmed contact; contact loss/uncertainty and load-transfer gating | I, A, T | E0–E3; E4/E5/E6 for physical contact correlation |
| SAF-REQ-014–019 | Foothold reachability, joint limits, collision, traversability evidence, unknown space, swept volume, support feasibility, infeasible-plan rejection | I, A, T | E0–E3; E5/E6 for model-to-robot correlation |
| SAF-REQ-020 | Actuator operating envelopes and limit enforcement | I, A, T | E0–E2; E4/E5 for measured load/thermal behavior |
| SAF-REQ-021–024 | Electrical protection, energy storage, power monitoring, torque-removal/holding analysis | I, A, T | E0–E2; E4/E5 for protection and physical response |
| SAF-REQ-025 | Structural/joint/fastener/payload load cases and failure modes | I, A, T | E0–E2; E4/E5 for part/assembly proof and inspection |
| SAF-REQ-026 | Pinch/crush/shear/entrapment workspace and guarding | I, A, D | E0–E2; E5/E6 for physical access/guard inspection |
| SAF-REQ-027 | Payload attachment, dimensions, mass, CoM effect, compatibility | I, A, T | E0–E2; E4/E5 for retention/load tests |
| SAF-REQ-028–029 | Environmental envelope, component ratings, inspection/service procedures | I, A, T, D | E0–E2; E4/E5 for applicable environmental and maintenance validation |
| SAF-REQ-030 | Fault-specific response based on motion, support, actuator, energy, and exposure | I, A, T, D | E0–E3; E4/E5/E6 for selected physical fault responses |
| SAF-REQ-031–033 | Independent emergency-stop path, reset without motion, distinct controlled/emergency response | I, A, T, D | E0–E2; E4/E5 mandatory for selected hardware path |
| SAF-REQ-034–035 | Degraded-mode boundaries, critical fault latching, explicit recovery/reset/re-arm | I, T, D | E0–E3; E4/E5 for integrated behavior |
| SAF-REQ-036–037 | Maintenance energy control, unintended-motion prevention, unambiguous operator indication | I, T, D | E0–E1; E4/E5 for interlocks/isolation; E5/E6 for task validation |

Requirements may be split into multiple verification cases. A single broad test must not be used to claim coverage of unrelated behaviors without explicit traceable evidence.

## 7. Initial verification case register

These IDs are proposed placeholders for future test specifications. They do not imply execution.

| Case ID | Objective | Traceability | Preconditions / future environment |
|---|---|---|---|
| SAF-VT-001 | Verify startup, reset, reboot, and reconnect always return to a non-motion-authorized state | SAF-REQ-001–005; HZ-04, HZ-13, HZ-14, HZ-16, HZ-17 | State-machine model, then representative firmware/compute and integrated configuration |
| SAF-VT-002 | Verify command schema, sequence, freshness, frame, units, configuration, and invalid-value rejection | SAF-REQ-003, 006–007; HZ-04, HZ-08, HZ-14 | Protocol test harness; later representative communication hardware |
| SAF-VT-003 | Verify missing/stale/corrupt feedback is never treated as current | SAF-REQ-008–009; HZ-01, HZ-05, HZ-08, HZ-14 | Sensor/actuator interface harness and fault injection |
| SAF-VT-004 | Verify hard constraints and watchdog/deadline fault handling | SAF-REQ-010–011, 020; HZ-01, HZ-04, HZ-05, HZ-14, HZ-15 | Released limits and representative controller/actuator boundary |
| SAF-VT-005 | Verify contact validity, stance/contact distinction, and loss-of-support gating | SAF-REQ-012–013, 018; HZ-01, HZ-10 | Contact model and selected sensor; restrained rig for physical correlation |
| SAF-VT-006 | Verify foothold/IK/joint-limit/collision/swept-volume and unknown-space rejection | SAF-REQ-014–019; HZ-01, HZ-02, HZ-03, HZ-09, HZ-10, HZ-15 | Released CAD/kinematic/collision model and versioned terrain test cases |
| SAF-VT-007 | Verify actuator limits, fault reporting, holding/backdrive and thermal behavior | SAF-REQ-020, 024; HZ-01, HZ-05, HZ-11, HZ-15 | Selected actuator/driver, supplier limits, guarded bench fixture |
| SAF-VT-008 | Verify electrical protection, power monitoring, brownout and stored-energy response | SAF-REQ-021–024; HZ-05, HZ-06, HZ-07, HZ-16 | Released schematic/topology, protected current-limited bench setup |
| SAF-VT-009 | Verify structural, fastener, guard, payload, and environmental design controls | SAF-REQ-025–029; HZ-01, HZ-03, HZ-06, HZ-07, HZ-11, HZ-12, HZ-13, HZ-18 | Released drawings/BOM/material data and approved mechanical/environmental procedures |
| SAF-VT-010 | Verify fault-specific response selection and recovery/latch behavior | SAF-REQ-030, 034–035; HR-SAF-004; HZ-01–HZ-18 as applicable | Approved fault matrix, state machine, fault injection, then integrated restrained tests |
| SAF-VT-011 | Verify independent emergency-stop path, reset behavior, and distinction from controlled stop | SAF-REQ-031–033; HZ-02, HZ-03, HZ-04, HZ-05, HZ-13, HZ-17 | Selected circuit and hardware, independent review, guarded bench/integrated fixture |
| SAF-VT-012 | Verify maintenance/setup isolation and operator state comprehension | SAF-REQ-002, 005, 026, 029, 032, 036–037; HZ-03, HZ-04, HZ-06, HZ-07, HZ-13, HZ-17 | Final maintenance design, representative users/tasks, safe mock-up or restrained system |

Each case specification must later include: purpose, requirement IDs, hazards, configuration, preconditions, equipment, calibration, setup diagram, steps, expected results, measurable acceptance criteria, abort conditions, data fields, evidence path, reviewer, and residual limitations.

## 8. Test safety, stop authority, and abort conditions

No test may begin unless the specific procedure defines the hazards introduced by the test itself and controls appropriate to the selected configuration.

At minimum, the procedure must address:
- unexpected motion, loss of support, falling robot/payload, pinch/crush zones, and ejected/broken parts;
- electrical short, overcurrent, battery/energy-storage event, hot components, and stored energy;
- restraint/fixture failure, cable entanglement, trip hazards, and unintended access;
- loss of communications, compute failure, sensor failure, and emergency response;
- personnel roles, exclusion boundary, observation position, and stop authority;
- safe approach, isolation, discharge, restraint, and recovery/handling after an abort.

Abort conditions must be specific to the test and include any unexpected movement, fixture movement/damage, abnormal current/voltage/temperature, loss of critical feedback, unexpected contact/support state, protection trip, communication loss, instrumentation failure, or entry into the exclusion zone where applicable.

The procedure must define whether the test can be stopped under control or requires the separately engineered emergency response. Do not assume a software stop, a wireless command, or global servo disable is sufficient.

After an abort: preserve evidence, keep personnel clear until energy and mechanical state are controlled, record the configuration and event, inspect the system, and require a reviewed restart authorization. Never resume merely by clearing an alarm.

## 9. Instrumentation and data integrity

Each test record should identify:
- instrument make/model/serial or unique ID where available;
- calibration status, calibration due date, measurement range, resolution, and uncertainty where relevant;
- sampling rate and synchronization method;
- sensor placement, fixture geometry, wiring and probe locations;
- raw data files and derived-analysis scripts with immutable identifiers/checksums;
- firmware/software/configuration and CAD/model revisions;
- environmental conditions and test operator/reviewer;
- missing samples, clock discontinuities, filtering, transformations, and data exclusions.

Instrumentation must not introduce unacceptable loading, electrical risk, communication interference, or changes to the system under test. Data processing must be reproducible and preserve raw evidence.

## 10. Results, anomalies, and disposition

Each verification case receives one of the following statuses:

| Status | Meaning |
|---|---|
| NOT_RUN | Planned but not executed |
| PASS | All pre-approved acceptance criteria met for the exact configuration and conditions |
| FAIL | One or more acceptance criteria not met |
| BLOCKED | Preconditions, design inputs, equipment, or approvals unavailable |
| INCONCLUSIVE | Evidence insufficient, ambiguous, corrupted, or invalid |
| DEVIATION_ACCEPTED | A documented deviation was reviewed and accepted by authorized authority without claiming the original criterion passed |
| SUPERSEDED | Test case replaced by a controlled revision; prior results retained |

A FAIL, BLOCKED, or INCONCLUSIVE result cannot be reported as a pass. A deviation does not silently change a requirement. Requirement changes require change control, impact analysis, and a decision on which tests must be repeated.

An anomaly record must include unique ID, date, case/configuration, observed behavior, expected behavior, severity/impact assessment by the authorized process, immediate containment, evidence links, root-cause status, corrective action, reviewer, and regression scope.

## 11. Configuration and evidence control

Every released verification record must be reproducible from:
- repository commit and branch/tag;
- requirement, hazard, and test-case revisions;
- CAD assembly/part and drawing revisions;
- BOM and component manufacturer/model/revision;
- firmware/software binaries and source revision;
- calibration and safety-policy configuration;
- fixture, instrumentation, and procedure revisions;
- raw measurements, analysis outputs, logs, and reviewer disposition.

Do not overwrite failed results. Preserve original artifacts and link reruns to the anomaly/corrective-action record. If any safety-relevant configuration changes, perform documented impact analysis before reusing prior evidence.

## 12. Exit criteria for requirement verification and release

A requirement may be marked VERIFIED only when:
- its wording and acceptance criteria were approved before execution;
- the test/analysis/inspection method is suitable and fully documented;
- the exact configuration and conditions are identified;
- evidence is complete, valid, and independently reviewed as required;
- all failures/deviations are dispositioned;
- limitations and residual hazards are explicit.

A requirement may be RELEASED only after authorized review accepts the design allocation, verification evidence, residual-risk position, operating limitations, and configuration baseline.

A test pass does not automatically approve a requirement, accept residual risk, or release the robot. Robot/system release is a separate controlled decision requiring the applicable hazard review and all required evidence.

## 13. Open decisions and dependencies

- completed risk assessment and approved safety requirements;
- released CAD, joint workspace, mass properties, structural/load cases, guards, and payload envelope;
- selected actuators/drivers and manufacturer operating limits;
- released electrical schematic, power topology, energy storage, protection, isolation, and emergency-stop design;
- compute, firmware, communications, watchdog, timing, and sensor architectures;
- contact, localization, perception, and calibration definitions;
- test fixture, instrumentation, lab/operating environment, personnel competence, and procedures;
- acceptance criteria and risk acceptance authority;
- applicable standards/regulatory review and qualified independent review where required.

No numeric acceptance threshold, stopping time/distance, safety category, performance level, certification, or compliance claim is established by this document.

## 14. Current engineering conclusion

HR-SAF-005 defines a proposed staged verification and validation strategy, maps the 37 proposed HR-SAF-003 requirements to initial methods/evidence levels, and establishes a preliminary register of 12 verification cases.

**All activities remain NOT_RUN.** No test, simulation, bench verification, integrated test, or physical validation is claimed. This plan does not authorize energization, motion, human-proximate operation, autonomous operation, or fabrication release.

## 15. Related documents

- [HR-SAF-001 — Safety Architecture and Supervisory Control](HR-SAF-001-safety-architecture.md)
- [HR-SAF-002 — Preliminary Hazard Analysis](HR-SAF-002-preliminary-hazard-analysis.md)
- [HR-SAF-003 — Preliminary Safety Requirements and Traceability](HR-SAF-003-safety-requirements-traceability.md)
- [HR-SAF-004 — Fault Response and Recovery Matrix](HR-SAF-004-fault-response-recovery-matrix.md)
- [HR-SAF-006 — Safety Case and Evidence Argument](HR-SAF-006-safety-case-evidence-argument.md)
- [Locomotion Architecture](../locomotion/README.md)
- [Autonomous Navigation Architecture](../navigation/HR-NAV-001-autonomous-navigation.md)
- [Localization and Sensor Fusion](../navigation/HR-NAV-002-localization-sensor-fusion.md)
- [Perception and Environment Mapping](../navigation/HR-NAV-003-perception-environment-mapping.md)
