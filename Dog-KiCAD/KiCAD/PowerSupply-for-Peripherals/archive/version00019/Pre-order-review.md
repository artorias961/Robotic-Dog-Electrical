# B1.19 | Hold production and assembly

[Targeted checks](Simulation/B119/Results/Review.txt) · [ERC](ERC.txt) · [DRC](DRC.txt) · [B1.18 baseline](archive/version00018/Pre-order-review.md)

## Layout and assembly

B1.19 removes the four small 5 V ports and their converter, and raises J3 to 5 A. The 150 × 115 mm outline and two copper layers remain. KiCad reports zero violations, unconnected pads or schematic differences. No remaining part moved and no remaining pin changed net. Only R27, R61, R63 and R64 changed value. Confirm 70 µm copper and minimum features with the assembler. Review rotations, polarity and X-ray access. The archive contains the previous release files.

- The D35 body ends at y 101.61 mm and the estimated J2 housing starts at 103.12 mm. Check actual bodies and mating space against the [JST VH drawing](https://www.jst-mfg.com/product/pdf/eng/eVH.pdf), [Molex header](https://www.molex.com/en-us/products/part-detail/39281023), XT60 and inductor drawings. Require at least 0.5 mm after tolerances. New courtyard bounds are screening estimates. Rounded and stepped shapes use the PCB geometry. Manufacturer maximum dimensions remain unverified for some packages.
- Use two insulating supports in the new 3.4 mm holes. Provide a chassis extension beyond the old heat spreader and check head clearance, lead insulation, vibration and cooling interface compression. Do not clamp a capacitor or a solder joint.
- JLC catalog snapshots show 776 C556225 and 1,963 C53446723. Reconfirm lifecycle, pitch (3.5/5 mm), ESR, ripple, height and assembly availability. Verify the live cart. Stock snapshots include cached records. XT60 names in the BOM include the AMASS prefix. Confirm connector polarity, contacts, crimp tooling, allowable wire gauge and continuous current with actual mating parts.

## Protection checks

- J3 now carries 5 A. In [the TI model](Simulation/B119/Results/J3-TI.csv) U12 starts into a 5 A load, holds about 6.0 A during a 6.5 A overload, and shuts off at 7.75 A, 10 A and a dead short. The model does not include a realistic thermal shutdown, so time how long U12 holds a 6 to 7 A overload and how hot it gets.
- J3 is one shared output. Fuse every off-board branch and confirm that a shorted branch opens its own fuse before J3 shuts off. U12 may react faster than a small fuse, which would drop the whole 5 V rail.
- In the [supervisor screen](Simulation/B119/Results/Supervisor.csv), B1.19 starts for 1 ms to 10 s input ramps and recovers from every dip and interruption, with part tolerances randomised. The IC models are behavioural. Repeat these cases on hardware, including power cycling while hot, AUX12 rise and retained charge on C149.
- Confirm that a J8 short or overload latches J8 only, that a J2 overload latches J2 only, and that neither restarts until input power is cycled. J8 trips near 2.91 V and J2 near 10.45 V. Both are blanked for roughly 0.25 to 0.45 s after BUS24 becomes valid, so U15 and U17 alone protect a fault present at startup. A load that keeps J2 or J8 below its trip point for longer than that latches the output off.
- Check each NTC open, short, heated and cooled. RT1 must remove J2 only. RT2, RT3 and RT4 remove every output. Assess that loss of control before robot use.
- Thermal model at 40 °C with 5 A, 5 A and 3 A on the three outputs: RT1 reads 54 °C with good cooling and 64 °C with poor chassis contact, so nothing trips. On a bare board in still air all four sensors trip. With 5 A on J3 alone the hottest spot is 71 °C with good cooling, 78 °C bare with normal air and 87 °C bare in still air, or up to 103 °C with pessimistic losses, and no sensor trips. The sensors sit 17 to 45 mm from the converters, so they catch overall overheating and not a small local hot spot. Verify with thermocouples.
- U4 PGOOD below its undervoltage threshold is not specified in the datasheet text. If it floats, 5 of 6,000 modelled interruptions that held the input near 9 V for 25 to 36 ms still latched the board off. Test input holds at 5 to 15 V, hot and cold.
- J2 needs its load kept below about 5 A while it starts. A low-tolerance U15 limit may lock it out.
- U28 must be the TL331 pinout. TL391 is not a substitute.
- [Capacitor fault sweep](Simulation/B117/Results/Pulse.csv) covers every port type. Changing loop resistance and inductance changes peak current dramatically. The upstream limiter cannot interrupt local capacitor discharge. Confirm each contact, conductor, trace, via and R111–R113 against pulse duration, I²t, temperature and repetition. The model gives up to 45.74 mJ per resistor with equal sharing. No resistor pulse approval or connector surge qualification is established. Obtain vendor limits or redesign for controlled discharge before release.

## Physical validation still required

Use current-limited 24 V and dummy loads in a guarded fixture. Verify polarity and discharge before rewiring. Do not hot-mate or apply an uncontrolled short. Source limiting alone cannot contain stored energy.

1. Measure Q5 current, VDS and temperature on repeated hot starts against its transient SOA. Measure F2 heating and U15 overload trip at 12 V. The previous TI model did not reproduce that current limit.
2. Validate overload, protected fault response, recovery and isolation on every output, including J3 at 5 A continuous. Check residual J2 precharge, J8 shutdown at 2.69 V and cooling latch behavior.
3. Verify all converters with actual load steps, ripple and loop stability. Measure the final J3 harness and splitter at 5 A and keep at least 4.75 V at the load. Confirm the 3.3 V voltage at the load. Retest chassis temperatures, input transients and EMI. The averaged model cannot qualify those results.
