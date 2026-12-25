# Robotic Dog B1.18 | Logic power supply

**Engineering prototype. Hold the order.** See the [pre-order review](Pre-order-review.md) and [targeted checks](Simulation/B118/Results/Review.txt). Start with dummy loads and a regulated 24 V ±1% supply limited to 6 A. No servo power or battery operation. Disconnect all power and verify discharge before handling.

[Open in KiCad](PowerSupply.kicad_pro) · [B1.17 archive](archive/version00017/) · [History](#version-history) · [Top](Simulation/top.png) · [Bottom](Simulation/bottom.png)

## B1.18 changes

**Keep the computers disconnected during bring-up.** Nothing here has been tested on hardware.

- PG24 now holds DELAY low through R127 until BUS24 is valid, and resets it when U4 drops out. Slow input ramps and input dips no longer latch the board off in the [supervisor screen](Simulation/B118/Results/Supervisor.csv).
- A J8 fault now latches **J8 only**. U26 compares J8UV with DELAY and pulls READY3 low. The trip point is about 2.91 V.
- J2 has the same protection. U28 pulls READY1 low below about 10.45 V and latches **J2 only**.
- RT1 (12 V area, about 71 °C) shuts off J2 only. RT2, RT3 and RT4 (about 76 °C) latch the **whole board**. RT3 stays on the common shutdown because it is also the closest sensor to the leg converter U13. An open or shorted sensor does the same as a hot one.
- C147 and C150 are 100 nF, so plugging in a load with up to about 330 µF does not trip the J2 undervoltage latch in simulation. 470 µF does.
- R43 is 1.3 kΩ so AUX12 keeps the latch working at 19.1 V input with worst-case comparator current. C142–C145 are 10 nF and C152 holds TESTOK near VREF for a few milliseconds, so a brief input interruption on a hot board does not look like a thermal fault.
- To reset, switch the input off and on after correcting the fault. An input dip below about 18 V also resets the latches, so a faulted J2 or J8 can retry for about 0.3 to 0.5 s.
- The supervisor arms once BUS24 has risen above about 20 V. Keep the input at 24 V ±1%.

| Symptom | Check | Meaning |
|---|---|---|
| Everything off, red D27 lit | TP26 CHECK low | RT2, RT3 or RT4 hot, open or shorted |
| Everything off, red D27 lit | TP26 CHECK high | Overvoltage, manual OFF, or a sensor that has already cooled |
| J8 off only | TP28 J8UV near 0.9 V | J8 undervoltage, overload or short |
| J2 off only | TP27 J2UV near 0 V | RT1 hot, open or shorted |
| J2 off only | TP27 J2UV near 0.9 V | J2 undervoltage, overload or short |

Use a meter with at least 10 MΩ input on TP27 and TP28.

**Reviewed and left unchanged.** Leg startup: PLEG ramps at about 91 V/s, so loads up to 0.25 A stay below the 3 ms TPS2553-1 minimum debounce in [this model](Simulation/B118/Results/LegStart.csv). A leg is budgeted at about 0.17 A. C126–C128: the 12 V load step stays within 11.4 to 12.4 V even at 220 mΩ per capacitor, so the unpublished ESR is not critical behind R111–R113. Mounting hole at (98.9, 121.5): the 5 mm bearing limit in Cooling-BOM.csv clears C136 by about 0.6 mm.

## Retained from B1.17

- Moved L9 and J2, adjusted nearby diodes and C37, enabled missing-courtyard errors and updated Dog.pretty. All 403 footprints have courtyards. [Added envelopes](New-courtyards.csv) use body estimates and pad sizes. Check vendor tolerances before release.
- C139 adds 1 nF at U23. R77 increases U14’s nominal trip to 3.50 A. The leg load allocation stays at 0.5 A each, 2 A total.
- Replaced the three legacy capacitor types. Added two mounting points on the capacitor extension. See [mechanical parts](Cooling-BOM.csv) and the [order hold](Pre-order-review.md).

## Output hardware

- U23 monitors the leg converter through R105 and R106. Above about 5.60 V it pulls OFF low, using the existing shutdown latch. D36 suppresses short VLEG spikes. D37 and D38 clamp EN4 and OV4. RT4 feeds U25. The other three rail monitors remain on U8.
- J2 uses a JST VH header and J8 uses a Molex Mini-Fit Jr. On both, pad 1 is ground and pad 2 is positive. Neither uses an XT60. Do not mate while powered. J3–J7 remain 5 V XT60 outputs with different current budgets.
- Twelve polarized capacitors now live on the PCB. C126–C128 add 1,680 µF to J2 through R111–R113. C129–C130 add 3,000 µF to J3 and C131–C133 add 4,500 µF to J8. C134–C137 add 220 µF per leg. Pad 1 is positive. Do not duplicate [these parts](Load-BOM.csv) in the harness.
- D39 clamps Q5 gate to source. R96 raises the available gate drive and R110 isolates the ramp capacitors from the gate during faults. The main Q5-to-L9 path is now 1.50 mm wide. TP21 senses the actual output. Multiply its high-impedance reading by 4.57. TP17 only indicates permission for the ramp.
- The R98–R100 precheck can energize J2 even with Q5 off. R107 helps discharge J2 after input removal. Keep electronic loads disabled until the final rail is valid. TP22–TP25 expose active-low leg faults FL1–FL4. Use external pull-ups to a compatible 3.3 V reference for these and TP3, TP18–TP20. Do not pull up TP17 externally.

## Assembly

150 × 115 mm, two 70 µm copper layers, 1.6 mm FR4. Six mounting holes and seven thermal contact locations. The capacitor strip extends 15 mm beyond the old outline and spreader. Check support, vibration, lead clearance and insulation. The two new connector models are simplified fit references. Use manufacturer drawings for mating clearance.

[BOM.csv](BOM.csv) covers 369 fitted parts. [JLC-BOM.csv](JLC-BOM.csv) and [JLC-CPL.csv](JLC-CPL.csv) cover 349 surface-mount placements, 181 front and 168 rear. [Secondary-BOM.csv](Secondary-BOM.csv) covers the eight connectors and twelve capacitors for separate through-hole assembly. The 28 test pads require no components. Confirm stock and rotation with the assembler. B1-Gerbers.zip is a review export.

- U4 has four 0.30 mm thermal drills beneath the package, outside the cross-shaped mask and windowed paste openings. Keep the vias tented on both faces. Have the assembler confirm mask retention and pad planarity or require filled and plated vias. Verify the RGE and RPW footprints, 0.20 mm pad separations, mask dams, paste, reflow and X-ray inspection with the assembler. See [JLCPCB process limits](https://jlcpcb.com/capabilities/pcb-capabilities).

## Conversion and cooling

Install all seven dielectric thermal interfaces and a cooled chassis before simultaneous full load. See Cooling-BOM.csv and B112-spreader.step. The adapter alone cannot establish the required thermal resistance. Verify it with thermocouples on the assembled board. Start with dummy loads. The 12 V temperature interlock latches J2 off until input power is cycled. See [model results](Pre-order-review.md) for limitations.

All four TPS56637 converters run at nominal 500 kHz in forced continuous mode. Synchronous rectification cuts loss in the old catch diodes. Separate PC and leg converters reduce shared voltage drop. All share one ground and protected input.

| Converter | Raw target | Feedback kΩ | L | Nominal ceramic bank |
|---|---|---|---|---|
| U1 | 12.06 V | 19.1 / 1 | 6.8 µH | 88 µF |
| U2 | 5.10 V | 7.5 / 1 | 3.3 µH | 88 µF |
| U3 | 3.384 V | 4.64 / 1 | 2.2 µH | 88 µF |
| U13 | 5.10 V | 7.5 / 1 | 3.3 µH | 88 µF |

R34/R35 retain the 3.3 V OV setting with tighter tolerances. U14 has a nominal 3.50 A breaker and 5.48 V OV threshold. READY1 and READY2 gate U15 and U12 respectively. A missing READY signal keeps that output off. U15 limits around 5.97 A and U12 around 3.65 A. These are design estimates. Check both switches in each parallel pair for current sharing.

## Protection and diagnostics

J1 feeds F1 and Q1. D5 clamps gate bias. D1 suppresses brief spikes on PRE24. Q1 protects against reversed input on a discharged board. U4 controls startup and disconnects BUS24 on input faults. F9 through F12 feed four synchronous converters. U13 feeds the legs through U14. F2 feeds U15 followed by Q5 and J2. Feedback and compensation stay upstream of U5 through U7. U12 replaces F3 on J3. U17 replaces F8 on J8. F2 remains. U18–U21 replace F4–F7. Each is followed by a 4.7 µH branch inductor (L5–L8), a 22 µF ceramic plus a 220 µF polymer capacitor and a clamp on the switch side. Inspect L5–L8 for vertical pad alignment in the assembly preview. Each output connector has its own transient suppressor. D22 through D25 limit negative transients on the switched buses.

| Path | Devices | Nominal design settings | Status |
|---|---|---|---|
| 24 V input | TPS26630 U4 | UV start 20.4 V, UV off 19.1 V, OV off 25.2 V, overload about 5.83 A | PG24, red D6 for input faults |
| 12 V | U5 + U10 | OV 13.20 V, 3.50 A nominal per device, PG rising 10.87 V | PG1, green D8 |
| 5 V PC | U6 + U11 | OV 5.48 V, 3.18 A nominal per device, PG rising 4.33 V | PG2, green D12 |
| 3.3 V | U7 + U16 | OV 3.55 V, breakers 3.50 A each, PG rising 2.84 V | PG3, green D20 |

The raw bank column counts four 22 µF ceramics per converter, before DC bias. Each also has a local 1 µF part. Downstream bulk is separate.

The 6 A marking is the external source limit. F1 is a 7 A wiring fuse and may never open on a current-limited supply. The nominal electronic trip values include operating headroom. The original loads remain limited to 5 A at J2, 3 A at J3, 2 A total on J4–J7, and 3 A at J8. Do not draw the trip current continuously. Thresholds vary with tolerances, temperature and transient timing. The nominal input OV release is about 24.7 V. Disconnect after a fault and check the cause.

U4 MODE floats for latch-off on overload. U5–U7 and U10–U11, U14 and U16 use the latch-off breaker variant with open ITIMER for the shortest blanking. U5, U6 and U7 have 10 nF ramp capacitors. U12 and U17 use 47 nF and U14 uses 22 nF. U15 uses 1 nF. R17, R28 and R39 bleed the protected buses. Verify residual voltage before handling. RT1 has an 80.6 kΩ pull-up and RT2–RT4 have 68 kΩ. A 4250 K model gives trips near 71 °C for RT1 and 76 °C for RT2–RT4. Sensor position and lag can hide hotter components. Check temperatures at the actual devices and validate the threshold under load.

- TP1 OFF is a dry contact or open-drain shutdown to TP2 GND. Leave open to run. Pulling OFF low now sets a latch. After correcting the fault, disconnect 24 V and let PRE24, the supervisor and the rails discharge before restarting. TP3 PG24 requires a pull-up to the receiving logic supply. TP4 is the protected 24 V bus.
- TP5 FLT_N is diode coupled to U4's fault output. Use a weak 3.3 V pull-up and verify the receiver's low threshold including D7's forward drop. Use a buffer when needed. Avoid any backfeed when the controller is unpowered.
- TP6/9/12 report PG1/2/3. The PG signals are locally biased to roughly 2.79, 2.98 and 3.00 V at nominal output. TP7/10/13 measure the three protected rails upstream of the final output stages. TP8/11/14 are grounds. Check signal extremes and use fail-safe, buffered logic before connecting a Teensy. A green LED confirms the breaker PG condition only. A downstream blown fuse or cable drop can leave a load unpowered.
- U5 through U7 block reverse current into their converters. J4 through J7 share U14 ahead of U18 through U21. Never backfeed an output. Keep USB power and independent 5 V sources isolated.

## Independent overvoltage interlock

U8 monitors the original three raw outputs upstream of U5–U7. U9 supplies the 2.5 V reference from a PRE24-powered shunt supply. U8's fourth channel holds U4 in shutdown after a trip. Red D27 indicates the low OFF state, including manual disable. D28–D30 absorb brief positive excursions while the input switch opens. Treat all faults as requiring inspection. Do not reset into a persistent fault.

U23 shares VREF and the OFF latch. Neither the latch nor the TVS guarantees survival of a shorted converter. See the fault checks before use.

U5, U6 and U7 start first. PG1, PG2 and PG3 enable U10, U11 and U16 respectively. C103 adds delay on READY1 for U15. C104 adds a smaller delay on READY3 for U17. READY2 has no added delay. These delays start at independent PG releases and cannot enforce relative order under all conditions. The green LEDs indicate primary PG only. Measure TP15 (READY1) and TP16 (READY2) on the back before applying full load. Allow about 71 mV typical switch loss at 5 A with both devices conducting. See Pre-order-review.md for cable limits and required startup checks.

## Load sequencing

Connect TP17 (J2PG), TP18 (J3PG), TP19 (LEGPG) or TP20 (J8PG) to the corresponding load controller only through suitable fail-safe logic. TP19 is on the front. The other three are on the back. Use a common reference. TP17 has an onboard divider to START12 and controls Q6. Do not drive it or add another pull-up. Use a suitable external pull-up on TP18–TP20 if needed. Check voltage and PG together before enabling load current. Keep loads disabled during startup, brownout, absent power and faults. These signals do not turn off attached equipment automatically. J4–J7 share one signal upstream of the individual latch-off switches.

## Keyed service harness

**Port order retained from B1.13.** J3 is the middle 5 V port at x = 85 mm, J5 is at x = 47 mm. Read both faces and check polarity. The actual order from the 12 V end is J2, J5, J4, J3, J6, J7, J8. Keep harnesses captive and individually identified.

J3 uses a single direct XT60-M to CN2 harness. Omit the intermediate Mini-Fit. Limit each conductor to 100 mm of copper 14 AWG with strain relief. Use a low-resistance termination suitable for CN2. Include every transition, crimp, adapter and return in the resistance test. Never force oversized wire into a contact. See the acceptance procedure in Pre-order-review.md. Use a regulated 24 V source within ±1% for qualification.


Use the [harness schedule](Keyed-harness.csv). Restrain all leads mechanically. J3–J7 use 5 V XT60 sockets with different current budgets. Never connect the 24 V input harness to an output. Use a dedicated keyed service boundary and keep the input captive. Verify polarity and voltage on each disconnected lead before mating.

## Cable map

| Port | Supply | Allocation | Fuse |
|---|---|---|---|
| J1 | 24 V in | 6 A current-limited source | F1 7 A |
| J2 | 12 V | 5 A spare | F2 7 A, U15 and Q5 |
| J3 | 5 V | 3 A budget for LattePanda Gen 1 CN2 5V and GND | U12 active limiter, 3.65 A nominal |
| J4–J7 | 5 V | 0.5 A per leg, VIN and GND | U18–U21 individual latch-off switches |
| J8 | 3.3 V | 3 A optional external electronics | U17 limiter 3.65 A nominal |

Fuses protect wiring under suitable faults. They do not set precise current limits. Use wire sized for the fuse and validate time-current curves, DC interruption capability and ambient derating before release. Keep 5 V leads short. Measure at CN2 during boot. U6 and U11 share the J3 path. Both must open for isolation.

## Leg changes required before connection

The revised sibling leg schematic separates LEG_5V (U1 VIN pin 48 and C1 positive) from BT1 servo positive. Connect one of J4–J7 with a matching ground return per leg. Keep the servo measurement path on BT1. Physically remove any old VIN connection to servo power and verify isolation with power off. Isolate VUSB from VIN per PJRC before using USB and external power together.

Vout currently connects U1 pin 46 (3V3), R1–R3 and U2–U4 VIN. Leave this intact by default and leave J8 disconnected. For external operation split that net and fit a break-before-make selector or mutually exclusive jumper on each leg. Connect the sensor and pull-up side to ONE source. Never drive the Teensy 3V3 output. Prevent I2C or ALERT pull-ups from feeding an unpowered controller, using bus isolation if independent sequencing is possible. See the [leg wiring](../leg/README.md).

## Sizing and losses

- Gen 1 LattePanda documentation lists 1.6 A compute load and about 2 A boot. Reserve 3 A for startup and peripherals. PJRC quotes roughly 100 mA for the related 4.0 at 600 MHz. Use 150 mA per 4.1 for preliminary planning, plus 20 mA per leg for sensors, LEDs and pull-ups. Measure with real firmware and peripherals. Four legs plus computer give about 2.28 A computing or 2.68 A boot under these assumptions.
- INA228 ICs alone use 12 × 0.64 mA typical or 13.2 mA maximum combined. Allow 80 mA total for populated breakouts until measured. If switched to J8, count that load there instead. No identified 12 V loads.

## Version history

| Revision | What changed |
|---|---|
| [A1](archive/version00000/) | Original board with three Pololu converter modules. |
| [B1.2](archive/version00001/) | Replaced the modules with three buck converters built directly on the PCB. |
| [B1.3](archive/version00002/) | Reduced the board from 202 × 116 mm to 150 × 89 mm. |
| [B1.4](archive/version00003/) | Tried a 32-layer layout with components on both sides. |
| [B1.5](archive/version00004/) | Returned to two layers and kept double-sided assembly at 150 × 68 mm. |
| [B1.6](archive/version00005/) | Added electronic switching at the input and on the three output rails. |
| [B1.7](archive/version00006/) | Added an independent circuit to monitor the three main rail voltages. |
| [B1.8](archive/version00007/) | Split the 12 V and 5 V current paths across parallel switches to reduce losses. |
| [B1.9](archive/version00008/) | Revised the LattePanda supply to avoid manual voltage adjustment. |
| [B1.10](archive/version00009/) | Reworked the LattePanda connection around a 20 mΩ branch resistance target. |
| [B1.11](archive/version00010/) | Added a fourth converter so the legs and computer have separate 5 V supplies. |
| [B1.12](archive/version00011/) | Revised cooling, startup and the 3.3 V path. This is the pre-validation copy. |
| [B1.12 validation](archive/version00012/) | Same revision with the simulation folder and validation results. |
| [B1.13](archive/version00013/) | Changed J2 and J8 from XT60 sockets to fixed leads and revised the four leg branches. |
| [B1.14](archive/version00014/) | Added a controlled 12 V startup ramp and corrected the inductor markings in the 3D view. |
| [B1.15](archive/version00015/) | Added a 12 V short check before startup, revised the ramp and added L9 and D35. |
| [B1.16](archive/version00016/) | Onboard capacitor banks, keyed output connectors, fourth overvoltage monitor and gate protection. |
| [B1.17](archive/version00017/) | Added thermal and J8 shutdown, revised leg startup, cleared courtyard overlaps and supported the capacitor strip. |
| **B1.18** | Fixed false shutdowns on slow starts and input dips, limited 12 V and 3.3 V faults to their own outputs and raised the thermal trips. |

The archive goes from A1 to B1.2. There are no separate B1 or B1.1 snapshots.

