# HR-NAV-003 — Perception and Environment Mapping

**Revision:** 0.1-draft  
**Date:** 2027-01-02  
**Status:** Proposed functional specification; no perception sensor, mapping algorithm, map product, or physical capability is selected, implemented, simulated, or validated.

## 1. Purpose

Define how the robot converts observations of its surroundings into a time-consistent, uncertainty-aware environment representation that can be consumed by HR-NAV-001 and HR-LOC-004.

The subsystem must distinguish four things that are often incorrectly conflated:

1. **Observation:** a sensor measurement with a timestamp, frame, calibration identity, and measurement uncertainty.
2. **Geometry:** an estimate of occupied space and/or observed terrain surface.
3. **Interpretation:** inferred properties such as surface class, slope, roughness, or traversability.
4. **Decision:** a planner's determination that a particular robot configuration and motion can safely attempt a region.

A perception output is not a motion authorization. Mapping does not replace localization, contact estimation, kinematic reachability, collision checking, or the independent safety supervisor.

## 2. System boundary and responsibilities

HR-NAV-003 is responsible for:
- ingesting timestamped observations from later-selected sensing sources;
- transforming observations into declared map frames using calibrated extrinsics and the current localization estimate;
- maintaining local and, where justified, global environment representations;
- distinguishing observed free space, occupied space, and unknown space;
- estimating terrain surface geometry and associated uncertainty;
- deriving robot-configuration-dependent traversability evidence;
- tracking observation age, map version, provenance, and health;
- publishing map updates and explicit invalidation/degradation events.

It does not:
- select or command sensors or actuators;
- estimate the robot pose as a replacement for HR-NAV-002;
- infer confirmed foot contact from visual/range observations alone;
- claim that a geometric free-space cell is reachable by the legs;
- guarantee stability or traction from appearance/classification alone;
- override HR-SAF or relax a hard motion constraint.

## 3. Candidate observation modalities

Potential modalities for a later trade study include:

| Modality | Potential contribution | Important limitations to evaluate |
|---|---|---|
| Monocular or stereo camera | Appearance, edges, texture, visual depth (stereo) | Lighting, texture, motion blur, scale/observability for monocular depth, occlusion |
| RGB-D or depth camera | Local surface depth and obstacle geometry | Range/field-of-view limits, sunlight and material sensitivity, missing/invalid depth, power and compute |
| 2D or 3D LiDAR | Range geometry and obstacle structure | Reflectivity, sparse returns, occlusion, motion distortion, mass/power/cost |
| Proprioceptive/kinematic data | Robot-relative geometry and motion consistency | Depends on released kinematics, calibrated joint feedback, and contact/slip assumptions |
| IMU | Motion compensation and orientation aiding | Does not directly observe terrain geometry; drift and timing/calibration errors |
| Contact/force sensing | Evidence about actual support and interaction | Local rather than anticipatory terrain coverage; hardware and calibration remain open |

These are alternatives, not an approved sensor suite. No camera, depth sensor, LiDAR, IMU model, force sensor, or sensor placement is declared installed or selected by this document.

A sensor trade study must include field of view, useful range, update rate, latency, synchronization, resolution, environmental robustness, mass, power, compute, mounting/extrinsics, calibration burden, and failure behavior. It must also consider whether the sensor can observe the ground ahead of the robot without excessive self-occlusion.

## 4. Coordinate frames and observation contract

Use explicit frames consistent with HR-NAV-002:
- **W:** navigation/world frame;
- **B:** robot body frame;
- **S_k:** sensor frame for sensor k;
- **M:** map frame, which may coincide with W only when explicitly declared.

The working body convention remains +X forward, +Y left, +Z up. Every observation and map must declare frame, transform direction, units, timestamp, clock identity, calibration version, and validity. Sensor-to-body transforms must come from calibrated mounting data, not visual assumptions.

A normalized observation record should include:
- schema version and sensor/source identifier;
- acquisition timestamp and clock domain;
- frame identifier and transform/calibration version;
- payload reference or measurement data;
- measurement validity and uncertainty model;
- sequence identifier;
- sensor health and any saturation/dropout flags.

Motion compensation must use time-aligned pose estimates. If an observation spans appreciable robot motion, the implementation must either compensate it using a documented method or expose the resulting distortion/uncertainty. It must not silently treat a moving scan or image as an instantaneous rigid snapshot.

## 5. Environment representation

The map is a set of aligned but semantically distinct layers. Each layer declares its spatial extent, resolution, frame, timestamp/update interval, validity, uncertainty, and provenance.

### 5.1 Occupancy and observed free space

Each spatial element represents one of:
- **OCCUPIED:** evidence of an obstacle or occupied volume;
- **FREE:** evidence that the represented volume was observed and is free under the sensor model;
- **UNKNOWN:** insufficient, stale, occluded, contradictory, or invalid evidence.

Unknown is not equivalent to free. Unobserved space behind an obstacle, outside sensor field of view, or beyond valid sensor range remains unknown.

A probabilistic occupancy representation may be considered, but its probability semantics, update model, saturation behavior, and treatment of correlated observations must be documented before implementation. A planner must apply an explicit unknown-space policy appropriate to the operating mode; this draft does not authorize optimistic traversal through unknown regions.

### 5.2 Elevation and surface geometry

Where sufficient observations exist, maintain a local terrain surface estimate such as:
- elevation/height relative to a declared reference;
- surface normal or local orientation;
- local height variation/roughness;
- discontinuities, edges, and gaps;
- confidence, support count, and observation age.

A 2.5D elevation map is a candidate representation for ground-oriented local planning, not a universal model. It may fail for overhangs, tunnels, vertical faces, stacked objects, or multiple surfaces at one horizontal coordinate. A 3D representation may be required if the mission and sensor trade study show those cases matter.

Missing elevation is explicitly invalid/unknown; it must not be interpolated into apparently certain ground without recording that it is inferred and assigning uncertainty.

### 5.3 Semantic and material interpretation

Optional labels may describe terrain appearance or inferred surface type. Each label must carry class confidence, model/version provenance, and an unknown/other outcome.

Visual classification does not directly measure friction, bearing strength, deformability, or load capacity. A semantic label such as soil, rock, grass, or metal must not be converted into a guaranteed friction coefficient or support capability without validated evidence for the relevant environment and contact conditions.

### 5.4 Traversability layer

Traversability is not an intrinsic property of terrain alone. It is conditional on:
- released robot geometry and body/leg envelope;
- released joint topology, link dimensions, mounting transforms, and joint limits;
- verified FK/IK and collision model;
- reachable foothold workspace and swing clearance;
- gait and support/contact schedule;
- mass properties, payload, and centre-of-mass uncertainty;
- actuator torque, speed, thermal, and power limits;
- slope, roughness, discontinuity, gap, and obstacle geometry;
- friction/traction assumptions and their uncertainty;
- localization and map uncertainty, age, and coverage;
- current robot health and HR-SAF restrictions.

The traversability output should therefore be parameterized by a **robot configuration ID** and relevant capability-model version. Until those inputs are released, the layer may publish geometry and generic observations but must not claim robot-specific passability.

Recommended result states are:
- TRAVERSABLE_CANDIDATE: no known hard constraint is violated under the named configuration and assumptions;
- NON_TRAVERSABLE: at least one hard constraint is known to be violated;
- UNKNOWN: evidence or released robot parameters are insufficient;
- DEGRADED: a result exists but is affected by stale, incomplete, or uncertain evidence.

TRAVERSABLE_CANDIDATE is a planning input, not a guarantee of successful traversal. HR-LOC must still check the specific foothold, trajectory, IK, collision, and support constraints; HR-SAF retains authority to inhibit motion.

## 6. Robot envelope, clearance, and map inflation

Obstacle clearance must account for the swept volume of the robot, not only the centre point of its body. The required envelope depends on the released body geometry, leg geometry, gait phase, body attitude, candidate foot trajectories, and configuration uncertainty.

A planner may use configuration-space obstacle inflation or an equivalent swept-volume collision check. The inflation margin must be derived from:
- geometric model uncertainty and manufacturing tolerance once available;
- localization and map uncertainty;
- motion/scan distortion and sensor error;
- control tracking error and expected body/leg excursion;
- an explicitly approved safety margin.

Do not select a fixed inflation radius from concept drawings or invent a numeric clearance in this draft. A single circular robot footprint may be insufficient for a long, articulated hexapod; a phase-dependent or conservative swept envelope may be required.

The mapping layer should preserve raw obstacle geometry separately from planner-specific inflated geometry so that changing the robot configuration or safety margin does not corrupt the underlying observations.

## 7. Local and global maps

### Local map
- bounded around the robot and the near-term planning horizon;
- high update priority and explicit maximum data age;
- used for immediate obstacle avoidance, terrain adaptation, and foothold screening;
- may be rolling or recentered, with transform/version changes recorded;
- invalidated or degraded when localization, sensor health, or temporal consistency is inadequate.

### Global map
- optional persistent representation for route planning and revisiting known areas;
- requires a declared world/map frame and localization correction strategy;
- must preserve provenance and uncertainty when observations are accumulated;
- must support loop-closure or pose-correction updates without leaving stale dependent paths marked valid.

Local and global maps must not be merged by silently overwriting contradictory observations. The fusion policy must account for pose uncertainty, observation age, sensor reliability, and dynamic-object behavior.

## 8. Temporal consistency and dynamic obstacles

Every observation and map layer must expose acquisition/update time, not only the time at which a consumer reads it.

The mapping service must:
- reject or explicitly handle out-of-order and duplicate observations;
- detect stale data and sensor dropouts;
- distinguish static structure from potentially dynamic objects where evidence permits;
- apply documented temporal decay or invalidation to dynamic occupancy;
- avoid clearing an occupied region solely because it was not re-observed;
- preserve uncertainty when observations conflict;
- invalidate affected local paths when new evidence changes obstacle or traversability status.

No decay constant, map refresh rate, maximum data age, or latency budget is approved here. These values depend on sensor selection, robot speed, stopping/recovery envelope, compute budget, and mission risk.

## 9. Mapping and perception pipeline

A candidate processing pipeline is:

1. Validate sensor health, timestamp, sequence, frame, and calibration identity.
2. Obtain the corresponding pose estimate and uncertainty from HR-NAV-002.
3. Transform and, where required, motion-compensate observations.
4. Filter invalid returns and identify sensor-specific artifacts without deleting valid obstacles by assumption.
5. Update occupancy and observed-free-space evidence.
6. Estimate surface/elevation features where coverage supports them.
7. Derive optional semantic and traversability evidence with explicit confidence and configuration provenance.
8. Apply local/global fusion and temporal consistency rules.
9. Publish a versioned map update, affected-region bounds, and health status.
10. Notify HR-NAV-001 and HR-LOC-004 so dependent paths/footholds can be re-evaluated.

The pipeline must preserve source observation IDs or equivalent provenance links so a derived cell/region can be traced back to its supporting measurements and processing configuration.

## 10. Output contracts

### EnvironmentMapMetadata
- schema version and map ID/version;
- map frame and transform version;
- spatial extent, resolution, and layer definitions;
- creation/update timestamps and clock identity;
- source observation range/IDs;
- localization and calibration versions;
- map health, coverage, and validity status.

### EnvironmentMapUpdate
- map ID and previous/new version;
- changed layer identifiers and affected spatial bounds;
- updated cells/voxels/features with values and uncertainty;
- observation provenance and timestamps;
- invalidation reason where applicable.

### TerrainAssessment
- region/foothold identifier and frame;
- geometry and surface-feature estimates;
- occupancy/unknown status;
- traversability state and confidence;
- robot configuration/capability-model version, if robot-specific;
- assumptions and hard constraints evaluated;
- observation age and provenance;
- explicit rejection/degradation reason.

### PerceptionHealth
- sensor/source health;
- timestamp synchronization status;
- calibration validity;
- map coverage and freshness;
- localization dependency status;
- processing latency/queue health;
- current degraded/invalid reasons.

Serialization and middleware remain open decisions. All outputs must be versioned, timestamped, and safe for consumers to reject when stale or incompatible.

## 11. Interfaces with other subsystems

| Consumer/provider | Contract |
|---|---|
| HR-NAV-002 Localization | Provides pose, covariance/uncertainty, frame transforms, timestamp, and estimator health; mapping reports sensitivity to localization degradation. |
| HR-NAV-001 Navigation | Consumes map layers, map versions, coverage, uncertainty, and invalidation events for global/local planning. |
| HR-LOC-004 Terrain Adaptation | Consumes local surface/obstacle geometry and candidate foothold assessments; performs its own released-kinematics and foothold feasibility checks. |
| HR-LOC-003 Stability/Support | May consume terrain/contact geometry as context; perception does not declare actual support contact or dynamic stability. |
| HR-SAF Safety Supervisor | Receives perception/map health and relevant hazard/degradation events; safety policy remains independent of the planner. |

A consumer must identify the exact map version used for each plan. If a map update invalidates the region intersecting an active path or swing trajectory, the consumer must revalidate or reject that plan before execution.

## 12. Failure and degraded behavior

- **Sensor unavailable/saturated:** mark affected coverage unknown or degraded; do not preserve stale free-space claims as current.
- **Invalid calibration/extrinsics:** reject affected observations and expose the mismatch.
- **Timestamp/clock inconsistency:** reject or quarantine observations that cannot be ordered/aligned reliably.
- **Localization degraded:** increase map uncertainty or invalidate updates according to a documented policy; do not fuse measurements using an assumed pose.
- **Occlusion/insufficient coverage:** retain unknown status.
- **Contradictory observations:** preserve conflict/uncertainty and apply a documented fusion policy; do not arbitrarily choose free space.
- **Dynamic obstacle detected:** invalidate intersecting local paths and request replanning.
- **Map memory/compute exhaustion:** report degraded/invalid status and defined coverage loss; never silently drop safety-relevant occupied regions.
- **Unknown robot configuration:** do not publish robot-specific traversability as approved.
- **Map version mismatch:** reject stale dependent plans or footholds pending revalidation.

HR-SAF must define the physical response to perception loss based on robot motion and stopping/recovery feasibility. This document does not prescribe abrupt motor shutdown as a universal safe response.

## 13. Verification and acceptance plan

No implementation or tests are claimed. Proposed verification includes:

1. Frame-transform tests with known sensor/body/world transforms and direction conventions.
2. Timestamp tests for delayed, duplicated, dropped, and out-of-order observations.
3. Synthetic occupancy tests verifying occupied/free/unknown semantics and conservative handling of occlusion.
4. Elevation-map tests with known planes, steps, discontinuities, missing returns, and multi-surface cases.
5. Uncertainty tests verifying that sparse, stale, or conflicting observations do not become falsely certain.
6. Motion-compensation tests with known sensor/robot trajectories.
7. Dynamic-obstacle tests verifying update, decay/invalidation, and local-path invalidation behavior.
8. Robot-envelope tests using synthetic articulated geometry, including body and leg swept volumes across gait phases.
9. Traversability tests proving that missing/unreleased geometry, unknown friction, unreachable footholds, collisions, or invalid localization cannot produce an unqualified traversable result.
10. Map-version tests verifying that consumers reject stale plans and incompatible map/configuration versions.
11. Fault-injection tests for sensor loss, calibration mismatch, localization degradation, memory pressure, and processing backlog.
12. Deterministic replay tests for identical observation logs, calibration, configuration, and software revision.

Acceptance thresholds must be derived after the sensor suite, robot geometry, mission envelope, compute platform, and safety policy are approved. Passing synthetic tests will not establish field performance or physical traversability.

## 14. Dependencies and unresolved decisions

Dependencies:
- selected sensors, placement, and calibration procedure;
- released body/leg geometry and robot configuration identifier;
- verified FK/IK, collision model, and swept-volume representation;
- HR-NAV-002 pose/uncertainty and time synchronization;
- HR-LOC gait/contact/foothold interfaces;
- HR-SAF degradation and hazard response;
- map storage, compute, memory, and logging budgets;
- representative datasets and reproducible simulation environments.

Open decisions:
- sensor suite and mounting positions;
- 2.5D versus 3D mapping scope;
- occupancy representation and sensor inverse models;
- elevation/surface estimation method;
- semantic classification scope and training/evaluation data, if used;
- local/global map persistence and fusion strategy;
- dynamic-object handling and temporal decay;
- robot-envelope and uncertainty inflation method;
- traversability model and evidence requirements;
- update rates, spatial resolution, data-age limits, and compute budget;
- serialization, middleware, and map storage.

No sensor, algorithm, map resolution, numeric threshold, hardware capability, or performance result is approved by this draft.

## 15. Related documents

- [HR-NAV-001 — Autonomous Navigation Architecture](HR-NAV-001-autonomous-navigation.md)
- [HR-NAV-002 — Localization and Sensor Fusion](HR-NAV-002-localization-sensor-fusion.md)
- [HR-LOC-004/005 — Terrain Adaptation and Whole-Body Control](../locomotion/HR-LOC-004-005-terrain-whole-body.md)
- [Irregular-Terrain Mission Requirements](../mechanical-design/irregular-terrain-requirements.md)
- [Software Architecture](../architecture/software-architecture.md)
