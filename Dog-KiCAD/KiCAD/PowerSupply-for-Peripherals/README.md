# Robotic Dog B1.23 | Logic power supply

**Engineering prototype. Hold the order.** See the [pre-order review](Pre-order-review.md) and [targeted checks](Simulation/B122/Results/Review.txt). Start with dummy loads and a regulated 24 V ±1% supply limited to 6 A. No servo power or battery operation. Disconnect all power and verify discharge before handling.

[Open in KiCad](PowerSupply.kicad_pro) · [B1.22 archive](archive/version00022-OFFICIAL/) · [Bench plan](Simulation/B122/Bench-bring-up.md) · [History](#version-history) · [Top](Simulation/top.png) · [Bottom](Simulation/bottom.png)

## B1.23 changes

**28 more test pads, and polarity and voltage printed beside every test pad.** No part, value or existing connection changed, so the B1.22 simulations still apply. Not measured.

| Group | Pads | Printed |
|---|---|---|
| 24 V input | TP30 before the fuse, TP32 after F1 and Q1, TP33–TP35 at each converter input | +24V |
| Converter outputs | TP36, TP37, TP38 before the breakers | +12V, +5V, +3V3 |
| At the connectors | TP39 fans, TP41 J3, TP43 J8 | +12V, +5V, +3V3 |
| Supervisor | TP44 supply, TP45 reference, TP50 READY3 | +12V, +2.5V, +3.0V |
| Temperature | TP46–TP49 for RT1–RT4 | +1.4V to +1.6V at 25 °C, lower when hot |
| 12 V switch | TP51 after U15, before Q5 | +12V |
| J3 current | TP52 | +0.12V/A, about 0.62 V at 5 A |
| Ground | TP31, TP40, TP42, TP53–TP57 | - GND |

- Black probe on `-`, red on `+`. The voltage is the normal reading with no fault. The [bench plan](Simulation/B122/Bench-bring-up.md#test-points) lists every pad with its position and pass range.
- The pads are bare copper. They add no parts and no assembly cost, and the BOM and placement files did not change. **B1-Gerbers.zip did change.**
- Measure only. Do not add a pull-up or load to TP30–TP57. TP3 and TP17 must not have a pull-up either.

## Retained from B1.22

**Eight fixes from the [full test of B1.21](Simulation/FullTest-B121/Full-Report.md). No new circuit.** Simulation only, not measured.

> [!CAUTION]
> **The J3 (5 V) and J8 (3.3 V) plugs are interchangeable.** A 3.3 V device plugged into 5 V will probably be destroyed. Mark both plugs with their voltage and check them with a meter before the first connection.

| Fix | Change | Result in simulation |
|---|---|---|
| Restart after an input overvoltage | R4 200 kΩ to 215 kΩ | Trips at 27.0 V and restarts below 25.2 V. Before, it stayed off at 24 V |
| Reversed live plug, empty board | C159 47 nF added at Q1, R1 4.7 kΩ to 1.5 kΩ | Current pulse 65 A to 1.6 A |
| 3.3 V short | C58 1 nF to 4.7 nF | Only J8 turns off, also with worst-case parts |
| U2 cooling and sensing | More ground copper and 5 vias at U2. RT4 moved to 4 mm from U2, R116 68 kΩ to 59 kΩ | U2 runs about 3 °C cooler. RT4 trips near 80 °C |
| J8 spacing | Rear 3.3 V copper moved away from J8 pin 1 | Gap 0.225 mm to 0.5 mm |
| Capacitor soldering | Thermal relief on pin 2 of C126–C133 | |
| TP3 | Rear label now says NO PULL-UP | A pull-up on TP3 shuts the board down |
| Plug warning | "SAME PLUG / CHECK VOLTAGE" between J3 and J8 | |

- **Never connect a reversed supply to a charged board.** This is not fixed: the model still gives a 327 A pulse. Switch off and wait 60 s before rewiring.
- A higher trip point lets more voltage through. In the worst simulated surge the converters see 28.1 V, against 28 V recommended and 32 V absolute maximum. B1.21 gave 26.3 V.
- **Continuous 5 A at J3 needs airflow.** At 40 °C on a bare board the U2 chip is modelled at 103 °C in normal air and 115 °C in still air, or 136 °C with high losses. Its limit is 150 °C. RT4 can turn the whole board off in still air. See [chip temperatures](Simulation/B122/data/chip-temperatures.csv).

## Retained from B1.21

**Five 4-pin fan ports replace the 12 V XT60. Each port has its own speed dial.**

In this document **J2 now means the 12 V fan supply** that feeds J21 to J25. The names J2PG, J2UV and TP21 are unchanged.

| Fan | Port | Dial | Resettable fuse | Speed signal |
|---|---|---|---|---|
| 1 | J21 | RV21 | F21 | U30 |
| 2 | J22 | RV22 | F22 | U30 |
| 3 | J23 | RV23 | F23 | U30 |
| 4 | J24 | RV24 | F24 | U30 |
| 5 | J25 | RV25 | F25 | U32 |

- Use standard 12 V 4-pin PC fans: pin 1 ground, 2 +12 V, 3 tachometer, 4 speed signal. The tachometer is not connected. A 3-pin fan fits but always runs at full speed.
- **Clockwise is faster.** Use a small screwdriver. The signal goes from about 28 % (21 to 34 % with tolerances) to 100 %, and reaches 100 % at about three quarters of a turn. Real speed depends on the fan, and some fans do not slow down below their own minimum.
- **Limit each fan to 0.5 A running, 2.5 A in total.** Fans draw more while starting, and U15 limits the whole supply at about 6 A.
- F21 to F25 (BSMD1206-110-16V) hold 1.1 A at 25 °C, 0.72 A at 60 °C and 0.55 A at 85 °C, and are rated for a 100 A fault. A hard short can trip U15 before the small fuse reacts, which stops all five fans until input power is cycled.
- RT1 overheating also stops the fans, because it shuts off the 12 V supply. Do not rely on these fans as the only protection against overheating.
- U31 makes a triangle wave near 25 kHz (22 to 28 kHz with tolerances). U30 and U32 compare it with each dial and drive pin 4 with open-collector outputs. If a dial wiper or speed wire opens, a standard fan runs at full speed.
- 12 V must stay at 12 V. Do not raise this rail for the computer.

## Retained from B1.20

J3 and J8 are XT60 sockets in one row, at x = 85 and 115 mm. Pin 1 is ground on both.

- 12 V runs from L9 through 13 vias and a wide rear copper area to the fan fuses. 3.3 V runs on a rear copper area to J8, with a second front trace from C131–C133. The [copper model](Simulation/B121/Results/KiPI.csv) gives under 4 mV to each fan fuse at 0.5 A and 4 mV to J8 at 3 A.
- The suppressors D9 and D21 stayed next to the switches, about 20 to 35 mm from the connectors. Include cable transients at the fan ports and J8 in the bench tests.

## Retained from B1.19

**One 5 V output instead of five.** J3 supplies 5 V at 5 A for everything on that rail.

- Removed J4–J7, their converter U13, breaker U14, the four port switches U18–U21, monitor U23 and their support parts: 70 fitted parts and five test pads. No remaining part moved. The outline is still 150 × 115 mm.
- U12 now limits J3 at 5.97 A nominal (R63 249 Ω, R64 511 Ω). U6 and U11 trip at 3.50 A each (R27 and R61 953 Ω). With tolerances the lowest limit in [this estimate](Simulation/B119/Results/Limits.csv) is 5.1 A.
- **Split J3 off-board and fuse every branch for its own wire, about 1 A for a Teensy.** The board only limits at about 6 A, which can overheat thin wire. An unfused short on any branch turns off everything on 5 V.
- J3 at 5 A gives about 4.90 V at the load. A slow regulator with weak capacitors could dip to 4.79 V during a 0 to 5 A step. See [the checks](Simulation/B119/Results/Review.txt).
- J3 has no undervoltage latch. Between about 6 and 7 A U12 holds the current, the voltage sags, PG drops and U12 heats up until it shuts down.
- Continuous 5 A needs airflow or the heat spreader. The B1.19 temperatures were too low. Use the B1.22 numbers above.

## Retained from B1.18

**Keep the computers disconnected during bring-up.** Nothing here has been tested on hardware.

- PG24 now holds DELAY low through R127 until BUS24 is valid, and resets it when U4 drops out. Slow input ramps and input dips no longer latch the board off in the [supervisor screen](Simulation/B118/Results/Supervisor.csv).
- A J8 fault now latches **J8 only**. U26 compares J8UV with DELAY and pulls READY3 low. The trip point is about 2.91 V.
- J2 has the same protection. U28 pulls READY1 low below about 10.45 V and latches **J2 only**.
- RT1 (12 V area, about 71 °C) shuts off J2 only. RT2, RT3 (about 76 °C) and RT4 (about 80 °C, beside U2) latch the **whole board**. An open or shorted sensor does the same as a hot one.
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

**Reviewed and left unchanged.** C126–C128: the 12 V load step stays within 11.4 to 12.4 V even at 220 mΩ per capacitor, so the unpublished ESR is not critical behind R111–R113. Mounting hole at (98.9, 121.5): the nearby capacitor C136 is gone, so clearance there is no longer tight.

## Retained from B1.17

- Moved L9, adjusted nearby diodes and C37, enabled missing-courtyard errors and updated Dog.pretty. All 328 footprints have courtyards. [Added envelopes](New-courtyards.csv) use body estimates and pad sizes. Check vendor tolerances before release.
- Replaced the three legacy capacitor types. Added two mounting points on the capacitor extension. See [mechanical parts](Cooling-BOM.csv) and the [order hold](Pre-order-review.md).

## Output hardware

- RT4 sits 4 mm from U2 and feeds U25. The three rail overvoltage monitors are on U8.
- J3 and J8 use the AMASS XT60-F. Pad 1 is ground and pad 2 is positive. J21 to J25 use the Molex 47053-1000 fan header. Do not mate while powered. See the caution at the top about mixing up plugs.
- Eight polarized capacitors live on the PCB. C126–C128 add 1,680 µF to J2 through R111–R113. C129–C130 add 3,000 µF to J3 and C131–C133 add 4,500 µF to J8. Pad 1 is positive. Do not duplicate [these parts](Load-BOM.csv) in the harness.
- D39 clamps Q5 gate to source. R96 raises the available gate drive and R110 isolates the ramp capacitors from the gate during faults. The main Q5-to-L9 path is now 1.50 mm wide. TP21 senses the actual output. Multiply its high-impedance reading by 4.57. TP17 only indicates permission for the ramp.
- The R98–R100 precheck can energize J2 even with Q5 off. R107 helps discharge J2 after input removal. The fans may twitch at power-up. Keep other electronic loads disabled until the final rail is valid. Use external pull-ups to a compatible 3.3 V reference for TP18 and TP20. Do not pull up TP3 or TP17 externally.

## Assembly

150 × 115 mm, two 70 µm copper layers, 1.6 mm FR4. Six mounting holes and seven thermal contact locations. The capacitor strip extends 15 mm beyond the old outline and spreader. Check support, vibration, lead clearance and insulation. The connector models are simplified fit references. Use manufacturer drawings for mating clearance.

[BOM.csv](BOM.csv) covers 330 fitted parts. [JLC-BOM.csv](JLC-BOM.csv) and [JLC-CPL.csv](JLC-CPL.csv) cover 309 surface-mount placements, 158 front and 151 rear. [Secondary-BOM.csv](Secondary-BOM.csv) covers the eight connectors, five dials and eight capacitors for separate through-hole assembly. The 23 test pads require no components. JLC-CPL.csv follows JLCPCB's rules, not KiCad's raw values: back-side angles are 180° minus the KiCad angle, some chips have an extra correction, and Q1 and Q5 are placed by the centre of their pads. Do not replace it with a plain KiCad export. Confirm stock and check pin 1 of every chip and diode in the JLCPCB preview. B1-Gerbers.zip is a review export.

- U4 has four 0.30 mm thermal drills beneath the package, outside the cross-shaped mask and windowed paste openings. Keep the vias tented on both faces. Have the assembler confirm mask retention and pad planarity or require filled and plated vias. Verify the RGE and RPW footprints, 0.20 mm pad separations, mask dams, paste, reflow and X-ray inspection with the assembler. See [JLCPCB process limits](https://jlcpcb.com/capabilities/pcb-capabilities).

## Conversion and cooling

Install all seven dielectric thermal interfaces and a cooled chassis before simultaneous full load. See Cooling-BOM.csv and B112-spreader.step. The adapter alone cannot establish the required thermal resistance. Verify it with thermocouples on the assembled board. Start with dummy loads. The 12 V temperature interlock latches J2 off until input power is cycled. See [model results](Pre-order-review.md) for limitations.

All three TPS56637 converters run at nominal 500 kHz in forced continuous mode. Synchronous rectification cuts loss in the old catch diodes. All share one ground and protected input.

| Converter | Raw target | Feedback kΩ | L | Nominal ceramic bank |
|---|---|---|---|---|
| U1 | 12.06 V | 19.1 / 1 | 6.8 µH | 88 µF |
| U2 | 5.10 V | 7.5 / 1 | 3.3 µH | 88 µF |
| U3 | 3.384 V | 4.64 / 1 | 2.2 µH | 88 µF |

R34/R35 retain the 3.3 V OV setting with tighter tolerances. READY1 and READY2 gate U15 and U12 respectively. A missing READY signal keeps that output off. U15 and U12 limit around 5.97 A each. These are design estimates. Check both switches in each parallel pair for current sharing.

## Protection and diagnostics

J1 feeds F1 and Q1. D5 clamps gate bias. D1 suppresses brief spikes on PRE24. Q1 protects against reversed input on a discharged board only. U4 controls startup and disconnects BUS24 on input faults. F9 through F11 feed three synchronous converters. F2 feeds U15 followed by Q5 and J2. Feedback and compensation stay upstream of U5 through U7. U12 protects J3. U17 protects J8. The 12 V, 5 V and 3.3 V outputs each have a transient suppressor. D22 through D25 limit negative transients on the switched buses.

| Path | Devices | Nominal design settings | Status |
|---|---|---|---|
| 24 V input | TPS26630 U4 | UV start 20.4 V, UV off 19.1 V, OV off 27.0 V, overload about 5.83 A | PG24, red D6 for input faults |
| 12 V | U5 + U10 | OV 13.20 V, 3.50 A nominal per device, PG rising 10.87 V | PG1, green D8 |
| 5 V | U6 + U11 | OV 5.48 V, 3.50 A nominal per device, PG rising 4.33 V | PG2, green D12 |
| 3.3 V | U7 + U16 | OV 3.55 V, breakers 3.50 A each, PG rising 2.84 V | PG3, green D20 |

The raw bank column counts four 22 µF ceramics per converter, before DC bias. Each also has a local 1 µF part. Downstream bulk is separate.

The 6 A marking is the external source limit. F1 is a 7 A wiring fuse and may never open on a current-limited supply. The nominal electronic trip values include operating headroom. Loads are limited to 2.5 A for the five fans together, 5 A at J3 and 3 A at J8. Do not draw the trip current continuously. Thresholds vary with tolerances, temperature and transient timing. The input overvoltage trip is 27.0 V nominal (26.4 to 27.6 V) and it releases near 25.2 V (24.4 to 26.0 V), so the board restarts by itself at 24 V. Disconnect after a fault and check the cause.

U4 MODE floats for latch-off on overload. U5–U7, U10, U11 and U16 use the latch-off breaker variant with open ITIMER for the shortest blanking. U5, U6 and U7 have 10 nF ramp capacitors. U12 and U17 use 47 nF. U15 uses 1 nF. R17, R28 and R39 bleed the protected buses. Verify residual voltage before handling. RT1 has an 80.6 kΩ pull-up, RT2 and RT3 have 68 kΩ and RT4 has 59 kΩ. A 4250 K model gives trips near 71 °C for RT1, 76 °C for RT2 and RT3 and 80 °C for RT4. Sensor position and lag can hide hotter components. Check temperatures at the actual devices and validate the threshold under load.

- TP1 OFF is a dry contact or open-drain shutdown to TP2 GND. Leave open to run. Pulling OFF low now sets a latch. After correcting the fault, disconnect 24 V and let PRE24, the supervisor and the rails discharge before restarting. TP3 PG24 is for a high-impedance meter only and reads about 1.7 V in normal use. Never add a pull-up or a logic input to it. TP4 is the protected 24 V bus.
- TP5 FLT_N is diode coupled to U4's fault output. Use a weak 3.3 V pull-up and verify the receiver's low threshold including D7's forward drop. Use a buffer when needed. Avoid any backfeed when the controller is unpowered.
- TP6/9/12 report PG1/2/3. The PG signals are locally biased to roughly 2.79, 2.98 and 3.00 V at nominal output. TP7/10/13 measure the three protected rails upstream of the final output stages. TP8/11/14 are grounds. Check signal extremes and use fail-safe, buffered logic before connecting a Teensy. A green LED confirms the breaker PG condition only. A downstream blown fuse or cable drop can leave a load unpowered.
- U5 through U7 block reverse current into their converters. Never backfeed an output. Keep USB power and independent 5 V sources isolated.

## Independent overvoltage interlock

U8 monitors the original three raw outputs upstream of U5–U7. U9 supplies the 2.5 V reference from a PRE24-powered shunt supply. U8's fourth channel holds U4 in shutdown after a trip. Red D27 indicates the low OFF state, including manual disable. D28–D30 absorb brief positive excursions while the input switch opens. Treat all faults as requiring inspection. Do not reset into a persistent fault.

The latch and the TVS do not guarantee survival of a shorted converter. See the fault checks before use.

U5, U6 and U7 start first. PG1, PG2 and PG3 enable U10, U11 and U16 respectively. C103 adds delay on READY1 for U15. C104 adds a smaller delay on READY3 for U17. READY2 has no added delay. These delays start at independent PG releases and cannot enforce relative order under all conditions. The green LEDs indicate primary PG only. Measure TP15 (READY1) and TP16 (READY2) on the back before applying full load. Allow about 71 mV typical switch loss at 5 A with both devices conducting. See Pre-order-review.md for cable limits and required startup checks.

## Load sequencing

Connect TP17 (J2PG), TP18 (J3PG) or TP20 (J8PG) to the corresponding load controller only through suitable fail-safe logic. All three are on the back. Use a common reference. TP17 has an onboard divider to START12 and controls Q6. Do not drive it or add another pull-up. Use a suitable external pull-up on TP18 and TP20 if needed. Check voltage and PG together before enabling load current. Keep loads disabled during startup, brownout, absent power and faults. These signals do not turn off attached equipment automatically.

## Keyed service harness

**Port order from the 12 V end: fan ports J21 to J25, then J3 and J8** at x = 85 and 115 mm. Read both faces and check polarity. Label each harness with its voltage.

J3 feeds an off-board splitter through an XT60-M plug. Keep that lead short and heavy, 14 AWG copper is suitable, with strain relief. Give each branch its own fuse sized for its wire. Include every transition, crimp, fuse and return in the voltage-drop test. Use a regulated 24 V source within ±1% for qualification.

Use the [harness schedule](Keyed-harness.csv). Restrain all leads mechanically. J1 is an XT60 of the opposite gender to the outputs. J3 and J8 share one connector type, so only the labels tell them apart. Never connect the 24 V input harness to an output. Verify polarity and voltage on each disconnected lead before mating.

## Cable map

| Port | Supply | Allocation | Fuse |
|---|---|---|---|
| J1 | 24 V in | 6 A current-limited source | F1 7 A |
| J21–J25 | 12 V | Five fans, 0.5 A each | F2 7 A, U15 and Q5, then F21–F25 1.1 A resettable |
| J3 | 5 V | 5 A total, split off-board with a fuse per branch | U12 active limiter, 5.97 A nominal |
| J8 | 3.3 V | 3 A optional external electronics | U17 limiter 3.65 A nominal |

Fuses protect wiring under suitable faults. They do not set precise current limits. Use wire sized for the fuse and validate time-current curves, DC interruption capability and ambient derating before release. Keep 5 V leads short and measure at the load. U6 and U11 share the J3 path. Both must open for isolation.

## Leg changes required before connection

The revised sibling leg schematic separates LEG_5V (U1 VIN pin 48 and C1 positive) from BT1 servo positive. Feed each LEG_5V from its own fused branch of the J3 splitter, with a matching ground return per leg. Keep the servo measurement path on BT1. Physically remove any old VIN connection to servo power and verify isolation with power off. Isolate VUSB from VIN per PJRC before using USB and external power together.

Vout currently connects U1 pin 46 (3V3), R1–R3 and U2–U4 VIN. Leave this intact by default and leave J8 disconnected. For external operation split that net and fit a break-before-make selector or mutually exclusive jumper on each leg. Connect the sensor and pull-up side to ONE source. Never drive the Teensy 3V3 output. Prevent I2C or ALERT pull-ups from feeding an unpowered controller, using bus isolation if independent sequencing is possible. See the [leg wiring](../leg/README.md).

## Sizing and losses

- **The computer is a LattePanda Sigma and this board does not power it.** Its [documentation](https://docs.lattepanda.com/content/sigma_edition/Powering_On/) asks for 12 to 20 V from a supply of at least 90 W. J3 is too low in voltage and the 12 V supply is only for fans. Never connect it to raw 24 V.
- PJRC quotes roughly 100 mA for the related Teensy 4.0 at 600 MHz. Use 150 mA per 4.1 for preliminary planning, plus 20 mA per leg for sensors, LEDs and pull-ups. Four legs need about 0.7 A of the 5 A. Measure with real firmware and peripherals.
- INA228 ICs alone use 12 × 0.64 mA typical or 13.2 mA maximum combined. Allow 80 mA total for populated breakouts until measured. If switched to J8, count that load there instead. The fans are the only 12 V loads.

## Version history

| Revision | What changed |
|---|---|
| [A1](archive/version00000/) | Original board with three Pololu converter modules. |
| [B1.2](archive/version00001/) | Replaced the modules with three buck converters built directly on the PCB. |
| [B1.3](archive/version00002-OFFICIAL/) | Reduced the board from 202 × 116 mm to 150 × 89 mm. |
| [B1.4](archive/version00003/) | Tried a 32-layer layout with components on both sides. |
| [B1.5](archive/version00004/) | Returned to two layers and kept double-sided assembly at 150 × 68 mm. |
| [B1.6](archive/version00005/) | Added electronic switching at the input and on the three output rails. |
| [B1.7](archive/version00006/) | Added an independent circuit to monitor the three main rail voltages. |
| [B1.8](archive/version00007/) | Split the 12 V and 5 V current paths across parallel switches to reduce losses. |
| [B1.9](archive/version00008/) | Revised the LattePanda supply to avoid manual voltage adjustment. |
| [B1.10](archive/version00009/) | Reworked the LattePanda connection around a 20 mΩ branch resistance target. |
| [B1.11](archive/version00010/) | Added a fourth converter so the legs and computer have separate 5 V supplies. |
| [B1.12](archive/version00011-OFFICIAL/) | Revised cooling, startup and the 3.3 V path. This is the pre-validation copy. |
| [B1.12 validation](archive/version00012/) | Same revision with the simulation folder and validation results. |
| [B1.13](archive/version00013/) | Changed J2 and J8 from XT60 sockets to fixed leads and revised the four leg branches. |
| [B1.14](archive/version00014/) | Added a controlled 12 V startup ramp and corrected the inductor markings in the 3D view. |
| [B1.15](archive/version00015/) | Added a 12 V short check before startup, revised the ramp and added L9 and D35. |
| [B1.16](archive/version00016/) | Onboard capacitor banks, keyed output connectors, fourth overvoltage monitor and gate protection. |
| [B1.17](archive/version00017-OFFICIAL/) | Added thermal and J8 shutdown, revised leg startup, cleared courtyard overlaps and supported the capacitor strip. |
| [B1.18](archive/version00018/) | Fixed false shutdowns on slow starts and input dips, limited 12 V and 3.3 V faults to their own outputs and raised the thermal trips. |
| [B1.19](archive/version00019/) | Replaced the five 5 V ports with one 5 A output and removed the leg converter. |
| [B1.20](archive/version00020/) | Moved the 12 V and 3.3 V outputs beside the 5 V output and made all three XT60 sockets. |
| [B1.21](archive/version00021/) | Replaced the 12 V XT60 with five 4-pin fan ports, each with its own speed dial. |
| [B1.22](archive/version00022-OFFICIAL/) | Fixed eight faults found in the full test: overvoltage restart, reversed plug, 3.3 V short, U2 cooling, J8 spacing, soldering and labels. |
| **B1.23** | Added 28 test pads and printed the polarity and voltage beside every test pad. |

The archive goes from A1 to B1.2. There are no separate B1 or B1.1 snapshots.

