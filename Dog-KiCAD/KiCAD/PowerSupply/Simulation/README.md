# B1.15 targeted checks

Open [Review.txt](B115/Results/Review.txt) and [the engineering hold](../Pre-order-review.md). One ngspice case did not converge. Only B115/Results represents this board. Older directories retain historical results.

To repeat the targeted checks, close KiCad editors and run Run.cmd on this PC. This uses KiCad 10, KiPI Python, NumPy, SciPy, matplotlib, PyAMG and the TI model cache or download. Check.py verifies design hashes first. A completed script does not release the board.

Bare.csv omits load-side storage. Dynamic.csv and Slew.csv include the external banks in Load-BOM.csv at minimum capacitance, lumped ESR 15 mΩ and 0.15 µH line inductance. U13 uses a four-leg equivalent with 1.3 µH including branch inductors. The averaged loop assumes 10–60 kHz bandwidth, 0.8 damping and 30–60% effective board capacitance. Filter.py checks individual legs separately. Start.csv uses external_uF for additional load beyond the modeled onboard bank and fixed PC/J8 bank allowances. J2 external_uF includes the whole off-board capacitance.

Start and FaultCheck use the TI TPS259830L macro, a behavioral comparator and simplified switches. A short present at startup differs from a live fault. KiPI and thermal calculations assume the specified copper, chassis and cooling contact. The thermal model covers steady operation only.
