# CAD geometry handoff and collision-model contract

## Purpose

Define the minimum evidence and data contract required before replacing the current capsule/AABB collision approximations with CAD-derived geometry.

This document is an integration gate, not a claim that a CAD model exists. No project dimensions, clearances, materials, masses, or component selections are approved by this contract.

## Current baseline

The current geometry tools use:
- idealized yaw-pitch-pitch leg kinematics;
- caller-supplied link capsule radii;
- a caller-supplied body-frame AABB;
- sampled trajectory configurations.

These are software screening abstractions. They are not a substitute for the robot assembly, component envelopes, or continuous collision analysis.

## Required source package

A CAD handoff must identify all of the following:

| Field | Requirement |
|---|---|
| Project/revision | Stable assembly identifier and revision |
| Native source | Native CAD project or assembly, retained as the authoritative editable source |
| Neutral exchange | STEP preferred for solid/assembly exchange; mesh exports are supplementary |
| Units | Explicit length, angle, and mass units; no implicit unit assumptions |
| Coordinate frames | Named body, leg-root, joint, and foot frames with documented transforms |
| Assembly structure | Component names, instance identifiers, parent-child relationships |
| Provenance | Source author/owner, export timestamp, source revision, and file checksum |
| Configuration | Suppressed/active components and any motion or assembly configuration used for export |

A mesh-only package is insufficient as the authoritative engineering source because it may lose assembly structure, analytic surfaces, units, and component identity.

## Minimum assembly coverage

The collision assembly should include, when designed:
- central body and structural covers;
- coxa, femur, tibia, and foot solids;
- joint brackets, bearings, shafts, and fasteners;
- actuator housings and transmission envelopes;
- sensor housings and mounting hardware;
- cable, hose, and connector envelopes where their routing is defined;
- any guards or external structures that occupy physical space.

An omitted component must be listed explicitly with its reason and the stage at which it will be added. “Not modeled” must never be interpreted as “collision-free”.

## Coordinate-frame contract

Every exported component must be traceable to a named assembly frame. At minimum:
- one documented body reference frame;
- one attachment frame for each of the six leg roots;
- joint-axis frames for each modeled degree of freedom;
- a foot/contact reference frame for each leg.

For each transform, record the parent frame, child frame, translation, rotation convention, units, and source datum. The CAD frame convention must be reconciled against the existing Python geometry convention before any CAD-derived result is accepted. Do not silently rotate, mirror, or rescale geometry to make an import appear aligned.

## Collision representation and pair policy

The first CAD integration should preserve component identity and support two representations:
1. exact or tessellated CAD solids for detailed interference review;
2. simplified collision proxies for repeatable automated screening.

Each proxy must record its source component/revision and approximation method. A proxy must not be presented as the physical component itself.

Collision pairs must be classified as:
- **prohibited** — unintended solid overlap or insufficient specified clearance;
- **intentional interface** — designed joint, bearing, fastener, or mounting contact, with the interface identified;
- **excluded by rule** — omitted for a documented reason, owner, and review date.

Do not globally suppress all adjacent links or all components belonging to one leg. Exclusions must be pair-specific and justified by the assembly design.

## Clearances and tolerances

Clearance requirements must come from a documented design requirement, component specification, tolerance stack, or engineering decision. They must not be invented to make a test pass.

For every evaluated clearance, preserve:
- nominal separation;
- required minimum separation;
- relevant manufacturing/assembly tolerances;
- uncertainty or measurement source;
- whether the check is static, sampled-motion, or continuous-motion.

If tolerance data is not available, report geometric nominal separation only and mark the acceptance decision as unresolved.

## Import and model-quality checks

Before running collision checks, verify and record:
1. all expected components and instances are present;
2. units and scale are explicit and consistent;
3. no component has an unexplained transform, mirror, or scale;
4. assembly hierarchy and frame names are preserved;
5. solids are valid for the selected CAD kernel or exchange reader;
6. duplicate, missing, or zero-volume bodies are identified;
7. intended interfaces and collision exclusions are enumerated;
8. source revision and checksums are recorded;
9. a visual assembly review confirms orientation and placement;
10. the CAD-derived link/joint datums agree with the kinematic model within a documented tolerance.

A failed or incomplete import must produce an incomplete result, never a collision-free result.

## Acceptance gates for CAD-derived collision evidence

CAD-derived collision evidence is acceptable only when:
- the authoritative source and revision are identified;
- all required components for the stated scope are accounted for;
- coordinate frames and units are reconciled;
- proxy generation is reproducible and traceable;
- pair exclusions and intentional interfaces are reviewed;
- clearance criteria are sourced and documented;
- automated checks are tested against known positive and negative fixtures;
- the report names omitted components and motion intervals not evaluated.

Passing these gates validates only the stated geometric scope. It does not establish structural strength, actuator capability, contact feasibility, stability, dynamic performance, or physical safety.

## Current unresolved inputs

| Input | Status |
|---|---|
| Native CAD assembly and revision | Not supplied |
| Body and leg dimensions | Not approved |
| Joint and attachment datums | Not frozen |
| Actuator and transmission envelopes | Not selected |
| Foot/contact geometry | Not defined |
| Cable and sensor routing | Not defined |
| Manufacturing and assembly tolerances | Not specified |
| Required operating clearances | Not specified |
| CAD-derived mass properties | Not available |

## Next implementation step

Once a reviewed CAD package is available, build a deterministic importer/manifest layer that maps CAD component identifiers to the existing six-leg kinematic model. Validate units, transforms, component coverage, and source provenance before implementing CAD-solid collision queries.

Until then, retain the current capsule/AABB tools as explicitly approximate screening utilities. Phase 1 remains in progress.
