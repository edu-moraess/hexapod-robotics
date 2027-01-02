# MuJoCo integration

## Status

**Integration scaffold only — no robot model or simulation result exists yet.**

MuJoCo is the proposed primary rigid-body physics engine for this project. The repository is the source of truth for model definitions, parameters, scripts, scenarios, and recorded evidence. MuJoCo is a Python-installable software library; this is not a cloud account connection or a hosted simulator session.

The robot's geometry and actuator architecture are still under Phase 1 review. Do not create a definitive MJCF model from placeholder dimensions or treat a schematic as a validated mechanism.

## Planned data flow

1. Mechanical design supplies approved link dimensions, joint axes and limits, masses, centers of mass, inertias, foot geometry, and collision geometry.
2. A model authoring step expresses the selected mechanism in MJCF (MuJoCo's native XML model format). URDF may be retained as an interchange format if useful, but MJCF is the simulation source of truth unless a later decision changes this.
3. Python loads the MJCF with the official `mujoco` package.
4. Deterministic scenarios exercise joint limits, self-collision, ground contact, foothold reachability, static support, and then gait trajectories.
5. Each run records the exact model revision, parameters, software version, scenario, and results. Screenshots or videos are supplementary evidence, not a substitute for numerical checks.

## Repository layout (planned)

- `simulation/mujoco/models/`: reviewed MJCF models, once the mechanical configuration is approved.
- `simulation/mujoco/scenes/`: ground planes and parameterized terrain scenarios.
- `simulation/mujoco/scenarios/`: repeatable validation definitions.
- `simulation/mujoco/results/`: generated output only; keep generated data out of version control unless selected as review evidence.
- `python/`: reusable analysis and control code shared with the simulation.

## Development environment

Python 3.10+ is the intended starting point. Install MuJoCo in a dedicated environment:

```bash
python -m pip install --upgrade pip
python -m pip install mujoco
python -c "import mujoco; print(mujoco.__version__)"
```

The same commands can be run in a Google Colab notebook. For reproducible work, record the Python and MuJoCo versions used by each validated run. A dependency lock or pinned version will be added when the first executable model and runner are introduced.

## Model conventions

- SI units: metres, kilograms, seconds, radians.
- World frame: +x forward, +y left, +z upward.
- Gravity: explicitly set to the scenario's physical value; default terrestrial validation uses -9.81 m/s² along world z.
- Every body and joint must have documented frames, mass, centre of mass, and inertia. Do not invent inertias from visual geometry.
- Joint ranges and actuator force/torque limits must come from approved mechanical and supplier data. Stall torque must not be substituted for continuous torque.
- Include collision geometry and clearances; visual meshes alone do not validate collisions.
- Ground contact parameters and friction must be explicit scenario inputs and sensitivity-tested.
- Use deterministic initial states and fixed simulation settings for comparable candidate A/B/C runs.

## Validation sequence

1. Load and inspect the approved model; verify body tree, joint count, axes, limits, mass, and total centre of mass.
2. Check forward kinematics against an independent analytical/reference implementation.
3. Sweep joint ranges and identify unreachable targets, singularities, and self-collisions.
4. Validate static contact configurations and feasible contact forces before attempting walking.
5. Add terrain scenes for the approved irregular-ground and obstacle envelope.
6. Only then test stance/swing trajectories and candidate gaits, measuring foot slip, body attitude, contact loss, actuator effort, and constraint violations.

## Current blockers

- Candidate A/B/C has not been selected.
- Chassis and link dimensions, actuator envelopes, link masses/inertias, foot geometry, and joint limits are not approved.
- Terrain dimensions, friction range, payload, and speed targets remain open requirements.
- No MJCF robot model, simulation runner, gait controller, or simulation evidence is included at this stage.

The next deliverable is a parameterized model specification tied to the approved Phase 1 mechanical design—not a guessed hexapod model.
