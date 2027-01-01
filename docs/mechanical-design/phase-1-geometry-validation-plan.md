# Phase 1 — Comparative Geometry Validation Plan

## Status

**Proposed analysis protocol; Phase 1 remains open.** Candidate C (18-DOF yaw-pitch-pitch) is the working reference for detailed design by project-owner direction. Candidates A and B remain comparison alternatives. This plan defines common evidence requirements and does not freeze the architecture, approve dimensions, or claim simulation/CAD evidence.

## Objective\n\nPrioritize the detailed geometry and whole-body feasibility analysis of Candidate C while retaining comparable A/B results wherever they can materially inform the decision. The working baseline must be allowed to change if evidence shows that it is infeasible or inferior for the approved mission.

Determine whether each candidate can place all six feet along required stance and swing paths over the same terrain and body-pose envelope, while respecting joint limits, mechanical clearances, support/contact feasibility, actuator loads, and packaging constraints.

A single-leg reachable workspace is necessary but not sufficient. Results must be evaluated at whole-robot level with all six legs, body geometry, and simultaneous support contacts.

## Inputs and provenance

Every input shall be stored with SI units, source, status (confirmed / supplier data / measured / assumed / TBD), uncertainty or tolerance, and revision.

| Input group | Required parameters | Current status |
|---|---|---|
| Body | chassis length/width/height, body mass, body CoM and inertia | TBD |
| Leg placement | six attachment frames and azimuths, coxa offsets | TBD |
| Links | lengths, cross-sections, material, mass, CoM, inertia | TBD |
| Joints | axes, zero positions, mechanical stops, backlash, actuator envelopes | TBD |
| Feet | contact geometry, sole size, compliance, friction assumptions | TBD |
| Payload | mass, location, mounting envelope | TBD |
| Motion | body speed/acceleration, stride, foot lift, duty factor, gait candidates | TBD |
| Terrain | obstacle height/depth/width, edge radius, gap, slope, cross-slope, friction | Provisional classes; numeric envelope TBD |
| Actuation | exact actuator variant, continuous/peak torque, speed, current, thermal limits | TBD |
| Fabrication | process, tolerances, fasteners, bearing/support details, supplier quotes | TBD |

Do not substitute stall torque for continuous walking torque. Do not infer link inertias from appearance or treat generic servo dimensions as a verified actuator envelope.

## Common terrain scenarios

Use the screening ratios in [irregular-terrain requirements](irregular-terrain-requirements.md) as dimensionless first-pass points only: U1 = 0.10 L_leg, U2 = 0.15 L_leg, S1 = 0.20 L_leg, S2 = 0.30 L_leg. For B/C, L_leg is provisionally L_f + L_t. For A, define and report a topology-specific reference reach; do not compare unlike definitions as though they were identical.

For each vertical-variation case, independently parameterize obstacle depth, top width, edge profile, approach distance, landing area, and friction. Also include flat ground, uneven height fields, longitudinal ramp, cross-slope, gap/step transitions, and mixed terrain. Numeric values remain TBD pending mission approval.

## Analysis sequence

### 1. Mechanism and frame audit
- Draw the actual joint-axis chain for each candidate, including offsets and joint-zero conventions.
- Resolve Candidate A's currently unspecified post-pitch linkage before treating its equations as a design model.
- Define six body attachment frames and foot frames.
- Check mirrored left/right geometry and sign conventions.

### 2. Single-leg reachable workspace
- Derive FK and IK for each candidate with actual parameter symbols and joint limits.
- Sample the workspace over the full legal joint range; identify singularities and poorly conditioned regions.
- Map reachable footholds by height and azimuth, not only maximum radial reach.
- Preserve multiple IK branches where they exist and reject unreachable targets explicitly.

### 3. Whole-body foothold and collision feasibility
- Transform target footholds from world to each leg frame for body translation, roll, pitch, and yaw.
- Evaluate six-leg stance layouts and representative support subsets.
- Include body, actuator, bracket, link, foot, fastener, and cable envelopes.
- Check self-collision and ground collision over complete stance, swing, touchdown, and body-motion paths.
- Record minimum clearances and the configuration causing each limiting collision.

### 4. Support and contact feasibility
- For each support state, solve whole-body force and moment balance using the actual CoM and foot coordinates.
- Enforce unilateral contact and friction constraints for each terrain normal.
- For more than three contacts, use a stated constrained force-allocation objective; do not assume equal load sharing.
- Check whether the required contact forces produce feasible joint torques at every active leg.
- Report geometric support margin only as a screening metric, not a complete stability proof.

### 5. Load, actuator, and energy feasibility
- Calculate static holding, dynamic estimated, peak transient, and continuous recommended joint efforts separately.
- Include link and actuator masses, payload location, body acceleration, foot reaction forces, and friction.
- Compare only against traceable actuator ratings and measured prototype data for the exact component lot.
- Estimate concurrent peak and gait-average current; size the power distribution separately from the logic supply.
- Include thermal and duty-cycle checks before actuator approval.

### 6. Packaging and fabrication
- Verify actuator and bearing support arrangements, fastener access, assembly sequence, cable routing, and serviceability.
- Assess tolerances and alignment sensitivity, especially at yaw supports and paired bearings.
- Produce a mass budget and BOM with dated supplier quotes only after geometry and component identities are known.

## Required comparison outputs

For Candidate C, publish the full detailed design evidence. For A/B, retain comparable screening results and document any analysis that is not applicable. The comparison shall publish:
1. Parameter table with source/status/uncertainty.
2. Reachability maps and limiting joint configurations.
3. Six-leg foothold feasibility across all common terrain cases.
4. Collision/clearance report over full trajectories.
5. Support-force feasibility and static margin under explicitly stated assumptions.
6. Per-joint torque, speed, current, and thermal estimates with traceable limits.
7. Mass, power, fabrication, maintenance, and cost budgets.
8. Failure cases and sensitivity to uncertain inputs.

Use the same scenarios, assumptions, solver tolerances, and scoring criteria for all candidates. Do not create a single weighted score until the project owner approves criterion weights and hard constraints.

## Decision gate

The working Candidate C baseline may be recommended for architecture freeze only after:
- Candidate C's mechanism, all joint axes, origins, offsets, and six body attachment frames are unambiguously defined;\n- Candidate A's mechanism is unambiguously defined if A remains a viable alternative;
- the mission envelope, payload, speed, and operating duration are agreed;
- comparable six-leg reachability and collision checks are complete;
- contact-force and joint-load feasibility are demonstrated analytically;
- actuator and power data are traceable;
- CAD packaging and fabrication risks are reviewed.

The final recommendation shall state evidence, assumptions, uncertainty, unresolved risks, and alternatives. Architecture freeze requires explicit project-owner approval. Phase 2 must not begin before the Phase 1 gate is approved.

## Current project status

Phase 1 remains in progress. Candidate C is the working reference, but it has not passed this protocol or been frozen. No final CAD, physical measurement, actuator bench test, or MuJoCo simulation result is claimed. MuJoCo remains a later validation tool after the mechanical parameters and model are sufficiently defined.
