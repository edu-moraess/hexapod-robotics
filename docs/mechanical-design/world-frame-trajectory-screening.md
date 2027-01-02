# World-frame sampled trajectory reachability and IK continuity

## Purpose and status

This utility accepts a sequence of body poses and six world-frame foothold targets at strictly increasing timestamps. For each sample, it transforms every world-frame foot target into the body frame and evaluates the existing Candidate C yaw-pitch-pitch inverse kinematics for the corresponding leg.

It now also selects one IK solution per reachable sample and per leg using dynamic programming. The objective minimizes total squared joint travel normalized by each joint's configured range. The selected sequence is then used to calculate sampled joint velocity and acceleration estimates.

**Status: software-level sampled kinematic screening only.** This does not interpolate between samples, establish continuous-time path feasibility, or model contact, collision, stability, loads, or physical execution. Synthetic tests are not robot performance evidence.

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

## IK solution selection

For each leg, consecutive samples with at least one valid IK solution form a continuity segment. An unreachable sample terminates the current segment; a later reachable sample starts a new one.

Within each segment, dynamic programming chooses one candidate at every sample to minimize:

\[
J = \sum_{k=1}^{N-1} \sum_{j \in \{yaw,hip,knee\}}
\left(\frac{q_{j,k+1}-q_{j,k}}{q_{j,max}-q_{j,min}}\right)^2
\]

This is a deterministic minimum-travel selection over the discrete IK candidates returned at the supplied samples. It is not a trajectory optimizer, and it does not guarantee that the path between samples is feasible. The joint coordinates are compared as represented inside their legal limits; no angle wrapping is applied across a joint limit.

## Velocity and acceleration estimates

- Joint displacement and average velocity are calculated for each adjacent pair of selected samples.
- Acceleration is estimated from the change between adjacent interval velocities, divided by the time separation between the interval midpoints. This supports nonuniform sample times.
- The first sample in a continuity segment has no velocity estimate; the first two samples have no acceleration estimate.
- The report includes per-leg maximum absolute sampled velocity and acceleration for each joint.

No actuator velocity or acceleration thresholds are applied because validated actuator selections and limits do not yet exist. These finite differences are diagnostic estimates, not motor command profiles or proof of actuator feasibility.

## Run

```bash
python tools/geometry/trajectory_reachability.py \
  --config path/to/world_trajectory.json \
  --out build/world_trajectory_report.json

python tools/geometry/run_tests.py
```

## Output interpretation

For each supplied sample, the report records the transformed body-frame target, all legal IK candidates, the selected candidate index and angles, joint displacement, sampled velocity, and sampled acceleration where defined. It reports whether all six individual footholds are reachable at each sample and identifies the first infeasible sample.

The continuity summary is per leg and includes reachable sample count, continuity segment count, whether all supplied samples belong to one reachable segment, and maximum absolute sampled joint velocity and acceleration.

A selected path means only that one candidate was selected at each reachable supplied sample to minimize the defined discrete travel objective. It does not mean the same branch can be followed continuously between samples, that all six feet can simultaneously carry load, or that the robot can move without collision or actuator saturation.

## Known limitations and next work

1. Only explicitly supplied samples are checked. Sample density must be justified; continuous or adaptive path checking is still required.
2. IK selection and derivatives are evaluated independently for each leg. Simultaneous gait and contact constraints are not enforced.
3. No body, link, actuator, cable, foot, ground, or inter-leg collision geometry is present.
4. Contact states, support-force allocation, friction cones, and stability margins are absent.
5. No validated actuator limits exist; torque, speed, current, thermal, battery, and structural limits are absent.
6. Point-foot targets and ideal joint axes are used; replace them with CAD-derived transforms and measured geometry before design approval.

This tool does not approve a gait, architecture, actuator, dimension, or physical capability. Phase 1 remains open.
