# Contributing

Thank you for helping improve Hexapod Robotics. The project is in **Phase 1 — Mechanical Engineering and Architecture Validation**; contributions should respect the current scope and must not present unverified designs, simulations, code, or tests as validated functionality.

## Before proposing a change

- Check the README, system requirements, project plan, and decision log.
- For a consequential architecture choice, submit an Architecture Decision Record with context, alternatives, evidence, and consequences. Do not silently freeze the servo topology or physical parameters.
- Keep documentation in English by default. Portuguese technical comments are welcome where they improve clarity.
- Keep mathematical/control logic separate from hardware-specific drivers as implementation begins.

## Change quality

- Keep changes focused and explain their rationale.
- Include units, coordinate frames, assumptions, sources, tolerances, and uncertainty for engineering values.
- Add automated tests for implemented behavior, including boundaries and failure cases. Do not add CI or claim tests that do not exist.
- Distinguish analytical, simulated, bench, and physical evidence; report exact configuration and revision.
- Document limitations, risks, and deviations from requirements.
- Do not commit credentials, tokens, keys, generated binaries, or unnecessarily large artifacts.

## Review and phase status

A passing local check does not by itself complete a project phase. Phase completion requires the evidence and review specified in `docs/project-plan.md`. Reviewers should confirm that documentation and public claims match the actual state of the project.

## Suggested contribution flow

1. Open an issue or discussion describing the problem, scope, assumptions, and intended evidence.
2. Make a focused branch and submit a pull request with a concise summary and verification notes.
3. Request review for engineering assumptions and any requirements or decision records affected.
4. Resolve review feedback and retain test/calculation evidence in an appropriate, reviewable form.
