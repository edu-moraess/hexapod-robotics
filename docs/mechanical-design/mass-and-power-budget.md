# Preliminary Mass and Power Budget

## Mass budget

The official TowerPro MG90S product page lists a mass of 13.4 g per servo [1]. This gives a reference actuator-only subtotal. It is not a verified mass for a purchased unit and is not a whole-robot estimate.

| Mass category | A — 12 actuators | B — 12 actuators | C — 18 actuators | Status / calculation |
|---|---:|---:|---:|---|
| Servos, TowerPro MG90S reference | 160.8 g | 160.8 g | 241.2 g | `N_servo × 13.4 g`; replace with mass of the traceable procurement lot. |
| Chassis/structure | TBD | TBD | TBD | Material, geometry, process and stiffness requirements unknown. |
| Servo brackets and structural supports | TBD | TBD | TBD | Joint topology and bearing/shaft design unknown. |
| Links and feet | TBD | TBD | TBD | Cross-sections, materials, foot design and lengths unknown. |
| ESP32/controller and PCB | TBD | TBD | TBD | Board/revision and mounting unknown. |
| PWM/driver boards | TBD | TBD | TBD | PCA9685 is optional; its 16 channels may cover 12 commands, while 18 commands need at least 18 outputs. |
| Battery and power conversion | TBD | TBD | TBD | Chemistry, operating voltage, energy, peak current and runtime unknown. |
| Wiring, connectors and sensors | TBD | TBD | TBD | Harness route, sensors, protection and connectors unknown. |
| Fasteners and assemblies | TBD | TBD | TBD | CAD/BOM not available. |
| Payload | TBD | TBD | TBD | Use case and required payload/location unknown. |
| **Total robot mass** | **Not calculable** | **Not calculable** | **Not calculable** | Do not present actuator subtotal as total mass. |

At the same stated MG90S reference mass, C has six additional actuators, adding 80.4 g to the servo-only subtotal. That is 50% more reference actuator mass than A or B. Brackets and load-bearing structure may add further mass, but are not estimated here.

## Electrical budget method

The actual MG90S current specification is absent from the manufacturer product page. Generic micro-servo current figures cannot safely substitute for a specific unit/lot [1] [2]. Use measured current and supplier limits at the chosen voltage, under representative no-load, tracking, holding, acceleration, and bounded stall/fault cases.

For an actuator set, calculate:

```text
I_peak,rail >= sum_i I_peak,i,credible concurrent case + I_logic,rail + I_aux,rail
I_average,rail = time-average(sum_i I_i(t) + I_logic,rail(t) + I_aux,rail(t))
P_avg,load = time-average(sum_k V_k I_k(t))
E_batt,nom >= P_avg,load × runtime / (eta_path × f_usable)
C_Ah >= E_batt,nom / V_batt,nom
```

Current sums are per rail/bus and include only loads on that same electrical bus; do not add currents from different-voltage rails to estimate battery amp-hours. Compute average load power across all rails using their voltages and currents, then convert to nominal battery energy/capacity using the path efficiency and usable-energy fraction. Keep units consistent. Verify the battery discharge rating, regulator continuous/peak capability, wiring/connectors, voltage droop, fusing, reverse-polarity/short protection, thermal limits, and transient response. Peak coincidence must reflect gait and contact loads rather than blindly summing all stall currents or assuming they never coincide.

Use a dedicated servo power rail selected for the verified actuator voltage and current; keep the logic rail within the selected ESP32 board/module requirements. Grounds must be referenced appropriately for signal return, unless galvanic isolation is deliberately designed. Do not route servo current through ESP32 GPIO or the PCA9685 IC. Espressif's ESP32 Series Datasheet v5.3 recommends 3.3 V and at least 500 mA supply capability at chip level; the 2.3 V minimum applies only without in-package flash/PSRAM, while variants with 3.3 V in-package flash/PSRAM have a 3.0 V minimum. This is chip-level guidance, not a board-current measurement or universal regulator rating; check the exact chip/module/board and peripheral loads [4]. NXP specifies PCA9685 as a 16-channel LED PWM controller, with totem-pole LED output-stage ratings of 25 mA sink/10 mA source at 5 V; these are not servo motor power ratings [3].

The manufacturer's MG90S page has an internally unclear voltage listing: stall torque is listed at 4.8 V and 6.6 V, speed at 4.8 V and 6.0 V, while the operating-voltage line states 4.8 V [1]. Ask the supplier to confirm the exact allowable range for the actual unit before choosing a rail. Do not infer a 6.6 V operating limit from the stall-torque datapoint.

## Cost model

No region, currency, supplier, fabrication method, or BOM is approved, so no monetary estimate is presented. Let `p_s` be the quoted price per verified actuator, `C_mech` the candidate-specific frame/link/bracket cost, and `C_power` the verified power electronics cost. Then the actuator portions are `C_A,servo = 12 p_s`, `C_B,servo = 12 p_s`, and `C_C,servo = 18 p_s`. Candidate C adds `6 p_s` before its additional supports, cabling, and power capacity. Obtain dated quotations for materials, machining/printing, bearings, electronics, batteries, and spares before comparing total build cost.

See the [main report](../../reports/phase-1/phase-1-mechanical-engineering-report.md) and [torque analysis](torque-analysis.md).

## References

[1]: https://towerpro.com.tw/product/mg90s-3/ "TowerPro, MG90S product page (no publication/revision date stated)"
[2]: https://www.pololu.com/blog/16/electrical-characteristics-of-servos-and-introduction-to-the-servo-control-interface "Jan, Electrical characteristics of servos and introduction to the servo control interface, 3 February 2011 (generic servo guidance)"
[3]: https://www.nxp.com/products/power-drivers/lighting-driver-and-control-ics/led-drivers/16-channel-12-bit-pwm-fm-plus-ic-bus-led-driver:PCA9685 "NXP, 16-Channel, 12-bit PWM Fm+ I²C-Bus LED Driver; datasheet Rev. 4.0, 16 April 2015"
[4]: https://documentation.espressif.com/esp32_datasheet_en.html "Espressif, ESP32 Series Datasheet, v5.3, July 2026"
