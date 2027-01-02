# HR-SAF-002 — Preliminary Hazard Analysis

**Revision:** 0.1-draft  
**Date:** 2027-01-02  
**Status:** Preliminary hazard identification for engineering review; not a completed risk assessment and not evidence of implemented or validated controls.

## 1. Purpose

Identify credible hazardous conditions associated with the proposed hexapod robot, its development, operation, transport, charging, and maintenance. Record initiating causes, plausible consequences, candidate controls, detection concepts, response principles, and evidence needed for later verification.

This analysis is intentionally preliminary. The physical robot, actuators, power source, materials, mass properties, operating environment, payload, user population, and exposure conditions are not yet sufficiently defined to support defensible severity, likelihood, or risk rankings.

**No numeric or categorical risk score is assigned in this revision.** Absence of a score does not mean a hazard is low risk or acceptable.

## 2. Scope, assumptions, and exclusions

### 2.1 System boundary

The analysis considers:
- central body, structural links, joints, feet, fasteners, and any future covers/guards;
- actuators, drivers, wiring, power distribution, energy storage, and charging interfaces;
- compute, firmware, control, communications, command interfaces, and safety supervision;
- locomotion, foothold/contact estimation, localization, perception, mapping, and navigation;
- payloads, external tools, operator interaction, transport, setup, maintenance, and foreseeable misuse.

The robot is treated as a mobile, articulated machine that may move without direct physical contact from its operator. Human proximity and autonomous operation are not yet bounded.

### 2.2 Working assumptions

- Six articulated legs and a candidate 18-DOF yaw-pitch-pitch arrangement are design references only; they are not released mechanical facts.
- Actual link geometry, joint limits, actuator torque/speed, mass, centre of mass, payload, energy source, and protective measures remain unknown.
- Candidate sensors and navigation/locomotion algorithms have not been selected or installed.
- Software safety concepts in HR-SAF-001 are proposed architecture, not implemented controls.
- Concept drawings and renderings are not sufficient evidence for dimensions, clearances, guarding, structural strength, or safe operating limits.

### 2.3 Exclusions

This document does not constitute:
- a complete machinery risk assessment or safety case;
- a quantitative failure-mode, reliability, or fault-tree analysis;
- a functional-safety allocation or safety integrity/performance-level determination;
- electrical, battery, fire, EMC, radio, or regulatory compliance assessment;
- proof that any proposed safeguard is present, effective, or validated.

## 3. Hazard-analysis method and status vocabulary

Each hazard record uses:
- **Hazardous condition:** the condition that can expose a person, property, or the robot to harm.
- **Initiating causes:** plausible faults, errors, environmental conditions, or foreseeable misuse.
- **Possible consequences:** outcomes to be evaluated, not predictions.
- **Candidate controls:** design measures to investigate; not credited as existing safeguards unless verified.
- **Detection:** signals or inspections that may reveal the condition.
- **Response concept:** high-level behavior requiring hardware-specific analysis.
- **Verification evidence:** evidence needed before a control can be credited.
- **Unknowns:** missing facts preventing risk estimation or design closure.

Status terms:
- **Existing / confirmed:** physically or technically evidenced in the current configuration.
- **Proposed:** a candidate requirement or design measure not implemented.
- **TBD:** insufficient information to define the control.
- **Not credited:** must not reduce a future risk estimate until evidence demonstrates effectiveness.

At this stage, the listed controls are proposed or TBD. No physical safeguard is credited as existing.

## 4. Hazard register

### HZ-01 — Loss of support, fall, or body/leg collapse

**Hazardous condition:** The robot loses adequate support or body control and falls, tips, or drops a payload.

**Initiating causes:** missed/false touchdown; foot slip; terrain collapse; incorrect foothold classification; excessive body motion; infeasible gait transition; actuator stall or loss of holding torque; structural/joint failure; payload shift; localization or contact-estimation error.

**Possible consequences:** impact or crushing injury to a nearby person; damage to the robot, payload, or surroundings; secondary electrical/mechanical damage; inability to recover.

**Candidate controls:** validate support geometry and dynamic stability against released mass properties; confirm contact rather than infer it from commanded phase; bound gait transitions and body motion; verify foothold bearing/traction assumptions; establish payload retention and centre-of-mass limits; define a fault response for each support state.

**Detection:** independent or diverse contact evidence where feasible; body attitude/rate and state-estimator health; actuator tracking/current/temperature; unexpected body-height or joint-motion residuals; terrain/map confidence.

**Response concept:** inhibit new motion and select a support-preserving hold, controlled stop, or other engineered response only when its feasibility is established. Do not assume immediate torque removal is safe.

**Verification evidence:** contact-loss and slip fault injection; support-transition tests; measured mass/CoM and load cases; controlled fixture tests; terrain tests with documented conditions; analysis correlated with physical measurements.

**Unknowns:** geometry, support polygon across configurations, dynamics, foot material, friction, actuator behavior, mass/CoM, payload, terrain envelope, contact sensing.

### HZ-02 — Collision or impact with a person, animal, object, or environment

**Hazardous condition:** A moving body or leg strikes an external object or person, or the robot collides with its environment.

**Initiating causes:** navigation/perception miss; stale or misregistered map; unobserved/occluded space treated as clear; localization error; excessive speed or stopping distance; unexpected obstacle motion; command error; body/leg swept volume omitted from collision checking.

**Possible consequences:** impact injury, entrapment, property damage, robot damage, loss of support, or cascading hazards.

**Candidate controls:** define operating boundary and human-exclusion/proximity assumptions; use conservative unknown-space policy; model the articulated swept envelope; enforce speed/acceleration/clearance constraints derived from validated stopping and control capability; provide an operator-controlled stop path; restrict autonomous operation until perception and stop behavior are validated.

**Detection:** obstacle observations, map freshness/coverage, localization uncertainty, proximity sensing if selected, motion-command monitoring, collision/contact detection.

**Response concept:** reject or replan before entering an unsafe trajectory; when already moving, invoke a validated stop/hold strategy appropriate to the available space and support state.

**Verification evidence:** representative obstacle/occlusion tests; sensor blind-spot analysis; swept-volume collision tests; measured stopping/hold response; dynamic-obstacle tests; human-proximity operating procedure review.

**Unknowns:** sensor suite/placement, robot envelope, speed, stopping distance, operating distance from people, environment, dynamic obstacle assumptions.

### HZ-03 — Pinch, crush, shear, or entrapment at articulated joints and links

**Hazardous condition:** A body part, clothing, cable, or foreign object enters a closing or moving gap between links, joints, feet, or the body.

**Initiating causes:** exposed linkage; changing joint geometry; unexpected movement during setup, operation, recovery, or maintenance; remote/automatic actuation; inadequate guarding; reaching into a mechanism while energized.

**Possible consequences:** pinching, laceration, crushing, fracture, entrapment, or damage to cables and mechanisms.

**Candidate controls:** identify all accessible moving gaps over the full joint workspace; redesign geometry to eliminate or reduce trapping points where practical; add guards/covers or safe separation where feasible; provide maintenance isolation and controlled setup mode; prevent motion during handling and configuration changes.

**Detection:** primarily design inspection and access/clearance assessment; actuator state and maintenance interlocks may support but do not replace guarding.

**Response concept:** prevent access to hazardous motion zones; if entrapment occurs, provide a deliberate, accessible means to stop or safely release the mechanism based on the actual load path. Avoid assuming that simply removing power releases trapped force.

**Verification evidence:** joint-workspace gap assessment; physical probe/accessibility inspection; guard retention and strength tests; maintenance procedure validation; fault tests for unintended actuation.

**Unknowns:** joint dimensions, torque, speed, gap geometry, guard design, human access, service procedures.

### HZ-04 — Unexpected motion, runaway, or unintended restart

**Hazardous condition:** One or more joints or the complete robot move without a valid, current, authorized motion request.

**Initiating causes:** software defect; stale/replayed/out-of-order command; corrupted state; race condition; controller restart; communication reconnection; watchdog failure; output-stage fault; unintended arming; configuration mismatch.

**Possible consequences:** collision, fall, pinch/crush, payload drop, property damage, or injury during maintenance.

**Candidate controls:** independent motion authorization; command sequence/freshness/expiry checks; safe boot state; deliberate arming and reset; hardware inhibit path where justified; output limits close to actuator interface; maintenance lockout; no automatic resume after reboot/reconnect.

**Detection:** command/feedback sequence monitoring; independent watchdog; actuator movement while disarmed; configuration identity; state-transition and output plausibility checks.

**Response concept:** reject unauthorized commands and revoke motion permission. The physical inhibit/stop response must be designed around the actuator, support, and electrical failure modes.

**Verification evidence:** replay/stale-command tests; power-cycle and reconnect tests; injected controller hangs; disarmed-output tests; independent watchdog/inhibit fault tests; reset/re-arm validation.

**Unknowns:** control architecture, actuator driver behavior at reset, watchdog independence, power topology, command transport.

### HZ-05 — Actuator stall, overload, overcurrent, or overtemperature

**Hazardous condition:** An actuator or driver operates outside its permitted electrical, thermal, or mechanical envelope.

**Initiating causes:** blocked joint; excessive load; incorrect torque/current command; sustained stall; poor cooling; unsuitable actuator selection; driver fault; wiring fault; repeated high-duty motion; invalid thermal feedback.

**Possible consequences:** burns, fire, component rupture, loss of support, uncontrolled motion, degraded holding, or secondary electrical damage.

**Candidate controls:** select actuators from measured load/duty-cycle requirements; obtain manufacturer limits; enforce current/temperature/time limits at appropriate layers; provide electrical protection and thermal design; detect stall/tracking error; validate continuous and transient loads.

**Detection:** current, voltage, temperature, position/velocity feedback, tracking residual, driver fault outputs, visual/physical inspection.

**Response concept:** restrict or stop the affected motion using a fault-specific strategy. Determine whether holding torque, controlled unloading, or electrical isolation is safer for the actual mechanism and fault.

**Verification evidence:** component data review; instrumented load and duty-cycle tests; thermal soak tests; stall/blocked-joint tests in a safe fixture; protection coordination tests.

**Unknowns:** actuator/driver model, load profile, thermal path, duty cycle, current limits, protection devices, holding/braking behavior.

### HZ-06 — Electrical shock, short circuit, wiring damage, or fire

**Hazardous condition:** Accessible conductive parts or damaged electrical systems expose a person or surroundings to hazardous voltage, current, heat, arcing, or fire.

**Initiating causes:** insulation failure; pinched/chafed cable; incorrect wiring/polarity; loose connector; short circuit; inadequate protection; conductive contamination; liquid ingress; maintenance with energy present; damaged charging lead.

**Possible consequences:** electric shock, burns, fire, smoke exposure, equipment damage, loss of control, or secondary fall.

**Candidate controls:** define electrical architecture and maximum accessible energy; use correctly rated insulation, connectors, strain relief, routing, overcurrent protection, enclosure and ingress strategy; separate power/control wiring as justified; establish isolation and inspection procedures; validate charging and maintenance interfaces.

**Detection:** current/voltage monitoring; protection-device status; temperature/smoke inspection where appropriate; insulation/continuity checks; connector and harness inspection.

**Response concept:** isolate the affected energy source through a designed protective path and follow a documented fire/electrical incident procedure. Do not rely on software alone for short-circuit protection.

**Verification evidence:** electrical design review; wiring/strain-relief inspection; protection coordination; insulation and continuity tests; thermal tests; fault-injection tests under controlled conditions.

**Unknowns:** supply voltage/current, energy storage, grounding/bonding, protection topology, enclosure, environmental exposure, applicable electrical requirements.

### HZ-07 — Energy-storage or charging event

**Hazardous condition:** Energy storage, charging equipment, or associated wiring overheats, vents, leaks, ignites, or otherwise releases hazardous energy.

**Initiating causes:** unsuitable or damaged energy storage; incompatible charger; overcharge/overdischarge; short circuit; mechanical damage; thermal exposure; incorrect charging procedure; protection/control failure.

**Possible consequences:** fire, burns, smoke exposure, chemical exposure depending on selected technology, property damage, or loss of robot control.

**Candidate controls:** defer chemistry and pack selection until load/runtime requirements are known; use manufacturer-approved charging and protection architecture; protect against mechanical damage and short circuit; define charging location, supervision, storage, inspection, transport, and end-of-life handling procedures.

**Detection:** pack/charger status and temperature where supported; protection alarms; physical damage, swelling, odor, leakage, or abnormal heat inspection according to manufacturer guidance.

**Response concept:** stop charging and isolate only using the selected system's approved procedure; establish an emergency response plan based on the actual energy technology and local requirements.

**Verification evidence:** supplier documentation; charger/pack compatibility review; protection tests; thermal and abuse-test evidence from qualified sources; charging procedure review.

**Unknowns:** energy technology, capacity, voltage, pack construction, charger, protection system, storage/charging environment.

### HZ-08 — Loss, corruption, or staleness of command and feedback

**Hazardous condition:** The controller acts on missing, corrupted, delayed, duplicated, inconsistent, or stale command/feedback data.

**Initiating causes:** bus interruption; packet corruption; clock drift; queue backlog; dropped/reordered messages; sensor failure; firmware defect; connector fault; power brownout.

**Possible consequences:** unintended motion, failure to stop, loss of support, collision, or inappropriate fault response.

**Candidate controls:** timestamp/sequence/expiry contracts; validity and source identity; bounded queues and deadlines; end-to-end integrity checks appropriate to the interface; independent monitoring; explicit stale-data rejection; defined communication-loss response per operating mode.

**Detection:** heartbeat/deadline monitors; sequence gaps; CRC or transport error status where applicable; clock synchronization health; feedback plausibility.

**Response concept:** do not continue indefinitely using the last value as if current. Reject invalid data and transition to a validated restricted/hold/stop response.

**Verification evidence:** delay/drop/reorder/corruption injection; clock discontinuity tests; queue saturation tests; communication disconnect/reconnect tests; timing analysis on selected hardware.

**Unknowns:** buses/protocols, control periods, latency, clock architecture, failure containment, physical stopping behavior.

### HZ-09 — Localization, perception, or mapping failure

**Hazardous condition:** Robot position, orientation, obstacle state, or terrain geometry is incorrect, uncertain, stale, or unavailable while navigation/locomotion relies on it.

**Initiating causes:** sensor occlusion/saturation; calibration drift; poor lighting/texture; reflective/transparent surfaces; feature-poor terrain; inertial drift; incorrect frame transform; map corruption; dynamic obstacle; time misalignment.

**Possible consequences:** collision, fall, unsafe foothold, route departure, or operation into unknown space.

**Candidate controls:** preserve uncertainty and provenance; validate calibration and time alignment; maintain OCCUPIED/FREE/UNKNOWN distinction; never equate unknown with free; require robot-specific traversability only with released geometry/capability data; define mode-specific degradation and re-localization behavior.

**Detection:** estimator covariance/health; sensor diagnostics; map coverage/freshness; innovation/residual checks; disagreement between independent sources where available.

**Response concept:** restrict or inhibit terrain-dependent motion when required state confidence is unavailable; use only a recovery behavior whose localization and support preconditions remain valid.

**Verification evidence:** sensor-specific failure/occlusion datasets; calibration perturbation tests; frame/time alignment tests; map corruption and stale-data injection; localization loss/recovery tests.

**Unknowns:** sensors, estimator, mapping method, environment, uncertainty limits, fallback sources, robot envelope.

### HZ-10 — Foot slip, failed foothold, or terrain collapse

**Hazardous condition:** A foot does not provide the assumed support or traction, or the ground deforms/fails under load.

**Initiating causes:** low or variable friction; loose/soft ground; edge placement; hidden void; slope; wet/contaminated surface; foot geometry mismatch; incorrect semantic inference; load transfer beyond terrain capacity.

**Possible consequences:** support loss, fall, impact, actuator overload, or damage to the terrain/environment.

**Candidate controls:** treat semantic terrain labels as hypotheses, not friction or bearing-strength measurements; estimate/monitor slip; keep unknown ground status explicit; screen footholds using released foot geometry, load, and workspace; define a conservative operating terrain envelope from tests.

**Detection:** foot/body motion consistency; contact-force or tactile evidence if selected; unexpected joint/body displacement; terrain observation changes; actuator load residuals.

**Response concept:** re-evaluate support and load distribution; do not transfer load to a candidate foothold without adequate evidence. Recovery must be verified for the actual gait and support configuration.

**Verification evidence:** instrumented foot/terrain tests; slip detection tests; representative soil/surface trials; edge/gap tests; repeatability across loads and environmental conditions.

**Unknowns:** foot design, contact sensing, terrain classes, friction/bearing properties, load distribution, environmental limits.

### HZ-11 — Structural, joint, fastener, or foot failure

**Hazardous condition:** A load-bearing part fractures, buckles, loosens, detaches, or deforms beyond its allowable condition.

**Initiating causes:** inadequate strength/stiffness; fatigue; impact; stress concentration; poor material/process; fastener loosening; joint wear; manufacturing defect; overload; corrosion or environmental degradation.

**Possible consequences:** sudden loss of support, detached component, sharp fragments, uncontrolled motion, fall, or injury.

**Candidate controls:** establish design loads and load cases; perform stress/fatigue/buckling and joint-retention analyses; select materials/processes from evidence; define tolerances and inspection points; use retention features and maintenance intervals justified by design; test representative assemblies.

**Detection:** inspection; fastener witness/retention checks; deformation/crack monitoring; joint play/backlash trends; abnormal vibration/noise; load/position residuals.

**Response concept:** stop using the affected configuration and secure the robot using a method that accounts for residual loads and support. Do not continue operation based only on software diagnostics after suspected structural damage.

**Verification evidence:** released drawings/material specifications; analysis with traceable loads; coupon/part/assembly tests; fatigue/retention tests; post-test inspection.

**Unknowns:** materials, geometry, manufacturing method, fasteners, load spectrum, fatigue life, inspection access.

### HZ-12 — Payload shift, release, or dropped object

**Hazardous condition:** A carried payload moves unexpectedly, detaches, or falls during motion or a support transition.

**Initiating causes:** inadequate retention; incorrect payload mass/CoM; impact; vibration; fastener failure; payload interference with legs/sensors; operator installation error.

**Possible consequences:** impact injury, property damage, altered stability, blocked joints/sensors, or secondary fall.

**Candidate controls:** define payload interface and rated envelope only after mechanical design; use positive retention and installation checks; include payload mass/CoM in configuration identity and motion limits; prohibit unapproved payloads; test worst-case permitted orientations and accelerations.

**Detection:** retention/installation inspection; payload-presence or latch sensing if required; unexpected body attitude/load/joint residuals.

**Response concept:** inhibit motion if payload configuration is unknown or retention is suspect; choose a controlled hold/placement response only if its feasibility is established.

**Verification evidence:** interface drawings; retention proof tests; load/acceleration tests; configuration validation; inspection procedure.

**Unknowns:** payload purpose, mass, dimensions, attachment, centre of mass, permitted motion, human proximity.

### HZ-13 — Maintenance, setup, transport, or manual handling injury

**Hazardous condition:** A person is injured while lifting, carrying, assembling, adjusting, cleaning, charging, debugging, or servicing the robot.

**Initiating causes:** unexpected startup; stored energy; sharp edges; exposed joints; unstable support; awkward mass/shape; dropped robot; hot components; incorrect isolation; tools contacting energized circuits.

**Possible consequences:** pinch/crush/cut injury, strain, burn, shock, or equipment damage.

**Candidate controls:** define maintenance and transport modes; provide stable mechanical support points and lifting/handling guidance based on actual mass; isolate energy and verify zero-energy state where applicable; secure stored energy; prevent remote commands during service; provide access/edge/thermal protections and clear procedures.

**Detection:** maintenance-mode state, isolation verification, inspection, and task-specific checks.

**Response concept:** no motion while personnel are in the defined service zone unless a separately reviewed setup procedure explicitly requires controlled movement with safeguards.

**Verification evidence:** task analysis; handling assessment using actual mass/geometry; isolation procedure validation; service-mode interlock tests; inspection of access and support points.

**Unknowns:** mass, edge geometry, service tasks, stored energy, access, transport method, maintenance frequency.

### HZ-14 — Compute, firmware, scheduler, or watchdog failure

**Hazardous condition:** Control execution stops, overruns, deadlocks, corrupts state, or fails to detect its own loss of function while outputs remain hazardous.

**Initiating causes:** software defect; memory/resource exhaustion; scheduler starvation; thermal shutdown; brownout; firmware update failure; watchdog sharing the failed execution context; invalid configuration.

**Possible consequences:** uncontrolled or frozen actuator output, failure to execute a stop, unexpected restart, fall, collision, or overheating.

**Candidate controls:** partition safety-relevant functions where justified; bound execution and queues; startup integrity checks; independent watchdog/inhibit feasibility study; version/configuration control; safe update and rollback process; hardware-level limits/protection.

**Detection:** deadline monitoring; independent watchdog; processor/driver health; configuration integrity; output plausibility and heartbeat monitoring.

**Response concept:** revoke normal motion authorization and invoke a separately engineered response if the main control context is unavailable. A software-only watchdog in the failed context is not credited as independent.

**Verification evidence:** fault injection for hangs, overruns, memory pressure, resets, corrupted configuration, and update interruption; timing analysis; watchdog independence test.

**Unknowns:** compute platform, firmware, scheduler, output stage, watchdog architecture, update mechanism.

### HZ-15 — Unintended body/leg/foot interference or self-collision

**Hazardous condition:** A leg, foot, cable, or body component intersects another part of the robot or the terrain outside an intended contact.

**Initiating causes:** incorrect kinematic model; wrong frame/sign convention; unreleased geometry; joint-limit error; trajectory interpolation; compliance/deflection; unexpected terrain; assembly tolerance.

**Possible consequences:** jammed joint, structural damage, cable damage, actuator overload, loss of support, or secondary fall.

**Candidate controls:** reconcile CAD and kinematic joint frames; release geometry and joint limits before using them for motion; include self-collision and terrain collision constraints; retain hard constraints in planning; account for deflection and tolerance when data becomes available.

**Detection:** model-based collision checking; joint tracking/current residuals; physical inspection; unexpected contact sensing if selected.

**Response concept:** reject infeasible trajectories before execution; if unexpected contact occurs, stop progression and choose a load-aware response rather than forcing the joint through the obstruction.

**Verification evidence:** CAD/kinematic frame cross-check; exhaustive or bounded workspace collision tests; tolerance/deflection analysis; instrumented fixture tests across representative poses.

**Unknowns:** final CAD, joint centres/axes, link geometry, clearances, stiffness, tolerances, cable routing.

### HZ-16 — Loss of power, brownout, or abrupt energy interruption

**Hazardous condition:** The robot loses or degrades electrical power while moving, supporting a load, or holding an unstable pose.

**Initiating causes:** depleted energy store; connector separation; protection trip; wiring fault; high transient load; regulator failure; thermal protection; supply instability.

**Possible consequences:** collapse, uncontrolled descent/backdrive, dropped payload, data loss, restart motion, or secondary electrical hazard.

**Candidate controls:** characterize supply and transient loads; monitor energy reserve and power health; define low-energy mission termination; provide power architecture appropriate to actuator holding and safe state; prevent automatic motion on power restoration.

**Detection:** voltage/current/energy monitoring; driver fault; brownout detector; connector/pack status.

**Response concept:** design a power-loss behavior based on actuator backdrive/braking/holding and mechanical support. A reserve or controlled shutdown may be considered only after feasibility analysis. Power restoration must return to disarmed state.

**Verification evidence:** instrumented power interruption and brownout tests in a restrained fixture; power budget and transient analysis; restart/re-arm tests; load retention tests.

**Unknowns:** energy source, voltage, reserve, actuator fail behavior, braking, support state, power distribution.

### HZ-17 — Inadequate operator awareness or unsafe operating procedure

**Hazardous condition:** The operator cannot determine the robot's motion state, active faults, operating boundary, or readiness and takes an unsafe action.

**Initiating causes:** ambiguous indicators; hidden autonomous mode; unclear arming state; poor remote-link feedback; missing instructions; inadequate training; unclear emergency-stop status.

**Possible consequences:** entry into a motion zone, unsafe handling, delayed stop, unexpected restart, or exposure during maintenance.

**Candidate controls:** unambiguous state/mode indication; clear audible/visual warning where justified; operator control and emergency-stop interface; documented operating envelope and pre-use checklist; role and authorization rules; training and task procedures.

**Detection:** human-factors review; operator task observation; interface usability tests; event/log review.

**Response concept:** do not permit operation when required status or operator acknowledgement is unavailable for the selected mode. Keep emergency stop distinguishable from ordinary pause/hold.

**Verification evidence:** interface review with representative users; mode-confusion tests; checklist validation; emergency-stop identification/accessibility review.

**Unknowns:** operator population, interface, audible/visual devices, control location, autonomy level, training.

### HZ-18 — Environmental exposure beyond design capability

**Hazardous condition:** Water, dust, temperature, vibration, electromagnetic interference, or other environmental exposure degrades the robot or creates a hazard.

**Initiating causes:** operation outside enclosure/component ratings; ingress; condensation; extreme temperature; conductive dust; vibration loosening; EMI; corrosive or abrasive environment.

**Possible consequences:** electrical fault, sensor corruption, loss of control, structural degradation, fire, or unexpected motion.

**Candidate controls:** define intended environment and prohibited conditions; select components/enclosures to verified ratings; protect connectors and sensors; establish inspection/cleaning/storage procedures; validate environmental limits before field use.

**Detection:** component diagnostics; environmental monitoring if needed; ingress/connector inspection; sensor-health and communication diagnostics.

**Response concept:** restrict operation when environment exceeds verified limits or relevant health indicators degrade; recover/inspect before rearming.

**Verification evidence:** component rating traceability; environmental tests appropriate to intended use; ingress/thermal/vibration/EMC assessment; post-exposure inspection.

**Unknowns:** mission environment, temperature/humidity, water/dust exposure, vibration, EMC context, enclosure rating.

## 5. Cross-cutting control hierarchy

Controls should be evaluated in the following order, preferring measures that reduce the hazard at its source:

1. **Inherently safer design:** eliminate hazardous motion/gaps where practical; reduce stored energy, mass, speed, sharp edges, and unnecessary complexity; design stable load paths and mechanically secure interfaces.
2. **Engineering safeguards:** guards, physical separation, retention, mechanical stops, electrical protection, energy isolation, independent inhibit paths, and robust structural design.
3. **Interlocks and monitoring:** motion authorization, command freshness, diagnostics, watchdogs, contact/position/thermal monitoring, and bounded degraded modes. Software controls supplement, not replace, appropriate physical safeguards.
4. **Information and procedures:** warnings, markings, training, inspection, operating limits, and PPE. These are important but should not be the sole control for a foreseeable serious hazard.

A warning or software check must not be credited as equivalent to a physical safeguard without a documented justification and evidence.

## 6. Preliminary risk-assessment workflow

Risk estimation is deferred until the following are defined:
1. Intended use, reasonably foreseeable misuse, operating modes, environment, users, and people who may be exposed.
2. Physical system boundary, energy sources, payload, mass/CoM, speeds, forces, accessible gaps, and maintenance tasks.
3. Hazardous events and exposure scenarios, including setup, testing, autonomous operation, recovery, charging, and service.
4. Consequence severity and likelihood/exposure basis using a documented, consistently applied method.
5. Initial risk evaluation and selection of controls following the hierarchy above.
6. Residual-risk evaluation after controls are implemented and verified.
7. Named risk-acceptance authority and documented rationale for any residual risk.
8. Traceability from each hazard to requirements, design evidence, verification, operating procedures, and residual risk.

No probability, severity category, risk matrix cell, acceptable-risk threshold, or risk owner is assigned in this draft.

## 7. Standards and guidance — applicability not determined

The following may be reviewed as candidate guidance during formal risk assessment:
- ISO 12100, machinery risk assessment and risk reduction;
- ISO 13849-1, safety-related parts of control systems;
- IEC 60204-1, electrical equipment of machines;
- other standards or regulations identified from the final product classification, operating environment, jurisdiction, and intended use.

Listing a standard does not establish that it applies, that the robot is compliant, or that a particular performance level/category is required. Applicability, edition, exclusions, and legal obligations must be confirmed by a competent project review before design claims are made.

## 8. Traceability to safety architecture and subsystem documents

- HR-SAF-001 defines the proposed supervisory authority, states, command contract, fault handling, emergency-stop distinction, watchdog concepts, and recovery principles.
- HR-LOC-001/003 addresses candidate gait and support/stability reasoning; support geometry alone is not proof of dynamic stability.
- HR-LOC-004/005 addresses terrain adaptation, foothold planning, and whole-body feasibility.
- HR-NAV-001 addresses mission and motion planning boundaries.
- HR-NAV-002 addresses localization, uncertainty, and contact-aided estimation.
- HR-NAV-003 preserves unknown-space semantics, map freshness, and robot-dependent traversability.
- Mechanical design and irregular-terrain requirements remain governing sources for released geometry and physical capability; no unreleased concept parameter is credited in this analysis.

## 9. Verification planning and evidence gate

The verification items in each hazard record are proposed. No hazard control has been demonstrated by this document.

Before a control is credited, its evidence should identify:
- requirement and hazard IDs;
- exact robot configuration, hardware, firmware, and software versions;
- test/analysis method, setup, instrumentation, and calibration;
- environmental and load conditions;
- expected acceptance criteria and their derivation;
- raw results, anomalies, deviations, and reviewer;
- limitations and residual uncertainty.

Simulation and synthetic software tests can support model and logic verification but cannot alone demonstrate physical guarding, structural integrity, electrical protection, stopping behavior, or field safety.

Physical testing must not begin until the test fixture, energy limits, mechanical restraint/support, access controls, emergency response, and task-specific procedure have been reviewed for the actual hardware.

## 10. Open inputs required to mature this analysis

- released CAD and mechanical drawings, materials, joints, fasteners, guards, feet, and cable routing;
- mass properties, payload interface, load cases, structural margins, and intended service life;
- actuator/driver specifications, holding/backdrive/braking behavior, current/thermal limits;
- power/energy-storage/charging architecture and protective devices;
- compute, firmware, communications, watchdog, and independent inhibit architecture;
- selected sensors, calibration, coverage, localization/perception validity, and degraded modes;
- intended operating environment, autonomy level, operator proximity, and foreseeable misuse;
- maintenance, charging, transport, and test procedures;
- applicable jurisdiction, standards, and risk-acceptance authority.

## 11. Review outcome and change control

This is a living preliminary hazard register. New hazards, changed assumptions, incidents, design changes, and verification findings must be recorded with traceability. Hazard IDs should remain stable; revisions should update causes, consequences, controls, evidence, and open questions without silently deleting prior safety concerns.

**Current conclusion:** hazards have been identified at a preliminary system level, but risk is not yet evaluated and no control is credited as implemented or effective. The robot is not cleared for human-proximate operation, autonomous operation, or physical testing by this document.

## 12. Related documents

- [HR-SAF-001 — Safety Architecture and Supervisory Control](HR-SAF-001-safety-architecture.md)
- [Locomotion Architecture](../locomotion/README.md)
- [Autonomous Navigation Architecture](../navigation/HR-NAV-001-autonomous-navigation.md)
- [Localization and Sensor Fusion](../navigation/HR-NAV-002-localization-sensor-fusion.md)
- [Perception and Environment Mapping](../navigation/HR-NAV-003-perception-environment-mapping.md)
- [Irregular-Terrain Mission Requirements](../mechanical-design/irregular-terrain-requirements.md)
