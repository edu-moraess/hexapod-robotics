# Sampled non-adjacent intra-leg self-collision screening

## Purpose

`tools/geometry/intra_leg_collision_screening.py` extends the capsule approximation to test the non-adjacent coxa/tibia pair within each leg at supplied trajectory samples.

The coxa/femur and femur/tibia pairs are deliberately excluded: their centerlines meet at designed joints, so treating their capsule overlap as an unintended collision would produce expected false positives. The remaining non-adjacent pair (coxa/tibia) is screened independently for each of the six legs.

## Criterion

For each leg, the shortest distance between the coxa and tibia centerline segments is compared with the sum of their caller-supplied radii and requested clearance:

`margin = segment_distance - (coxa_radius + tibia_radius + clearance)`

A negative margin is reported as capsule overlap. Zero is tangency. A missing selected IK solution for any leg marks the sample incomplete; it is not reported as collision-free.

## Execution

The function consumes the same `LegGeometry` map and trajectory result used by the inter-leg screen:

```python
from intra_leg_collision_screening import screen_intra_leg_self_collisions

report = screen_intra_leg_self_collisions(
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

All dimensions above are illustrative placeholders, not dimensions or recommendations for the project.

## Limitations

- Only coxa/tibia is checked. Adjacent joint-connected link pairs are intentionally excluded.
- Actuator housings, brackets, joint hardware, cables, fasteners, foot geometry, body, and terrain are not represented.
- Capsule radii must be measured or derived from CAD for project-specific analysis.
- Only supplied samples are evaluated; collisions between samples may be missed.
- The result is a simplified geometric screen, not proof of physical safety or structural feasibility.

This is an incremental software capability. Phase 1 still requires a defensible CAD envelope, body/link checks, adaptive or continuous path analysis, contact/stability analysis, actuator sizing, and physical validation.
