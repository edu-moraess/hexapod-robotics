# Project Plan

## Governance and phase gates

Development is incremental: requirements and assumptions are documented first, analytical work is reviewed before implementation, and simulation and physical testing are performed only when their prerequisites are met. Phase status is **Not started**, **In progress**, or **Complete**. A phase may be marked complete only when every approval criterion below has verifiable evidence attached or linked from the repository, the evidence identifies the relevant revision and method, and a reviewer records approval. An empty checklist, plan, or unverified implementation is not evidence of completion.

## Phase 1: Mechanical Engineering and Kinematic Architecture

**Status:** In progress — not approved complete.

**Objectives:** Establish requirements and design constraints; compare candidate joint topologies against geometry, kinematic feasibility, mechanical complexity, and cost; define a parameterized preliminary design without prematurely freezing dimensions or hardware.

**Deliverables:** System requirements with measurable or explicitly TBD values; documented assumptions and risks; comparative evaluation of 12-servo Yaw + Pitch, 12-servo Pitch + Pitch, and 18-servo Yaw + Pitch + Pitch options; parametric geometry and load/torque calculations when evidence is available; recommended architecture proposal and review record.

**Approval criteria:** Each candidate is evaluated against the same documented criteria; calculations show units, assumptions, and sources; reach/workspace and mechanical interference are assessed; mass and actuator torque are estimated with explicit margins and uncertainty; cost comparison is traceable; unresolved risks and sensitivities are recorded; reviewers approve a decision record without treating unspecified values as measured facts.

## Phase 2: Inverse and Forward Kinematics

**Objectives:** Derive forward and inverse models for the Phase 1-approved geometry; define coordinate frames, conventions, joint limits, singularities, and unreachable-target behavior.

**Deliverables:** Reviewed derivation and interface specification; modular implementation (if approved for this phase); automated tests and reproducible numerical examples.

**Approval criteria:** Results match independent reference calculations over the documented valid domain; round-trip consistency is within declared tolerances; boundary, joint-limit, singular, and unreachable cases have explicit expected behavior; tests pass from a clean documented environment; no unsupported claim of universal reachability is made.

## Phase 3: Gait Planning and Stability

**Objectives:** Specify candidate gait cycles and transition behavior; assess support geometry and stability for documented assumptions and payload/configuration ranges.

**Deliverables:** Gait definitions, timing and phase conventions, stability calculations, edge-case analysis, and reviewable tests or analysis outputs.

**Approval criteria:** Gait trajectories respect joint and workspace constraints; stability criteria and margins are explicit; transitions and failure conditions are assessed; results are reproducible and reviewed against requirements.

## Phase 4: 3D Physics Simulation

**Objectives:** Create a physics simulation only after required geometry and behavior assumptions are baselined; define repeatable scenarios and instrumentation.

**Deliverables:** Versioned robot model, simulation setup, scenarios, run instructions, limitations, and recorded outputs.

**Approval criteria:** Model parameters trace to approved sources; coordinate frames, masses, inertias, contacts, and solver settings are documented; representative scenarios run reproducibly; simulation outputs are checked against analytical expectations; known model limitations are stated. Passing a simulation does not constitute physical validation.

## Phase 5: Embedded Firmware Development

**Objectives:** Implement the approved control architecture on the selected embedded platform with separation between control logic and hardware drivers.

**Deliverables:** PlatformIO project, firmware modules, build and flashing instructions, unit/integration tests, and safe startup/failure behavior.

**Approval criteria:** Reproducible build for a documented target; interface and timing requirements are met or deviations documented; joint bounds, communication failures, watchdog behavior, and safe-state handling are tested; hardware-dependent behavior is identified and reviewed.

## Phase 6: Communication and Sensors

**Objectives:** Integrate selected sensors and wireless communication with documented protocols, sampling behavior, and fault handling.

**Deliverables:** Interface specifications, driver integrations, calibration and validation procedures, and test results.

**Approval criteria:** Sensor and communication performance is measured against stated requirements; stale, malformed, missing, and out-of-range data are handled safely; security and operational limitations are documented; tests and review evidence are reproducible.

## Phase 7: Physical Assembly and Validation

**Objectives:** Assemble the reviewed design and validate it incrementally in a controlled, safe test environment.

**Deliverables:** Released drawings/BOM and assembly instructions; inspection records; staged test procedures; test logs, measurements, and issues.

**Approval criteria:** Build conforms to approved revision; inspections and safety checks pass; each test has predeclared pass/fail thresholds and traceable measurements; deviations and failures are resolved or accepted with documented rationale; final review confirms claims match the collected evidence.

## Current phase summary

Phase 1 is the only active phase. No later-phase implementation or validation is claimed in this repository initialization.
