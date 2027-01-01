# Analytical-to-CAD joint-axis reconciliation

## Purpose

`kinematic_axis_reconciliation.py` compares the ideal single-leg analytical FK axis reference against explicit joint-axis datum metadata in a six-leg CAD manifest. It evaluates all 18 yaw/hip/knee axes in the body frame at the neutral joint pose.

## Inputs

- A valid CAD manifest with exactly 18 joint-axis frames and explicit local `axis_vector` values.
- A JSON object keyed by exactly the six canonical leg IDs. Each value uses the existing `LegGeometry.from_dict` schema: `attachment`, `leg`, and `joint_limits_rad`.
- Explicit positive `--origin-tolerance-m` and `--axis-tolerance-rad` values. These are caller-selected screening tolerances, not defaults or approved engineering acceptance limits.

## Comparison

For each leg and joint, the tool compares the analytical axis origin and signed direction with the manifest-derived body-frame origin and direction:

- Origin error: Euclidean distance in metres.
- Axis error: `acos(clamp(dot(expected, actual), -1, 1))` in radians. The comparison is signed; reversing an axis is a 180-degree mismatch under the right-hand rule.
- A joint passes only when both errors are within their respective caller-supplied tolerances.

The report includes per-joint errors, pass/fail flags, totals, and failed joint identifiers. Exit status is 0 for a pass, 1 for a geometric metadata mismatch, and 2 for invalid input.

## Run

```bash
python tools/geometry/kinematic_axis_reconciliation.py assembly_manifest.json six_leg_geometry.json \
  --origin-tolerance-m 0.0001 --axis-tolerance-rad 0.001 \
  --out build/axis_reconciliation.json
```

The numeric values above illustrate CLI syntax only. They are not recommended or approved project tolerances.

## Limitations and acceptance gates

- The analytical reference is the current ideal point-foot 3R FK model at neutral joint coordinates.
- The manifest supplies metadata transforms and axes; CAD solids are not imported or inspected.
- Caller-supplied geometry, datum origins, axis vectors, positive signs, neutral pose, Euler convention, and tolerances require independent source verification.
- A passing comparison establishes consistency between two supplied mathematical/metadata representations only. It does not establish physical alignment, complete CAD coverage, clearances, collision freedom, structural integrity, stability, actuator suitability, manufacturability, or robot feasibility.
- Do not label a manifest as physically reconciled until real CAD source files and their datum definitions have been reviewed against independent measurements or CAD reference geometry.

Synthetic fixtures in unit tests are test data only and are not project dimensions.
