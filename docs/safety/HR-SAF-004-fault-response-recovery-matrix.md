# HR-SAF-004 — Fault Response and Recovery Matrix

**Revision:** 0.1-draft  
**Date:** 2027-01-02  
**Status:** Proposed system-level fault-response analysis; no response is implemented, tested, or physically validated.

## 1. Purpose and boundary

This document converts the fault classes and recovery principles in HR-SAF-001 into a traceable response matrix. It identifies the evidence needed to recognize a fault, the hazard context, the supervisory response to be considered, command handling, actuator/power decision factors, operator indication, latch/recovery conditions, and future verification evidence.

This is a preliminary design artifact. It is not a released fault-management specification, risk assessment, safety circuit design, or proof that any response is safe. The actual robot geometry, actuators, drivers, power topology, control architecture, sensors, support mechanics, payload, and operating environment remain unresolved.

The matrix deliberately does not prescribe universal servo de-energization, universal torque retention, fixed timeouts, stop distances, numeric thresholds, or safety categories. Those decisions require selected hardware, measured behavior, hazard review, and configuration-specific verification.

## 2. Governing response principles

1. **Safety authority:** only the safety supervisor may grant or revoke system-level motion permission. Navigation and locomotion cannot override an inhibit.
2. **Evidence before response:** distinguish a confirmed fault from an invalid or unavailable diagnostic signal. Unknown health is not healthy.
3. **Physical state matters:** response selection must account for body motion/attitude, gait phase, confirmed contacts, support polygon limitations, load path, payload, actuator holding/backdrive/braking behavior, gravity, stored energy, electrical isolation, and human exposure.
4. **No stale continuation:** do not continue indefinitely from stale commands, feedback, localization, perception, or contact estimates.
5. **Hard constraints remain hard:** collision, joint/actuator limits, electrical/thermal limits, and safety inhibits cannot be softened into planner cost weights.
6. **No automatic restart:** disappearance of a transient, communication restoration, reboot, watchdog reset, or power restoration does not itself clear a critical latch or authorize motion.
7. **Separate reset and arm:** reset acknowledges a cleared fault after checks; arming is a separate explicit authorization.
8. **Evidence levels remain distinct:** analysis, synthetic tests, simulation, bench tests, and physical validation are not interchangeable.

## 3. Response vocabulary

| Response | Meaning | Important limitation |
|---|---|---|
| REJECT | Reject a command or data item without changing the physical motion state by itself | If motion is already active, evaluate whether a separate hold/stop is required |
| RESTRICT | Enter a specifically defined degraded envelope | Allowed only when remaining capability and hard constraints are demonstrated |
| CONTROLLED_HOLD | Use functioning control to attempt a defined stabilization/hold behavior | Not assumed feasible after loss of control, support, or actuator authority |
| CONTROLLED_STOP | Execute a planned, controlled transition toward a defined stopped state | Requires functioning control and a validated stop strategy |
| EMERGENCY_RESPONSE | Invoke the separately engineered emergency-stop path | Exact electrical/mechanical effect is hardware-dependent |
| INHIBIT | Revoke normal motion authorization | Does not by itself establish a mechanically safe condition |
| FAULT_LATCH | Preserve a critical fault until authorized recovery checks and reset | Does not imply all power or torque must be removed |
| RECOVERY_CHECK | Permit diagnostics/inspection while normal motion remains unauthorized | Must not transition directly to motion |

These terms are supervisory intent labels, not selected actuator commands or hardware states.

## 4. Fault response matrix

### 4.1 Command and communication integrity

| Fault family / evidence | Hazards | Initial supervisory response | Command and actuator/power considerations | Indication, latch, and recovery | Future verification evidence |
|---|---|---|---|---|---|
| Stale, expired, duplicate, replayed, out-of-order, malformed, non-finite, wrong-frame, wrong-unit, or wrong-configuration command | HZ-04, HZ-08, HZ-14 | REJECT the affected command. If the active command stream becomes unavailable or invalid, evaluate mode-specific CONTROLLED_HOLD/CONTROLLED_STOP and possible INHIBIT. | Never substitute invalid values or silently reuse expired commands. Do not alter actuator power solely because one request is rejected; assess the current motion and support state. | Report source, sequence, age/validity, schema/configuration mismatch, and decision. Repeated or safety-relevant violations may latch according to approved policy. Recovery requires valid ordered traffic and explicit reauthorization where latched. | Unit/integration tests for each invalidity class, sequence replay, clock discontinuity, configuration mismatch, and behavior during active motion. |
| Loss of command channel / operator link | HZ-04, HZ-08, HZ-13, HZ-17 | Enter the pre-defined response for the active operating mode; consider CONTROLLED_HOLD or CONTROLLED_STOP if control remains trustworthy, otherwise INHIBIT/FAULT_LATCH. | Do not continue indefinitely on the last command. Preserve only the control authority required by an analyzed stop/hold strategy; no universal torque-off rule. | Distinguish link loss from operator-requested stop. Indicate loss and resulting mode locally if possible. Recovery requires stable channel, state reconciliation, operator acknowledgement, and separate re-arm if motion permission was revoked. | Fault injection during stationary and representative gait states; prove stale command expiry and no automatic resume after reconnection. |
| Feedback channel loss, stale feedback, corrupt values, or command/feedback association mismatch | HZ-01, HZ-04, HZ-05, HZ-08, HZ-14 | Reject affected feedback as current evidence; revoke affected motion permission and select hold/stop/inhibit based on affected joints and support role. | Do not replace missing feedback with the last sample and treat it as fresh. Evaluate whether remaining joints can maintain support; isolate a channel only if the selected driver architecture supports a validated method. | Identify joint/source, timestamp, sequence mismatch, and affected function. Critical loss remains latched until wiring/interface inspection and diagnostic checks pass. | Sensor/bus fault injection, stale-sample tests, joint-specific support analysis, and bench verification on selected actuator electronics. |
| Control-loop deadline miss, scheduler overrun, deadlock, watchdog event, or compute stall | HZ-01, HZ-04, HZ-05, HZ-14, HZ-16 | Revoke normal motion authorization. Use an independent watchdog/inhibit or pre-engineered response if available; enter FAULT_LATCH where required. | A software path that is itself stalled cannot be relied on to execute a controlled stop. Hardware response must account for load holding, support, braking, stored energy, and electrical fault conditions. | Record last valid cycle, watchdog source, reset cause, and configuration. Reboot enters BOOT_CHECK/DISARMED, never ACTIVE. Recovery requires integrity checks and explicit reset/re-arm. | Inject scheduler stalls, processor hangs, watchdog resets, and power-cycle events; demonstrate independent path behavior and no auto-restart. |

### 4.2 Localization, perception, and terrain

| Fault family / evidence | Hazards | Initial supervisory response | Command and actuator/power considerations | Indication, latch, and recovery | Future verification evidence |
|---|---|---|---|---|---|
| IMU invalid, saturated, stale, uncalibrated, or inconsistent with other state evidence | HZ-01, HZ-08, HZ-09, HZ-14 | Reject invalid state estimate. Restrict or stop terrain-dependent motion according to a reviewed mode; use CONTROLLED_HOLD only if independent evidence supports it. | Do not continue balance or attitude-sensitive control from stale inertial data. A fallback estimator must have a separately justified validity envelope. | Show estimator health, aiding sources, uncertainty/validity, and affected modes. Recovery requires sensor/configuration checks, calibration as applicable, estimator reinitialization, and explicit reauthorization. | Bias/saturation/dropout injection, timing tests, consistency checks, and hardware-specific estimator validation. |
| Localization invalid, diverged, excessively uncertain, or lost | HZ-01, HZ-02, HZ-09, HZ-10 | Stop or restrict navigation-dependent movement; prohibit new autonomous path execution while pose validity is insufficient. | A stationary hold may still require valid local attitude/contact feedback. Do not infer global position from IMU-only propagation without bounded evidence. | Distinguish degraded localization from total estimator failure. Recovery requires valid aiding/initialization and consistency checks; no automatic mission continuation. | Inject aiding loss, drift, jumps, relocalization, and frame/configuration mismatch; verify planner and safety gating. |
| Perception/map stale, invalid, uncalibrated, inconsistent, or containing unknown space in the planned path | HZ-02, HZ-09, HZ-10, HZ-18 | Reject the affected terrain assessment; prohibit treating unknown as free. Replan only from valid observations or enter a defined hold/stop. | No foothold or body trajectory may rely on invalid map data. Collision and robot swept-volume constraints remain hard. | Indicate map age, sensor health, calibration/version, and unknown coverage. Recovery requires fresh valid observations and map consistency. | Replay stale maps, inject sensor dropout/calibration errors, and test unknown-space and map-version gating. |
| Environment outside approved envelope or dynamic obstacle enters protected motion region | HZ-02, HZ-09, HZ-13, HZ-18 | Restrict or stop affected motion; use emergency response only when the approved emergency criteria/path apply. | Do not invent a retreat path. Any retreat requires validated localization, foothold/support, collision clearance, and actuator capability. | Report the violated envelope or obstacle evidence and affected region. Recovery requires the environment to return to the approved envelope and fresh perception. | Controlled environmental/obstacle scenarios with measured detection coverage and response timing after hardware selection. |

### 4.3 Contact, locomotion, and collision feasibility

| Fault family / evidence | Hazards | Initial supervisory response | Command and actuator/power considerations | Indication, latch, and recovery | Future verification evidence |
|---|---|---|---|---|---|
| Contact sensor invalid, contradictory, stale, or unavailable | HZ-01, HZ-08, HZ-10, HZ-14 | Do not classify commanded stance as confirmed contact. Restrict gait transitions; use hold/stop if support confidence is insufficient. | Do not transfer load to a foot based solely on commanded phase. Remaining support must be established from valid evidence and the released geometry. | Identify affected foot and evidence quality. Recovery requires sensor/connection checks and contact plausibility validation. | Contact signal fault injection, stance/swing boundary tests, and comparison against independent instrumentation. |
| Slip, unexpected contact loss, missed touchdown, or foothold failure | HZ-01, HZ-02, HZ-10, HZ-11 | Reassess support immediately; invoke only a validated recovery, CONTROLLED_HOLD, or CONTROLLED_STOP. If support cannot be established, INHIBIT/FAULT_LATCH may be required. | Do not assume another leg can accept load without checking workspace, actuator limits, body motion, load transfer, and collision. Do not command a blind compensating step. | Indicate affected leg, contact confidence, estimated slip/loss, body response, and chosen action. Critical support loss remains latched pending inspection/diagnostics. | Instrumented contact/slip tests on a restrained rig, staged terrain tests, and support/load-transfer analysis. |
| IK infeasible, joint limit conflict, self-collision, inter-leg interference, or swept-volume collision | HZ-02, HZ-03, HZ-10, HZ-15 | REJECT the infeasible trajectory before execution. If an active trajectory becomes infeasible due to state change, select a reviewed hold/stop. | Hard collision, joint, and actuator constraints cannot be treated as soft optimization penalties. No command may bypass lower-level limit enforcement. | Report constraint, affected links/joints, configuration, and trajectory segment. Recovery requires a newly feasible plan and valid state; repeated model mismatch may latch. | Property/unit tests for boundary conditions, collision regression suite, model-to-CAD consistency, and later guarded motion tests. |
| Gait/support estimator disagreement or support polygon no longer contains the relevant projected load estimate | HZ-01, HZ-02, HZ-10 | Treat static support metrics as indicators, not proof of dynamic stability. Restrict gait progression and select hold/stop only where feasible. | Do not assume a static polygon guarantees dynamic stability or that commanded stance implies load-bearing support. | Report supporting contacts, uncertainty, model assumptions, and estimator disagreement. Recovery requires validated contacts and a feasible support/motion state. | Simulation and instrumented tests across representative poses, terrain, payload, and dynamic transitions after model release. |

### 4.4 Actuators, power, structure, and payload

| Fault family / evidence | Hazards | Initial supervisory response | Command and actuator/power considerations | Indication, latch, and recovery | Future verification evidence |
|---|---|---|---|---|---|
| Actuator overcurrent, stall, tracking error, overtemperature, or internal fault | HZ-01, HZ-03, HZ-05, HZ-11, HZ-15 | Revoke affected motion permission; determine whether a controlled hold/stop, isolation, or emergency response is required from the fault and support context. | Do not continue loading a stalled/hot actuator. Do not automatically de-energize all joints; assess holding/backdrive, load transfer, thermal propagation, driver isolation, and support. | Identify actuator, measured/expected values, limit source, and affected load path. Latch critical faults; recovery requires cooling/inspection, electrical diagnostics, and approved component checks. | Current/thermal/stall fault injection on a protected bench; load/holding characterization and joint-specific response tests. |
| Brownout, undervoltage, overvoltage, overcurrent, short circuit, battery protection event, or loss of supply | HZ-01, HZ-05, HZ-06, HZ-07, HZ-16 | Prevent operation outside the approved electrical envelope. Trigger hardware protection and the analyzed system response; latch critical electrical events. | Electrical isolation/protection may override motion-hold preferences where continued energization creates a greater hazard. Evaluate remaining stored energy, rail sequencing, brake/hold behavior, and collapse/load-drop consequences. | Distinguish source fault, distribution fault, and monitored rail anomaly. Recovery requires electrical inspection, source/protection checks, and deliberate reset/re-arm. | Current-limited bench tests, protection coordination, brownout/recovery injection, thermal monitoring, and selected battery/driver supplier limits. |
| Structural damage, cracked link, loose fastener, joint retention failure, foot damage, or cable/connector damage | HZ-01, HZ-03, HZ-05, HZ-11, HZ-13, HZ-18 | Stop affected operation; if movement could worsen failure, inhibit it. Choose support/handling response based on the observed load path and accessible hazards. | Do not attempt autonomous compensation around an unknown structural failure. Avoid moving a damaged joint unless an approved procedure explicitly requires it. | Latch with component/location and inspection evidence. Recovery requires physical inspection, repair/replacement, fastener/retention checks, and configuration update. | Drawing/inspection criteria, proof/load tests, fastener retention checks, and post-repair functional inspection. |
| Unexpected, shifted, detached, or incompatible payload | HZ-01, HZ-02, HZ-03, HZ-12 | Stop or restrict motion; reject mission operation until payload configuration and attachment are confirmed. | Consider altered centre of mass, inertia, clearance, falling-object exposure, and load path. Do not infer payload compatibility from nominal mass alone. | Indicate payload/configuration mismatch and affected envelope. Recovery requires secure attachment, verified mass/dimensions/CoM envelope, and explicit configuration acceptance. | Payload interface inspection, representative load/retention tests, and configuration validation. |
| Joint/actuator mechanical jam or unexpected resistance | HZ-01, HZ-03, HZ-05, HZ-11, HZ-15 | Revoke affected trajectory; choose hold/stop/inhibit based on whether continued force could damage hardware or destabilize the body. | Avoid commanding greater torque to overcome an unexplained obstruction. Consider backdrive, stored elastic energy, pinch points, and load transfer. | Report joint, direction, measured effort/current, and motion discrepancy. Recovery requires obstruction removal under safe maintenance procedure and mechanical inspection. | Guarded obstruction tests, current/force characterization, and recovery procedure demonstration on selected hardware. |

### 4.5 Emergency stop, maintenance, and recovery integrity

| Fault family / evidence | Hazards | Initial supervisory response | Command and actuator/power considerations | Indication, latch, and recovery | Future verification evidence |
|---|---|---|---|---|---|
| Emergency-stop input activated or external safety inhibit asserted | HZ-02, HZ-03, HZ-04, HZ-05, HZ-13, HZ-17 | Invoke the separately engineered EMERGENCY_RESPONSE path; revoke normal motion authorization and latch the event. | The actual circuit/response must be designed for selected actuators, power, braking/holding, stored energy, and support. Do not route E-stop solely through ordinary software command queues. | Provide unambiguous active indication. Reset must not initiate motion. Recovery requires cause removal, inspection as appropriate, explicit reset, RECOVERY_CHECK, and separate arm. | Independence tests from normal command transport, hardware path tests, reset/no-restart tests, and guarded physical validation. |
| Power/compute reboot, brownout recovery, or communication restoration | HZ-04, HZ-06, HZ-07, HZ-14, HZ-16 | Enter BOOT_CHECK then DISARMED or FAULT_LATCHED as appropriate; no automatic return to READY/ACTIVE. | Reconcile actuator and physical state before any command. Do not assume retained commands, joint positions, or contact state remain valid after restart. | Report reset cause and pre-reset state if recoverable. Recovery requires configuration integrity, diagnostics, physical support assessment, explicit reset and separate arm. | Power-cycle/reboot/reconnect tests during representative states; verify no stale command replay or automatic motion. |
| Maintenance access, setup, transport, or handling while hazardous energy/motion may remain | HZ-03, HZ-04, HZ-06, HZ-07, HZ-13, HZ-17 | Enter MAINTENANCE with motion disabled; apply the approved energy isolation/restraint procedure before access. | Software disarm alone is not proof of isolation. Account for gravity, stored mechanical/electrical energy, battery, capacitors, backdrivable joints, and suspended loads. | Display maintenance state and isolation status only when positively established. Exit requires area clearance, guards/restraints restored, inspection, RECOVERY_CHECK, and separate arm. | Procedure review, interlock tests, representative maintenance-task validation, and physical isolation verification. |

## 5. Recovery state sequence

The following sequence is a proposed lifecycle, not an implemented state machine:

1. **Detect and classify:** preserve source evidence, timestamps, validity, configuration identity, and affected functions.
2. **Contain:** reject unsafe requests and revoke normal motion permission as required.
3. **Select response:** choose RESTRICT, CONTROLLED_HOLD, CONTROLLED_STOP, EMERGENCY_RESPONSE, or INHIBIT using the approved fault-specific design. Do not assume all are available after the fault.
4. **Latch:** preserve critical fault identity and response history; transient disappearance does not clear it.
5. **Make the physical condition inspectable:** determine support, load, energy, thermal, electrical, and human-exposure implications before access or further motion.
6. **Correct cause:** repair, replace, isolate, recalibrate, or explicitly resolve the initiating condition under an approved procedure.
7. **RECOVERY_CHECK:** validate configuration, actuator/driver, power, sensors, communications, contacts, mechanical condition, and required environmental conditions.
8. **Authorized reset:** clear the latch only after required evidence passes. Reset does not authorize motion.
9. **Separate arm:** require explicit operator authorization and all arming preconditions.
10. **Restricted functional check:** where required, perform a bounded check under a reviewed fixture/procedure before returning to normal operation.

A recovery step that requires physical handling must first establish a safe method to support and restrain the robot. No person should place hands in a leg/joint workspace based only on a software DISARMED or MAINTENANCE label.

## 6. Fault response decision inputs

Before approving a row for implementation, record at minimum:

- exact fault definition, diagnostic source, validity, detection coverage, and false-positive/false-negative behavior;
- robot configuration, firmware, and safety-policy versions;
- body pose/velocity and current gait phase, where valid;
- confirmed contact set and confidence, not commanded stance phase;
- mechanical load path, payload, centre-of-mass assumptions, and support consequences;
- actuator holding, braking, backdrive, torque/current limits, and thermal behavior;
- power topology, isolation/protection behavior, stored energy, and restart characteristics;
- communication and compute independence of the proposed response;
- nearby people/property, accessibility, and operator response assumptions;
- reset authority, inspection requirements, and recovery acceptance evidence.

If any safety-critical input is unavailable, the response must explicitly state how uncertainty is handled. It must not silently substitute a nominal or stale value.

## 7. Traceability to preliminary hazards and requirements

The following links indicate intended coverage for review. They do not prove mitigation or complete traceability.

| Fault family | Hazard links | Requirement links |
|---|---|---|
| Command/data invalidity and channel loss | HZ-04, HZ-08, HZ-13, HZ-17 | SAF-REQ-003–007, 030, 035, 037 |
| Feedback loss and control deadline/watchdog | HZ-01, HZ-04, HZ-05, HZ-08, HZ-14 | SAF-REQ-004, 006–011, 020, 030, 035 |
| IMU/localization/perception/map invalidity | HZ-01, HZ-02, HZ-08, HZ-09, HZ-10, HZ-14, HZ-18 | SAF-REQ-008–009, 013–016, 028, 030, 034 |
| Contact loss, slip, and foothold failure | HZ-01, HZ-02, HZ-10, HZ-11 | SAF-REQ-012–019, 024–025, 030, 033–034 |
| IK infeasible, collision, and support disagreement | HZ-01, HZ-02, HZ-03, HZ-10, HZ-15 | SAF-REQ-010, 014–020, 026, 030, 034 |
| Actuator, thermal, jam, and structural faults | HZ-01, HZ-03, HZ-05, HZ-11, HZ-15 | SAF-REQ-020, 024–026, 029–030, 033, 035 |
| Power/electrical/energy-storage faults | HZ-01, HZ-05, HZ-06, HZ-07, HZ-16 | SAF-REQ-021–024, 030, 033, 035–036 |
| Payload/configuration fault | HZ-01, HZ-02, HZ-03, HZ-12 | SAF-REQ-025, 027, 030 |
| Emergency stop, reboot, and unexpected restart | HZ-02, HZ-03, HZ-04, HZ-05, HZ-13, HZ-14, HZ-16, HZ-17 | SAF-REQ-001–002, 031–037 |
| Maintenance and environmental exposure | HZ-03, HZ-06, HZ-07, HZ-13, HZ-17, HZ-18 | SAF-REQ-026, 028–029, 032, 036–037 |

The matrix is a review index. The project must reconcile each row against the authoritative hazard descriptions and requirement wording when those baselines change.

## 8. Verification strategy

No implementation or verification is claimed. Future evidence should include:

- review of each fault trigger and diagnostic evidence against selected sensors/controllers;
- state-transition and latch/reset unit tests;
- command/feedback corruption, loss, replay, and timing fault injection;
- simulation of gait-phase/support-dependent response alternatives;
- actuator and power bench tests using current-limited, guarded fixtures;
- independent emergency-stop path tests after circuit selection;
- structural and payload inspection/proof evidence;
- guarded physical tests of controlled stop, emergency response, support retention, and recovery only after a reviewed test plan;
- traceability review linking each implemented response to hazard, requirement, configuration, and evidence artifact.

A software test cannot establish mechanical support retention, electrical isolation effectiveness, thermal safety, or safe human access. Physical validation requires the actual robot configuration, appropriate restraint/guarding, emergency provisions, instrumentation, and an approved procedure.

## 9. Open decisions and release blockers

- released CAD, mass properties, joint workspace, load paths, and support geometry;
- selected actuator/driver model, braking/holding/backdrive behavior, and manufacturer limits;
- power topology, battery/energy storage, isolation, fusing/protection, and stored-energy discharge;
- compute architecture, watchdog independence, command rates, bus topology, and timing budgets;
- contact/force sensing and validity criteria;
- localization/perception architecture and degraded-mode capability;
- operator emergency-stop hardware, placement, indication, and reset behavior;
- operating environment, human proximity, payload, maintenance, and handling procedures;
- hazard risk evaluation, applicable standards, acceptance authority, and residual-risk review;
- numeric thresholds and acceptance criteria derived from measured/approved component and system data.

No fault response in this document is approved for hardware implementation. No numerical threshold, stopping distance/time, safety category, performance level, or compliance claim is established.

## 10. Current engineering conclusion

HR-SAF-004 provides a preliminary fault-family response and recovery framework linked to HR-SAF-002 hazards and HR-SAF-003 requirements. It is **PROPOSED** only. It does not establish implemented fault handling, safe stopping, emergency-stop effectiveness, recovery capability, or physical safety.

## 11. Related documents

- [HR-SAF-001 — Safety Architecture and Supervisory Control](HR-SAF-001-safety-architecture.md)
- [HR-SAF-002 — Preliminary Hazard Analysis](HR-SAF-002-preliminary-hazard-analysis.md)
- [HR-SAF-003 — Preliminary Safety Requirements and Traceability](HR-SAF-003-safety-requirements-traceability.md)
- [Locomotion Architecture](../locomotion/README.md)
- [Autonomous Navigation Architecture](../navigation/HR-NAV-001-autonomous-navigation.md)
- [Localization and Sensor Fusion](../navigation/HR-NAV-002-localization-sensor-fusion.md)
- [Perception and Environment Mapping](../navigation/HR-NAV-003-perception-environment-mapping.md)
- [Irregular-Terrain Mission Requirements](../mechanical-design/irregular-terrain-requirements.md)
