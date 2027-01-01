# Preliminary Torque and Load Analysis

## Status

No numeric joint torque is approved. Chassis/segment lengths, structural and actuator masses, payload/location, center of gravity, gait accelerations, support phases, friction, and motor characteristics are not yet defined. This document specifies the calculation model and the measured inputs required.

## Contact-force solution

For each support set, solve the whole-body force and moment equilibrium, not `total weight / 6`. For foot contacts `i` at positions `r_i`, reaction forces `f_i`, center of mass `r_G`, mass `m`, and gravity vector `g`:

```text
sum_i f_i + m g = 0
sum_i (r_i - r_G) × f_i = 0
```

Each contact must obey its ground normal and friction constraint, e.g. `||f_t,i|| <= mu_i f_n,i` for a Coulomb friction cone. With exactly three non-collinear point contacts on flat ground and vertical forces only, the three vertical reactions follow from total vertical force and two moment equations. With more than three contacts, the static force distribution is underdetermined; solve a constrained optimization that respects friction, contact, leg torque, and actuator limits. Use actual foot coordinates and measured/estimated center of gravity. Bretl and Lall show why contact-force feasibility and friction matter beyond a geometric support hull [8].

## Joint torque from Jacobians and dynamics

For joint coordinates `q`, foot Jacobian `J(q)`, and ground wrench `F_foot`, the joint load induced by the contact wrench is `tau_contact = J(q)^T F_foot`. Add gravity, link inertia, friction, and transmission effects. A general rigid-body model is

```text
tau = M(q) q_ddot + C(q,q_dot) q_dot + g(q) + J(q)^T F_foot + tau_friction
```

with the sign convention stated for each model. The Jacobian-transpose mapping is a standard force/torque relation [12]. For the planar pitch chain, a static vertical point load `F_z` at the toe contributes a pitch moment with magnitude equal to the vertical force times the horizontal moment arm; its exact sign and value follow from the configured `J(q)` and full geometry.

For a two-link pitch chain with center-of-mass distances `d_f,d_t` from the proximal end of each link, link masses `m_f,m_t`, and toe/payload mass `m_p`, a gravity-only pitch estimate (positive-angle convention of `geometry-analysis.md`) is

```text
tau_1,g = -g[(m_f d_f + (m_t+m_p)L_f) cos(q_1)
             + (m_t d_t + m_p L_t) cos(q_1+q_2)]
tau_2,g = -g[(m_t d_t + m_p L_t) cos(q_1+q_2)]
```

These are only the link-gravity terms. Include body-support force through `J^T F`, acceleration terms, leg mass/inertia, impact loads, friction, and efficiency. Candidate A requires its own yaw-pitch Jacobian and distal-link mass model. For an ideal vertical yaw axis, gravity alone creates no moment about yaw, but tangential foot force, leg inertia, axis misalignment, and structural friction can create yaw load.

## Required scenarios and torque definitions

Calculate each candidate under at least: static stand with six contacts; each tripod support phase; asymmetric center-of-gravity/payload placement; boundary footholds; lift and touchdown; start/stop acceleration; and a failed or unloaded contact if fault tolerance is a requirement. Evaluate both limbs on the loaded side and actuator direction worst cases.

Report separately: **static holding torque** from gravity/contact loads; **dynamic torque** from `M,C` terms and commanded acceleration; **peak torque** during bounded transient/contact events; and **continuous recommended torque** allowed by the actuator's thermal/duty-cycle curve at the intended cycle. Apply a declared design factor to the appropriate validated rating. Do not substitute a stall rating for a continuous rating or use one fixed factor before supplier and duty-cycle data exist.

For sensitivity, the gravity moment from a point mass is `tau = m g r_perp`, where `r_perp` is the perpendicular horizontal lever arm. It scales linearly with payload and lever arm. The Phase 1 report gives an illustrative lever-arm sensitivity only; none of those arm lengths are a selected robot dimension.

## Actuator gate

The TowerPro MG90S product page lists stall torque and describes the gear set and shaft as upgraded to aluminum 6061-T6 [1]. It does not list continuous torque, rated current, angular travel, thermal or duty-cycle limits, gear-life rating, or allowable output-shaft radial/axial load. Pololu notes servo current is often unspecified and average draw depends on the application [2]. Therefore no MG90S torque margin, continuous-load safety, or runtime is calculated here. Obtain a traceable part/lot datasheet and characterize actual units before approval.

The design should route structural bending and radial loads through a supported shaft/bracket or bearing where needed, instead of assuming the servo spline and housing are a structural bearing. A published legged-robot design uses an opposing flange bearing to reduce radial load on its servo shaft; that is a design precedent, not a load rating for this robot [10].

See the [main report](../../reports/phase-1/phase-1-mechanical-engineering-report.md) and [stability analysis](stability-preliminary-analysis.md).

## References

[1]: https://towerpro.com.tw/product/mg90s-3/ "TowerPro MG90S product specification"
[2]: https://www.pololu.com/blog/16/electrical-characteristics-of-servos-and-introduction-to-the-servo-control-interface "Pololu electrical characteristics of servos"
[8]: https://lall.stanford.edu/papers/bretl_eqmcut_ieee_tro_projection_2008_08_01_01/pubdata/entry.pdf "Bretl and Lall, Testing static equilibrium for legged robots"
[10]: https://www.mdpi.com/2076-3417/11/22/10705 "Shi et al., Structural Design, Simulation and Experiment of Quadruped Robot"
[12]: https://modernrobotics.northwestern.edu/nu-gm-book-resource/11-5-force-control/ "Modern Robotics, Jacobian-transpose force control"
