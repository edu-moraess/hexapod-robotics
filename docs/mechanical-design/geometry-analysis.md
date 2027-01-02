# Geometry and Preliminary Kinematics

## Coordinate convention and scope

Use a body frame `{B}` with `+x` forward, `+y` left, and `+z` upward. Use radians internally. Let leg `i` attach at `b_i=(x_i,y_i,z_i)` and let `alpha_i` be its neutral horizontal azimuth from body `+x`. These attachment coordinates and azimuths are parameters, not measured dimensions. A body-to-world pose `(R_BW,p_BW)` maps a body-frame foot target `p_i^B` to `p_i^W = p_BW + R_BW p_i^B`.

![Symbolic kinematic schematics for candidates A, B, and C](../../reports/phase-1/kinematic-schematics.svg)

The sketches are symbolic and not to scale. They illustrate the same coordinate and link definitions as the equations below; they are not CAD models or validated collision envelopes.

## Candidate A — vertical yaw followed by one pitch joint

The task describes two actuators but does not fully specify the post-pitch link arrangement. For a definite preliminary model, assume a vertical yaw at the coxa, a fixed horizontal offset `c` to the pitch axis, and one rigid distal link of length `L`. Let yaw be `psi` and pitch be `q`, measured so positive `q` lowers the foot. Then:

```text
rho = c + L cos(q)
x = x_i + rho cos(alpha_i + psi)
y = y_i + rho sin(alpha_i + psi)
z = z_i - L sin(q)
```

The Jacobian columns are `∂p/∂psi = (-rho sin(a), rho cos(a), 0)` and `∂p/∂q = (-L sin(q) cos(a), -L sin(q) sin(a), -L cos(q))`, where `a=alpha_i+psi`. Two joint variables produce a two-dimensional surface in 3D, not a volume. At fixed body height over level ground, the foot-height requirement fixes `q` (within the selected branch), which also fixes `rho`; yaw can then sweep the foot azimuth but cannot independently change radial reach. This coupling is the main gait risk for the stated topology.

The `±90°` lateral neutral orientation is represented by the configurable `alpha_i`; it must be compared with other layouts using workspace and interference checks. The project's actual post-pitch linkage and joint-axis arrangement remain unspecified. The conclusions here apply only to the stated vertical-yaw, fixed-offset, one-pitch, rigid-distal-link hypothesis; any different mechanism requires a new model before CAD. No passive links are assumed.

## Candidate B — fixed-plane pitch-pitch chain

Let `beta_i` be the fixed horizontal azimuth of leg `i`'s vertical motion plane; `e_i=(cos(beta_i),sin(beta_i))`. Let `c` be any fixed in-plane offset from the body attachment to pitch joint 1, and let `L_f,L_t` be femur and tibia lengths. For pitch angles `q_1,q_2`:

```text
s = c + L_f cos(q_1) + L_t cos(q_1+q_2)
z = z_i - L_f sin(q_1) - L_t sin(q_1+q_2)
x = x_i + s cos(beta_i)
y = y_i + s sin(beta_i)
```

The planar Jacobian, using coordinates `(s-c, z_i-z)`, is

```text
J_2R = [ -L_f sin(q_1)-L_t sin(q_1+q_2),  -L_t sin(q_1+q_2) ]
       [  L_f cos(q_1)+L_t cos(q_1+q_2),   L_t cos(q_1+q_2) ]
```

The determinant magnitude, **derived here from the stated Jacobian**, is `L_f L_t |sin(q_2)|`; the chain loses rank at full extension/fold, `q_2 = 0 or pi` modulo angle convention. Without joint limits, the distance `D` from joint 1 to the foot must satisfy `|L_f-L_t| <= D <= L_f+L_t`; joint stops, collisions, and segment thickness reduce the usable workspace. Reference [5] supports the 2R reach boundary and boundary singularity, not this explicit determinant formula.

The foot stays in one fixed vertical plane. It can vary fore/aft and height in that plane, but cannot independently step out of it. For a support foot fixed in world coordinates, the body-relative foot velocity is `-v_B - omega_B × r_i`; its horizontal component must lie along the fixed plane direction `e_i`. This restricts which translations and turns can be maintained during a stance phase. Plane azimuths must be designed for a declared gait, not assumed to solve every motion direction.

## Candidate C — yaw followed by two pitch links

Let `psi` be yaw, `c` a fixed coxa offset, and `L_f,L_t` the two pitch-link lengths. With pitch angles `q_1,q_2`, define

```text
rho = c + L_f cos(q_1) + L_t cos(q_1+q_2)
x = x_i + rho cos(alpha_i + psi)
y = y_i + rho sin(alpha_i + psi)
z = z_i - L_f sin(q_1) - L_t sin(q_1+q_2)
```

Yaw sets the sagittal plane; the pitch pair controls radial/vertical position within that plane. After subtracting the coxa offset, the planar reach condition is `|L_f-L_t| <= sqrt((rho-c)^2 + (z_i-z)^2) <= L_f+L_t`. This is a published yaw-plus-planar-2R topology and analytic-IK precedent [6], not validation of this project's geometry or performance. Joint limits further clip the workspace. The two-link Jacobian is singular at full extension/fold, while yaw is ill-conditioned when the horizontal radius is near zero. A coxa offset also leaves a central unreachable region.

## Reachability, turns, and collision checks

For every candidate, a requested body pose and desired stance/swing foot path must be transformed into each leg frame before solving joint positions. A target is feasible only if a valid joint solution exists within mechanical stops and clearances. Test both IK branches where applicable; reject targets outside the reachable set rather than silently clamping them.

The following checks need parameterized CAD or an explicit swept-volume calculation and are not completed by these equations alone: leg-to-leg clearance; leg-to-body clearance; servo and bracket envelope; foot-ground penetration; cable bend/strain; collision during lift, touchdown, stance, body translation, and body yaw; and tolerance accumulation. Model link cross-sections, joint housings, horns, fasteners, and safety clearance rather than only centerlines.

## FreeCAD model specification

Once project inputs are approved, a FreeCAD model could use named parameters for chassis dimensions, attachment coordinates/azimuths, offsets, link lengths, joint limits, envelopes, and separate A/B/C configurations. Represent actuator envelopes from verified supplier drawings; do not treat an approximate box as a validated MG90S model. Create coordinate systems at the body, each hip, and each link joint, and plan swept-volume checks. The FreeCAD wiki documents geometry definitions and feature/object properties [11]; it does not establish that this project has a parametric robot assembly, editable constraints, or a validated model.

No `.FCStd` file is included because the geometric inputs and actual actuator envelope are not approved. The schematic above is explanatory only. Related calculations and assumptions are in the [main report](../../reports/phase-1/phase-1-mechanical-engineering-report.md).

## References

[5]: https://ed.iitm.ac.in/~sandipan/ed6007_2021_intro_to_IK_of_serial_manipulators.pdf "Sandipan Bandyopadhyay, Introduction to the inverse kinematics of serial manipulators (no date stated)"
[6]: https://www.nature.com/articles/s41598-026-56856-0 "Abderraouf Maoudj, Azhar Aulia Saputra, Brahim Brahmi, and Mourad Nouioua, SPINDER: an open-source 18-DoF hexapod robot with hierarchical central pattern generator control and analytic inverse kinematics, Scientific Reports 16, 26147 (9 June 2026)"
[11]: https://wiki.freecad.org/FreeCAD_Scripting_Basics "FreeCAD Wiki, FreeCAD Scripting Basics (no author/date stated)"
