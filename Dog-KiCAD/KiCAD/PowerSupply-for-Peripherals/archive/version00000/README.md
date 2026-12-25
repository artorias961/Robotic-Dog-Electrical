# Robotic Dog | Logic supply A1

Engineering prototype for a regulated 24 V bench source. No motors. Read before connecting a leg. KiCad 10.0.6 checked connectivity and geometry. No hardware, fault, EMI or thermal tests have been run. All symbol pins are passive, so ERC cannot detect a wrong module, supply conflict or reversed wiring.

## Cable map

On every XT60, pad 1 at the beveled end is ground and pad 2 is positive. Confirm molded marks against continuity before assembly. J1 takes 24 V only. Outputs can physically be interchanged. Mark both ends by voltage, use different sleeve colors and cap unused sockets. A wrong plug can apply 12 V to 5 V electronics.

| Port | Supply | Allocation | Fuse |
|---|---|---|---|
| J1 | 24 V in | 6 A current-limited source | F1 7 A |
| J2 | 12 V | 5 A spare | F2 7 A |
| J3 | 5 V | 3 A budget for LattePanda Gen 1 CN2 5V and GND | F3 4 A |
| J4–J7 | 5 V | 0.5 A per leg, VIN and GND | F4–F7 1 A each |
| J8 | 3.3 V | 3 A optional external electronics | F8 4 A |

Fuses protect wiring under suitable faults. They do not set precise current limits. Use wire sized for the fuse and validate time-current curves, DC interruption capability and ambient derating before release. Keep 5 V leads short. Measure at CN2 during boot. J3–J7 share 5 A total. The board has no active aggregate 5 A limiter.

## Leg changes required before connection

The exported leg netlist shows BT1 positive, C1 positive, U1 VIN pin 48 and U2–U4 VBUS and VIN+ on PowerSupply1+. Disconnect U1 VIN from that bus first. Leave the servo measurement path with the servo source. Route the new 5 V lead only to Teensy VIN, with a local bypass capacitor and a matching ground return. Keep motor current out of logic return wiring. Provide a common signal reference as needed. Verify no continuity between VIN and servo positive. Isolate VUSB from VIN per PJRC before using USB and external power together.

Vout currently connects U1 pin 46 (3V3), R1–R3 and U2–U4 VIN. Leave this intact by default and leave J8 disconnected. For external operation split that net and fit a break-before-make selector or mutually exclusive jumper on each leg. Connect the sensor and pull-up side to ONE source. Never drive the Teensy 3V3 output. Prevent I2C or ALERT pull-ups from feeding an unpowered controller, using bus isolation if independent sequencing is possible. The original leg files are unchanged.

## Sizing and losses

- Gen 1 LattePanda documentation lists 1.6 A compute load and about 2 A boot. Reserve 3 A for startup and peripherals. PJRC quotes roughly 100 mA for the related 4.0 at 600 MHz. Use 150 mA per 4.1 for preliminary planning, plus 20 mA per leg for sensors, LEDs and pull-ups. Measure with real firmware and peripherals. Four legs plus computer give about 2.28 A computing or 2.68 A boot under these assumptions.
- INA228 ICs alone use 12 × 0.64 mA typical or 13.2 mA maximum combined. Allow 80 mA total for populated breakouts until measured. If switched to J8, count that load there instead. No identified 12 V loads.
- At target currents output is 60 + 25 + 9.9 = 94.9 W. At assumed 90% conversion efficiency the converters dissipate about 10.5 W combined and draw 4.39 A at 24 V before wiring losses. Allow airflow. Direct linear conversion would dissipate 60 + 95 + 62.1 = 217.1 W. Independent fixed buck modules avoid cascading losses and keep switch loops on manufacturer boards. Their headroom is useful for thermal derating. Tradeoffs are cost, height and secondary assembly.
- Pololu provides soft start, reverse input, overcurrent and thermal protection. D1 is a bidirectional transient suppressor after F1. It cannot regulate sustained overvoltage. Use short supply leads and switch the supply on after connection. No battery charger, undervoltage cutoff, telemetry or motor stop is fitted.

## Assembly and checks

1. Order two layers, 1.6 mm FR4, 2 oz finished copper both sides, 202 × 116 mm. Top power paths are 3 mm wide with a 4 mm main bus. Bottom is common ground. Check the fabrication preview, clearances and plated 4.5 mm XT60 holes with the assembler. Layout.pdf separates silk, perimeter and copper pages.
2. JLC-BOM and JLC-CPL cover nine top SMT placements only. Match Littelfuse 451 fuses and SMCJ26CA bidirectional TVS. Confirm availability, pad fit and placement preview. No supplier stock or quote confirmed. Use BOM.csv for the full electrical list. Arrange secondary assembly for eight vertical AMASS XT60s and three modules. Confirm actual leads fit before ordering boards. Custom footprints lack 3D bodies and courtyard checks.
3. Dry fit against a 1:1 drill print. Use four insulating M2 standoffs per module with at least 5 mm separation, suitable screws and nuts, and four short solid tinned copper links per module (approximately 1.3 mm diameter). Install components facing up. Starting at the input edge verify VIN, GND, GND, VOUT against the actual module. Solder both ends. Leave control pins open. Use M3 hardware for the carrier. Hardware and harnesses are additional to the electrical BOM.
4. Check polarity, fuse values, ground continuity, module identities and absence of shorts with power off. Start unloaded with 24 V and a low current limit, initially 0.25 A. Investigate sustained limiting. Verify voltage and polarity at every socket with a meter before attaching any electronics.
5. Use electronic loads first. Increase supply limit as needed up to 6 A. Test each rail at 25%, 50%, then 100%, then simultaneously for at least 30 minutes and until temperature stabilizes. Split 5 V as above. Log connector voltage, ripple, startup overshoot, load steps, fuse and module temperatures. Stop if voltage leaves load specifications, parts overheat or protection cycles. Verify downstream voltage limits at the far ends before attaching the computer, then add one modified leg at a time.
6. Future logic-only pack target is a finished protected 6S Li-ion pack, 22.2 V nominal, 25.2 V full, 5 Ah (~111 Wh), BMS rated at least 10 A continuous with balancing and matching charger. Require a source fuse at the pack, verified fault interruption and low-voltage shutdown. At 18 V and full output estimated input is 5.86 A, so requalify F1 at low voltage and hot ambient before battery use. Test the pack range on a bench supply first. Never parallel the pack and bench supply. Capacity excludes servos.

## References

- https://docs.lattepanda.com/content/1st_edition/power_on/
- https://www.pjrc.com/store/teensy41.html
- https://www.ti.com/product/INA228
- https://www.pololu.com/product/5677
- https://www.pololu.com/product/5671
- https://www.pololu.com/product/5670
- https://www.pololu.com/file/0J2217/d42v110fx-step-down-voltage-regulator-dimensions.pdf
