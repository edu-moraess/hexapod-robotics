# Six-leg body-frame foothold reachability screening

## Purpose and status

This tool extends the single-leg yaw-pitch-pitch FK/IK utility to six named leg stations: front-left (FL), middle-left (ML), rear-left (RL), front-right (FR), middle-right (MR), and rear-right (RR).

Each pose supplies **six distinct foot targets**, one for each leg, expressed in the body frame. The evaluator applies the appropriate leg attachment transform, azimuth, link dimensions, and joint limits to each assigned target. It reports per-leg IK branches, joint-limit margin, normalized manipulability, and whether all six footholds are individually reachable.

**This is a six-foothold kinematic screen, not a complete whole-body feasibility solver.** It does not prove that the robot can support the body, execute a gait, or avoid collisions. No project dimensions are supplied; every geometry value remains external configuration data.

## Configuration

The JSON document contains a `legs` object with exactly the six station IDs. Each leg uses the schema from [the single-leg tool](../../tools/geometry/README.md), with its own attachment and azimuth. Each pose contains a `feet_body_xyz_m` object mapping all six IDs to distinct [x,y,z] coordinates.

The following is a schema illustration only. Values are placeholders, not proposed dimensions, joint limits, or reachable project targets.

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
  "poses": [
    {
      "id": "illustrative-stance",
      "feet_body_xyz_m": {
        "FL": [0.20, 0.15, -0.08], "ML": [0.00, 0.18, -0.08], "RL": [-0.20, 0.15, -0.08],
        "FR": [0.20, -0.15, -0.08], "MR": [0.00, -0.18, -0.08], "RR": [-0.20, -0.15, -0.08]
      }
    }
  ]
}
```

## Run

```bash
python tools/geometry/whole_body_reachability.py --config path/to/six_leg_config.json --out build/six_leg_reachability.json
python -m unittest discover -s tools/geometry/tests -v
```

Run from the repository root so the local import of `hexapod_workspace` resolves.

## Output interpretation

For each pose, the report includes:
- `reachable_leg_count`: number of legs whose assigned foothold has at least one legal IK solution;
- `all_six_footholds_reachable`: whether all six assigned footholds are individually reachable;
- `per_leg`: each assigned body-frame target, solution count, all valid IK branches, and joint-limit margins;
- `normalized_manipulability`: the single-leg Jacobian determinant indicator from the existing model.

A positive result is necessary but not sufficient. The six IK solutions are not yet coupled through a body support/contact model or collision constraints.

## Next model extensions

1. Add explicit body-pose transforms from world footholds to body coordinates.
2. Add time-indexed stance/swing trajectories and verify each leg's path, not only endpoint.
3. Add body and link envelopes, then collision checks along complete trajectories.
4. Add support-contact subsets, friction cones, and constrained contact-force allocation.
5. Couple contact forces to per-joint torque/speed and actuator thermal/power limits.
6. Replace nominal point-foot frames with CAD-derived transforms and tolerance envelopes.

Phase 1 remains in progress. No CAD, physical measurement, simulation, gait, or architecture-freeze claim is made by this utility.
