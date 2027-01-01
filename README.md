# Hexapod Robotics

**Design, kinematics, simulation and embedded control of a six-legged walking robot.**

> **Project Status: Phase 1 — Mechanical Engineering and Architecture Validation.**
>
> This repository contains the project's initial documentation and structure. No claim is made that a robot has been built, that a simulation is operational, or that physical tests have been performed.

## Overview

Hexapod Robotics is an engineering project to develop a six-legged walking robot through an incremental, evidence-driven process. The work is planned to cover mechanical design, mathematical modeling, gait and stability, 3D physics simulation, embedded control, sensing, wireless communication, and eventual physical assembly and validation.

The project is associated with **ArqTech Labs**. The GitHub repository owner is **edu-moraess**.

## Engineering objectives

- Develop and document a configurable mechanical design and evaluate structural constraints.
- Define and validate forward and inverse kinematics, including joint limits and unreachable targets.
- Plan candidate gaits and assess static/dynamic stability.
- Build a reproducible physics simulation after the robot's model and assumptions are documented.
- Keep platform-independent math and control logic separate from hardware drivers.
- Develop and validate ESP32 firmware, sensor integration, and wireless communication.
- Require traceable evidence and review at each phase gate before declaring a phase complete.

## Planned architecture

The intended software separation is: a platform-independent C++17 core for mathematical and control logic; Python tools for analysis, visualization, and tests; a PyBullet-based physical simulation; and a PlatformIO-managed ESP32 firmware layer with hardware-specific drivers. Parametric mechanical models are planned for FreeCAD. The specific actuator topology and hardware interfaces are not yet approved.

Three actuator configurations remain under evaluation: 12 servos (Yaw + Pitch), 12 servos (Pitch + Pitch), and 18 servos (Yaw + Pitch + Pitch). No configuration is selected or frozen. Chassis dimensions, link lengths, servo torque, and final mass also remain configurable and undecided until Phase 1 evidence is reviewed. See [the Phase 1 overview](docs/mechanical-design/phase-1-overview.md) and [architecture decision log](docs/decisions/README.md).

## Technologies

- C++17 for the mathematical core and embedded firmware.
- Python, NumPy, Matplotlib, and pytest for analysis, visualization, and tests.
- PyBullet for the planned 3D physics simulation.
- FreeCAD for planned parametric mechanical design.
- ESP32 as the planned embedded controller; PCA9685 remains an option, not a final decision.
- PlatformIO for planned firmware management and builds.

These are planned tools, not evidence that dependencies are installed or implementations are operational. No runtime dependencies are added in this initialization phase.

## Development phases

1. **Phase 1: Mechanical Engineering and Kinematic Architecture.** Compare geometry, kinematic feasibility, mechanical constraints, and cost; keep parameters configurable.
2. **Phase 2: Inverse and Forward Kinematics.** Define mathematical models, joint limits, singularity behavior, and unreachable-target handling; verify with tests.
3. **Phase 3: Gait Planning and Stability.** Specify candidate gait patterns and assess support, stability, and transitions.
4. **Phase 4: 3D Physics Simulation.** Create a documented robot model and reproducible simulation scenarios; validate assumptions and behavior.
5. **Phase 5: Embedded Firmware Development.** Implement and test the firmware architecture, timing, and hardware abstraction on target hardware or a documented test setup.
6. **Phase 6: Communication and Sensors.** Integrate selected sensors and wireless interfaces with explicit error handling and verification.
7. **Phase 7: Physical Assembly and Validation.** Assemble only against reviewed design artifacts and validate safely against measurable acceptance criteria.

Each phase has objectives, deliverables, and approval criteria in the [project plan](docs/project-plan.md). A phase is not complete without reviewable, verifiable evidence.

## Repository structure

```text
.
├── core/                 # Platform-independent C++ core and tests
├── docs/                 # Requirements, plans, architecture, and decisions
├── firmware/esp32/       # Planned ESP32 firmware
├── mechanical/           # CAD, drawings, and engineering calculations
├── python/               # Analysis, visualization, simulation utilities, tests
├── reports/              # Reviewed engineering reports and validation evidence
└── simulation/           # Planned models, worlds, and scenarios
```

See the directories and documentation for the full initial layout. Empty directories are retained with `.gitkeep` files until project artifacts are added.

## Validation strategy

Work proceeds from requirements and analytical calculations to automated tests, simulation, hardware-in-the-loop where appropriate, and controlled physical tests. Acceptance evidence must identify the tested revision, method, assumptions, results, and reviewer. Tests must include boundary conditions, joint limits, and unreachable positions where relevant. Simulation results do not substitute for physical validation, and neither is reported as complete without recorded evidence. Known risks and limitations are tracked in the requirements and phase documentation.

## Current status

The repository is initialized with project documentation, requirements, an architecture outline, and a decision-log process. Phase 1 has not been approved as complete. No kinematics, simulator, firmware, CAD model, physical build, or test results are included in this initial commit.

## License

This project is licensed under the MIT License. See [LICENSE](LICENSE).
