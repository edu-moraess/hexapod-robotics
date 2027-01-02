# Phase 1 — Mechanical Engineering and Kinematic Architecture

## Purpose and status

**Status: In progress — not approved complete.** By project-owner direction, Candidate C (18 actuated DOF; yaw-pitch-pitch per leg) is the working reference architecture for the next design iteration. This is not an architecture freeze or fabrication approval. Candidates A and B remain documented alternatives. The quantitative terrain envelope, chassis geometry, payload, gait, materials, and component lot remain unspecified.

## Mechanical architecture, geometry and structural definition

- [HR-MEC-002 — Mechanical Architecture and Design Decomposition](HR-MEC-002-mechanical-architecture-and-design-decomposition.md) — proposed assembly hierarchy, six-leg module breakdown, mechanical interfaces, load-path responsibilities, CAD decomposition, and source-geometry reconciliation requirements.
- [HR-MEC-003 — Geometry, Joint and Datum Definition Register](HR-MEC-003-geometry-joint-and-datum-definition-register.md) — controlled parameter catalogue and source-evidence workflow for body datums, six leg stations, joints, links, feet, actuator envelopes, and the unresolved distal junction. All dimensional values remain UNKNOWN; no geometry was extracted or released.
- [HR-MEC-004 — Material Selection and Preliminary Structural Sizing Basis](HR-MEC-004-material-selection-and-structural-sizing-basis.md) — material/process qualification, component failure modes, strength/stiffness/fatigue/buckling checks, joint and fastener verification, FEA quality controls, proposed requirements and release gates. No materials or structural margins are approved.

## Actuation and transmission architecture

- [HR-ACT-001 — Actuation and Transmission Architecture](HR-ACT-001-actuation-and-transmission-architecture.md) — joint-level actuation functions, neutral technology trade space, torque-speed-duty requirements, transmission mapping, structural support, control/safety interfaces, 14 proposed actuator requirements and selection/qualification workflow. No actuator, gearbox, bus or electrical rating is selected.

## Working reference architecture

- [Mechanical reference architecture — 18 DOF](mechanical-reference-architecture.md) — joint-axis chain, frame conventions, six-leg layout template, motion objectives, actuation/power implications, and Phase 1 gates.

## Geometry design space and analytical tooling

- [Candidate C parametric geometry design space](geometry-design-space.md) — normalized design variables, screening metrics, multi-objective comparison, and geometry-freeze gate.\n- [Single-leg workspace screening tool](../../tools/geometry/README.md) — parameterized FK/IK and workspace sampling; synthetic test values only.

## Candidate topologies

| Candidate | Definition used in the preliminary model | Main question |
|---|---|---|
| A | **Hypothesis only:** 12 actuators, vertical yaw at each coxa, fixed offset, one pitch axis, and one rigid distal link. The neutral leg azimuth is configurable; the actual post-pitch linkage and joint-axis arrangement remain unknown. | Under this simplified model, can the constrained-radius/height-coupled foot path support the required gait at constant body height? |
| B | 12 actuators: two pitch joints forming a planar 2R chain in a fixed vertical plane for each leg. | Is fore/aft walking enough, and can fixed planes support the required lateral and turning motions without unacceptable slip? |
| C | 18 actuators: coxa yaw plus femur and tibia pitch joints, modeled as a yaw joint followed by planar 2R. | Does the extra positioning capability justify added mass, power, cost, wiring, and mechanical complexity? |

These definitions are explicit kinematic assumptions, not verified CAD layouts. Candidate A especially requires confirmation of what links and offsets are present after the single pitch joint. See the [geometry analysis](geometry-analysis.md).

## Preliminary finding

Under these assumptions, C has the broadest single-foot positional workspace. B is the simpler candidate for predominantly longitudinal motion on a flat floor. Only under the simplified A hypothesis does one pitch output couple radial reach to foot height and constrain stance foot placement with a level body on level ground. The actual A linkage remains unconfirmed. These findings support the owner's selection of C as the working reference for detailed design. They do not approve or freeze the final architecture.

## Analysis documents

- [Architecture comparison](architecture-comparison.md) — common criteria, capability matrix, and conditional recommendation.
- [Phase 1 geometry validation plan](phase-1-geometry-validation-plan.md) — common comparative protocol for workspace, six-leg feasibility, collision, contact forces, loads, and packaging.
- [Geometry analysis](geometry-analysis.md) — frames, forward maps, workspaces, singularities, and collision-analysis plan.
- [Torque analysis](torque-analysis.md) — load cases, statics, dynamics, and actuator-sizing method.
- [Mass and power budget](mass-and-power-budget.md) — sourced actuator-only subtotal and unknown BOM/electrical terms.
- [Preliminary stability analysis](stability-preliminary-analysis.md) — support polygons, tripod gait constraints, and force distribution.
- [Irregular-terrain requirements](irregular-terrain-requirements.md) — proposed mission scope, gait policy, qualitative terrain test matrix, and staged implementation dependencies.
- [Requirements traceability and verification matrix](requirements-traceability-matrix.md) — links mission requirements to mechanical inputs, evidence and acceptance gates; all unresolved limits remain explicit.
- [Mechanical load-case input register](load-case-input-register.md) — defines the evidence required before contact-force, torque, structural or actuator calculations can be accepted.
- [Three-contact vertical static equilibrium](three-contact-static-equilibrium.md) — a restricted analytical solver for a three-point horizontal support case, with explicit assumptions and exclusions.
- [Multi-contact vertical static equilibrium](multi-contact-vertical-equilibrium.md) — evaluates three to six contacts using a declared minimum-norm load-sharing rule, without treating it as a physical compliance model.
- [Three-dimensional frictional contact static equilibrium](three-dimensional-frictional-contact-equilibrium.md) — 3D point-contact solver candidate with unilateral reactions and an eight-facet friction approximation; synthetic regression tests authored, Colab validation pending.
- [Main report](../../reports/phase-1/phase-1-mechanical-engineering-report.md) — integrated findings, sources, assumptions, and outstanding measurements.

## Configurable inputs

Chassis length and width; body height; leg attachment coordinates/azimuths; coxa, femur, and tibia lengths; ground clearance; joint limits; materials; structural mass; actuator mass/torque/speed/current; payload; gait speed and foot-lift height; terrain obstacle and slope limits; ground friction; contact/sensing strategy; battery; and power architecture remain configurable. The initial scope is uneven-ground walking, not vertical wall or ceiling climbing. The official MG90S reference page itself leaves current and continuous torque unstated and presents voltage points that need supplier clarification [1].

## Evidence expected for the Phase 1 gate

The gate requires reviewed requirements; a fair comparison of all three candidates; geometry and interference checks across the intended trajectories; force and actuator calculations over defined support scenarios; an approved BOM and cost basis; verified component specifications and measurements; uncertainty/sensitivity documentation; and a decision record signed by the project owner/reviewer. Plans, symbolic equations, and this preliminary comparison are not evidence that the full gate has passed.

## References

[1]: https://towerpro.com.tw/product/mg90s-3/ "TowerPro, MG90S product page (no publication/revision date stated)"
