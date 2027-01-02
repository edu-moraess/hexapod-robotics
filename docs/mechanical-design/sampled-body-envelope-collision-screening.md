# Sampled leg-link versus body-envelope collision screening

## Purpose and model

`body_envelope_collision_screening.py` screens selected coxa/femur/tibia link capsules against a caller-supplied axis-aligned bounding box (AABB) in the robot body frame. The segment-to-box centerline distance is computed by piecewise-quadratic minimization along each finite link segment.

A collision is reported when:

`segment_to_box_distance < link_radius + clearance_m`

Tangency has zero clearance and is not classified as penetration. Samples without selected IK solutions for all six legs are marked incomplete, not collision-free.

## Why coxa is excluded by default

The coxa commonly connects at the body boundary. Without a defined joint mount and CAD envelope, screening that attachment as an ordinary capsule can report intentional intersection. The default therefore checks femur and tibia only. A caller may explicitly include coxa once its mounting geometry and intended exclusion/attachment region are defined.

## Input contract

The function consumes the six-leg `LegGeometry` map and sampled trajectory result used by the other collision screens. The body box is defined by minimum and maximum XYZ coordinates in the body frame. The box and all capsule radii must come from measured or CAD-derived geometry before project-specific conclusions.

```python
from body_envelope_collision_screening import screen_body_envelope_collisions

report = screen_body_envelope_collisions(
    geometries,
    trajectory_result,
    {"coxa": 0.008, "femur": 0.010, "tibia": 0.009},
    body_min_xyz_m=(-0.12, -0.10, -0.04),
    body_max_xyz_m=(0.12, 0.10, 0.08),
    clearance_m=0.003,
)
```

All numbers are illustrative schema examples only, not project dimensions or recommendations.

## Limitations

- A single AABB is a coarse body envelope; it may overestimate occupied space and cannot represent concave surfaces, cut-outs, local mounts, or detailed housing geometry.
- Only selected leg links and supplied trajectory samples are evaluated.
- The default excludes coxa. Joint brackets, actuators, cables, fasteners, feet, and sensors are not represented.
- Collisions between trajectory samples may be missed.
- This is geometric screening, not a continuous-time guarantee, structural analysis, or physical safety certification.

A later refinement should replace the AABB with CAD-derived body collision geometry and explicitly model mount regions, actuator housings, and accessory envelopes. Phase 1 remains open; no body dimensions are approved by this tool.
