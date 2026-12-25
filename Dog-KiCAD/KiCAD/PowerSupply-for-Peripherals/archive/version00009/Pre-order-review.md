# B1.10 | LattePanda supply review

**Engineering prototype.** archive/version00008 contains B1.9. Use only the matched B1.10 files. No adjustment or selected resistor is required.

## 5 V converter

U2 is now a [TI TPS56637](https://www.ti.com/lit/ds/symlink/tps56637.pdf) 6 A synchronous converter operated at 500 kHz with MODE open for continuous operation and EN open for automatic start. The load allocation remains 5 A combined. D3 is removed. C21 connects BOOT to SW2. C22 and C59/C60 bypass VIN2. R57 and R58 are fixed 7.50 kΩ and 1.00 kΩ thin-film parts, 0.1% and 10 ppm/K. Their lower impedance reduces sensitivity to leakage. No change to the protection thresholds. The 5.10 V feedback connection stays upstream of both switches to prevent a disconnected output driving the converter high.

L2 and C27–C29 follow the nominal 5 V application in TI table 4. The 5.10 V setpoint is a small extrapolation. TI recommends the next higher entry for unlisted voltages, so check the actual loop response before release. Verify 20–100 µF effective output capacitance under bias and temperature. The three 22 µF ceramics have 66 µF nameplate total. Measure phase margin, ripple and step response including the post-switch load capacitors. Use only regulated 24 V input. The new IC has a 28 V operating ceiling and 32 V absolute VIN limit. Verify input ringing and SW2 with a short probe ground. The upstream nominal 25.2 V cutoff cannot suppress every transient.

## CN2 acceptance budget

For the [first-generation LattePanda CN2](https://docs.lattepanda.com/content/1st_edition/power_on/), use 3 A maximum at J3 plus 2 A total at J4–J7. Apply the 4.75 V minimum once the rail is on and both eFuses conduct. Check 5.25 V as an upper engineering screen and confirm connected load ratings.

- TI specifies 0.591–0.609 V feedback under its 5 V continuous-mode test conditions. At opposing 0.1% resistor tolerances and opposing 10 ppm/K drifts over 100 K, the calculated raw limits are 5.0058–5.1948 V. Use these as design estimates at 5.10 V. They exclude additional DC errors and dynamics.
## B1.10 dedicated branch

J3 is now centered at x = 85 mm. U12 replaces F3. The [TI TPS25983](https://www.ti.com/lit/ds/symlink/tps25983.pdf) active limiter uses R63 = 374 Ω for about 4.01 A nominal by equation 5. C61 controls ramp rate, C62/C63 bypass input and output, R64 loads IMON. ITIMER is open for minimum blanking. RETRY_DLY is grounded for latch-off after fault shutdown. An overload can remain in current limit until thermal shutdown. Check shutdown and restart before connecting the PC. This removes the independent melting link. U12 can fail short, so keep the upstream protections and size the complete harness for upstream fault current. Do not rely on U12 for galvanic isolation, reverse-current blocking or a certified safety disconnect.

The [TPS26630](https://www.ti.com/lit/ds/symlink/tps2663.pdf) input OV threshold now uses 200 kΩ and 10 kΩ at 0.1%. Nominal trip is 25.2 V. Reference limits and resistor tolerance alone give about 24.65–25.75 V. Check leakage, tolerance over temperature and cutoff response on hardware. The lower trip gives more margin to U2, but fast spikes may pass before shutdown. Check hot-plug and disconnect on a scope with the intended leads. If U2 exceeds 28 V in operation, hold release. Use controlled supply startup. Do not use batteries or an unregulated source.

### Resistance and voltage

The 20 mΩ limit replaces the old 36 mΩ branch allocation. U6/U11 remain a separate shared loss at 5 A. The 20 mΩ is the residual drop divided by the 3 A PC load, including PCB paths carrying shared current. It is not the total equivalent from the converter through U6/U11. Do not double count or omit these switches.

| Item | Hot acceptance allocation | Drop at 3 A |
|---|---:|---:|
| All modeled PCB copper and returns | 7.0 mΩ | 21 mV |
| U12 | 5.5 mΩ | 16.5 mV |
| Direct wire pair | 2.5 mΩ | 7.5 mV |
| XT60, CN2, solder, crimps and any transitions combined | 4.0 mΩ | 12 mV |
| Total | 19.0 mΩ | 57 mV |

Two grid sizes give 5.292 and 5.260 mΩ effective PCB loss at 20 °C. The fine run gives 5.52 mV raw rail loss, 4.97 mV P5, 1.43 mV OUT3 and 3.86 mV return. R58 now has a separate trace to AGND, so the modeled DC ground-sense contribution is negligible. This does not establish switching noise immunity. Scaling the larger result by 1.236 at 80 °C gives 6.54 mΩ. The direct 100 mm per side 14 AWG copper pair (2.08 mm²) calculates to about 2.05 mΩ at 80 °C before strand and termination allowances. Use actual measured resistance. The 80 °C copper case is a stress calculation, not an approved operating temperature.

TI specifies U12 on-resistance up to 4.5 mΩ at its 2 A test condition. The 5.5 mΩ allowance at 5 V and 3 A requires measurement. No maximum for the complete connector pair and terminations has been established. Verify the 4 mΩ allocation including the ground contacts. The model passes conditionally. At the 20 mΩ boundary, raw 5.0058 V minus 112.5 mV shared switch drop, 60 mV branch drop and 30 mV additional error leaves 4.8033 V. The 30 mV allowance is also a test requirement. A passing CN2 voltage alone cannot prove 20 mΩ.

### Measurement procedure

1. Use a current-limited regulated source and dummy loads on the actual loom. Confirm correct J3 position and polarity before applying power. Start unloaded. Verify TP16, then ramp J3 to 3 A and J4–J7 to 0.5 A each. Repeat with 5 A at J2 and 3 A at J8, at thermal equilibrium and maximum intended ambient.
2. Use isolated differential or Kelvin measurements. Record V5 at R57 pad 1 relative to U2 AGND and remote voltage between CN2 supply and return. Measure each switch drop from IN to OUT on U6 and U11 using safe breakout access. Subtract their current-weighted average drop from the raw-to-remote difference. Equal sharing is assumed in simulation. Without measured sharing use the smaller switch drop for a conservative residual. Pass at ≤60 mV residual at 3 A including instrument uncertainty. Measure directly across U12 and each harness segment to isolate losses. Do not short adjacent QFN pads with probes.
3. Scope startup, peripheral insertion, unload and real boot after dummy-load approval. Require CN2 within 4.75–5.25 V once powered, with any tighter load ratings taking priority. Check U12, both eFuses, U2, rectifiers, connectors, crimp and wire temperature in the enclosure. Hold production until recorded tests and fault checks pass.

### Reproducing calculations

Run python Validation/Copper.py PowerSupply.kicad_pcb from the project root with NumPy, Pillow, SciPy and PyAMG installed. Save standard output as Validation/Copper-results.txt in UTF-8, then run python Validation/Power-budget.py. The DC model uses the saved filled polygons, rectangular SMD pads, simplified plated holes, 70 µm copper, 20 µm via walls, distributed terminal contacts and estimated steady converter return currents. It assumes equal eFuse sharing, uniform output-pin currents and nominal geometry. It excludes solder variability, dynamic switching, self-heating and manufacturing tolerance. The two steps for ground are 0.200 and 0.133 mm and for positive rails 0.080 and 0.053 mm. Rerun only on this layout, since node locations and net bounds are design specific.

## Retained protection

- [TI TPS25947 section 8.2.7](https://www.ti.com/lit/ds/symlink/tps25947.pdf) describes sequencing parallel switches. U5/U10 feed 12 V and U6/U11 feed 5 V. The front device controls inrush and enables the rear device via PG. Both share OV and PGTH sensing. R60 and R62 pull the rear status pins up to primary PG. TP15 and TP16 sit on the back at (15.15, 81.30) and (65.925, 81.30) mm in board coordinates. R16/R59 and R27/R61 set 3334/1050 = 3.18 A nominal per path. The theoretical sum rises from 5.79 to 6.35 A at perfect sharing. Actual first trip depends on imbalance, temperature and tolerance. Keep each rail at 5 A maximum. The regulator may limit first.
- At 5 A and equal sharing, 28.2 mΩ per switch gives 70.5 mV drop and 0.353 W per pair versus 141 mV and 0.705 W previously. At 45 mΩ per device the pair drops 112.5 mV and dissipates 0.563 W, about 0.281 W per package versus 1.125 W in one package previously. At a 60/40 split a 3 A path at 45 mΩ dissipates 0.405 W and approaches its trip point. These are resistance scenarios. The packages share heat through the PCB. Four-layer thermal data cannot predict junction temperatures here.
1. Start unloaded. Check primary PG then rear READY before applying 5 A. Test cold starts with realistic capacitance and load profiles. A load that draws more than the primary can supply before READY may prevent startup. Check shutdown, reverse blocking, overload and thermal inhibit on both paths. Confirm both paths conduct using calibrated voltage drops or instrumented samples. A green LED alone cannot verify sharing.
2. With 3 A at J3 and 0.5 A per leg, soak all rails at target load to equilibrium in the intended enclosure at maximum ambient. Record CN2 minimum and maximum, diode, fuse, inductor, U1–U7, U10 and U11 temperatures on both faces. Estimate junction margins using package-specific data. Stop for oscillation, overheating, limit violations or nuisance trips. Reduce load or revise cooling and regulation if margins fail.

## Verification

KiCad 10 reports zero configured ERC, DRC, parity or connectivity violations. B1.9 pin nets except the removed F3 were checked against the export. The 150 × 100 mm board retains two 70 µm copper layers. There are 184 fitted parts, 176 SMT placements, 75 LCSC numbers and 16 test pads. The nominal envelope screen found no same-face pair closer than 0.25 mm on both axes. U2 uses a custom RPA0010A land pattern and a simplified STEP envelope. Verify its three joined VIN fingers, paste, mask webs and pin 1 in the assembly preview. The supervisor results below are inherited model tests only.

| Raw rail | U8 nominal trip | 1% resistor-only range | Simulated OFF below 0.8 V |
|---|---:|---:|---:|
| 12 V | 13.550 V | 13.33–13.78 V | 13.89 V |
| 5 V | 5.600 V | 5.54–5.67 V | 5.71 V |
| 3.3 V | 3.688 V | 3.66–3.72 V | 3.75 V |

The trip equation is 2.5 × (1 + Rtop/Rbottom). The static range excludes comparator offset, reference error, bias, ground bounce, noise and thermal drift. The last column gives the raw voltage reached during a ramp when the **shutdown command** asserted. It does not predict the peak voltage at a load or at a capacitor.

Seven simplified ngspice runs covered 24 V startup ramps of 0.1, 10 and 100 ms, one excursion per raw rail and manual OFF. The model held OFF around 2.57 V during normal running and below 0.1 V after each trip, even when the stimulus returned to nominal. The raw rail ramps ran for 100 µs to 15, 6.5 and 4.3 V respectively. The included validation decks use behavioral comparators, a simplified shunt reference, a nominal supply current and an approximate SHDN pull-up. They omit power converters, eFuse switching dynamics, TVS energy, board parasitics and temperature. A very early fault during arming or partial power cycling requires physical testing.

## Remaining risks

- **Fault energy.** A sustained 24 V fault exceeds the 10 V capacitor rating on the 3.3 V rail and exceeds the 23 V recommended TPS259474 input maximum. The new interlock and clamps reduce exposure but do not establish safe single-fault operation. D1 also cannot absorb a sustained excessive supply. Do not apply 24 V to a low-voltage rail for testing.
- **Interconnection.** Output XT60 connectors remain cross-matable. Use the captive keyed loom in Keyed-harness.csv. Never connect batteries or servo loads to this prototype. Check USB and sensor isolation as described in README.md.

## JLCPCB review before authorizing fabrication

1. Review B1-Gerbers.zip, JLC-BOM.csv and JLC-CPL.csv as a set. Use a two-sided assembly quote, 1.6 mm FR4, 2 oz outer copper, green solder mask and a planar finish such as ENIG. The PCB has no controlled impedance requirement. Install J1–J8 separately. Confirm 4.5 mm plated holes, bevel, terminal geometry and molded polarity on actual XT60 samples.
2. Confirm the split IN and ground pads, paste windows, edge-fed copper, orientation and hidden joints of rear U12 against RGE0024M. Its STEP model is a simplified envelope. Have JLCPCB confirm masked thermal vias and stencil handling at U4, the narrow RPW lands of U5–U7 and rear U10/U11, mask webs at 0.20 mm spacing and both assembly passes. The PCB design uses 0.20 mm trace and clearance rules. [JLCPCB fabrication limits](https://jlcpcb.com/capabilities/pcb-capabilities) describe process limits. Only the actual quote and DFM review establish process acceptance.
3. Select [Confirm Parts Placement](https://jlcpcb.com/help/article/how-to-check-and-confirm-parts-placement-before-assembly). Verify the vendor's rotation and pad alignment against Assembly-orientation.csv. It gives board coordinates from the top, including the bottom-side pads. Mirror the view when inspecting the rear. Check all polarity marks and obtain X-ray or equivalent inspection for hidden joints. Do not accept silent substitutions.
4. Recheck live allocation. C1954903 had only six pieces for three per board, exactly two boards with no spare. C1356419 had eight for one per board. Keep the specified capacitor ESR unless loop stability and ripple capability are requalified. The catalog snapshot is not an inventory reservation.
5. After DFM acceptance, build only a small engineering batch. Run the commissioning sequence in README.md before connecting the LattePanda or Teensys. Begin unloaded with current limiting. Validate latch behavior with isolated low-energy sense injection and verify the actual bus shutdown, overshoot, startup and cooling using suitable instruments. Production approval requires recorded results.

