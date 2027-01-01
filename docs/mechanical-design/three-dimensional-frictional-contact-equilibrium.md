# Three-Dimensional Frictional Contact Static Equilibrium — Model Contract

## Status

**Implementation candidate — synthetic tests authored; Colab validation pending. No project load case is populated or accepted.** The implementation is in `tools/geometry/frictional_contact_equilibrium_3d.py`. It does not release Candidate C, supply physical parameters, or establish robot stability.

## 1. Intended scope

The proposed model evaluates rigid-body static force and moment equilibrium for three to six active point contacts. Contacts may have different positions and surface-normal directions, so the model is not restricted to one horizontal plane. Each contact has unilateral normal force and bounded tangential force under a conservative polyhedral approximation of an isotropic Coulomb friction cone.

Version 1 excludes external forces and moments other than gravity. A later revision may add explicitly supplied external wrenches; they must not be silently folded into mass or contact loads.

This is a static contact-force feasibility model only. It is not a gait, impact, dynamic stability, structural, actuator-sizing, or physical-validation model.

## 2. Frames, signs, and units

All positions are expressed in metres in one right-handed world frame. Forces are in newtons, moments in newton-metres, mass in kilograms, and gravity in metres per second squared.

For each contact:
- point_world_m is the contact point.
- normal_world is a unit vector directed from the terrain toward the robot.
- tangent_u_world and tangent_v_world are unit tangent vectors.
- The ordered basis (u, v, n) must be orthonormal and right-handed: u × v = n.
- mu is a finite, nonnegative, dimensionless friction coefficient with traceable provenance.

The contact force is the force exerted by the terrain on the robot:
f_i = n_i N_i + u_i T_u,i + v_i T_v,i.
The unilateral condition is N_i >= 0. Tangential signs follow the supplied tangent basis.

Gravity is an explicit world-frame vector gravity_world_m_s2; it must be finite and nonzero. The centre of mass is com_world_m. No default gravity, mass, centre of mass, contact normal, tangent basis, friction coefficient, or contact location may be inserted by the solver.

## 3. Equilibrium equations

For mass m, centre of mass r_G, contact points r_i, contact forces f_i, and gravity vector g:

sum_i f_i + m g = 0

sum_i (r_i - r_G) × f_i = 0

The implementation must report the three components of force residual and three components of moment residual. Residual norms and configured numerical tolerances must be included in the result.

## 4. Friction approximation

The exact isotropic Coulomb condition is ||T_i||_2 <= mu_i N_i, where T_i = (T_u,i, T_v,i).

Version 1 shall use a documented regular inscribed polygon with eight tangential directions. This is a conservative inner approximation of the circular friction cone. For k = 0,...,7, define theta_k = 2 pi k / 8 and impose:

cos(theta_k) T_u,i + sin(theta_k) T_v,i <= mu_i cos(pi/8) N_i.

The implementation and tests must verify the approximation's orientation, scale, and zero-friction behaviour. The result must disclose that the polygon may reject some forces that satisfy the exact circular cone; it must never describe the approximation as an exact Coulomb-cone solution.

## 5. Redundant contacts and solution selection

With four to six contacts, force and moment balance generally do not uniquely determine all contact forces. The solver must declare a deterministic optimization objective and report it. The proposed objective is minimum squared contact-force norm:

min 1/2 sum_i ||f_i||_2^2

subject to the six equilibrium equalities, unilateral normal constraints, and the eight friction-polygon inequalities per contact.

This objective is a mathematical selection convention only. It is not a model of foot compliance, structural stiffness, actuator control, contact-patch deformation, or measured load sharing. The implementation must not imply otherwise.

The implementation uses Dykstra's cyclic projections onto the equilibrium affine space and the unilateral/friction half-spaces. Because the objective is one-half the squared Euclidean norm, converged projection of the origin selects the minimum-norm feasible force vector. Convergence requires independent checks of equality residual, inequality violation, cycle step, and the projection optimality residual. This is a numerical iterative method, not a symbolic certificate for every infeasible inequality intersection. Inconsistent affine equilibrium equalities are reported as `INFEASIBLE_UNDER_MODEL`; if the intersection appears infeasible but the algorithm does not converge, it must return `SOLVER_INDETERMINATE`. A failed or indeterminate numerical solve must not be relabelled as physical infeasibility.

## 6. Required inputs and validation

The input schema must require:
- schema/model version;
- positive finite mass_kg;
- finite com_world_m;
- finite nonzero gravity_world_m_s2;
- three to six contacts, each with a unique non-empty ID;
- finite contact point, unit normal, and orthonormal right-handed tangent basis;
- finite mu >= 0 for every contact;
- provenance/revision for the physical input set;
- explicit positive solver tolerances and iteration/convergence settings.

Reject missing values, NaN/infinity, duplicate IDs, zero or non-unit normals, non-orthogonal bases, incorrect handedness, negative friction, invalid contact count, and unsupported schema versions. Do not normalize malformed frames silently: return a validation error so source data can be corrected.

The model must reject inactive or transitioning contacts in version 1 unless the caller explicitly supplies only the active support set. Swing feet must not receive stance reactions.

## 7. Result contract and statuses

Every result must include:
- model and solver version;
- exact input values and provenance/revision;
- declared frames, units, signs, and friction-polygon resolution;
- selected objective and its value;
- per-contact normal and tangential components, world force vector, friction-polygon utilization, and active/inactive unilateral status;
- force and moment residual vectors and norms;
- solver termination reason, iterations, tolerances, and warnings;
- explicit limitations.

Use statuses with distinct meanings:
- FEASIBLE_UNDER_MODEL: a converged solution satisfies the encoded equalities and inequalities within declared tolerances.
- INFEASIBLE_UNDER_MODEL: the solver has established that the encoded mathematical constraints have no feasible solution.
- BLOCKED_INPUTS_INCOMPLETE: required physical or provenance inputs are missing or invalid.
- SOLVER_INDETERMINATE: convergence or numerical conditioning prevents a reliable feasibility conclusion.

A successful status is not proof of physical stability, resistance to disturbances, no-slip performance in real terrain, or mechanical feasibility.

## 8. Verification gates

Before implementation is accepted, tests must include:
1. Single-contact force-direction and sign convention checks where mathematically well-posed.
2. Three-contact level-ground cases compared against the existing vertical solver when friction is inactive and contact normals are vertical.
3. Analytic inclined-plane cases with known normal/tangential reactions.
4. Zero-friction cases.
5. Contact at the friction-polygon boundary and just outside it.
6. CoM outside the support region / infeasible equilibrium.
7. Three through six contacts, including redundant symmetric and asymmetric cases.
8. Invariance under rigid translation and consistent rotation of all world-frame inputs.
9. Contact-order permutation invariance of objective and physical solution.
10. Degenerate geometry, nearly dependent constraints, and solver-indeterminate handling.
11. Input validation and missing-provenance blocking.
12. Residual and constraint checks independently recomputed from returned forces.

Synthetic fixtures must be labelled synthetic. No test fixture may be represented as project geometry or a measured terrain/friction value.

## 9. Explicit exclusions

- Dynamic or quasi-static gait analysis, inertial forces, impacts, touchdown, and contact transitions.
- Contact compliance, stiffness, deformation, finite foot patches, pressure distribution, and soil mechanics.
- External pushes, tether/cable forces, payload manipulation, or other external wrenches in version 1.
- Joint Jacobians, actuator torques/speeds/current/thermal margins, transmission losses, and motor selection.
- Link stress, buckling, fatigue, bearing loads, deflection, and material allowables.
- Robust uncertainty bounds or probabilistic friction unless supplied and implemented in a later version.
- Proof of support stability under disturbances or proof of physical feasibility.

## 10. Project blockers

A project-specific run remains blocked until released geometry and contact datums, mass and centre-of-mass data, per-contact terrain normals, justified friction coefficients, and reviewed provenance are supplied. The current null-valued design template is not a valid input.

**Current disposition:** implementation candidate with synthetic regression tests; execution in the project's Colab validation workflow remains pending. No project-specific force result, actuator result, or physical validation is claimed.
