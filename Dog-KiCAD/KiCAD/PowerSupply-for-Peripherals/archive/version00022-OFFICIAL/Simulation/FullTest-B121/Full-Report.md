# Full test of B1.21, 2026-12-24

Simulation, calculation and board geometry only. No hardware has been measured. The design was not changed. The same board is in `archive/version00021`.

- [Bench bring-up plan](Bench-bring-up.md)
- [ngspice decks and results](spice/decks/README.md), and [EMI decks](spice/emi-decks/)
- [Chip temperatures](data/chip-temperatures.csv), [spacing between nets](data/clearance_pairs.csv), [copper width](data/copper-width.txt)

## Result for each topic

| Topic | Result | Key numbers |
|---|---|---|
| Traces | Pass | No shorts, breaks or dead ends |
| Trace width and copper pours | Pass | Worst neck SW2, 0.95 mm, about 19 C rise at 5 A. 5 V path to J3 about 14 mV at 5 A |
| Copper weight and stackup | Pass, order 2 oz | Files say 70 um. 1 oz works but runs hotter |
| Copper loss | Pass | 0.35 W at full load, 0.01 W at light load |
| Thermal vias | Concern | None in the pads of U12, U15, U17. Weak exit at U1 to U3 |
| High-current loops | Pass | 0.68 nH hot loop, 100 nF beside the pins |
| Busbars, solder mask relief | Not needed | |
| Thermal relief | Concern | J1, J3, J8 pin 1 and C126 to C133 pin 2 are solid on both layers |
| Grounding | Pass | One net, 1.8 mohm J3 to J1 |
| Ground plane partitioning | Not needed | AGND joins PGND at pad 9 as TI asks |
| Ground bounce | Pass in normal use | A hard short at fan 1 might trip the 5 V breakers, not proven |
| Noise isolation | Pass | Feedback 0.40 mm from SW, 0.052 pF. R82 trace is long |
| EMI filter | None fitted | Estimate 68 dBuV at 500 kHz against 46 average (class B) |
| Galvanic isolation | Not needed | Join servo and logic ground at one point at the supplies |
| Undervoltage lockout | Pass | On 20.4 V, off 19.1 V. J3 has no output undervoltage shutdown |
| Overvoltage and transient clamping | Protects, **restart fails** | BUS24 26.3 V worst against 28 V. Trip 25.2 V, release 23.56 V |
| Peak surge | Pass for hot plug | 24.5 V at 1 uH. A 500 V lightning-type pulse is beyond the design |
| Reverse polarity | Pass only on a discharged board | **Charged board fails:** 327 A pulse |
| Inrush | Pass | 0.53 A at the input. Q5 safe area not proven |
| Overcurrent and short circuit | Pass with concerns | A J8 short can trip the whole board with worst-case parts |
| Inductive kickback | Pass | J3 minimum -0.59 V against -0.8 V |
| Switching loss | Concern | U2 with inductor about 2.6 W at 5 A from TI Figure 13. `B121/Heat.py` used 1.1 W |
| Component derating | Concern | R88 to R90 take up to 233 W for microseconds at hot plug. D21 at 102 % of standoff |
| Thermal shutdown and monitoring | Concern | RT4 is 17 mm from U2, which can pass 140 C before a trip |
| Clearance | Pass | 0.20 mm minimum against 0.16 mm at JLCPCB for 2 oz. OUT8 to J8 pin 1 is 0.225 mm on B.Cu |
| Creepage | Functional only | 24 V is below the 60 V DC shock limit |
| DRC and DFM | DRC pass, DFM concerns | 0 errors. Rotations, fiducials and small text need attention |
| Safety | Concern | TP3 label is wrong. J3 and J8 use the same plug |

## Chip temperature of U2, 40 C room, bare board

| Load | Normal air | Still air |
|---|---|---|
| Light, 5 V 0.7 A | 58 C | 63 C |
| J3 at 3 A | 77 C | 85 C |
| J3 at 5 A | 105 C | 117 C, up to 140 C |
| Everything at full load | 98 to 130 C | 115 to 151 C |

These replace the lower U2 numbers in `Simulation/B121/Results/Thermal.csv`. The limit is 150 C.

## Suggested fixes, none applied

1. TP3: remove it from the back label "TP3 / 18 / 20  EXTERNAL PULL-UP" and correct two README lines. A pull-up on TP3 shuts the board down.
2. R4 200k to 215k 0.1 %. Trip 27.0 V, release 25.2 V. Worst simulated BUS24 peak 27.97 V. Correct the 24.7 V release figure in the README.
3. U2: add ground vias and copper, and move one temperature sensor to within about 5 mm.
4. Q1: 47 nF from gate to source and R1 4.7k to 2.2k. This stops the pulse from a live reversed plug on an empty board. It does not fix a charged board.
5. C58 1 nF to 4.7 nF, so a J8 short does not shut down the whole board.
6. Move the OUT8 copper edge on B.Cu away from J8 pin 1, to about x = 115.5.
7. Thermal relief on C126 to C133 pin 2.
8. Add a J3 / J8 voltage warning to the silkscreen.
9. Optional: 0 ohm positions at C11, C21, C31, unfitted snubber pads, 100 to 220 pF on OV1 to OV3, 1k across J3 and J8, input filter 0.47 uH plus 10 uF.

## Check in the JLCPCB preview

The rotation of these parts does not match the supplier library, or could not be settled:

- Front: Q2, Q3, Q4, Q6, Q7, U9 look 180 degrees off. U8 looks 90 degrees off.
- Back: U24, U25 and U30 look 90 degrees off.
- Back, depends on JLCPCB's rule for the bottom side: U10, U11, U12, U15, U16, U17, D9, D13, D21, D23, D24, D25, D28, D29, D30, or else U22, U26, U27, U28, U31, U32.

Order 2 oz finished copper and ENIG. Ask for edge rails with fiducials and for a pin 1 confirmation photo.
