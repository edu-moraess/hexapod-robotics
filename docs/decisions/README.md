# Architecture Decision Records

Use this directory to record consequential design decisions. A decision record should include: title and identifier; status (`Proposed`, `Accepted`, `Superseded`, or `Rejected`); date; context and constraints; decision drivers; alternatives considered; evidence and assumptions; decision and consequences; risks, follow-up actions, and reviewers. Link related requirements, calculations, and validation evidence. Update the status rather than silently rewriting a historical decision.

## Current decision status

No actuator architecture, chassis dimensions, link lengths, servo torque, final mass, or PWM controller has been selected or frozen. The three servo configurations remain under evaluation during Phase 1:

- 12 servos: Yaw + Pitch.
- 12 servos: Pitch + Pitch.
- 18 servos: Yaw + Pitch + Pitch.

A decision should be proposed only after comparable geometric, kinematic, mechanical, and financial analysis is documented and reviewed. Do not infer a decision from the planned technologies or repository layout.
