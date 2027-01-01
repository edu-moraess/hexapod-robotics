# Architecture Comparison

## Scope and model assumptions

This comparison uses the definitions and assumptions in the [geometry analysis](geometry-analysis.md). A is modeled as yaw plus one pitch joint followed by a rigid distal link; B as a fixed-plane two-link pitch-pitch chain; C as yaw plus two pitch links. Chassis dimensions, segment lengths, joint limits, payload, floor friction, gait, and component models are unknown. The qualitative entries below follow from the kinematic structure; they are not measured prototype performance.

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

Official TowerPro specifications list 13.4 g and stall torque, not continuous torque or current; the mass subtotals are therefore a sourced reference scenario, not an approved BOM [1]. The 16-channel PCA9685 is an LED PWM controller whose output-stage ratings are not servo power ratings [3].

## Conditional recommendation

For a product requirement that truly includes independent forward, backward, lateral, lift, and yaw foot placement, **C is the most promising kinematic candidate** because it adds the third coordinate of foot placement. This does not prove adequate loads, stability, speed, or hardware viability. Its added six servos increase actuator count by 50% relative to either 12-servo option, and the extra actuator mass and electrical budget are material.

For a low-speed, flat-ground, primarily fore/aft demonstrator, **B is the strongest simplicity candidate**. It can vary horizontal stride and vertical swing in its fixed plane, but cannot command out-of-plane foot motion. The leg planes and support phases must be co-designed for each requested translation and turn.

**A should not be selected as a general-purpose walking solution under the single-distal-link model without further evidence.** At a fixed body height on level ground, the foot-height condition fixes pitch and thus radial reach; yaw then moves that foothold around an arc rather than independently extending/retracting it. A compliant/slider mechanism, a different joint/link definition, or deliberate body-height variation could change the result, but would be a different model that needs review.

This comparison does not choose or freeze the project's architecture. The project owner must first approve the locomotion envelope, payload, terrain, speed, and acceptable budget, then review CAD and measured actuator data. See [the main report](../../reports/phase-1/phase-1-mechanical-engineering-report.md).

## References

[1]: https://towerpro.com.tw/product/mg90s-3/ "TowerPro MG90S product specification"
[3]: https://www.nxp.com/products/power-drivers/lighting-driver-and-control-ics/led-drivers/16-channel-12-bit-pwm-fm-plus-ic-bus-led-driver:PCA9685 "NXP PCA9685 product page and datasheet"
