# HR-SAF-006 — Safety Case and Evidence Argument

**Revision:** 0.1-draft  
**Date:** 2027-01-02  
**Status:** Proposed safety-case structure; no safety claim is substantiated and no operational release is authorized.

## 1. Purpose and boundary

Define a reviewable argument for deciding whether a uniquely identified Hexapod Robotics configuration has sufficient safety evidence for a specifically bounded activity. The safety case connects intended use, hazards, requirements, design controls, fault responses, verification results, residual-risk decisions, and operating constraints.

This is an argument framework, not proof that the robot is safe. All claims below are proposed obligations, not established facts. This document does not establish regulatory compliance, certification, a safety integrity level, a performance level, or acceptance of residual risk.

## 2. Top-level claim

### G0 — Configuration- and activity-specific safety claim

For a uniquely identified robot configuration, activity, environment, payload, and operating constraints, the system has been shown to control the identified risks to an explicitly authorized and documented level, supported by adequate evidence and with no unresolved blocker that invalidates the intended activity.

**Current disposition: OPEN / NOT SUBSTANTIATED / NOT RELEASED.**

G0 must never be generalized beyond the exact configuration and activity assessed. Software tests, simulation, component bench tests, restrained tests, and limited physical maneuvers do not independently establish safety for unrestricted locomotion or autonomous navigation.

### 2.1 Required scope record

Every future safety-case revision must identify:
- robot identity and hardware configuration/revision;
- released CAD, drawings, BOM, mass properties, and mechanical configuration;
- actuator, driver, power, protection, and energy-storage configuration;
- firmware, software, parameters, and safety-policy identifiers;
- sensor, calibration, compute, communication, and timing configuration;
- payload identity, mass properties, attachment, and permitted variation;
- intended activity, environment, terrain, human proximity, and operating modes;
- exclusions, foreseeable misuse, maintenance state, and recovery conditions;
- evidence cut-off date, repository commit, document revisions, and approving authorities.

Unknown or changed safety-relevant configuration items require reassessment. An unspecified configuration cannot inherit a release decision.

## 3. Argument decomposition

These are argument obligations, not claims that the obligations have been met.

| Claim | Required argument | Principal references | Current status |
|---|---|---|---|
| G1 — Context is adequate | Intended use, environment, people exposed, foreseeable misuse, system boundary, and configuration are defined | HR-SAF-001, HR-SAF-002; future operating concept | OPEN |
| G2 — Hazards are adequately assessed | Hazard identification is sufficiently complete; risk evaluation and acceptance authority are justified | HR-SAF-002; future risk assessment | OPEN |
| G3 — Requirements are controlled | Hazards trace to approved, measurable requirements, design allocation, and verification | HR-SAF-003, HR-SYS-003; future subsystem ICDs and design records | OPEN |
| G4 — Controls are implemented | Credited mechanical, electrical, firmware, software, and procedural controls exist in the identified configuration | HR-SAF-001; future implementation records | OPEN |
| G5 — Fault response is adequate | Fault detection, stop/hold/inhibit, and recovery account for mechanics, support, energy, and human exposure | HR-SAF-004; future hardware evidence | OPEN |
| G6 — Verification is sufficient | Suitable methods meet pre-approved criteria at appropriate evidence levels | HR-SAF-005; future test records | OPEN |
| G7 — Residual risk is controlled | Operating limits, restrictions, maintenance, operator controls, and residual-risk decisions are explicit | HR-SAF-001–005; future operating documents | OPEN |
| G8 — Review and authorization are complete | Competent authorized reviewers accept the argument and exact release scope | Future review and release records | OPEN |

A document describing a proposed control proves only that the proposal was documented. It does not prove implementation or effectiveness.

## 4. Argument strategy and evidence obligations

### G1 — Scope, context, and configuration

Establish the robot/system boundary, operator and external interfaces, intended tasks, normal and abnormal modes, startup/shutdown, transport, setup, charging, maintenance, recovery, environmental conditions, human access, and foreseeable misuse.

**Evidence required:** approved operating concept; configuration baseline; released drawings and BOM; interface/environment definitions; user/task analysis; review records.

**Defeaters:** unknown payload or environment; unbounded human proximity; undocumented configuration changes; mismatch between tested and intended configuration.

### G2 — Hazard completeness and risk evaluation

The 18 scenarios in HR-SAF-002 are preliminary prompts, not proof of completeness. Revisit the hazard process after mechanical, actuator, electrical, battery, sensor, compute, payload, and operating-environment choices are known.

The risk process must identify hazardous situations and sequences; consider exposure, severity, probability, common-cause failures, dependencies, and foreseeable misuse using a reviewed method; distinguish risk before and after controls; document uncertainty and assumptions; and identify the authorized residual-risk decision-maker.

**Evidence required:** approved hazard analysis; traceable risk evaluation; design review; documented assumptions; residual-risk register; authorized acceptance records.

**Defeaters:** unsupported probability estimates; hazards omitted because a proposed feature is assumed to prevent them; unreviewed exposure assumptions; acceptance by an unauthorized person.

### G3 — Requirements and allocation

The 37 HR-SAF-003 requirements are currently PROPOSED. For each requirement, show its hazard trace, approved wording, measurable acceptance criteria, allocation to mechanical/electrical/firmware/software/operator controls, interface dependencies, verification method, evidence, reviewer, and change history.

Coverage in a traceability table is not evidence that a hazard is mitigated. Requirements with TBD allocation, criteria, or verification remain open.

**Evidence required:** approved requirement baseline; allocation matrix; interface specifications; change records; verified traceability report.

### G4 — Control implementation and design integrity

For every credited control, identify its mechanism, implementation location, configuration, dependencies, failure modes, diagnostic capability, and bypass prevention. Consider the complete control path: mechanical support, actuator holding/backdrive/braking, power and stored energy, command and feedback, watchdog independence, emergency-stop hardware, guards, and operator procedures.

Do not credit a control based only on a software state label, UI indicator, simulated component, or unverified supplier assumption. A supervisory architecture does not prove that an independent safety channel exists.

**Evidence required:** released schematics, CAD/drawings, BOM, source and binary identifiers, code review, supplier data, inspection records, implementation tests, and physical inspection as applicable.

**Defeaters:** unanalysed single-point/common-cause dependency; bypass path; unverified wiring or mounting; mismatch between documented and installed configuration.

### G5 — Fault response, stop behavior, and recovery

For each relevant HR-SAF-004 fault family, show detection and diagnostic evidence; response timing justified by analysis; response appropriate to motion and support state; actuator/power/braking/holding/stored-energy consequences; operator indication; latching, isolation, inspection, reset, and separate re-arm conditions; and tests of the exact implementation.

Controlled stop, controlled hold, motion inhibit, emergency stop, power isolation, and torque removal are not interchangeable. Removing torque from all actuators is not presumed safe; maintaining torque is not presumed safe either. The response must be justified against actual mechanics, electrical design, and hazard scenarios.

**Evidence required:** approved fault-response design; circuit and state-transition evidence; fault-injection results; guarded bench and integrated test records; recovery procedure validation.

### G6 — Verification and validation

HR-SAF-005 defines proposed evidence levels E0–E6 and gates V0–V6. For each claim, identify necessary evidence and justify method suitability. Evidence must be configuration-specific, reproducible, valid, and reviewed.

Distinguish document/inspection, software/interface test, analytical, simulation/model correlation, component/bench, integrated restrained-system, and controlled physical-validation evidence. Passing a lower evidence level does not automatically satisfy a higher-level claim. Simulation cannot establish unmodelled physical behavior; a component test cannot prove system behavior.

**Evidence required:** approved test specifications and criteria; raw data; calibration records; test logs; analysis scripts/results; anomaly disposition; reviewer sign-off; exact configuration manifest.

### G7 — Operating envelope and residual risk

Define enforceable, configuration-specific limits using HR-SYS-002 for terrain, slope, surface, obstacles, gaps, environmental exposure, speed, acceleration, gait, foothold, joint, actuator, thermal and power behavior, payload and center of mass, localization/perception/contact health, human exposure, guarding, supervision, maintenance, energy handling, and recovery.

Limits must be supported by released design data and evidence. No numerical operating envelope is established here. Residual risks require rationale, controls, warnings, restrictions, owner, and explicit acceptance authority. An unresolved hazard cannot silently become an operator warning.

**Evidence required:** released operating limits; validated procedures; labels/instructions; maintenance plan; residual-risk register; operator/task validation; authorized acceptance record.

### G8 — Review and authorization

Review must be performed by people with appropriate competence and authority, with independence proportionate to the risk. Reviewers need access to underlying evidence, not summaries alone.

The release decision must identify exact scope/configuration, accepted and open claims, evidence reviewed/excluded, deviations and residual risks, restrictions and review triggers, responsible owners, approving authority, and date. The author or implementer does not automatically have authority to accept residual risk.

## 5. Evidence register

No evidence item is currently credited as proof of implementation or effectiveness.

| Evidence ID | Evidence class | Required content | Current status |
|---|---|---|---|
| EVD-001 | Configuration baseline | Hardware, CAD, BOM, firmware, software, sensors, calibration, payload, environment | NOT_AVAILABLE |
| EVD-002 | Intended use and exposure / ODD | HR-SYS-001 context plus HR-SYS-002 ODD dimensions, terrain taxonomy, parameter register, domain monitoring and release-state distinctions; all quantitative limits remain TBD and review pending | PROPOSED_CONTEXT_ONLY |
| EVD-003 | Approved hazard/risk record | Hazard review, risk method, residual-risk decisions | NOT_AVAILABLE |
| EVD-004 | Approved safety requirements | Approved 37-requirement baseline or controlled successor, allocation, criteria | NOT_AVAILABLE |
| EVD-013 | System requirements and logical interfaces | HR-SYS-003 proposed 35 system requirements and logical interface catalogue; approval, allocation, ICDs, and acceptance criteria outstanding | PROPOSED_CONTEXT_ONLY |
| EVD-005 | Implemented design controls | Schematics, drawings, code/binary, inspection, design review | NOT_AVAILABLE |
| EVD-006 | Fault-response evidence | Detection, stop/hold/inhibit, emergency path, reset, recovery | NOT_AVAILABLE |
| EVD-007 | Software/analytical verification | Reproducible tests, analyses, versions, results, review | NOT_RUN |
| EVD-008 | Simulation/model evidence | Assumptions, scenarios, correlation, limitations, results | NOT_RUN |
| EVD-009 | Component/bench evidence | Instrumented component, protection, thermal, power results | NOT_RUN |
| EVD-010 | Integrated/physical evidence | Restrained integration and separately authorized physical validation | NOT_RUN |
| EVD-011 | Operating/maintenance controls | Limits, procedures, guarding, training, inspection, recovery | NOT_AVAILABLE |
| EVD-012 | Review and release | Findings, closure, residual-risk acceptance, release decision | NOT_AVAILABLE |

Each future evidence item must have a unique ID, title, owner, source location, immutable revision/checksum where practical, configuration applicability, method, date, reviewer, limitations, and linked claims. Missing, stale, corrupted, unreviewed, or configuration-mismatched evidence cannot support a claim.

## 6. Claim and evidence status model

| Status | Meaning |
|---|---|
| OPEN | Argument obligation identified but not completed |
| PROPOSED | Candidate claim/control/evidence approach awaiting approval |
| SUPPORTED | Relevant evidence exists and was reviewed for the stated scope |
| NOT_SUPPORTED | Evidence contradicts or fails to establish the claim |
| BLOCKED | Required input, implementation, method, approval, or evidence unavailable |
| NOT_APPLICABLE | Exclusion justified, scoped, approved, and rationale retained |
| ACCEPTED | Authorized decision-maker accepts the claim for the exact scope |
| SUPERSEDED | Replaced by controlled revision; prior record retained |

SUPPORTED is not equivalent to ACCEPTED; neither alone authorizes operation. G0 may be accepted only by the designated release authority after required subclaims and residual-risk decisions are closed for the exact scope.

**Current status:** G0 and G1–G8 are OPEN / NOT SUBSTANTIATED. Implementation and verification evidence is NOT_AVAILABLE or NOT_RUN. No operational activity is authorized.

## 7. Release gates and prohibited inference

| HR-SAF-005 gate | Minimum safety-case outcome | Does not authorize |
|---|---|---|
| V0 — Hazard/requirement baseline | Scope, hazard process, requirement authority, acceptance governance | Energization or motion |
| V1 — Design/model readiness | Released design inputs, allocated controls, reviewed test readiness | Integrated motion |
| V2 — Software/subsystem verification | Software/subsystem claims supported for exact tested artifacts | Physical robot safety |
| V3 — Simulation/model correlation | Model claims supported within documented fidelity/correlation limits | Unrestrained physical operation |
| V4 — Component/bench readiness | Component limits and bench safeguards supported for defined tests | Whole-robot operation |
| V5 — Integrated restrained-system readiness | Integrated claims supported for restrained configuration and approved procedures | Free locomotion or autonomy |
| V6 — Controlled physical validation | Separately authorized physical activity supported within validated envelope | Operation outside that envelope |

Gate progression is not automatic. A gate may remain BLOCKED or return for corrective work. Passing a gate does not waive the next gate's entry conditions.

**Prohibited inferences:**
- a completed document means a control is implemented;
- a passing software test proves physical safety;
- a successful simulation proves real-terrain stability;
- a working actuator proves the assembled robot is safe;
- a restrained test authorizes free locomotion;
- a limited physical test authorizes autonomous navigation;
- absence of observed failure proves absence of hazard;
- a template or checklist is itself a substantiated safety case.

## 8. Assumptions, dependencies, and defeaters

The argument remains blocked by unresolved inputs including released mechanical geometry/joint limits/structural design/mass properties/collision envelope; selected actuators/drivers/power/protection/stored-energy/emergency-stop architecture; sensor/compute/firmware/communications/watchdog/timing architecture; calibrated contact/localization/perception and degraded-state behavior; payload/terrain/environment/human-exposure envelope; approved risk method, acceptance criteria, competent reviewers, and release authority.

Reassess the argument after any safety-relevant hardware, software, firmware, calibration, payload, configuration, environment, or intended-use change; new hazard, incident, near miss, anomaly, or contradictory evidence; invalid test method/instrument; provenance/configuration failure; control bypass; supplier change; or change in applicable law, regulation, standard, or organizational policy.

## 9. Change control

Maintain a claim-to-hazard-to-requirement-to-control-to-evidence chain. Each revision records changed claims/assumptions/evidence/scope, reason and source, impact on hazards/requirements/design/prior tests, required re-analysis/re-test/re-approval, author, reviewer, approval state, date, and repository commit.

Do not delete or overwrite failed, superseded, or contradictory evidence. Preserve history and link corrective actions to affected claims. A document update must not silently promote claim or evidence status.

## 10. Current engineering conclusion

HR-SAF-006 establishes a proposed structure for a future, configuration-specific safety case. It connects the preliminary hazard register, proposed requirements, architecture, fault-response matrix, verification/validation plan, and system context to an explicit argument and evidence framework. HR-SYS-001 provides a draft intended-use and exposure baseline, HR-SYS-002 provides the proposed ODD and operating-envelope framework, and HR-SYS-003 provides proposed system requirements and logical interface contracts. None is an approved operating envelope, allocated implementation specification, or released ICD.

**No safety claim is currently substantiated.** G0 and G1–G8 remain OPEN / NOT SUBSTANTIATED; implementation and verification evidence is NOT_AVAILABLE or NOT_RUN. No hazard risk has been formally accepted, no safety control is credited as implemented or effective, and no operational release is authorized.

This document does not authorize fabrication, energization, actuator motion, bench testing, integrated testing, physical validation, human-proximate operation, or autonomous navigation.

## 11. Related documents

- [HR-SAF-001 — Safety Architecture and Supervisory Control](HR-SAF-001-safety-architecture.md)
- [HR-SAF-002 — Preliminary Hazard Analysis](HR-SAF-002-preliminary-hazard-analysis.md)
- [HR-SAF-003 — Preliminary Safety Requirements and Traceability](HR-SAF-003-safety-requirements-traceability.md)
- [HR-SAF-004 — Fault Response and Recovery Matrix](HR-SAF-004-fault-response-recovery-matrix.md)
- [HR-SAF-005 — Safety Verification and Validation Plan](HR-SAF-005-safety-verification-validation-plan.md)
- [HR-SYS-001 — Intended Use, Operational Concept and Exposure Definition](../system/HR-SYS-001-intended-use-operational-concept-exposure-definition.md)
- [HR-SYS-002 — Operational Design Domain and Operating Envelope](../system/HR-SYS-002-operational-design-domain-operating-envelope.md)
- [HR-SYS-003 — System Requirements and Interface Definition](../system/HR-SYS-003-system-requirements-and-interface-definition.md)
- [Locomotion Architecture](../locomotion/README.md)
- [Autonomous Navigation Architecture](../navigation/HR-NAV-001-autonomous-navigation.md)
- [Localization and Sensor Fusion](../navigation/HR-NAV-002-localization-sensor-fusion.md)
- [Perception and Environment Mapping](../navigation/HR-NAV-003-perception-environment-mapping.md)
