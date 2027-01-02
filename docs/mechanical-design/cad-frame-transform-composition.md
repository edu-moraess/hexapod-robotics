# CAD frame-transform composition and validation

## Purpose

Define and implement the deterministic composition of frame transforms stored in the CAD assembly manifest. The output provides assembly-relative and body-relative rigid transforms for every declared frame.

This is a metadata and mathematics layer. It does not import CAD files, inspect solids, infer missing datums, or claim that a physical assembly exists.

## Transform convention

All transforms use homogeneous 4×4 matrices, active rotations, and column vectors. A point expressed in child-frame coordinates is mapped into parent-frame coordinates by:

`parent\_p = parent\_T\_child × child\_p`

For a frame with parent `P` and child `C`, its manifest translation is expressed in the parent frame and its rotation describes the child orientation relative to the parent. Composition follows:

`assembly_T_child = assembly_T_parent × parent_T_child`

The manifest's assembly-level `rotation_convention` is mandatory and has one of two exact meanings:

| Convention | Definition for column vectors |
|---|---|
| `extrinsic_xyz` | Fixed-axis X, then Y, then Z: `Rz(z) × Ry(y) × Rx(x)` |
| `intrinsic_xyz` | Moving-axis X, then Y′, then Z″: `Rx(x) × Ry(y) × Rz(z)` |

These definitions are explicit in code and tests. They must be reconciled with the native CAD system's export semantics before real assembly data is accepted. A label alone is not evidence that an exporter uses the same convention.

## Units and root frame

- Manifest translations in millimetres are converted to metres; metre values are retained.
- Manifest Euler angles in degrees are converted to radians; radian values are retained.
- The root body frame may have a non-identity pose in the implicit assembly reference frame.
- `assembly_T_frame_m` preserves the full assembly-relative transform.
- `body_T_frame_m` removes the root body's assembly pose, so `body_T_body_m` is identity.
- The implicit assembly reference frame is not a world, ground, or robot navigation frame.

## Implementation

`cad_frame_transforms.py` first calls `validate_manifest`, then composes local transforms along the validated parent hierarchy. It returns, for each frame:
- parent, kind, leg, and joint identity;
- 4×4 assembly-relative and body-relative transforms;
- body-relative origin in metres;
- body-relative 3×3 rotation matrix.

The report is deterministic for a given manifest and independent of the order in which frames appear in the manifest. The CLI is:

```bash
python tools/geometry/cad_frame_transforms.py path/to/assembly_manifest.json --out build/frame_transform_report.json
```

Omit `--out` to print the report to standard output.

## Verification scope

Synthetic unit tests cover:
- identity and body-relative root normalization;
- nested translation and rotation composition;
- assembly-to-body normalization;
- millimetre/degree conversion;
- intrinsic versus extrinsic XYZ behavior;
- rotation orthonormality and proper determinant;
- point transformation;
- frame input-order independence;
- malformed manifest and point rejection.

All fixtures are synthetic and are not Hexapod dimensions or CAD data.

## Limitations and acceptance gate

This implementation does not:
- read STEP, IGES, native CAD, or mesh geometry;
- establish that a frame datum matches a physical joint axis;
- infer or validate CAD exporter axis conventions;
- apply joint motion variables or compute moving-link poses;
- perform collision, clearance, tolerance-stack, mass-property, structural, contact, stability, or dynamic analysis.

Before real CAD integration, obtain a reviewed assembly and confirm the exporter convention with known datum/point pairs or a CAD-side reference calculation. Then compare a small set of independently measured/imported frame transforms against this implementation, with a documented tolerance and source provenance. Until that evidence exists, the module is a tested transform-composition utility, not a CAD import acceptance result.
