# Single-leg geometry screening tool

## Purpose

A dependency-free analytical screening tool for the working Candidate C yaw-pitch-pitch leg. It samples joint-space limits, exports nominal point-foot workspace samples, calculates axis-aligned workspace bounds, and reports a dimensionless Jacobian-determinant indicator for proximity to kinematic singularity. Forward and inverse kinematics are unit-tested.

## Configuration

The JSON input schema is shown below. All values are placeholders for schema illustration only; they are not project dimensions and must not be used as a robot design.

```json
{
  "attachment": {"x": 0.0, "y": 0.0, "z": 0.0, "azimuth_rad": 0.0},
  "leg": {
    "coxa_offset_m": 0.0,
    "femur_length_m": 0.1,
    "tibia_length_m": 0.1,
    "joint_limits_rad": {
      "yaw": [-1.0, 1.0],
      "hip": [-0.8, 0.8],
      "knee": [-2.0, 2.0]
    }
  },
  "sampling": {"yaw": 21, "hip": 31, "knee": 31}
}
```

The configuration represents one leg in the body frame. A six-leg assembly requires six attachment transforms and a whole-body collision/contact model.

## Run

```bash
python tools/geometry/hexapod_workspace.py --config path/to/leg_geometry.json --out build/workspace_samples.csv --summary build/workspace_summary.json
python tools/geometry/trajectory_reachability.py --config path/to/world_trajectory.json --out build/world_trajectory_report.json
python tools/geometry/run_tests.py
```

No third-party Python packages are required. Run the test suite from the repository root with `python tools/geometry/run_tests.py`; the runner configures the module search path so tests work without manually setting `PYTHONPATH`.

## Model

For body-frame yaw-axis location (bx, by, bz), neutral azimuth alpha, coxa offset c, femur Lf, tibia Lt, and joint coordinates (q0, q1, q2):

```text
rho = c + Lf*cos(q1) + Lt*cos(q1+q2)
x = bx + rho*cos(alpha+q0)
y = by + rho*sin(alpha+q0)
z = bz - Lf*sin(q1) - Lt*sin(q1+q2)
```

Inverse kinematics uses u = hypot(x-bx, y-by)-c, v = bz-z, D² = u²+v², and cos(q2) = (D²-Lf²-Lt²)/(2LfLt). Both knee branches are checked against joint limits and verified by forward-kinematics residual.

The dimensionless manipulability indicator is |rho * Lf * Lt * sin(q2)| / (Lf + Lt)^3. It is a normalized determinant magnitude for this ideal 3R point-foot mapping, not a complete condition-number or force-transmission assessment.

## World-frame sampled trajectory extension

The `trajectory_reachability.py` utility accepts six world-frame foot targets and a world-frame body pose at each strictly increasing timestamp. It applies the declared Z-Y-X rotation convention, transforms targets into the body frame, and evaluates the existing per-leg inverse kinematics.

See [world-frame trajectory screening](../../docs/mechanical-design/world-frame-trajectory-screening.md) for the input contract, coordinate convention, output interpretation, and limitations. Only supplied samples are evaluated. A discrete dynamic-programming selector chooses a minimum-travel IK candidate sequence per leg and reports sampled joint velocity/acceleration; it does not establish between-sample feasibility or apply actuator limits. Collisions, contact forces, stability, and actuator feasibility remain outside scope.

## 3D frictional contact static-equilibrium candidate

The `frictional_contact_equilibrium_3d.py` module evaluates static force and moment balance for three to six explicitly supplied active point contacts. It uses per-contact world-frame normal/tangent bases, unilateral normal reactions, and a conservative eight-facet inscribed approximation of the Coulomb friction cone. The minimum-norm solution is computed by Dykstra projections onto the equilibrium affine space and linear inequality half-spaces; the result reports feasibility, inequality, step, and projection-optimality checks. Equality inconsistency can establish mathematical infeasibility; failure to converge on the inequality intersection returns `SOLVER_INDETERMINATE`, not a guessed infeasibility result.

Input requires explicit mass, centre of mass, gravity vector, all contact frames and friction coefficients, provenance source/revision, and positive solver tolerances. No physical defaults are injected. The command-line interface accepts a JSON input via `--input` and optionally writes `--output`.

See [3D frictional contact static equilibrium](../../docs/mechanical-design/three-dimensional-frictional-contact-equilibrium.md) for equations, input/result contract, verification gates, and limitations. Synthetic unit tests are in `tests/test_frictional_contact_equilibrium_3d.py`. This is an implementation candidate pending execution in Colab; it does not provide project-specific load results or physical validation.

## Limitations

The tools do not establish collision-free workspace, whole-body stance/swing feasibility, contact-force feasibility, friction, support margin, dynamic stability, actuator torque/speed/current/thermal limits, power, battery sizing, structural deflection, backlash, or manufacturing tolerance. Joint-grid sampling can miss narrow reachable regions. Point-foot geometry omits the actual foot/contact offset and must be replaced with CAD-derived transforms before final validation.

## Evidence status

No project geometry configuration is committed by these tools. No workspace result or performance claim is made. Synthetic test fixtures are explicitly non-project values. Phase 1 remains open.

## Sampled inter-leg collision screening

`collision_screening.py` consumes selected joint angles from the world-frame trajectory report and approximates coxa, femur, and tibia links as capsules with explicit caller-supplied radii. It checks link pairs belonging to different legs at the supplied samples. It does not model same-leg self-collision, the body, actuators, cables, feet, ground, or collisions between samples. Placeholder radii in examples are not robot dimensions.

See [sampled inter-leg collision screening](../../docs/mechanical-design/sampled-inter-leg-collision-screening.md) for the input contract, collision criterion, interpretation, and limitations.

## Non-adjacent intra-leg self-collision screening

`intra_leg_collision_screening.py` checks the non-adjacent coxa/tibia capsule pair within each leg at supplied trajectory samples. Adjacent link pairs are excluded because their capsules meet at designed joints. Radii remain caller-supplied; no project dimensions are assumed.

See [sampled intra-leg self-collision screening](../../docs/mechanical-design/sampled-intra-leg-self-collision-screening.md) for the criterion, input contract, and limitations.

## Sampled leg-link versus body-envelope screening

`body_envelope_collision_screening.py` screens selected leg-link capsules against a caller-supplied body-frame axis-aligned bounding box. Femur and tibia are checked by default; coxa is excluded because its attachment may intentionally intersect the body boundary. The box and link radii are placeholders until derived from CAD or measurements.

See [sampled body-envelope collision screening](../../docs/mechanical-design/sampled-body-envelope-collision-screening.md) for the distance criterion, input contract, and limitations.


## CAD assembly manifest metadata validation

`cad_manifest.py` validates a future CAD assembly manifest's source provenance, explicit units, frame hierarchy, component references, and pair-specific collision rules. It supports draft and released states; released manifests require six leg roots, 18 joint-axis frames, six foot-contact frames, and coxa/femur/tibia/foot component records for every leg.

This is metadata validation only. It does not import CAD, inspect solids, calculate clearances/collisions, or establish physical feasibility. Synthetic fixtures in its unit tests are not project dimensions or geometry.

See [CAD manifest metadata validator](../../docs/mechanical-design/cad-manifest-metadata-validator.md) and [CAD geometry handoff contract](../../docs/mechanical-design/cad-geometry-handoff-and-collision-contract.md).


## CAD frame-transform composition

`cad_frame_transforms.py` validates the CAD manifest and composes every frame's local rigid transform into assembly-relative and body-relative 4×4 transforms. It normalizes millimetres/degrees to metres/radians and applies the manifest's explicit `intrinsic_xyz` or `extrinsic_xyz` convention. The body-relative transform of the root body is identity; its assembly-relative pose remains available separately.

Run:

```bash
python tools/geometry/cad_frame_transforms.py path/to/assembly_manifest.json --out build/frame_transform_report.json
```

This computes static datum-frame transforms only. It does not import CAD solids, apply joint motion, or verify that a CAD exporter uses the declared convention. Real CAD data must be reconciled against independent reference points before acceptance.

See [CAD frame-transform composition and validation](../../docs/mechanical-design/cad-frame-transform-composition.md).


## Kinematic joint-axis frame composition

`kinematic_joint_axes.py` requires an explicit `axis_vector` on each of the 18 joint-axis frames. Each vector is expressed in its own joint frame, normalized, and transformed into body coordinates using the composed CAD frame rotation. Positive motion follows the right-hand rule; the vector sign is significant.

Run:

```bash
python tools/geometry/kinematic_joint_axes.py path/to/assembly_manifest.json --out build/kinematic_joint_axes.json
```

The source CAD datum, axis origin, direction, and positive joint sign must be independently reconciled before real CAD data is accepted. The utility does not infer axes from solids, apply joint motion, or automatically prove consistency with the analytical FK/IK equations.

See [kinematic joint-axis frame contract](../../docs/mechanical-design/kinematic-joint-axis-frame-contract.md).


## Analytical joint-axis reference from FK

`kinematic_axis_reference.py` derives the yaw, hip, and knee axis origins and body-frame directions implied by the existing ideal 3R forward-kinematics equations for one leg. It uses caller-supplied `LegGeometry` and joint coordinates; it introduces no project dimensions. The hip/knee axes rotate with yaw, and the knee origin moves with hip angle.

The tests independently check the rigid-axis derivative identity against finite differences of forward kinematics for all three joints. This validates mathematical consistency of the current equations, not correspondence with physical CAD.

See [analytical joint-axis reference](../../docs/mechanical-design/analytical-joint-axis-reference.md).

## Analytical-to-CAD joint-axis reconciliation

`kinematic_axis_reconciliation.py` compares the 18 analytical neutral-pose yaw/hip/knee axes with the explicit CAD-manifest axes and origins in the body frame. It requires six caller-supplied `LegGeometry.from_dict` configurations and explicit positive origin/angle tolerances. Direction comparison is signed under the right-hand rule, so an axis reversal is reported as a 180-degree discrepancy.

Run:

```bash
python tools/geometry/kinematic_axis_reconciliation.py assembly_manifest.json six_leg_geometry.json \
  --origin-tolerance-m 0.0001 --axis-tolerance-rad 0.001 \
  --out build/axis_reconciliation.json
```

The tolerance values above illustrate syntax only; they are not project-approved acceptance limits. The tool compares analytical equations with caller-supplied manifest metadata. It does not import CAD solids or prove physical alignment or feasibility.

See [analytical-to-CAD joint-axis reconciliation](../../docs/mechanical-design/analytical-cad-axis-reconciliation.md).


## Parametric mechanical-design input register

`config/mechanical-design/design-parameters.template.json` is an intentionally unpopulated six-leg input template. It separates body envelope, per-leg attachment datums, effective link lengths, joint limits, foot-contact offsets, and provenance. All unresolved numeric values are `null`; do not replace them with guessed values to make analysis run.

See [parametric mechanical design input register](../../docs/mechanical-design/parametric-design-input-register.md). The template is an intake artifact, not an approved design or valid analysis configuration.


## Released design-parameter validation

`design_parameters.py` validates the six-leg parameter register before it can feed analytical geometry. Analysis mode requires `status: released`, complete finite values, positive body-envelope/link dimensions, non-negative coxa offsets, ordered joint intervals, an empty unresolved-items list, and source/review provenance. It then adapts each leg to the existing `LegGeometry.from_dict` input shape.

Run:

```bash
python tools/geometry/design_parameters.py config/mechanical-design/design-parameters.json \
  --geometry-out build/leg-geometry.json \
  --report-out build/design-parameter-validation.json
```

The committed `design-parameters.template.json` is intentionally `draft` with null values and must be rejected by analysis mode. Tests use explicitly synthetic fixture values only. Validation is data-contract checking, not CAD import, physical feasibility, or approval of dimensions. Foot-contact offsets are recorded but are not yet consumed by the point-foot FK model.


## Multi-contact vertical static equilibrium

`multi_contact_vertical_equilibrium.py` evaluates vertical force and moment balance for three to six point contacts on one common horizontal plane. For redundant contact sets, it selects the feasible nonnegative reaction vector with minimum Euclidean norm of normalized reactions. This is an explicit mathematical load-sharing convention, not a substitute for measured or modeled compliance/stiffness.

Run:

```bash
python tools/geometry/multi_contact_vertical_equilibrium.py \
  --config path/to/contact_case.json \
  --out build/contact_equilibrium.json
```

The model rejects contact geometry without a two-dimensional support polygon and rejects CoM projections outside the feasible support region. It does not model tangential forces, friction, slopes, compliance, dynamics, joint torques or actuator limits. Inputs and fixtures must be explicitly sourced; synthetic tests are not project geometry.

See [multi-contact vertical static equilibrium](../../docs/mechanical-design/multi-contact-vertical-equilibrium.md) for the load-sharing objective, equations, contract and limitations.
