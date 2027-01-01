# CAD manifest metadata validator

## Purpose

`tools/geometry/cad_manifest.py` validates a JSON manifest describing the provenance, units, coordinate-frame hierarchy, component identities, and pair-specific collision rules for a future CAD assembly.

It is deliberately a metadata gate. It does not import STEP/native CAD files, inspect solids, calculate collision distances, establish clearances, or prove physical feasibility.

## Manifest contract

The top-level fields are:
- `schema_version`: currently `1.0`;
- `status`: `draft` or `released`;
- `assembly`: stable ID/revision, source file/format/SHA256, and explicit length/angle/mass units;
- `frames`: named frames with kind, parent, optional leg/joint identity, translation, and XYZ Euler rotation;
- `components`: stable component ID, role, source assembly instance, frame reference, and optional leg identity;
- `collision_pair_rules`: pair-specific classification and rationale.

Supported length units are metres and millimetres; angle units are radians and degrees; mass units are kilograms and grams. Transforms are metadata in the declared assembly units. The XYZ Euler convention must be documented by the CAD exporter/assembly owner and reconciled with the kinematic model before geometric use.

A released manifest requires one root body frame, six leg-root frames, 18 joint-axis frames, six foot-contact frames, and at least one coxa, femur, tibia, and foot component assigned to each leg. A draft can be structurally valid while reporting missing release requirements.

## Run

```bash
python tools/geometry/cad_manifest.py path/to/assembly_manifest.json
python tools/geometry/cad_manifest.py path/to/assembly_manifest.json --verify-source
python tools/geometry/run_tests.py
```

With `--verify-source`, the source file is resolved relative to the manifest directory and its SHA256 is checked. The source file is never modified.

## Validation semantics

- Invalid structure, duplicate identifiers, unknown references, cycles, non-finite transforms, unsupported units, or malformed hashes fail with exit code 2.
- A valid draft returns `valid: true` and lists missing release requirements.
- A released manifest is rejected if required frame/component coverage is missing.
- `release_ready` means only that metadata requirements pass. It does not mean the CAD is complete, geometrically valid, collision-free, dimensionally correct, or physically feasible.

## Evidence and limitations

Unit tests use synthetic in-memory fixtures named as such. They are not project geometry and are not committed as an assembly manifest. No CAD source or dimensions are currently available or approved.
