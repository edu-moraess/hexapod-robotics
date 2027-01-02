# Safety Engineering Documents

**Revision:** 0.2-draft  
**Date:** 2027-01-02  
**Status:** Preliminary safety architecture and hazard identification; no safety control is implemented, tested, or physically validated.

## Document map

| ID | Document | Scope | Status |
|---|---|---|---|
| HR-SAF-001 | [Safety Architecture and Supervisory Control](HR-SAF-001-safety-architecture.md) | Motion authorization, state machine, command validation, fault response, emergency stop, watchdogs, and recovery | Proposed |
| HR-SAF-002 | [Preliminary Hazard Analysis](HR-SAF-002-preliminary-hazard-analysis.md) | System-level hazard register, candidate controls, detection/response concepts, verification evidence, and risk-assessment workflow | Preliminary; risk not yet ranked |
| HR-SAF-003 | [Preliminary Safety Requirements and Traceability](HR-SAF-003-safety-requirements-traceability.md) | 37 proposed system-level safety requirements, hazard-to-requirement coverage, allocation, verification, and change-control workflow | Proposed; none approved or verified |

## Engineering boundary

This document set is preliminary engineering work, not a completed machinery risk assessment, certified functional-safety design, or claim of compliance with a safety standard. No emergency-stop circuit, safety controller, watchdog, actuator inhibit, or fault response has been implemented or validated.

The HR-SAF-002 hazard register intentionally assigns no severity, likelihood, risk score, or acceptable-risk threshold while the physical design, energy sources, operating environment, payload, and exposure conditions remain undefined. Candidate controls are not credited as existing or effective safeguards.

The physical response to a fault must be based on the selected mechanics, actuators, power system, support state, and hazard analysis. Removing actuator torque is not assumed to be universally safe.

## Shared rules

- Safety authority is independent of navigation and locomotion permission.
- Unknown, stale, invalid, or incompatible inputs are not treated as healthy.
- Critical faults require deliberate reset and re-arm; reboot or reconnection cannot automatically resume motion.
- Prefer inherently safer design and engineering safeguards; software monitoring and procedures do not automatically replace physical protection.
- Proposed, specified, implemented, tested, simulated, and physically validated are distinct evidence states.
- Numeric thresholds, risk rankings, hardware decisions, and compliance claims require traceable evidence and review.

## Requirements baseline

HR-SAF-003 translates the preliminary hazard register into proposed requirements. All 37 requirements remain PROPOSED; they are not approved, allocated to selected hardware/software, implemented, verified, or released. The hazard-to-requirement matrix is a coverage index, not proof of mitigation.

## Related documents

- [Project plan](../project-plan.md)
- [Software architecture](../architecture/software-architecture.md)
- [Locomotion architecture](../locomotion/README.md)
- [Navigation architecture](../navigation/README.md)
- [Irregular-terrain mission requirements](../mechanical-design/irregular-terrain-requirements.md)
