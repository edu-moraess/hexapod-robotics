# Architecture Decision Records

Use this directory to record consequential design decisions. A decision record should include an identifier, status (`Proposed`, `Accepted`, `Superseded`, or `Rejected`), date, context, constraints, drivers, alternatives, evidence, assumptions, consequences, risks, follow-up actions, and reviewers. Link requirements, calculations, and validation evidence. Preserve decision history by changing status rather than silently rewriting an accepted record.

## Current decision status

No actuator architecture, chassis dimensions, link lengths, servo model/torque, final mass, or PWM controller has been selected or frozen. Candidates remain:

- 12 servos: Yaw + Pitch.
- 12 servos: Pitch + Pitch.
- 18 servos: Yaw + Pitch + Pitch.

The Phase 1 report contains a conditional preliminary recommendation based on explicitly stated topology assumptions. It is not an accepted architecture decision. A final decision requires reviewed geometric, kinematic, mechanical, electrical, fabrication, and cost evidence, plus approval by the project owner.
