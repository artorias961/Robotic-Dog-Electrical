# B1.14 targeted checks

1. Close KiCad editors and double-click Run.cmd on this PC.
2. Open [status](B114/Results/status.txt), then [review](B114/Results/Review.txt). A completed run does not clear the fabrication hold.

Requires KiCad 10 in Program Files, the KiPI Python environment with NumPy, SciPy and matplotlib, and the TI model cache or download access. The script checks design hashes before rerunning. Review model assumptions after any design change. The older Results directory directly under Simulation is historical. Use B114/Results for this revision.

## What the checks cover

- ERC and zone-refilled DRC with schematic parity. Copper extraction, PC path voltage and two steady thermal cases use the revised layout.
- Start.csv and FaultCheck.csv use KiCad ngspice, the [TI TPS25983](https://www.ti.com/lit/ds/symlink/tps25983.pdf) family model and simplified external MOSFETs. The short-current comparison changes source and wiring impedances. Neither result establishes safe peak current. The U17 overload uses a smooth 10 µs transition.
- Dynamic.csv and Slew.csv use averaged converter approximations with 10, 30 and 60 kHz assumed bandwidths, damping 0.8, 1 µs delay and 30% or 60% effective capacitance. These are sensitivity tests. They cannot verify D-CAP3 stability or EMI.
- Leg-pulse.csv screens the shared trip threshold with 62.5, 92.5 and 185 µF effective capacitance and 28 or 45 mΩ shared resistance. LegLC.csv tests load transitions. Component saturation, hot restart and cable discharge require measurements.

See [pre-order checks](../Pre-order-review.md). No full legacy suite or battery qualification was run.
