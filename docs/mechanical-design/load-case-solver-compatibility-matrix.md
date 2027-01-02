# Load-Case Solver Compatibility and Integration Plan

## Status

**Status: integration contract — no project load case is instantiated, solved, or approved.**

This document maps LC-001 through LC-010 to the capabilities and exclusions of the current analysis tools. It is a planning and gating artifact, not evidence that the robot has passed any mechanical analysis.

The working architecture remains Candidate C (yaw-pitch-pitch, 18 actuated DOF), not a released mechanism. The frictional contact solver is a static rigid-body point-contact model. Its successful synthetic validation does not supply project geometry, mass properties, terrain data, gait timing, actuator ratings, or structural allowables.

## 1. Compatibility matrix

| Case | Scenario | Current tool compatibility | Additional analysis required | Current disposition |
|---|---|---|---|---|
| LC-001 | Six-contact static stand | The 3D frictional contact solver supports six explicitly active point contacts and static force/moment balance. | Released six-foot contact geometry, mass/CoM, contact frames, friction data, reviewed source provenance. Joint effort and stability margins require separate models. | BLOCKED — INPUTS INCOMPLETE |
| LC-002 | First tripod support phase | The solver can evaluate a declared three-contact static snapshot. | Approved tripod definition and timing, exact contact points/normals, mass/CoM, friction data. Joint holding effort is not computed. | BLOCKED — INPUTS INCOMPLETE |
| LC-003 | Alternate tripod support phase | Same static capability as LC-002; evaluate independently with its own active set. | Same evidence as LC-002; do not infer symmetry or copy reactions without a justified symmetry model. | BLOCKED — INPUTS INCOMPLETE |
| LC-004 | Payload/CoM boundary | The solver can evaluate separately supplied static snapshots. | Approved payload envelope and CoM uncertainty; an explicit sweep/robustness method and uncertainty report must be implemented before claiming boundary coverage. | BLOCKED — INPUTS AND SWEEP METHOD INCOMPLETE |
| LC-005 | Boundary foothold | Existing kinematics can screen reachability; the contact solver can only evaluate a fully specified static contact snapshot. | Released geometry, joint pose, Jacobian/conditioning analysis, support set, contact/friction data. Joint torque mapping is not implemented in the contact solver. | BLOCKED — INTEGRATED CASE NOT IMPLEMENTED |
| LC-006 | Swing/lift-off | Existing trajectory/reachability tools can screen sampled kinematics and continuity. A swing foot must not be included as an active stance contact. | Approved swing path, clearance geometry, timing, velocity/acceleration limits, and explicit stance set. | BLOCKED — MOTION INPUTS INCOMPLETE |
| LC-007 | Touchdown transient | Not supported by the static contact solver. | Validated impact/compliance model, touchdown velocity, effective mass, contact stiffness/damping, transient structural and actuator analysis. | BLOCKED — REQUIRED MODEL NOT IMPLEMENTED |
| LC-008 | Start/stop acceleration | Not supported by the static gravity-only solver. | Rigid-body/inverse dynamics, body and joint accelerations, inertial terms, actuator and transmission models. | BLOCKED — REQUIRED MODEL NOT IMPLEMENTED |
| LC-009 | Contact loss/missed foothold | A remaining set of three to six active contacts can be evaluated as a separate static snapshot. The solver does not model contact transitions or recovery behaviour. | Approved contact-loss states, remaining contact geometry/friction, safe-response requirements and transition/dynamic analysis. | BLOCKED — SCENARIO AND RESPONSE INCOMPLETE |
| LC-010 | Terrain slope/cross-slope | The solver supports nonvertical contact normals and per-contact friction in static equilibrium. | Measured/released terrain frames and friction data, body pose, contact set, plus separate posture and actuator-effort analyses. | BLOCKED — INPUTS INCOMPLETE |

## 2. Static contact solver input gate

A project-specific call to `frictional_contact_equilibrium_3d.py` is permitted only when all of the following are available in one immutable, reviewed input revision:

1. Positive finite total robot mass in kg.
2. Body centre of mass in metres in the declared right-handed world frame.
3. Explicit gravity vector in m/s² in that same frame.
4. Three to six uniquely identified contacts, each explicitly marked active.
5. Contact point in metres and a measured/derived unit contact normal.
6. An orthonormal, right-handed tangent basis satisfying u × v = n.
7. A nonnegative friction coefficient for every contact, with source, test method, conditions and revision traceable outside the solver input.
8. Source revision and hashes for the geometry, mass properties, terrain/contact data and case definition.
9. Declared solver tolerances and iteration budget.

The solver's current JSON provenance object records source and revision strings. That is not, by itself, sufficient evidence that every physical input has been reviewed. The upstream case-intake record must bind each input group to its source, hash, owner, review state and units before constructing the solver payload.

Missing, draft, unreviewed, uncertain or unsupported inputs must produce a blocked intake result. They must not be replaced with nominal values, world-vertical normals, guessed friction, equal per-leg loads, or synthetic fixtures.

## 3. Model boundary and result interpretation

The current solver evaluates:

- Static force balance under gravity.
- Static moment balance about the supplied centre of mass.
- Unilateral point-contact normal reactions.
- A conservative eight-facet inscribed approximation of the isotropic Coulomb friction cone.
- A minimum-norm mathematical selection among redundant feasible contact-force solutions.

It does not evaluate:

- Dynamic or quasi-static inertial loads, impacts or touchdown.
- Contact compliance, finite foot patches, pressure distribution or soil deformation.
- External pushes, tether forces or manipulation loads.
- Joint Jacobians, actuator torque, speed, current, thermal limits or transmission losses.
- Structural stress, fatigue, buckling, bearing loads or deflection.
- Gait stability margins, disturbance rejection or recovery behaviour.
- Physical feasibility of the robot.

A `FEASIBLE_UNDER_MODEL` result means only that the supplied static mathematical model converged within its declared constraints and tolerances. It is not an engineering release or physical stability claim. `SOLVER_INDETERMINATE` must remain indeterminate; it must not be relabelled infeasible. Incomplete or unreviewed project inputs must be blocked before the numerical solver is called.

## 4. Integration sequence

The integration should be delivered in the following order:

1. **Case identity and provenance intake.** Define immutable case ID/revision, candidate/configuration revision, owner/reviewer, intended claim, acceptance criteria, source references and SHA-256 hashes.
2. **Released geometry and mass gate.** Validate the released design-parameter record, CAD/frame reconciliation, six foot datums, total mass and CoM. Do not adapt a draft record into analysis inputs.
3. **Contact-state construction.** Build the explicit active contact set for the exact static snapshot. Reject swing, transitioning or uncertain contacts from this solver version.
4. **Terrain/contact evidence.** Validate per-contact normals, tangent bases and friction sources/conditions. Do not infer terrain properties.
5. **Static solver adapter.** Construct the solver JSON only from validated, traceable case data. Preserve input values and hashes in the result record.
6. **Independent result audit.** Recompute force/moment residuals and friction constraints from returned contact forces; compare against declared tolerances.
7. **Case-specific downstream analysis.** Add separate Jacobian/torque, dynamics, structural, uncertainty or safe-response tools only when their required models and source data are available.
8. **Independent review and disposition.** Retain PASS, FAIL, BLOCKED and INDETERMINATE outcomes, failed cases, warnings and assumptions. Never promote a solver status directly to design approval.

## 5. First implementation target

The first project-specific integration target should be **LC-001 static stand intake**, because it exercises the full six-contact input contract without introducing gait transitions or transient dynamics.

The initial intake implementation is tracked in [LC-001 Intake Gate](lc001-intake-gate.md) and `tools/geometry/lc001_intake.py`, with focused synthetic contract tests in `tools/geometry/tests/test_lc001_intake.py`. It is an evidence-integrity and completeness gate only; CAD semantics and independent mass-property validation remain follow-up work.

The implementation must initially be an intake/validation path, not a calculation path. It must:

- Require an immutable LC-001 case revision and explicit `status = released`.
- Require source/provenance records for geometry, mass/CoM, gravity, contact state, terrain normals and friction.
- Reject missing fields, nulls, non-finite numbers, unsupported units, unresolved review items and unverified source hashes.
- Return `BLOCKED_INPUTS_INCOMPLETE` with field-level reasons when any gate is unmet.
- Construct the existing solver payload only after all gates pass.
- Preserve the exact source payload and hashes used for the solve.
- Never create a passing project result from synthetic test data.

LC-002 and LC-003 can follow as separate static three-contact snapshots once gait support definitions are approved. LC-004 requires a separately specified uncertainty/sweep method. LC-005, LC-006 and LC-009 need additional kinematic/contact-state integration. LC-007 and LC-008 require new dynamic models. LC-010 can use the current static 3D contact model only after terrain/contact inputs are released, and it still needs separate posture and actuator analyses.

## 6. Acceptance rule

Until the required physical sources and review records exist, the disposition of LC-001 through LC-010 remains **BLOCKED — INPUTS INCOMPLETE** or **BLOCKED — MODEL NOT IMPLEMENTED**, as appropriate.

No project-specific force, torque, friction margin, stability, structural, actuator or transient result may be published as approved until its inputs are traceable, its model limitations and uncertainty are documented, acceptance criteria were declared in advance, and an independent review is recorded.

**Current project disposition:** all ten load-case categories remain uninstantiated and unverified. Phase 1 remains in progress.
