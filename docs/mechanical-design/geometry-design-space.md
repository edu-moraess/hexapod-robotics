# Candidate C — Parametric Geometry Design Space

## Status

**Status: analysis framework. No numerical geometry is approved.** This document defines the variables, normalization, constraints, and evidence needed to choose dimensions for the 18-DOF yaw-pitch-pitch reference architecture. It intentionally avoids selecting chassis or link dimensions before the mission envelope and actuator packaging are known.

## 1. Design variables

Use SI units in source data and radians for all joint angles.

| Variable | Meaning | Primary influence |
|---|---|---|
| (L_f) | Hip-to-knee (femur) pivot distance | Reach, knee/hip moment arms, link mass |
| (L_t) | Knee-to-foot reference distance (tibia) | Reach, foot lift, distal mass moment |
| (c) | Radial offset from yaw axis to hip pitch axis | Inner workspace, yaw module clearance, radial reach |
| (a) | Half-spacing between front/rear yaw stations | Body footprint, support polygon, packaging |
| (b) | Lateral yaw-station offset | Body width, support polygon, leg interference |
| (z_b) | Yaw-axis height relative to body frame | Ground clearance, vertical reach, mounting |
| (alpha_i) | Neutral azimuth for each leg | Footprint direction, leg sweep and body collision |
| (q_{0,i},q_{1,i},q_{2,i}) | Joint ranges and zero references | Reachability, singularities, mechanical stops |
| (r_f) | Foot contact geometry/offset | Contact location, ground pressure, collision |
| (E_i) | Actuator/bracket/bearing/cable envelope | Chassis size and collision clearance |

The six yaw-axis stations are initially parameterized as front, middle, and rear rows at longitudinal coordinates (+a,0,-a), with lateral coordinates (+b) on the left and (-b) on the right. This is a symmetric starting template only. The actual (alpha_i) values shall be explicit and independently reviewable; they are not inferred from station names.

## 2. Dimensionless ratios

To compare shapes independently of overall scale, define the total articulated link length:

[
L = L_f + L_t
]

and normalized geometry:

[
lambda_f = L_f/L,qquad
lambda_t = L_t/L,qquad
kappa = c/L,qquad
eta_a = a/L,qquad
eta_b = b/L,qquad
eta_z = z_b/L
]

with (lambda_f+lambda_t=1). These ratios help compare leg proportions and body packaging. They do not replace dimensional analysis: actuator envelope, fasteners, bearings, manufacturing resolution, and battery size impose absolute scale constraints.

Do not select ratio ranges by intuition alone. Derive candidate ranges from:
- the approved foot workspace and obstacle envelope;
- the exact actuator and bearing package;
- chassis/body clearance;
- load and stiffness constraints;
- fabrication process and minimum wall/feature sizes.

## 3. Nominal single-leg kinematics

For a point foot and the reference yaw-pitch-pitch chain:

[
ho = c + L_fcos(q_1)+L_tcos(q_1+q_2)
]

[
x=b_x+hocos(alpha+q_0),quad
y=b_y+hosin(alpha+q_0)
]

[
z=b_z-L_fsin(q_1)-L_tsin(q_1+q_2)
]

The nominal workspace must be intersected with all mechanical joint limits and the outward-facing condition (ho>0). A sampled workspace is only a numerical approximation. The final model must include link cross-sections, foot offset, actuator envelopes, cable routes, hard stops, and manufacturing tolerances.

For inverse kinematics, each reachable target may have two knee branches. Every solution must be checked against joint limits and verified by forward-kinematics residual. Targets close to full extension/fold and close to the yaw axis require explicit singularity conditioning checks.

## 4. Geometry screening metrics

Every candidate geometry shall report, at minimum:

1. Reachable foot volume and its axis-aligned bounds.
2. Reachability of a common set of stance, swing, and obstacle-clearance targets.
3. Minimum and maximum radial reach and ground clearance.
4. Fraction of sampled configurations near kinematic singularities, with the threshold declared.
5. Joint-limit margin at each target, not only binary reachability.
6. Collision clearance between links, actuators, chassis, neighboring legs, ground, and cables.
7. Body-pose feasibility for forward, backward, lateral, diagonal, and turning motions.
8. Support polygon and contact-force feasibility for representative support phases.
9. Link and actuator moment arms for static and dynamic torque calculations.
10. Mass properties and center-of-mass sensitivity to battery and payload placement.

A large single-leg workspace is not sufficient. The six legs must jointly realize the body motion while stance feet remain fixed in the world (within allowed slip), swing feet clear obstacles, and all active contacts remain force-feasible.

## 5. Multi-objective selection

Do not collapse the design into one weighted score until project priorities and weights have been explicitly approved. First publish a Pareto comparison across:

- usable workspace and joint-limit margin;
- collision clearance and body maneuverability;
- peak/continuous joint effort and speed margin;
- structural stiffness and impact tolerance;
- total mass and center-of-mass placement;
- actuator count, power demand, wiring, and thermal burden;
- fabrication complexity, serviceability, cost, and availability.

A candidate that dominates another on all relevant criteria may be preferred. Otherwise document the trade-off and keep the decision open for owner review.

## 6. Required common scenarios

Use the same target set for all geometries:

- flat-ground nominal stance and swing;
- forward and backward body translation;
- lateral and diagonal body translation;
- controlled body yaw/turning;
- unequal support-foot elevations;
- isolated low obstacle/rock clearance;
- longitudinal ramp and cross-slope;
- recovery from a missed or lost contact, if retained in the mission requirements.

The obstacle heights and slope limits are not numerically approved yet. Do not convert the earlier screening ratios into verified robot capability.

## 7. Tooling and reproducibility

The first analytical utility is [hexapod_workspace.py](../../tools/geometry/hexapod_workspace.py). It:
- reads one leg's geometry and joint limits from JSON;
- samples the joint-space grid;
- exports nominal point-foot positions and a workspace summary;
- provides FK/IK functions and a dimensionless determinant-based manipulability indicator.

Its tests use synthetic geometry only. No project configuration or workspace result has been committed. The tool is a single-leg screen; it does not perform whole-body collision or contact analysis.

The next software increment should add:
1. six-leg body-layout configuration with explicit per-leg frames;
2. common target-set reachability evaluation;
3. joint-limit and singularity margin maps;
4. collision geometry from CAD-derived envelopes;
5. whole-body support/contact feasibility.

## 8. Geometry freeze gate

A dimensional baseline may be proposed only after:
- the mission envelope and payload are specified;
- actuator and structural packaging envelopes are traceable;
- the normalized geometry candidates have been swept;
- all six legs pass the common reachability and collision scenarios;
- load, speed, stiffness, mass, and power budgets are consistent;
- the owner reviews the evidence and explicitly approves the selected baseline.

**Phase 1 remains in progress.** This design-space definition is not a CAD model, dimensional selection, actuator approval, or fabrication release.
