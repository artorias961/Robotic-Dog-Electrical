# B1.17 | Hold production and assembly

[Targeted checks](Simulation/B117/Results/Review.txt) · [ERC](ERC.txt) · [DRC](DRC.txt) · [B1.16 baseline](archive/version00016/Pre-order-review.md)

## Layout and assembly

The 150 × 115 mm outline and two copper layers remain. KiCad reports zero violations, unconnected pads or schematic differences. The BOM comparison retains all prior references. Only RT1–RT4 pin 2 changed nets among existing pins. Confirm 70 µm copper and minimum features with the assembler. Review rotations, polarity and X-ray access. The archive contains the previous release files.

- The modeled L9 right edge is at 37.90 mm and the J5 courtyard starts at 39.00 mm. The D35 body ends at y 101.61 mm and the estimated J2 housing starts at 103.12 mm. Check actual bodies and mating space against the [JST VH drawing](https://www.jst-mfg.com/product/pdf/eng/eVH.pdf), [Molex header](https://www.molex.com/en-us/products/part-detail/39281023), XT60 and inductor drawings. Require at least 1 mm and 0.5 mm respectively after tolerances. New courtyard bounds are screening estimates. Rounded and stepped shapes use the PCB geometry. Manufacturer maximum dimensions remain unverified for some packages.
- Use two insulating supports in the new 3.4 mm holes. Provide a chassis extension beyond the old heat spreader and check head clearance, lead insulation, vibration and cooling interface compression. Do not clamp a capacitor or a solder joint.
- JLC catalog snapshots show 776 C556225, 1,963 C53446723 and 202 C19270644. Reconfirm lifecycle, pitch (3.5/5/3.5 mm), ESR, ripple, height and assembly availability. Verify the live cart. Stock snapshots include cached records. XT60 names in the BOM include the AMASS prefix. Confirm connector polarity, contacts, crimp tooling, allowable wire gauge and continuous current with actual mating parts.

## Protection checks

- [TI TPS2553-1](https://www.ti.com/lit/ds/symlink/tps2553-1.pdf) specifies 3 ms minimum overcurrent debounce. With 291 µF, 5.18 V and 586 mA available, keep loads disabled while charging. Even 100 mA can exceed the window. Extra input capacitance, including leg C1, reduces margin. If direct Teensy startup fails, use downstream enable control sensing each port. Keep servos separate. Confirm all four simultaneous starts, single-leg faults and U14 selectivity. The [TPS25947](https://www.ti.com/lit/ds/symlink/tps25947.pdf) threshold estimate excludes extra shared loads. Check F12 and U13 under a shared overload.
- Check U23 ramp and step response at TP1. Verify each NTC open, short, heating and cooling without restart. Check power cycling while hot, short interruptions, AUX12 rise, VREF regulation and retained charge on C149. During startup blanking a faulty load can receive power. The J8 threshold is about 3.03 V at the board. After arming, a low J8 can shut off the entire robot logic supply. Verify nuisance trips from noise and load transients and assess loss of control before robot use.
- [Capacitor fault sweep](Simulation/B117/Results/Pulse.csv) covers every port type. Changing loop resistance and inductance changes peak current dramatically. The upstream limiter cannot interrupt local capacitor discharge. Confirm each contact, conductor, trace, via and R111–R113 against pulse duration, I²t, temperature and repetition. The model gives up to 45.74 mJ per resistor with equal sharing. No resistor pulse approval or connector surge qualification is established. Obtain vendor limits or redesign for controlled discharge before release.

## Physical validation still required

Use current-limited 24 V and dummy loads in a guarded fixture. Verify polarity and discharge before rewiring. Do not hot-mate or apply an uncontrolled short. Source limiting alone cannot contain stored energy.

1. Measure Q5 current, VDS and temperature on repeated hot starts against its transient SOA. Measure F2 heating and U15 overload trip at 12 V. The previous TI model did not reproduce that current limit.
2. Validate overload, protected fault response, recovery and isolation on every output. Check residual J2 precharge, J8 shutdown at 2.69 V, single-leg selectivity and cooling latch behavior.
3. Verify all converters with actual load steps, ripple and loop stability. Measure the final harness at CN2 during boot and full load, including the 20 mΩ target and 4.75 V floor. Confirm the 3.3 V voltage at the load. Retest chassis temperatures, input transients and EMI. The averaged model cannot qualify those results.
