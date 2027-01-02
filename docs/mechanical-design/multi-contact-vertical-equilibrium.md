# Multi-Contact Vertical Static Equilibrium — Model Contract

## Status

**Software model implemented; no project-specific load case is populated or accepted.** This is a restricted whole-body statics model for three to six point contacts on one common horizontal plane. It is not a general contact or hexapod dynamics solver.

## Scope

The model solves vertical force and moment equilibrium for a rigid body under gravity. Each contact carries a unilateral vertical normal reaction. The centre-of-mass projection must lie within the convex hull of the active contact points for a nonnegative reaction solution to exist.

For contact points `(x_i, y_i)`, normalized reactions `w_i = N_i/(mg)`, and projected CoM `(x_G,y_G)`:

[
sum_i w_i=1,quad
sum_i w_i x_i=x_G,quad
sum_i w_i y_i=y_G,quad
w_igeq 0.
]

For exactly three non-collinear contacts, equilibrium determines a unique distribution. For four to six contacts, the equations are redundant. This implementation declares an explicit selection rule:

[
min_{mathbf{w}}rac{1}{2}sum_i w_i^2
quad	ext{subject to}quad
Amathbf{w}=mathbf{b},quad mathbf{w}geq0.
]

The implementation enumerates at most 63 active subsets and computes the minimum-Euclidean-norm exact solution for each feasible subset. The selected solution is the feasible candidate with the smallest squared normalized reaction norm.

## Interpretation and limitation of load sharing

The minimum-norm rule is a deterministic mathematical convention that avoids silently assuming equal load per leg. It is **not** derived from link stiffness, foot compliance, structural deformation, actuator control, contact patch mechanics or measured load sharing. Different physically justified compliance models may produce different reactions. Sensitivity to this rule must be evaluated before design decisions.

## Explicit exclusions

- Tangential contact forces and friction-cone constraints.
- Sloped, non-coplanar or irregular contact surfaces.
- Foot compliance, structural stiffness and deformation-based load sharing.
- Impacts, gait transitions, acceleration and all dynamic effects.
- Joint Jacobians, joint torques, actuator ratings, structural stress/deflection and power.
- Finite contact patches, terrain deformation and uncertainty.

A `FEASIBLE_UNDER_MODEL` result means only that this mathematical model found nonnegative vertical reactions satisfying force and moment balance within tolerance. It does not establish robot stability or physical feasibility.

## Input contract

JSON fields: `contacts` (three to six objects with unique `id` and `xy_m` in metres), `com_xy_m` (projected CoM in metres), `mass_kg` (positive), and optional `gravity_m_s2`, `tolerance_n`, and `geometry_tolerance`. No project geometry, mass or CoM is supplied. Test fixtures are synthetic mathematical cases only.

## Verification

Tests cover three-contact agreement, symmetric four- and six-contact distributions, off-centre CoM, CoM outside the support polygon, CoM on a support edge, collinear geometry, invalid inputs, and input-order invariance. These are software tests using synthetic cases, not evidence about the physical hexapod.
