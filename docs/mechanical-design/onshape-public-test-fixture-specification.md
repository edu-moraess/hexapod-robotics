# Onshape Public TEST-ONLY Fixture Specification

**Document ID:** HR-MECH-CAD-FIX-001  
**Stage:** 1.12B — Public synthetic fixture preparation  
**Status:** SPECIFICATION — NOT YET CREATED IN ONSHAPE  
**Parent protocol:** onshape-read-only-api-poc-protocol.md  
**Classification:** Deliberately public, synthetic conformance fixture only

## 1. Purpose and boundary

This document defines the only CAD assembly authorized for the initial Onshape Free POC. It exists to exercise API observation and evidence-integrity contracts, not to represent the Hexapod Robotics design.

The project owner has accepted public visibility. Other Onshape users may view or copy this fixture. It must therefore contain only generic primitives, arbitrary dimensions, and artificial test transforms.

**Prohibited content:** any real Hexapod dimensions, link lengths, joint limits, actuator choices, masses, materials, component geometry, tolerances, load cases, packaging constraints, or design decisions. Do not reuse the fixture as a robot subassembly or import it into the engineering manifest.

## 2. Document and naming

- Document title: HR-PUBLIC-POC-TEST-ONLY
- Top-level assembly: ASM_PUBLIC_POC_TEST_ONLY
- Units: millimetres and degrees in the CAD authoring UI; preserve native API units and record conversions.
- Every part and subassembly name must begin with TEST_ONLY_.
- Add a document description: Synthetic API conformance fixture. Not robot CAD. Public by design.
- Create a named immutable Version after independent visual inspection. All extraction reads must pin that Version or its exact Microversion.

## 3. Synthetic component set

Use simple primitives only; values below are arbitrary fixture dimensions, not robot specifications.

| ID | Part | Synthetic geometry | Purpose |
|---|---|---|---|
| FIX-P01 | TEST_ONLY_BLOCK_A | 20 × 20 × 20 mm cube | Basic solid and occurrence |
| FIX-P02 | TEST_ONLY_BLOCK_B | 12 × 18 × 24 mm rectangular prism | Distinct definition |
| FIX-P03 | TEST_ONLY_ROD | 8 mm diameter × 40 mm cylinder | Axis/connector reference |
| FIX-P04 | TEST_ONLY_SURFACE | Simple planar surface, if supported | Solid/non-solid distinction |

No material, density, mass, or physical property assignment is required. If the CAD system assigns defaults, do not interpret them as engineering data.

## 4. Assembly fixture matrix

| Fixture | Construction | Independently recorded expected result |
|---|---|---|
| POC-F01 | Insert FIX-P01 once at identity | One occurrence, identity placement |
| POC-F02 | Insert FIX-P01 twice at distinct placements; second translated +60 mm on X | Two unique occurrence IDs, same definition, different transforms |
| POC-F03 | Place FIX-P02 and FIX-P03 in a child subassembly; insert child into top-level assembly | Stable parent/child occurrence path |
| POC-F04 | Add an explicit revolute mate between two named mate connectors on synthetic parts | Native revolute mate, both connector IDs, axis and frames |
| POC-F05 | Add an explicit slider mate between two named mate connectors | Native slider mate, both connector IDs, axis and frames |
| POC-F06 | Author two mate connectors with non-identity orientation; use +90° rotation around a principal axis | Extracted connector frame agrees with independently recorded basis-vector mapping |
| POC-F07 | Suppress one occurrence if supported | Suppression state distinct from absence |
| POC-F08 | Hide one occurrence without suppressing it | Visibility state distinct from suppression |
| POC-F09 | Optional linked document/version reference, only if it can be created without external proprietary data | Dependency identity and exact version, or explicit unsupported result |
| POC-F10 | Include a solid and optional non-solid surface | Geometry type distinction, or explicit unsupported result |

If a fixture operation is unavailable in the current Onshape UI or API, record it as unsupported; do not approximate the expected semantics by renaming a different feature.

## 5. Independent expected-results record

Before API extraction, create a separate expected-results table containing:

- fixture ID;
- component/occurrence labels as visible in the UI;
- expected definition-to-occurrence relationships;
- expected parent-child paths;
- expected mate type and both connector identities;
- expected connector origins and basis vectors;
- expected transform direction and composition;
- suppression and visibility state;
- known limitations and UI evidence reference.

The expected-results record must be reviewed from the CAD UI and must not be generated from the API output. Keep this record separate from the normalized observation and raw API responses.

## 6. Construction and qualification sequence

1. Create the public document with the exact title and description above.
2. Create only the synthetic parts listed in Section 3.
3. Build the top-level and nested assemblies in Section 4.
4. Add the explicit mates and connector orientations.
5. Apply the repeated-instance placements, suppression, and visibility states.
6. Inspect the full assembly tree and each mate in the UI.
7. Record independent expected values before API extraction.
8. Create an immutable Version and record its ID.
9. Re-open the document and verify the named Version is still available.
10. Stop and request review if any real robot design data has entered the document.

## 7. Acceptance criteria

The fixture is ready for API POC only when:

- all created objects are synthetic and prefixed TEST_ONLY_;
- the public document description clearly states its test-only purpose;
- POC-F01 through POC-F08 are either implemented or explicitly marked unsupported with rationale;
- POC-F09 and POC-F10 have explicit implemented/unsupported dispositions;
- independent expected results exist and are reviewed;
- immutable Version/Microversion identity is recorded;
- no real robot design information is present.

A visually complete fixture does not establish API extraction correctness. API conformance remains governed by the parent POC protocol.

## 8. Claim boundary

This fixture can support software/API conformance and evidence-integrity experiments only. It does not validate robot geometry, kinematics, structural strength, stability, manufacturability, actuator sizing, or physical feasibility.
