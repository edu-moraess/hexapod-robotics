# HR-ACT-001 — Actuation and Transmission Architecture

**Revision:** 0.1-draft  
**Date:** 2027-01-02  
**Status:** Proposed architecture and qualification framework. No actuator, motor, gearbox, transmission, driver, power stage, or supplier part is selected or approved.

## 1. Purpose

Define the engineering framework for selecting and integrating the actuators and transmissions for the working-reference hexapod architecture. The document converts the existing kinematic and torque-analysis contracts into a traceable component-selection process.

The working reference is Candidate C: three nominal actuated joints per leg (yaw-pitch-pitch), six legs, and 18 candidate actuated axes. This remains a working reference, not a released or frozen topology. The physical distal foot-adjacent junction remains unresolved and is not assigned an additional actuator or degree of freedom.

This document does not select servo motors, BLDC motors, gearboxes, belts, screws, harmonic drives, smart servos, or any other technology. It does not establish numeric torque, speed, voltage, current, thermal, backlash, life, or payload requirements.

## 2. Design inputs and dependencies

Actuator selection is blocked until the following controlled inputs exist:

| Input | Governing source | Current disposition |
|---|---|---|
| Joint axes, origins, zero references and travel | HR-MEC-003 | UNKNOWN / not released |
| Link lengths, envelopes and mass properties | HR-MEC-003 / CAD | UNKNOWN / not released |
| Structural joint support and load path | HR-MEC-002 / HR-MEC-004 | Decomposition and method documented; no released design |
| Static, dynamic and transient joint effort | Torque Analysis + instantiated load cases | Method documented; no numeric project results |
| Operating speed, acceleration and gait duty | Locomotion requirements / motion profile | TBD |
| Thermal environment and cooling | HR-SYS-001/002, electrical architecture | TBD |
| Power source, bus voltage and current budget | Electrical architecture (future) | TBD |
| Control interface, feedback and safety behavior | HR-SYS-003 / HR-SAF-001..006 | Logical requirements proposed; hardware interface unselected |
| Manufacturing, service and cost constraints | Project owner decision | TBD |

Do not choose an actuator from a stall-torque headline or a visual size estimate. If a required input is unavailable, retain the relevant decision as OPEN / BLOCKED.

## 3. Joint-level actuation functions

For each leg (i \in \{FL,FR,ML,MR,RL,RR\}\), the working-reference joints are:

| Joint | Nominal motion | Primary actuation questions |
|---|---|---|
| J1 — yaw | Rotate the leg about its body-relative yaw axis | Required angular range, inertia, cable routing, radial/moment support, collision and sealing |
| J2 — proximal pitch | Raise/lower and position the proximal leg link | Gravity and contact torque, high duty-cycle holding, output support, thermal limits |
| J3 — distal pitch | Position the distal link and foot | Peak contact/touchdown effort, speed, impact isolation, backlash and distal packaging |

The joint labels and motion roles describe the current kinematic model. Actual axis placement, joint order, physical zero, travel limits and transmission arrangement require source-geometry reconciliation.

## 4. Actuator architecture decomposition

Each actuated axis is a subsystem consisting of:

1. Prime mover (motor or integrated actuator).
2. Transmission/reduction stage, if used.
3. Output shaft, hub or coupling.
4. Independent structural support where required (shaft, bearings, housing, brackets).
5. Position/velocity feedback and any required current/temperature sensing.
6. Motor driver or integrated drive electronics.
7. Power and signal wiring, connectors, strain relief and moving cable path.
8. Mechanical stops and overload-protection features where justified.
9. Thermal path and environmental protection.
10. Configuration identity, calibration data, fault reporting and maintenance access.

A servo spline, motor shaft or gearbox output must not automatically be treated as the structural bearing for the complete leg. Structural reactions must be routed through components whose radial, axial and moment ratings are supported by the exact manufacturer data and design calculation.

## 5. Technology trade space — no selection

Candidate technologies may include:

- **Integrated hobby/RC servos:** compact packaging and simple command interfaces may be attractive for early prototypes; continuous torque, thermal behavior, feedback accuracy, backlash, gear life, output-shaft side-load limits and safety behavior require exact-part qualification.
- **Smart servos / integrated geared actuators:** may combine motor, reduction, feedback and communications; evaluate continuous/peak curves, thermal derating, protocol reliability, fault modes, mechanical output ratings, serviceability and vendor lock-in.
- **DC/BLDC motor with external gearbox and encoder:** allows independent selection of motor, transmission and feedback; adds packaging, control, wiring, calibration and integration work.
- **Direct-drive or low-ratio BLDC:** may reduce gearbox backlash but can increase motor size, current and thermal burden; feasibility depends on joint torque/speed and packaging.
- **Belt, spur/planetary, worm, harmonic/cycloidal or other reduction stages:** compare efficiency, backlash, compliance, shock capacity, lubrication, wear, manufacturability, mass, cost and backdrivability for the actual load case.

This is a neutral option set, not a recommendation. Technology choice must be made per joint only after requirements and interfaces are controlled. Different joints may legitimately use different actuation architectures.

## 6. Required actuator performance definition

For each joint, define a requirement envelope rather than a single torque number:

- continuous torque versus speed and ambient temperature;
- peak torque versus duration, repetition rate and recovery time;
- torque-speed curve at the actual supply voltage;
- angular speed, acceleration and position range;
- reflected inertia and allowable load inertia;
- output backlash, compliance, resolution, repeatability and accuracy;
- radial, axial and overturning-moment limits at the output;
- thermal resistance, temperature sensing, derating and shutdown behavior;
- current draw at holding, moving, peak and fault conditions;
- efficiency across torque/speed range;
- gear/transmission life, wear, lubrication and maintenance interval;
- feedback type, update rate, latency, calibration and failure detection;
- command interface, electrical levels, protocol and configuration;
- ingress protection and environmental operating limits;
- mass, envelope, mounting pattern and cable exit;
- supplier traceability, revision, authenticity, warranty and availability.

Every rating must be linked to an exact manufacturer, model, revision and source. Conditions and test methods must be recorded. A stall rating is not a continuous rating; a peak rating without a duration/repetition envelope is incomplete.

## 7. Torque, speed and reduction mapping

The existing [Preliminary Torque and Load Analysis](torque-analysis.md) governs the whole-robot contact-force and inverse-dynamics formulation. HR-ACT-001 defines how its joint-level outputs are to be translated into actuator requirements.

For an ideal reduction ratio (N = \omega_m/\omega_j), with motor-side speed (omega_m), joint speed (omega_j), motor torque (	au_m), and forward efficiency (eta):

`omega_j = omega_m / N`

`tau_j,available = eta * N * tau_m`

These are idealized steady-direction relations. Real transmission selection must include direction-dependent efficiency, friction, backlash, compliance, thermal limits, peak duration, inertia and manufacturer-defined operating conditions. Do not assume the same efficiency in motoring and backdriving.

For a candidate motor/gearbox pair, map the complete required joint trajectory ((q, \dot q, \ddot q, \tau)) into motor-side speed, torque and power, including gearbox and motor losses. Check continuous and transient envelopes over the full duty cycle, not only the worst static pose.

Mechanical power at the joint is (P_j=\tau_j\dot q_j). Near-zero-speed holding can require substantial torque while mechanical output power is near zero; motor copper losses and thermal limits still matter. Regenerative/braking behavior and energy return must be addressed in the electrical architecture rather than assumed.

No numeric mapping is possible until joint geometry, load cases, mass properties, gait profiles and actuator data are released.

## 8. Structural support and transmission integration

Each joint package shall have a controlled interface definition covering:

- body/link attachment datums and fastener pattern;
- output axis and rotation direction;
- shaft, bearing and housing arrangement;
- radial, axial and moment load path;
- actuator mounting and reaction torque path;
- mechanical travel stops and collision envelope;
- allowable backlash and elastic deflection;
- cable exit, bend radius and full-motion routing;
- thermal path and access for inspection/replacement;
- assembly, alignment, preload and calibration procedure.

The gearbox or actuator output may carry only those structural loads explicitly permitted by its supplier rating and supported by calculation. If independent bearings are used, their spacing, fits, preload, lubrication and housing stiffness must be designed as a system.

## 9. Control, feedback and safety interfaces

The actuator subsystem shall expose, as applicable:

- timestamped commanded position/velocity/effort and operating mode;
- measured position/velocity and available effort/current/temperature;
- validity, freshness, sequence and configuration identifiers;
- actuator enable/disable and fault state;
- overcurrent, overtemperature, undervoltage, communication and tracking-error diagnostics;
- limits and saturation status;
- calibration and firmware identity.

The final interface must be consistent with HR-SYS-003 and HR-SAF-001. The safety supervisor remains authoritative for motion authorization and fault response. A communication timeout, stale command, invalid feedback or reboot must not silently resume motion. The safe response cannot be defined as universal torque removal; it depends on support state, mechanics, energy storage and the hazard analysis.

No bus, protocol, connector, voltage, driver, watchdog threshold or safety-rated capability is selected here.

## 10. Proposed actuator requirements

All requirements below are **PROPOSED** and require review, allocation and approval.

| ID | Proposed requirement | Verification intent |
|---|---|---|
| ACT-REQ-001 | Each actuated joint shall have a traceable torque-speed-duty requirement envelope derived from instantiated load cases and gait trajectories. | Analysis and requirement trace |
| ACT-REQ-002 | Continuous and peak ratings shall be distinguished, including duration, repetition, ambient conditions and thermal recovery. | Supplier data review and characterization |
| ACT-REQ-003 | The actuator/transmission shall meet the approved joint motion range, speed and acceleration requirements. | Kinematic/dynamic analysis and bench test |
| ACT-REQ-004 | Output backlash, compliance, resolution and repeatability shall be bounded by approved locomotion and control tolerances. | Datasheet review and measurement |
| ACT-REQ-005 | Structural radial, axial and moment loads shall be carried only within verified output/support ratings. | Load calculation and inspection |
| ACT-REQ-006 | Actuator and transmission thermal behavior shall remain within approved limits over the defined duty cycle and environment. | Thermal analysis and instrumented test |
| ACT-REQ-007 | Electrical current and power demand shall be compatible with the approved power architecture under continuous, peak and fault conditions. | Electrical analysis and test |
| ACT-REQ-008 | Feedback shall provide sufficient validity, freshness and diagnostic information for the allocated control and safety functions. | Interface review and fault injection |
| ACT-REQ-009 | Loss of command, feedback, power integrity or actuator health shall produce a defined fault indication and safety-supervised response. | Software/bench fault tests |
| ACT-REQ-010 | Mechanical travel, hard stops and collision clearances shall be defined from released geometry and verified over the full joint range. | CAD/analysis and inspection |
| ACT-REQ-011 | Moving cables and connectors shall remain within approved bend, strain, retention and clearance limits throughout motion. | CAD sweep and endurance inspection |
| ACT-REQ-012 | Each selected actuator/transmission shall have exact part/revision, supplier evidence and configuration traceability. | Procurement and configuration audit |
| ACT-REQ-013 | Actuator replacement and calibration shall be possible using documented procedures without bypassing safety interlocks. | Maintenance demonstration |
| ACT-REQ-014 | Changes to actuator, gearbox, firmware, transmission ratio or mounting shall trigger load, thermal, control and safety impact review. | Change-control audit |

## 11. Selection and qualification workflow

1. Freeze the applicable joint requirement envelope only after geometry and load-case inputs are released.
2. Identify candidate products and exact supplier part/revision.
3. Reject candidates lacking traceable continuous/peak, speed, thermal or output-load data needed by the application.
4. Map motor and transmission curves into joint coordinates, including losses and duty cycle.
5. Check output structural loads independently from motor torque capability.
6. Check package, travel, hard stops, collision, cable routing and service access.
7. Check feedback, protocol, timing, fault reporting and safety-supervisor integration.
8. Estimate system-level mass, power, wiring, thermal and cost impacts.
9. Perform sensitivity analysis for uncertainty and derating.
10. Review supplier documentation and characterize uncertain properties on a controlled bench only after an approved test-safety plan exists.
11. Record decision rationale, rejected candidates, evidence, limitations and reviewer.
12. Release the exact actuator/transmission configuration with interfaces and acceptance criteria.

A supplier catalogue match is a candidate, not a qualified component. A bench result applies only to the tested part/lot, setup and conditions.

## 12. Current status and blockers

| Item | Status |
|---|---|
| Working-reference joint functions | Specified conceptually for Candidate C |
| Exact joint geometry and travel | UNKNOWN |
| Required torque/speed/duty envelopes | BLOCKED — load cases and motion profile not instantiated |
| Actuator technology | NOT SELECTED |
| Exact actuator/gearbox models | NONE |
| Transmission ratios and efficiencies | UNKNOWN |
| Structural shaft/bearing support | Not designed/released |
| Drivers, bus, connectors and power stage | NOT SELECTED |
| Feedback and communication protocol | NOT SELECTED |
| Thermal characterization | NOT RUN |
| Bench characterization | NOT RUN / NOT AUTHORIZED |
| Procurement or integration release | NOT APPROVED |

## 13. Related documents

- [HR-MEC-002 — Mechanical Architecture and Design Decomposition](HR-MEC-002-mechanical-architecture-and-design-decomposition.md)
- [HR-MEC-003 — Geometry, Joint and Datum Definition Register](HR-MEC-003-geometry-joint-and-datum-definition-register.md)
- [HR-MEC-004 — Material Selection and Preliminary Structural Sizing Basis](HR-MEC-004-material-selection-and-structural-sizing-basis.md)
- [Preliminary Torque and Load Analysis](torque-analysis.md)
- [Mechanical Load-Case Input Register](load-case-input-register.md)
- [Mass and Power Budget](mass-and-power-budget.md)
- [HR-SYS-003 — System Requirements and Interface Definition](../system/HR-SYS-003-system-requirements-and-interface-definition.md)
- [Safety Engineering Documents](../safety/README.md)
- [Project Plan](../project-plan.md)

## 14. Conclusion

HR-ACT-001 defines the actuator/transmission subsystem, required performance data, torque-speed mapping, structural support interfaces, control/safety contracts, proposed requirements and selection workflow.

**Actuator technology selected:** NONE.  
**Exact actuator or gearbox selected:** NONE.  
**Torque/speed/duty envelope released:** NONE.  
**Transmission ratio or efficiency approved:** NONE.  
**Electrical interface or bus selected:** NONE.  
**Bench characterization or qualification performed:** NONE.

Phase 1 remains in progress. This document does not authorize procurement, fabrication, energization, physical testing, robot operation or release of the 18-DOF architecture.
