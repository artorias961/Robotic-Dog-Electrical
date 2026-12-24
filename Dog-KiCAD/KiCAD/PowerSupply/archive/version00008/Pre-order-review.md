# B1.9 | LattePanda supply review

**Engineering prototype.** archive/version00007 contains B1.8. Use only the matched B1.9 files. No adjustment or selected resistor is required.

## 5 V converter

U2 is now a [TI TPS56637](https://www.ti.com/lit/ds/symlink/tps56637.pdf) 6 A synchronous converter operated at 500 kHz with MODE open for continuous operation and EN open for automatic start. The load allocation remains 5 A combined. D3 is removed. C21 connects BOOT to SW2. C22 and C59/C60 bypass VIN2. R57 and R58 are fixed 7.50 kΩ and 1.00 kΩ thin-film parts, 0.1% and 10 ppm/K. Their lower impedance reduces sensitivity to leakage. No change to the protection thresholds. The 5.10 V feedback connection stays upstream of both switches to prevent a disconnected output driving the converter high.

L2 and C27–C29 follow the nominal 5 V application in TI table 4. The 5.10 V setpoint is a small extrapolation. TI recommends the next higher entry for unlisted voltages, so check the actual loop response before release. Verify 20–100 µF effective output capacitance under bias and temperature. The three 22 µF ceramics have 66 µF nameplate total. Measure phase margin, ripple and step response including the post-switch load capacitors. Use only regulated 24 V input. The new IC has a 28 V operating ceiling and 32 V absolute VIN limit. Verify input ringing and SW2 with a short probe ground. The upstream nominal 26.4 V cutoff cannot suppress every transient.

## CN2 acceptance budget

For the [first-generation LattePanda CN2](https://docs.lattepanda.com/content/1st_edition/power_on/), use 3 A maximum at J3 plus 2 A total at J4–J7. Apply the 4.75 V minimum once the rail is on and both eFuses conduct. Check 5.25 V as an upper engineering screen and confirm connected load ratings.

- TI specifies 0.591–0.609 V feedback under its 5 V continuous-mode test conditions. At opposing 0.1% resistor tolerances and opposing 10 ppm/K drifts over 100 K, the calculated raw limits are 5.0058–5.1948 V. Use these as design estimates at 5.10 V. They exclude additional DC errors and dynamics.
- Budget 112.5 mV across U6 and U11 together at 5 A, assuming 45 mΩ each in parallel. Allow 108 mV more at 3 A for hot F3, board, connector contacts and the complete lead and ground path. This is 36 mΩ effective at the specified simultaneous load. Shared copper carries different currents, so verify the total drop in circuit. The old 16 + 20 mΩ allocation and an alternative 22 + 14 mΩ split both fit. Use short heavy paired leads and minimize contact pairs. Verify after heating.
- The low calculation gives 4.7853 V versus B1.8 at 4.7028 V. Nominal gives 4.9215 V. Reserve at most 30 mV in either direction for all additional error including reference extrapolation, ripple, offsets and load steps. This leaves 4.7553 V low and 5.2248 V high. The 30 mV is a requirement to validate, not a measured transient bound. See Validation/Power-budget.csv and its reproducible Python calculation.
- First use a dummy load at the far end of the actual harness. Measure V5 at C27, TP10, both sides of F3, J3 and the remote end referenced to the matching returns. Scope simultaneous loads, startup with expected capacitance, unload and temperature extremes. Confirm TP16 high before full load. Recheck at CN2 during real boot after dummy-load acceptance. Stop if limits are exceeded. Correct excessive path resistance or revisit the design. Keep F3 and the fixed divider intact.

## Retained protection

- [TI TPS25947 section 8.2.7](https://www.ti.com/lit/ds/symlink/tps25947.pdf) describes sequencing parallel switches. U5/U10 feed 12 V and U6/U11 feed 5 V. The front device controls inrush and enables the rear device via PG. Both share OV and PGTH sensing. R60 and R62 pull the rear status pins up to primary PG. TP15 and TP16 sit on the back at (15.15, 81.30) and (65.925, 81.30) mm in board coordinates. R16/R59 and R27/R61 set 3334/1050 = 3.18 A nominal per path. The theoretical sum rises from 5.79 to 6.35 A at perfect sharing. Actual first trip depends on imbalance, temperature and tolerance. Keep each rail at 5 A maximum. The regulator may limit first.
- At 5 A and equal sharing, 28.2 mΩ per switch gives 70.5 mV drop and 0.353 W per pair versus 141 mV and 0.705 W previously. At 45 mΩ per device the pair drops 112.5 mV and dissipates 0.563 W, about 0.281 W per package versus 1.125 W in one package previously. At a 60/40 split a 3 A path at 45 mΩ dissipates 0.405 W and approaches its trip point. These are resistance scenarios. The packages share heat through the PCB. Four-layer thermal data cannot predict junction temperatures here.
1. Start unloaded. Check primary PG then rear READY before applying 5 A. Test cold starts with realistic capacitance and load profiles. A load that draws more than the primary can supply before READY may prevent startup. Check shutdown, reverse blocking, overload and thermal inhibit on both paths. Confirm both paths conduct using calibrated voltage drops or instrumented samples. A green LED alone cannot verify sharing.
2. With 3 A at J3 and 0.5 A per leg, soak all rails at target load to equilibrium in the intended enclosure at maximum ambient. Record CN2 minimum and maximum, diode, fuse, inductor, U1–U7, U10 and U11 temperatures on both faces. Estimate junction margins using package-specific data. Stop for oscillation, overheating, limit violations or nuisance trips. Reduce load or revise cooling and regulation if margins fail.

## Verification

KiCad 10 reports zero configured ERC, DRC, parity or connectivity violations. B1.8 nets outside the redesigned U2, removed D3 and reversed nonpolar C22 were checked against the export. The 150 × 100 mm board retains two 70 µm copper layers. There are 179 fitted parts, 171 SMT placements, 72 LCSC numbers and 16 test pads. The nominal envelope screen found no same-face pair closer than 0.25 mm on both axes. U2 uses a custom RPA0010A land pattern and a simplified STEP envelope. Verify its three joined VIN fingers, paste, mask webs and pin 1 in the assembly preview. The supervisor results below are inherited model tests only.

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
2. Have JLCPCB confirm masked thermal vias and stencil handling at U4, the narrow RPW lands of U5–U7 and rear U10/U11, mask webs at 0.20 mm spacing and both assembly passes. The PCB design uses 0.20 mm trace and clearance rules. [JLCPCB fabrication limits](https://jlcpcb.com/capabilities/pcb-capabilities) describe process limits. Only the actual quote and DFM review establish process acceptance.
3. Select [Confirm Parts Placement](https://jlcpcb.com/help/article/how-to-check-and-confirm-parts-placement-before-assembly). Verify the vendor's rotation and pad alignment against Assembly-orientation.csv. It gives board coordinates from the top, including the bottom-side pads. Mirror the view when inspecting the rear. Check all polarity marks and obtain X-ray or equivalent inspection for hidden joints. Do not accept silent substitutions.
4. Recheck live allocation. C1954903 had only six pieces for three per board, exactly two boards with no spare. C1356419 had eight for one per board. Keep the specified capacitor ESR unless loop stability and ripple capability are requalified. The catalog snapshot is not an inventory reservation.
5. After DFM acceptance, build only a small engineering batch. Run the commissioning sequence in README.md before connecting the LattePanda or Teensys. Begin unloaded with current limiting. Validate latch behavior with isolated low-energy sense injection and verify the actual bus shutdown, overshoot, startup and cooling using suitable instruments. Production approval requires recorded results.

