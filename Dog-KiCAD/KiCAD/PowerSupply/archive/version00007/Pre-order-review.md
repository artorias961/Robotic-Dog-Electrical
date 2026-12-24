# B1.8 | Power and thermal review

**Engineering prototype. Hold production pending physical tests.** B1.7 is preserved in archive/version00006. Use the B1.8 schematic, board, BOM, placements and Gerbers together.

## Changes and expected performance

- [TI TPS25947 section 8.2.7](https://www.ti.com/lit/ds/symlink/tps25947.pdf) describes sequencing parallel switches. U5/U10 feed 12 V and U6/U11 feed 5 V. The front device controls inrush and enables the rear device via PG. Both share OV and PGTH sensing. R60 and R62 pull the rear status pins up to primary PG. TP15 and TP16 sit on the back at (15.15, 81.30) and (65.925, 81.30) mm in board coordinates. R16/R59 and R27/R61 set 3334/1050 = 3.18 A nominal per path. The theoretical sum rises from 5.79 to 6.35 A at perfect sharing. Actual first trip depends on imbalance, temperature and tolerance. Keep each rail at 5 A maximum. The regulator may limit first.
- At 5 A and equal sharing, 28.2 mΩ per switch gives 70.5 mV drop and 0.353 W per pair versus 141 mV and 0.705 W previously. At 45 mΩ per device the pair drops 112.5 mV and dissipates 0.563 W, about 0.281 W per package versus 1.125 W in one package previously. At a 60/40 split a 3 A path at 45 mΩ dissipates 0.405 W and approaches its trip point. These are resistance scenarios. The packages share heat through the PCB. Four-layer thermal data cannot predict junction temperatures here.
- Rear IN/OUT pours, short wide power paths and shared via banks spread heat on both faces. Six extra ground vias per diode surround the anodes of D2–D4. Retain both 70 µm copper layers, U4 masked thermal drills, windowed tab paste and forced airflow during initial loads. U4 alone at 4.67 A and 53 mΩ dissipates about 1.16 W. D3 still conducts about 3.94 A average at full load.
- [TI LM2678](https://www.ti.com/lit/ds/symlink/lm2678.pdf) adjustable U2 senses V5 ahead of the switches. R57 and R58 set 1.21 × (1 + 3.20/1.00) = 5.082 V. D13–D17 and D29 now use 6 V standoff to avoid running 5 V suppressors above rating. Check transient peaks because the new suppressors also allow higher clamp voltages. U8 and the downstream OV thresholds remain unchanged.

## Computer voltage budget

With 5 A shared, 3 A through J3, 16 mΩ assumed for cold F3 and 20 mΩ assumed for all remaining distribution and round-trip wiring at 3 A, estimated nominal CN2 is 4.904 V versus 4.751 V in B1.7. See Validation/Power-budget.csv. Measure actual losses, including hot fuse resistance and common return drops.

Using 1.174–1.246 V reference limits and opposing 0.1% divider tolerances gives roughly 4.923–5.241 V raw before drift, bias, ripple and transients. At the low corner, 112.5 mV switch drop and 48 mV fuse drop leave about 4.763 V before wiring. **Full-range voltage at CN2 is not guaranteed.** The high corner has little overshoot margin. Do not raise the setpoint further. The [Gen 1 CN2 guide](https://docs.lattepanda.com/content/1st_edition/power_on/) describes 5 V power. Confirm allowable limits with the actual computer and peripherals.

1. Use a current-limited 24 V source and dummy loads. Check raw V5, TP10, J3 and the far end of the actual short, heavy paired harness with local ground references. Scope startup, unload and load steps. Use 4.75–5.25 V only as a preliminary engineering screen and enforce tighter load specifications. Reject outliers before attaching electronics.
2. Start unloaded. Check primary PG then rear READY before applying 5 A. Test cold starts with realistic capacitance and load profiles. A load that draws more than the primary can supply before READY may prevent startup. Check shutdown, reverse blocking, overload and thermal inhibit on both paths. Confirm both paths conduct using calibrated voltage drops or instrumented samples. A green LED alone cannot verify sharing.
3. With 3 A at J3 and 0.5 A per leg, soak all rails at target load to equilibrium in the intended enclosure at maximum ambient. Record CN2 minimum and maximum, diode, fuse, inductor, U1–U7, U10 and U11 temperatures on both faces. Estimate junction margins using package-specific data. Stop for oscillation, overheating, limit violations or nuisance trips. Reduce load or revise cooling and regulation if margins fail.

## Prototype calibration

Before release, screen each prototype with the actual load profile and temperatures. If raw V5 is offset, measure U2 pin 6 relative to local pin 4 ground at a stable mid-load and record raw V5 simultaneously. Calculate a replacement R57 in ohms as 1000 × (5.082 / measured_FB5 - 1) for nominal R58. Equivalently, with the original divider fitted use 1000 × (4.2 × 5.082 / measured_V5 - 1). At 4.960 V measured raw, this suggests about 3303 ohms. Use a fixed 0.1% resistor selected for that board only. Do not change R58 or adjust from a loaded CN2 reading. Power down and discharge before rework. Repeat the entire voltage, fault and thermal screen after any change. If the raw rail is on target but CN2 sags, measure the separate drops and correct excessive lead, contact or fuse losses. Keep the rated fuse in place. Reject boards that fail over temperature.

## Verification

KiCad 10 reported zero configured ERC, DRC, unconnected and parity issues. B1.7 pin nets were preserved except U2 pin 6 now uses FB5. The two-layer job has 178 fitted references, 69 LCSC codes, 170 SMT placements and 16 test pads. A nominal package envelope check found no same-face clearance below 0.25 mm. Allow for assembly tolerances and plug clearance. The inherited supervisor results below apply only to the unchanged supervisor model.

| Raw rail | U8 nominal trip | 1% resistor-only range | Simulated OFF below 0.8 V |
|---|---:|---:|---:|
| 12 V | 13.550 V | 13.33–13.78 V | 13.89 V |
| 5 V | 5.600 V | 5.54–5.67 V | 5.71 V |
| 3.3 V | 3.688 V | 3.66–3.72 V | 3.75 V |

The trip equation is 2.5 × (1 + Rtop/Rbottom). The static range excludes comparator offset, reference error, bias, ground bounce, noise and thermal drift. The last column gives the raw voltage reached during a ramp when the **shutdown command** asserted. It does not predict the peak voltage at a load or at a capacitor.

Seven simplified ngspice runs covered 24 V startup ramps of 0.1, 10 and 100 ms, one excursion per raw rail and manual OFF. The model held OFF around 2.57 V during normal running and below 0.1 V after each trip, even when the stimulus returned to nominal. The raw rail ramps ran for 100 µs to 15, 6.5 and 4.3 V respectively. The included validation decks use behavioral comparators, a simplified shunt reference, a nominal supply current and an approximate SHDN pull-up. They omit power converters, eFuse switching dynamics, TVS energy, board parasitics and temperature. A very early fault during arming or partial power cycling requires physical testing.

## Remaining risks

- **Fault energy.** This design retains the converter's compensated capacitor banks. A sustained 24 V fault exceeds the 10 V capacitor rating on the lower rails and exceeds the 23 V recommended TPS259474 input maximum. The new interlock and clamps reduce exposure but do not establish safe single-fault operation. D1 also cannot absorb a sustained excessive supply. Do not apply 24 V to a low-voltage rail for testing.
- **Interconnection.** Output XT60 connectors remain cross-matable. Use the captive keyed loom in Keyed-harness.csv. Never connect batteries or servo loads to this prototype. Check USB and sensor isolation as described in README.md.

## JLCPCB review before authorizing fabrication

1. Review B1-Gerbers.zip, JLC-BOM.csv and JLC-CPL.csv as a set. Use a two-sided assembly quote, 1.6 mm FR4, 2 oz outer copper, green solder mask and a planar finish such as ENIG. The PCB has no controlled impedance requirement. Install J1–J8 separately. Confirm 4.5 mm plated holes, bevel, terminal geometry and molded polarity on actual XT60 samples.
2. Have JLCPCB confirm masked thermal vias and stencil handling at U4, the narrow RPW lands of U5–U7 and rear U10/U11, mask webs at 0.20 mm spacing and both assembly passes. The PCB design uses 0.20 mm trace and clearance rules. [JLCPCB fabrication limits](https://jlcpcb.com/capabilities/pcb-capabilities) describe process limits. Only the actual quote and DFM review establish process acceptance.
3. Select [Confirm Parts Placement](https://jlcpcb.com/help/article/how-to-check-and-confirm-parts-placement-before-assembly). Verify the vendor's rotation and pad alignment against Assembly-orientation.csv. It gives board coordinates from the top, including the bottom-side pads. Mirror the view when inspecting the rear. Check all polarity marks and obtain X-ray or equivalent inspection for hidden joints. Do not accept silent substitutions.
4. Recheck live allocation. C1954903 had only six pieces for three per board, exactly two boards with no spare. C1356419 had eight for one per board. Keep the specified capacitor ESR unless loop stability and ripple capability are requalified. The catalog snapshot is not an inventory reservation.
5. After DFM acceptance, build only a small engineering batch. Run the commissioning sequence in README.md before connecting the LattePanda or Teensys. Begin unloaded with current limiting. Validate latch behavior with isolated low-energy sense injection and verify the actual bus shutdown, overshoot, startup and cooling using suitable instruments. Production approval requires recorded results.

