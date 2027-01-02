# Safety Engineering Documents

**Revision:** 0.4-draft  
**Date:** 2027-01-02  
**Status:** Preliminary safety architecture, hazard identification, requirements, fault-response analysis, verification planning, and safety-case structure; no safety control is implemented, tested, or physically validated.

## Document map

| ID | Document | Scope | Status |
|---|---|---|---|
| HR-SAF-001 | [Safety Architecture and Supervisory Control](HR-SAF-001-safety-architecture.md) | Motion authorization, state machine, command validation, fault response, emergency stop, watchdogs, and recovery | Proposed |
| HR-SAF-002 | [Preliminary Hazard Analysis](HR-SAF-002-preliminary-hazard-analysis.md) | System-level hazard register, candidate controls, detection/response concepts, verification evidence, and risk-assessment workflow | Preliminary; risk not yet ranked |
| HR-SAF-003 | [Preliminary Safety Requirements and Traceability](HR-SAF-003-safety-requirements-traceability.md) | 37 proposed system-level safety requirements, hazard-to-requirement coverage, allocation, verification, and change-control workflow | Proposed; none approved or verified |
| HR-SAF-004 | [Fault Response and Recovery Matrix](HR-SAF-004-fault-response-recovery-matrix.md) | Fault-family triggers, supervisory responses, command/actuator/power considerations, latching, recovery, and verification evidence | Proposed; no response implemented or validated |
| HR-SAF-005 | [Safety Verification and Validation Plan](HR-SAF-005-safety-verification-validation-plan.md) | Evidence levels, staged verification gates, mapping of 37 requirements, 12 proposed verification cases, test safety, instrumentation, and result control | Proposed plan; all activities NOT_RUN |
| HR-SAF-006 | [Safety Case and Evidence Argument](HR-SAF-006-safety-case-evidence-argument.md) | Configuration-specific top-level claim, argument decomposition, evidence register, claim status, release gates, defeaters, and change control | Proposed framework; claims not substantiated |

## Engineering boundary

This document set is preliminary engineering work, not a completed machinery risk assessment, certified functional-safety design, or claim of compliance with a safety standard. No emergency-stop circuit, safety controller, watchdog, actuator inhibit, fault response, or verification activity has been implemented or validated.

The HR-SAF-002 hazard register intentionally assigns no severity, likelihood, risk score, or acceptable-risk threshold while the physical design, energy sources, operating environment, payload, and exposure conditions remain undefined. Candidate controls are not credited as existing or effective safeguards.

The physical response to a fault must be based on the selected mechanics, actuators, power system, support state, and hazard analysis. Removing actuator torque is not assumed to be universally safe.

## Shared rules

- Safety authority is independent of navigation and locomotion permission.
- Unknown, stale, invalid, or incompatible inputs are not treated as healthy.
- Critical faults require deliberate reset and re-arm; reboot or reconnection cannot automatically resume motion.
- Prefer inherently safer design and engineering safeguards; software monitoring and procedures do not automatically replace physical protection.
- Proposed, specified, implemented, tested, simulated, and physically validated are distinct evidence states.
- Numeric thresholds, risk rankings, hardware decisions, and compliance claims require traceable evidence and review.
- Fault responses must account for support, actuator holding/backdrive/braking, stored energy, electrical isolation, and human exposure; no universal torque-off or torque-on response is assumed.
- Verification results must identify exact configuration, pre-approved criteria, method, evidence level, limitations, and reviewer; NOT_RUN, BLOCKED, INCONCLUSIVE, FAIL, and PASS remain distinct.

## Requirements, fault-response, and verification baseline

HR-SAF-003 translates the preliminary hazard register into 37 proposed requirements. All remain PROPOSED; they are not approved, allocated to selected hardware/software, implemented, verified, or released. The hazard-to-requirement matrix is a coverage index, not proof of mitigation.

HR-SAF-004 organizes preliminary fault-family responses and recovery conditions against the hazard and requirement baselines. All responses remain PROPOSED and require reconciliation with selected hardware, released mechanical geometry, electrical architecture, and reviewed risk assessment before implementation.

HR-SAF-005 defines a proposed staged verification and validation strategy, an initial method/evidence-level mapping for the 37 requirements, and 12 proposed verification cases. All activities are NOT_RUN. The plan does not authorize energization, motion, physical testing, autonomous operation, or fabrication release.

HR-SAF-006 defines a proposed safety-case structure linking scope, hazards, requirements, implemented controls, fault responses, verification evidence, operating limits, residual-risk decisions, and release authorization. G0 and G1–G8 remain OPEN / NOT SUBSTANTIATED; no implementation or verification evidence is credited and no operational release is authorized.

HR-SYS-001 records the proposed intended-use and operational-context baseline, including lifecycle activities, candidate modes, user roles, human exposure, terrain/environment categories, and foreseeable misuse. HR-SYS-002 defines the proposed ODD and operating-envelope framework, distinguishing candidate screening, verified capability, and authorized operation. HR-SYS-003 defines proposed system requirements and logical interface boundaries. Quantitative limits remain TBD; no system requirement is approved and no interface is released.

## Related documents

- [System context documents](../system/README.md)
- [HR-SYS-001 — Intended Use, Operational Concept and Exposure Definition](../system/HR-SYS-001-intended-use-operational-concept-exposure-definition.md)
- [HR-SYS-002 — Operational Design Domain and Operating Envelope](../system/HR-SYS-002-operational-design-domain-operating-envelope.md)
- [HR-SYS-003 — System Requirements and Interface Definition](../system/HR-SYS-003-system-requirements-and-interface-definition.md)
- [Project plan](../project-plan.md)
- [Software architecture](../architecture/software-architecture.md)
- [Locomotion architecture](../locomotion/README.md)
- [Navigation architecture](../navigation/README.md)
- [Irregular-terrain mission requirements](../mechanical-design/irregular-terrain-requirements.md)
