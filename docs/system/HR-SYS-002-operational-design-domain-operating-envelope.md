# HR-SYS-002 — Operational Design Domain and Operating Envelope

**Revision:** 0.1-draft  
**Date:** 2027-01-02  
**Status:** Proposed ODD and operating-envelope framework. No numerical operating limit, terrain capability, or operational permission is released.

## 1. Purpose

Define a structured, measurable description of the conditions in which a specific Hexapod Robotics configuration is intended to operate, and distinguish:
- the **Operational Design Domain (ODD):** external and mission conditions under which a function is intended to operate;
- the **engineering operating envelope:** measurable bounds on terrain, motion, loads, environment, energy, sensing, and system state;
- the **verified capability envelope:** the subset supported by configuration-specific analysis and evidence;
- the **authorized operating envelope:** the subset explicitly approved for a particular activity, site, configuration, supervision model, and release.

These sets must not be treated as interchangeable. A mission aspiration or simulation scenario does not become an operating permission. The authorized envelope cannot exceed the verified capability envelope, and the verified capability envelope cannot exceed released design constraints.

This document is a framework for defining the domain. It is not a performance specification, test authorization, risk acceptance, or release to operate.

## 2. Source baseline and limits

The project mission intent is six-legged ground locomotion over uneven terrestrial terrain. Wall climbing, ceiling climbing, near-vertical climbing, and flight are excluded from the initial release scope.

The existing irregular-terrain requirements state that "uneven ground" is a mission category, not a quantified capability. Maximum obstacle height, gap width, slope, cross-slope, roughness, friction, speed, payload, and operating duration remain TBD.

The provisional U1/U2/S1/S2 terrain variations (0.10, 0.15, 0.20, and 0.30 times the candidate combined femur/tibia length) are simulation screening points only. They are not approved design limits, verified capabilities, or operational permissions. No absolute terrain dimensions can be derived until the mechanical geometry is released.

No physical locomotion, terrain perception, autonomous navigation, sensor installation, simulation, or validation result is claimed.

## 3. ODD and envelope hierarchy

The project shall maintain four distinct records:

1. **Mission domain (intent):** qualitative mission and exclusions approved by the project.
2. **Candidate engineering envelope:** proposed parameters and test points used to drive design and analysis.
3. **Verified capability envelope:** conditions for which the exact configuration has sufficient analytical, simulation, component, and/or physical evidence.
4. **Authorized operational envelope:** conditions approved by the responsible authority for a named configuration, activity, site, supervision mode, and duration.

A value can progress only with traceable source, rationale, owner, method, evidence, review, and approval. A missing value remains UNKNOWN/TBD; it must not be silently replaced by a conservative-looking guess.

The operational domain must be represented as a set of simultaneous constraints, not independent maxima. For example, the maximum slope cannot be combined automatically with maximum payload, speed, terrain roughness, and cross-slope unless that combination has been assessed and supported.

## 4. ODD definition matrix

Every release-specific ODD must address the following dimensions.

| Domain dimension | Required description | Current status |
|---|---|---|
| Mission/task | Walk, stand, turn, traverse, recover, navigate, or other bounded task | Ground locomotion intent only; task set TBD |
| Deployment setting | Controlled indoor test area, controlled outdoor site, or other named setting | TBD |
| Surface type | Rigid, compliant, granular, deformable, contaminated, wet, loose, or mixed | TBD |
| Terrain geometry | Height variation, obstacle height/depth/width/edge, gap, step, slope, cross-slope, roughness | TBD |
| Traction/contact | Friction/traction assumptions, contact patch, surface stability, slip conditions | TBD |
| Terrain stability | Fixed, movable, collapsing, vegetation-covered, loose debris, or unknown | TBD |
| Operating space | Clearances, boundaries, overhead constraints, drop-offs, confined areas | TBD |
| Human/animal presence | Exclusion, controlled access, supervised proximity, or other explicitly assessed case | TBD |
| Other moving objects | People, animals, vehicles, machinery, mobile robots | TBD |
| Visibility/lighting | Illumination, contrast, occlusion, dust/fog and sensing-specific limits | TBD |
| Weather/environment | Temperature, rain, moisture, wind, dust, ingress, electromagnetic conditions | TBD |
| Communication | Local control, tether, wireless link, latency, coverage, interference, loss behavior | TBD |
| Localization/perception | Required state/map quality, uncertainty, freshness, sensor health and degraded modes | TBD |
| Robot configuration | Geometry, joints, actuators, feet, mass properties, payload, software, calibration | Not released |
| Motion | Speed, acceleration, turning, body motion, gait, duty factor, step frequency | TBD |
| Energy/thermal | Supply, state of charge, current, voltage, temperature, runtime, charging state | Architecture TBD |
| Supervision | Operator location, line of sight, control authority, response/stop responsibilities | TBD |
| Lifecycle state | Operation, setup, maintenance, charging, transport, recovery | Must be bounded separately |

Each parameter must have units, frame/reference, measurement method, uncertainty, validity interval, applicable configuration, and approved boundary where quantitative.

## 5. Terrain and obstacle taxonomy

### 5.1 Scenario classes

The following classes are inherited as candidate analysis scenarios from the irregular-terrain mission requirements. They define what to study, not where the robot is allowed to operate.

| Scenario class | Key phenomena to characterize | Status |
|---|---|---|
| Flat rigid reference surface | Baseline contact, gait, body attitude, foot placement | Candidate baseline |
| Uneven height field | Different touchdown elevations, posture adaptation, reachability, support | Required analysis scenario; dimensions TBD |
| Isolated low obstacle/rock | Swing clearance, foothold placement, edge contact, collision | Required analysis scenario; dimensions TBD |
| Ramp / longitudinal slope | Surface normal, traction, body pitch, support-force feasibility | Required analysis scenario; angle TBD |
| Cross-slope | Roll posture, lateral load transfer, reachability, slip margin | Required analysis scenario; angle TBD |
| Mixed transition | Transition between flat, uneven, and sloped regions with uncertain contacts | Later integration scenario; sensing TBD |
| Gap / discontinuity | Bridging reach, foot support area, edge stability, fall consequence | Geometry and permission TBD |
| Deformable or loose surface | Sinkage, shear failure, changing contact geometry, traction uncertainty | Excluded from initial permission pending dedicated assessment |
| Stairs / repeated steps | Repeated edge contacts, body clearance, support transitions | Not in initial approved scope |
| Drop-off / ledge / elevated edge | Fall consequence, detection, stopping margin, access boundary | Not in initial approved scope |

### 5.2 Provisional simulation screening points

The existing requirements define these dimensionless candidate points using (L_{leg}=L_f+L_t), where the lengths are still candidate parameters:

| Case | Provisional vertical terrain variation | Intended analysis question | Permission |
|---|---:|---|---|
| U1 | (0.10 L_{leg}) | Different foot-contact elevations and modest unevenness | Simulation screening only |
| U2 | (0.15 L_{leg}) | Swing clearance, foothold selection, posture adaptation | Simulation screening only |
| S1 | (0.20 L_{leg}) | First elevated-obstacle feasibility case | Simulation screening only |
| S2 | (0.30 L_{leg}) | Reach, collision, torque, and stability limitations | Stretch simulation screening only |

These ratios are not verified achievable heights. The final terrain description must also specify horizontal depth, top width, edge radius/shape, approach direction, spacing, surface material, friction assumptions, and whether the obstacle is fixed or movable. Height alone is not a sufficient obstacle definition.

Absolute millimetre values must not be assigned until the geometry and relevant leg dimensions are extracted from controlled engineering sources and released.

## 6. Robot-dependent constraints

Traversability is not a property of terrain alone. For each terrain cell, foothold, or planned body/leg trajectory, feasibility depends on the released robot configuration, including:

- body and leg geometry, joint locations, link lengths, joint limits, and collision envelope;
- foot geometry, contact mechanics, friction assumptions, and confirmed contact state;
- actuator torque/speed/current/thermal limits, transmission behavior, and power availability;
- structural strength, stiffness, fastener retention, and allowable loads;
- mass, center of mass, inertia, payload, and payload attachment;
- gait timing, duty factor, body trajectory, support transitions, and dynamic effects;
- localization, map, terrain classification, contact, and state-estimation uncertainty;
- stopping, holding, recovery, and safety-supervisor response.

Hard constraints such as joint limits, collision, structural limits, actuator limits, and safety inhibits must not be converted into soft optimization preferences. An unknown or unobserved terrain region is not free or traversable by default.

## 7. Motion and locomotion envelope

The following values must be defined for each released mode and configuration; none is approved by this draft:

- translational and rotational speed bounds;
- acceleration, deceleration, jerk, and body angular-rate bounds;
- joint position, velocity, acceleration, torque, and thermal limits;
- gait families, phase relationships, duty factor, step frequency, and transition conditions;
- swing height, foothold search region, body clearance, and leg workspace;
- allowable body attitude, height, and motion during stance and transitions;
- contact confidence, slip detection, support transition, and recovery conditions;
- collision clearance and swept-volume constraints;
- stopping/holding behavior and validated response envelope.

The tripod gait and duty factor 0.65 remain candidate concepts only. Neither is an approved universal gait or operating parameter. Gait selection must depend on terrain, contact confidence, load, dynamics, and validated stability margins.

No maximum speed, acceleration, gait frequency, slope, or stop distance is established.

## 8. Payload and mass-property envelope

For every payload configuration, record:
- payload identity, purpose, mass, dimensions, mounting interface, retention method;
- payload center of mass and inertia relative to the robot body frame;
- total robot mass and center of mass, including battery and attachments;
- allowable distribution and variation, installation verification, and failure consequences;
- impact on actuator loads, structural loads, support margins, traction, power, thermal behavior, and recovery.

Payload capacity must not be inferred from visual proportions, estimated total mass, or an untested actuator rating. Any payload or mounting change that affects mass properties requires impact assessment and may invalidate previous evidence.

Current payload and mass-property envelope: **TBD / NOT RELEASED**.

## 9. Environmental and site envelope

Each intended site must be described in a site-specific record. It must identify ground support capacity, boundaries, obstacles, overhead clearance, drop-offs, lighting, weather, temperature, moisture, dust, electromagnetic environment, communication coverage, access control, and emergency access.

No indoor or outdoor environment is currently authorized. The initial mission intent does not imply permission to operate in public areas, traffic, crowded spaces, near children or animals, on stairs, near unguarded edges, in water, in hazardous atmospheres, or on unknown/unstable surfaces.

Environmental limits must be derived from actual component ratings, sensing performance, material behavior, electrical protection, thermal analysis, and verification evidence.

## 10. Human exposure and supervision constraints

For each operating mode, specify:
- operator and supervisor roles, competence, location, and line of sight;
- persons permitted inside the operating area and the basis for that permission;
- physical boundary/guarding and access-control strategy;
- complete robot swept volume, leg/foot workspace, payload and cable envelope;
- means to inhibit motion and initiate the applicable stop/emergency response;
- communication/telemetry freshness and operator awareness;
- safe approach, inspection, handling, recovery, and maintenance states.

No numerical separation distance or human-proximity permission is set here. A camera, warning, software geofence, or remote stop command is not automatically an adequate safeguard. Human proximity must be explicitly assessed and supported for the exact configuration and activity.

## 11. Localization, perception, and map validity domain

Any navigation or terrain-aware operation must specify the conditions under which state estimates and environmental representations are valid:
- coordinate frames, calibration state, timestamp synchronization, and data age;
- pose/velocity uncertainty and estimator health;
- map resolution, coverage, update rate, confidence, and unknown-space representation;
- terrain classification confidence and surface/edge observability;
- contact confirmation, slip state, and foothold confidence;
- sensor obstruction, saturation, dropout, interference, and degraded modes.

Required numerical quality thresholds are TBD and must be derived from robot geometry, clearance, motion, stopping behavior, and hazard analysis. Invalid, stale, or unknown data must cause a defined degraded response; it must not be silently interpreted as safe terrain.

## 12. ODD monitoring, boundary detection, and response

A future implementation must monitor relevant domain conditions and identify when the robot approaches, reaches, or cannot determine whether it remains inside the authorized envelope.

For each monitored parameter define:
- source sensor/estimate and independent plausibility checks where required;
- measurement uncertainty, update rate, freshness, and diagnostic coverage;
- warning, inhibit, controlled response, emergency response, and recovery conditions;
- response when a parameter is unavailable or contradictory;
- logging and operator indication;
- verification method and acceptance criteria.

No thresholds or response timings are defined here. A boundary monitor is not implemented by documenting it. The appropriate response depends on the actual mechanics, support state, energy architecture, and hazards; universal torque-off is not presumed safe.

## 13. Operating envelope record template

Each proposed or released limit must be represented with at least these fields:

| Field | Meaning |
|---|---|
| Parameter ID | Stable unique identifier |
| Parameter name | Physical or operational quantity |
| Value / interval | Numeric value, bounded interval, categorical value, or UNKNOWN |
| Unit / frame | Unit and coordinate/reference convention |
| Boundary type | Hard limit, warning threshold, nominal target, exclusion, or assumption |
| Configuration applicability | Hardware/software/calibration/payload identity |
| Operating mode | Mode(s) for which the limit applies |
| Source / rationale | Requirement, analysis, supplier rating, measurement, or risk decision |
| Uncertainty | Measurement/model uncertainty and confidence |
| Verification evidence | Test/analysis/simulation record and exact revision |
| Owner / reviewer | Responsible engineer and independent reviewer |
| Status | PROPOSED, TBD, ANALYZED, VERIFIED, APPROVED, RELEASED, SUPERSEDED |
| Change impact | Required re-analysis/re-test/re-approval triggers |

A single table of independent maximum values is insufficient where parameters interact. The released envelope must define permitted combinations or validated operating regions.

## 14. Candidate parameter register

| ID | Parameter group | Required quantities | Current status |
|---|---|---|---|
| ODD-001 | Terrain geometry | Height variation, obstacle dimensions, gaps, slope, cross-slope, roughness | TBD |
| ODD-002 | Surface/contact | Material, compliance, friction, contamination, stability | TBD |
| ODD-003 | Locomotion | Speed, acceleration, gait, duty factor, step frequency, body motion | TBD |
| ODD-004 | Kinematics/collision | Joint ranges, workspace, self-collision, ground/body clearance | TBD |
| ODD-005 | Loads/payload | Total mass, CoM, inertia, payload and attachment limits | TBD |
| ODD-006 | Actuation/structure | Torque, speed, current, thermal, structural and fastener limits | TBD |
| ODD-007 | Environment | Temperature, moisture, dust, wind, ingress, lighting, EMI | TBD |
| ODD-008 | Human exposure | Access, proximity, guarding, supervision, operator response | TBD |
| ODD-009 | Localization/perception | Uncertainty, data age, coverage, confidence, degraded-state thresholds | TBD |
| ODD-010 | Energy | Voltage/current, stored energy, state-of-charge, runtime, charging | TBD |
| ODD-011 | Communication | Latency, freshness, loss, coverage, authentication, local intervention | TBD |
| ODD-012 | Recovery | Stop/hold, support retention, manual recovery, isolation | TBD |

## 15. Evidence and progression criteria

A parameter can be promoted only through evidence appropriate to the claim:
- **PROPOSED:** candidate for analysis; no evidence of feasibility.
- **ANALYZED:** supported by documented calculations using controlled inputs and stated assumptions; not physically verified.
- **SIMULATED:** evaluated in a documented model with scenario coverage, model limitations, and correlation status; not automatically physically verified.
- **VERIFIED:** acceptance criteria passed using an approved method for the exact configuration and evidence level.
- **APPROVED:** authorized technical review accepts the parameter/region for a stated purpose.
- **RELEASED:** included in a controlled configuration-specific operating envelope with all required safety and operational approvals.
- **SUPERSEDED:** replaced with full history retained.

A simulation result cannot be labelled VERIFIED for physical capability unless the verification claim is explicitly limited to the model/software property being tested. Evidence must retain raw data, configuration, method, calibration, uncertainty, anomalies, and reviewer disposition.

## 16. Relationship to verification and safety documents

- HR-SYS-001 defines intended use, lifecycle, candidate modes, users, and exposure context.
- The irregular-terrain mission requirements define candidate terrain analysis scenarios and provisional U1/U2/S1/S2 simulation points.
- HR-LOC documents candidate gait, support, foothold, and whole-body planning concepts.
- HR-NAV documents localization, perception, mapping, and navigation contracts.
- HR-SAF-002 must use the ODD and exposure combinations to refine hazard scenarios and risk evaluation.
- HR-SAF-003 must derive measurable safety requirements from approved ODD boundaries.
- HR-SAF-004 must define fault responses for loss or uncertainty of ODD validity.
- HR-SAF-005 must include representative tests at domain boundaries and relevant combined conditions.
- HR-SAF-006 may support an operational claim only for the exact released ODD, configuration, site, activity, and supervision model.

## 17. Review checklist

Before an ODD revision is accepted as an engineering baseline, reviewers must confirm:
- each domain dimension is defined, excluded, or explicitly marked TBD with an owner;
- no candidate simulation point is represented as operational capability;
- parameter units, frames, uncertainty, configuration, and evidence are specified;
- interacting limits and combined conditions are addressed;
- robot geometry, mass properties, actuation, structure, and sensor dependencies are explicit;
- human exposure, site boundaries, supervision, and emergency intervention are included;
- unknown/out-of-domain behavior has a defined design requirement;
- proposed limits trace to hazards, requirements, and verification evidence;
- change-impact and revalidation triggers are defined.

Acceptance of an ODD document does not by itself authorize a test or operation. Separate test readiness, risk review, configuration release, and activity authorization remain mandatory.

## 18. Current engineering conclusion

HR-SYS-002 establishes a structured ODD and operating-envelope framework for the Hexapod Robotics project. It distinguishes mission intent, candidate engineering limits, verified capability, and authorized operation; defines terrain, motion, load, environment, human exposure, sensing, communication, and recovery dimensions; and establishes evidence/status rules.

All quantitative operating limits remain TBD. U1/U2/S1/S2 remain simulation screening points only. No terrain, payload, speed, slope, environment, human-proximity, or autonomous-navigation envelope is verified or released. This document does not authorize fabrication, energization, actuator motion, bench testing, integrated testing, physical validation, or operation.

## 19. Related documents

- [System Context Documents](README.md)
- [HR-SYS-003 — System Requirements and Interface Definition](HR-SYS-003-system-requirements-and-interface-definition.md)
- [HR-SYS-001 — Intended Use, Operational Concept and Exposure Definition](HR-SYS-001-intended-use-operational-concept-exposure-definition.md)
- [Irregular-Terrain Mission Requirements](../mechanical-design/irregular-terrain-requirements.md)
- [Locomotion Architecture](../locomotion/README.md)
- [Autonomous Navigation Architecture](../navigation/HR-NAV-001-autonomous-navigation.md)
- [Localization and Sensor Fusion](../navigation/HR-NAV-002-localization-sensor-fusion.md)
- [Perception and Environment Mapping](../navigation/HR-NAV-003-perception-environment-mapping.md)
- [Safety Engineering Documents](../safety/README.md)
- [HR-SAF-006 — Safety Case and Evidence Argument](../safety/HR-SAF-006-safety-case-evidence-argument.md)
