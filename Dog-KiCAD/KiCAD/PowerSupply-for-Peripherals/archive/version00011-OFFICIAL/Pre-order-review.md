# B1.12 pre-order review

**Prototype only.** The changes address the three B1.11 findings under the conditions below. The uncooled board and full-current startup remain outside the intended operating conditions. Do initial checks with a current-limited regulated 24 V supply, dummy loads and all servos disconnected.

## Cooling at 40 °C ambient

| Configuration | Peak board °C | RT1 °C | High-loss peak °C | High-loss RT1 °C |
|---|---:|---:|---:|---:|
| Bare PCB, weak cooling | 95.5 | 66.8 | 114.0 | 73.0 |
| Insulated adapter and 1.5 K/W sink | 79.1 | 52.2 | 93.3 | 54.8 |
| Degraded interface and 5 K/W sink | 89.5 | 62.1 | 106.4 | 67.1 |

![B1.12 full-load board temperatures](Validation/Heat.png)

Simultaneous ratings at J2, J3, J4–J7 and J8 are 5, 3, 2 total and 3 A respectively. Central estimated loss is 6.38 W at 4.26 A input and high loss is 7.98 W at 4.33 A. These are steady board estimates before shutdown. The original RT1 threshold remains about 62 °C. The intended mounting passes the central and high-loss screens. Bare operation can still cycle. A higher spreading-resistance assumption produces a local peak near 113 °C even with the adapter. Check the IC junction margins, package temperatures and both sides of the board under realistic loads. RT1 cannot detect every hot spot.

The model adds a shared isothermal sink to a two-layer 0.5 mm finite-volume board mesh using actual copper coverage, via paths and estimated losses. H1–H7 couple through 1000 W/m²K installed interfaces. Front heat transfer is 10 W/m²K in this comparison. The model halves rear convection with the plate and omits convection under the contacts. The interface and 1.5 K/W sink-to-ambient values are **requirements to verify**, not measured properties. The aluminum STEP file is a mating adapter. A flat adapter in free air has no such rating.

### Installation

Use [Cooling-BOM.csv](Cooling-BOM.csv) with [B112-spreader.step](B112-spreader.step). The 150 × 100 mm aluminum adapter adds approximately 142 g and 10 mm depth behind the PCB, excluding the sink. It has seven 6 mm raised areas, a 3 mm base, four through holes for mounting and rear access holes for the new power-good pads. Position the plate 7 mm behind the PCB with insulated standoffs. Use compressible electrically insulating gap pads at H1–H7 with 1 mm installed thickness. Select the free thickness to suit compression and tolerances. Keep the entire metal surface isolated from all copper, test pads, solder tails and vias. Do not depend on solder mask for electrical isolation. Verify assembly flatness, contact pressure, lead clearance, board flex and insulation with a physical sample. The spreader is a separate mechanical order. Couple its back to a qualified chassis or cooled sink. Include contact and spreading resistance when verifying 1.5 K/W.

## Output voltage at simultaneous load

| Measurement | Hot path, nominal reference | Hot path, low reference |
|---|---:|---:|
| J2 pads | 11.841 V | 11.636 V |
| PC at CN2 | 4.982 V | 4.858 V |
| J4–J7 pads | 4.904–4.914 V | 4.817–4.827 V |
| J8 pads | 3.276 V | 3.219 V |

U16 shares the load with U7. U17 replaces the series fuse F8 with a latched 4.01 A nominal limiter and a controlled ramp. J8 retains its 3 A load rating. A failed-short electronic switch has different consequences from a wire fuse. Validate fault coordination and downstream wiring. Verify that both parallel paths turn on and share current. The hot J8 model uses 22.5 mΩ for the pair, 5.5 mΩ for U17 and 23.7 mV for PCB copper. The raw setpoint remains 3.384 V. The low-reference case leaves about 84 mV for wiring and ripple above 3.135 V, equivalent to 28 mΩ at 3 A before ripple. Keep the external path well below that. Check the actual load at startup and light load too, since the raw upper estimate approaches 3.442 V. Never feed the Teensy 3V3 output.

The PC branch models at 16.93 mΩ hot against its 20 mΩ allowance, including 4.93 mΩ copper, 5.5 mΩ U12, 2.5 mΩ wire pair and 4 mΩ joints and contacts. Including the upstream pair adds 22.5 mΩ. The low case includes 30 mV additional error. Check CN2 at 3 A and during boot, and confirm ≤60 mV branch drop on the direct harness. Other rails use a 1.7% low-reference screen and end at connector pads.

## Startup with 2200 µF per switched rail

| Output | Estimated ramp | Capacitive current | With full demand during ramp | Nominal trip or limit |
|---|---:|---:|---:|---:|
| J2 | 57.7 ms | 0.46 A | 5.46 A | 5.97 A |
| J3 | 24.4 ms | 0.46 A | 3.46 A | 4.01 A |
| J4–J7 combined | 56.0 ms | 0.20 A | 2.20 A | 2.90 A |
| J8 | 16.2 ms | 0.46 A | 3.46 A | 4.01 A |

C61, C75, C78 and C90 use 22 nF. Slew rates are extrapolated and depend on voltage bias. The nominal current screen passes on all four rails. **Delay full load until voltage settles.** The J2 current still crosses a reduced threshold in the 89% sensitivity case. At 2200 µF, U15 absorbs about 0.16 J with demand delayed, 0.74 J into a resistive load and 1.90 J for constant current throughout the ramp. Loaded startup could trip thermal protection. See Validation/RampStress.csv. Capacitance, current limit and energy alone cannot certify startup.

Use TP17–TP20 as described in README.md. Power-good is open drain. With no supply the pull-down may be ineffective. Require independent valid voltage, and fail disabled. Test equipment with no enable input separately. Check cold and hot restarts, prebias, simultaneous startup, current balance, connector voltage and every overload using a protected fixture. The behavioral supervisor runs do not model actual buck and eFuse startup.

## Fault screening

The prospective J8 short model crosses 3.135 V in 0.42 µs for 5 mΩ and 0.1 µH. Both J8 and PC may brown out before protection acts. These are pre-trip RLC scenarios without a device macromodel. Confirm shutdown timing, power cycling and containment with controlled measurements.

- The prospective 5 mΩ, 0.1 µH PC short model crosses 4.75 V on the protected PC bus in about 0.47 µs before the first modeled breaker response. A PC short can shut down the PC. Separate leg regulation removes that shared 5 V path. U4 and U8 faults can still take down every output. The load-line sweeps for U12 and U15 assume sustained source drive. Device thermal shutdown and fuse clearing times need hardware tests. Verify fault containment, reverse current, individual leg shorts and input overload on a protected fixture.
- C44 slows input startup and C81–C88 add 80 µF nameplate. Effective capacitance under bias matters. An assumed 14 µs response, 12 A net charging and 80 µF effective gives 27.88 V. At 40 µF it gives 29.98 V, above the converters' 28 V operating limit. At 24 A and 40 µF it exceeds 32 V. These are stress scenarios, not guaranteed disconnect times or surge ratings. Keep hot-plug and unqualified sources out. Scope each VIN and SW pin.
- Seven behavioral ngspice tests passed. Three startup ramps released OFF. Manual OFF and overvoltage on the original three raw rails latched low. OFF crossed 0.8 V at modeled rail voltages 13.853, 5.702 and 3.741 V. These are upstream readings. No downstream peak guarantee follows. U14 alone monitors leg overvoltage locally. A failed high-side buck can exceed downstream ratings. Verify before attaching electronics.
- Verify stability and effective ceramic capacitance under bias. U1 uses 6.8 µH versus TI's 5.6 µH example. Check loop response, switching ripple, transient headroom, including U3 near its OV threshold, and phase margin with the real output banks. No vendor switching macromodel or hardware qualification was used.

## Fabrication and reproduction

KiCad 10 ERC, refilled DRC and schematic parity passed. 487 vias, 228 SMT placements plus eight XT60 connectors. Catalog stock covered one board for 76 part numbers before allocation. Verify JLCPCB rotations and mirrored bottom placement against Assembly-orientation.csv, paste, via tenting and assembly allowances before purchase. Order two 70 µm copper layers.

In Validation use Python with NumPy, SciPy, PyAMG and Pillow. Run Copper.py, Rails.py and Thermal.py with the PCB path as argument. Save Copper.py stdout as UTF-8 copper.txt and copy it to Copper-results.txt. Run Fault.py and Power-budget.py. Run Supervisor.py on Windows with KiCad 10 installed in Program Files. The missing spinit warning did not prevent the seven runs. Scripts assume B1.12 geometry and references. Run Plot.py after Thermal.py with Matplotlib to refresh Heat.png. Spreader.py requires CadQuery.

See TI data for [TPS56637](https://www.ti.com/lit/ds/symlink/tps56637.pdf), [TPS25947](https://www.ti.com/lit/ds/symlink/tps25947.pdf), [TPS25983](https://www.ti.com/lit/ds/symlink/tps25983.pdf) and [TPS2663](https://www.ti.com/lit/ds/symlink/tps2663.pdf). See [LattePanda Gen 1](https://docs.lattepanda.com/content/1st_edition/power_on/).


Board SHA-256 AA8D0E78A82EDAE9A6109AB46A08825A8268E597BFDC0C9E46967A619B676C43
