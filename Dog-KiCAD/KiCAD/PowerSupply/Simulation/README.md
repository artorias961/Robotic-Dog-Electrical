# B1.20 targeted checks

1. Open [Review.txt](B120/Results/Review.txt) and [the order hold](../Pre-order-review.md).
2. Run Run.cmd on this PC with KiCad 10 and the existing KiPI Python environment. The script checks the board revision, runs ERC and DRC, then runs the supervisor, J3 current limit, load step, thermal and copper screens in parallel. It takes one to two minutes.

Read [J3-TI.csv](B120/Results/J3-TI.csv), [Limits.csv](B120/Results/Limits.csv), [Dynamic.csv](B120/Results/Dynamic.csv), [Thermal.csv](B120/Results/Thermal.csv) and [Supervisor.csv](B120/Results/Supervisor.csv). J3-TI uses TI's TPS259830L SPICE model from the local DogB112 cache. Its peak currents in the first microseconds of a fault are model artefacts. Read [KiPI.csv](B120/Results/KiPI.csv) for the new J2 and J8 copper. Earlier version folders are historical. The capacitor short-circuit sweep in [B117](B117/Results/Pulse.csv) still applies to J2, J3 and J8. No EMI or loop-gain rerun.
