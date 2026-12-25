# B1.13 engineering hold

[Simulation and outstanding tests](Simulation/README.md) · [Front](Simulation/top.png) · [Rear](Simulation/bottom.png) · [Rerun](Simulation/Run.cmd)

**Keep the assembly order on hold.** The manufacturing files are for review. The following checks require equipment or hardware outside the CAD model.

1. Reconcile TPS259830L load startup and sustained overload against a compatible reference simulator or protected test fixture. J2 requires a load with a hardware inhibit or an external interlock that senses valid voltage and TP17. Prove recovery and loss of PG with a dummy load. Never use live computers for fault injection.
2. Verify effective capacitance and loop response on all four converters, especially release overshoot. Confirm the 1206 resistor single-pulse energy rating against the calculated input envelope and the selected supplier. Keep power off while mating. Check the input transient at both PRE24 and BUS24.
3. Use insulated thermal interfaces per [cooling BOM](Cooling-BOM.csv). Confirm spreader clearance, contact pressure, electrical isolation and chassis resistance. Instrument converter, inductor, switch, connector and thermistor temperatures. Increase dummy loads gradually and confirm shutdown and restart at worst ambient.
4. Four-wire test the actual hot PC harness and board. Exclude U6/U11 from the 20 mΩ branch allocation, include both supply and return. Confirm at least 4.75 V at CN2 at boot and 3 A, including noise. Verify J8 at the receiver and each leg under load.
5. Verify the four latch-off paths with sibling loads present. Capture PLEG, faults and reset. Check for voltage loss before current limiting settles. Check switch-node ringing, conducted noise, radiated emissions and USB backfeed. Repeat with representative cable routing.
6. Review Gerbers, 70 µm finished copper on each layer, through-hole clearance, paste, bottom orientation, JLCPCB rotations and parts availability before authorization. J2/J8 are manual pairs. Use the six listed XT60s only on J1 and J3–J7. No direct battery connection.
