# Mechanical Load-Case Input Register

## Status

**Status: intake specification — no load case is approved or numerically evaluated.** This register defines the minimum controlled inputs required before contact-force, joint-torque, structural, or actuator calculations can produce project results. Empty fields are intentionally unresolved. Do not insert nominal values merely to make a calculation executable.

The working reference remains Candidate C (yaw-pitch-pitch, 18 actuated DOF), not a released mechanism. Candidate A/B comparisons remain relevant until the architecture is formally approved.

## 1. Load-case identity and traceability

Every analysis case shall have a unique identifier and immutable revision.

| Field | Required content | Current project state |
|---|---|---|
| Case ID / revision | Stable identifier and revision | TBD |
| Candidate / configuration | A, B, or C; geometry-register revision | C is working reference only; no released geometry |
| Analysis owner / reviewer | Named responsible people | TBD |
| Source revision | Commit, CAD revision and source hashes | Per-case record required |
| Analysis method / tool revision | Equations, solver and code revision | Method documented; case not instantiated |
| Intended claim | Exact quantity and decision the case supports | TBD |
| Acceptance threshold | Predeclared pass/fail criterion with units and rationale | TBD |

## 2. Required model inputs

### 2.1 Geometry and frames

- Body frame origin, axis directions, handedness and gravity vector.
- Six foot contact coordinates for the relevant support state, expressed in a declared common frame.
- All 18 joint origins, signed axes and current joint coordinates for Candidate C.
- Link pivot-to-pivot dimensions, foot contact offsets and component envelopes.
- Body, link, bracket, actuator, battery and payload mass properties; each centre of mass and inertia tensor.
- CAD revision, units, material assignments and geometry hash.

A foot coordinate from a kinematic point model is not automatically a physical contact datum. CAD and analytical frames must be reconciled before combining them.

### 2.2 Mass and external loads

- Total mass and itemized mass breakdown.
- Body centre of mass and uncertainty bounds.
- Payload mass, mounting location, centre of mass and allowed variation.
- Gravity magnitude and direction.
- External disturbances, cable forces, tether loads or tool forces, if present.
- Impact/touchdown assumptions, velocity bounds and compliance model where transient loads are claimed.

Do not infer per-leg normal load by dividing total weight by six. Reactions depend on the active contacts, geometry, centre of mass, friction and load-sharing assumptions.

### 2.3 Contact and terrain

For each active contact:

- Contact point and contact-frame orientation.
- Surface normal and tangent basis.
- Friction coefficient or justified interval, with source and test method.
- Contact state: active, inactive, uncertain, or transitioning.
- Permitted tensile force (normally zero for unilateral foot-ground contact).
- Contact compliance / stiffness and damping if transient contact is modeled.
- Slip and contact-loss acceptance criteria.

On irregular terrain, do not replace the contact normal with world vertical without documenting that simplification.

### 2.4 Motion and actuator inputs

- Full body pose, velocity and acceleration.
- Joint positions, velocities and accelerations.
- Support set and gait phase.
- Start/stop and touchdown transient bounds.
- Transmission ratio, efficiency and friction model.
- Actuator continuous/peak torque versus speed and voltage, current, thermal limits, duty cycle, output-shaft radial/axial limits and revision-specific source.
- Structural bearing/support load limits and allowable deflection.

Stall torque alone is not a continuous operating rating. Missing actuator data blocks actuator margin and power acceptance.

## 3. Minimum load-case catalogue

The following are required analysis categories, not claims that any case has been computed.

| Case ID | Scenario | Required evidence / principal outputs |
|---|---|---|
| LC-001 | Six-contact static stand | Contact-force feasibility, nonnegative normal forces, friction utilization, joint holding efforts |
| LC-002 | First tripod support phase | Three-contact equilibrium, support margin screen, friction and joint efforts |
| LC-003 | Alternate tripod support phase | Same outputs as LC-002; evaluate independently |
| LC-004 | Payload/CoM boundary | Repeat support and torque solution over approved payload and CoM uncertainty |
| LC-005 | Boundary foothold | Reachability, Jacobian conditioning, contact forces and joint efforts at workspace boundary |
| LC-006 | Swing/lift-off | Swing-path clearance and joint speed/acceleration; no stance reaction assigned to a non-contacting foot |
| LC-007 | Touchdown transient | Declared impact/compliance model, peak structural and actuator loads |
| LC-008 | Start/stop acceleration | Inverse dynamics and contact feasibility over declared acceleration bounds |
| LC-009 | Contact loss / missed foothold | Remaining-contact feasibility and defined safe response; only if retained in approved requirements |
| LC-010 | Terrain slope / cross-slope | Contact-normal forces, friction margin, body posture and actuator efforts |

Each case must identify which contacts are active at each instant. A transition cannot be represented by a single support set if contacts are changing during the interval.

## 4. Required calculation sequence

1. Validate input provenance, units, frame definitions and model revision.
2. Confirm geometric consistency of all contact points and joint frames.
3. Establish the active contact set and unilateral contact constraints.
4. Solve whole-body force and moment balance for static cases.
5. For redundant contact sets, declare the load-sharing objective/regularization and constraints; report sensitivity to that choice.
6. Enforce friction constraints using each contact's normal and friction bound.
7. Map contact wrenches to generalized effort with Jacobians in matching frames and explicit action-reaction sign convention.
8. Add gravity, inertial, Coriolis, friction and transient terms only to the extent supported by the chosen model.
9. Compare joint efforts and speeds against verified actuator curves, including continuous/peak and thermal duty limits.
10. Repeat across geometry, mass, CoM, friction and load uncertainties; report worst-case and sensitivity, not only a nominal point.
11. Record residuals, solver status, constraints, margins, warnings and failed cases.
12. Obtain independent review before using results for hardware selection or design release.

For three non-collinear point contacts on level ground with vertical reactions only, equilibrium may determine the three normal forces. For four or more contacts, equilibrium is generally underdetermined; a solver must state its load-sharing rule. On sloped or irregular terrain, use full contact-force vectors and friction constraints rather than vertical-only reactions.

## 5. Required result report

Every computed case shall report:

- Input case ID, revision, source hashes and tool commit.
- Coordinate frames, units, gravity and sign conventions.
- Active contacts and contact assumptions.
- Force and moment equilibrium residuals.
- Per-contact normal/tangential force and friction utilization.
- Per-joint torque, speed and acceleration, with sign and reference frame.
- Continuous, peak and thermal margin against the exact actuator rating.
- Structural load/deflection result and allowable, if structural properties are available.
- Sensitivity / uncertainty interval and limiting assumption.
- Solver status, warnings, exclusions and unresolved items.
- Reviewer, review date and disposition.

A successful numerical solver status is not itself evidence of physical feasibility. If any essential source is missing, report **BLOCKED — INPUTS INCOMPLETE**, not zero load, nominal load, or a pass.

## 6. Current blockers

| Blocker | Why it blocks acceptance |
|---|---|
| No released six-leg geometry or CAD | Contact coordinates, link moment arms and component envelopes are unknown |
| No mass properties / payload envelope | Weight distribution and CoM are unknown |
| No approved gait/support timing | Active contact sets and transient conditions are unknown |
| No terrain friction/contact characterization | Tangential force feasibility cannot be assessed |
| No qualified actuator part/lot | Continuous torque, current, thermal and shaft-load margins are unknown |
| No structural material/section data | Strength, stiffness, buckling and deflection cannot be calculated |
| No measured transient/compliance model | Touchdown peak loads cannot be substantiated |

## 7. Release rule

No numeric torque, contact-force, stability, structural, actuator, battery, or runtime result may be marked approved until its inputs are traceable, the method and uncertainty are documented, and the result is reviewed against predeclared acceptance criteria. The project must retain failed and blocked cases in the record.

**Current disposition:** LC-001 through LC-010 are specified as required categories; all remain uninstantiated and unverified. Phase 1 remains in progress.
