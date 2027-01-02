# Kinematic joint-axis frame contract

## Purpose

Define how the six-leg kinematic model consumes joint-axis frames from a CAD manifest. The accompanying utility composes explicit axis directions into the robot body frame. This is a metadata contract and mathematical check, not CAD geometry import.

## Axis convention

Every `joint_axis` frame must carry an `axis_vector` with three finite numeric values. The vector is expressed in that joint frame's own local coordinates. It is normalized by the evaluator; a zero vector is invalid.

Positive joint rotation follows the right-hand rule around the declared vector. The vector's sign is significant: reversing it reverses the positive direction. The frame origin must lie on the corresponding physical joint axis, and the frame orientation/translation must come from a named CAD datum.

The evaluator transforms the local axis by the rotation part of `body_T_frame_m` and reports the normalized direction and origin in body coordinates. It preserves the six semantic leg identifiers and yaw/hip/knee identities. It does not assume that all legs share a mirrored transform or that any particular numerical axis is correct.

## Run

```bash
python tools/geometry/kinematic_joint_axes.py path/to/assembly_manifest.json --out build/kinematic_joint_axes.json
```

The manifest must satisfy the existing CAD manifest and frame-transform contracts and contain exactly one yaw, hip, and knee frame for each of the six legs. Each joint frame must include `axis_vector`.

## Acceptance before real CAD use

Before accepting a CAD-derived manifest:
1. identify the CAD datum defining each joint axis and its origin;
2. export the axis vector in that frame's local coordinates;
3. independently verify the direction with a CAD-side measurement or known point pair;
4. verify positive joint rotation against the intended kinematic sign convention;
5. compare body-relative origins and directions against the CAD assembly and a reviewed neutral-pose definition;
6. record source revision, units, exporter behavior, and tolerances.

Do not infer mirrored left/right signs from naming. Do not add guessed dimensions or offsets to make the frames agree. A mismatch is a failed reconciliation gate requiring review of the source datum or convention.

## Scope and limitations

Synthetic tests validate vector normalization, transform composition, semantic coverage, deterministic output, and malformed-input rejection. They do not establish actual Hexapod dimensions or geometry.

The tool does not import CAD solids, infer axes from cylinders, apply joint motion, reconcile the existing analytical FK/IK model automatically, perform collision or clearance checks, or establish contact, stability, dynamics, actuator sizing, structural strength, or physical safety. The current kinematic FK/IK equations remain a separate idealized yaw-pitch-pitch model until real datum origins, axes, link lengths, zero poses, and joint signs are independently reconciled.
