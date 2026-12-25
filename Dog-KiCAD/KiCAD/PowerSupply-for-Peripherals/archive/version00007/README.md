# Robotic Dog B1.8 | Protected logic supply

Read [the pre-order review](Pre-order-review.md) before fabrication. Open PowerSupply.kicad_pro in the main PowerSupply directory. B1.7 is preserved in archive/version00006. This is an engineering prototype for a regulated 24 V DC source with adjustable current limit. Exclude servo loads. Keep battery packs and live electronics disconnected during initial qualification.

## Mechanical and assembly changes

- Board outline 150 × 100 mm, 1.6 mm FR4, F.Cu and B.Cu each 70 µm finished. The outline centerline defines the dimensions. The stroke adds 0.1 mm to the reported Gerber bounding box. Four 3.4 mm mounting holes on a 140 × 90 mm pattern, 5 mm inset. Mounting centers are unchanged from B1.7. Check rear component height, cable support, cooling and electrical clearance from the chassis.
- 178 fitted parts, 137 front and 41 rear. 170 SMT placements and eight separately installed XT60 connectors. The 16 test pads need no parts. Use B1-Gerbers.zip, JLC-BOM.csv and JLC-CPL.csv together. BOM.csv includes through-hole parts. Check pad 1, pin polarity, package centers and the manufacturer's rotations in the assembly preview. New parts use the KiCad local zero orientation as a starting point. Verify the rear polarity in particular.
- U4 has four 0.30 mm thermal drills beneath the package, outside the cross-shaped mask and windowed paste openings. Keep the vias tented on both faces. Have the assembler confirm mask retention and pad planarity or require filled and plated vias. Verify the RGE and RPW footprints, 0.20 mm pad separations, mask dams, paste, reflow and X-ray inspection with the assembler. See [JLCPCB process limits](https://jlcpcb.com/capabilities/pcb-capabilities).
- JLC-Availability.csv captures a catalog lookup, without stock reservation. In particular C1954903 had six for three required and C1356419 had eight for one required. Confirm waste, pricing, minimum placements and allocation. Some 3D models are approximate local VRML geometry. Use vendor drawings for mechanical review.

## Protection and diagnostics

J1 feeds F1 and Q1. D5 clamps gate bias. D1 suppresses brief spikes on PRE24. Q1 protects against reversed input on a discharged board. U4 controls startup and disconnects BUS24 on input faults. F9 through F11 feed the three converters. Feedback and compensation stay upstream of U5 through U7. The breakers feed the original output fuses. Each output connector has its own transient suppressor. D22 through D25 limit negative transients on the switched buses.

| Path | Devices | Nominal design settings | Status |
|---|---|---|---|
| 24 V input | TPS26630 U4 | UV start 20.4 V, UV off 19.1 V, OV off 26.4 V, overload about 5.83 A | PG24, red D6 for input faults |
| 12 V | U5 + U10 | OV 13.20 V, 3.18 A nominal per device, PG rising 10.87 V | PG1, green D8 |
| 5 V shared | U6 + U11 | OV 5.48 V, 3.18 A nominal per device, PG rising 4.33 V | PG2, green D12 |
| 3.3 V | U7 | OV 3.55 V, breaker 3.50 A, PG rising 2.84 V | PG3, green D20 |

The 6 A marking is the external source limit. F1 is a 7 A wiring fuse and may never open on a current-limited supply. The nominal electronic trip values include operating headroom. The original loads remain limited to 5 A, 5 A shared, and 3 A. Do not draw the trip current continuously. Thresholds vary with tolerances, temperature and transient timing. The nominal input OV release is about 24.7 V. Disconnect after a fault and check the cause.

U4 MODE floats for latch-off on overload. U5–U7 and U10–U11 use the latch-off breaker variant with open ITIMER for the shortest blanking. A 10 nF ramp capacitor is fitted on each primary stage. R17, R28 and R39 bleed the protected buses. Verify residual voltage before handling. RT1 through RT3 inhibit each breaker as local board temperature rises. At nominal rail voltages, a first-order 4250 K thermistor model predicts local trips near 61, 69 and 72 °C respectively, with automatic restart on cooling. These are local sensors. They may miss hot spots on the converters, fuses and connectors. Characterize them under airflow extremes. Demand can restart unexpectedly after UV, OV or temperature recovery.

- TP1 OFF is a dry contact or open-drain shutdown to TP2 GND. Leave open to run. Pulling OFF low now sets a latch. After correcting the fault, disconnect 24 V and let PRE24, the supervisor and the rails discharge before restarting. TP3 PG24 requires a pull-up to the receiving logic supply. TP4 is the protected 24 V bus.
- TP5 FLT_N is diode coupled to U4's fault output. Use a weak 3.3 V pull-up and verify the receiver's low threshold including D7's forward drop. Use a buffer when needed. Avoid any backfeed when the controller is unpowered.
- TP6/9/12 report PG1/2/3. The PG signals are locally biased to roughly 2.79, 2.98 and 3.00 V at nominal output. TP7/10/13 measure the three protected rails before branch fuses. TP8/11/14 are grounds. Check signal extremes and use fail-safe, buffered logic before connecting a Teensy. A green LED confirms the breaker PG condition only. A downstream blown fuse or cable drop can leave a load unpowered.
- U5 through U7 block reverse current into their converters. J3 through J7 still share one bus. An external supply on one of those connectors can energize the others. Keep USB power and independent 5 V sources isolated.

## Independent overvoltage interlock

U8 monitors the three raw converter outputs upstream of U5–U7. U9 supplies the 2.5 V reference from a PRE24-powered shunt supply. U8's fourth channel holds U4 in shutdown after a trip. Red D27 indicates the low OFF state, including manual disable. D28–D30 absorb brief positive excursions while the input switch opens. Treat all faults as requiring inspection. Do not reset into a persistent fault.

## Fault limits to verify before deployment

A shorted buck switch could expose the upstream capacitors and rail breaker to the 24 V source. The TPS259474 recommended input ceiling is 23 V, with 28 V absolute maximum. The 5 V and 3.3 V regulator banks are 10 V parts. The downstream OV cutoffs cannot guarantee survival of that fault or bound every transient to a safe load voltage. Review upstream fault-energy containment and load absolute maximum limits before connecting computers. D1 cannot absorb indefinite source overvoltage. Use a regulated, protected supply within its ratings.

U5 and U6 start first. PG1 and PG2 enable U10 and U11 respectively. The green LEDs indicate primary PG only. Measure TP15 (READY1) and TP16 (READY2) on the back before applying full load. Allow about 71 mV typical switch loss at 5 A with both devices conducting. See Pre-order-review.md for cable limits and required startup checks.

## Keyed service harness

Keep the board-side XT60 leads captive with strain relief. The exposed XT60s can cross-mate. Keyed-harness.csv specifies the detachable ends with different Mini-Fit Jr. circuit counts for 12 V, PC, leg and sensor service. Mark both ends and verify connector cavity numbering with continuity tests before assembly. Leave unused cavities empty. Use one mating pair per port. For a 16 AWG draft assembly, allow two Molex 39-00-0039 receptacle contacts and two 39-00-0084 plug contacts per lead pair. Confirm crimp tooling, insulation OD, current derating, key fit and voltage drop. These are external harness components, outside the SMT order. See the [Molex connector selection tables](https://www.tti.com/content/dam/tti-commons/supplier/molex/doc/molex-mini-fit-jr-connectors-datasheet-specifications.pdf).

## Circuit design

Three independent 260 kHz asynchronous buck converters give local regulation and avoid forcing the smaller rails through the 12 V converter. A linear implementation would dissipate 217.1 W at the specified loads. Fixed feedback ratios reduce the number of components. The main tradeoffs are Schottky losses at low duty cycles and little current headroom at 5 A. No converter daughterboards are required.

| IC | Target | Shielded inductor | Output bank | Ideal ripple, peak to peak | Peak current |
|---|---|---|---|---|---|
| U1 LM2678SX-12 | 12 V / 5 A | 33 µH | 3 × 47 µF / 25 V | 0.70 A | 5.35 A |
| U2 LM2678SX-ADJ | 5.082 V raw / 5 A | 22 µH | 3 × 100 µF / 10 V | 0.70 A | 5.35 A |
| U3 LM2678S-3.3 | 3.3 V / 3 A | 22 µH | 3 × 100 µF / 10 V | 0.50 A | 3.25 A |

Estimates use ΔI = Vout × (1 − Vout/Vin) / (L × f) at 24 V, nominal L and 260 kHz. At 225 kHz and −20% L, ideal peaks reach approximately 5.51, 5.50 and 3.36 A. TI lists 5.75 A minimum current limit across temperature. Bias, heating, tolerances and load steps warrant testing. L1 uses a Bourns SRP1770TA. L2 and L3 use KOHERelec MDA1870 parts with 13.5 A typical saturation and temperature-rise currents.

U1 has six parallel and U2/U3 each have four parallel 4.7 µF / 50 V KEMET T495 input capacitors plus 100 nF ceramic bypass. The input ripple estimate peaks near 2.5 A RMS per bank. Confirm hot ripple ratings, surge reliability and ESR before procurement. The 12 V bank uses three KEMET T495 47 µF parts rated 25 V with 100 mΩ maximum ESR each. The other two banks use TI table 7-5 C4 parts. Avoid substitutions without rechecking loop stability. The 10 nF bootstrap value follows TI section 7.1.6 and the design examples. The design uses the 10 nF value from TI section 7.1.6 and its worked examples. Check switching waveforms on hardware.

SW connects to the Schottky cathode, bootstrap and inductor. U2 senses the raw output through R57/R58. U1 and U3 sense directly. ON/OFF floats high internally. Tab and pin 4 are grounded. Ground pours on both sides share heat through stitching vias. At 5 V / 5 A the catch diode averages roughly 4 A, so verify D3 temperature closely. U1 can have unusual overload recovery near or above 50% duty cycle per TI section 7.1.7. Test restart under load especially before battery operation.

## Cable map

On every XT60, pad 1 at the beveled end is ground and pad 2 is positive. Confirm molded marks against continuity before assembly. J1 takes 24 V only. Outputs can physically be interchanged. Mark both ends by voltage, use different sleeve colors and cap unused sockets. A wrong plug can apply 12 V to 5 V electronics.

| Port | Supply | Allocation | Fuse |
|---|---|---|---|
| J1 | 24 V in | 6 A current-limited source | F1 7 A |
| J2 | 12 V | 5 A spare | F2 7 A |
| J3 | 5 V | 3 A budget for LattePanda Gen 1 CN2 5V and GND | F3 4 A |
| J4–J7 | 5 V | 0.5 A per leg, VIN and GND | F4–F7 1 A each |
| J8 | 3.3 V | 3 A optional external electronics | F8 4 A |

Fuses protect wiring under suitable faults. They do not set precise current limits. Use wire sized for the fuse and validate time-current curves, DC interruption capability and ambient derating before release. Keep 5 V leads short. Measure at CN2 during boot. J3–J7 share 5 A total. U6 and U11 share the 5 V path. Both must open for isolation.

## Leg changes required before connection

The exported leg netlist shows BT1 positive, C1 positive, U1 VIN pin 48 and U2–U4 VBUS and VIN+ on PowerSupply1+. Disconnect U1 VIN from that bus first. Leave the servo measurement path with the servo source. Route the new 5 V lead only to Teensy VIN, with a local bypass capacitor and a matching ground return. Keep motor current out of logic return wiring. Provide a common signal reference as needed. Verify no continuity between VIN and servo positive. Isolate VUSB from VIN per PJRC before using USB and external power together.

Vout currently connects U1 pin 46 (3V3), R1–R3 and U2–U4 VIN. Leave this intact by default and leave J8 disconnected. For external operation split that net and fit a break-before-make selector or mutually exclusive jumper on each leg. Connect the sensor and pull-up side to ONE source. Never drive the Teensy 3V3 output. Prevent I2C or ALERT pull-ups from feeding an unpowered controller, using bus isolation if independent sequencing is possible. The original leg files are unchanged.

## Sizing and losses

- Gen 1 LattePanda documentation lists 1.6 A compute load and about 2 A boot. Reserve 3 A for startup and peripherals. PJRC quotes roughly 100 mA for the related 4.0 at 600 MHz. Use 150 mA per 4.1 for preliminary planning, plus 20 mA per leg for sensors, LEDs and pull-ups. Measure with real firmware and peripherals. Four legs plus computer give about 2.28 A computing or 2.68 A boot under these assumptions.
- INA228 ICs alone use 12 × 0.64 mA typical or 13.2 mA maximum combined. Allow 80 mA total for populated breakouts until measured. If switched to J8, count that load there instead. No identified 12 V loads.

Total target output is 95.31 W at the converter outputs. An assumed 85% combined efficiency implies 4.67 A at 24 V and about 16.8 W of heat. Provide airflow and verify with a thermal soak. This is an estimate.


## Commissioning and release gates

1. Check actual footprints and polarity, verify no shorts, inspect hidden solder joints and confirm all test point nets. Start unloaded with a switched-off floating bench supply set to 24 V and a low current limit. Investigate sustained limiting. Do not hot-plug.
2. Verify startup ramps, all rails, PG and shutdown before applying dummy loads. Scope inrush, bus ringing and ripple. Test UVLO, OT, overload, reverse-current blocking, fuse coordination and fault recovery on a protected fixture. Test OV circuitry separately with isolated, limited stimulus within each component's rating. Do not overdrive the populated 10 V capacitor banks.
3. Increase loads in steps, then test simultaneous targets to thermal equilibrium with intended cooling. Check copper, vias, rectifiers, switches, connectors, fuse temperature and the remote load voltages. Verify ESD performance and switching stability. Only a simplified supervisor model has been simulated. Hardware fault injection, full converter simulation and thermal qualification remain open.
4. Battery operation remains outside this release. Select the pack, discharge envelope, BMS with cell protection, pack-side fuse and cable, charger and independent cutoff together. Check fault interruption ratings and reset thresholds. At low pack voltage the current limit can prevent full power. Do not connect an unqualified pack.

KiCad ERC, DRC and schematic parity reports are included. Configured checks exclude some categories listed in the reports. CAD checks do not establish safe operating ratings.

- [TI TPS26630 design and RGE land pattern](https://www.ti.com/lit/ds/symlink/tps2663.pdf)
- [TI TPS259474L protection, timing and RPW drawing](https://www.ti.com/lit/ds/symlink/tps25947.pdf)
## References

- [TI LM2678, Rev L](https://www.ti.com/lit/ds/symlink/lm2678.pdf)
- [Bourns SRP1770TA](https://www.bourns.com/docs/Product-Datasheets/SRP1770TA.pdf)
- [MDD SK86C](https://jlcpcb.com/partdetail/C64338)
- https://docs.lattepanda.com/content/1st_edition/power_on/
- https://www.pjrc.com/store/teensy41.html
- https://www.ti.com/product/INA228

- [Vishay SUM110P06-07L](https://www.vishay.com/docs/72439/sum110p06-07l.pdf)
- [Diodes Inc. BZT52C12](https://www.diodes.com/part/view/BZT52C12)
- [Yageo 4.7 kΩ](https://yageogroup.com/component-documentation/download/specsheet/RC1206FR-074K7L)
- [KEMET input ripple data](https://search.kemet.com/component-documentation/download/specsheet/T495D475K050ATE300)
