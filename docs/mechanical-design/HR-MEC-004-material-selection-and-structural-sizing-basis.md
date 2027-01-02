# HR-MEC-004 — Material Selection and Preliminary Structural Sizing Basis

**Revision:** 0.1-draft  
**Date:** 2027-01-02  
**Status:** Proposed engineering method and decision framework. No material, section, fastener, structural rating, safety factor, or dimension is approved. No structural calculation or FEA result is claimed by this document.

## 1. Purpose and boundary

Establish a controlled method for selecting materials and sizing the load-bearing structure of the hexapod after geometry and load inputs are released.

This document addresses:
- material and process qualification;
- structural load paths and component failure modes;
- analytical sizing methods and their applicability;
- joints, fasteners, bearings, shafts, and interfaces;
- stiffness, stability, fatigue, impact, thermal and environmental considerations;
- finite-element analysis (FEA) quality controls;
- structural evidence, review, and release gates.

It does **not** repeat the load-case intake or joint-torque formulation. Those remain governed by:
- [Mechanical Load-Case Input Register](load-case-input-register.md);
- [Preliminary Torque and Load Analysis](torque-analysis.md);
- [Preliminary Stability and Locomotion Analysis](stability-preliminary-analysis.md).

The working mechanical reference remains Candidate C (yaw-pitch-pitch, 18 actuated DOF), not a released or frozen architecture. Candidates A and B remain alternatives until the Phase 1 decision gate.

## 2. Governing inputs

No structural sizing result may be accepted until the following inputs are tied to a controlled configuration:

1. Released geometry and datums from HR-MEC-003, including link sections, bracket geometry, joint supports, fastener interfaces, and tolerances.
2. Instantiated load cases from LC-001 through LC-010, including active contacts, force/moment vectors, accelerations, transients, and uncertainty.
3. Component mass properties, center-of-mass locations, payload distribution, and relevant inertias.
4. Material grade, product form, temper/condition, manufacturing process, orientation, supplier/lot, and traceable mechanical properties.
5. Joint/bearing/shaft/fastener specifications and allowable loads, including mounting and preload assumptions.
6. Environment and duty: temperature, moisture, corrosion, contamination, UV exposure if relevant, service life, duty cycle, maintenance, and impact exposure.
7. Explicit acceptance criteria for strength, stiffness, fatigue, buckling, wear, retention, and failure consequences.
8. Design authority, reviewer, method/tool revision, and configuration identifiers.

If any essential input is absent, report **BLOCKED — INPUTS INCOMPLETE**. Do not substitute generic catalogue values, visually estimated dimensions, or arbitrary design factors.

## 3. Structural system decomposition

The following components require individual structural definition and verification:

| Structural item | Primary load-path responsibility | Required checks |
|---|---|---|
| Central body/backbone | Combine loads from six leg stations, payload and internal equipment | Global bending/torsion, local stress, stiffness, buckling, joint-region loads, modal response |
| Leg attachment stations | Transfer each leg's forces and moments into the body | Bearing/bypass load, local bending, tear-out, fastener group, fatigue, reinforcement |
| Yaw support/housing | Support candidate yaw axis and transfer leg loads while permitting rotation | Shaft/bearing reactions, housing stiffness, alignment, retention, wear, joint clearance |
| Coxa/offset structure | Transfer loads between yaw and hip-pitch support | Combined bending/torsion, local stress, stiffness, fatigue |
| Femur and tibia links | Carry axial, bending and torsional loads between joint centers | Combined stress, deflection, buckling, fatigue, impact, local joint attachment |
| Hip/knee joint supports | Transfer link loads through shafts, bearings and brackets | Bearing life/loads, shaft strength, support spacing, fit, deflection, backlash and retention |
| Foot/contact body | Transfer terrain contact forces/moments into the distal link | Contact pressure, local crushing, bending, wear, impact and attachment failure |
| Fasteners and threaded features | Retain structural joints under static and cyclic loads | Preload, separation, slip, shear, tension, bearing, thread stripping, fatigue and loosening |
| Payload/accessory mounts | Transfer declared accessory loads into the body | Local and global loads, retention, fatigue, center-of-mass shift |
| Guards and service features | Prevent exposure to identified hazards without obstructing motion | Impact/retention, clearance, edge condition, access and serviceability |

This table defines verification responsibilities, not evidence that any component exists or has been sized.

## 4. Material selection framework

### 4.1 Material record requirements

Every proposed material shall be identified by:
- standardized designation and exact grade;
- product form (plate, bar, tube, sheet, extrusion, wire, powder, filament, resin, or other);
- temper, heat treatment, condition, and relevant processing history;
- supplier, manufacturer, batch/lot and certificate or traceable data source;
- manufacturing method and orientation;
- required material properties and test method;
- environmental/service limitations;
- surface treatment, coating, corrosion protection, and compatibility;
- inspection and acceptance criteria.

A generic label such as "aluminum", "steel", "carbon fiber", or "nylon" is not a material specification. A nominal datasheet value is not automatically a design allowable for a processed part.

### 4.2 Properties to obtain

The property set must be selected according to the failure modes and design method. At minimum, consider:

| Property group | Required evidence where applicable |
|---|---|
| Elastic response | Young's modulus, shear modulus, Poisson ratio, density |
| Strength | Yield/proof strength, ultimate tensile strength, compressive and shear strength |
| Ductility and fracture | Elongation, reduction of area, fracture/toughness data where failure consequences require it |
| Fatigue | S-N or strain-life data, stress ratio, surface/size/process effects and cycle regime |
| Stability | Modulus and allowable stress needed for buckling/crippling checks |
| Contact and wear | Hardness, bearing/contact allowable, wear and friction data |
| Thermal | Service temperature, expansion coefficient, modulus/strength variation, heat-treatment limits |
| Environmental | Corrosion, moisture absorption, UV, chemical compatibility and aging |
| Process-specific | Porosity, anisotropy, weld/heat-affected-zone properties, print orientation, fiber direction, residual stress and dimensional capability |

If data are unavailable, mark the property UNKNOWN and either obtain qualified evidence, perform a justified test, select a different process/material, or keep the design blocked.

### 4.3 Candidate material families — not selections

Potential families may be evaluated only after packaging, load, fabrication, cost and environment constraints are known:

- **Aluminum alloys:** potentially useful for body structures, brackets and links where mass and machinability matter. Grade, temper, section form, joint design, fatigue, corrosion and local bearing behavior must be qualified.
- **Steels and stainless steels:** potentially useful for shafts, pins, fasteners, bearing seats and highly loaded compact features. Density, corrosion, heat treatment, wear, machining and galvanic compatibility must be evaluated.
- **Engineering polymers:** potentially useful for guards, covers, cable guides, foot surfaces or selected low-load parts. Creep, temperature, moisture, impact, anisotropy and thread/insert retention are critical.
- **Fiber-reinforced composites:** potentially useful where directional stiffness and mass justify process complexity. Layup/orientation, interlaminar failure, inserts, impact, moisture and inspection must be addressed.
- **Additively manufactured metals or polymers:** process-specific properties, build orientation, porosity, post-processing, dimensional accuracy and inspection are part of the material definition.

This is a trade-space list, not a recommendation or material approval. No alloy, polymer, composite, print process, coating or supplier is selected.

### 4.4 Material trade criteria

Compare candidate material/process combinations against:
1. strength and stiffness in the actual load directions;
2. mass and center-of-mass effect;
3. fatigue, impact, creep and wear behavior;
4. manufacturability, tolerance and surface finish;
5. bearing, threaded joint and insert suitability;
6. environmental resistance;
7. repairability, inspection and service life;
8. supplier traceability, availability and cost;
9. compatibility with adjacent materials and galvanic/corrosion risks;
10. uncertainty and quality of the available design data.

Do not select a material solely from a high yield-strength figure. Stiffness, fatigue, local joint behavior, process quality, failure mode and inspection may govern.

## 5. Structural load and failure-mode basis

For each structural component, instantiate applicable cases from the existing LC register. The analysis shall include the relevant worst credible combination, not a convenient isolated load.

### 5.1 Static and quasi-static strength

Depending on geometry and load path, evaluate:
- axial tension and compression;
- bending about all relevant axes;
- torsion and transverse shear;
- combined stress states;
- local stress concentration at holes, fillets, slots, shoulders, notches and section transitions;
- bearing/contact pressure and net-section or tear-out failure;
- joint separation, slip, preload loss and fastener failure.

For simple prismatic members in the linear-elastic range, elementary screening relations may include:

`sigma_axial = F/A`

`sigma_bending = M c/I`

`tau_torsion = T r/J`

These relations require the appropriate section properties, boundary conditions and stress distribution. They are not substitutes for local joint/contact analysis or a verified three-dimensional model. Combined-stress criteria must match the material behavior and applicable design basis.

### 5.2 Deflection and stiffness

Strength alone is insufficient. Excessive deflection can change:
- joint-axis alignment and backlash;
- foot position and kinematic accuracy;
- actuator/bearing load sharing;
- body clearance and self-collision;
- contact distribution and stability estimates;
- cable routing and sensor calibration.

Define allowable displacement/rotation from system-level functional needs and tolerances before analysis. No generic deflection ratio is approved by this document.

### 5.3 Buckling and instability

Compression-loaded slender members, brackets, walls and local plates require stability checks. Euler's ideal-column expression,

`P_cr = pi^2 E I / (K L)^2`

may be used only as an initial screening model for a sufficiently slender, straight, elastic column with the assumed end conditions. Real components require assessment of imperfections, eccentricity, inelastic behavior, local plate buckling, boundary flexibility and load introduction. Do not apply the ideal formula as a final allowable without checking its assumptions.

### 5.4 Fatigue and repeated gait loading

Walking introduces repeated joint reversals, contact transitions, impact, vibration and cyclic bending. Fatigue assessment requires a defined duty cycle and load spectrum, stress concentrations, surface/process state, material S-N/strain-life evidence, mean-stress treatment and an explicit service-life/inspection objective.

Do not infer fatigue life from static yield strength. If the load spectrum is not known, report the fatigue assessment as blocked or as a clearly bounded preliminary sensitivity study.

### 5.5 Impact, wear and environmental effects

Evaluate touchdown/foot strike, obstacle contact, accidental collision, handling drops if relevant, and repeated foot wear using explicit energy/velocity/compliance assumptions. Examine bearing wear, fretting, corrosion, moisture/temperature effects, polymer creep and coating degradation where applicable. Do not assign an impact factor without a justified model or evidence.

## 6. Joint, bearing, shaft and fastener design

Each joint shall be treated as a structural subsystem, not merely as an actuator attached to two links.

The design review shall identify:
- load-bearing shaft or pivot;
- bearing type, arrangement, spacing, fit, lubrication and retention;
- radial, axial and moment reactions;
- housing/bracket stiffness and alignment;
- actuator torque transfer and transmission ratio;
- backlash, compliance and wear;
- mechanical stops and overload/contact behavior;
- fastener group, preload, locking and access;
- inspection and replacement procedures.

The actuator output shaft or servo spline shall not be assumed to carry link bending, radial load or impact unless the exact supplier rating supports the use. Where structural support is required, evaluate a separately supported shaft/bearing arrangement and its tolerance stack.

Fastener checks shall consider tension, shear, bearing, slip, separation, preload scatter, thread engagement, stripping, fatigue, loosening and substrate failure. The method must match the actual joint type, material, geometry and assembly process. No fastener size, grade, torque or locking method is selected.

## 7. Design factors and allowable values

No universal factor of safety is assigned here.

The design factor/allowable basis shall be selected for each failure mode and load case from:
- applicable standards or project design authority;
- consequence and detectability of failure;
- uncertainty in load, geometry, material and manufacturing quality;
- static, cyclic, impact or transient nature of the event;
- material/process scatter and inspection capability;
- service life, maintenance and operating environment;
- whether the part is primary structure, replaceable protection, or a non-load-bearing cover.

Record the selected criterion, source, rationale, uncertainty and reviewer. Do not mix yield-based, ultimate-based, fatigue-based, buckling, bearing or deflection criteria as though they were interchangeable.

For additive, welded, heat-treated or composite components, use properties and allowables appropriate to the actual process and orientation. If no defensible allowable exists, the part is not released for the corresponding structural use.

## 8. Analysis workflow and FEA quality controls

### 8.1 Analysis sequence

1. Confirm HR-MEC-003 geometry state and source revision.
2. Select the applicable instantiated LC case(s) from the load-case register.
3. Define coordinate frames, load directions, supports, contacts and constraints.
4. Confirm material grade, condition, process, orientation and properties.
5. Perform hand calculations or reduced-order checks to establish expected load paths and order of magnitude.
6. Identify critical sections, joints, holes, fillets, bearing regions and potential buckling members.
7. Build the analysis model from the controlled CAD revision.
8. Apply boundary conditions that represent actual attachments and contacts; avoid artificial over-constraint.
9. Demonstrate mesh/solution convergence for the quantity used in the decision.
10. Review singularities, contact assumptions, element quality, solver warnings and sensitivity to boundary conditions.
11. Compare FEA outputs against independent calculations or simplified models.
12. Evaluate uncertainty and all governing acceptance criteria.
13. Archive model, solver settings, mesh, material cards, loads, scripts, outputs and reviewer disposition with configuration hashes.

### 8.2 Model adequacy

The FEA report shall state:
- solver, version and analysis type;
- CAD and mesh revision;
- element type, order, mesh controls and convergence study;
- material model and source;
- boundary conditions, contacts, friction, preload and supports;
- load-step/time history and combination rationale;
- linear/nonlinear, static/dynamic, thermal or fatigue assumptions;
- numerical residuals, warnings and singularities;
- stress/strain/deflection/buckling outputs and their extraction locations;
- sensitivity, uncertainty and exclusions;
- independent check and reviewer.

A colorful stress plot, a converged solver status, or a low maximum stress in an over-constrained model is not proof of structural adequacy. Singular peak stresses at idealized constraints or sharp corners must be interpreted through mesh and physical-detail review, not hidden or casually averaged.

## 9. Proposed structural requirements for review

All requirements below are **PROPOSED**. They are not approved, allocated to selected hardware, implemented, verified or released.

| ID | Proposed requirement | Verification intent |
|---|---|---|
| MEC-STR-REQ-001 | Every load-bearing component shall have a traceable material/process definition before structural release. | Material record and certificate/process inspection |
| MEC-STR-REQ-002 | Every primary load path shall be identified from contact/payload loads to the central body. | Drawing/CAD and load-path review |
| MEC-STR-REQ-003 | Every structural analysis shall reference an instantiated load case and controlled geometry revision. | Analysis configuration audit |
| MEC-STR-REQ-004 | Strength criteria shall be defined separately for applicable yield, ultimate, bearing, shear, fatigue and instability modes. | Calculation and criteria review |
| MEC-STR-REQ-005 | Structural deformation shall remain within approved functional, alignment, clearance and interface tolerances. | Analysis and dimensional/bench verification |
| MEC-STR-REQ-006 | Compression-loaded members and local structural features shall be assessed for applicable buckling modes. | Analytical/FEA review |
| MEC-STR-REQ-007 | Cyclic structural details shall be assessed against a defined duty cycle and material/process fatigue evidence. | Fatigue analysis and/or test |
| MEC-STR-REQ-008 | Joint pivots, shafts, bearings and housings shall carry declared structural reactions without relying on unqualified actuator output-shaft loads. | Supplier review, calculations and component inspection |
| MEC-STR-REQ-009 | Fastener groups and threaded features shall be assessed for preload, separation, slip, fatigue and substrate failure as applicable. | Joint calculation and assembly inspection |
| MEC-STR-REQ-010 | Material allowables shall reflect actual grade, condition, product form, manufacturing process and orientation. | Material traceability and data review |
| MEC-STR-REQ-011 | FEA used for release shall include model-quality checks, convergence evidence and independent analytical comparison. | FEA report audit |
| MEC-STR-REQ-012 | Structural margins and acceptance criteria shall be reviewed against load uncertainty, manufacturing variability and identified hazards. | Independent design review |
| MEC-STR-REQ-013 | Changes to geometry, material, process, payload or load spectrum shall trigger documented structural change-impact review. | Configuration/change audit |
| MEC-STR-REQ-014 | Structural release shall include inspection, maintenance and replacement criteria for critical load-bearing parts. | Released drawing and maintenance review |

## 10. Traceability to existing project records

| Existing record | HR-MEC-004 relationship |
|---|---|
| HR-MEC-002 | Provides body, leg, joint, link, foot and interface decomposition |
| HR-MEC-003 | Supplies geometry, datum, section and tolerance source records when extracted/released |
| Load-Case Input Register LC-001–LC-010 | Supplies the instantiated forces, moments, support states and uncertainty for structural assessment |
| Torque Analysis | Supplies joint-effort method and actuator-load interfaces; not a substitute for member stress/deflection sizing |
| Stability Analysis | Identifies support/contact conditions; geometric support margin alone is not a structural design load |
| HR-SYS-003 SYS-REQ-006–011 | Requires defined mechanical interfaces, load cases, structural margins and geometry/mass properties |
| HR-SAF-002–006 | Informs structural hazards, fault consequences, verification and safety evidence |
| HR-LOC-004/005 | Depends on geometry and stiffness sufficient for terrain adaptation and whole-body motion without unmodeled deformation |

This matrix records dependency and traceability. It does not demonstrate requirement satisfaction or structural adequacy.

## 11. Structural evidence and release gates

| Gate | Required evidence | Disposition at this revision |
|---|---|---|
| STR-G0 — Input readiness | Released geometry, instantiated loads, material/process records, acceptance criteria | BLOCKED |
| STR-G1 — Preliminary analytical sizing | Independent hand calculations, candidate sections, load-path review, uncertainty | NOT RUN |
| STR-G2 — Joint and connection sizing | Shaft/bearing/fastener/contact checks and supplier data | NOT RUN |
| STR-G3 — FEA verification | Controlled model, convergence, boundary review, independent checks | NOT RUN |
| STR-G4 — Manufacturing readiness | Tolerances, process capability, inspection, assembly and change control | NOT RUN |
| STR-G5 — Component evidence | Material certificates, coupon/part tests or supplier qualification as required | NOT RUN |
| STR-G6 — Integrated structural evidence | Configuration-specific restrained/physical tests under an approved safety plan | NOT AUTHORIZED |

No gate is passed by creating this plan. HR-SAF-005 governs safety verification levels and test authorization.

## 12. Current blockers and next required evidence

- HR-MEC-003 has no extracted, reconciled or released dimensions.
- Original native HR-3D-001 model and drawing source files have not been inspected in this step.
- The load-case register defines required categories but LC-001–LC-010 are not instantiated with project geometry and loads.
- Total mass, component mass properties, payload and center of mass are unknown.
- Material/process selections and design allowables are absent.
- Actuator, shaft, bearing, fastener and joint support parts are not selected.
- Numerical acceptance criteria, service life, duty cycle and environmental envelope remain TBD.

The next evidence-bearing work is source geometry reconciliation followed by a configuration-specific load-case definition. Structural calculations should start only after the relevant inputs and acceptance criteria are controlled.

## 13. Current conclusion

HR-MEC-004 establishes the structural and materials engineering method, the component-level verification responsibilities, the required input provenance, the analysis/FEA controls, and proposed structural requirements.

**Materials selected:** NONE.  
**Structural dimensions released:** NONE.  
**Design factors/allowables approved:** NONE.  
**Load cases numerically instantiated for structural analysis:** NONE.  
**Hand structural calculations performed in this document:** NONE.  
**FEA or physical structural tests performed:** NONE.  
**Structural release:** NOT APPROVED.

Phase 1 remains IN PROGRESS. This document does not approve a material, actuator, joint, structural member, BOM, CAD geometry, fabrication process, procurement, energization, testing, or operation.

## 14. Related documents

- [HR-MEC-002 — Mechanical Architecture and Design Decomposition](HR-MEC-002-mechanical-architecture-and-design-decomposition.md)
- [HR-MEC-003 — Geometry, Joint and Datum Definition Register](HR-MEC-003-geometry-joint-and-datum-definition-register.md)
- [Mechanical Load-Case Input Register](load-case-input-register.md)
- [Preliminary Torque and Load Analysis](torque-analysis.md)
- [Preliminary Stability and Locomotion Analysis](stability-preliminary-analysis.md)
- [HR-SYS-003 — System Requirements and Interface Definition](../system/HR-SYS-003-system-requirements-and-interface-definition.md)
- [Safety Engineering Documents](../safety/README.md)
- [Project Plan](../project-plan.md)
