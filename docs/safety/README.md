# Safety Engineering Documents

**Revision:** 0.1-draft  
**Date:** 2027-01-02  
**Status:** Proposed safety architecture; not implemented, tested, or physically validated.

## Document map

| ID | Document | Scope | Status |
|---|---|---|---|
| HR-SAF-001 | [Safety Architecture and Supervisory Control](HR-SAF-001-safety-architecture.md) | Motion authorization, state machine, command validation, fault response, emergency stop, watchdogs, and recovery | Proposed |

## Engineering boundary

This document set is preliminary architecture, not a certified functional-safety design, formal hazard analysis, or claim of compliance with a safety standard. No emergency-stop circuit, safety controller, watchdog, actuator inhibit, or fault response has been implemented or validated.

The physical response to a fault must be based on the selected mechanics, actuators, power system, support state, and hazard analysis. Removing actuator torque is not assumed to be universally safe.

## Shared rules

- Safety authority is independent of navigation and locomotion permission.
- Unknown, stale, invalid, or incompatible inputs are not treated as healthy.
- Critical faults require deliberate reset and re-arm; reboot or reconnection cannot automatically resume motion.
- Proposed, specified, implemented, tested, simulated, and physically validated are distinct evidence states.
- Numeric thresholds and hardware decisions remain open until supported by released design data.

## Related documents

- [Project plan](../project-plan.md)
- [Software architecture](../architecture/software-architecture.md)
- [Locomotion architecture](../locomotion/README.md)
- [Navigation architecture](../navigation/README.md)
- [Irregular-terrain mission requirements](../mechanical-design/irregular-terrain-requirements.md)
