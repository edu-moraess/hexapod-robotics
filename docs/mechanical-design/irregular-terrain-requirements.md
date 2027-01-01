# Irregular-Terrain Mission Requirements

## Status and scope

**Status: proposed requirements for Phase 1 review; not an approved performance envelope.**

The initial robot mission is walking over uneven ground. The first release is not intended to climb walls, ceilings, or near-vertical surfaces, and no aerial or flight capability is in scope. Camera-based perception and additional sensors are future options; no sensor suite is selected here.

"Uneven ground" is a mission category, not a quantified capability. Maximum obstacle height, gap width, slope, cross-slope, terrain roughness, friction, speed, payload, and operating duration remain **TBD**. Do not claim traversal capability until these values are agreed and verified.

## Proposed functional requirements

| ID | Requirement | Verification route |
|---|---|---|
| TERR-F-001 | The mechanical design shall define a valid six-leg support configuration for the declared initial uneven-ground operating envelope. | Requirements-to-geometry and support-state review. |
| TERR-F-002 | The robot shall be designed to tolerate foot contacts at different ground elevations within the approved envelope, without relying on all six feet being coplanar. | Kinematic reachability and contact-geometry analysis; later simulation and physical tests. |
| TERR-F-003 | The locomotion system shall be able to adjust foot placement and body posture to maintain feasible contacts over approved terrain variations. | Whole-body kinematic and contact-feasibility tests after architecture selection. |
| TERR-F-004 | Every candidate foothold and commanded foot trajectory shall be checked against joint limits, reachable workspace, self-collision, ground collision, and actuator/load constraints. | Automated checks in the kinematics and simulation phases. |
| TERR-F-005 | The controller shall distinguish stance, swing, touchdown, and loss-of-contact conditions before relying on a foot as a support point. | Contact-state test using the sensor/estimation approach selected in a later phase. |
| TERR-F-006 | The locomotion planner shall evaluate support and contact-force feasibility during support transitions; a geometric support polygon alone shall not be treated as proof of stability. | Static/dynamic analysis and simulation across the declared terrain test matrix. |
| TERR-F-007 | The system shall provide a bounded response when a planned foothold is unreachable or expected contact is not detected; the response shall avoid silently clamping an invalid IK target. | Fault-injection and unreachable-target tests. |
| TERR-F-008 | Terrain-perception and proprioceptive/contact-sensing options shall be evaluated before selecting the sensing architecture. | Sensor trade study; no camera, depth sensor, force sensor, or IMU model is preselected by this requirement. |

## Gait policy

Tripod gait remains a candidate baseline for level, predictable ground. It is **not** assumed to be the universal gait for uneven terrain. Before selecting a gait for a terrain class, evaluate:

- support-foot geometry and center-of-mass margin through the complete support transition;
- contact-force and friction feasibility, including nonvertical terrain normals;
- reachable footholds and collision-free swing paths;
- touchdown uncertainty, missed contact, and recovery behavior;
- body roll, pitch, and height variation;
- actuator torque, speed, thermal, and power limits.

A slower or more conservative sequence (for example, ripple or wave-style support) may be considered if it improves support continuity, but it must be compared against the same mission and hardware constraints. No gait is selected by this document.

## Provisional obstacle screening levels (not approved capabilities)

Until the link geometry is defined, use the total nominal leg-link length
`L_leg = L_f + L_t` as a dimensionless reference for candidate screening.
For Candidate A, use its corresponding articulated-link reach definition and
report the mapping explicitly; do not silently equate unlike topologies.

The following are **proposed simulation screening points**, not measured
performance, final system requirements, or a promise that the robot can clear
these obstacles:

| Screening case | Provisional vertical terrain variation | Purpose |
|---|---:|---|
| U1 — small irregularity | `0.10 L_leg` | Different foot-contact elevations and modest unevenness. |
| U2 — larger irregularity / low rock | `0.15 L_leg` | Swing clearance, foothold selection, and posture adaptation. |
| S1 — low step | `0.20 L_leg` | First elevated-obstacle feasibility case. |
| S2 — higher step | `0.30 L_leg` | Stretch screening case; likely to expose reach, collision, and torque limits. |

These ratios are deliberately provisional engineering test points chosen to
compare candidate workspaces before physical dimensions are available. They
must be revisited after link lengths, foot geometry, body clearance, joint
limits, and actuator ratings are known. A ratio alone does not define a
traversable obstacle: horizontal depth, top-surface width, edge shape, approach
distance, friction, and the available landing area must also be parameterized.
For each case, report success/failure and the limiting cause (reachability,
collision, support/contact-force feasibility, friction, torque, or control
uncertainty); do not label a case passed merely because an IK solution exists.

The initial simulation matrix should therefore include U1, U2, S1, and S2 as
separate cases, plus flat ground, ramp, cross-slope, and mixed transitions.
Absolute heights in millimetres, gap width, slope angles, speed, payload, and
operating duration remain TBD until the mission envelope and mechanical
geometry are jointly reviewed. No vertical-wall or ceiling climbing is implied.

## Initial terrain verification matrix

Use these as qualitative scenario classes for requirements and simulation design. They do not define numeric capability limits.

| Scenario | What must be evaluated | Status |
|---|---|---|
| Flat rigid surface | Baseline gait, calibration, repeatability, and support transitions. | Reference case. |
| Uneven height field | Different touchdown elevations, body posture, foothold reachability, and support margin. | Required scenario; dimensions TBD. |
| Isolated low obstacles / rocks | Swing clearance, foot placement, collision, and missed foothold response. | Required scenario; obstacle envelope TBD. |
| Ramp / longitudinal slope | Contact normals, traction, body pitch, and support-force feasibility. | Required scenario; angle TBD. |
| Cross-slope | Roll posture, lateral load transfer, foothold reachability, and slip margin. | Required scenario; angle TBD. |
| Mixed transition | Moving from flat ground to uneven or sloped ground without assuming prior knowledge of exact contact heights. | Later integration scenario; sensing strategy TBD. |

## Implementation dependencies

This capability must be developed in stages, not as a single perception feature:

1. **Phase 1 — mechanical feasibility:** compare A/B/C against the required foot-placement directions, height variation, joint limits, load paths, and terrain envelope. No architecture is approved yet.
2. **Phase 2 — kinematics:** implement FK/IK, frame transforms, joint-limit handling, and unreachable-target rejection for the selected architecture.
3. **Phase 3 — gait and footholds:** implement support-state transitions, foothold targets, swing/stance trajectories, and gait comparison. Tripod is only a baseline.
4. **Phase 4 — simulation:** test the terrain matrix, contact, friction, collision, body posture, and recovery cases before physical operation.
5. **Later sensing integration:** add perception and/or contact estimation only after interfaces, compute, mass, power, and sensing trade-offs are reviewed.

A camera can provide terrain geometry, but it is not a substitute for contact-state estimation or mechanical reachability. Conversely, a robot may achieve limited terrain adaptation using proprioceptive and contact feedback without a camera. Research on hexapods demonstrates several distinct approaches: body-posture adaptation on irregular terrain, force-based terrain classification, and depth-camera-based foothold optimization [1–3]. These are precedents, not results for this project.

## References

[1]: https://www.cambridge.org/core/journals/robotica/article/abs/development-and-implementation-of-a-new-approach-for-posture-control-of-a-hexapod-robot-to-walk-in-irregular-terrains/1B398F52F5E31EF8067E0E7D22BBF2B2 "Development and implementation of a new approach for posture control of a hexapod robot to walk in irregular terrains, Robotica."
[2]: https://link.springer.com/article/10.1007/s11465-020-0623-1 "Yue Zhao et al., Terrain classification and adaptive locomotion for a hexapod robot Qingzhui, 2021."
[3]: https://journal.hep.com.cn/fme/EN/10.1007/s11465-022-0742-y "Yunpeng Yin et al., Footholds optimization for legged robots walking on complex terrain, Frontiers of Mechanical Engineering, 2023."
