# Navigation Engineering Documents

**Revision:** 0.1-draft  
**Date:** 2027-01-02  
**Status:** Document index; all listed navigation architecture remains proposed.

| ID | Document | Scope | Status |
|---|---|---|---|
| HR-NAV-001 | [Autonomous Navigation Architecture](HR-NAV-001-autonomous-navigation.md) | Mission management, global/local planning, navigation interfaces | Proposed |
| HR-NAV-002 | [Localization and Sensor Fusion](HR-NAV-002-localization-sensor-fusion.md) | State estimation, leg odometry, IMU fusion, uncertainty and health | Proposed |
| HR-NAV-003 | [Perception and Environment Mapping](HR-NAV-003-perception-environment-mapping.md) | Occupancy, elevation, terrain interpretation, traversability, map lifecycle and interfaces | Proposed |

## Engineering boundary

These documents define candidate architecture and interface requirements only. They do not claim sensors have been selected or installed, localization code exists, SLAM is operational, or navigation has been simulated or validated.

The repository's current project plan remains authoritative for phase status. Navigation implementation depends on released mechanical/kinematic geometry, defined sensing hardware and calibration, and reproducible simulation scenarios.

## Shared conventions

The working body frame is +X forward, +Y left, +Z up. Each estimator input/output must additionally declare its own frame, timestamp, units, calibration identity, validity, and uncertainty. A sensor frame must never be silently assumed to coincide with the body frame.

## Related documents

- [Software architecture](../architecture/software-architecture.md)
- [Phase 1 mechanical overview](../mechanical-design/phase-1-overview.md)
- [Irregular-terrain requirements](../mechanical-design/irregular-terrain-requirements.md)
- [Locomotion architecture](../locomotion/README.md)
- [Safety architecture](../safety/HR-SAF-001-safety-architecture.md)
