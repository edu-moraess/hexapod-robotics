# CAD Semantic Validation Gate

## Purpose and claim boundary

The gate reconciles a released engineering CAD manifest with a separately
produced semantic inventory. It is a metadata/evidence gate, not a CAD kernel
or solid-geometry validator.

A `PASS` means that:
- the released manifest is structurally complete;
- the referenced CAD source exists inside the declared package and its bytes
  match the manifest SHA-256;
- the inventory identifies the same assembly, revision, source file, format,
  and source hash;
- the inventory's complete frame and component records match the manifest;
- extraction method/version and independent review evidence are present; and
- the existing frame-transform and joint-axis metadata evaluators accept the
  manifest, resolving six legs and 18 joint axes.

A `PASS` does **not** prove that the inventory truthfully represents the CAD
solids, that the CAD file is geometrically correct, or that the robot is
manufacturable or physically feasible. The tool does not parse STEP, IGES,
FCStd, or SolidWorks files. It does not calculate mass properties, collision
clearances, tolerance stacks, loads, actuator sizing, or dynamics. It never
invokes the LC-001 solver.

## Inputs

### Engineering manifest

The existing `cad_manifest.py` schema is the expected engineering definition.
For this gate it must be `status: released` and satisfy all release
requirements. Each joint-axis frame must also contain an explicit
`axis_vector` accepted by `kinematic_joint_axes.py`.

### CAD semantic inventory

JSON schema identifier: `cad_semantic_inventory/1.0`.

Required top-level fields:

- `schema_version`: `"1.0"`
- `schema`: `"cad_semantic_inventory/1.0"`
- `assembly`: `id`, `revision`, and `source` with `file`, `format`,
  and `sha256`
- `extraction`: `mode` (`automated` or `manual_reviewed`), `tool`,
  `tool_version`, `adapter`, `adapter_version`, `record_id`,
  `source_sha256`, and either `execution_record` (automated) or
  `manual_method` (manual_reviewed)
- `semantic_snapshot`: complete `frames` and `components` arrays. Each
  record must preserve every field in the corresponding manifest record.
- `review`: `source_owner`, `independent_reviewer`, `review_date`
  (canonical YYYY-MM-DD), `field_mapping_reviewed: true`, and
  `review_record`.

The snapshot must include stable IDs, instance paths, role assignments,
parent/frame associations, transforms, units/conventions represented by the
manifest, and joint-axis vectors. The implementation compares the complete
frame/component records, not only their IDs. Arrays are order-independent;
record contents are not.

### Extraction evidence

For `automated`, `execution_record` must identify the extraction execution
(e.g. a durable report ID/path and tool invocation metadata). For
`manual_reviewed`, `manual_method` must describe the controlled inspection
and transcription procedure. The validator checks that these evidence fields
exist; an independent reviewer remains responsible for verifying their
authenticity and technical adequacy.

Do not label a hand-authored copy of the manifest as an automated CAD
extraction. A copied fixture is not an acceptable project inventory.

## Invocation

From `tools/geometry` with the repository root/package arranged so the CAD
source path in the manifest resolves beneath `--package-root`:

```bash
python cad_semantic_validation.py \
  --manifest /path/to/cad-manifest.json \
  --inventory /path/to/cad-semantic-inventory.json \
  --package-root /path/to/cad-package \
  --output /path/to/cad-semantic-report.json
```

Exit codes:
- `0`: PASS
- `2`: malformed input, unsafe/missing file, or invalid manifest
- `3`: BLOCKED due to incomplete review/extraction evidence or non-released
  manifest
- `4`: MISMATCH between source/assembly/semantic records

If both mismatch and evidence blockers exist, the report prioritizes
`MISMATCH` while retaining both lists.

## Security and determinism

- Source paths must be relative, must not contain traversal, and must resolve
  inside the package root.
- The source SHA-256 is recomputed from file bytes; metadata is not trusted.
- Non-finite JSON numbers are rejected during canonical comparison.
- Inventory frame/component order does not affect the result.
- Unknown extraction modes fail closed.
- Reports explicitly state `solver_invoked: false` and
  `physical_feasibility_claimed: false`.

## Synthetic tests

Unit tests use a deliberately synthetic manifest and fake source bytes marked
TEST-ONLY. They test software behavior only. They do not constitute a CAD
inventory, project evidence, or approval of any robot dimensions.

## Remaining engineering work

1. Select the actual CAD authoring/export tool and supported assembly format.
2. Implement and version a real extraction adapter using the relevant CAD
   application/API or a validated export pipeline.
3. Produce an inventory from the actual released CAD source.
4. Independently review component identity, datums, parent-child relations,
   axis directions/signs, contact associations, and source-to-inventory
   traceability.
5. Run this gate on that evidence package.
6. Only after semantic reconciliation, address geometric solid validation,
   mass properties, collision/clearance, and LC-001 input integration as
   separate gates.

Until those steps are complete, the project remains blocked from claiming
real CAD semantic validation or physical feasibility.
