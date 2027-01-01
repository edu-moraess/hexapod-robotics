# Six-leg body-frame reachability screening

## Purpose and status

This tool extends the single-leg yaw-pitch-pitch FK/IK utility to six named leg stations: front-left (FL), middle-left (ML), rear-left (RL), front-right (FR), middle-right (MR), and rear-right (RR).

It evaluates the same body-frame point-foot target independently against each leg's attachment transform, azimuth, link dimensions, and joint limits. It reports the number of legs that can reach each target, all valid IK branches, joint-limit margin, and a normalized manipulability indicator.

**This is an independent-leg reachability screen, not a whole-body feasibility solver.** It does not prove that six legs can occupy a target set simultaneously, support the body, execute a gait, or avoid collisions. No project dimensions are supplied; every geometry value remains external configuration data.

## Configuration

The JSON document contains a `legs` object with exactly the six station IDs. Each leg uses the same schema as [the single-leg tool](../../tools/geometry/README.md), with its own attachment and azimuth. A `targets` array defines points in the body frame:

```json
{
  "legs": {
    "FL": {"attachment": {"x": 0.0, "y": 0.0, "z": 0.0, "azimuth_rad": 0.0}, "leg": {"coxa_offset_m": 0.02, "femur_length_m": 0.08, "tibia_length_m": 0.10, "joint_limits_rad": {"yaw": [-1.0, 1.0], "hip": [-1.0, 1.0], "knee": [-2.0, 2.0]}}},
    "ML": {"attachment": {"x": 0.0, "y": 0.0, "z": 0.0, "azimuth_rad": 0.0}, "leg": {"coxa_offset_m": 0.02, "femur_length_m": 0.08, "tibia_length_m": 0.10, "joint_limits_rad": {"yaw": [-1.0, 1.0], "hip": [-1.0, 1.0], "knee": [-2.0, 2.0]}}},
    "RL": {"attachment": {"x": 0.0, "y": 0.0, "z": 0.0, "azimuth_rad": 0.0}, "leg": {"coxa_offset_m": 0.02, "femur_length_m": 0.08, "tibia_length_m": 0.10, "joint_limits_rad": {"yaw": [-1.0, 1.0], "hip": [-1.0, 1.0], "knee": [-2.0, 2.0]}}},
    "FR": {"attachment": {"x": 0.0, "y": 0.0, "z": 0.0, "azimuth_rad": 0.0}, "leg": {"coxa_offset_m": 0.02, "femur_length_m": 0.08, "tibia_length_m": 0.10, "joint_limits_rad": {"yaw": [-1.0, 1.0], "hip": [-1.0, 1.0], "knee": [-2.0, 2.0]}}},
    "MR": {"attachment": {"x": 0.0, "y": 0.0, "z": 0.0, "azimuth_rad": 0.0}, "leg": {"coxa_offset_m": 0.02, "femur_length_m": 0.08, "tibia_length_m": 0.10, "joint_limits_rad": {"yaw": [-1.0, 1.0], "hip": [-1.0, 1.0], "knee": [-2.0, 2.0]}}},
    "RR": {"attachment": {"x": 0.0, "y": 0.0, "z": 0.0, "azimuth_rad": 0.0}, "leg": {"coxa_offset_m": 0.02, "femur_length_m": 0.08, "tibia_length_m": 0.10, "joint_limits_rad": {"yaw": [-1.0, 1.0], "hip": [-1.0, 1.0], "knee": [-2.0, 2.0]}}}
  },
  "targets": [
    {"id": "nominal-stance-example", "body_xyz_m": [0.20, 0.15, -0.08]}
  ]
}
```

The numbers above are illustrative schema placeholders only and are not proposed dimensions, limits, or reachable design targets.

## Run

```bash
python tools/geometry/whole_body_reachability.py --config path/to/six_leg_config.json --out build/six_leg_reachability.json
python -m unittest discover -s tools/geometry/tests -v
```

Run from the repository root so the local import of `hexapod_workspace` resolves.

## Output interpretation

For each target, the report includes:
- `reachable_leg_count`: count of individual legs whose IK returns at least one legal solution;
- `all_six_legs_reachable`: whether each leg can individually reach that same point;
- `per_leg`: per-leg solution count and each IK branch;
- `joint_limit_margin`: minimum angular distance to each joint limit, plus normalized distance within that joint's interval;
- `normalized_manipulability`: the single-leg Jacobian determinant indicator from the existing model.

The same target being reachable by all six legs is only a consistency check on the target set; it is not a valid six-foot stance definition. A practical stance has six distinct world/body-frame foot coordinates.

## Next model extensions

1. Add explicit body-pose transforms from world targets to body coordinates.
2. Add six distinct foothold sets for stance/swing trajectories and evaluate each leg's assigned target over time.
3. Add body and link envelopes, then collision checks along complete trajectories.
4. Add support-contact subsets, friction cones, and constrained contact-force allocation.
5. Couple contact forces to per-joint torque/speed and actuator thermal/power limits.
6. Replace nominal point-foot frames with CAD-derived transforms and tolerance envelopes.

Phase 1 remains in progress. No CAD, physical measurement, simulation, gait, or architecture-freeze claim is made by this utility.
