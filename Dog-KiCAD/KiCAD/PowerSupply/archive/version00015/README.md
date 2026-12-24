# Robotic Dog B1.15 | Protected logic supply

[Version history and current protection summary](README-Versions.md)

**Order on hold.** Read the [simulation findings and rerun instructions](Simulation/README.md). The pre-validation snapshot is in archive/version00014.

Read [the pre-order review](Pre-order-review.md) before fabrication. Open PowerSupply.kicad_pro in the main PowerSupply directory. B1.13 is preserved in archive/version00014. This is an engineering prototype for a regulated 24 V DC source with adjustable current limit. Exclude servo loads. Keep battery packs and live electronics disconnected during initial qualification.

## B1.15 changes

J2 has a limited-current test path through R98–R100. U22 inhibits Q5 when the sensed voltage is too low. A disconnected output can charge to full rail voltage even with Q5 off. Disconnect power and verify discharge before service. C109 is now 100 nF. L9 and D35 limit the initial rate of current rise and provide a freewheel path. See [component history](Component-changes.csv) and [connector nets](Connector-audit.csv).

The fast-step model depends on external capacitors at the loads. See [load requirements](Load-BOM.csv). These are proposed harness requirements, excluded from JLC assembly. Read the [limitations](Pre-order-review.md) before selecting or connecting loads.

## Retained features

L1, L2, L3 and L4 are the 12 V, PC, 3.3 V and leg buck inductors respectively. Their 3D artwork now shows 6R8, 3R3, 2R2 and 3R3. These are nominal values in µH. The supplier may mark packages differently. No additional converter was added.

Q5 adds a controlled ramp to J2. R91 and R92 bias TP17. Q6 releases the Q7 clamp when both U15 and U22 release J2PG. R95, R96 and C109–C110 then raise the Q5 gate using VIN1. C111–C124 provide downstream charge storage. The receiver-side leg capacitors C105–C108 also increased. The nominal leg breaker setting and four individual current limits were preserved.

The current results are [here](Simulation/B115/Results/Review.txt). Earlier Simulation/Results and Validation tables are historical B1.13 outputs. Run.cmd now runs only the B1.15 checks.

## Harness

**J2 and J8 are now fixed wire connections. Do not install XT60s there.** Solder 14 AWG copper pairs on the front, pad 1 ground and pad 2 positive. Inspect the solder joints, limit rear protrusion, insulate exposed metal and provide chassis strain relief. Leave unused outputs bare and protected. Keep J8 at or below 100 mm per conductor with at most 4 mΩ for all joints and contacts. Use distinct keyed ends if detachable service is required. Keep 24 V, 12 V, 5 V and 3.3 V harnesses separate.

Use the [simulation report](Simulation/README.md) before powering the board. Keep J2 loads gated off until both TP17 and the output voltage are valid. The new Q5 ramp follows U15. TP17 combines U15 status with the U22 precheck. J2 and J8 share the original two-pin schematic graphic with the 5 V ports. Their footprint is Dog:Lead14. B112-spreader.step retains its original name because the seven interfaces and hole pattern did not move.

## Mechanical and assembly changes

- Board outline 150 × 100 mm, 1.6 mm FR4, F.Cu and B.Cu each 70 µm finished. The outline centerline defines the dimensions. The stroke adds 0.1 mm to the reported Gerber bounding box. Four 3.4 mm mounting holes on a 140 × 90 mm pattern, 5 mm inset. Mounting centers are unchanged from B1.13. Check rear component height, cable support, cooling and electrical clearance from the chassis.
- 304 BOM lines including two manual harness pairs. 296 SMT placements (176 front and 120 rear), six through-hole XT60s and two fixed wire pairs. The 20 test pads need no parts. Use B1-Gerbers.zip, JLC-BOM.csv and JLC-CPL.csv together. BOM.csv includes through-hole parts. Check pad 1, pin polarity, package centers and the manufacturer's rotations in the assembly preview. New parts use the KiCad local zero orientation as a starting point. Verify the rear polarity in particular.
- U4 has four 0.30 mm thermal drills beneath the package, outside the cross-shaped mask and windowed paste openings. Keep the vias tented on both faces. Have the assembler confirm mask retention and pad planarity or require filled and plated vias. Verify the RGE and RPW footprints, 0.20 mm pad separations, mask dams, paste, reflow and X-ray inspection with the assembler. See [JLCPCB process limits](https://jlcpcb.com/capabilities/pcb-capabilities).
- JLC-Availability.csv captures a catalog lookup, without stock reservation. All 76 part numbers covered at least one board at lookup. Confirm waste, pricing, minimum placements and allocation. Some 3D models are approximate local VRML geometry. Use vendor drawings for mechanical review.

## Conversion and cooling

Install all seven dielectric thermal interfaces and a cooled chassis before simultaneous full load. See Cooling-BOM.csv and B112-spreader.step. The adapter alone cannot establish the required thermal resistance. Verify it with thermocouples on the assembled board. Start with dummy loads. The 12 V temperature interlock can cycle in still air. See [model results](Pre-order-review.md) for limitations.

All four TPS56637 converters run at nominal 500 kHz in forced continuous mode. Synchronous rectification cuts loss in the old catch diodes. Separate PC and leg converters reduce shared voltage drop. All share one ground and protected input.

| Converter | Raw target | Feedback kΩ | L | Nominal ceramic bank |
|---|---|---|---|---|
| U1 | 12.06 V | 19.1 / 1 | 6.8 µH | 88 µF |
| U2 | 5.10 V | 7.5 / 1 | 3.3 µH | 66 µF |
| U3 | 3.384 V | 4.64 / 1 | 2.2 µH | 66 µF |
| U13 | 5.10 V | 7.5 / 1 | 3.3 µH | 66 µF |

R34/R35 retain the 3.3 V OV setting with tighter tolerances. U14 has a nominal 2.90 A breaker and 5.48 V OV threshold. READY1 and READY2 gate U15 and U12 respectively. A missing READY signal keeps that output off. U15 limits around 5.97 A and U12 around 3.65 A. These are design estimates. Check both switches in each parallel pair for current sharing.

## Protection and diagnostics

J1 feeds F1 and Q1. D5 clamps gate bias. D1 suppresses brief spikes on PRE24. Q1 protects against reversed input on a discharged board. U4 controls startup and disconnects BUS24 on input faults. F9 through F12 feed four synchronous converters. U13 feeds the legs through U14. F2 feeds U15 followed by Q5 and J2. Feedback and compensation stay upstream of U5 through U7. U12 replaces F3 on J3. U17 replaces F8 on J8. F2 remains. U18–U21 replace F4–F7. Each is followed by a 4.7 µH branch inductor (L5–L8), a 100 µF port capacitor and a clamp on the switch side. Inspect L5–L8 for vertical pad alignment in the assembly preview. Each output connector has its own transient suppressor. D22 through D25 limit negative transients on the switched buses.

| Path | Devices | Nominal design settings | Status |
|---|---|---|---|
| 24 V input | TPS26630 U4 | UV start 20.4 V, UV off 19.1 V, OV off 25.2 V, overload about 5.83 A | PG24, red D6 for input faults |
| 12 V | U5 + U10 | OV 13.20 V, 3.50 A nominal per device, PG rising 10.87 V | PG1, green D8 |
| 5 V PC | U6 + U11 | OV 5.48 V, 3.18 A nominal per device, PG rising 4.33 V | PG2, green D12 |
| 3.3 V | U7 + U16 | OV 3.55 V, breakers 3.50 A each, PG rising 2.84 V | PG3, green D20 |

The 6 A marking is the external source limit. F1 is a 7 A wiring fuse and may never open on a current-limited supply. The nominal electronic trip values include operating headroom. The original loads remain limited to 5 A at J2, 3 A at J3, 2 A total on J4–J7, and 3 A at J8. Do not draw the trip current continuously. Thresholds vary with tolerances, temperature and transient timing. The nominal input OV release is about 24.7 V. Disconnect after a fault and check the cause.

U4 MODE floats for latch-off on overload. U5–U7 and U10–U11, U14 and U16 use the latch-off breaker variant with open ITIMER for the shortest blanking. U5, U6 and U7 have 10 nF ramp capacitors. U12, U14 and U17 have 22 nF. U15 uses 1 nF. R17, R28 and R39 bleed the protected buses. Verify residual voltage before handling. RT1 through RT3 inhibit each breaker as local board temperature rises. At nominal rail voltages, a first-order 4250 K thermistor model predicts local trips near 62, 71 and 74 °C respectively, with automatic restart on cooling. These are local sensors. They may miss hot spots on the converters, fuses and connectors. Characterize them under airflow extremes. Demand can restart unexpectedly after UV, OV or temperature recovery.

- TP1 OFF is a dry contact or open-drain shutdown to TP2 GND. Leave open to run. Pulling OFF low now sets a latch. After correcting the fault, disconnect 24 V and let PRE24, the supervisor and the rails discharge before restarting. TP3 PG24 requires a pull-up to the receiving logic supply. TP4 is the protected 24 V bus.
- TP5 FLT_N is diode coupled to U4's fault output. Use a weak 3.3 V pull-up and verify the receiver's low threshold including D7's forward drop. Use a buffer when needed. Avoid any backfeed when the controller is unpowered.
- TP6/9/12 report PG1/2/3. The PG signals are locally biased to roughly 2.79, 2.98 and 3.00 V at nominal output. TP7/10/13 measure the three protected rails upstream of the final output stages. TP8/11/14 are grounds. Check signal extremes and use fail-safe, buffered logic before connecting a Teensy. A green LED confirms the breaker PG condition only. A downstream blown fuse or cable drop can leave a load unpowered.
- U5 through U7 block reverse current into their converters. J4 through J7 share U14 ahead of U18 through U21. Never backfeed an output. Keep USB power and independent 5 V sources isolated.

## Independent overvoltage interlock

U8 monitors the original three raw outputs upstream of U5–U7. U9 supplies the 2.5 V reference from a PRE24-powered shunt supply. U8's fourth channel holds U4 in shutdown after a trip. Red D27 indicates the low OFF state, including manual disable. D28–D30 absorb brief positive excursions while the input switch opens. Treat all faults as requiring inspection. Do not reset into a persistent fault.

## Fault limits to verify before deployment

A shorted buck switch could expose the upstream capacitors and rail breaker to the 24 V source. The TPS259474 recommended input ceiling is 23 V, with 28 V absolute maximum. All four raw output banks use 25 V ceramics. U14 protects the leg rail locally. U8 has no fourth rail sense input. The downstream OV cutoffs cannot guarantee survival of that fault or bound every transient to a safe load voltage. Review upstream fault-energy containment and load absolute maximum limits before connecting computers. D1 cannot absorb indefinite source overvoltage. Use a regulated, protected supply within its ratings.

U5, U6 and U7 start first. PG1, PG2 and PG3 enable U10, U11 and U16 respectively. C103 adds delay on READY1 for U15. C104 adds a smaller delay on READY3 for U17. READY2 has no added delay. These delays start at independent PG releases and cannot enforce relative order under all conditions. The green LEDs indicate primary PG only. Measure TP15 (READY1) and TP16 (READY2) on the back before applying full load. Allow about 71 mV typical switch loss at 5 A with both devices conducting. See Pre-order-review.md for cable limits and required startup checks.

## Load sequencing

Connect TP17 (J2PG), TP18 (J3PG), TP19 (LEGPG) or TP20 (J8PG) to the corresponding load controller only through suitable fail-safe logic. TP19 is on the front. The other three are on the back. Use a common reference. TP17 has an onboard divider to START12 and controls Q6. Do not drive it or add another pull-up. Use a suitable external pull-up on TP18–TP20 if needed. Check voltage and PG together before enabling load current. Keep loads disabled during startup, brownout, absent power and faults. These signals do not turn off attached equipment automatically. J4–J7 share one signal upstream of the individual latch-off switches.

## Keyed service harness

**Port order retained from B1.13.** J3 is the middle 5 V port at x = 85 mm, J5 is at x = 47 mm. Read both faces and check polarity. The actual order from the 12 V end is J2, J5, J4, J3, J6, J7, J8. Keep harnesses captive and individually identified.

J3 uses a single direct XT60-M to CN2 harness. Omit the intermediate Mini-Fit. Limit each conductor to 100 mm of copper 14 AWG with strain relief. Use a low-resistance termination suitable for CN2. Include every transition, crimp, adapter and return in the resistance test. Never force oversized wire into a contact. See the acceptance procedure in Pre-order-review.md. Use a regulated 24 V source within ±1% for qualification.


Use the [harness schedule](Keyed-harness.csv). Restrain all leads mechanically. J3–J7 use 5 V XT60 sockets with different current budgets. Never connect the 24 V input harness to an output. Use a dedicated keyed service boundary and keep the input captive. Verify polarity and voltage on each disconnected lead before mating.

## Cable map

On every XT60, pad 1 at the beveled end is ground and pad 2 is positive. Confirm molded marks against continuity before assembly. J1 takes 24 V only. Outputs can physically be interchanged. Mark both ends by voltage, use different sleeve colors and cap unused sockets. A wrong plug can apply 12 V to 5 V electronics.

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




























# Robotic Dog power supply | Version history

**B1.15 is the current prototype. Ordering is on hold.** Open [PowerSupply.kicad_pro](PowerSupply.kicad_pro) for the latest design. The links below open archived copies.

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
| **B1.15** | Added a 12 V short check before startup, revised the ramp and added L9 and D35. |

The archive goes from A1 to B1.2. There are no separate B1 or B1.1 snapshots.

## B1.15 | Current board

150 × 100 mm, two copper layers, parts on both sides. Designed for a regulated 24 V bench supply limited to 6 A. Servos use a separate supply.

| Output | Design allocation |
|---|---|
| J2 | 12 V at 5 A, fixed leads |
| J3 | 5 V at 3 A for the LattePanda |
| J4–J7 | 5 V at 0.5 A per leg, 2 A total |
| J8 | 3.3 V at 3 A, fixed leads |

### Protection built into B1.15

- **Input** — Fuse, reverse-polarity MOSFET, transient suppressor and electronic fuse with controlled startup, undervoltage, overvoltage and overload cutoff.
- **Outputs** — Electronic current limiting, reverse-current blocking on the main rails, transient clamps and individual current switches for the four legs.
- **Overvoltage shutdown** — A separate circuit monitors 12 V, computer 5 V and 3.3 V. It latches the input off after a trip. The leg supply has its own local protection.
- **12 V startup** — A small test current checks for a short before Q5 turns on. L9 slows the rise of fault current and D35 provides a path for inductor current during turn-off.
- **Temperature** — Three thermistors can disable the associated rail switches when the board gets hot.

### What still needs verification

1. **Rapid load changes.** Without extra capacitors at the loads, 17 of 24 modeled steps exceeded voltage limits. All 24 passed with the [proposed capacitors](Load-BOM.csv). Select actual parts and verify stability with the real wiring and loads.
2. **Short circuits.** The startup check blocked both modeled shorts. A short during operation still needs testing. Verify peak current, shutdown time and whether a fault on one leg affects the others. J2 can charge to full voltage through the test resistors even with Q5 off.
3. **Startup and cooling.** Verify Q5 against its safe operating limits during repeated hot starts. One simulation with no external J2 capacitor stopped early. Confirm cooling on the actual chassis before full-load use.
4. **Integration.** Verify that a failed converter cannot expose equipment to 24 V. Check leg wiring and keep servo power separate. Battery operation remains unverified.

See the [pre-order review](Pre-order-review.md), [connector audit](Connector-audit.csv) and [detailed project README](README.md).
