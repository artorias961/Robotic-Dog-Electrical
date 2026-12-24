# B1.21 targeted checks

1. Open [Review.txt](B121/Results/Review.txt) and [the order hold](../Pre-order-review.md).
2. Run Run.cmd on this PC with KiCad 10 and the existing KiPI Python environment. The script checks the board revision, runs ERC and DRC, then runs the supervisor, J3 current limit, load step, fan, thermal and copper screens in parallel. It takes one to two minutes.

Read [J3-TI.csv](B121/Results/J3-TI.csv), [Limits.csv](B121/Results/Limits.csv), [Dynamic.csv](B121/Results/Dynamic.csv), [Thermal.csv](B121/Results/Thermal.csv) and [Supervisor.csv](B121/Results/Supervisor.csv). J3-TI uses TI's TPS259830L SPICE model from the local DogB112 cache. Its peak currents in the first microseconds of a fault are model artefacts. Read [KiPI.csv](B121/Results/KiPI.csv) for the copper to each fan port, J3 and J8. Read [Fan.csv](B121/Results/Fan.csv) and [FanSpice.csv](B121/Results/FanSpice.csv) for the fan speed signal. Both use behavioural comparators. Earlier version folders are historical. The capacitor short-circuit sweep in [B117](B117/Results/Pulse.csv) still applies to J2, J3 and J8. No EMI or loop-gain rerun.
