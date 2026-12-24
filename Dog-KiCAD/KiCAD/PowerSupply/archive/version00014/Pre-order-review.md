# B1.14 engineering hold

Do not submit the Gerbers for production. Use a current-limited regulated 24 V ±1% bench supply rated for 6 A. Keep batteries, servos and computer disconnected during qualification. Use instrumented dummy loads first.

## Revised hardware

U15 now charges C80 on START12 with C78 set to 1 nF. Q6 and Q7 gate the Q5 ramp through R91–R97 and C109–C110. TP17 indicates the intermediate supply only. Leave it without an external pull-up and measure J2 separately. C111–C124 add storage at the computer, J8, leg rail and J2. C105–C108 are now 100 µF each. The board remains 150 × 100 mm with two 70 µm copper layers and double-sided assembly.

## Release blockers

1. Verify the [AOD4184A](https://www.aosmd.com/sites/default/files/res/datasheets/AOD4184A.pdf) linear safe operating area with simultaneous VDS, ID and temperature measurements over repeated hot starts. A 2.412 Ω load and 2,200 µF reached 11.796 V in the model. Nominal Q5 dissipation peaked near 22 W with 0.522 J total. Separate corners reached 36.95 W or 0.606 J. Constant-power loads remain untested.
2. Characterize source impedance, wiring and capacitor discharge before fault testing. The idealized short and the model with additional parasitics both shut off but predicted 264.3 A and 35.7 A peaks respectively. Establish a bounded fault waveform and compare with switch, fuse and connector limits. U17 overload settled at 2.688 V with power-good low. Verify isolation and recovery on hardware.
3. Validate all four rails with actual load edges and biased capacitances. Check downstream capacitor banks against [TI TPS56637 output filter guidance](https://www.ti.com/lit/ds/symlink/tps56637.pdf) and measure loop margin. Eight of 24 rapid steps and one of six boot cases missed ±5%. At 30 kHz and 30% effective capacitance the computer path reached 4.863–5.218 V and J8 reached 3.168–3.492 V. All 24 controlled 1 ms transitions passed. Real loads have no guaranteed 1 ms slew. The individual leg filter sweep reached about 4.65–5.34 V. No nominal U14 fast-trip crossing occurred in 648 cases. Check real fault selectivity and inductor saturation.

## Integration checks

- Measure CN2 under simultaneous load. The estimated hot branch is 17.13 mΩ against 20 mΩ with 4.857 V delivered. The upstream switch pair is included in voltage and excluded from branch resistance. Verify wire and contact allocations by four-wire measurement.
- Confirm spreader contact and chassis performance. At 40 °C ambient, 1.5 K/W chassis and 1,000 W/m²K interface, estimated board peaks were 79.5 and 94.0 °C. These are steady board temperatures. Measure junction temperatures, thermal shutdown and restart.
- Check JLCPCB rotations including Q5, stock, polarity, connector keying and clearances with the intended harness. Check input hot-plug and EMI on the final assembly. Follow the main README for leg isolation and J8. No battery approval.

[Targeted results](Simulation/B114/Results/Review.txt)
