# Preliminary Stability and Locomotion Analysis

## Static support condition

For level, rigid ground with point feet and a support set `S`, form the convex hull of active foot contact points in the ground plane. The static support margin is the signed minimum distance from the center-of-mass projection to the polygon boundary: positive inside, zero on the boundary, negative outside. This is a useful screening condition for flat-ground postures, not a complete proof of equilibrium, disturbance resistance, or dynamic stability [7] [8]. On irregular terrain or with nonvertical contact normals, assess feasible contact forces and friction cones directly [8].

For an alternating tripod gait, each phase has three stance feet. The two tripods must be checked separately throughout the cycle. A geometrically plausible triangle is not sufficient if the center of mass exits it, its margin approaches zero, friction is insufficient, legs saturate, or the required foot path is unreachable. The gait literature documents tripod support cases whose projected center of mass lies outside the support triangle [7].

## Contact-force distribution

In a level-ground, vertical-force-only model, the three support reactions `N_i` satisfy

```text
sum_i N_i = W
sum_i x_i N_i = W x_G
sum_i y_i N_i = W y_G
N_i >= 0
```

where `W=mg`, `(x_i,y_i)` are active contact coordinates, and `(x_G,y_G)` is the projected center of mass. For three non-collinear contacts these equations determine the three reactions; they are equal only when symmetry places the center of mass at the support-triangle centroid. With four or more contacts, the reactions are statically indeterminate and need a load-sharing model or constrained optimization. Include tangential reaction forces and `||F_t,i|| <= mu_i N_i` when evaluating slip.

## Quasi-static acceleration screen

For a flat-ground body whose center of mass is height `h` above the contact plane, a reduced quasi-static screen shifts the effective ground-plane point by approximately `x_eff = x_G - h a_x/g` and `y_eff = y_G - h a_y/g`, under the chosen sign convention and negligible angular momentum. Require this point to remain inside the support region with a declared positive margin. This is not a full dynamic criterion; body angular momentum, impact, compliance, actuator torque limits, and time-varying contact must be analyzed separately [8] [9].

## Architecture implications

- **A:** Yaw changes foot azimuth, but under the one-pitch/one-distal-link model the ground-height condition couples pitch to radial reach. The tripod foot placements may therefore be kinematically infeasible even if their support triangle is favorable.
- **B:** A planar leg can place feet along its fixed plane. Forward tripod gait is plausible if all stance/swing paths fit the planes and workspaces. The same fixed planes restrict lateral foot movement; an out-of-plane body displacement may require slip or a different support strategy.
- **C:** Three joint coordinates permit independent planar radius/height and yaw within the reachable set, allowing broader foothold selection. A feasible foothold remains subject to joint limits, collisions, contact-force feasibility, and actuator torque.

These are feasibility observations from the stated kinematic models, not evidence that any gait has been executed or found stable. No numerical margin is reported because foot coordinates, body center of gravity, contact friction, and gait phases are unknown.

## Phase 1 analysis needed

After geometry and payload assumptions are specified, compute both support triangles across a full proposed tripod cycle; evaluate support margin, contact force fractions, friction demand, torque margin, reachability, and collisions at lift-off/touchdown; repeat with center-of-gravity and payload uncertainty. Dynamic gait stability is reserved for Phase 3. See the [main report](../../reports/phase-1/phase-1-mechanical-engineering-report.md).

## References

[7]: https://www.mdpi.com/2076-3417/10/8/2959 "Liu et al., Fault-tolerant tripod gait planning and verification of a hexapod robot"
[8]: https://lall.stanford.edu/papers/bretl_eqmcut_ieee_tro_projection_2008_08_01_01/pubdata/entry.pdf "Bretl and Lall, Testing static equilibrium for legged robots"
[9]: https://www.mdpi.com/2218-6581/10/3/100 "Coelho et al., Trends in the control of hexapod robots"
