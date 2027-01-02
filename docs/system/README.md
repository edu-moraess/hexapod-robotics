# System Context Documents

**Revision:** 0.1-draft  
**Date:** 2027-01-02  
**Status:** Preliminary system-context documentation; intended-use and exposure inputs remain partially unresolved.

## Document map

| ID | Document | Scope | Status |
|---|---|---|---|
| HR-SYS-001 | [Intended Use, Operational Concept and Exposure Definition](HR-SYS-001-intended-use-operational-concept-exposure-definition.md) | Mission intent, system boundary, lifecycle activities, candidate modes, user roles, human exposure, terrain/environment, foreseeable misuse, and open operating decisions | Proposed context baseline; review pending |
| HR-SYS-002 | [Operational Design Domain and Operating Envelope](HR-SYS-002-operational-design-domain-operating-envelope.md) | ODD dimensions, terrain taxonomy, candidate simulation cases, robot-dependent constraints, operating-envelope parameter register, monitoring, evidence and release progression | Proposed framework; quantitative limits TBD; no operating permission released |
| HR-SYS-003 | [System Requirements and Interface Definition](HR-SYS-003-system-requirements-and-interface-definition.md) | 35 proposed system requirements and logical mechanical, electrical, actuation, software, sensing, navigation, safety, operator, and lifecycle interface contracts | Proposed baseline; no requirements approved or interfaces released |

## Engineering boundary

The current mission intent is six-legged ground locomotion over uneven terrain. This does not define a quantified capability or authorize operation. The initial scope excludes wall/ceiling/near-vertical climbing and flight. HR-SYS-002 distinguishes mission intent, candidate engineering envelope, verified capability, and authorized operating envelope; all quantitative limits remain TBD. HR-SYS-003 defines proposed system requirements and logical interface boundaries without selecting hardware or releasing ICDs.

This document set does not supersede the Phase 1 project plan, mechanical requirements, or safety documents. Context statements and proposed system requirements must be reconciled with those sources and reviewed before they are used as approved requirements or risk assumptions.

## Related documents

- [Project plan](../project-plan.md)
- [Irregular-terrain mission requirements](../mechanical-design/irregular-terrain-requirements.md)
- [Locomotion architecture](../locomotion/README.md)
- [Navigation architecture](../navigation/README.md)
- [Safety engineering documents](../safety/README.md)
