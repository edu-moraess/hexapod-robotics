# HR-NAV-002 — Localization and Sensor Fusion

**Revision:** 0.1-draft  
**Date:** 2027-01-02  
**Status:** Proposed functional specification; no sensors selected, software implemented, simulation run, or physical validation claimed.

## 1. Purpose

Define the state-estimation subsystem that provides HR-NAV and HR-LOC with a time-consistent estimate of the robot's body motion, pose, velocity, and uncertainty.

The estimator must answer two separate questions:
1. What is the best current estimate of the robot state?
2. How reliable is that estimate, given sensor quality, calibration, contact validity, and accumulated uncertainty?

A pose without uncertainty, timestamp, frame, and health status is not an adequate navigation input.

## 2. System boundary

HR-NAV-002 consumes timestamped sensor and kinematic observations and publishes an estimated state. It does not select a final sensor suite, command actuators, plan routes, or independently authorize motion.

Potential observation sources, subject to later hardware selection:
- IMU angular-rate and specific-force measurements;
- joint position and velocity measurements;
- foot-contact observations or contact estimates;
- exteroceptive pose/velocity corrections, such as camera, depth, LiDAR, or other ranging sources, if later selected.

No sensor in this list is declared installed or approved.

## 3. Frames and conventions

Use explicit frames:
- W: navigation/world frame;
- B: robot body frame;
- I: IMU sensor frame;
- F_i: foot/contact frame for leg i;
- S_k: any additional sensor frame.

Working body convention remains +X forward, +Y left, +Z up. World-frame gravity convention and handedness must be declared in the estimator configuration. The transform between each sensor and B must come from calibration or released mechanical mounting data.

Every transform must identify direction, for example T_WB maps coordinates expressed in B into W. Never infer frame alignment from physical appearance or assume the IMU is perfectly aligned with the body.

## 4. Candidate estimator state

A candidate inertial/leg-odometry state is:

\[
x = \{p_{WB}, v_{WB}, R_{WB}, b_g, b_a\}
\]

where:
- p_WB: body position in W;
- v_WB: body linear velocity in W;
- R_WB: body orientation;
- b_g: gyroscope bias;
- b_a: accelerometer bias.

A practical implementation may augment this with gravity, contact-foot states, calibration parameters, or other variables where observability and computational cost justify them. The final state and estimator architecture remain open.

A covariance or equivalent uncertainty representation must accompany the state. For a multiplicative/error-state filter, orientation error should be represented in a local tangent space rather than by treating quaternion components as independent Euclidean variables.

## 5. Inertial propagation

A conventional IMU model is:

\[
\omega_m = \omega + b_g + n_g
\]

\[
f_m = R_{IW}(a_W-g_W)+b_a+n_a
\]

where measured angular rate and specific force include bias and noise. Exact transform convention must be verified against the selected IMU datasheet and implementation.

The propagation stage estimates orientation, velocity, and position while integrating bias-corrected measurements. It must account for:
- sensor sample timestamps and dropped samples;
- bias initialization and bias evolution;
- gravity direction and magnitude convention;
- IMU-to-body extrinsic calibration;
- sensor range, saturation, and clipping;
- numerical integration and covariance propagation.

**Limitation:** inertial integration alone accumulates drift. An IMU does not provide bounded long-term global position. No global-position accuracy claim is permitted without an aiding source and a defined operating environment.

## 6. Leg odometry and contact-aided constraints

For a leg with valid stance contact, forward kinematics and joint measurements can estimate the foot's position and velocity relative to B. If the foot is stationary relative to the world, its estimated world velocity should be approximately zero.

For foot i with body-frame position r_BF_i and relative body-frame foot velocity v_BF_i:

\[
v_{WF_i}=v_{WB}+R_{WB}\left(\omega_B\times r_{BF_i}+v_{BF_i}\right)
\]

A confirmed, non-slipping stance contact provides the pseudo-measurement:

\[
v_{WF_i}\approx 0
\]

This relation can constrain body velocity and reduce inertial drift. It is valid only when:
- the relevant joint state and kinematic chain are calibrated;
- the foot is actually in contact;
- the stance foot is not slipping or moving on a deformable surface beyond the model;
- all quantities use synchronized timestamps and consistent frames.

A commanded stance phase is not proof of contact. Contact confidence must be estimated and supplied by a separately defined contact-detection path.

### Contact handling

- Use contact confidence and innovation/residual checks to gate updates.
- Reject or down-weight observations during swing, impact, suspected slip, or inconsistent kinematics.
- Do not apply six identical contact constraints blindly; correlated contacts and common model errors must be considered.
- Detect inconsistent multi-foot constraints and expose the inconsistency to the estimator health state.
- If all contacts are lost or invalid, explicitly report the resulting loss of leg-odometry aiding.

The contact sensing method (switch, force sensor, actuator-current inference, kinematic/IMU inference, or combination) is not selected.

## 7. Exteroceptive aiding

A future exteroceptive sensor may provide relative pose, velocity, landmarks, scan matching, or map-based corrections. Any such update must declare:
- sensor frame and calibrated extrinsics;
- observation timestamp and latency;
- measurement model and covariance;
- environmental assumptions and failure modes;
- data association or matching quality;
- validity and innovation-gating outcome.

Camera, visual-inertial odometry, LiDAR odometry, SLAM, GNSS, and external tracking are alternatives requiring a documented trade study. This specification does not select one.

## 8. Fusion architecture decision

The following are candidate estimator families, not decisions:
- error-state extended Kalman filter (ESKF);
- invariant or other nonlinear filtering approach;
- factor-graph optimization with fixed-lag smoothing;
- complementary or reduced-order estimators for constrained embedded targets.

Selection criteria must include observability, contact switching, outlier handling, compute/memory budget, deterministic latency, calibration workflow, maintainability, and reproducible testability. A final choice requires sensor specifications and representative datasets or simulation scenarios.

## 9. Output contract

EstimatedRobotState should contain:

| Field | Meaning |
|---|---|
| schema_version | Versioned message contract |
| timestamp | State reference time on declared clock |
| frame_id | Frame in which pose/velocity are expressed |
| position | Estimated body position, metres |
| orientation | Estimated body orientation with declared representation |
| linear_velocity | Estimated body linear velocity, m/s |
| angular_velocity | Estimated angular velocity, rad/s and declared frame |
| covariance | State uncertainty with documented ordering/convention |
| contact_summary | Per-leg contact state and confidence used by estimator |
| aiding_sources | Sources accepted/rejected for this update |
| estimator_status | Health/degradation state |
| sequence_id | Monotonic output sequence |
| rejection_reason | Explicit reason when update/state is invalid |

The exact serialization format and middleware are not selected.

Suggested health states:
- INITIALIZING
- TRACKING
- DEGRADED
- AIDING_LOST
- INVALID
- SAFE_HOLD_REQUESTED

These are estimator health states, not actuator commands. HR-SAF defines the actual supervisory response.

## 10. Timing, calibration, and data integrity

Requirements:
- use a monotonic time base for sensor ordering and estimator propagation;
- record sensor-to-host clock offset and timestamp uncertainty;
- define maximum accepted observation age and out-of-order policy;
- calibrate IMU biases, scale factors, axis alignment, and mounting transform;
- calibrate joint zero offsets and kinematic parameters before leg odometry is trusted;
- preserve calibration version and provenance in logs;
- detect saturation, stale streams, repeated samples, dropped packets, and impossible rates;
- make replay deterministic for a fixed ordered observation log and configuration.

No sample rate, latency budget, bias threshold, or calibration tolerance is approved in this draft.

## 11. Failure and degradation behavior

- **IMU unavailable or saturated:** invalidate inertial propagation and report degraded/invalid state.
- **Joint feedback stale:** reject affected leg-odometry observations.
- **Contact uncertain:** gate the contact constraint; do not assume stance.
- **Suspected foot slip:** reject or reduce confidence of the corresponding contact-aided update.
- **All leg contacts unavailable:** report loss of leg-odometry aiding.
- **Exteroceptive correction rejected:** preserve the prior estimate only within its valid uncertainty envelope; otherwise report degradation.
- **Clock/frame/calibration mismatch:** reject the observation and record the reason.
- **Covariance divergence or numerical failure:** mark the estimate invalid and request supervisory handling.

The estimator must never conceal loss of observability by publishing a plausible-looking pose with stale or fabricated confidence.

## 12. Verification and acceptance plan

No tests have been run for this document. Proposed verification:
1. Unit tests for frame transforms, rotation conventions, and IMU measurement models.
2. Synthetic stationary IMU tests with known gravity and injected bias/noise.
3. Constant-angular-rate and known-acceleration propagation tests.
4. Leg-odometry tests using synthetic joint states and stationary-foot constraints.
5. Contact-switching tests covering stance, swing, impact, and false contact.
6. Slip tests verifying rejection/down-weighting of inconsistent contact constraints.
7. Timestamp tests for delayed, duplicated, dropped, and out-of-order observations.
8. Covariance tests for symmetry, positive semidefiniteness, and expected uncertainty growth.
9. Replay tests proving deterministic output for identical logs/configuration.
10. Fault-injection tests for sensor loss, saturation, calibration mismatch, and estimator divergence.

Acceptance thresholds must be derived from the selected hardware, operating envelope, and navigation requirements. Passing synthetic tests will not constitute physical validation.

## 13. Dependencies and unresolved decisions

Dependencies:
- released mechanical frames and joint topology;
- calibrated joint positions/velocities and verified FK;
- defined contact-state estimation;
- selected IMU and mounting/calibration data;
- selected exteroceptive sensor, if any;
- clock synchronization and logging infrastructure;
- HR-SAF response to estimator degradation;
- reproducible simulation and recorded datasets.

Open decisions:
- final sensor suite and sensor placement;
- contact sensing and slip detection method;
- estimator family and state augmentation;
- world-frame initialization and global reference strategy;
- calibration procedure and tolerances;
- covariance representation and consistency tests;
- sample rates, latency, compute budget, and middleware;
- thresholds for TRACKING, DEGRADED, and INVALID.

No hardware, algorithm, numeric threshold, or performance result is approved by this draft.
