# HR-NAV-001 — Autonomous Navigation Architecture

**Revision:** 0.1-draft  
**Date:** 2027-01-02  
**Status:** Proposed architecture; no localization, mapping, planning, simulation, or hardware implementation is claimed.

## Purpose and boundary

Define the navigation layer that turns a mission goal into a route and sequence of local motion requests. Navigation answers **where to go and which route to attempt**. HR-LOC answers **how to move the body and legs to execute an authorized local motion**.

## Functional decomposition

1. **Mission Manager:** validates goals, constraints, and completion conditions.
2. **Global Path Planner:** searches a route through the known environment representation.
3. **Local Motion Planner:** evaluates nearby obstacles, terrain changes, and feasible local motion.
4. **Navigation Controller:** converts the selected local path into bounded motion requests.
5. **Localization and Mapping Services:** provide pose, uncertainty, and environment maps.
6. **Safety Supervisor:** independently constrains or inhibits navigation and locomotion.

Perception and localization are shared services, not merely sequential blocks in a pipeline.

## Localization state

The state includes estimated position/orientation, velocity estimates where available, coordinate frame, timestamp, covariance or another explicit uncertainty representation, estimator health, and source provenance.

Potential future inputs include IMU, joint/leg odometry, contact information, and exteroceptive sensing. No camera, LiDAR, depth sensor, GNSS, or SLAM implementation is selected here.

An IMU alone does not provide bounded long-term global position. Dead-reckoning or SLAM must state drift, observability, calibration, and environmental limitations.

## Environment representations

The architecture may consume aligned map layers:
- occupancy: occupied/free/unknown;
- elevation: surface height;
- traversability: terrain suitability for the currently released robot capabilities;
- uncertainty: confidence and observation age.

A free occupancy cell is not automatically traversable. Traversability must account for body/leg geometry, reachable footholds, support/contact feasibility, collision clearance, terrain slope/roughness, friction assumptions, and sensing uncertainty.

Every map declares frame, resolution, timestamp, and validity.

## Global and local planning

The global planner proposes a route to the destination using valid map data and mission constraints. The local planner checks the immediate neighborhood and generates a short-horizon path or motion request compatible with HR-LOC.

Candidate path cost:

\[
J(\pi)=w_dC_{distance}+w_tC_{terrain}+w_rC_{risk}+w_uC_{uncertainty}
\]

Weights are not approved. Collision, prohibited terrain, invalid localization, and safety restrictions are hard constraints; they cannot be traded against shorter distance.

If the local planner cannot find feasible motion, it requests replanning or supervisory hold rather than continuing along a stale route.

## Operational states

IDLE (no request), PLANNING, NAVIGATING, REPLANNING, BLOCKED, GOAL_REACHED, LOCALIZATION_DEGRADED, SAFE_HOLD.

State transitions must be explicit and event/timestamp traceable.

## Interfaces

**NavigationRequest:** mission ID; destination and frame; goal tolerance; requested speed/motion envelope; terrain/mission constraints; expiration/cancel semantics.

**NavigationState:** estimated pose and uncertainty; localization health; map references and timestamps; active global/local path; operational state.

**NavigationSolution:** global route; local path or bounded motion request; feasibility/confidence; constraints checked; map/localization versions; rejection/replan reason; timestamp and sequence ID.

Navigation must not send direct servo/motor commands. It submits motion intent to HR-LOC, subject to HR-SAF.

## Failure behavior

- **Stale map:** invalidate or downgrade affected regions.
- **Localization loss/degradation:** inhibit normal route progression and request supervisory safe handling; do not continue using an assumed pose.
- **New obstacle:** invalidate affected local path and replan.
- **No feasible route:** report BLOCKED; do not silently relax hard constraints.
- **Goal reached:** verify the goal condition using valid localization before completing the mission.

The exact safe response depends on physical state and must be defined with the safety architecture; abrupt actuator shutdown is not assumed safe.

## Acceptance criteria

- valid paths in deterministic synthetic maps;
- occupied/prohibited cells never traversed;
- explicit unknown-space policy;
- local obstacle changes invalidate affected paths;
- stale/degraded localization inhibits normal navigation;
- map/frame/time mismatches rejected;
- outputs bounded, timestamped, and accepted/rejected by HR-LOC and HR-SAF;
- goal completion requires valid evidence.

## Dependencies and open decisions

Dependencies: approved Phase 1 mechanical envelope and terrain requirements; verified Phase 2 kinematics/collision/reachability; Phase 3 gait/support/foothold feasibility; Phase 4 reproducible simulation; Phases 5–6 compute, sensors, calibration, timing, and communications.

Open decisions: map representation, planner algorithms, localization/SLAM strategy, uncertainty thresholds, route cost weights, and recovery behavior. This draft does not select A*, D*, RRT*, MPC, a SLAM package, or sensor hardware; choices require a documented trade study and test environment.
