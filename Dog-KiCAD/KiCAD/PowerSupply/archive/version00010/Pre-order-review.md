# B1.11 pre-order review

**Hold production.** Use a regulated 24 V ±1% supply with a 6 A current limit, cooling and dummy loads for first articles. Exclude motors and batteries. The calculations below are engineering screens. Actual load startup, airflow, contacts and fault behavior remain unmeasured.

## Full-load results

| Effective surface heat transfer at 40 °C | Peak board | Higher loss case | Nominal RT1 | Predicted inhibit |
|---|---:|---:|---:|---|
| 10 W/m²K | 96.3 °C | 115.0 °C | 67.1 °C | 12 V |
| 25 W/m²K | 81.2 °C | 96.2 °C | 51.8 °C | None |
| 50 W/m²K | 75.5 °C | 89.0 °C | 46.2 °C | None |

![Temperature maps at full load](Validation/Heat.png)

Simultaneous 5 A on J2, 3 A on J3, 0.5 A per leg and 3 A on J8. Estimated 6.71 W loss and 4.28 A at 24 V, rising to 8.34 W and 4.35 A under stressed loss assumptions. At 25 °C ambient and weak cooling the central estimate peaks at 81.3 °C. These are pre-shutdown board temperatures. U1 dominates converter heating. RT1 can inhibit near 62 °C locally and restart near 52 °C. Do not bypass it. Use directed airflow over both faces and check loss of cooling. No fan is included.

The two-plane finite-volume model uses 0.5 mm cells, estimated switching, core and conduction losses, copper coverage and via conduction. Surface coefficients are scenarios. They cannot specify a fan flow rating. At 25 W/m²K the pessimistic copper connectivity and loss case reaches 116 °C. Measure package and junction margins, fuse heating, thermistors and connector temperatures at equilibrium. The sensors can miss hot spots.

## DC delivery

| Point | Nominal setpoint, hot path | Low setpoint, hot path |
|---|---:|---:|
| J2 pads | 11.841 V | 11.636 V |
| PC at CN2 | 4.982 V | 4.858 V |
| J4–J7 pads | 4.904–4.914 V | 4.818–4.827 V |
| J8 pads | 3.159 V | 3.101 V |

J3 nominal column uses 5.10 V less 67.5 mV and 50.8 mV. Low case includes 30 mV extra error. Other rails use a 1.7% low screen and estimated hot resistances in Rails.py, excluding external connections. Check the actual loads at both light and full load. J8 can exceed 3.44 V unloaded and fall below a ±5% band at full load. Keep J8 disconnected unless every attached device accepts the measured range including transients. Never backfeed Teensy 3V3. Check 12 V and leg harness losses separately.

The two PC copper meshes resolve 3.98 mΩ effective at 20 °C with simultaneous returns. The hot branch estimate is 4.92 mΩ PCB + 5.5 mΩ U12 + 2.5 mΩ wire pair + 4 mΩ for all contacts and joints = **16.92 mΩ**. The 20 mΩ target excludes U6/U11. Including their allocated parallel 22.5 mΩ gives **39.42 mΩ**. Contacts totaling 10 mΩ fail the branch target. Validate with a four-wire differential drop measurement from P5 and the local return to CN2 at 3 A after soaking. Check raw voltage and pair drop separately. Limit the branch to 60 mV. Capture 4.75–5.25 V at CN2 during start and load steps. No trim is provided. Use the short direct harness specified in README.md.

## Startup and protection tests

- READY1 and READY2 delay downstream loading. Verify PG then READY then J2/J3 on the scope. READY indicates switch status, not actual current balance. At 5 A and 60/40 sharing the larger 12 V path carries 3 A against a 3.11 A reduced threshold scenario. At 65/35 it can trip. Measure both switches hot.
- With 470 µF external and full current throughout a nominal ramp the U15/U12 demands are 5.22/3.22 A. At 2200 µF U15 exceeds its estimate and U12 has virtually no margin. Delay external load demand until voltage settles. Verify actual capacitance, startup timer and safe operating area. Ramp rates are extrapolations. A passing current check alone cannot establish safe startup.
- The prospective 5 mΩ, 0.1 µH PC short model crosses 4.75 V on the protected PC bus in about 0.47 µs before the first modeled breaker response. A PC short can shut down the PC. Separate leg regulation removes that shared 5 V path. U4 and U8 faults can still take down every output. The load-line sweeps for U12 and U15 assume sustained source drive. Device thermal shutdown and fuse clearing times need hardware tests. Verify fault containment, reverse current, individual leg shorts and input overload on a protected fixture.
- C44 slows input startup and C81–C88 add 80 µF nameplate. Effective capacitance under bias matters. An assumed 14 µs response, 12 A net charging and 80 µF effective gives 27.88 V. At 40 µF it gives 29.98 V, above the converters' 28 V operating limit. At 24 A and 40 µF it exceeds 32 V. These are stress scenarios, not guaranteed disconnect times or surge ratings. Keep hot-plug and unqualified sources out. Scope each VIN and SW pin.
- Seven behavioral ngspice tests passed. Three startup ramps released OFF. Manual OFF and overvoltage on the original three raw rails latched low. OFF crossed 0.8 V at modeled rail voltages 13.853, 5.702 and 3.741 V. These are upstream readings. No downstream peak guarantee follows. U14 alone monitors leg overvoltage locally. A failed high-side buck can exceed downstream ratings. Verify before attaching electronics.
- Verify stability and effective ceramic capacitance under bias. U1 uses 6.8 µH versus TI's 5.6 µH example. Check loop response, switching ripple, transient headroom, including U3 near its OV threshold, and phase margin with the real output banks. No vendor switching macromodel or hardware qualification was used.

## Fabrication and reproduction

KiCad 10 ERC, refilled DRC and schematic parity passed. 348 vias, 220 SMT placements plus eight XT60 connectors. Catalog stock covered one board for 76 part numbers before allocation. Verify JLCPCB rotations and mirrored bottom placement against Assembly-orientation.csv, paste, via tenting and assembly allowances before purchase. Order two 70 µm copper layers.

In Validation use Python with NumPy, SciPy, PyAMG and Pillow. Run Copper.py, Rails.py and Thermal.py with the PCB path as argument. Save Copper.py stdout as UTF-8 copper.txt and copy it to Copper-results.txt. Run Fault.py and Power-budget.py. Run Supervisor.py on Windows with KiCad 10 installed in Program Files. The missing spinit warning did not prevent the seven runs. Scripts assume B1.11 geometry and references. Heat.png is a snapshot.

See TI data for [TPS56637](https://www.ti.com/lit/ds/symlink/tps56637.pdf), [TPS25947](https://www.ti.com/lit/ds/symlink/tps25947.pdf), [TPS25983](https://www.ti.com/lit/ds/symlink/tps25983.pdf) and [TPS2663](https://www.ti.com/lit/ds/symlink/tps2663.pdf). See [LattePanda Gen 1](https://docs.lattepanda.com/content/1st_edition/power_on/).

Board SHA-256 e3fcc5df0a609373f95c8b796428cafff0041fa7a5516b4461bc4fa8eeb6026c
