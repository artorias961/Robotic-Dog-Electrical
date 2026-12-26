# B1.23 bench bring-up

B1.23 is B1.22 with 28 more test pads (TP30 to TP57). The steps and limits are the same.

Work in order. Stop at the first failed step. No Teensy, sensor, PC or USB cable is connected until step 12.

Where the numbers come from:

- **Calculated**: from the resistor values on the board and typical datasheet thresholds.
- **Model**: from the project simulations. No board has been measured yet.
- The first good board gives you the real values. Write them down.

## What you need

- Bench supply, 0 to 28 V, at least 4 A, with a current limit and an output button. Set its overvoltage cut to 26 V if it has one, and to 28 V only for step 8.
- Multimeter with 10 Mohm input, ohms and diode modes. A second one helps.
- XT60 input lead with a 7.5 A or lower inline fuse, 16 AWG or thicker, polarity checked twice.
- Loads (or an electronic load):

| Output | Load | Resistor | Heat in resistor |
|---|---|---|---|
| J3, 5 V | 1 A | 5 ohm, 10 W | 5 W |
| J3, 5 V | 2 A | 2.5 ohm, 25 W | 10 W |
| J3, 5 V | 5 A | 1 ohm, 50 W on metal | 26 W |
| J8, 3.3 V | 1 A | 3.3 ohm, 10 W | 3.5 W |
| J8, 3.3 V | 3 A | 1.1 ohm, 25 W on metal | 10 W |
| Fan port, 12 V | 0.5 A each | 24 ohm, 15 W (five) | 6 W each |

- 10 kohm resistor, short jumper wire, magnifier, thermocouple or thermal camera, safety glasses.
- Oscilloscope if you have one. Its ground clip goes only to a GND test pad.
- A clear, fireproof surface. Nothing metal under the board. The back carries live 24 V at the J1 pins and at F9, F10 and F11.

## Rules for every step

- Turn the supply output off before you touch, plug or solder anything.
- **Discharge wait: 60 seconds after power off.** Then measure J3, J8, J21 pin 2 and TP4 to GND. All must be below 1 V.
- If J3 or J8 stays up, drain it with 100 ohm, 1 W for 5 seconds. After a trip with no load, J3 has no drain path and J8 needs about 6 minutes.
- A trip latches. To reset: output off, wait 60 seconds, find the cause, output on.
- **Never add a pull-up to TP3.** 10 kohm to 3.3 V lifts the DELAY net to about 3.0 V and shuts the whole board off. TP18 and TP20 do need one.
- Do not pull up TP17.

**Stop and switch off at once if:** you see smoke or smell burning, any part passes 85 C, the input current passes the step limit, J3 passes 5.5 V, J8 passes 3.6 V, or a fan port passes 13 V.

## Test points

Distances are in mm from the left and top edges, looking at the **front**. For back pads, turn the board over like a page, so the left edge becomes the right edge.

| Pad | Label | Side | From left, top | Expected when running, no load | Pass |
|---|---|---|---|---|---|
| TP1 | OFF +2.5V | front | 39, 15 | 2.5 V | 2.3 to 2.8 V |
| TP2 | GND | front | 43, 15 | reference | |
| TP3 | PG24 +1.7V | front | 47, 15 | 1.72 V after 3 s | 1.6 to 1.85 V |
| TP4 | +24V | front | 51, 15 | input less about 10 mV | within 0.2 V of input |
| TP5 | FLT_N +3.3V PULL-UP | front | 25, 17 | floating, do not use | |
| TP6 | PG1 +2.8V | front | 5, 78 | 2.80 V | 2.65 to 2.95 V |
| TP7 | +12V | front | 27, 78 | 12.06 V | 11.8 to 12.3 V |
| TP8 | GND | front | 31, 69 | reference | |
| TP9 | PG2 +3.0V | front | 56, 78 | 3.04 V | 2.85 to 3.2 V |
| TP10 | +5V | front | 78, 78 | 5.10 V | 5.00 to 5.20 V |
| TP11 | GND | front | 82, 69 | reference | |
| TP12 | PG3 +3.1V | front | 119, 78 | 3.08 V | 2.9 to 3.2 V |
| TP13 | +3V3 | front | 141, 78 | 3.38 V | 3.32 to 3.45 V |
| TP14 | GND | front | 145, 69 | reference | |
| TP15 | RDY1 +2.8V | back | 5, 71 | 2.8 V | 2.6 to 2.95 V |
| TP16 | RDY2 +3.0V | back | 56, 71 | 3.0 V | 2.8 to 3.2 V |
| TP17 | J2PG +2.8V | back | 24, 80 | 2.80 V | 2.65 to 2.95 V |
| TP18 | J3PG | back | 80, 78 | needs 10 kohm to TP13 | above 3 V |
| TP20 | J8PG | back | 139, 78 | needs 10 kohm to TP13 | above 3 V |
| TP21 | TP21 +2.6V = 12V / 4.57 | back | 33, 102 | 2.64 V | 2.55 to 2.70 V |
| TP26 | CHECK +2.5V | back | 73, 18 | 2.5 V | 2.4 to 2.6 V |
| TP27 | J2UV +1.8V | back | 18, 21 | 1.84 V | 1.78 to 1.92 V |
| TP28 | J8UV +1.8V | back | 137, 15 | 1.85 V | 1.78 to 1.92 V |
| TP30 | +24V IN | front | 9, 30 | supply voltage | same as the supply |
| TP31 | - GND | front | 6, 25 | reference |  |
| TP32 | +24V FUSED | front | 30, 9 | TP30 less a few mV | within 0.2 V of TP30 |
| TP33 | +24V U1 IN | front | 40, 26 | same as TP4 | within 0.1 V of TP4 |
| TP34 | +24V U2 IN | front | 85, 26 | same as TP4 | within 0.1 V of TP4 |
| TP35 | +24V U3 IN | front | 131, 26 | same as TP4 | within 0.1 V of TP4 |
| TP36 | +12V U1 OUT | front | 19, 64 | 12.06 V | 11.8 to 12.3 V |
| TP37 | +5V U2 OUT | front | 69, 64 | 5.10 V | 5.00 to 5.20 V |
| TP38 | +3V3 U3 OUT | front | 133, 64 | 3.38 V | 3.32 to 3.45 V |
| TP39 | +12V FANS | front | 21, 93 | 12.06 V | 11.8 to 12.3 V |
| TP40 | - GND | front | 17, 96 | reference |  |
| TP41 | +5V OUT | front | 81, 101 | 5.10 V | 5.00 to 5.20 V |
| TP42 | - GND | front | 90, 101 | reference |  |
| TP43 | +3V3 OUT | front | 105, 101 | 3.38 V | 3.32 to 3.45 V |
| TP44 | +12V AUX | front | 79, 6 | about 12 V | 11.0 to 12.8 V |
| TP45 | +2.5V REF | front | 78, 10 | 2.50 V | 2.45 to 2.55 V |
| TP46 | TEMP1 +1.4V | front | 8, 62 | 1.38 V at 25 C | 1.24 to 1.53 V at 30 to 20 C |
| TP47 | TEMP2 +1.5V | front | 53, 61 | 1.49 V at 25 C | 1.34 to 1.63 V at 30 to 20 C |
| TP48 | TEMP3 +1.5V | front | 121, 63 | 1.49 V at 25 C | 1.34 to 1.63 V at 30 to 20 C |
| TP49 | TEMP4 +1.6V | front | 94, 52 | 1.57 V at 25 C | 1.43 to 1.71 V at 30 to 20 C |
| TP50 | RDY3 +3.0V | back | 119, 71 | 3.0 V | 2.8 to 3.2 V |
| TP51 | +12V U15 | back | 21, 87 | 12.06 V | 11.8 to 12.3 V |
| TP52 | J3 AMPS +0.12V/A | back | 76, 75 | near 0 V, about 0.62 V at 5 A | rises about 0.124 V per amp |
| TP53 | - GND | back | 34, 78 | reference |  |
| TP54 | - GND | back | 82, 73 | reference |  |
| TP55 | - GND | back | 140, 82 | reference |  |
| TP56 | - GND | back | 133, 15 | reference |  |
| TP57 | - GND | back | 24, 25 | reference |  |

**Using the new pads**

- Black probe on a pad marked `-`, red probe on a pad marked `+`. The printed voltage is the normal reading with no fault. Measure only. Never add a pull-up, a load or a jumper to TP30 to TP57.
- **Follow the power.** 24 V: TP30, TP32, TP4, then TP33 to TP35. 12 V: TP36, TP7, TP51, TP39. 5 V: TP37, TP10, TP41. 3.3 V: TP38, TP13, TP43. The first pad with no voltage is just after the part that is off or open.
- **TP30, TP32 and TP33 to TP35 carry live 24 V.** Do not let the probe slip onto a neighbouring part.
- **TP52 shows the J3 current:** amps = volts / 0.124. Use it as a check, not as a calibrated meter.
- **TP46 to TP49 fall as the board warms.** The board shuts off near 0.39 V. Use a meter with at least 10 Mohm input.

Connector pins: on J1, J3 and J8 the chamfered side is minus. Fan headers J21 to J25: pin 1 GND, pin 2 +12 V, pin 3 tach (not connected), pin 4 PWM. The square pad on the back is pin 1.

## 1. Look before power

1. Compare pin 1 of every chip with the silkscreen mark. Look hardest at the small back chips U10, U11, U12, U15, U16 and U17. They fit their pads when turned by 180 degrees, and the solder still looks good.
2. Do the same for U4 to U7 on the front.
3. Check that the cathode band matches the silkscreen bar on D9, D13, D21, D23, D24, D25, D28, D29 and D30 (back) and D1, D5, D22, D26, D35 and D39 (front). D1 is bidirectional, so its direction does not matter.
4. Check the plus side on C13 to C16, C23 to C26, C33 to C36, C40, C41 and C126 to C133.
5. Look for solder bridges at the 0.5 mm pitch chips, and for solder balls under J3, J8 and the fan headers.
6. Check that nothing metal can touch the back of J1.

**Pass:** no part turned, no bridge. **Stop:** any doubt about a pin 1. Fix it before power.

## 2. Unpowered resistance

Ohms mode. Red lead on the point, black lead on GND (TP2). Capacitors charge from the meter, so wait up to 60 s for the reading to settle. Chips lower the calculated value, so treat these as rough.

| Point | Calculated | Stop below |
|---|---|---|
| J1 plus | open or climbing | 1 kohm |
| TP4 (24V) | 66 kohm | 5 kohm |
| L1, either end (12 V raw) | 11 kohm | 1 kohm |
| L2, either end (5 V raw) | 4.6 kohm | 500 ohm |
| L3, either end (3.3 V raw) | 3.1 kohm | 500 ohm |
| TP7 (12V) | 4.0 kohm | 1 kohm |
| TP10 (5V) | 920 ohm | 400 ohm |
| TP13 (3V3) | 950 ohm | 400 ohm |
| J21 pin 2 | 2 kohm | 500 ohm |
| J3 plus | above 900 ohm, climbs slowly | 200 ohm |
| J8 plus | above 900 ohm, climbs slowly | 200 ohm |

Then check: J1 minus to TP2, J3 minus and J8 minus must be below 0.5 ohm. Pin 2 of J21 to pin 2 of each other fan port must be below 1 ohm.

## 3. Unpowered diode check

Diode mode. **Red lead on GND, black lead on the point.** This finds turned diodes.

| Point | Expected | Meaning if wrong |
|---|---|---|
| TP4, TP7, TP10, TP13 | 0.15 to 0.35 V | open: D22, D23, D24 or D25 missing |
| J3 plus | 0.4 to 0.75 V | D13 |
| J8 plus | 0.4 to 0.85 V | D21 |
| J21 pin 2 | 0.15 to 0.45 V | D9, D35 |
| J1 plus | open | a reading means Q1 is shorted or turned |

Swap the leads (red on the point). TP4, TP7, J3, J8 and J21 may not settle between 0.1 and 0.4 V. If one does, a diode on that rail is turned round. TP10 and TP13 have 1 kohm across them and can read 0.3 to 1 V. Judge those two by the ohms table.

## 4. Reverse polarity, 5 V then 24 V

The board must be fully discharged and have no loads.

1. Supply off. Limit 50 mA. Connect minus to J1 plus, and plus to J1 minus. Never plug in a live reversed supply, and never reverse a charged board. Simulation still shows a 327 A pulse on a charged board. On an empty board it is about 1.6 A.
2. Turn the output on at 0 V. Raise it slowly to 5 V for 5 s, then slowly to 24 V for 5 s.
3. **Pass:** current below 1 mA, TP4 within 0.1 V of zero. **Stop:** any more current.
4. Output off. Wait 60 s. Restore the correct polarity and check it with the meter at the plug.

## 5. First power, 15 V

1. Limit 50 mA. Set 15 V. Output on.
2. **Expected:** 4 to 10 mA (calculated). The red FAULT LED may light, because 15 V is under the 20.4 V start limit.
3. Check TP1 2.3 to 2.8 V, TP26 2.4 to 2.6 V, TP4 below 1 V, and all outputs below 0.2 V.
4. **Stop:** over 25 mA, or TP4 above 1 V.

## 6. 24 V with the board held off

1. Output off, wait 60 s. Join TP1 (OFF) to TP2 (GND) with a short wire.
2. Limit 50 mA. Set 24.0 V. Output on.
3. **Expected:** 10 to 20 mA. TRIP LED lit, possibly dim. TP1 0 V, TP4 below 1 V, outputs below 0.2 V.
4. Remove the wire while powered. The board must **stay off**. This proves the latch.
5. Output off. Wait 60 s.
6. **Stop:** over 30 mA, or any output comes up.

## 7. First full start, no load

1. Limit **2.0 A**. The fan capacitors take about 1 A from the supply for some milliseconds (calculated). A lower limit can make the input sag and the board restart or latch.
2. Set 24.0 V. Output on. Watch the current.
3. **Expected:** three green LEDs. Under 100 mA after 2 s. The model gives about 50 mA.
4. **Stop:** over 200 mA after 2 s, any red LED, or a repeating start.
5. Fill in the whole test point table. Then measure at the connectors:

| Output | Pass, no load |
|---|---|
| J3 | 5.00 to 5.20 V |
| J8 | 3.32 to 3.45 V |
| J21 to J25, pin 2 | 11.7 to 12.3 V |

6. Leave it on for 5 minutes. No part may pass 50 C at room temperature.
7. Output off. Time how long J3, J8 and J21 pin 2 take to fall below 1 V. Calculated: about 10 to 15 s. If any takes longer than 60 s, use your longer time as the discharge wait.

With an oscilloscope, trigger on J3 at 1 V rising. J3 and J8 must rise smoothly without overshoot past 5.5 V and 3.6 V. J3 is good after roughly 90 ms (model).

## 8. Input limits, no load

Limit 0.5 A. Change the voltage slowly.

| Test | Expected | Pass |
|---|---|---|
| Lower from 24 V until TP4 falls | 19.1 V | 18.5 to 19.6 V |
| Raise from 18 V until TP4 returns | 20.4 V | 19.9 to 20.9 V |
| Raise from 24 V until TP4 falls | 27.0 V | 26.4 to 27.6 V |
| Lower slowly until TP4 returns | 25.2 V | 24.4 to 26.0 V |

Do the overvoltage test last, quickly, and with no load. The board must restart by itself on the way down, before 24.0 V.

If the restart is not clean at 0.5 A, switch off, wait 60 s and repeat with 2 A. **Never go above 28 V.** Set 24.0 V again and put the supply overvoltage cut back to 26 V.

## 9. One output at a time

Connect each load with the power off. Set the limit to 1.5 A for up to 2 A of load, and 2.0 A for the 5 A step. Run each step for 2 minutes, and measure at the connector.

| Load | Input current, calculated | Pass at the connector |
|---|---|---|
| J8, 1 A | 0.20 A | 3.30 to 3.45 V |
| J8, 3 A | 0.50 A | 3.25 to 3.42 V |
| J3, 1 A | 0.27 A | 5.00 to 5.18 V |
| J3, 2 A | 0.49 A | 4.98 to 5.15 V |
| J3, 5 A, watch U2 | 1.18 A | 4.90 to 5.10 V |
| J21, 0.5 A | 0.31 A | 11.5 to 12.2 V |
| All five fan ports, 0.5 A each | 1.35 A | 11.4 to 12.1 V |

U2 is the hottest part, and its chip is hotter than its surface. Without the heat spreader, stop the 5 A step as soon as U2 reaches 80 C.

**Stop:** input current more than 20 % above the table, a trip, or any part above 80 C.

**Fan dials, no fan fitted.** Put 10 kohm from pin 4 to TP10 (5V). Read pin 4 with the meter on DC volts:

| Dial | On time | Reading |
|---|---|---|
| Fully counterclockwise | about 28 % | 1.2 to 1.8 V |
| Middle | about 70 % | 3.3 to 3.8 V |
| Fully clockwise | 100 % | 4.9 to 5.2 V |

A scope must show about 25 kHz (22 to 28 kHz). Repeat for all five.

## 10. Load steps and full load

1. Fit the heat spreader HS1, the pads H1 to H7 and the standoffs. Check with the meter that HS1 does not touch J1 plus, J3 plus or J8 plus, and that no cut lead reaches it.
2. J3: hold 0.5 A, then switch a further 2 A on and off. Repeat with 4.5 A. With a scope, J3 must stay between 4.75 and 5.35 V. Without one, check only that nothing trips.
3. J8: hold 0.3 A, then switch 2.7 A. It must stay between 3.15 and 3.50 V.
4. Set the limit to 3.5 A. Load J3 at 5 A, J8 at 3 A and all five fan ports at 0.5 A. **Expected:** 2.9 to 3.1 A.
5. Read temperatures at 1, 5, 15 and 30 minutes: U1 to U7, U10 to U12, U15 to U17, Q1, Q5, L1 to L3, F1, F2, F9 and the XT60 pins.

**Pass:** all below 75 C at 25 C room temperature, and rising less than 1 C in the last 5 minutes. **Stop:** 85 C. Parts above 60 C burn skin. The sensors trip near 71 C (fans only), 76 C and 80 C (RT4, beside U2), but the chips are hotter than the sensors.

## 11. Overload and short circuit

Do these last, on a board you can afford to lose. Use an electronic load. Wear glasses. Input limit 3.5 A.

**Overload.** Raise the current by 0.1 A every second. Never hold a limiting output for more than 5 s.

| Output | Limit, nominal | Pass range | What must happen |
|---|---|---|---|
| J3 | 5.97 A | 5.1 to 6.8 A | voltage falls or J3 goes off, J8 and fans stay on |
| J8 | 3.65 A | 3.1 to 4.2 A | J8 goes off and stays off, J3 and fans stay on |
| One fan port | resettable fuse holds 1.1 A, trips at 2.2 A | load at 2.3 A trips within 60 s | that port falls below 3 V, other ports stay on |

After each test: output off, wait 60 s, output on. The output must return with normal voltage. The fan fuse needs a few minutes to cool, and gets above 100 C. Do not touch it.

**Short circuit.** Fit the short **with the power off**, then switch on. Do not short a live output with a wire: J3 and J8 store enough charge for a strong spark.

1. Short J3 with 16 AWG wire. Output on for 2 s. **Pass:** J3 below 0.1 V, J8 and fans normal, input below 200 mA after 1 s.
2. Output off, wait 60 s, remove the short, start again. J3 must return.
3. Repeat with J8. J8 must stay latched off.
4. Repeat with J21 pin 1 to pin 2. All fan ports staying off is correct here. J3 and J8 must stay on.

**Stop:** any part gets hot within 2 s, F1, F2, F9, F10 or F11 opens, or the output does not return.

Repeat the no-load table from step 7 after all of these. Every value must match your first readings within 1 %.

## 12. Real loads

1. Put coloured labels on the J3 and J8 cables. The plugs are identical, and 5 V on a 3.3 V load destroys it.
2. Connect one fan at a time. Check that it starts, and that the dial changes its speed.
3. With the Teensy still unplugged, measure polarity and voltage at the far end of the J3 cable. It must be 4.75 to 5.25 V.
4. Power off, wait 60 s, connect **one** Teensy board. No USB cable, unless its VIN to VUSB link is cut.
5. Power on with a 1 A limit for this first test, fans unplugged. If the board does not start at 1 A, use 2 A.
6. Run for 30 minutes. Check temperatures, then add the others one at a time.
7. Connect a PC only after this, and only with VIN and VUSB separated.

## Record

Date, board number, input current at no load, every test point, connector voltages at each load, trip currents, discharge time and the highest temperature with its part name.
