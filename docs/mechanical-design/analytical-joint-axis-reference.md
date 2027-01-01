# Analytical joint-axis reference from the 3R leg model

## Purpose

The existing ideal yaw-pitch-pitch forward-kinematics equations imply joint-axis origins and directions. This utility derives those quantities independently of CAD metadata so a future CAD manifest can be reconciled against the mathematical model without guessing geometry.

Run from the repository root:

```bash
python tools/geometry/kinematic_axis_reference.py
python tools/geometry/run_tests.py
```

The module is an importable mathematical function, not a CAD importer or a six-leg assembly evaluator.

## Implied geometry

Let the body-frame yaw origin be (B=(b_x,b_y,b_z)), neutral leg azimuth be (alpha), coxa offset be (c), femur length be (L_f), and joint coordinates be ((q_0,q_1,q_2)). Define (	heta=alpha+q_0).

The implied yaw axis is:
- origin: (B)
- direction: ((0,0,1))

The implied hip axis is:
- origin: (B+c(cos	heta,sin	heta,0))
- direction: ((-sin	heta,cos	heta,0))

The implied knee axis is:
- origin: hip origin (+L_f(cos q_1cos	heta,cos q_1sin	heta,-sin q_1))
- direction: ((-sin	heta,cos	heta,0))

Directions follow the right-hand rule. The knee origin depends on hip angle; the hip and knee axes rotate in the body frame as yaw changes. At the neutral pose (q_0=q_1=q_2=0), these quantities define the analytical reference for a static neutral-pose CAD manifest.

## Independent verification

The tests compare the FK endpoint's finite-difference derivative with the rigid-body axis relation:

[
\frac{\partial p}{\partial q_i}=\hat a_i\times(p-o_i)
]

for yaw, hip, and knee. This verifies that the derived axes and origins are consistent with the current FK equations for synthetic test geometry. It does not verify that the equations match a physical robot.

## CAD reconciliation gates

Before comparing a real CAD manifest:
1. obtain reviewed attachment datums, link lengths, and neutral-pose definition from the actual assembly;
2. confirm the CAD exporter’s parent-child transform and Euler conventions;
3. confirm each joint axis direction and positive sign independently in CAD;
4. compare each leg's neutral yaw/hip/knee origins and directions with the analytical reference;
5. record residuals and tolerances from engineering requirements, not guessed values;
6. reject mismatches until the CAD datum, kinematic convention, or source model is reviewed.

Do not synthesize missing dimensions or mirror signs from leg names.

## Limitations

This is a single-leg idealized analytical reference. It does not read the six-leg CAD manifest, infer axes from solids, evaluate actuator/joint limits, model link thickness, collisions, contact, forces, friction, stability, dynamics, strength, mass, power, or manufacturing. Synthetic fixtures are not project dimensions. No physical feasibility claim is made.
