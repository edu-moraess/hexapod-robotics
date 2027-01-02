# Phase 1 Mechanical Engineering Report

- **Project:** Hexapod Robotics — ArqTech Labs
- **Repository:** `edu-moraess/hexapod-robotics`
- **Report date:** 2027-01-01
**Status:** Phase 1 in progress. Candidate C (18-DOF yaw-pitch-pitch) is the project-owner-directed working reference for the next design iteration. It is not a frozen/approved architecture, completed mechanical design, or parametric CAD model.

Under the explicit models used here, **C (yaw-pitch-pitch) is the strongest kinematic candidate for a robot that must place all six feet independently in forward, lateral, vertical, and turning motions**. **B (pitch-pitch) is the lower-complexity candidate for primarily fore/aft walking on a flat surface**. **A, modeled as vertical yaw, fixed coxa offset, one pitch joint, and one rigid distal link, constrains stance placement at fixed body height**. The owner has directed the team to use C as the working baseline because of the intended multi-directional foothold and terrain-adaptation capability. This does not freeze the architecture: the locomotion envelope, payload, geometry, component lot, and cost target remain unapproved.

## Requirements and evidence classification

| Class | Phase 1 entry | Treatment in this report |
|---|---|---|
| Confirmed | The robot has six legs and the three stated candidates are A: 12 yaw-pitch, B: 12 pitch-pitch, and C: 18 yaw-pitch-pitch. | Compare exactly these candidates; do not introduce a fourth topology. |
| Confirmed | Candidate A's lateral neutral orientation near ±90° to the body longitudinal axis is a proposal, not a fixed requirement. | Keep each leg azimuth as a design parameter. |
| Confirmed | Dimensions, links, joint travel, mass, payload, speed, foot-lift height, power, cost, and final hardware are not fixed. | Keep them configurable; do not infer final values. |
| Confirmed | Phase 1 must compare geometry, kinematics, mechanical loading, stability, mass, electrical power, fabrication, maintenance, and expansion. | Use equations and evidence where possible, and mark unavailable numerical outputs. |
| Hypothesis A | A has a vertical yaw axis, a fixed coxa offset, one pitch joint, and one rigid distal link. | This is only the assumed mechanism for the conditional analysis. The intended post-pitch linkage remains unresolved. |
| Hypothesis B | B has two pitch joints in one fixed vertical plane per leg. | Plane azimuth can vary by leg, but there is no active out-of-plane foot coordinate. |
| Hypothesis C | C has a vertical yaw axis followed by two pitch links. | Standard yaw plus planar 2R leg model; offsets and sign conventions remain parameters. |
| Sourced datum | TowerPro lists MG90S mass 13.4 g and prints stall-torque units as 1.8 kg/cm at 4.8 V and 2.2 kg/cm at 6.6 V. | SI conversions below are conditional on interpreting the printed unit as kgf·cm. Neither value is verified for the procurement lot [1]. |
| Derived estimate | 12 reference servos total 160.8 g; 18 total 241.2 g; C adds 80.4 g over either 12-servo option. | Product of stated unit mass and actuator count only. It excludes every other robot part. |
| Unknown | Application, terrain, stride, body pose, materials, dimensions, payload distribution, friction, servo current/continuous torque, fabrication process, supplier prices, and service life. | No numerical load, battery, total mass, cost, static margin, or measured workspace is asserted. |

The [18-DOF mechanical reference architecture](../../docs/mechanical-design/mechanical-reference-architecture.md) now defines the working joint chain, axes, coordinate convention, six-leg layout template, and validation gates. A traceable requirements table with verification routes is maintained in [`system-requirements.md`](../../docs/requirements/system-requirements.md). The common candidate-comparison protocol is documented in the [Phase 1 geometry validation plan](../../docs/mechanical-design/phase-1-geometry-validation-plan.md).

## Model frames and forward geometry

The common body frame has `+x` forward, `+y` left, and `+z` upward. Leg `i` attaches at `b_i=(x_i,y_i,z_i)`. All six attachment points and the neutral plane/leg azimuths are configurable. Angles are in radians in the equations. A world-frame target uses `p_i^W = p_BW + R_BW p_i^B`.

The linked [`geometry analysis`](../../docs/mechanical-design/geometry-analysis.md) defines separate transformations for A, B, and C. The [symbolic schematic](kinematic-schematics.svg) labels the same joints and parameters. It is not to scale and is not a CAD validation artifact.

### A — yaw plus one pitch output

With neutral azimuth `alpha_i`, yaw `psi`, pitch `q`, fixed offset `c`, and rigid distal-link length `L`, the assumed forward map is:

```text
rho = c + L cos(q)
x = x_i + rho cos(alpha_i + psi)
y = y_i + rho sin(alpha_i + psi)
z = z_i - L sin(q)
```

This map has two joint variables. The foot therefore lies on a two-dimensional surface in 3D; it does not occupy a three-dimensional volume. The pitch angle simultaneously changes radial reach and height. If the body remains level at a fixed height and the foot stays on level ground, the foot-height constraint fixes `q` and therefore `rho`. Yaw then sweeps the foot around a horizontal arc at that radius. A generic stance translation changes both horizontal distance and direction from each hip, so this model cannot independently satisfy arbitrary foothold changes for three supporting legs.

A's proposed neutral lateral angle near ±90° is only one parameterization to compare. It changes the direction of the swept arc, not the coupling between height and radius. This conclusion applies only to the assumed vertical yaw, fixed coxa offset, one pitch joint, and rigid distal link. The project's intended post-pitch linkage and joint-axis arrangement remain unresolved; a different mechanism requires its own model before the conclusion can be applied.

### B — fixed-plane pitch-pitch

For a fixed plane azimuth `beta_i`, link lengths `L_f,L_t`, and pitch angles `q_1,q_2`, with in-plane offset `c`:

```text
s = c + L_f cos(q_1) + L_t cos(q_1+q_2)
x = x_i + s cos(beta_i)
y = y_i + s sin(beta_i)
z = z_i - L_f sin(q_1) - L_t sin(q_1+q_2)
```

After removing offset `c`, the unconstrained planar reach condition is `|L_f-L_t| <= D <= L_f+L_t`, where `D` is the distance from the first pitch axis to the foot. Joint limits and physical link envelopes reduce that workspace. The planar Jacobian determinant magnitude, **derived here from the stated map**, is `L_f L_t |sin(q_2)|`; full extension and full fold are singular or poorly conditioned. Reference [5] supports the 2R reach boundary and boundary singularity, not this explicit determinant formula.

B provides two coordinates in a fixed vertical plane: one horizontal coordinate along that plane and one vertical coordinate. It can therefore vary fore/aft stride and lift height when the relevant plane is aligned with the intended stride. It cannot independently change the foot coordinate normal to that plane. During stance, a fixed world foot imposes the body-relative velocity `-v_B - omega_B × r_i`; its horizontal part must remain along each active leg's fixed plane. Thus a common body translation or turn is feasible only when all active support legs' planes and footholds agree with that motion. A sagittal arrangement favors the motion it was aligned to; it does not establish lateral capability.

### C — yaw-pitch-pitch

For yaw `psi`, fixed coxa offset `c`, pitch links `L_f,L_t`, and angles `q_1,q_2`:

```text
rho = c + L_f cos(q_1) + L_t cos(q_1+q_2)
x = x_i + rho cos(alpha_i + psi)
y = y_i + rho sin(alpha_i + psi)
z = z_i - L_f sin(q_1) - L_t sin(q_1+q_2)
```

Yaw chooses a vertical motion plane. The pitch pair sets radial and vertical coordinates within that plane. The reachable set is a yaw-swept 2R workspace, clipped by joint limits, coxa offset, collision, and body/ground clearance. After subtracting `c`, reach requires `|L_f-L_t| <= sqrt((rho-c)^2+(z_i-z)^2) <= L_f+L_t`. The planar chain loses rank at full extension/fold; yaw is ill-conditioned near zero radial distance. This decomposition matches published closed-form yaw-pitch-pitch hexapod models [6].

C's third joint makes a full foot-position target possible within its reachable volume. This is a capability advantage, not proof of collision-free whole-body paths, force feasibility, stability, or actuator adequacy.

### Motion-direction comparison

| Motion | A: yaw-pitch | B: pitch-pitch | C: yaw-pitch-pitch |
|---|---|---|---|
| Forward/backward | Possible only for trajectories compatible with the radius-height coupling; level stance is restrictive. | Most direct capability when fixed planes align with fore/aft stride. | Directly commandable within the workspace. |
| Lateral/crab | Yaw changes foot azimuth, but stance radius remains coupled to height; a full tripod translation is unproven and generically constrained. | No independent out-of-plane foot motion from fixed-plane legs; repositioning may require body orientation changes, different contact sequencing, compliance, or slip. | Lateral footholds can be commanded within reach and collision limits. |
| Body rotation | Yaw joints provide individual azimuth motion; stance radii and compatible contact geometry still constrain the body trajectory. | A turn is possible only for compatible fixed-plane orientations and footholds; not a general independent foot-position solution. | Each stance foot can be placed around a turn trajectory within its workspace. |
| Foot lift | Height changes with radial reach through the one pitch joint. | Two-link bending provides lift in-plane. | Lift can be varied with radial placement using the pitch pair. |
| Independent six-foot placement | Each foot has two commanded coordinates on a constrained surface. | Each foot has two commanded coordinates in a fixed plane. | Each foot has three commanded coordinates in a reachable volume. |

These are kinematic feasibility comparisons. A motion capability is not verified until the complete six-leg trajectory is checked against stance constraints, joint limits, singularities, collision, friction, and loads.

## Mechanical loads and torque method

For every support phase, first solve the ground reaction forces and then map them to joint loads. With feet at `r_i`, reaction forces `f_i`, center of mass `r_G`, total mass `m`, and gravity `g`:

```text
sum_i f_i + m g = 0
sum_i (r_i-r_G) × f_i = 0
||f_t,i|| <= mu_i f_n,i
```

Here `f_i` is the contact force exerted by the environment on the robot. On level terrain, with exactly three non-collinear point contacts and vertical forces only, the three vertical reactions can be solved from vertical-force balance and two moment balances. Their values are the barycentric weights of the projected center of mass in the support triangle times total weight. The loads are equal only when the geometry places the center of mass at that triangle's centroid. With four or more active contacts, force sharing is generally underdetermined; it requires a load-sharing assumption or constrained optimization. A support polygon alone does not prove contact-force feasibility when friction, terrain normals, torque bounds, or dynamic motion matter [8].

Let `q` denote the **full generalized-coordinate vector** of the floating-base robot (base position/orientation coordinates plus all joint coordinates), and let `J_{v,i}(q) = ∂p_i/∂q` be the translational Jacobian for contact foot `i`, expressed in the same frame as `F_{ext,i}`. Let `F_{ext,i}` be the force exerted by the environment on the robot at that foot (ground-on-robot reaction). With generalized effort positive in the direction of increasing coordinates, one contact contributes `Q_{ext,i} = J_{v,i}(q)^T F_{ext,i}`. For the complete robot with active contact set `S`, sum all active-contact contributions:

```text
Q_contact = sum_{i in S} J_{v,i}(q)^T F_{ext,i}
```

Equivalently, stack the active-contact Jacobians and forces and use the transpose mapping once. The single-contact expression is appropriate only for an isolated leg/contact model; it must not be mistaken for the complete multi-foot robot contribution. For a full foot wrench, use each 6D geometric Jacobian and a wrench expressed in the matching frame. The ideal whole-robot dynamics, with generalized actuator effort (zero in unactuated coordinates), are:

```text
M(q) q_ddot + C(q,q_dot) q_dot + g(q)
  = tau_act + sum_{i in S} J_{v,i}(q)^T F_{ext,i} + tau_friction,on_robot

tau_act
  = M(q) q_ddot + C(q,q_dot) q_dot + g(q)
    - sum_{i in S} J_{v,i}(q)^T F_{ext,i} - tau_friction,on_robot
```

Here `g(q)` is the generalized gravity term in the dynamics model. It is not itself a measured actuator torque; the actuator effort needed to compensate gravity appears through this term in the inverse-dynamics equation. `tau_friction,on_robot` is the signed generalized friction torque exerted on the robot; the actuator effort needed to overcome losses is not to be added with an assumed sign in place of it. If a source instead defines foot force as robot-on-ground, reverse its sign before using this equation. Reference [12] supports the Jacobian-transpose relation; the action–reaction sign follows from the explicit convention above.

For the 2R pitch chain, the gravity-only terms with link masses `m_f,m_t`, center-of-mass distances `d_f,d_t`, and toe/payload mass `m_p` are:

```text
tau_1,g = -g[(m_f d_f + (m_t+m_p)L_f) cos(q_1)
             + (m_t d_t + m_p L_t) cos(q_1+q_2)]
tau_2,g = -g[(m_t d_t + m_p L_t) cos(q_1+q_2)]
```

These expressions exclude the external support-force contribution and all dynamic terms. Candidate A needs a separate mass/Jacobian model. An ideal vertical yaw axis has no gravity moment about its own axis, but ground-force tangential components, yaw acceleration, axis errors, and friction still load it [12].

Torque must be reported as **static holding**, **dynamic estimated**, **peak transient**, and **continuous recommended**. The MG90S public specification provides only stall torque. It does not state continuous torque, rated current, thermal limits, life, or shaft load [1]. Therefore no MG90S operating margin is calculable. The companion [`torque analysis`](../../docs/mechanical-design/torque-analysis.md) lists input requirements and test cases.

A sensitivity relation is `tau = m g r_perp`. A 1 kg point mass produces 0.490 N·m at a 50 mm horizontal lever arm, 0.981 N·m at 100 mm, and 1.471 N·m at 150 mm. These are deliberately illustrative lever arms, not proposed robot dimensions or actual per-leg loads. They show why both payload distribution and the perpendicular moment arm must be defined before actuator selection.

## MG90S suitability

TowerPro's product page states a mass of 13.4 g and headline dimensions of 22.8 × 12.2 × 28.5 mm. The separate configure table lists A–F dimensions of 32.5, 22.8, 28.4, 12.4, 32.1, and 18.5 mm, so the page's dimensional presentations are not reconciled [1]. It prints stall torque as 1.8 kg/cm at 4.8 V and 2.2 kg/cm at 6.6 V. **Only if** the vendor's `kg/cm` means kgf·cm, these convert to 0.1765 N·m and 0.2157 N·m respectively. These are stall values, not continuous walking torque, and the unit interpretation remains unconfirmed.

The same manufacturer page states an operating-voltage line of 4.8 V while listing torque at 6.6 V and speed at 6.0 V [1]. Do not infer a 6.0/6.6 V operating limit; resolve the voltage, dimensional, and unit ambiguities with the supplier for the exact revision and lot before selecting a rail or using torque conversions. TowerPro describes the gear set and shaft as upgraded to aluminum 6061-T6 [1]. The page does not state angular travel, current, continuous torque, thermal or duty-cycle limits, gear-life rating, or allowable radial/axial output-shaft load. It also warns buyers about counterfeit units, so revision and lot traceability matter.

Pololu's general servo guidance notes that current is frequently unspecified, stall current sets a supply-sizing bound, and average current depends on the application [2]. Its generic micro-servo current range is not a measured MG90S rating. Do not use a shop listing or a generic category value as a substitute for testing the exact six- or 18-unit lot.

**Preliminary judgment:** MG90S remains a low-cost investigation candidate, not an approved leg actuator. Its published stall rating alone is insufficient to qualify it for loaded walking. A structural pivot should carry link bending and radial loads through a supported shaft/bracket or appropriately selected bearing where analysis requires it. A published quadruped design uses an opposing flange bearing to reduce radial force on a single-axis servo; that is a design precedent, not a load rating for this robot [10].

## Mass, power, and cost

The manufacturer's stated reference mass gives these calculated actuator-only sums:

| Candidate | Actuator count | MG90S reference mass per actuator | Calculated actuator-only subtotal |
|---|---:|---:|---:|
| A | 12 | 13.4 g | 160.8 g |
| B | 12 | 13.4 g | 160.8 g |
| C | 18 | 13.4 g | 241.2 g |

These subtotals exclude structure, brackets, links, feet, bearings, controller, PWM board, battery, regulators, wires, sensors, fasteners, and payload. The total robot mass is not calculable. C adds six reference servos, or 80.4 g, before any added support structure or wiring.

No MG90S average, movement, or stall current was found on the manufacturer's specification page [1]. Therefore peak current, battery capacity, regulator size, discharge rate, wire gauge, thermal load, and runtime cannot be honestly stated. Size from an exact part's verified limits and measurements across representative gait phases. Budget `I_peak` by a credible concurrent-load case and `I_average` by a measured gait cycle. Select battery capacity from average power/runtime with conversion losses and allowed depth of discharge; verify peak discharge separately.

Keep actuator supply separate from logic power as a design option to evaluate. Espressif's ESP32 Series Datasheet v5.3 recommends 3.3 V and at least 500 mA supply capability at chip level; its stated 2.3 V minimum applies only when there is no in-package flash/PSRAM, while variants with 3.3 V in-package flash/PSRAM have a 3.0 V minimum. This is not a board-current measurement or universal board-regulator rating; verify the exact chip/module/board and peripherals [4]. The PCA9685 is a 16-channel LED PWM controller with totem-pole LED output-stage ratings of 25 mA sink / 10 mA source at 5 V, not a servo power output [3]. If adopted, 12 PWM signals fit within its 16 channels; 18 signals require at least 18 output channels, e.g. more than one device. Power servos from a separately sized actuator rail, and design a safe signal reference and protection scheme.

Cost has no defensible numeric range without a region, currency, supplier, fabrication process, dated quotes, and BOM. The actuator-only formulas are `12 p_s` for A/B and `18 p_s` for C, where `p_s` is the verified unit price. C adds six actuator prices plus candidate-specific brackets, cabling, and supply capacity. If a PCA9685 is chosen, C also requires more PWM channels than one 16-channel device. The companion [`mass and power budget`](../../docs/mechanical-design/mass-and-power-budget.md) lists all TBD categories.

## Stability and tripod gait

For flat rigid ground with point contacts and vertical normals, the projected center of mass must lie within the convex hull of the active support feet as a geometric static-equilibrium screen. Define signed static margin as the minimum perpendicular distance to the support-polygon boundary, positive inside and negative outside. A two-phase tripod gait must be checked in both support triangles, at every relevant body pose and payload condition. Liu et al. report particular support triangles in their fault-tolerant gait study whose projected center of gravity lies outside the triangle; this is not evidence that every alternating tripod gait is unstable [7].

The support polygon is only a screening condition under those contact assumptions. Static equilibrium also requires contact forces that balance the full wrench without violating friction; feasible joint torques are a separate check [8]. Static and dynamic stability are distinct analyses [9]. Under a reduced flat-ground quasi-static model with constant COM height, negligible angular-momentum effects, and the stated sign convention, horizontal body acceleration shifts the effective load point by the derived approximation `x_eff=x_G-h a_x/g`, `y_eff=y_G-h a_y/g`. This reduced formula is not validated by [9], and keeping this point inside a positive support margin is not a complete dynamic proof.

No numerical static margin or force distribution is reported because foot coordinates, body center of gravity, friction, gait phase, and mass distribution are unknown. Candidate C permits more foothold adjustment; it does not guarantee stability. Candidate B may support a tripod gait for compatible planes and longitudinal trajectories. Candidate A's reach coupling can make a geometrically favorable support triangle unreachable. See the [`preliminary stability analysis`](../../docs/mechanical-design/stability-preliminary-analysis.md).

## Irregular-terrain mission and gait implications

The initial mission is **walking over uneven ground**, not climbing vertical walls or ceilings. The terrain envelope is not yet quantified: obstacle/step height, gap width, ramp and cross-slope limits, friction, speed, payload, and operating duration remain TBD. The proposed qualitative verification classes are a flat reference surface, uneven height fields, isolated low obstacles/rocks, longitudinal ramps, cross-slopes, and transitions between these conditions. The corresponding requirements and verification routes are maintained in [irregular-terrain requirements](../../docs/mechanical-design/irregular-terrain-requirements.md).

Uneven terrain changes more than the geometric support polygon. Feet may contact at different elevations and with nonvertical surface normals; contact forces, friction, body roll/pitch/height, touchdown uncertainty, and joint/actuator limits must be considered together. A support polygon on a projected plane remains a useful screening tool under its assumptions, but it is not a complete equilibrium or dynamic-stability proof on irregular ground.

**Tripod gait is retained only as a flat-ground baseline.** On uneven terrain, its alternating three-foot support phases must be checked for actual contact, force feasibility, friction, reachable swing paths, and body posture throughout each transition. A slower ripple/wave-style sequence or locally adjusted gait phase may provide more continuous support in some terrain cases, but no alternative is selected here. Gait choice depends on the final mechanism, mass distribution, terrain envelope, actuator capability, and sensing/feedback strategy. Published hexapod work reports posture adaptation from terrain geometry, proprioceptive/force-based terrain classification, and camera-derived foothold optimization; these are different approaches rather than a single mandatory architecture [13–15].

The three mechanical candidates therefore have different risks, not a simple pass/fail ranking for rough terrain. A's stated one-pitch hypothesis couples foot height and radial reach; B's fixed-plane legs constrain out-of-plane foothold placement; C offers more independent foot positioning but adds actuators, mass, power, and mechanical interfaces. None is proven to traverse uneven terrain without a defined envelope and full six-leg analysis. The terrain requirement does not by itself prove that C is necessary or that B is adequate.

A camera or depth sensor may later provide terrain geometry and candidate footholds, but it is not required to begin mechanical engineering and does not replace contact-state estimation. Limited adaptation may also use proprioceptive information such as joint positions, body attitude, and contact feedback. Sensor selection is deferred until the mechanical architecture, interfaces, mass, power, and processing budget are understood. No terrain-perception or adaptive-gait algorithm is claimed as implemented in this phase.

## Comparative decision matrix

| Criterion | A — Yaw + Pitch | B — Pitch + Pitch | C — Yaw + Pitch + Pitch |
|---|---|---|---|
| Actuated DOF per leg | 2 | 2 | 3 |
| Spatial foot-position capability | Two-dimensional yaw-swept surface; height/radius coupled | Two-dimensional fixed vertical plane | Three-dimensional reachable volume, clipped by limits/offsets |
| Longitudinal walking | Constrained at fixed body height | Strongest candidate if planes align with stride | Feasible with workspace check |
| Lateral walking | Yaw azimuth helps reposition; stance coupling remains restrictive | Not independently available out of plane | Feasible in reachable, collision-free region |
| Rotation about body vertical | Possible in principle, constrained by stance geometry | Depends on fixed plane orientations and contact sequence | Broadest foothold-placement freedom |
| Static/dynamic torque | Unknown until mass, loads, and motors are specified | Unknown until mass, loads, and motors are specified | Unknown; extra DOF does not itself reduce load |
| Reference actuator mass | 160.8 g | 160.8 g | 241.2 g |
| Actuator price expression | `12 p_s` | `12 p_s` | `18 p_s` |
| Mechanical complexity | Medium; yaw support and geometry must be resolved | Lowest joint count and simplest kinematic plane | Highest joint, support, wiring, and assembly count |
| Expansion potential | Limited unless linkage changes | Limited to plane-compatible tasks | Best for future multi-directional foothold control |

No numeric scores are assigned because the project's weights and target values are not defined. Full rationale is in [`architecture-comparison.md`](../../docs/mechanical-design/architecture-comparison.md).

The next geometry-design increment is documented in the [parametric geometry design space](../../docs/mechanical-design/geometry-design-space.md). A dependency-free [single-leg workspace screening tool](../../tools/geometry/README.md) has also been added; its synthetic tests are not project dimensions or validation results.\n\n## CAD and model specification

Once inputs are approved, a FreeCAD model could use named parameters for chassis dimensions, six attachment locations/azimuths, segment lengths/envelopes, joint limits, ground clearance, and candidate configuration A/B/C, with separate assemblies, coordinate frames, verified actuator envelopes, and swept-volume checks. The FreeCAD wiki documents geometry definitions and feature/object properties [11]; that general capability does not establish a parametric model, constraints, or robot CAD artifact in this project.

No `.FCStd` file is created in this contribution. The actual dimensions, intended Candidate A linkage, and actuator envelope are not confirmed; a model with invented dimensions would look more certain than the evidence supports. The supplied SVG is a labelled kinematic schematic, not a parametric model or validated CAD. Once inputs are approved, create editable `.FCStd` assemblies, drawings, and BOM and check collisions over complete stance and swing paths.

## Recommendation and open risks

1. **Most promising for the full stated motion envelope:** C, because it provides independently controllable yaw, radial reach, and foot height. Select only if the project's need for lateral motion, turns, and workspace justifies the added six actuators, mass, wiring, power, and maintenance burden.
2. **Lowest complexity:** B, because it has 12 actuators and a planar two-link leg. It is a credible candidate if requirements prioritize slow forward/backward locomotion on flat ground and accept limited lateral stepping.
3. **Largest spatial mobility:** C under the assumed serial yaw-pitch-pitch model.
4. **Main limitation of A under the stated hypothesis:** pitch couples foot height and radial distance, constraining level-ground stance placement. The intended post-pitch linkage and joint-axis arrangement remain unspecified; this conclusion is conditional on the simplified model only.
5. **Main limitation of B:** fixed-plane motion prevents independent out-of-plane foothold commands; turning and lateral translation depend on plane orientation and gait sequencing.
6. **Main risks of C:** servo mass and peak current, output support loads, increased fabrication and maintenance, workspace singularities, collisions, and cost.
7. **Actuator recommendation:** do not approve MG90S from stall torque alone. Its published voltage data needs clarification, and continuous torque/current/thermal and shaft-load ratings are missing.
8. **Human decisions needed:** locomotion directions and terrain; acceptable speed and stride; target payload and location; body size/height limits; budget/currency and manufacturing process; acceptable battery/runtime; whether the extra freedom of C is worth its hardware cost; and confirmation of the intended A linkage.

Candidate C is the working reference by owner direction, not an approved or frozen design. Phase 1 remains **in progress**. No physical measurements, prototype tests, CAD model, simulation, or implementation results are claimed. No Phase 2 work is included.

## References

[1]: https://towerpro.com.tw/product/mg90s-3/ "TowerPro, MG90S product page (no publication/revision date stated)"
[2]: https://www.pololu.com/blog/16/electrical-characteristics-of-servos-and-introduction-to-the-servo-control-interface "Jan, Electrical characteristics of servos and introduction to the servo control interface, 3 February 2011"
[3]: https://www.nxp.com/products/power-drivers/lighting-driver-and-control-ics/led-drivers/16-channel-12-bit-pwm-fm-plus-ic-bus-led-driver:PCA9685 "NXP, 16-Channel, 12-bit PWM Fm+ I²C-Bus LED Driver; datasheet Rev. 4.0, 16 April 2015"
[4]: https://documentation.espressif.com/esp32_datasheet_en.html "Espressif, ESP32 Series Datasheet, v5.3, July 2026"
[5]: https://ed.iitm.ac.in/~sandipan/ed6007_2021_intro_to_IK_of_serial_manipulators.pdf "Sandipan Bandyopadhyay, Introduction to the inverse kinematics of serial manipulators (no date stated)"
[6]: https://www.nature.com/articles/s41598-026-56856-0 "Abderraouf Maoudj, Azhar Aulia Saputra, Brahim Brahmi, and Mourad Nouioua, SPINDER: an open-source 18-DoF hexapod robot with hierarchical central pattern generator control and analytic inverse kinematics, Scientific Reports 16, 26147 (9 June 2026)"
[7]: https://www.mdpi.com/2076-3417/10/8/2959 "Yiqun Liu, Xuanxia Fan, Liang Ding, Jianfeng Wang, Tao Liu, and Haibo Gao, Fault-Tolerant Tripod Gait Planning and Verification of a Hexapod Robot, Applied Sciences 10(8), 2959 (24 April 2020)"
[8]: https://lall.stanford.edu/papers/bretl_eqmcut_ieee_tro_projection_2008_08_01_01/pubdata/entry.pdf "Timothy Bretl and Sanjay Lall, Testing Static Equilibrium for Legged Robots, IEEE Transactions on Robotics (1 August 2008)"
[9]: https://www.mdpi.com/2218-6581/10/3/100 "Joana Coelho, Fernando Ribeiro, Bruno Dias, Gil Lopes, and Paulo Flores, Trends in the Control of Hexapod Robots: A Survey, Robotics 10(3), 100 (4 August 2021)"
[10]: https://www.mdpi.com/2076-3417/11/22/10705 "Yunde Shi, Shilin Li, Mingqiu Guo, Yuan Yang, Dan Xia, and Xiang Luo, Structural Design, Simulation and Experiment of Quadruped Robot, Applied Sciences 11(22), 10705 (12 November 2021)"
[11]: https://wiki.freecad.org/FreeCAD_Scripting_Basics "FreeCAD Wiki, FreeCAD Scripting Basics (no author/date stated)"
[12]: https://modernrobotics.northwestern.edu/nu-gm-book-resource/11-5-force-control/ "Modern Robotics, 11.5 Force Control, Northwestern University resource (no separate publication date stated)"

[13]: https://www.cambridge.org/core/journals/robotica/article/abs/development-and-implementation-of-a-new-approach-for-posture-control-of-a-hexapod-robot-to-walk-in-irregular-terrains/1B398F52F5E31EF8067E0E7D22BBF2B2 "Development and implementation of a new approach for posture control of a hexapod robot to walk in irregular terrains, Robotica."
[14]: https://link.springer.com/article/10.1007/s11465-020-0623-1 "Yue Zhao et al., Terrain classification and adaptive locomotion for a hexapod robot Qingzhui, 2021."
[15]: https://journal.hep.com.cn/fme/EN/10.1007/s11465-022-0742-y "Yunpeng Yin et al., Footholds optimization for legged robots walking on complex terrain, Frontiers of Mechanical Engineering, 2023."
