# HR-SYS-001 — Intended Use, Operational Concept and Exposure Definition

**Revision:** 0.1-draft  
**Date:** 2027-01-02  
**Status:** Proposed system-context baseline for review. Intended-use boundaries are partially established; operating envelope, users, exposure conditions, and operational authorization remain TBD.

## 1. Purpose

Define the intended mission, system boundary, operating concept, lifecycle activities, foreseeable misuse, and human/environmental exposure questions that must be resolved before the project can establish a defensible risk assessment and configuration-specific safety case.

This document is a system-context baseline. It is not a user manual, released operating procedure, performance specification, risk assessment, or authorization to build, energize, move, or operate the robot.

## 2. Source-backed mission intent

The project currently describes an initial mission of **walking over uneven ground using a six-legged mobile robot**.

The existing irregular-terrain mission requirements explicitly exclude wall climbing, ceiling climbing, near-vertical-surface climbing, and aerial/flight capability from the initial release scope. They also state that "uneven ground" is a mission category, not a quantified capability.

The following remain unapproved or TBD: obstacle height, gap width, slope and cross-slope, terrain roughness, friction, speed, payload, operating duration, environmental conditions, sensing architecture, and actual terrain capability.

No claim is made that the robot currently walks, navigates, perceives terrain, operates autonomously, or has been physically constructed or validated.

## 3. Intended use statement

### 3.1 Proposed intended use

The intended system is a six-legged ground mobile robot, developed to investigate and ultimately demonstrate controlled locomotion over a defined envelope of uneven terrestrial surfaces. Its eventual functions may include body/foot placement adaptation, terrain-aware movement, and navigation between defined locations, subject to approved mechanical, kinematic, sensing, control, and safety capabilities.

This statement describes the project direction only. It does not establish that all functions will be included in the first operational release.

### 3.2 Intended-use boundaries currently established

| Topic | Current project boundary | Status |
|---|---|---|
| Mobility form | Six-legged ground locomotion | Project mission intent |
| Initial terrain category | Uneven ground | Proposed; not quantified |
| Wall/ceiling/near-vertical climbing | Excluded from initial release | Explicit scope exclusion |
| Flight/aerial operation | Excluded | Explicit scope exclusion |
| Obstacle, gap, slope, roughness limits | Not established | TBD |
| Payload and load envelope | Not established | TBD |
| Speed and operating duration | Not established | TBD |
| Indoor/outdoor authorization | Not established | TBD |
| Manual, teleoperated, supervised-autonomous, or autonomous mode | Not selected | TBD |
| Human proximity and access rules | Not established | TBD |
| Weather, dust, moisture, temperature, and ingress limits | Not established | TBD |

### 3.3 Functions not to be presumed

The following are not established intended-use capabilities merely because they appear as candidate architecture in other documents:
- fully autonomous mission execution;
- operation without a human supervisor;
- operation around people, animals, traffic, or public access;
- operation on stairs, loose slopes, mud, sand, wet rock, vegetation, or deformable ground;
- obstacle negotiation above a future approved envelope;
- manipulation, grasping, lifting, towing, or carrying people;
- operation in hazardous atmospheres, confined spaces, water, or extreme environments;
- outdoor operation in rain, high wind, or uncontrolled temperature;
- remote operation over an unbounded communication link;
- unattended charging, maintenance, or recovery.

Any of these functions requires explicit scope approval, hazard review, requirements, design allocation, and evidence before it can be considered.

## 4. System boundary and interfaces

The system boundary must include more than the robot chassis. For intended-use and exposure analysis, consider:

1. **Robot platform:** structure, legs, feet, joints, actuators, transmission, wiring, power source, stored energy, guards, and attachments.
2. **Control and compute:** embedded controller, firmware, safety supervisor, motion control, state estimation, navigation, logging, and configuration.
3. **Sensing:** proprioceptive, contact, inertial, and any future exteroceptive sensors, including mounts, calibration, data paths, and failure behavior.
4. **Operator interface:** controls, displays, status indication, emergency controls, authorization, and operator feedback.
5. **External systems:** communications, charging equipment, test fixtures, tools, software/configuration stations, and any remote supervisory station.
6. **Environment:** terrain, obstacles, boundaries, weather/exposure, lighting, electromagnetic conditions, and surrounding people/animals/equipment.
7. **Lifecycle support:** transport, storage, setup, inspection, charging, maintenance, fault diagnosis, recovery, and disposal.

The physical and logical boundary between robot, operator, external systems, and environment must be drawn and version-controlled when hardware and operating modes are selected. No external interface is assumed safe solely because it is outside the robot.

## 5. Operational concept

### 5.1 Lifecycle activities

The project must assess hazards across the full lifecycle, not only during locomotion.

| Activity | Description to be defined | Principal exposure questions | Current status |
|---|---|---|---|
| Transport and storage | Carrying, packaging, securing, storing, moving between sites | Weight/handling, unexpected motion, stored energy, sharp/hot/damaged parts | TBD |
| Unpacking and setup | Positioning robot, installing accessories, connecting power/data | Pinch points, instability, connector polarity, unexpected energization | TBD |
| Pre-operation inspection | Mechanical, electrical, software, sensor, and environment checks | Access to moving parts, inspection under stored energy, missed defects | TBD |
| Power-up and initialization | Energization, boot checks, calibration, health checks | Startup motion, reset behavior, actuator enable, misleading status | Proposed activity; implementation absent |
| Authorization and arming | Explicit transition from disarmed to motion-authorized state | Who may arm, how intent is confirmed, how inadvertent arming is prevented | Proposed concept; details TBD |
| Locomotion | Standing, starting, stopping, turning, stepping, gait transitions | Falling, impact, foot sweep, crushing, loss of support, cable entanglement | Mission activity; envelope TBD |
| Terrain adaptation | Foothold selection, posture changes, obstacle/uneven-ground traversal | Missed contact, slipping, unexpected body/leg motion, terrain collapse | Candidate capability; not implemented |
| Navigation | Movement toward a goal, route changes, obstacle response | Localization error, map uncertainty, unexpected route, loss of supervision | Candidate future capability; mode TBD |
| Pause and shutdown | Controlled hold, stopping, disarming, power-down | Support retention, residual motion, stored energy, restart behavior | Details TBD |
| Fault and emergency response | Fault detection, controlled response, emergency intervention | Safe access, stopping behavior, falling, energy isolation, operator exposure | Proposed in HR-SAF; hardware absent |
| Charging and energy handling | Charging, disconnecting, storage, battery replacement if applicable | Electrical, thermal, fire, stored energy, incorrect connection | Energy architecture TBD |
| Maintenance and repair | Cleaning, adjustment, inspection, replacement, firmware update | Unexpected movement, isolation, residual energy, incorrect assembly | TBD |
| Recovery after immobilization | Retrieving, lifting, stabilizing, or moving a disabled robot | Pinch/crush, unstable load, damaged battery/wiring, unintended restart | TBD |

### 5.2 Candidate operational modes

The modes below are alternatives to be evaluated, not approved operating capabilities.

| Mode | Concept | Decisions required |
|---|---|---|
| Disconnected / stored | No operational command path; energy state defined by hardware design | Whether energy is isolated, stored, or retained; mechanical support |
| Powered-off | No intended powered motion | Residual energy and actuator/mechanical behavior |
| Boot-check / disarmed | Compute starts and checks configuration/health; no motion authorization | Required diagnostics and invalid-state behavior |
| Maintenance | Restricted service/inspection state | Isolation, access, interlocks, permitted actuator tests |
| Manual or direct operator control | Operator issues bounded motion requests | Whether this mode is needed; control device, latency, deadman/enable concept, visibility |
| Teleoperation | Commands are sent over a communication link | Link-loss behavior, latency, authentication, stale/replayed commands, operator awareness |
| Supervised autonomy | Robot proposes/executes bounded actions with a human supervisor | Authority boundaries, approval points, override, supervision ratio |
| Autonomous navigation | Robot plans and executes a mission within a released envelope | Independent safety constraints, localization/perception validity, mission abort/recovery |
| Controlled hold / inhibited | Motion is restricted while system state is assessed | Support strategy and actuator/power response for the actual mechanics |
| Emergency response | Separate response to a defined emergency condition | Physical emergency path, energy consequences, access and recovery |

The project must select and justify the modes intended for each release. A software state name does not establish a safe physical state. The response associated with any mode must be reconciled with HR-SAF-001 and HR-SAF-004.

## 6. Users, roles, and authority

The actual user population and competence requirements are not yet defined. The following roles are placeholders for the operating concept:

- **Operator:** person who initiates, supervises, pauses, or terminates an activity.
- **Test supervisor:** person responsible for the test boundary, briefing, stop authority, and release of the test area.
- **Maintainer:** person performing inspection, repair, configuration, or energy handling.
- **Developer/integrator:** person changing hardware, firmware, software, calibration, or system configuration.
- **Bystander/visitor:** person who is not controlling the robot but may enter or be present near the operating area.
- **Emergency responder:** person who may intervene after a fault or incident.

For each role, define competence, training, permitted actions, authorization, access, protective equipment where justified, and responsibility for stop/restart decisions. Do not assume that the developer is always the operator or that a bystander understands robot movement.

No age, training, certification, staffing, or PPE requirement is approved by this draft.

## 7. Human exposure and interaction analysis

The risk assessment must consider exposure to the complete robot envelope, including body, legs, feet, tools, cables, payload, and any attached equipment.

| Exposure group / interaction | Potential hazardous interaction to assess | Information still required |
|---|---|---|
| Operator near the robot | Unexpected movement, foot sweep, impact, loss of support, pinch/crush | Operating distance, visibility, access boundary, controls, motion envelope |
| Person approaching or passing | Collision, trip, entanglement, unexpected start | Access control, detection, warning, physical guarding, environment |
| Person handling or lifting robot | Unstable mass, moving joints, sharp edges, stored energy | Mass/CoM, grasp points, isolation and handling procedure |
| Maintainer accessing legs/joints | Pinch, shear, crush, unexpected actuator movement | Joint forces, isolation, mechanical supports, service mode |
| Person handling power source | Short circuit, thermal event, fire, electric shock, stored energy | Power chemistry/topology, voltage/current, protection, charging design |
| Bystander/visitor | Unawareness of motion or exclusion zone | Intended venue, supervision, signage, barriers, public access |
| Animal or other mobile object | Contact, startle response, unpredictable interaction | Whether presence is excluded or controlled; detection and stopping evidence |
| Remote operator | Delayed/stale feedback, communication loss, false sense of proximity | Link architecture, latency, video/telemetry limits, local stop provisions |

A warning, camera view, or remote link is not automatically an adequate safeguard. Any permitted human-proximity condition requires a defined exposure assessment and evidence that the selected safeguards are effective.

## 8. Operating environment and terrain definition

### 8.1 Environment categories to characterize

The operating environment must be described for each intended release, including:
- indoor/outdoor and controlled/uncontrolled site;
- surface material, rigidity, compliance, roughness, friction, debris, and contamination;
- terrain slope, cross-slope, steps, gaps, edges, drop-offs, and obstacle geometry;
- lighting and visibility if optical sensing is used;
- temperature, moisture, rain, dust, wind, and ingress exposure;
- electromagnetic interference and communication coverage;
- nearby people, animals, vehicles, machinery, walls, furniture, and other obstacles;
- floor/ground load capacity and the possibility of surface collapse or shifting material.

### 8.2 Terrain classes

The existing mission baseline identifies qualitative scenarios: flat rigid surface, uneven height field, isolated low obstacles/rocks, ramp/longitudinal slope, cross-slope, and mixed transitions. These are scenario classes for future analysis, not released operating permissions.

The provisional U1/U2/S1/S2 dimensionless screening points in the irregular-terrain requirements remain simulation screening proposals only. They must not be used as operational limits or public performance claims.

### 8.3 Environment exclusions pending evidence

Until a dedicated assessment and approval exist, do not infer permission for:
- stairs, ladders, rooftops, ledges, unguarded drop-offs, or elevated platforms;
- water, submerged operation, flooded surfaces, or wet electrical exposure;
- loose granular slopes, mud, ice, snow, or surfaces with unknown traction;
- public roads, traffic areas, crowded spaces, or uncontrolled public demonstrations;
- hazardous atmospheres, explosive environments, confined spaces, or emergency response;
- operation near children, animals, or untrained people;
- any terrain or weather condition outside the subsequently approved envelope.

These are conservative scope restrictions for the current undefined design, not a claim that every such environment is permanently impossible.

## 9. Foreseeable misuse and abnormal use

The hazard analysis must include foreseeable misuse, including:
- arming or starting while a person is inspecting or handling the robot;
- lifting, carrying, or repositioning the robot while it remains motion-enabled;
- assuming reboot, reconnect, or clearing an alarm means the system is safe;
- bypassing an interlock, guard, or fault latch to continue a task;
- commanding a foothold or body motion outside released geometry or actuator limits;
- treating unknown terrain or stale map data as free/traversable;
- increasing payload or attaching equipment without reassessing mass and center of mass;
- operating on a surface with unknown strength, slope, or friction;
- using a remote control link with stale feedback or inadequate local stop capability;
- placing hands or tools inside a leg/joint workspace during powered operation;
- charging, servicing, or changing wiring without the approved energy-control procedure;
- using the robot as a lifting device, weapon, toy, passenger carrier, or unattended mobile platform without explicit design scope and assessment.

This list is preliminary and must be expanded using actual user tasks, physical design, and incident/near-miss learning.

## 10. Mission sequence and operational scenarios

A future mission definition should describe the complete sequence, including preconditions, operator actions, robot responses, safety-supervisor permissions, expected completion, and abort/recovery behavior.

Candidate scenario skeleton:

1. Define mission goal, operating area, payload, environment, and authorized mode.
2. Establish the operating boundary and verify people/animals/equipment are controlled as required.
3. Inspect the robot and verify configuration, mechanical condition, power, sensors, communications, and software identities.
4. Power up into a non-motion-authorized state and complete health checks.
5. An authorized person explicitly arms the selected mode after all preconditions are satisfied.
6. Execute only bounded motion requests within the released envelope and valid state estimates.
7. Pause, replan, or enter a controlled response when constraints or validity conditions are no longer met.
8. End the mission, verify the completion condition, disarm, and transition to the defined shutdown state.
9. Inspect, isolate, charge, transport, or maintain the robot using separately defined procedures.

This sequence is conceptual. It does not establish that any step is implemented, validated, or currently safe to perform. Detailed task analysis and operating procedures are required before use.

## 11. Operational constraints and open decisions

The following inputs are required before a release-specific operating envelope can be approved:

| ID | Decision/input | Why it matters | Status |
|---|---|---|---|
| SYS-OD-001 | Intended deployment setting and site control | Determines exposure, environmental, access, and emergency assumptions | TBD |
| SYS-OD-002 | User roles, competence, staffing, and supervision | Determines who may command, approach, maintain, and stop the system | TBD |
| SYS-OD-003 | Manual/teleoperated/supervised/autonomous mode selection | Changes authority, communication, perception, and failure hazards | TBD |
| SYS-OD-004 | Terrain and environmental envelope | Defines physical capability and prohibited conditions | TBD |
| SYS-OD-005 | Human/animal proximity and exclusion policy | Defines collision, access, guarding, and warning requirements | TBD |
| SYS-OD-006 | Payload and attached equipment | Changes mass, center of mass, inertia, stability, and load cases | TBD |
| SYS-OD-007 | Speed, acceleration, gait, and duty limits | Needed for exposure and stopping/impact analysis | TBD |
| SYS-OD-008 | Power source, charging, and stored-energy handling | Needed for electrical/thermal/fire and maintenance risk | TBD |
| SYS-OD-009 | Emergency intervention and recovery method | Must be compatible with actual mechanical support and energy state | TBD |
| SYS-OD-010 | Transport, storage, inspection, and maintenance tasks | Covers lifecycle hazards outside mission execution | TBD |
| SYS-OD-011 | Operating duration and environmental duty cycle | Affects thermal, power, reliability, and supervision assumptions | TBD |
| SYS-OD-012 | Applicable legal, regulatory, and site requirements | Requires review for intended deployment jurisdiction and use | TBD |

No numeric limits, staffing ratios, separation distances, PPE, standards compliance, or safety category are set by this document.

## 12. Interfaces to hazard analysis and safety case

HR-SYS-001 provides system context for:
- **HR-SAF-002:** expand and prioritize hazard scenarios using intended tasks, exposure groups, lifecycle activities, and foreseeable misuse.
- **HR-SAF-003:** derive approved system safety requirements and allocate them to design, software, hardware, operator, and procedural controls.
- **HR-SAF-004:** choose fault responses based on the actual operating mode, support state, mechanical design, energy source, and human exposure.
- **HR-SAF-005:** define verification and validation scenarios representative of the approved intended-use envelope.
- **HR-SAF-006:** substantiate claims only for a defined configuration, user, environment, activity, and operating restriction.

The safety case must not treat an unspecified operating context as evidence of low risk. Any change to intended use, deployment site, human proximity, terrain, payload, autonomy, or lifecycle activity requires impact review.

## 13. Review and acceptance criteria

This document may be considered reviewed for use as a system-context baseline only when:
- the mission statement and exclusions are confirmed by the project owner;
- each TBD decision has an owner and planned resolution phase;
- intended users and lifecycle activities have been reviewed;
- the operating environment and exposure scenarios are sufficiently concrete for hazard analysis;
- foreseeable misuse and out-of-scope activities have been reviewed;
- interfaces and assumptions are reconciled with mechanical, locomotion, navigation, and safety documents;
- review comments and unresolved items are recorded with disposition.

Acceptance of this context baseline does not approve an operating envelope, prove safety, authorize physical tests, or release the robot for operation.

## 14. Current engineering conclusion

HR-SYS-001 records the project's source-backed initial mission intent: six-legged ground locomotion over uneven terrain, with wall/ceiling/near-vertical climbing and flight excluded from the initial release. It structures the operating lifecycle, candidate modes, roles, human exposure, environmental/terrain categories, foreseeable misuse, and unresolved operational decisions.

The mission category is not a quantified capability. Deployment setting, user population, control mode, payload, speed, terrain limits, environmental limits, human proximity, power/charging design, and recovery procedures remain TBD. HR-SYS-002 defines the structure for resolving and evidencing those limits; it does not release any numerical operating envelope. No risk is accepted, and no physical or autonomous operation is authorized.

## 15. Related documents

- [Project plan](../project-plan.md)
- [HR-SYS-002 — Operational Design Domain and Operating Envelope](HR-SYS-002-operational-design-domain-operating-envelope.md)
- [Irregular-Terrain Mission Requirements](../mechanical-design/irregular-terrain-requirements.md)
- [Locomotion Architecture](../locomotion/README.md)
- [Autonomous Navigation Architecture](../navigation/HR-NAV-001-autonomous-navigation.md)
- [Safety Engineering Documents](../safety/README.md)
- [HR-SAF-002 — Preliminary Hazard Analysis](../safety/HR-SAF-002-preliminary-hazard-analysis.md)
- [HR-SAF-006 — Safety Case and Evidence Argument](../safety/HR-SAF-006-safety-case-evidence-argument.md)
