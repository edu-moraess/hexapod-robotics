# Locomotion Architecture

**Document set:** HR-LOC-001 through HR-LOC-005  
**Revision:** 0.1-draft  
**Date:** 2027-01-02  
**Status:** Proposed architecture; not reviewed, implemented, simulated, or validated.

## Purpose and relationship to the project plan

This document set records the locomotion concepts developed during the engineering discussion on 2027-01-02. It is a traceable design baseline for later review and implementation. It does not supersede the existing Phase 1 mechanical analyses, preliminary stability analysis, or irregular-terrain requirements.

The repository project plan currently identifies Phase 1 as the only active phase. These documents therefore record candidate architecture for later gait, stability, and control work; they do not change the approved project phase or claim Phase 3 completion.

## Document map

| ID | Module | Responsibility | Status |
|---|---|---|---|
| HR-LOC-001 | Gait Planner | Phase scheduling, stance/swing trajectories, six-leg coordination | Proposed |
| HR-LOC-002 | Adaptive Gait Selector | Select a candidate gait under operating constraints | Proposed |
| HR-LOC-003 | Stability and Support Estimator | Contact geometry and stability indicators | Proposed |
| HR-LOC-004 | Terrain Adaptation | Terrain representation and foothold evaluation | Proposed |
| HR-LOC-005 | Whole-Body Motion Controller | Coordinate body pose and all leg references | Proposed |

## System boundary

The locomotion subsystem consumes desired body motion, estimated body state and uncertainty, leg/joint state, contact estimates, terrain observations, released mechanical/kinematic constraints, and safety permissions.

It produces candidate body and foot/joint references with explicit feasibility and rejection information. It does not bypass the actuator-control layer or safety supervisor.

## Cross-cutting engineering rules

1. **No fabricated geometry:** link lengths, attachment coordinates, joint limits, foot dimensions, body envelope, mass, centre of mass, actuator limits, and terrain limits remain unresolved until supported by project evidence.
2. **No implicit 18-DOF freeze:** the 18-DOF yaw-pitch-pitch configuration is a working reference candidate, not a released mechanical architecture. Interfaces remain parameterized until the Phase 1 decision gate.
3. **No false stability guarantee:** a support polygon is a limited geometric indicator. Contact-force feasibility, friction, actuator limits, dynamic effects, impact, compliance, and uncertainty require separate treatment.
4. **No assumed contact:** a commanded touchdown is not confirmed contact.
5. **No unsafe clamping:** unreachable footholds and invalid joint targets must be rejected or explicitly replanned, never silently clipped into a different command.
6. **Time and frames are mandatory:** every state, observation, and reference identifies coordinate frame, timestamp, units, validity, and uncertainty/confidence.
7. **Safety remains supervisory and independent:** locomotion may request motion but cannot override safety interlocks.
8. **Evidence labels are distinct:** proposed, specified, implemented, tested, simulated, and physically validated are different states.

## Coordinate convention

Working body-frame convention:
- +X: forward;
- +Y: left;
- +Z: upward.

Current leg identifiers: FL, FR, ML, MR, RL, RR. Exact mounting transforms and joint-axis geometry must come from the approved mechanical/CAD definition before numerical gait execution.

## Interface principles

Use typed, versioned data contracts. At minimum, interfaces carry schema version, frame, SI units, timestamp, maximum data age, validity, confidence/uncertainty, sequence identifier, explicit status, and rejection reason.

## Dependencies and gates

- **Mechanical Phase 1:** released geometry, joint topology, attachment frames, mass properties, actuator envelope, and terrain mission envelope.
- **Kinematics Phase 2:** verified FK/IK, frame transforms, joint limits, singularity handling, collision checks, and unreachable-target behavior.
- **Gait/stability Phase 3:** trajectory continuity, support/contact analysis, gait comparison, and transition verification.
- **Simulation Phase 4:** versioned model with masses, inertias, contacts, friction, solver configuration, and reproducible scenarios.
- **Firmware/sensing Phases 5–6:** target timing, actuator/sensor interfaces, fault handling, calibration, and hardware evidence.

## Related existing documents

- [Project plan](../project-plan.md)
- [Phase 1 overview](../mechanical-design/phase-1-overview.md)
- [Preliminary stability analysis](../mechanical-design/stability-preliminary-analysis.md)
- [Irregular-terrain mission requirements](../mechanical-design/irregular-terrain-requirements.md)
- [Software architecture](../architecture/software-architecture.md)
- [Safety architecture](../safety/HR-SAF-001-safety-architecture.md)

## Open decisions

Final actuator topology; leg attachment and joint-axis transforms; gait duty factor and phase offsets; contact sensing/estimation; terrain sensing suite and map resolution; centre-of-mass provenance and uncertainty; stability/traversability thresholds; control frequency, communication transport, and compute platform; recovery policy after missed contact, localization loss, or actuator fault.

No numeric performance limits are approved by this document set.
