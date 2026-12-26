# B1.22 targeted checks

B1.23 only adds bare test pads, so these results also apply to it. The full set was rerun on the B1.23 board: temperatures changed by 0.02 °C or less and copper losses by 0.05 mV or less.

1. Open [Review.txt](B122/Results/Review.txt) and [the order hold](../Pre-order-review.md).
2. Run Run.cmd on this PC with KiCad 10 and the existing KiPI Python environment. The script checks the board revision, runs ERC and DRC, then runs the supervisor, J3 current limit, load step, fan, thermal and copper screens in parallel. It takes one to two minutes.

Read [J3-TI.csv](B122/Results/J3-TI.csv), [Limits.csv](B122/Results/Limits.csv), [Dynamic.csv](B122/Results/Dynamic.csv), [Thermal.csv](B122/Results/Thermal.csv) and [Supervisor.csv](B122/Results/Supervisor.csv). J3-TI uses TI's TPS259830L SPICE model from the local DogB112 cache. Its peak currents in the first microseconds of a fault are model artefacts. Read [KiPI.csv](B122/Results/KiPI.csv) for the copper to each fan port, J3 and J8. Read [Fan.csv](B122/Results/Fan.csv) and [FanSpice.csv](B122/Results/FanSpice.csv) for the fan speed signal. Both use behavioural comparators. Earlier version folders are historical. The capacitor short-circuit sweep in [B117](B117/Results/Pulse.csv) still applies to J2, J3 and J8. No EMI or loop-gain rerun.

The protection decks for this board are in [B122/spice/decks](B122/spice/decks/Simulation-Results.md). [FullTest-B121](FullTest-B121/Full-Report.md) covers the topics that B1.22 did not change, such as grounding, EMI and fabrication.
