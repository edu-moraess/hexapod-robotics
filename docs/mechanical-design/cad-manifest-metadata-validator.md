# CAD manifest metadata validator

## Purpose

`tools/geometry/cad_manifest.py` validates a JSON manifest describing the provenance, units, coordinate-frame hierarchy, component identities, and pair-specific collision rules for a future CAD assembly.

It is deliberately a metadata gate. It does not import STEP/native CAD files, inspect solids, calculate collision distances, establish clearances, or prove physical feasibility.

## Manifest contract

The top-level fields are:
- `schema_version`: currently `1.0`;
- `status`: `draft` or `released`;
- `assembly`: stable ID/revision, source file/format/SHA256, explicit length/angle/mass units, and `rotation_convention` (`intrinsic_xyz` or `extrinsic_xyz`);
- `frames`: named frames with kind, parent, optional leg/joint identity, translation, and XYZ Euler rotation;
- `components`: stable component ID, role, source assembly instance, frame reference, and optional leg identity;
- `collision_pair_rules`: pair-specific classification and rationale. `excluded_by_rule` additionally requires an owner and a valid ISO `review_date`; `intentional_interface` requires an `interface_id`. Duplicate component pairs are rejected regardless of pair ordering.

Supported length units are metres and millimetres; angle units are radians and degrees; mass units are kilograms and grams. Transforms are metadata in the declared assembly units. The XYZ Euler convention is mandatory metadata. The importer must interpret `rotation_xyz` using the declared `rotation_convention`; the selected convention must still be reconciled with the CAD exporter and kinematic model before geometric use.

A released manifest requires one root body frame, six leg-root frames, 18 joint-axis frames, six foot-contact frames, and at least one coxa, femur, tibia, and foot component assigned to each leg. The required parent chain is `body -> leg_root -> yaw -> hip -> knee -> foot_contact`; each leg-root must attach to the body. Semantic frame identities must be unique per leg and joint. Component leg identity must agree with the referenced frame. A draft can be structurally valid while reporting missing release requirements.

## Run

```bash
python tools/geometry/cad_manifest.py path/to/assembly_manifest.json
python tools/geometry/cad_manifest.py path/to/assembly_manifest.json --verify-source
python tools/geometry/run_tests.py
```

With `--verify-source`, the source file is resolved relative to the manifest directory and its SHA256 is checked. The source file is never modified.

## Validation semantics

- Invalid structure, duplicate identifiers or semantic frames, unknown references, invalid parent chains, cycles, non-finite transforms, unsupported units, malformed hashes, and invalid collision governance metadata fail with exit code 2. Unexpected JSON value types are reported as manifest errors rather than leaking type errors.
- A valid draft returns `valid: true` and lists missing release requirements.
- A released manifest is rejected if required frame/component coverage is missing.
- `release_ready` means only that metadata requirements pass. It does not mean the CAD is complete, geometrically valid, collision-free, dimensionally correct, or physically feasible.

## Evidence and limitations

Unit tests use synthetic in-memory fixtures named as such. They are not project geometry and are not committed as an assembly manifest. No CAD source or dimensions are currently available or approved.
