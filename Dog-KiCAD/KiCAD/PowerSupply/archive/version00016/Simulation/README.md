# B1.16 targeted checks

1. Open [the latest report](B116/Results/Review.txt) and [the review](../Pre-order-review.md).
2. To rerun, close KiCad editors and double-click Run.cmd on this PC. Check status.txt in B116/Results and read the solver completion column.

Run.py uses B116/Check.py with design hash checks. It requires KiCad 10, the KiPI Python environment and a cached or downloadable TI TPS259830L model. Earlier results, including the top-level Results and Validation directories, are historical.

Step.py uses an averaged loop with assumed 10, 30 and 60 kHz bandwidth, 30% or 60% ceramic capacitance, a four-leg equivalent and 0.15 µH cable inductance. The polymer banks are at minimum capacitance and use 15 mΩ lumped ESR except the 116 mΩ J2 bank including its resistors. This is a sensitivity screen. Start uses a lumped resistive load, generic MOSFETs and a behavioral comparator. J2 bank values include tolerance. Other rows report extra capacitance beyond the fixed allowances. FaultCheck starts into a short. Live applies a 20 mΩ fault after startup with 0.5 µH wiring. Neither models all upstream switch dynamics. Heat assumes a 1.5 K/W chassis, 1,000 W/m²K interface and steady losses. It does not qualify pulse heating or worst-case thermal shutdown.

Only targeted checks were run. They do not replace bench measurements or vendor assembly review.
