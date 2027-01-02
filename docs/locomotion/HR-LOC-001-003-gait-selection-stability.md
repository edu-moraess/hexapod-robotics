# HR-LOC-001 to HR-LOC-003 — Gait, Selection, and Stability

**Revision:** 0.1-draft  
**Date:** 2027-01-02  
**Status:** Proposed functional specification; no implementation or test evidence is claimed.

## HR-LOC-001 — Gait Planner

### Responsibility

Generate synchronized stance/swing phase references for six legs and continuous foot trajectories for the kinematic layer. The gait planner does not issue actuator commands.

### Per-leg phase

For leg i, define normalized phase:

\[
\phi_i(t)=\operatorname{frac}\left(\frac{t-t_0}{T}+\delta_i\right)
\]

where T is gait period, t0 is cycle epoch, and delta_i is the leg phase offset. All phases use a common monotonic time base.

Let rho be the duty factor, 0 < rho < 1:
- STANCE when phi_i < rho;
- SWING otherwise.

Duty factor and phase offsets are candidate parameters, not released gait settings.

### Candidate alternating-tripod grouping

The current discussion used:
- Group A: FL, MR, RL;
- Group B: FR, ML, RR;
- nominal phase separation: 0.5 cycle.

This grouping is a candidate only and must be checked against actual mounting geometry and support triangles. A duty factor of 0.65 was mentioned as an exploratory hypothesis. With a 0.5-cycle phase separation, rho > 0.5 creates intervals with overlapping stance groups; it is therefore not a strict three-feet-only alternating tripod at all times. Duty factor must be evaluated explicitly.

### Foot trajectory parameterization

Let S be stride length and H swing clearance, in a declared planning frame and constrained by released geometry.

For stance phase u in [0,1]:

\[
x_s(u)=\frac{S}{2}-Su, \qquad z_s(u)=0
\]

This is nominal motion relative to the body on a level reference surface. A terrain-aware stance trajectory must preserve the estimated world-frame contact location while the body moves.

For swing phase u in [0,1], a smooth quintic horizontal interpolation is:

\[
x_w(u)=-\frac{S}{2}+S(10u^3-15u^4+6u^5)
\]

and a smooth vertical arc candidate is:

\[
z_w(u)=16Hu^2(1-u)^2
\]

These equations are candidate trajectories, not validated paths for the actual mechanism. Endpoint continuity, obstacle clearance, body motion, joint limits, collisions, and workspace must be checked after frame transforms and IK.

### Required behavior and acceptance

- maintain phase coherence across six legs;
- preserve stance contacts in the world/terrain frame, subject to the contact/compliance model;
- generate continuous position and velocity references at phase transitions;
- expose swing, stance, touchdown, and lost-contact states;
- reject invalid timing, stale inputs, and infeasible trajectories;
- support controlled gait start, stop, and transition;
- never treat a touchdown command as proof of contact.

Acceptance requires deterministic phase output, no cycle-wrap discontinuity, continuous foot position/velocity at lift-off and touchdown, released FK/IK and collision checks, and explicit missed-contact handling. No tests have been run for this draft.

## HR-LOC-002 — Adaptive Gait Selector

### Responsibility and inputs

Select a candidate gait based on terrain, contact confidence, body state, requested velocity, support feasibility, and safety restrictions. The selector requests a transition; it does not change a leg phase or force an immediate gait switch.

Inputs include terrain/traversability estimates with frame and timestamp; body pose, velocity, and uncertainty; per-leg contact state/confidence; desired body velocity; candidate gait capabilities; HR-LOC-003 assessment; and HR-SAF restrictions.

### Candidate policy

| Observed condition | Candidate to evaluate |
|---|---|
| Regular, characterized terrain and sufficient verified margin | Alternating tripod |
| Moderate irregularity with feasible footholds | Ripple-style sequence |
| Conservative movement with sequential support | Wave-style sequence |
| Unknown/invalid contact or insufficient confidence | Reject normal gait progression; request supervisory safe handling |

These are candidate associations, not universal guarantees. A slower gait is not automatically safer; each gait must be evaluated against actual geometry, contact model, friction, actuator limits, and terrain envelope.

### Transition control

Use hysteresis to avoid mode oscillation; minimum dwell time only where compatible with safety; transition at an explicitly verified safe phase boundary; never abruptly reassign phase during swing; reject a transition that cannot preserve support and contact constraints.

Output contract: selected gait ID and parameters, transition request, confidence, feasibility, timestamp, and rejection reason. Status values: ACCEPTED, PENDING, REJECTED, INDETERMINATE.

Acceptance requires deterministic selection, invalid/stale inputs unable to authorize gait, anti-chatter behavior, phase-safe transitions, and independent reachability/collision/stability/safety checks. No thresholds or weights are approved.

## HR-LOC-003 — Stability and Support Estimator

### Responsibility

Estimate support geometry and report stability-related indicators with explicit assumptions and uncertainty. Geometric inclusion must not be labeled proof of dynamic stability.

### Contact set and support region

Let S be the set of feet with valid, sufficiently fresh contact estimates. On level planar ground with point contacts, project active contact points into the ground plane and compute their convex hull.

A 2D support polygon requires at least three non-collinear valid contacts. Fewer contacts, collinear contacts, inconsistent frames, or stale contact data produce INDETERMINATE or INVALID.

For irregular terrain or non-coplanar contacts, one global horizontal support polygon is only a simplified projection. Use a declared support plane or evaluate feasible contact forces and friction cones in 3D. Report the method and frame.

### Geometric margin

For the planar point-contact approximation, define signed minimum distance from projected centre of mass to the support-polygon boundary:
- positive: projection strictly inside;
- zero: projection on boundary;
- negative: projection outside.

This is a static geometric screening indicator only. It does not establish disturbance resistance, dynamic stability, friction feasibility, or actuator feasibility.

### Centre-of-mass estimate

\[
p_{COM}=\frac{\sum_j m_j p_j}{\sum_j m_j}
\]

Every mass and component centre-of-mass location must trace to measured, sourced, or explicitly estimated records in a common frame. Report uncertainty and provenance. No visual estimate is approved as a released mass property.

### Additional checks

Contact-force feasibility and unilateral normal reactions; friction constraints at each contact; actuator torque/speed limits; reachable joint configuration and collision clearance; support transitions and touchdown uncertainty; dynamic effects, impact, compliance, angular momentum; payload and centre-of-mass uncertainty.

Output contract: active contacts, contact confidence, support representation/frame, projected COM, signed margin where applicable, force-feasibility status if calculated, uncertainty, timestamp, validity, and reason.

Suggested statuses: GEOMETRICALLY_FEASIBLE, MARGINAL, GEOMETRICALLY_OUTSIDE, INDETERMINATE, INVALID. These names deliberately avoid the unqualified word STABLE.

Acceptance requires verified convex hulls, rejection of collinear/insufficient contacts, signed-margin tests for inside/boundary/outside, frame/unit validation, stale-data propagation, and no silent conversion of 3D terrain to level-ground proof.

No numeric stability threshold is approved. Existing [preliminary stability analysis](../mechanical-design/stability-preliminary-analysis.md) remains the governing Phase 1 analytical reference until formally revised.
