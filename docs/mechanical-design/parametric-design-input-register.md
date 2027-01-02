# Parametric mechanical design input register

## Purpose

This register defines the minimum project-owned inputs needed to replace synthetic geometry with a traceable six-leg design configuration. It is a data contract and intake checklist, not a dimension proposal or a CAD model.

**No numeric project dimensions, joint limits, clearances, materials, masses, actuators, or tolerances are approved by this document.** The companion JSON file is intentionally a template containing `null` values.

## Design layers

1. **Body envelope** — overall dimensions and the body reference frame. The envelope is a screening bound, not a solid.
2. **Leg attachment** — the yaw-axis origin and neutral azimuth for each named leg, expressed in the body frame.
3. **Leg chain** — coxa radial offset, femur length, and tibia length used by the current ideal yaw-pitch-pitch model.
4. **Joint limits** — lower and upper mechanical limits for yaw, hip, and knee. These must come from mechanism constraints, actuator/transmission limits, cable routing, and a reviewed design decision.
5. **Foot datum** — the contact point relative to the terminal leg frame. The current point-foot FK model does not yet consume a CAD foot solid; the datum is recorded for future integration.
6. **Evidence/provenance** — source document or CAD datum, revision, owner, and review status for every populated value.

## Coordinate convention

- Lengths are metres; angles are radians in the analysis configuration.
- Body coordinates follow the existing analytical FK convention: X/Y lie in the body plane and +Z is upward.
- Each leg's attachment `azimuth_rad` is its neutral radial direction in the body XY plane.
- Joint coordinates are yaw, hip, and knee in that order, with positive signs governed by the right-hand rule and the analytical FK contract.
- Do not mirror right-side legs by assumption. Record each attachment explicitly and reconcile it against CAD.

## Status and provenance policy

Every parameter begins as `null` in the template. Replace it only when supported by one of:
- a dimensioned and revision-controlled CAD datum;
- a cited component drawing/specification;
- a measurement with method, instrument, and uncertainty;
- an explicit engineering decision recorded with owner and rationale.

A value without evidence remains pending. Do not use placeholder numbers to obtain a passing reconciliation. A complete numeric file is still a design proposal until independently reviewed.

## Required review sequence

1. Freeze the body reference frame and body envelope definition.
2. Populate six yaw-axis attachment origins and neutral azimuths from the assembly.
3. Populate coxa/femur/tibia effective pivot-to-pivot lengths, not cosmetic outer lengths.
4. Define joint hard-stops and software operating limits separately when both are known.
5. Record the foot contact datum and any offset between ankle/joint and ground contact.
6. Reconcile all 18 CAD joint origins and signed axes against analytical FK.
7. Review collision proxies against actual component envelopes and record exclusions/clearances.
8. Only then use the configuration for workspace, trajectory, or collision acceptance claims.

## What this register does not decide

It does not choose dimensions, materials, actuators, gear ratios, bearings, fasteners, battery, sensors, manufacturing process, or gait. It does not establish strength, stability, torque, speed, thermal limits, power, tolerance stack, or manufacturability.

## Companion template

Start from [design-parameters.template.json](../../config/mechanical-design/design-parameters.template.json). It is intentionally incomplete. The template is not a valid analysis input until all required fields have been populated and reviewed.
