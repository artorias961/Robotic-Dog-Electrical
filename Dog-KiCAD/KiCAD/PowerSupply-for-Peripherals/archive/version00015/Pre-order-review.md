# B1.15 • Prototype hold

Use the main schematic, PCB and BOM together. The previous revision is preserved under archive/version00014. Do not order for production or connect live electronics on the strength of these estimates.

## Changes and limits

- **Rapid load changes** — Compare Bare and Dynamic in [the review](Simulation/B115/Results/Review.txt). The better result relies on the external [load capacitor banks](Load-BOM.csv). These have no selected MPN or PCB footprint. Verify ripple rating, ESR, wiring, discharge energy and actual startup before adoption. Check the [TPS56637](https://www.ti.com/lit/ds/symlink/tps56637.pdf) loop with the intended loads. The averaged response cannot establish stability.
- **Short present before startup** — Three parallel 1 kΩ resistors from START12 feed J2 with about 36 mA into a short at 12 V. Each dissipates approximately 0.144 W. U22 compares half the terminal voltage against about 20 mV. The [TL331B](https://www.ti.com/lit/ds/symlink/tl331b.pdf) pulls down J2PG until the test succeeds. The nominal resistance boundary is about 1.1 Ω. Ground offset, noise and comparator tolerances matter. Both 20 and 100 mΩ simulated faults held Q5 off. A nonlinear load can prevent release. The bleed path remains energized.
- **Short after startup** — L9 and D35 provide current slew control and recirculation. L9 can saturate. [U15](https://www.ti.com/lit/ds/symlink/tps25983.pdf) remains the active protection. No live short peak or clearing time is qualified. Storage at the load can discharge independently. Check switch, diode, choke and fuse stress with an instrumented limited-energy fixture.
- **Q5 stress** — C109 reduces modeled nominal startup energy at 2,200 µF from 0.522 to 0.430 J. Peak power rose from 22.1 to 25.6 W, reaching 40.3 W in the fast case. The slow case reached 0.493 J. Verify hot and repeated startup against the [AOD4184A safe operating area](https://www.aosmd.com/sites/default/files/res/datasheets/AOD4184A.pdf). The 0 µF external case stopped near 4.45 ms and is unresolved. Check the actual ramp and J2 voltage before enabling loads.

## Before assembly

Confirm the chassis interface, 2 oz copper, current-limited regulated 24 V source, all assembly rotations including U22, D35 and L9, stock and harness polarity. J2 moved 3.15 mm toward the edge. All eight connector nets remain. B1.13 changed J2 and J8 to fixed wires and replaced F4–F7 with individual active leg protection U18–U21. These switches have different failure modes from fuses. Check both branch and upstream fault isolation. Exclude servos and batteries.
