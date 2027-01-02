# Sampled inter-leg capsule collision screening

## Purpose and status

`tools/geometry/collision_screening.py` adds an initial geometric screen for collisions between links belonging to different legs. It consumes the selected joint angles emitted by the sampled world-frame trajectory evaluator and approximates each coxa, femur, and tibia as a capsule with a caller-supplied constant radius.

**Status: sampled geometric screening only.** It is not a CAD collision model, a continuous-time collision guarantee, or evidence of physical safety. No project link radii or dimensions have been approved.

## Geometry

For each leg and sample, the tool reconstructs the nominal centerline segments in the body frame:

- coxa: yaw-axis base to coxa endpoint;
- femur: coxa endpoint to knee;
- tibia: knee to point-foot endpoint.

The segment endpoint calculations use the same yaw-pitch-pitch convention as the existing forward-kinematics model. The final tibia endpoint is unit-tested against `forward_kinematics`.

For each pair of distinct legs, the tool computes the shortest distance between every pair of their three centerline segments. A penetration is reported when:

`distance < radius_a + radius_b + clearance_m`

The minimum clearance is the centerline distance minus the required capsule separation. Tangency produces zero clearance and is not classified as penetration.

## Input and execution

The geometry map must define exactly FL, ML, RL, FR, MR, and RR using the existing `LegGeometry` objects. The trajectory result is the parsed JSON output from `trajectory_reachability.py`, including `selected_joint_angles_rad` for every leg at each sample.

The radii are required explicitly:

```python
from collision_screening import screen_inter_leg_collisions

report = screen_inter_leg_collisions(
    geometries,
    trajectory_result,
    {
        "coxa": 0.008,
        "femur": 0.010,
        "tibia": 0.009,
    },
    clearance_m=0.002,
)
```

The values above are illustrative placeholders only. They are not dimensions or recommendations for this robot.

Run the test suite from the repository root:

```bash
python tools/geometry/run_tests.py
```

## Incomplete samples

If any leg lacks a selected IK solution at a sample, that sample is marked incomplete. It is not reported as collision-free and no pair checks are performed for that sample. This avoids converting unreachable or unresolved kinematics into a false safety result.

## Limitations and next gates

- Only inter-leg link pairs are checked. Same-leg self-collision is not checked.
- The body, actuator housings, cables, fasteners, foot geometry, terrain, and ground are not modeled.
- Capsules approximate link shapes; radii must be derived from CAD or measurements for project-specific use.
- Only supplied samples are evaluated. A collision may occur between samples.
- The tool does not check body-link interference at attachment points.
- No contact, support forces, friction, stability, torque, speed, current, thermal, power, structural deflection, or tolerance analysis is performed.

The next collision increments require a defensible body envelope, foot/terrain representation, CAD-derived link geometry, and continuous or adaptively refined path checks. Phase 1 remains open; no architecture, dimensions, actuators, or gait are approved by this tool.
