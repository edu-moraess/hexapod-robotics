# LC-001 intake gate

## Status and boundary

**Status: software intake gate implemented; no project case is instantiated or approved.**

`tools/geometry/lc001_intake.py` validates the evidence envelope for a six-contact static-stand case. It is deliberately upstream of `frictional_contact_equilibrium_3d.py`. It does not call that solver, calculate contact reactions, validate a real CAD assembly, or establish mechanical or physical feasibility.

The only allowed positive intake status is `READY_FOR_SOLVER_ADAPTER`. This means the intake contract passed and a solver-shaped payload can be constructed; it does not mean the solver was run or that the model is feasible. The CLI exits 0 for this intake-only status and 2 for a blocked or malformed case.

## Input contract

The input JSON has four top-level sections:

- `schema_version`: currently `1.0`.
- `case`: immutable case identity/revision, candidate and configuration revision, explicit `status: released`, owner, independent reviewer, intended claim, and predeclared acceptance criteria.
- `artifacts`: exactly five evidence groups: `case_definition`, `geometry`, `mass_properties`, `gravity`, and `contacts`.
- `model_inputs` and `solver`: mass, CoM, gravity, six contact records, and explicit numerical settings.

Each artifact record requires a package-relative path, SHA-256, source revision, released status, source owner, independent reviewer, review date, `field_mapping_reviewed: true`, and a `covers_fields` list. The bytes are hashed at intake. Paths must be normalized and package-relative. Resolved paths must remain inside the case-package root; path traversal and symlinks resolving outside that root are rejected.

A valid hash proves only that the referenced bytes match the declared digest. It does not prove that values were extracted correctly. The separate `field_mapping_reviewed` assertion and reviewer record are required, and the resulting report explicitly retains this limitation.

The six contacts must each be explicitly active, uniquely identified, have finite point/normal/tangent/friction values, a right-handed orthonormal contact basis (`u × v = n`), and per-contact friction evidence containing source ID, test method, conditions, and revision. Friction evidence source ID and revision must match the released contacts-artifact revision. No contact state, terrain normal, friction value, mass, CoM, or gravity is inferred.

## Fail-closed behavior

Missing, draft, unreviewed, malformed, hash-mismatched, or out-of-package evidence yields `BLOCKED_INPUTS_INCOMPLETE` with field-level blockers. A blocked report never contains a solver payload and always records `solver_invoked: false`.

The adapter payload is constructed only after all intake gates pass. The intake module still does not invoke the solver; a later integration increment must add a separately reviewed adapter and result audit.

## Synthetic test boundary

`tools/geometry/tests/test_lc001_intake.py` uses temporary files and synthetic values solely to exercise the contract. Test fixtures are not robot dimensions, mass properties, terrain measurements, or design proposals. The tests do not create a project LC-001 result.

## Remaining engineering work

This increment does not yet parse or semantically validate the referenced CAD assembly, reconcile the six contact datums against a released CAD/frame manifest, or independently establish the mass-property model. It validates artifact integrity and the declared independent review/mapping record. Those source-specific validators and their evidence must be integrated before treating a real LC-001 package as ready.

The current project disposition remains **BLOCKED — INPUTS INCOMPLETE**. There are no released project geometry, mass/CoM, gravity, contact, or friction inputs. The gate is a software control, not a physical validation result.
