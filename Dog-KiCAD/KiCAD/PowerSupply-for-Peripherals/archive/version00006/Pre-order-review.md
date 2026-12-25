# B1.7 pre-order review | Robotic Dog logic supply

**Disposition — engineering prototype only. Hold production release.** The archived B1.6 design is in archive/version00005. The B1.7 files form one matched set. No order, external upload or assembly approval was performed.

## What changed

1. **Upstream fault response.** U8 ([LM339B](https://www.ti.com/lit/ds/symlink/lm339b.pdf)) compares filtered taps on V12, V5 and V3V3 against U9 ([LM4040A25](https://www.ti.com/lit/ds/symlink/lm4040.pdf)). A high rail pulls U4 SHDN low and latches all converters off. R47, R48 and C55 delay arming during startup. D28–D30 are local transient suppressors, independent of the downstream breakers. The sensing circuit runs from PRE24 so it can hold shutdown with BUS24 off. Test the interlock before attaching any computer.
2. **Heat spreading.** Added eight F.Cu power pours around U4–U7. Existing switcher feedback points stay upstream of the rail breakers. The two solid ground pours and ground stitching remain. Do not substitute 1 oz copper.
3. **Stencil and drill corrections.** Removed the 9.4 × 10.8 mm full-tab paste flashes that overrode the four smaller windows on Q1 and U1–U3. Nominal paste coverage is 71.6% on Q1 and 69.1% on each regulator. U4's four thermal via centers moved to ±1.04 mm from the center on both axes. The nearest drill edge clears the thermal mask opening by 0.24 mm nominally. The three stencil windows expose about 56% of the full 2.7 mm square pad. Keep the continuous underlying GND copper. Do not open the mask over the drills.
4. **Physical clearances.** The new sense resistors and suppression diodes were moved away from capacitor bodies and existing vias. A final rectangular envelope screen of 170 placements using KiCad STEP geometry and nominal boxes for the remaining packages found no same-face pair closer than 0.25 mm on both projected axes. This screen excludes tolerance stack-up, plug strain relief and chassis clearance.

## Static and behavioral checks

KiCad 10 reported zero configured ERC and DRC violations, unconnected pads and schematic parity issues. All B1.6 pin-to-net assignments were checked against the export. The revision retains the original 14 test pads and has 170 fitted references across 66 LCSC numbers. The SMT placement list matches all 162 SMD parts. The Gerber job lists revision B1.7 and two copper layers. Review DRC.txt and ERC.txt for inherited ignored categories.

| Raw rail | U8 nominal trip | 1% resistor-only range | Simulated OFF below 0.8 V |
|---|---:|---:|---:|
| 12 V | 13.550 V | 13.33–13.78 V | 13.89 V |
| 5 V | 5.600 V | 5.54–5.67 V | 5.71 V |
| 3.3 V | 3.688 V | 3.66–3.72 V | 3.75 V |

The trip equation is 2.5 × (1 + Rtop/Rbottom). The static range excludes comparator offset, reference error, bias, ground bounce, noise and thermal drift. The last column gives the raw voltage reached during a ramp when the **shutdown command** asserted. It does not predict the peak voltage at a load or at a capacitor.

Seven simplified ngspice runs covered 24 V startup ramps of 0.1, 10 and 100 ms, one excursion per raw rail and manual OFF. The model held OFF around 2.57 V during normal running and below 0.1 V after each trip, even when the stimulus returned to nominal. The raw rail ramps ran for 100 µs to 15, 6.5 and 4.3 V respectively. The included validation decks use behavioral comparators, a simplified shunt reference, a nominal supply current and an approximate SHDN pull-up. They omit power converters, eFuse switching dynamics, TVS energy, board parasitics and temperature. A very early fault during arming or partial power cycling requires physical testing.

## Open engineering risks

- **Voltage delivered to J3.** [TI LM2678](https://www.ti.com/lit/ds/symlink/lm2678.pdf) specifies a 4.85 V low-end regulator output over temperature. A 5 A shared load at 28.2 mΩ costs 0.141 V in U6 alone. A conservative 45 mΩ estimate costs 0.225 V. The low-end example therefore reaches 4.625 V before connector, fuse, trace and cable losses. This is a screening calculation, not a guaranteed minimum. Measure CN2 at boot and at simultaneous load. If the measured margin is inadequate, revise regulation or reduce loading before deployment. The LED is not a precision undervoltage monitor.
- **Heat.** Using 45 mΩ, U5 and U6 each dissipate about 1.13 W at 5 A, U7 about 0.41 W at 3 A. [TI TPS25947](https://www.ti.com/lit/ds/symlink/tps25947.pdf) quotes 41.7 and 74.5 °C/W on two different four-layer test boards. These suggest rises of 47–84 °C for a 5 A switch under those specific conditions. Neither value qualifies this two-layer PCB. At 40 °C ambient the higher example reaches approximately 124 °C before nearby heat sources. U4 at 4.65 A and 53 mΩ adds approximately 1.15 W. Check U4–U7, the catch diodes, inductors, fuses, thermistors, copper and wiring in the real enclosure. Stop for instability, abnormal heating or a protection trip. Verify temperature margins against component limits before increasing load.
- **Fault energy.** This design retains the converter's compensated capacitor banks. A sustained 24 V fault exceeds the 10 V capacitor rating on the lower rails and exceeds the 23 V recommended TPS259474 input maximum. The new interlock and clamps reduce exposure but do not establish safe single-fault operation. D1 also cannot absorb a sustained excessive supply. Do not apply 24 V to a low-voltage rail for testing.
- **Interconnection.** Output XT60 connectors remain cross-matable. Use the captive keyed loom in Keyed-harness.csv. Never connect batteries or servo loads to this prototype. Check USB and sensor isolation as described in README.md.

## JLCPCB review before authorizing fabrication

1. Review B1-Gerbers.zip, JLC-BOM.csv and JLC-CPL.csv as a set. Use a two-sided assembly quote, 1.6 mm FR4, 2 oz outer copper, green solder mask and a planar finish such as ENIG. The PCB has no controlled impedance requirement. Install J1–J8 separately. Confirm 4.5 mm plated holes, bevel, terminal geometry and molded polarity on actual XT60 samples.
2. Have JLCPCB confirm masked thermal vias and stencil handling at U4, the narrow RPW lands of U5–U7, mask webs at 0.20 mm spacing and both assembly passes. The PCB design uses 0.20 mm trace and clearance rules. [JLCPCB fabrication limits](https://jlcpcb.com/capabilities/pcb-capabilities) describe process limits. Only the actual quote and DFM review establish process acceptance.
3. Select [Confirm Parts Placement](https://jlcpcb.com/help/article/how-to-check-and-confirm-parts-placement-before-assembly). Verify the vendor's rotation and pad alignment against Assembly-orientation.csv. It gives board coordinates from the top, including the bottom-side pads. Mirror the view when inspecting the rear. Check all polarity marks and obtain X-ray or equivalent inspection for hidden joints. Do not accept silent substitutions.
4. Recheck live allocation. C1954903 had only six pieces for three per board, exactly two boards with no spare. C1356419 had eight for one per board. Keep the specified capacitor ESR unless loop stability and ripple capability are requalified. The catalog snapshot is not an inventory reservation.
5. After DFM acceptance, build only a small engineering batch. Run the commissioning sequence in README.md before connecting the LattePanda or Teensys. Begin unloaded with current limiting. Validate latch behavior with isolated low-energy sense injection and verify the actual bus shutdown, overshoot, startup and cooling using suitable instruments. Production approval requires recorded results.
