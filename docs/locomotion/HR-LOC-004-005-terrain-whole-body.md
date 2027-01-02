# HR-LOC-004 to HR-LOC-005 — Terrain Adaptation and Whole-Body Control

**Revision:** 0.1-draft  
**Date:** 2027-01-02  
**Status:** Proposed functional specification; no implementation, simulation, or physical validation is claimed.

## HR-LOC-004 — Terrain Adaptation and Foothold Planning

### Responsibility

Convert terrain observations into candidate footholds and collision-aware swing trajectories. This module supplies candidate contacts to gait and whole-body planning; it does not assume a sensor type or declare unknown terrain safe.

### Terrain representation

The initial logical representation may combine:
- occupancy: occupied, free, or unknown;
- elevation: estimated surface height;
- local surface orientation/normal, where observable;
- roughness or local variation;
- traversability classification;
- observation confidence and timestamp.

Every map declares coordinate frame, spatial resolution, update time, sensor provenance, and uncertainty. Unknown cells remain unknown rather than being treated as free. An elevation grid is a candidate representation, not a sensor or mapping implementation decision.

### Foothold candidate evaluation

For each candidate p, evaluate surface support quality/local slope, roughness/height discontinuity, obstacle and self-collision clearance, reachable workspace/joint limits, expected contact geometry/friction feasibility, effect on support/contact-force feasibility, sensing confidence, and observation age.

A candidate cost may be written:

\[
J(p)=\sum_k w_k C_k(p)
\]

Costs are normalized and weights are configuration-controlled. Hard constraints (collision, unreachable IK, invalid surface, prohibited slope/clearance, safety interlock) must not be converted into soft penalties that can be traded away.

Select only from candidates passing all hard constraints. If none are feasible, return NO_FEASIBLE_FOOTHOLD and request replanning or supervisory safe handling.

### Swing path and replanning

Connect the selected touchdown point to the current foot state with a continuous trajectory respecting obstacle clearance, joint position/velocity/acceleration limits, workspace/singularity constraints, self/ground collision, body motion/support constraints, and touchdown uncertainty.

Clearance must derive from observed obstacle geometry plus an explicitly configured uncertainty/safety margin; it must not be guessed from a concept image.

New observations may invalidate a foothold. Replanning must be synchronized with gait state and must not teleport a swing foot or invalidate remaining support. If no safe replan exists, report infeasibility to the supervisor.

Output: leg ID, candidate/selected touchdown pose, surface estimate, trajectory, frame, feasibility, confidence, source observation IDs/timestamps, constraints checked, and rejection reason.

Acceptance: unknown cells not traversable by default; synthetic obstacles invalidate intersecting trajectories; unreachable/colliding candidates rejected; stale maps rejected or downgraded; accepted footholds pass kinematic and stability/contact gates; replan tests preserve continuity and support invariants.

No terrain thresholds or sensing hardware are selected.

## HR-LOC-005 — Whole-Body Motion Controller (WBMC)

### Responsibility

Coordinate body pose/motion and six leg references as one constrained system. It receives motion intent and foothold/contact schedules, then generates a feasible whole-body reference or explicit infeasibility.

### State and frames

The body pose is a rigid transform T_WB from world to body. Foot transforms obey:

\[
T_{WF_i}=T_{WB}T_{BF_i}
\]

T_BF_i must derive from the released kinematic chain and CAD mounting transforms. Do not mix a fixed mounting azimuth with an already-applied joint angle or double-count rotations.

A six-dimensional pose vector may be used for optimization, but orientation parameterization, rotation order, units, and frame convention must be explicit.

### Contact behavior

- Stance feet remain consistent with estimated world/terrain contact locations, subject to the selected contact/compliance model.
- Swing feet track HR-LOC-001/004 trajectories.
- Contact changes are accepted only through contact-state estimation and gait transition management.
- Body reference must not demand a stance configuration that is unreachable or violates contact/force constraints.

### Candidate optimization

\[
\min_q\; w_bJ_{body}(q)+w_fJ_{feet}(q)+w_sJ_{support}(q)+w_rJ_{regularity}(q)
\]

Subject to joint/workspace limits, stance-contact constraints, swing-trajectory constraints, self/ground collision constraints, contact-force/friction constraints where modeled, velocity/acceleration bounds, and safety restrictions.

Collision, joint-limit, and safety conditions are hard constraints, not merely cost penalties. The optimizer reports infeasibility instead of emitting an unsafe best-effort command.

Output: body reference, per-leg foot/joint references, active constraints, feasibility, solver status/residuals, timestamp, and rejection reason. Low-level actuator control remains separate.

Acceptance: independent frame-transform reference tests; stance-foot world position within declared tolerance in static-body-motion tests; swing references match plan; joint/workspace/collision/contact/safety constraints enforced; timeout/infeasibility never produces an unqualified command; repeatable boundary and degenerate-case tests.

No solver, control frequency, gains, weights, or numeric limits are selected in this draft.
