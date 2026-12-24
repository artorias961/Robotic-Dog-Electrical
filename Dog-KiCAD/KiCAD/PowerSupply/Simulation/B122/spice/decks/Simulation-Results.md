# Protection decks, PowerSupply B1.22

ngspice decks for the protection circuits. Part values come from `../../ref/board.txt` through `py/make_decks.py`.

## Run

- KiCad ngspice console: `source <deck>.cir`. Each deck runs itself and prints `name = value`.
- Command line, from the `spice` folder: `python py/run.py decks/03_hot_plug.cir ls=2u damp=1e6`. Any `.param` can be changed this way.
- All cases: `python py/run_all.py` writes `results.csv`. `python py/super.py` writes `supervised.csv` (194 start, hold and dip cases plus 2 controls).
- Threshold corners: `py/limits.py` writes `thresholds.csv`.

## What the models are

No vendor models were used. All ICs are behavioural models built from data sheet numbers.

| Part | Model content | Not in the model |
|---|---|---|
| U4 TPS26630 | UVLO, OVP and delay, dVdT ramp, current limit, fast trip, body diode | thermal shutdown, OVP blanking at power-up (not in the data sheet text I read) |
| U5-U7, U10, U11, U16 TPS259474L | limit, fast trip, latch, reverse blocking | thermal shutdown |
| U12, U15, U17 TPS259830L | linear limit, fast trip, soft start, body diode | thermal shutdown |
| Converters | averaged source or one switch cycle, valley current limit | loop response |
| Q1 SUM110P06-07L | level 1 MOSFET, charge-based gate-drain capacitance, body diode | avalanche |
| TVS parts | straight line through breakdown and rated clamp point | real curve, so very high currents overstate the voltage |

Assumed, not measured: ceramic capacitance left at bias (0.6 at 24 V and 12 V, 0.9 at 5 V, 0.95 at 3.3 V), polymer ESR of 12 mohm a part, 20 nH and 6 mohm board loop at a fan port, source of 50 mohm and 1 uH, linear limiter response of U4 (50 us).

## Decks

| Deck | Shows | Limit to compare with | Result |
|---|---|---|---|
| 01_input_step_ov | input jumps 24 to 30 or 33 V, BUS24 peak | TPS56637 28 V recommended, 32 V absolute | 28.1 V worst with the slowest U4, at the recommended limit |
| 02_input_slow_ov | slow rise, OVP trip and release points | release must be above 24 V supply | trip 27.0 V, release 25.2 V, pass |
| 03_hot_plug | live 24 V plugged in through 0.5 to 4 uH | OVP must not trip | no trip to 3 uH. Trips at 4 uH and restarts by itself |
| 04_surge_61000_4_5 | 1.2/50 us, 500 V, 2 ohm, information only | U4 67 V, 75 V for 10 ms | 75.5 V, over |
| 05_reverse_discharged | live reversed plug, empty board | U4 IN -0.3 V, Q1 60 V and 20 V | 1.6 A pulse, IN -0.34 V for a moment, Q1 to 56 V. Improved, small concern |
| 06_reverse_charged | reversed or shorted input, BUS24 charged | same, Q1 240 A pulse | -9 V, 327 A, **fail** |
| 07_u4_inrush | U4 ramp into the BUS24 capacitors | supply 6 A | 0.53 A, pass |
| 08_fan_rail_soft_start | Q5 ramp with five fans | Q5 SOA (graph not read) | 36 W peak, 0.3 J |
| 09_j3_start | U12 start into 5 A, and an overload | 4.75 V | pass at 5 A |
| 10_j3_dead_short, 11_j8_dead_short | short at the pins or at a 30 cm lead | V5, V3V3 must hold | hold, breaker latches |
| 12_fan_port_short | short at a fan port | PTC 100 A | 158 to 183 A at the pins, 60 A at 30 cm |
| 13_breaker_open_kick | breaker opens at 8.5 or 11 A | eFuse 28 V | pass |
| 14_u2_, 14b_u3_high_side_short | shorted converter switch | J3 5.5 V, J8 about 3.6 V | 5.14 V and 3.45 V, pass |
| 15_power_down_reverse | OUT3 against P5 after power off | TPS25983 OUT <= IN + 0.3 V | +0.485 V, **concern** |
| 16_inductive_and_backdrive | inductive J3 load, fans driven by wind | OUT -0.8 V, 16 V capacitors | pass |
| 17_short_then_overshoot | rail overshoot after a J8 or J3 short, U8 input | 2.5 V (2.479 worst) | 2.40 V worst, pass |
| 18_supervised_start | whole-board start, ramps, holds, dips | J8 and 12 V must not latch | 194 of 194 start |

Deck 14b keeps the node names of deck 14: `v5` is V3V3 and `p5` is P33.

## Parameters that are not board values

`r4=200k` is the B1.21 value (decks 01 to 03). These are options that are not fitted: `uni=1` unidirectional D1 (05, 06) and `ds=1` Schottky across U12 (15).

## Traps

- Inside a B source, ngspice-46 pastes `{a/b}` without brackets. Use one plain parameter after a division sign.
- `t_q1_off` in deck 06 counts from the start of the run. The reversal is at 600 us.
- In `results.csv`, a measure marked NOT MEASURED did not happen in that case. It is not a simulation failure.
