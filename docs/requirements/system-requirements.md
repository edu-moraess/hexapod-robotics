# System Requirements

## Purpose and status

This document establishes an initial, testable requirements baseline for the planned hexapod. Numeric design values that need engineering analysis are deliberately marked **TBD**; they must not be interpreted as approved specifications. Requirements are subject to review during Phase 1.

## Functional requirements

| ID | Requirement | Verification |
|---|---|---|
| SYS-F-001 | The system shall provide locomotion using six legs, subject to the joint architecture approved at the Phase 1 gate. | Approved design review and later staged tests. |
| SYS-F-002 | Mathematical motion commands shall be represented independently of hardware-driver interfaces. | Architecture review and module/interface tests. |
| SYS-F-003 | Kinematic interfaces shall identify coordinate frames, units, joint ordering, and valid ranges. | Specification review and automated tests (Phase 2). |
| SYS-F-004 | Commands outside the reachable workspace or joint limits shall be explicitly rejected or handled by a documented policy; silent invalid motion is not acceptable. | Boundary and unreachable-target tests (Phase 2 onward). |
| SYS-F-005 | The system shall support a documented means of observing relevant state and reporting faults. | Interface review and integration tests (later phases). |

## Engineering and quality requirements

| ID | Requirement | Verification |
|---|---|---|
| SYS-Q-001 | Code shall be modular and documented, with mathematical/control logic separated from hardware-specific drivers. | Design and code review. |
| SYS-Q-002 | Joint limits and invalid/unreachable conditions shall be explicit wherever applicable. | Requirements traceability and automated tests. |
| SYS-Q-003 | Automated tests shall cover nominal, boundary, and failure cases for implemented behavior. | Test report tied to a commit/revision. |
| SYS-Q-004 | Design decisions, assumptions, risks, and limitations shall be recorded and reviewed. | Documentation and review records. |
| SYS-Q-005 | No credentials, tokens, keys, or secrets shall be committed. | Repository and change review. |
| SYS-Q-006 | No unimplemented, simulated-only, or illustrative behavior shall be presented as a functioning physical capability. | Claims and evidence review. |
| SYS-Q-007 | Engineering evidence shall state method, assumptions, units where relevant, result, revision, and reviewer. | Phase-gate evidence review. |

## Parameters intentionally TBD

The following remain configurable until Phase 1 analysis and review: chassis dimensions; link lengths; joint travel and limits; actuator topology; servo torque and speed; total robot mass and payload; materials; power budget; control update rate; and the final actuator/PWM interface, including whether a PCA9685 is used. Candidate topologies are 12 servos (Yaw + Pitch), 12 servos (Pitch + Pitch), and 18 servos (Yaw + Pitch + Pitch). None is selected.

For each parameter, later design records should include a value or range, units, source or calculation, tolerance/uncertainty, and approval state. Do not replace TBD values with unverified assumptions in implementation or public claims.

## Constraints and interfaces

- The planned embedded controller is an ESP32; exact board and revision are TBD.
- C++17 is planned for the mathematical core and firmware.
- Python is planned for analysis, tests, and visualization.
- PyBullet is planned for physics simulation; FreeCAD for parametric mechanical design.
- PlatformIO and pytest are planned tools; dependencies are not installed or asserted by this document.
- Electrical, thermal, power, communication, and safety limits require definition before hardware testing.

## Known risks and limitations

- Actuator topology affects workspace, load paths, mechanical complexity, wiring, and cost; premature selection can invalidate downstream work.
- Servo ratings may not reflect continuous loaded performance; torque estimates need margins and validation.
- Simulation fidelity depends on mass, inertia, contact, friction, and actuator models; simulation cannot establish real-world performance by itself.
- Power distribution, thermal behavior, brownout response, and safe shutdown behavior are not yet characterized.
- No mechanical model, calculations, firmware, simulator, or test evidence is included in this initial documentation baseline.
