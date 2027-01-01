# System Requirements and Phase 1 Inputs

## Status and classification

This baseline separates project-confirmed facts from analysis assumptions, derived estimates, and missing inputs. A value marked **Unknown** is not an approved design value. Assumptions may be used for derivation but must be configurable and replaced or approved at the Phase 1 gate.

| Class | Current entry | Evidence / treatment |
|---|---|---|
| Confirmed | The project is a six-legged walking robot; the repository is in Phase 1. | Project brief and repository status. |
| Confirmed | The comparison set is A: 12 actuators Yaw + Pitch; B: 12 Pitch + Pitch; C: 18 Yaw + Pitch + Pitch. | Project brief; see architecture comparison. |\n| Working baseline | Candidate C is the 18-DOF reference architecture for the next design iteration: six yaw-pitch-pitch legs. | Explicit project-owner direction; not a frozen architecture, final actuator selection, or fabrication approval. See [mechanical reference architecture](../mechanical-design/mechanical-reference-architecture.md). |
| Confirmed | The analysis must consider locomotion, geometry, stability, payload, torque, mass, power, cost, fabrication, maintenance, and expansion. | Phase 1 task definition. |
| Confirmed | Main planned controller is ESP32; PCA9685 remains optional. | Project brief; not an approved circuit. |
| Hypothesis | Candidate A is modeled as a vertical coxa yaw followed by one pitch joint and one rigid distal link. | Needed to derive a definite chain; link arrangement must be checked against the intended mechanical concept. |
| Hypothesis | Candidate B is modeled as two revolute pitch joints in one fixed vertical plane per leg. | A fixed plane is the defining restriction; each leg's plane azimuth remains a design parameter. |
| Hypothesis | Candidate C is modeled as a vertical yaw axis followed by a two-link planar pitch chain. | Standard 3R yaw-pitch-pitch serial leg model; actual joint axes and offsets require CAD confirmation. |
| Estimated | Official TowerPro reference mass implies actuator-only subtotals of 160.8 g for 12 units and 241.2 g for 18 units. | Derived from 13.4 g per stated original MG90S; not a selected servo or total robot mass. See the Phase 1 report. |
| Unknown | Chassis length, width, body height, attachment points, link lengths, clearance, materials, tolerances, and joint limits. | Keep as parameters; resolve through use cases, packaging, workspace, collision, strength, and fabrication analysis. |
| Unknown | Structural mass, servo mass for the actual procurement lot, bracket/joint mass, controller/driver mass, battery, cabling, sensors, fasteners, and payload. | No approved BOM or measured components. |
| Unknown | Desired walking speed, foot lift, stride, terrain, slope, duty factor, gait phase, accelerations, allowable slip, and operating duration. | These set trajectories, dynamics, stability, and power. |
| Unknown | MG90S current, continuous torque, thermal behavior, service life under walking load, exact variant, and output-shaft radial/axial load rating. | Obtain traceable datasheets and characterize actual units before actuator approval. |
| Unknown | Battery chemistry/capacity, motor rail voltage, regulator ratings, peak/average current, discharge rate, protection, thermal limits, and power-distribution layout. | Calculate only after actuator and duty-cycle inputs are set. |
| Unknown | Fabrication process, suppliers, local prices/currency, maintenance interval, and target cost. | Cost comparison remains a bill-of-materials formula, not a fabricated quote. |

## Working architecture decision\n\nThe current working baseline is Candidate C: six legs with three actuated revolute joints per leg (yaw, hip pitch, knee pitch), 18 actuated DOF total. Candidates A and B remain alternatives for comparison. The baseline may be revised if geometry, load, collision, stability, actuator, power, or fabrication analysis identifies a superior configuration. Architecture freeze requires the Phase 1 evidence gate and explicit project-owner approval.\n\n## System requirements

| ID | Requirement | Verification |
|---|---|---|
| SYS-F-001 | The design shall use six independently commanded legs, subject to the approved actuator architecture. | Interface and design review; later integration tests. |
| SYS-F-002 | Each leg shall have an explicitly defined local frame, joint-axis directions, sign conventions, and units. | Kinematic specification review. |
| SYS-F-003 | Motion requests shall be validated against the reachable workspace and joint limits. | Automated boundary and unreachable-target tests in Phase 2. |
| SYS-F-004 | The selected architecture shall meet the approved locomotion directions and foothold requirements. | Requirements-to-workspace and gait feasibility review. |
| SYS-Q-001 | Mathematical/control logic shall be separable from hardware drivers. | Architecture and code review. |
| SYS-Q-002 | No design parameter shall be frozen without a documented basis, uncertainty, and approval. | Requirements and decision-record review. |
| SYS-Q-003 | Contact forces and actuator loads shall be analyzed over the intended support configurations, not by dividing total weight by six. | Statics/dynamics calculations with traceable assumptions. |
| SYS-Q-004 | Actuator sizing shall distinguish stall, peak, continuous, thermal, and service-life limits. | Datasheet and test review. |
| SYS-Q-005 | Power rails and protection shall be sized for measured or manufacturer-supported current, including credible concurrent transients. | Power budget and controlled bench measurement. |
| SYS-Q-006 | CAD, calculations, simulation, and physical results shall be identified by type, revision, assumptions, and verification status. | Evidence review. |
| SYS-Q-007 | Credentials, tokens, and secrets shall never be committed. | Change review. |

## Configurable parameter set

Maintain the following as editable inputs: chassis length and width; body height; coxa/femur/tibia lengths and offsets; foot radius/geometry; ground clearance; attachment coordinates and azimuths; joint limits and travel; structural and actuator masses; battery mass; payload and payload location; desired speed, acceleration, stride, and foot-lift height; terrain and friction; and electrical operating voltage/current. Each approved value shall include units, source or derivation, tolerance/uncertainty, and a change history.

See [the geometry analysis](../mechanical-design/geometry-analysis.md), [torque analysis](../mechanical-design/torque-analysis.md), [mass and power budget](../mechanical-design/mass-and-power-budget.md), and [the main Phase 1 report](../../reports/phase-1/phase-1-mechanical-engineering-report.md).


## Initial uneven-terrain mission requirements

The initial mission includes walking over uneven ground, including different foot-contact elevations, isolated low obstacles/rocks, ramps, and cross-slopes. Quantitative limits remain TBD and shall be approved before architecture freeze. Vertical wall/ceiling climbing is outside the initial scope. See the [irregular-terrain requirements and verification matrix](../mechanical-design/irregular-terrain-requirements.md).

| ID | Requirement | Verification |
|---|---|---|
| SYS-F-005 | The selected design shall support foot contacts at different elevations within the approved initial terrain envelope. | Reachability, collision, support, and load analysis; later simulation and physical validation. |
| SYS-F-006 | The locomotion system shall be capable of adjusting footholds and body posture for terrain variations within the approved envelope. | Whole-body kinematic and contact-feasibility review after architecture selection. |
| SYS-F-007 | The system shall identify stance, swing, touchdown, and loss-of-contact states before treating a foot as a reliable support contact. | Sensor/estimation trade study and later contact-state tests. |
| SYS-F-008 | A planned foothold outside the reachable workspace or joint limits shall be rejected explicitly; invalid targets shall not be silently clamped. | Automated unreachable-target and joint-limit tests in Phase 2. |
| SYS-F-009 | Gait suitability shall be evaluated by terrain class and support transition; tripod gait shall not be assumed suitable for all uneven terrain. | Comparative gait analysis and terrain-matrix simulation. |
| SYS-F-010 | The sensing architecture shall evaluate both terrain-perception and proprioceptive/contact-feedback options before selecting sensors. | Sensor trade study; no camera or sensor model is selected by this requirement. |

No maximum step height, rock size, gap width, ramp angle, cross-slope, speed, or payload is specified by these requirements. Those values remain open mission inputs, not implied capabilities.
