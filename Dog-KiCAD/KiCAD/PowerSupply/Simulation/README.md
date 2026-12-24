# B1.18 targeted checks

1. Open [Review.txt](B118/Results/Review.txt) and [the order hold](../Pre-order-review.md).
2. Run Run.cmd on this PC with KiCad 10 and the existing KiPI Python environment. The script checks the board revision, runs ERC and DRC, then runs the supervisor, leg startup, load step, thermal and copper screens in parallel. It takes about a minute.

Read [Dynamic.csv](B118/Results/Dynamic.csv), [LegLC.csv](B118/Results/LegLC.csv) and [Supervisor.csv](B118/Results/Supervisor.csv). Earlier version folders are historical. The capacitor short-circuit sweep in [B117](B117/Results/Pulse.csv) still applies. No EMI, vendor eFuse or loop-gain rerun.
