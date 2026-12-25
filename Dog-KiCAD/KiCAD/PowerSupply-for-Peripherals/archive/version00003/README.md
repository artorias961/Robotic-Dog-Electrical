# Robotic Dog | B1.4 • On-board buck converters

Open PowerSupply.kicad_pro in this top-level folder. archive/ contains the retired Pololu module design. Use the B1.4 KiCad files. Earlier static previews are obsolete. All conversion hardware is assembled on one board. Use only B1 files together. Prototype for a current-limited regulated 24 V source. No motor power. Read the leg wiring section before connecting electronics.

## B1.4 compact board

The outline is 150 × 68 mm. Four 3.4 mm non-plated M3 holes have centers 5 mm from the adjacent edges, on a 140 × 58 mm pattern. Update the mounting plate before installation. The seven output XT60 connectors have 19 mm pitch. Confirm housing clearance and cable strain relief with actual plugs. Use this revision’s CPL and Gerbers together. The previous 150 × 89 mm layout is under archive/version00002.

The power stages retain their rail ratings and regulator choices. The smaller board has less area for heat spreading. Recheck regulator and diode temperatures at simultaneous continuous loads with the intended airflow.

## Stackup and assembly review

Engineering prototype. The 32-layer count follows the requested maximum. The adjacent ground planes, parallel power distribution and via groups shorten the return paths and reduce distribution resistance. Extra layers add expense and heat capacity during soldering. No improvement in converter efficiency has been measured.

The KiCad 2.4 mm thickness and generated dielectric data are estimates. Get an approved JLCPCB stackup and DFM review before ordering, including copper weights, annular rings, plated 4.5 mm XT60 holes, lead protrusion, solderability of direct connections to the many planes and reflow sequence. The four mounting centers are 5 mm in from both edges. Allow at least 5 mm clear space under the PCB and verify actual tolerances, wiring access and airflow.

34 SMT devices and eight XT60s are on the front. The rear holds nine polarized output capacitors and ten fuses. Check both placement previews, especially the bottom positive bands and mirrored positions. The CPL uses the same global coordinates for both faces. Use JLCPCB standard assembly with both sides enabled. Review the full quote before purchase.

The protected 24 V bus feeds F9 (4 A, 12 V converter), F10 (2 A, 5 V converter) and F11 (1 A, 3.3 V converter) upstream of the respective input banks. They add fault isolation for input shorts. Existing output fuses and F1 remain. Selectivity, startup surge, available fault current and hot derating require bench validation. A current-limited supply may fold back without opening a fuse. Test each stage separately before simultaneous cold and hot startup. Requalify before any battery use.

## B1.4 input protection

J1 positive feeds F1 then the drain/tab of Q1. Its body diode initially charges BUS24 through the source. R1 pulls the gate down and D5 limits gate-source voltage to approximately −12 V. With a reversed input and discharged board the diode blocks and the MOSFET stays off. This protects the 24 V input only. Disconnect USB and all other sources before changing wiring. It does not provide bidirectional isolation or protect against an incorrect output connection.

At 5 A, 6.9 mΩ at 25 °C gives about 35 mV drop and 0.17 W conduction loss. Expect higher losses when hot. With 24 V in and 12 V on the gate, R1 draws about 2.55 mA and dissipates 31 mW. D5 dissipates about 31 mW. Verify the actual clamp voltage because the diode specification uses 5 mA. Q1 gate limit is ±20 V.

The original U1 bank had about 2.55 A aggregate ripple capability using KEMET's 85 °C, 100 kHz figure of 636.3 mA per part. Six parts give about 3.82 A for a 2.5 A ideal estimate. Validate current sharing and temperature in operation.

For first power-up use a floating, current-limited bench supply with no load and no other connections. Verify positive operation and check Q1 drain, source and gate. Power off, verify the input and output capacitors have discharged, then test reversed input at a low current limit with isolated instruments. Stop on sustained current or rising protected voltage. Remove power and discharge again before returning to normal polarity. Do not reverse a live connection.

## Circuit design

Three independent 260 kHz asynchronous buck converters give local regulation and avoid forcing the smaller rails through the 12 V converter. A linear implementation would dissipate 217.1 W at the specified loads. Fixed feedback ratios reduce the number of components. The main tradeoffs are Schottky losses at low duty cycles and little current headroom at 5 A. No converter daughterboards are required.

| IC | Target | Shielded inductor | Output bank | Ideal ripple, peak to peak | Peak current |
|---|---|---|---|---|---|
| U1 LM2678SX-12 | 12 V / 5 A | 33 µH | 3 × 47 µF / 25 V | 0.70 A | 5.35 A |
| U2 LM2678SX-5.0 | 5 V / 5 A | 22 µH | 3 × 100 µF / 10 V | 0.69 A | 5.35 A |
| U3 LM2678S-3.3 | 3.3 V / 3 A | 22 µH | 3 × 100 µF / 10 V | 0.50 A | 3.25 A |

Estimates use ΔI = Vout × (1 − Vout/Vin) / (L × f) at 24 V, nominal L and 260 kHz. At 225 kHz and −20% L, ideal peaks reach approximately 5.51, 5.50 and 3.36 A. TI lists 5.75 A minimum current limit across temperature. Bias, heating, tolerances and load steps warrant testing. L1 uses a Bourns SRP1770TA. L2 and L3 use KOHERelec MDA1870 parts with 13.5 A typical saturation and temperature-rise currents.

U1 has six parallel and U2/U3 each have four parallel 4.7 µF / 50 V KEMET T495 input capacitors plus 100 nF ceramic bypass. The input ripple estimate peaks near 2.5 A RMS per bank. Confirm hot ripple ratings, surge reliability and ESR before procurement. The 12 V bank uses three KEMET T495 47 µF parts rated 25 V with 100 mΩ maximum ESR each. The other two banks use TI table 7-5 C4 parts. Avoid substitutions without rechecking loop stability. The 10 nF bootstrap value follows TI section 7.1.6 and the design examples. The pin table instead says 100 nF. Confirm with TI before release.

SW connects to the Schottky cathode, bootstrap and inductor. Feedback comes directly from the first output capacitor. ON/OFF floats high internally. Tab and pin 4 are grounded. Parallel internal planes spread heat through ground vias. At 5 V / 5 A the catch diode averages roughly 4 A, so verify D3 temperature closely. U1 can have unusual overload recovery near or above 50% duty cycle per TI section 7.1.7. Test restart under load especially before battery operation.

## Cable map

On every XT60, pad 1 at the beveled end is ground and pad 2 is positive. Confirm molded marks against continuity before assembly. J1 takes 24 V only. Outputs can physically be interchanged. Mark both ends by voltage, use different sleeve colors and cap unused sockets. A wrong plug can apply 12 V to 5 V electronics.

| Port | Supply | Allocation | Fuse |
|---|---|---|---|
| J1 | 24 V in | 6 A current-limited source | F1 7 A |
| J2 | 12 V | 5 A spare | F2 7 A |
| J3 | 5 V | 3 A budget for LattePanda Gen 1 CN2 5V and GND | F3 4 A |
| J4–J7 | 5 V | 0.5 A per leg, VIN and GND | F4–F7 1 A each |
| J8 | 3.3 V | 3 A optional external electronics | F8 4 A |

Fuses protect wiring under suitable faults. They do not set precise current limits. Use wire sized for the fuse and validate time-current curves, DC interruption capability and ambient derating before release. Keep 5 V leads short. Measure at CN2 during boot. J3–J7 share 5 A total. The board has no active aggregate 5 A limiter.

## Leg changes required before connection

The exported leg netlist shows BT1 positive, C1 positive, U1 VIN pin 48 and U2–U4 VBUS and VIN+ on PowerSupply1+. Disconnect U1 VIN from that bus first. Leave the servo measurement path with the servo source. Route the new 5 V lead only to Teensy VIN, with a local bypass capacitor and a matching ground return. Keep motor current out of logic return wiring. Provide a common signal reference as needed. Verify no continuity between VIN and servo positive. Isolate VUSB from VIN per PJRC before using USB and external power together.

Vout currently connects U1 pin 46 (3V3), R1–R3 and U2–U4 VIN. Leave this intact by default and leave J8 disconnected. For external operation split that net and fit a break-before-make selector or mutually exclusive jumper on each leg. Connect the sensor and pull-up side to ONE source. Never drive the Teensy 3V3 output. Prevent I2C or ALERT pull-ups from feeding an unpowered controller, using bus isolation if independent sequencing is possible. The original leg files are unchanged.

## Sizing and losses

- Gen 1 LattePanda documentation lists 1.6 A compute load and about 2 A boot. Reserve 3 A for startup and peripherals. PJRC quotes roughly 100 mA for the related 4.0 at 600 MHz. Use 150 mA per 4.1 for preliminary planning, plus 20 mA per leg for sensors, LEDs and pull-ups. Measure with real firmware and peripherals. Four legs plus computer give about 2.28 A computing or 2.68 A boot under these assumptions.
- INA228 ICs alone use 12 × 0.64 mA typical or 13.2 mA maximum combined. Allow 80 mA total for populated breakouts until measured. If switched to J8, count that load there instead. No identified 12 V loads.

Total target output is 94.9 W. An assumed 85% combined efficiency implies 4.65 A at 24 V and about 16.7 W of heat. Provide airflow and verify with a thermal soak. This is an estimate.

## Assembly and verification

1. Use B1-Gerbers.zip, 150 × 68 mm, 32 copper layers, provisional 2.4 mm FR4, plated XT60 holes and separate NPTH drills. Check JLCPCB capabilities, paste apertures, spacing and copper clearances before release. Local libraries use custom footprints with component courtyards and 3D model links.
2. BOM.csv lists all electrical parts. JLC-BOM.csv and JLC-CPL.csv cover both SMT faces. Request separate through-hole assembly for J1–J8. Match manufacturer numbers manually and check sourcing. See JLC-Availability.csv for the dated catalog check. No order has been placed. Check 1:1 fit and molded XT60 polarity. Fuses are Littelfuse 451 and D1 is Littelfuse SMCJ26CA.
3. Top view with J1 at upper left. Q1 tab on left and gate bottom right. D5 band faces the top. C40/C41 positive is right. U1–U3 leads face left, pin 1 upper left, tab right. D2–D4 cathode bands face down toward the output edge. Other input tantalum positive is left. Output capacitors are on the bottom. With input edge up and board turned over left-to-right, their positive bands face left. Verify each in the vendor preview. CPL angles assume pin 1 left for polarized passives and leads left for TO-263. Part libraries may use different origins. Custom KiCad rotations differ from vendor rotations.
4. F1 and the bidirectional TVS provide limited fault protection. Q1 provides reverse input protection. B1.4 has no inrush limiter, undervoltage cutoff or sustained overvoltage protection. Use a keyed, verified cable, short leads and a switched-off supply for connection. Do not hot-plug. Do not connect a battery directly until inrush, protection and fault testing are complete.
5. Inspect polarity, solder joints, shorts and rail isolation. Start with electronics disconnected and a low current limit, e.g. 0.25 A. Investigate sustained limiting. Measure no-load outputs, then test with 100 mA dummy loads. Check voltage and ripple with a short scope ground at each output capacitor. Increase load gradually to 25%, 50% and 100% per rail before simultaneous loading. Test load steps, startup, recovery and at least 30 minutes at thermal equilibrium. Stop on overheating, cycling or voltage excursions. Verify the computer input and each modified leg separately.
6. For later battery operation consider protected 6S Li-ion, 22.2 V nominal, 25.2 V full, 5 Ah with a 10 A or higher BMS, matching charger, pack fuse and independent cutoff. At 18 V and 85% efficiency full target load would draw 6.20 A. Recheck F1 derating and input capacitor voltage margin. Keep the servo source separate.

## Review status

KiCad 10.0.6 ERC and DRC including schematic parity passed. These checks cannot validate switching waveforms, stability, thermal margins, actual pad fit or supplier rotations. No hardware or SPICE tests have been performed.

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




## B1.2 sourcing retained

All three fixed rails and their connections are unchanged. Use the current Gerber ZIP with the matching BOM and placement file. Recheck pricing, allocations, orientations and technical review in JLCPCB before ordering. This is a catalog check for one prototype. No inventory has been reserved. JLC-Availability.csv includes stock counts and sourcing links.

| References | Selection | Reason |
|---|---|---|
| U1, U2 | TI LM2678SX-12/NOPB and LM2678SX-5.0/NOPB | Reel order codes for the same fixed-output 7-lead KTW parts |
| D2–D4 | MDD SK86C | 60 V, 8 A Schottky, SMC, cathode at pad 1. Confirm heat rise and startup surge before release |
| L2, L3 | KOHERelec MDA1870-220M | Shielded 22 µH ±20%, 24 mΩ maximum DCR. Dedicated pads are 3.25 × 12.5 mm with a 12 mm inner gap |
| C11, C21, C31 | Yageo CC0805KRX7R9BB103 | 10 nF, ±10%, 50 V, X7R, 0805 |
| C17–C19 | KEMET T495D476K025ATE100 | D case and equivalent capacitance, tolerance and ESR. Voltage rating increases to 25 V |

The 25 V capacitors had six listed at review, three per PCB. The C122321 100 µF part showed six on the detail page and 69 in catalog search. Each board needs six. Confirm both allocations in the assembly quote. Through-hole connectors remain separate.
# 3D viewer

KiCad 10 standard STEP models are referenced via KICAD10_3DMODEL_DIR. Keep the 3D subdirectory beside the project. Its custom VRML models approximate the nominal bodies and terminals of L1–L3 and F1–F8 for viewing. They are not vendor mechanical models or STEP solids. Verify clearances against drawings before manufacture.

