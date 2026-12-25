# B1.22 | Hold production and assembly

[Targeted checks](Simulation/B122/Results/Review.txt) · [ERC](ERC.txt) · [DRC](DRC.txt) · [Bench plan](Simulation/B122/Bench-bring-up.md) · [Full test of B1.21](Simulation/FullTest-B121/Full-Report.md) · [B1.21 baseline](archive/version00021/Pre-order-review.md)

## Layout and assembly

B1.22 changes four part values, adds C159, moves RT4 next to U2 and corrects copper and labels. The 150 × 115 mm outline and two copper layers remain. KiCad reports zero violations, unconnected pads or schematic differences. No existing pin changed net, and only RT4 moved. Confirm 70 µm copper and minimum features with the assembler. Review rotations, polarity and X-ray access. JLC-CPL.csv now has 25 rotations and two positions (Q1, Q5) corrected to JLCPCB's rules, so the rotation list in the full test is out of date. JLCPCB has changed its back-side rule before, so still compare pin 1 of every chip and diode in the preview. The archive contains the previous release files.

- **J3 (5 V) and J8 (3.3 V) accept the same plug.** The board now prints a warning between them. Decide on labels, colors or a different connector for one of them before release.
- The fan ports sit side by side with 0.06 mm between courtyards. Check that five fan plugs fit together and that a screwdriver reaches every dial. Keep the screw head at (58.5, 119) to 6 mm or less.

- Check actual bodies and mating space against the XT60, fan header, dial and inductor drawings. The XT60 sockets are 30 mm apart, so confirm the plugs and cables clear each other. New courtyard bounds are screening estimates. Rounded and stepped shapes use the PCB geometry. Manufacturer maximum dimensions remain unverified for some packages.
- Use two insulating supports in the new 3.4 mm holes. Provide a chassis extension beyond the old heat spreader and check head clearance, lead insulation, vibration and cooling interface compression. Do not clamp a capacitor or a solder joint.
- JLC catalog snapshots show 776 C556225 and 1,963 C53446723. Reconfirm lifecycle, pitch (3.5/5 mm), ESR, ripple, height and assembly availability. Verify the live cart. Stock snapshots include cached records. XT60 names in the BOM include the AMASS prefix. Confirm connector polarity, contacts, crimp tooling, allowable wire gauge and continuous current with actual mating parts.

## Protection checks

- **A reversed supply on a charged board is still not survivable in simulation:** 327 A, and U4 input at -9 V. Switch off and wait 60 s before rewiring. On an empty board the pulse is now 1.6 A. Q1 then sees up to 56 V of its 60 V rating if its threshold is at the -3 V limit.
- Input overvoltage trips at 27.0 V and releases at 25.2 V. The worst simulated peak behind U4 is 28.1 V, for a jump to 30 V in 100 µs with the slowest U4. The converters are recommended for 28 V and rated for 32 V.
- A dead short at J8 or J3 leaves U8 at 2.40 V or lower against its 2.5 V trip with worst-case parts, so the rest of the board stays on. Confirm on hardware.
- J3 now carries 5 A. In [the TI model](Simulation/B122/Results/J3-TI.csv) U12 starts into a 5 A load, holds about 6.0 A during a 6.5 A overload, and shuts off at 7.75 A, 10 A and a dead short. The model does not include a realistic thermal shutdown, so time how long U12 holds a 6 to 7 A overload and how hot it gets.
- J3 is one shared output. Fuse every off-board branch and confirm that a shorted branch opens its own fuse before J3 shuts off. U12 may react faster than a small fuse, which would drop the whole 5 V rail.
- In the [supervisor screen](Simulation/B122/Results/Supervisor.csv), B1.22 starts for 1 ms to 10 s input ramps and recovers from every dip and interruption, with part tolerances randomised. The IC models are behavioural. Repeat these cases on hardware, including power cycling while hot, AUX12 rise and retained charge on C149.
- Confirm that a J8 short or overload latches J8 only, that a 12 V overload stops the fans only, and that neither restarts until input power is cycled. J8 trips near 2.91 V and J2 near 10.45 V. Both are blanked for roughly 0.25 to 0.45 s after BUS24 becomes valid, so U15 and U17 alone protect a fault present at startup. A load that keeps J2 or J8 below its trip point for longer than that latches the output off.
- Check each NTC open, short, heated and cooled. RT1 must stop the fans only. RT2, RT3 and RT4 remove every output. Assess that loss of control before robot use.
- Thermal model at 40 °C with 5 A on J3, 3 A on J8 and five 0.5 A fans: 95 °C hottest with good cooling, 110 °C on a bare board with normal air and 129 °C bare in still air, where all four sensors trip. With pessimistic losses the three values are 113, 131 and 155 °C. A light load with five 0.2 A fans gives 60 °C bare with normal air and 66 °C in still air. The hottest spot is U2. B1.21 and earlier used converter losses that were too low, so do not compare with their numbers. The model does not count airflow from the fans. RT4 sits 4 mm from U2 and trips near 80 °C (75 to 84 °C), when the U2 chip is at about 135 °C or less in the model. The other sensors are farther from their converters. Verify with thermocouples.
- U4 PGOOD below its undervoltage threshold is not specified in the datasheet text. If it floats, 5 of 6,000 modelled interruptions that held the input near 9 V for 25 to 36 ms still latched the board off. Test input holds at 5 to 15 V, hot and cold.
- The 12 V supply needs its load kept below about 5 A while it starts. A low-tolerance U15 limit may lock it out. Five fans that each reach the 2 A start-up peak allowed by the Intel fan specification would exceed it, so test the chosen fans starting together.
- Fan circuit: measure pin 4 at 21 to 28 kHz and below 0.8 V when low, at both ends of each dial. Check each fan at minimum, that it restarts there, and that it runs at full speed with the speed wire open. Short one port and record whether F21 to F25 or U15 reacts first. A simulated short peaks near 63 A at the end of a 30 cm lead and 169 to 186 A at the port pins, where it exceeds the 100 A fuse rating for about 3 µs. Check the fuse resistance after each short.
- U28 must be the TL331 pinout. TL391 is not a substitute.
- [Capacitor fault sweep](Simulation/B117/Results/Pulse.csv) covers every port type. Changing loop resistance and inductance changes peak current dramatically. The upstream limiter cannot interrupt local capacitor discharge. Confirm each contact, conductor, trace, via and R111–R113 against pulse duration, I²t, temperature and repetition. The model gives up to 45.74 mJ per resistor with equal sharing. No resistor pulse approval or connector surge qualification is established. Obtain vendor limits or redesign for controlled discharge before release.

## Physical validation still required

Use current-limited 24 V and dummy loads in a guarded fixture. Verify polarity and discharge before rewiring. Do not hot-mate or apply an uncontrolled short. Source limiting alone cannot contain stored energy.

1. Measure Q5 current, VDS and temperature on repeated hot starts against its transient SOA. Measure F2 heating and U15 overload trip at 12 V. The previous TI model did not reproduce that current limit.
2. Validate overload, protected fault response, recovery and isolation on every output, including J3 at 5 A continuous. Check residual J2 precharge, J8 shutdown at 2.69 V and cooling latch behavior.
3. Verify all converters with actual load steps, ripple and loop stability. Measure the final J3 harness and splitter at 5 A and keep at least 4.75 V at the load. Confirm the 3.3 V voltage at the load. Retest chassis temperatures, input transients and EMI. The averaged model cannot qualify those results.
