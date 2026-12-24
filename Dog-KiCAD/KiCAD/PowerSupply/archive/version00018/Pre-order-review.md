# B1.18 | Hold production and assembly

[Targeted checks](Simulation/B118/Results/Review.txt) · [ERC](ERC.txt) · [DRC](DRC.txt) · [B1.17 baseline](archive/version00017/Pre-order-review.md)

## Layout and assembly

The 150 × 115 mm outline and two copper layers remain. KiCad reports zero violations, unconnected pads or schematic differences. The BOM comparison retains all prior references. Among existing pins only U24.1, U24.2, U26.1 and U26.4 changed nets. Confirm 70 µm copper and minimum features with the assembler. Review rotations, polarity and X-ray access. The archive contains the previous release files.

- The modeled L9 right edge is at 37.90 mm and the J5 courtyard starts at 39.00 mm. The D35 body ends at y 101.61 mm and the estimated J2 housing starts at 103.12 mm. Check actual bodies and mating space against the [JST VH drawing](https://www.jst-mfg.com/product/pdf/eng/eVH.pdf), [Molex header](https://www.molex.com/en-us/products/part-detail/39281023), XT60 and inductor drawings. Require at least 1 mm and 0.5 mm respectively after tolerances. New courtyard bounds are screening estimates. Rounded and stepped shapes use the PCB geometry. Manufacturer maximum dimensions remain unverified for some packages.
- Use two insulating supports in the new 3.4 mm holes. Provide a chassis extension beyond the old heat spreader and check head clearance, lead insulation, vibration and cooling interface compression. Do not clamp a capacitor or a solder joint.
- JLC catalog snapshots show 776 C556225, 1,963 C53446723 and 202 C19270644. Reconfirm lifecycle, pitch (3.5/5/3.5 mm), ESR, ripple, height and assembly availability. Verify the live cart. Stock snapshots include cached records. XT60 names in the BOM include the AMASS prefix. Confirm connector polarity, contacts, crimp tooling, allowable wire gauge and continuous current with actual mating parts.

## Protection checks

- [TI TPS2553-1](https://www.ti.com/lit/ds/symlink/tps2553-1.pdf) specifies 3 ms minimum overcurrent debounce. PLEG ramps at about 91 V/s, so with 291 µF and a 586 mA limit a load of 0.25 A limits for at most 2.5 ms, and 0.35 A can latch. Extra input capacitance, including leg C1, reduces margin. If direct Teensy startup fails, use downstream enable control sensing each port. Keep servos separate. Confirm all four simultaneous starts, single-leg faults and U14 selectivity. The [TPS25947](https://www.ti.com/lit/ds/symlink/tps25947.pdf) threshold estimate excludes extra shared loads. Check F12 and U13 under a shared overload.
- Check U23 ramp and step response at TP1. In the [supervisor screen](Simulation/B118/Results/Supervisor.csv), B1.18 starts for 1 ms to 10 s input ramps and recovers from every dip and interruption, with part tolerances randomised. The IC models are behavioural. Repeat these cases on hardware, including power cycling while hot, AUX12 rise and retained charge on C149.
- Confirm that a J8 short or overload latches J8 only, that a J2 overload latches J2 only, and that neither restarts until input power is cycled. J8 trips near 2.91 V and J2 near 10.45 V. Both are blanked for roughly 0.25 to 0.45 s after BUS24 becomes valid, so U15 and U17 alone protect a fault present at startup. A load that keeps J2 or J8 below its trip point for longer than that latches the output off.
- Check each NTC open, short, heated and cooled. RT1 must remove J2 only. RT2, RT3 and RT4 remove every output, including the computer and legs. Assess that loss of control before robot use.
- Thermal model at 40 °C and full load: RT1 reads 54 °C with good cooling and 63 °C with poor chassis contact, so nothing trips. On a bare board in still air RT1 trips first. With J2 removed the other sensors stay at or below 70 °C. RT1 at 71 °C corresponds to roughly 87 to 137 °C at the hottest board area near U1, depending on cooling. Verify with thermocouples and lower the trips with R114 or R120 if needed. The sensors sit 17 to 45 mm from the converters, so they catch overall overheating and not a small local hot spot.
- U4 PGOOD below its undervoltage threshold is not specified in the datasheet text. If it floats, 5 of 6,000 modelled interruptions that held the input near 9 V for 25 to 36 ms still latched the board off. Test input holds at 5 to 15 V, hot and cold.
- J2 needs its load kept below about 5 A while it starts. A low-tolerance U15 limit may lock it out.
- U28 must be the TL331 pinout. TL391 is not a substitute.
- [Capacitor fault sweep](Simulation/B117/Results/Pulse.csv) covers every port type. Changing loop resistance and inductance changes peak current dramatically. The upstream limiter cannot interrupt local capacitor discharge. Confirm each contact, conductor, trace, via and R111–R113 against pulse duration, I²t, temperature and repetition. The model gives up to 45.74 mJ per resistor with equal sharing. No resistor pulse approval or connector surge qualification is established. Obtain vendor limits or redesign for controlled discharge before release.

## Physical validation still required

Use current-limited 24 V and dummy loads in a guarded fixture. Verify polarity and discharge before rewiring. Do not hot-mate or apply an uncontrolled short. Source limiting alone cannot contain stored energy.

1. Measure Q5 current, VDS and temperature on repeated hot starts against its transient SOA. Measure F2 heating and U15 overload trip at 12 V. The previous TI model did not reproduce that current limit.
2. Validate overload, protected fault response, recovery and isolation on every output. Check residual J2 precharge, J8 shutdown at 2.69 V, single-leg selectivity and cooling latch behavior.
3. Verify all converters with actual load steps, ripple and loop stability. Measure the final harness at CN2 during boot and full load, including the 20 mΩ target and 4.75 V floor. Confirm the 3.3 V voltage at the load. Retest chassis temperatures, input transients and EMI. The averaged model cannot qualify those results.
