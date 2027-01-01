# Software Architecture (Planned)

## Status

This is a preliminary architecture outline for the project baseline, not an implemented system. Interfaces, modules, and hardware choices remain subject to Phase 1 requirements and later decision records.

## Architectural principles

- Keep geometry, kinematics, gait planning, and control policies independent of device drivers.
- Make coordinate frames, units, joint order, constraints, errors, and timing explicit at interfaces.
- Treat limits, invalid inputs, unreachable targets, and hardware faults as first-class cases.
- Prefer small modules with deterministic behavior and tests; document assumptions and limitations.
- Keep configuration separate from code so Phase 1 design parameters can be compared without source edits.
- Do not describe mocks, examples, simulation, or unvalidated commands as real hardware capabilities.

## Planned logical boundaries

| Area | Responsibility | Planned technology |
|---|---|---|
| Mathematical core | Geometry, kinematics, constraints, and eventually control-independent models. | C++17; tests to be selected/configured later. |
| Analysis tools | Independent calculations, plots, data inspection, and test support. | Python, NumPy, Matplotlib, pytest. |
| Mechanical design | Parametric parts, assemblies, drawings, and calculation artifacts. | FreeCAD and documented engineering files. |
| Simulation | Robot model, physics configuration, worlds, and reproducible scenarios. | PyBullet; model format and integration TBD. |
| Firmware | Scheduling, command/state handling, safety behavior, and hardware abstraction. | C++17, ESP32, PlatformIO. |
| Hardware interfaces | Servo/PWM, sensors, and communication drivers. | Exact board, driver, buses, and PCA9685 use TBD. |

## Data and command flow (conceptual)

A higher-level motion request is validated against the approved configuration, transformed by mathematical/control modules, and passed through an explicit command interface. In simulation, that interface targets a simulation adapter; on hardware, it targets reviewed firmware drivers. Feedback and faults travel through documented state interfaces. This conceptual flow is not implemented in the initial repository.

## Open decisions

The leg joint topology (12-servo Yaw + Pitch, 12-servo Pitch + Pitch, or 18-servo Yaw + Pitch + Pitch), geometry, actuator specifications, PWM architecture, sensor suite, communication protocol, and simulator interface remain open. Record decisions in `docs/decisions/` with context, alternatives, consequences, evidence, and status. Do not treat this outline as approval of a specific hardware design.

## Validation expectations

Each interface should have documented units and ranges, automated tests for valid and invalid cases, and independent analytical checks where practical. Integration tests must state whether they use stubs, simulation, or physical hardware. Results should be tied to a repository revision and never generalized beyond the tested configuration.
