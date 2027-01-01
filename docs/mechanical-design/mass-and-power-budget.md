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
I_peak,bus >= sum_i I_peak,i,credible simultaneous case + I_logic + I_aux
I_average,bus = time-average(sum_i I_i(t) + I_logic(t) + I_aux(t))
E_battery >= P_average × runtime / usable_fraction / conversion_efficiency
C_Ah >= I_average × runtime_h / usable_fraction
```

Then verify the battery's discharge rating, regulator continuous/peak capability, wiring/connectors, voltage droop, fusing, reverse-polarity/short protection, thermal limits, and transient response. Peak coincidence must reflect gait and contact loads rather than blindly summing all stall currents or assuming they never coincide.

Use a dedicated servo power rail selected for the verified actuator voltage and current; keep the logic rail within the selected ESP32 board/module requirements. Grounds must be referenced appropriately for signal return, unless galvanic isolation is deliberately designed. Do not route servo current through ESP32 GPIO or the PCA9685 IC. Espressif specifies a 2.3–3.6 V ESP32 supply range and recommends 3.3 V with at least 500 mA external supply for the chip-level reference; the exact module/board needs its own design check [4]. NXP specifies PCA9685 as a 16-channel LED PWM controller, with LED output-stage current limits of 25 mA sink/10 mA source at 5 V; this is not a servo motor power output [3].

The manufacturer's MG90S page has an internally unclear voltage listing: stall torque is listed at 4.8 V and 6.6 V, speed at 4.8 V and 6.0 V, while the operating-voltage line states 4.8 V [1]. Ask the supplier to confirm the exact allowable range for the actual unit before choosing a rail. Do not infer a 6.6 V operating limit from the stall-torque datapoint.

## Cost model

No region, currency, supplier, fabrication method, or BOM is approved, so no monetary estimate is presented. Let `p_s` be the quoted price per verified actuator, `C_mech` the candidate-specific frame/link/bracket cost, and `C_power` the verified power electronics cost. Then the actuator portions are `C_A,servo = 12 p_s`, `C_B,servo = 12 p_s`, and `C_C,servo = 18 p_s`. Candidate C adds `6 p_s` before its additional supports, cabling, and power capacity. Obtain dated quotations for materials, machining/printing, bearings, electronics, batteries, and spares before comparing total build cost.

See the [main report](../../reports/phase-1/phase-1-mechanical-engineering-report.md) and [torque analysis](torque-analysis.md).

## References

[1]: https://towerpro.com.tw/product/mg90s-3/ "TowerPro MG90S product specification"
[2]: https://www.pololu.com/blog/16/electrical-characteristics-of-servos-and-introduction-to-the-servo-control-interface "Pololu electrical characteristics of servos"
[3]: https://www.nxp.com/products/power-drivers/lighting-driver-and-control-ics/led-drivers/16-channel-12-bit-pwm-fm-plus-ic-bus-led-driver:PCA9685 "NXP PCA9685 product page and datasheet"
[4]: https://documentation.espressif.com/esp32_datasheet_en.html "Espressif ESP32 series datasheet"
