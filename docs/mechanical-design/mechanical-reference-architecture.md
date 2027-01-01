# Mechanical Reference Architecture — 18-DOF Hexapod

## Status and decision boundary

**Status: working reference architecture adopted for the next Phase 1 design iteration. Not a frozen design and not authorization to fabricate.**

The project owner has directed the design toward the most capable practical platform rather than minimizing actuator count. Candidate C is therefore the primary development baseline: six legs with three independently actuated revolute joints per leg (yaw-pitch-pitch), for 18 actuated degrees of freedom.

Candidates A and B remain documented alternatives for comparison and risk review. The 18-DOF baseline must still pass geometry, structural, actuator, power, collision, stability, fabrication, and cost gates. If analysis shows that a joint, linkage, transmission, or actuator technology should change, the baseline shall be revised before architecture freeze.

No dimensions, actuator model, material, battery, gait, payload rating, terrain rating, or performance figure is approved by this document.

## 1. Intended system capability

The target is a low-speed terrestrial hexapod for uneven ground, including different support-foot elevations, rocks/low obstacles, ramps, and cross-slopes. The mechanical and control system should support:

- forward and backward locomotion;
- coordinated lateral and diagonal body translation;
- controlled heading changes, including tight turns where contact geometry permits;
- independent three-dimensional foothold repositioning within each leg's reachable workspace;
- body height, roll, pitch, and yaw adjustment within a feasible support configuration;
- future integration of camera/depth sensing, IMU, and foot-contact or force sensing.

This is a capability target, not a statement that arbitrary six-axis body poses or every terrain shape will be feasible. Whole-body contact, friction, torque, collision, and stability constraints govern the usable envelope. Wall and ceiling climbing are outside the initial mission.

Quantitative speed, payload, obstacle dimensions, gap width, slope, friction, endurance, and environmental limits remain TBD. Previously proposed obstacle-height ratios are screening points only and are not guaranteed capabilities.

## 2. Per-leg mechanism definition

Each leg uses a serial 3R chain:

```
Body/chassis
  └─ J1: vertical revolute yaw (q0)
       └─ fixed coxa/offset (c)
            └─ J2: revolute hip pitch (q1)
                 └─ femur link (Lf)
                      └─ J3: revolute knee pitch (q2)
                           └─ tibia link (Lt)
                                └─ foot/contact element
```

### Joint-axis requirements

- **J1 yaw:** axis parallel to the body-frame vertical +Z axis in the nominal assembly. Its commanded rotation changes the azimuth of the leg's pitch plane.
- **J2 hip pitch:** axis perpendicular to the leg's nominal radial-vertical plane. After J1 yaw, this axis is tangential to the yaw circle.
- **J3 knee pitch:** axis parallel to J2 in the nominal planar chain. It changes the included angle between femur and tibia.
- J2 and J3 shall be revolute joints with explicitly defined positive directions, zero references, mechanical stops, and measurable calibration references.
- The nominal chain has no passive degree of freedom. Any compliance, spring, series elasticity, or passive ankle/foot joint would be a separately justified design change and must be represented in the model.

The actuator's output shaft shall not automatically be treated as a structural bearing. Joint radial/axial loads, overhung moments, backlash, and alignment shall be carried by an appropriately supported mechanical load path (e.g. bearings or a supported shaft arrangement) unless the selected actuator manufacturer explicitly rates the output for those loads.

### Per-leg geometric parameters

| Symbol | Definition | Status |
|---|---|---|
| `b_i=(x_i,y_i,z_i)` | J1 yaw-axis location in body frame | TBD; six locations |
| `alpha_i` | Neutral radial azimuth of leg i in body frame | TBD; six orientations |
| `c_i` | Fixed radial offset from J1 axis to J2 axis | TBD |
| `L_f,i` | Distance from J2 axis to J3 axis | TBD |
| `L_t,i` | Distance from J3 axis to nominal foot reference point | TBD |
| `q0_i` | J1 yaw angle | Limits and zero TBD |
| `q1_i` | J2 hip pitch angle | Limits and zero TBD |
| `q2_i` | J3 knee pitch angle | Limits and zero TBD |
| `r_foot,i` | Foot/contact geometry and effective contact offset | TBD |
| `E_i` | Actuator, bracket, bearing, fastener, and cable envelope | Supplier/CAD data TBD |

Left/right legs may be mirrored, but mirroring shall be implemented through explicit transforms and sign conventions rather than informal sign changes. Manufacturing tolerances and calibration offsets shall be represented separately from nominal geometry.

## 3. Coordinate frames and kinematic convention

Use body frame `{B}`: +X forward, +Y left, +Z upward. Use SI units and radians internally.

For each leg i, define a local yaw frame `{H_i}` at `b_i`. Its nominal radial +x direction is set by `alpha_i`; local +z is parallel to body +Z. The yaw rotation is about local +z. After yaw, define the pitch plane with local radial +x and vertical +z. Positive pitch is defined to lower a link extending radially outward.

For the nominal point-foot model, ignoring foot geometry offset:

```
a_i = alpha_i + q0_i
rho_i = c_i + L_f,i cos(q1_i) + L_t,i cos(q1_i + q2_i)
x_i^B = b_x,i + rho_i cos(a_i)
y_i^B = b_y,i + rho_i sin(a_i)
z_i^B = b_z,i - L_f,i sin(q1_i) - L_t,i sin(q1_i + q2_i)
```

The corresponding body-frame foot point is `p_i^B = [x_i^B, y_i^B, z_i^B]^T`. A world-frame target must be transformed using the body pose:

```
p_i^W = p_BW + R_BW p_i^B
```

The full implementation shall include foot/contact offsets, actual joint origins, link frames, and the actuator/bracket geometry. The equations above are a nominal chain definition, not a substitute for the final CAD-derived transform chain. Derive the Jacobian from the final transforms and verify it numerically with finite differences.

## 4. Six-leg body layout

The chassis shall carry six yaw modules in a symmetric left/right arrangement unless packaging or load analysis demonstrates a better layout. Use named stations:

- front-left (FL), middle-left (ML), rear-left (RL);
- front-right (FR), middle-right (MR), rear-right (RR).

For an initial symmetric parameterization, use longitudinal station coordinates `+a, 0, -a` and lateral offsets `+b, -b`; `a`, `b`, body dimensions, and yaw-axis azimuths remain parameters. This is a coordinate template, not an approved dimension set or a requirement that all six legs be identical.

The design must explicitly resolve:
- yaw-module spacing and clearance between adjacent actuators;
- front/rear leg sweep and body interference;
- left/right mirrored joint limits and cable routing;
- center-of-mass location relative to all candidate support polygons;
- mounting access, fastener access, and replaceability of each leg module.

## 5. Whole-body motion and gait implications

The 18-DOF chain is intended to make each foot position independently commandable in 3D within its reachable set. This supports, but does not by itself guarantee:

- body translation in X/Y/Z;
- body rotation in roll/pitch/yaw;
- turning and lateral locomotion;
- foothold selection around local obstacles;
- posture adaptation to non-coplanar support points.

A requested body pose is feasible only if all required stance feet remain reachable, swing trajectories avoid collision, contact forces satisfy unilateral and friction constraints, and joint effort/speed remain within approved limits.

Tripod gait shall be one candidate, not the assumed universal solution. Compare tripod, wave/ripple, and adaptive contact sequencing for flat and uneven terrain. On uneven terrain, do not switch a foot into the support set until contact is detected or otherwise robustly estimated. Loss of contact and unreachable footholds require explicit recovery behavior.

## 6. Actuation and structural load path

The design baseline is 18 actuated joints; actuator technology and model remain unselected.

Evaluate at least:
- PWM hobby servos with independently supported joint shafts;
- smart serial-bus actuators with position feedback and current/temperature telemetry;
- alternative geared actuators only if their mass, size, speed, torque, control interface, and supply requirements suit the leg geometry.

Do not approve MG90S or any other actuator from stall torque alone. For each joint, calculate static holding, peak transient, dynamic, and continuous duty requirements from link mass/CoM, body mass/CoM, payload, acceleration, foot reaction forces, and terrain contact. Compare those demands against traceable continuous/peak/thermal ratings and bench measurements for the exact purchased units.

The mechanical design shall include:
- bearings/supports appropriate to joint radial and axial loads;
- a defined torque path from actuator output to link;
- fastener retention and anti-loosening strategy;
- backlash and compliance budget;
- hard-stop and cable-travel strategy;
- replaceable actuator/link modules where practical;
- protection against foot impacts and gear-train overload.

## 7. Electrical and control implications

Eighteen actuators make power distribution a first-order design problem.

- Separate logic and actuator power rails; define grounding/reference topology deliberately.
- Size the actuator supply from measured or traceable peak and gait-average current, including credible simultaneous transients.
- Provide branch-level distribution, overcurrent protection, emergency disable, voltage monitoring, and current measurement.
- Do not route servo load current through a PCA9685 logic board or microcontroller board.
- A single PCA9685 provides 16 PWM channels and is therefore insufficient for 18 independent actuator commands. Multiple controllers or another actuator interface would be required; synchronization, update rate, fault detection, and wiring must be assessed.
- If smart bus actuators are selected, evaluate bus topology, termination, bandwidth, addressing, feedback rate, and failure isolation.
- The ESP32 remains a controller candidate, not a finalized electrical architecture. The control design shall include watchdog behavior and a safe response to communication or power faults.

No battery chemistry, voltage, regulator, current rating, wiring gauge, connector, or driver is selected at this stage.

The dimensionless parameterization and geometry-screening protocol are defined in [Candidate C — Parametric Geometry Design Space](geometry-design-space.md). The initial single-leg analytical tool is documented in [tools/geometry](../../tools/geometry/README.md).\n\n## 8. CAD and analysis deliverables

The next mechanical design package shall include:

1. Parametric six-leg layout with named FL/ML/RL/FR/MR/RR attachment frames.
2. Fully articulated 3R leg module with actual joint origins, axes, link lengths, and actuator envelopes.
3. Separate configurations for joint-limit extremes and collision-critical poses.
4. Assembly-level swept-volume and minimum-clearance checks for stance, swing, body translation, and body yaw.
5. Mass properties and center-of-mass calculation for chassis, links, actuators, battery, electronics, and declared payload.
6. Per-joint static/dynamic torque and speed analysis.
7. Support-force feasibility for representative contact sets and uneven terrain.
8. Power budget and actuator-interface comparison.
9. Manufacturing/tolerance review and preliminary BOM.

A FreeCAD file is not considered validated merely because it opens or renders. Geometry constraints, joint motion, collision checks, mass properties, and source dimensions must be inspectable and reproducible. The MJCF model shall be derived from the reviewed mechanical geometry, not invented separately.

## 9. Decision gates

**Gate A — mechanism definition:** all joint axes, origins, link endpoints, offsets, frames, signs, and foot references are unambiguous.

**Gate B — geometry feasibility:** the six-leg assembly has adequate reachable workspace and collision-free trajectories for the approved mission envelope.

**Gate C — load and actuation feasibility:** all joints have traceable effort/speed/thermal margins, with structural supports and power distribution sized accordingly.

**Gate D — packaging and fabrication:** mass properties, tolerances, assembly, maintenance, cost, and component availability are reviewed.

**Gate E — owner approval:** the project owner explicitly approves the architecture and Phase 1 evidence package. Only then may the mechanical architecture be frozen and Phase 2 implementation begin.

## 10. Current unresolved inputs

- Numeric mission envelope: speed, stride, foot lift, obstacle dimensions, gaps, slopes, friction, endurance.
- Payload mass, location, and whether first prototype includes camera/depth sensor.
- Chassis dimensions, body height, six attachment coordinates, and yaw azimuths.
- Coxa offset, femur/tibia lengths, foot geometry, joint limits, and actuator envelopes.
- Material, fabrication process, tolerances, bearing arrangement, and structural safety factors.
- Exact actuator family, continuous/peak torque, speed, feedback, current, thermal ratings, and cost.
- Battery, distribution, protection, controller interface, and wiring.
- Gait and contact-estimation strategy.

**Phase 1 remains in progress.** This document establishes a working 18-DOF reference mechanism, not a completed CAD design, verified simulation, tested prototype, approved BOM, or frozen architecture.
