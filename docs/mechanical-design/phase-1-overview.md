# Phase 1 — Mechanical Engineering and Kinematic Architecture

## Purpose

Establish a defensible, configurable mechanical and kinematic baseline before implementing kinematics, simulation, or firmware. Phase 1 is in progress; this overview is a plan, not a completed analysis or a final design.

## Candidate actuator topologies

| Candidate | Joint arrangement | Potential evaluation questions (not conclusions) |
|---|---|---|
| A | 12 servos: Yaw + Pitch | Workspace per leg, linkage/load path, body clearance, two-axis reachability, control and packaging complexity. |
| B | 12 servos: Pitch + Pitch | Workspace and leg orientation without yaw, body clearance, reachable support region, mechanical packaging. |
| C | 18 servos: Yaw + Pitch + Pitch | Three-axis reachability, added mass, power, wiring, cost, mechanical complexity, and control burden. |

No option is selected or frozen. These questions are prompts for a fair comparison, not findings. Each candidate must be assessed with consistent assumptions and recorded evidence.

## Phase 1 work plan

1. Capture use cases, payload/terrain assumptions, safety constraints, and measurable requirements; mark unknowns explicitly.
2. Define a common coordinate convention and preliminary packaging envelopes without setting final chassis or link dimensions.
3. Compare candidate joint topologies geometrically, kinematically, mechanically, and financially.
4. Assess leg reach and inter-leg/body interference over candidate workspace and configurations.
5. Develop load paths, mass budgets, preliminary actuator torque estimates, and margins, with assumptions, units, and uncertainty visible.
6. Identify electrical, power, thermal, maintainability, fabrication, and risk considerations.
7. Record the recommendation and rationale in a reviewed architecture decision record. Preserve alternatives and unresolved risks.

## Configurable parameters

Chassis dimensions, link lengths, materials, joint travel, actuator torque/speed, payload, and final mass remain TBD/configurable. The final control/PWM architecture (including whether to retain a PCA9685) is also undecided. Every value introduced for analysis must be identified as an assumption or measured/sourced input, include units and provenance, and remain changeable until Phase 1 approval.

## Evidence expected at the gate

- Requirements and assumptions reviewed and traceable.
- Comparable evaluation of all three topologies using consistent criteria.
- Geometry/workspace, interference, load, torque, mass, and cost analyses with calculations or sources.
- Explicit uncertainty, sensitivity, limitations, and risk register.
- A documented decision proposal and approval record.

A plan or illustrative drawing alone is not evidence that a calculation or physical test has been performed. No CAD files, drawings, or calculations are claimed in this initial commit.
