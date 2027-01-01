# World-frame sampled trajectory reachability

## Purpose and status

This extension accepts a sequence of body poses and six world-frame foothold targets at strictly increasing timestamps. For each sample, it transforms every world-frame foot target into the body frame and runs the existing Candidate C yaw-pitch-pitch inverse kinematics for the corresponding leg.

This closes a coordinate-frame gap in the previous six-leg screen: that tool accepted body-frame targets directly and did not apply body translation or orientation.

**Status: software-level kinematic screening only.** The implementation does not interpolate between samples, establish continuous path feasibility, or model contact, collision, stability, loads, or physical execution. Synthetic tests are not robot performance evidence.

## Coordinate convention

- Body axes: +x forward, +y left, +z up.
- body_pose_world.position_m: world coordinates of the body-frame origin.
- body_pose_world.rpy_rad: roll, pitch, yaw in radians.
- Rotation convention: R_body_to_world = Rz(yaw) @ Ry(pitch) @ Rx(roll).
- The body pose maps body-frame points into world coordinates.
- World-to-body conversion is p_body = R_body_to_world.T @ (p_world - p_body_origin_world).

The convention is explicit to prevent ambiguity between intrinsic/extrinsic Euler rotations and transform direction. Angles are not inferred from a simulator or CAD package.

## Input schema

The JSON document contains exactly six named leg geometries using the existing LegGeometry.from_dict schema, plus a non-empty samples list. Each sample contains:

- time_s: finite, non-negative and strictly increasing.
- body_pose_world.position_m: [x, y, z] body-origin position in world coordinates.
- body_pose_world.rpy_rad: [roll, pitch, yaw].
- feet_world_xyz_m: six world-frame point-foot targets keyed by FL, ML, RL, FR, MR, and RR.

All lengths are metres and all angles are radians. The geometry values must come from an approved configuration before project-specific conclusions can be drawn.

## Run

```bash
python tools/geometry/trajectory_reachability.py \\
  --config path/to/world_trajectory.json \\
  --out build/world_trajectory_report.json

python tools/geometry/run_tests.py
```

## Output interpretation

For each supplied sample, the report records the transformed body-frame target, whether each leg has at least one legal IK solution, the number of solutions, joint angles, and normalized manipulability. It also reports whether all six individual footholds are reachable at each sample and identifies the first infeasible sample, if any.

A reachable result means only that each target independently has an IK solution at that instant. It does not mean the same IK branch can be followed continuously, that all six feet can simultaneously carry load, or that the robot can move between samples without collision or actuator saturation.

## Known limitations and next work

1. Only explicitly supplied samples are checked. Increase and justify sample density; a future continuous or adaptive path checker is still required.
2. IK is solved independently for each leg. Branch continuity and joint velocity/acceleration are not evaluated.
3. Body, link, actuator, cable, foot, ground and inter-leg collision geometry is absent.
4. Contact states, support-force allocation, friction cones and stability margins are absent.
5. Torque, speed, current, thermal, battery and structural limits are absent.
6. Point-foot targets and ideal joint axes are used; replace them with CAD-derived transforms and measured geometry before design approval.

This tool does not approve a gait, architecture, actuator, dimension, or physical capability. Phase 1 remains open.
