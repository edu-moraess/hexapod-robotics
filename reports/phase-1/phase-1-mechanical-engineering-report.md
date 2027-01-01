# Phase 1 Mechanical Engineering Report

- **Project:** Hexapod Robotics — ArqTech Labs
- **Repository:** `edu-moraess/hexapod-robotics`
- **Report date:** 2027-01-01
**Status:** Phase 1 in progress. This is a preliminary, parametric engineering assessment; it is not an approved architecture or a completed mechanical design.

Under the explicit models used here, **C (yaw-pitch-pitch) is the strongest kinematic candidate for a robot that must place all six feet independently in forward, lateral, vertical, and turning motions**. **B (pitch-pitch) is the lower-complexity candidate for primarily fore/aft walking on a flat surface**. **A (yaw-pitch with one rigid distal link) has a severe stance-placement constraint at fixed body height**. These findings do not select an architecture: the intended locomotion envelope, payload, geometry, component lot, and cost target remain unapproved.

## Requirements and evidence classification

| Class | Phase 1 entry | Treatment in this report |
|---|---|---|
| Confirmed | The robot has six legs and the three stated candidates are A: 12 yaw-pitch, B: 12 pitch-pitch, and C: 18 yaw-pitch-pitch. | Compare exactly these candidates; do not introduce a fourth topology. |
| Confirmed | Candidate A's lateral neutral orientation near ±90° to the body longitudinal axis is a proposal, not a fixed requirement. | Keep each leg azimuth as a design parameter. |
| Confirmed | Dimensions, links, joint travel, mass, payload, speed, foot-lift height, power, cost, and final hardware are not fixed. | Keep them configurable; do not infer final values. |
| Confirmed | Phase 1 must compare geometry, kinematics, mechanical loading, stability, mass, electrical power, fabrication, maintenance, and expansion. | Use equations and evidence where possible, and mark unavailable numerical outputs. |
| Hypothesis A | A has a vertical yaw axis, a fixed coxa offset, one pitch joint, and one rigid distal link. | This minimal interpretation allows a definite forward map. The project owner must confirm or replace it. |
| Hypothesis B | B has two pitch joints in one fixed vertical plane per leg. | Plane azimuth can vary by leg, but there is no active out-of-plane foot coordinate. |
| Hypothesis C | C has a vertical yaw axis followed by two pitch links. | Standard yaw plus planar 2R leg model; offsets and sign conventions remain parameters. |
| Sourced datum | TowerPro lists MG90S mass 13.4 g and stall torque 1.8 kgf·cm at 4.8 V and 2.2 kgf·cm at 6.6 V. | Convert to SI and calculate actuator-only reference subtotals. Not a selected actuator or verified procurement-lot value [1]. |
| Derived estimate | 12 reference servos total 160.8 g; 18 total 241.2 g; C adds 80.4 g over either 12-servo option. | Product of stated unit mass and actuator count only. It excludes every other robot part. |
| Unknown | Application, terrain, stride, body pose, materials, dimensions, payload distribution, friction, servo current/continuous torque, fabrication process, supplier prices, and service life. | No numerical load, battery, total mass, cost, static margin, or measured workspace is asserted. |

A traceable requirements table with verification routes is maintained in [`system-requirements.md`](../../docs/requirements/system-requirements.md).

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

A's proposed neutral lateral angle near ±90° is only one parameterization to compare. It changes the direction of the swept arc, not the coupling between height and radius. If the intended A design has extra passive links, a different actuator axis, or intentional body-height motion, its actual linkage must be specified before this conclusion can be applied to that different mechanism.

### B — fixed-plane pitch-pitch

For a fixed plane azimuth `beta_i`, link lengths `L_f,L_t`, and pitch angles `q_1,q_2`, with in-plane offset `c`:

```text
s = c + L_f cos(q_1) + L_t cos(q_1+q_2)
x = x_i + s cos(beta_i)
y = y_i + s sin(beta_i)
z = z_i - L_f sin(q_1) - L_t sin(q_1+q_2)
```

After removing offset `c`, the unconstrained planar reach condition is `|L_f-L_t| <= D <= L_f+L_t`, where `D` is the distance from the first pitch axis to the foot. Joint limits and physical link envelopes reduce that workspace. The planar Jacobian determinant magnitude is `L_f L_t |sin(q_2)|`; full extension and full fold are singular or poorly conditioned [5].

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

On level terrain, with exactly three non-collinear point contacts and vertical forces only, the three vertical reactions can be solved from vertical-force balance and two moment balances. Their values are the barycentric weights of the projected center of mass in the support triangle times total weight. The loads are equal only when the geometry places the center of mass at that triangle's centroid. With four or more active contacts, force sharing is generally underdetermined; it requires a load-sharing assumption or constrained optimization. A support polygon alone does not prove contact-force feasibility when friction, terrain normals, torque bounds, or dynamic motion matter [8].

For a leg with Jacobian `J(q)` and foot wrench `F`, contact loading maps to joint torque through `tau_contact = J(q)^T F`. Include link gravity, inertia, Coriolis/centrifugal terms, transmission friction, impacts, and structural compliance:

```text
tau = M(q) q_ddot + C(q,q_dot) q_dot + g(q) + J(q)^T F_foot + tau_friction
```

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

TowerPro's own product page lists a stated mass of 13.4 g, dimensions of 22.8 × 12.2 × 28.5 mm, stall torque of 1.8 kgf·cm at 4.8 V and 2.2 kgf·cm at 6.6 V, and speed values at 4.8 V and 6.0 V [1]. Converting the stall figures gives 0.1765 N·m at 4.8 V and 0.2157 N·m at 6.6 V. These are stall values; they do not establish continuous walking torque.

The same manufacturer page states an operating-voltage line of 4.8 V while listing torque at 6.6 V and speed at 6.0 V [1]. Resolve this ambiguity with an authorized supplier for the exact purchased revision before setting the servo rail. TowerPro describes the gear set and shaft as upgraded to aluminum 6061-T6 [1]. The page does not state angular travel, current, continuous torque, thermal or duty-cycle limits, gear-life rating, or allowable radial/axial output-shaft load. It also warns buyers about counterfeit units, so revision and lot traceability matter.

Pololu's general servo guidance notes that current is frequently unspecified, stall current sets a supply-sizing bound, and average current depends on the application [2]. Its generic micro-servo current range is not a measured MG90S rating. Do not use a shop listing or a generic category value as a substitute for testing the exact six- or 18-unit lot.

**Preliminary judgment:** MG90S remains a low-cost investigation candidate, not an approved leg actuator. Its published stall rating alone is insufficient to qualify it for loaded walking. A structural pivot should carry link bending and radial loads through a supported shaft/bracket or appropriately selected bearing where analysis requires it. A published legged-robot design uses an opposing flange bearing to reduce radial force on a single-axis servo; that is a design precedent, not a load rating for this robot [10].

## Mass, power, and cost

The manufacturer's stated reference mass gives these calculated actuator-only sums:

| Candidate | Actuator count | MG90S reference mass per actuator | Calculated actuator-only subtotal |
|---|---:|---:|---:|
| A | 12 | 13.4 g | 160.8 g |
| B | 12 | 13.4 g | 160.8 g |
| C | 18 | 13.4 g | 241.2 g |

These subtotals exclude structure, brackets, links, feet, bearings, controller, PWM board, battery, regulators, wires, sensors, fasteners, and payload. The total robot mass is not calculable. C adds six reference servos, or 80.4 g, before any added support structure or wiring.

No MG90S average, movement, or stall current was found on the manufacturer's specification page [1]. Therefore peak current, battery capacity, regulator size, discharge rate, wire gauge, thermal load, and runtime cannot be honestly stated. Size from an exact part's verified limits and measurements across representative gait phases. Budget `I_peak` by a credible concurrent-load case and `I_average` by a measured gait cycle. Select battery capacity from average power/runtime with conversion losses and allowed depth of discharge; verify peak discharge separately.

Keep actuator supply separate from logic power as a design option to evaluate. The ESP32 chip supply range is 2.3–3.6 V, with Espressif recommending 3.3 V and at least 500 mA external supply for its chip-level reference; the exact module/board still governs [4]. The PCA9685 is a 16-channel LED PWM controller with LEDn output-stage ratings of 25 mA sink / 10 mA source at 5 V, not a motor power stage [3]. If adopted, 12 PWM signals fit within its 16 channels; 18 signals require at least 18 output channels, e.g. more than one device. Power servos from a separately sized actuator rail, and design a safe signal reference and protection scheme.

Cost has no defensible numeric range without a region, currency, supplier, fabrication process, dated quotes, and BOM. The actuator-only formulas are `12 p_s` for A/B and `18 p_s` for C, where `p_s` is the verified unit price. C adds six actuator prices plus candidate-specific brackets, cabling, and supply capacity. If a PCA9685 is chosen, C also requires more PWM channels than one 16-channel device. The companion [`mass and power budget`](../../docs/mechanical-design/mass-and-power-budget.md) lists all TBD categories.

## Stability and tripod gait

For flat rigid ground with point contacts and vertical normals, the projected center of mass must lie within the convex hull of the active support feet for static equilibrium. Define signed static margin as the minimum perpendicular distance to the support-polygon boundary, positive inside and negative outside. A two-phase tripod gait must be checked in both support triangles, at every relevant body pose and payload condition. Published hexapod work identifies tripod states whose projected center of gravity lies outside the triangle, demonstrating that alternating three-leg support is not automatically stable [7].

The support polygon is only a screening condition. Static equilibrium also requires contact forces that balance the full wrench without violating friction, and feasible joint torques; dynamic stability additionally depends on velocity, acceleration, angular momentum, contact transitions, compliance, and disturbances [8] [9]. Under a reduced flat-ground quasi-static model, horizontal body acceleration shifts the effective load point approximately by `x_eff=x_G-h a_x/g`, `y_eff=y_G-h a_y/g`, with signs following the coordinate convention. Keeping this point inside a positive support margin is still not a complete dynamic proof.

No numerical static margin or force distribution is reported because foot coordinates, body center of gravity, friction, gait phase, and mass distribution are unknown. Candidate C permits more foothold adjustment; it does not guarantee stability. Candidate B may support a tripod gait for compatible planes and longitudinal trajectories. Candidate A's reach coupling can make a geometrically favorable support triangle unreachable. See the [`preliminary stability analysis`](../../docs/mechanical-design/stability-preliminary-analysis.md).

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

## CAD and model specification

The FreeCAD model should use named, editable parameters for chassis dimensions; six attachment locations/azimuths; segment lengths and envelopes; joint limits; ground clearance; and candidate configuration A/B/C. Use separate assemblies or configuration variants, explicit body/hip/link coordinate frames, simplified but verified actuator envelopes, joint limits, and swept-volume collision checks. A FreeCAD document can retain editable feature definitions and parameters [11].

No `.FCStd` file is created in this contribution. The actual dimensions, intended Candidate A linkage, and actuator envelope are not confirmed; a model with invented dimensions would look more certain than the evidence supports. The supplied SVG is a labelled kinematic schematic, not a parametric model or validated CAD. Once inputs are approved, create editable `.FCStd` assemblies, drawings, and BOM and check collisions over complete stance and swing paths.

## Recommendation and open risks

1. **Most promising for the full stated motion envelope:** C, because it provides independently controllable yaw, radial reach, and foot height. Select only if the project's need for lateral motion, turns, and workspace justifies the added six actuators, mass, wiring, power, and maintenance burden.
2. **Lowest complexity:** B, because it has 12 actuators and a planar two-link leg. It is a credible candidate if requirements prioritize slow forward/backward locomotion on flat ground and accept limited lateral stepping.
3. **Largest spatial mobility:** C under the assumed serial yaw-pitch-pitch model.
4. **Main limitation of A:** pitch couples foot height and radial distance, constraining level-ground stance placement. The actual passive-link mechanism is not yet specified.
5. **Main limitation of B:** fixed-plane motion prevents independent out-of-plane foothold commands; turning and lateral translation depend on plane orientation and gait sequencing.
6. **Main risks of C:** servo mass and peak current, output support loads, increased fabrication and maintenance, workspace singularities, collisions, and cost.
7. **Actuator recommendation:** do not approve MG90S from stall torque alone. Its published voltage data needs clarification, and continuous torque/current/thermal and shaft-load ratings are missing.
8. **Human decisions needed:** locomotion directions and terrain; acceptable speed and stride; target payload and location; body size/height limits; budget/currency and manufacturing process; acceptable battery/runtime; whether the extra freedom of C is worth its hardware cost; and confirmation of the intended A linkage.

This is a preliminary recommendation for review, not an approved design. Phase 1 remains **in progress**. No physical measurements, prototype tests, CAD model, simulation, or implementation results are claimed. No Phase 2 work is included.

## References

[1]: https://towerpro.com.tw/product/mg90s-3/ "TowerPro MG90S product specification"
[2]: https://www.pololu.com/blog/16/electrical-characteristics-of-servos-and-introduction-to-the-servo-control-interface "Pololu electrical characteristics of servos"
[3]: https://www.nxp.com/products/power-drivers/lighting-driver-and-control-ics/led-drivers/16-channel-12-bit-pwm-fm-plus-ic-bus-led-driver:PCA9685 "NXP PCA9685 product page and datasheet"
[4]: https://documentation.espressif.com/esp32_datasheet_en.html "Espressif ESP32 series datasheet"
[5]: https://ed.iitm.ac.in/~sandipan/ed6007_2021_intro_to_IK_of_serial_manipulators.pdf "Bandyopadhyay, Introduction to inverse kinematics of serial manipulators"
[6]: https://www.nature.com/articles/s41598-026-56856-0 "SPINDER open-source 18-DoF hexapod and analytic inverse kinematics"
[7]: https://www.mdpi.com/2076-3417/10/8/2959 "Liu et al., Fault-tolerant tripod gait planning and verification of a hexapod robot"
[8]: https://lall.stanford.edu/papers/bretl_eqmcut_ieee_tro_projection_2008_08_01_01/pubdata/entry.pdf "Bretl and Lall, Testing static equilibrium for legged robots"
[9]: https://www.mdpi.com/2218-6581/10/3/100 "Coelho et al., Trends in the control of hexapod robots"
[10]: https://www.mdpi.com/2076-3417/11/22/10705 "Shi et al., Structural Design, Simulation and Experiment of Quadruped Robot"
[11]: https://wiki.freecad.org/FreeCAD_Scripting_Basics "FreeCAD scripting and editable feature documentation"
[12]: https://modernrobotics.northwestern.edu/nu-gm-book-resource/11-5-force-control/ "Modern Robotics, Jacobian-transpose force control"
