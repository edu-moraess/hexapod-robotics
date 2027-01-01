# System Requirements and Phase 1 Inputs

## Status and classification

This baseline separates project-confirmed facts from analysis assumptions, derived estimates, and missing inputs. A value marked **Unknown** is not an approved design value. Assumptions may be used for derivation but must be configurable and replaced or approved at the Phase 1 gate.

| Class | Current entry | Evidence / treatment |
|---|---|---|
| Confirmed | The project is a six-legged walking robot; the repository is in Phase 1. | Project brief and repository status. |
| Confirmed | Candidates are A: 12 servos Yaw + Pitch; B: 12 Pitch + Pitch; C: 18 Yaw + Pitch + Pitch. | Project brief; no candidate selected. |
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

## System requirements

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
