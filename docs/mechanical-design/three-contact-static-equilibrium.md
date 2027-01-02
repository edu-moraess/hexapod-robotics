# Three-Contact Vertical Static Equilibrium — Model Contract

## Status

**Software model implemented; no project-specific load case is populated or accepted.** This is a deliberately narrow first step toward contact-force analysis, not a general hexapod statics solver.

## Scope and equations

For a rigid body supported by exactly three non-collinear point contacts on one common horizontal plane, with gravity acting vertically and no other external loads, the solver computes unique vertical normal reactions from force and moment equilibrium.

For contact coordinates \(r_i=(x_i,y_i)\), projected centre of mass \(r_G\), mass \(m\), and gravity \(g\), it solves barycentric weights:

\[
r_G = \sum_{i=1}^{3}\lambda_i r_i,\qquad
\sum_{i=1}^{3}\lambda_i=1
\]

\[
N_i=\lambda_i m g
\]

A negative reaction violates unilateral contact under the assumed support set and is reported as INFEASIBLE_UNDER_MODEL.

## Explicit exclusions

- Friction and tangential contact forces.
- Inclined/non-coplanar contact surfaces and varying contact normals.
- Four-, five- or six-contact load sharing. These are statically redundant without an additional constitutive or optimization rule and are rejected.
- Compliance, impacts, gait transitions, acceleration and all dynamic effects.
- Joint Jacobians, joint torques, actuator ratings, structural stress/deflection and power.
- Foot size, finite contact patches, terrain deformation and uncertainty.

FEASIBLE_UNDER_MODEL only means nonnegative vertical reactions for this restricted mathematical model. It does not establish robot stability or physical feasibility.

## Input contract

JSON fields: contacts (exactly three objects with unique id and xy_m in metres), com_xy_m (projected CoM in metres), mass_kg (positive), and optional gravity_m_s2 and tolerance_n. No sample project geometry, mass, or CoM is supplied. Test fixtures are synthetic mathematical cases only.

## Verification

Tests cover centroid load sharing, off-centre CoM, CoM outside the support triangle, redundant-contact rejection, degenerate geometry, duplicate identifiers, non-finite inputs and invalid mass/schema. They validate the implementation using synthetic cases, not the hexapod's physical design.
