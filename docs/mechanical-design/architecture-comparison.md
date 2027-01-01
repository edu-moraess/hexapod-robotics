# Architecture Comparison

## Scope and model assumptions

This comparison uses the definitions and assumptions in the [geometry analysis](geometry-analysis.md). A is only hypothesized as vertical yaw, fixed coxa offset, one pitch joint, and one rigid distal link; its intended post-pitch linkage and joint-axis arrangement remain unknown. B is a fixed-plane two-link pitch-pitch chain; C is yaw plus two pitch links. Chassis dimensions, segment lengths, joint limits, payload, floor friction, gait, and component models are unknown. The qualitative entries below follow from these assumed kinematic structures; they are not measured prototype performance.

## Capability comparison

| Criterion | A — Yaw + Pitch, 12 servos | B — Pitch + Pitch, 12 servos | C — Yaw + Pitch + Pitch, 18 servos |
|---|---|---|---|
| Actuated DOF per leg | 2 | 2 | 3 |
| Foot-position set per leg | Two-dimensional surface of revolution; radial reach and height coupled | Two-dimensional reachable region in one fixed vertical plane | Three-dimensional volume obtained by sweeping a planar 2R workspace about yaw axis, subject to joint limits and offsets |
| Forward/backward locomotion | Constrained by fixed-radius/height coupling during level-ground stance | Natural candidate when all leg planes support the selected longitudinal stride | Feasible when the commanded stance/swing path stays inside the 3D workspace |
| Lateral translation | Yaw changes azimuth, but stance radius/height coupling limits coordinated footholds | Not independently available out of each fixed plane; fixed planes must be designed around the target motion | Direct foot repositioning laterally is available within reach and collision limits |
| Body rotation | Coordinated yaw is possible in principle; stance geometry and coupled reach constrain it | Depends strongly on fixed plane orientation and foothold geometry | Most freedom to place stance feet for a yawing body, subject to workspace and force feasibility |
| Foot lift | Coupled to radial reach through the single pitch joint | Available through two pitch joints in plane | Available through two pitch joints independently of yaw |
| Workspace boundary | Parametric curve swept by yaw; no 3D volume for a rigid one-link distal model | Annulus clipped by joint limits and collisions | Revolved annulus clipped by coxa offset, yaw/pitch limits, and collisions |
| Singular/ill-conditioned cases | Yaw loses positional effect at zero horizontal radius; precise limits depend on offsets | Two-link full extension/fold, `sin(q2)=0` | Pitch-chain extension/fold and yaw-axis degeneracy near zero radius |
| Mechanical complexity | Fewer joints than C, but yaw bearing and leg orientation remain important | Lowest actuator/joint count; relatively straightforward planar linkage | Highest part, joint, wiring, support, and assembly count among the candidates |
| Load/torque | Not calculable without masses, geometry, foot forces, and joint axes | Not calculable without masses, geometry, foot forces, and joint axes | Not calculable; more joints do not reduce foot-force or gravity requirements automatically |
| Actuator-only mass using official MG90S reference | 160.8 g for 12 × 13.4 g | 160.8 g for 12 × 13.4 g | 241.2 g for 18 × 13.4 g; 80.4 g more than 12 units |
| Electrical/cost delta | `12 × unit actuator cost/current profile` | `12 × unit actuator cost/current profile` | `18 × unit actuator cost/current profile`; six additional units. If PCA9685 is selected, 18 channels require more than one 16-channel device |
| Fabrication and maintenance | Medium; yaw axis alignment and support loads require care | Lowest expected joint count; linkage access and plane collisions still need checking | Highest expected joint/actuator count; more harnesses, interfaces, parts, and failure points |
| Expansion | Limited by two-dimensional foot locus unless mechanism changes | Limited by fixed-plane kinematics | Supports more foothold directions and future whole-body coordination, but needs more hardware and validation |

TowerPro's product page claims 13.4 g and prints stall-torque units as `kg/cm`; any kgf·cm conversion is conditional on supplier confirmation. The mass subtotals are reference calculations, not a verified procurement-lot BOM, and the page does not specify continuous torque or current [1]. NXP identifies PCA9685 as a 16-channel LED controller; its LED output-stage ratings are not servo power ratings [3].

## Conditional recommendation

For a product requirement that truly includes independent forward, backward, lateral, lift, and yaw foot placement, **C is the most promising kinematic candidate** because it adds the third coordinate of foot placement. This does not prove adequate loads, stability, speed, or hardware viability. Its added six servos increase actuator count by 50% relative to either 12-servo option, and the extra actuator mass and electrical budget are material.

For a low-speed, flat-ground, primarily fore/aft demonstrator, **B is the strongest simplicity candidate**. It can vary horizontal stride and vertical swing in its fixed plane, but cannot command out-of-plane foot motion. The leg planes and support phases must be co-designed for each requested translation and turn.

**Under the stated simplified A hypothesis only,** at a fixed body height on level ground, the foot-height condition fixes pitch and thus radial reach; yaw then moves that foothold around an arc rather than independently extending/retracting it. This conditional result is not a finding about the unconfirmed physical architecture. The actual post-pitch geometry is unspecified; no additional joint or mechanism is assumed, and a different confirmed linkage would require a new model.

## Current project decision\n\nBy explicit project-owner direction, **C (18-DOF yaw-pitch-pitch) is now the working reference architecture for the next Phase 1 design iteration** because the target includes multi-directional foothold placement, lateral/diagonal motion, body turns, and uneven-ground adaptation. This is a development baseline, not a final architecture approval. A and B remain alternatives; C must still pass the geometry, whole-body collision, contact-force, actuator, power, structural, fabrication, and cost gates. The owner must explicitly approve architecture freeze after reviewing the evidence. See the [mechanical reference architecture](mechanical-reference-architecture.md). See [the main report](../../reports/phase-1/phase-1-mechanical-engineering-report.md).

## References

[1]: https://towerpro.com.tw/product/mg90s-3/ "TowerPro, MG90S product page (no publication/revision date stated)"
[3]: https://www.nxp.com/products/power-drivers/lighting-driver-and-control-ics/led-drivers/16-channel-12-bit-pwm-fm-plus-ic-bus-led-driver:PCA9685 "NXP, 16-Channel, 12-bit PWM Fm+ I²C-Bus LED Driver; datasheet Rev. 4.0, 16 April 2015"
