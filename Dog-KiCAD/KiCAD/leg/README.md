# Leg bench wiring

Wiring for testing one leg on the bench: a Teensy 4.1, three hobby servos (tilt, hip and knee), and three Adafruit INA228 current-sensor boards (product 5832), one per servo. The schematic is [`leg.kicad_sch`](leg.kicad_sch).

The servo pins come from the legs firmware's `app.overlay`, the I²C pins from Zephyr's Teensy 4.1 board files, and the board details from Adafruit's guide and PCB files.

> [!WARNING]
> **Power the INA228 boards from the Teensy's 3.3V pin, not 5 V.** The boards have no regulator or level shifter. Their 10 kΩ SDA and SCL pull-ups go straight to VIN, so at 5 V the I²C lines would sit at 5 V, and the Teensy 4.1's pins can't take that.

> [!CAUTION]
> **Use separate supplies.** Feed LEG_5V from its own fused branch of the [power board](../PowerSupply/README.md)'s single 5 V output (J3, version B1.19). Feed BT1 from a separate 5 V servo source. Connect their grounds at the signal reference. Keep motor return currents away from logic leads.

> [!IMPORTANT]
> **The firmware's INA228 support hasn't run on hardware yet.** The legs firmware drives the servos on pins 4, 5 and 6, reads each board's current at 1 kHz and its VBUS, power, energy and charge at 10 Hz, and cuts the servos when an ALRT pin on 7, 8 or 9 trips. It builds, but none of this has been tested on a Teensy.

## Schematic

![Schematic exported from leg.kicad_sch. Teensy 4.1 (U1) pins 4, 5 and 6 drive the tilt, hip and knee servos (M1 to M3). Pins 18 (SDA0) and 19 (SCL0) run to three Adafruit INA228 boards: U2 at 0x40, U3 at 0x41 and U4 at 0x44, powered from the Teensy's 3.3V pin (Vout). The 5 V supply BT1 (PowerSupply1+) feeds each board's VIN+ and VBUS only. LEG_5V feeds U1 VIN with C1 (100 µF) to GND. Each board's VIN− feeds its servo's + wire. Each board's ALRT pin goes to Teensy pin 7, 8 or 9 (ALRT0 to ALRT2), with 10 kΩ pull-ups R1 to R3 to 3.3 V.](images/leg-bench-schematic.svg)

| In the drawing | Meaning |
| --- | --- |
| Green line | Wire |
| Dot | Wires joined |
| Lines crossing without a dot | Not joined. Each board's VIN− wire crosses the +5 V line this way. |
| Flag label (`SDA0`, `ALRT0`, …) | Joined to every other label with the same name |
| Power labels | LEG_5V feeds Teensy VIN. PowerSupply1+ feeds the servo circuit. Vout is the 3.3 V sensor supply. |
| Text inside a board | Its I²C address, and the jumpers that set it |

| Part | What it is |
| --- | --- |
| U1 | Teensy 4.1 |
| U2, U3, U4 | INA228 boards for the tilt, hip and knee servos |
| M1, M2, M3 | Tilt, hip and knee servos |
| BT1 | 5 V servo supply (bench PSU or battery) |
| C1 | 100 µF across LEG_5V, at the Teensy |
| R1, R2, R3 | 10 kΩ pull-ups on the ALRT lines |

Not in the schematic: the joint position sensors on pins 14–16, the micro-USB console, and Ethernet to the master.

To update the image after changing the schematic, run this from this folder (see [`__Scripts__`](../../__Scripts__/README.md)):

```
python ../../__Scripts__/export_schematic_svg.py leg.kicad_sch images/leg-bench-schematic.svg
```

## How each servo gets power

![One servo's power loop. Servo supply + goes to the board's VIN+ terminal, through the 15 mΩ shunt to VIN−, then to the servo's red V+ wire. The servo's ground wire returns to supply −, which also joins the Teensy GND and the boards' GND. The board's VIN pad takes 3.3 V from the Teensy and carries no servo current.](images/servo-power-loop.svg)

1. **Supply + to VIN+.** The servo supply's + goes to the board's VIN+ screw terminal. One supply feeds the VIN+ terminal on all three boards.
2. **Through the shunt.** On the board, the current flows through the 15 mΩ shunt to the VIN− terminal. The shunt is already on the board, so there's nothing to wire. The INA228 reads the small voltage across it, and that's the current measurement.
3. **VIN− to the servo.** Each board's VIN− goes to the red V+ wire of the servo it measures.
4. **Servo ground back to supply −.** The servo's brown or black wire returns to the supply's −. The Teensy GND and every board's GND join that same ground. That's what the ground symbols on the schematic mean.

V_SERVO in this figure is PowerSupply1+. Connect each VBUS to its servo measurement input. Leave Teensy VIN on LEG_5V only.

**VIN and VIN+ are different pads.** VIN, next to SCL and SDA, takes 3.3 V from the Teensy and only runs the sensor chip. VIN+ and VIN− on the screw terminal carry the servo current.

## Wire list

| Net | From | To |
| --- | --- | --- |
| `PWM0` | Teensy pin 4 | M1 (tilt servo) signal wire |
| `PWM1` | Teensy pin 5 | M2 (hip servo) signal wire |
| `PWM2` | Teensy pin 6 | M3 (knee servo) signal wire |
| `SDA0` | Teensy pin 18 | SDA on U2, U3 and U4 |
| `SCL0` | Teensy pin 19 | SCL on U2, U3 and U4 |
| `Vout` (`+3.3V`) | Teensy 3.3V | VIN on U2, U3 and U4, and R1, R2 and R3 |
| `GND` | Teensy GND | GND on U2, U3 and U4, every servo ground wire, BT1 −, and C1 |
| `PowerSupply1+` (servo 5 V) | BT1 + | VIN+ and VBUS on U2, U3 and U4 |
| LEG_5V | Power board J3 +, through a splitter and this leg's fuse (about 1 A) | U1 VIN pin 48 and C1 |
| `GND` (LEG_5V return) | Power board J3 −, through the splitter | Teensy GND |
| Servo + ×3 | VIN− on U2, U3 and U4 | The + (red) wire of M1, M2 and M3 |
| `ALRT0` | U2 ALRT | Teensy pin 7, and R1 |
| `ALRT1` | U3 ALRT | Teensy pin 8, and R2 |
| `ALRT2` | U4 ALRT | Teensy pin 9, and R3 |

The 15 mΩ shunt sits on each board between VIN+ and VIN−, so the servo current flows in at VIN+ and out at VIN−. Use the labels printed on the board's terminal block.

## STEMMA QT cabling

The Teensy has no STEMMA QT port. Use a STEMMA QT to male-header cable from the Teensy to the first board, then ordinary STEMMA QT cables from board to board. Both QT ports on each board carry the same four signals, so the order doesn't matter.

| Cable wire | Teensy 4.1 | Board |
| --- | --- | --- |
| Red | 3.3V | VIN |
| Black | GND | GND |
| Blue | Pin 18 | SDA |
| Yellow | Pin 19 | SCL |

Colors are from Adafruit's STEMMA QT cables (products 4209 and 4397), which follow the Qwiic convention. Jumper wires to the board's header pins work the same way.

The QT cables don't carry VBUS or ALRT. Wire those to the board's header pins.

## Jumpers on the back

| Board | Measures | A0 | A1 | Address | VBUS jumper |
| --- | --- | --- | --- | --- | --- |
| U2 | Tilt servo (M1) | Open | Open | `0x40` | Either |
| U3 | Hip servo (M2) | Closed | Open | `0x41` | Either |
| U4 | Knee servo (M3) | Open | Closed | `0x44` | Either |

An open A0 or A1 jumper leaves that pin pulled to GND through 10 kΩ, and closing it ties the pin to VIN. Addresses are from TI's Table 7-2. Label each board with its address once you've soldered the jumpers.

The jumpers can only tie A0 and A1 to VIN, so the board offers just four addresses: `0x40`, `0x41`, `0x44` and `0x45`. `0x42` would need A0 wired to SDA, and the board's 10 kΩ pull-down on A0 would then drag SDA low.

The VBUS jumper can be open or closed, because VBUS is wired to the supply anyway (see [VBUS](#vbus)).

## VBUS

The INA228 measures two things:

- **Current**, from the voltage across the shunt (VIN+ minus VIN−).
- **Voltage**, from the VBUS pin. This is the supply voltage, measured against GND.

From those two, the chip also works out power (voltage × current) and keeps running totals of energy and charge. Here, VBUS reads the servo supply voltage, which can show the supply sagging when a servo stalls, or a battery running low.

Each board's VBUS pin is wired to the 5 V supply (`PowerSupply1+`), the same net as VIN+. On the bench, run a wire from VBUS to the supply +, or close the VBUS jumper on the back, which joins VBUS to VIN+ on the board. Either gives the same reading, and doing both is harmless.

Without it, VBUS floats: current still reads correctly, but voltage and power don't.

> [!CAUTION]
> VBUS goes to the 5 V supply, never to VIN. VIN is the Teensy's 3.3 V rail, so with the jumper closed, a wire from VBUS to VIN would short the servo supply onto it.

## ALRT

Each board's ALRT pin has its own Teensy pin: U2 goes to pin 7, U3 to pin 8 and U4 to pin 9 (`ALRT0` to `ALRT2`). The INA228 pulls ALRT low when a reading crosses a limit set in its registers. The chip can also watch the supply voltage, the power and its own temperature (TI quotes an alert response of 75 µs).

The firmware sets one limit per board: the joint's current limit, in either direction, compared on each averaged reading (every 0.8 ms), the same as its software check. The pin is latched, so a short trip isn't missed. The firmware reads the three pins every 1 ms without using I²C, so the trip still works if the bus is stuck. It then cuts the servos and latches a fault, and reads the chip's `DIAG_ALRT` register to log which limit tripped, which also releases the pin.

- **ALRT is open-drain, and the board has no pull-up on it,** so R1, R2 and R3 (10 kΩ) pull each line up to 3.3 V.
- **Pull ALRT up to 3.3 V, never 5 V.** The pin can't go above the board's VIN + 0.3 V.
- **Pins 7 and 8 are also Serial2.** The firmware's console runs over USB, so they're free. Any free pin works if that changes.

> [!NOTE]
> **Nothing is sent to the ALRT pin.** It's an output only: the INA228 drives it and the Teensy only reads it. The alert setup goes over I²C to each board's address: U2 tilt `0x40`, U3 hip `0x41`, U4 knee `0x44`. At boot the firmware writes the current limits (`SOVL`/`SUVL`: ±3 A tilt, ±4 A hip and knee) and `DIAG_ALRT` (latched, active-low). After a trip it reads `DIAG_ALRT`, which releases the pin. Every 100 ms it checks the setup and writes it again if a board lost power.

## Teensy power

Connect LEG_5V to U1 VIN pin 48 and C1 positive. C1 negative goes to GND. Remove the old connection to BT1 positive first. Check isolation with power disconnected. Keep INA228 logic and pull-ups on the Teensy 3.3 V rail. Leave the power board's 3.3 V output (J8) disconnected.

- **Give each leg its own fuse, about 1 A.** The power board has one 5 V port (J3) for all four legs, so split it off the board. J3 only limits at about 6 A, which can overheat thin wire. A short on one leg can still turn off 5 V for all of them.
- **VIN takes 3.6–5.5 V,** so the supply must stay at or below 5.5 V.
- **Cut the VIN–VUSB pad if USB and the supply can be connected at the same time.** The Teensy 4.1 joins VIN and VUSB through a pad on its underside. With the pad intact, the 5 V supply would feed back into the computer's USB port. Once it's cut, the Teensy runs only from VIN, and USB still carries data.

## Before you power it

- **Don't add pull-ups on SDA or SCL.** Each board has 10 kΩ on SDA and SCL, so three boards give about 3.3 kΩ in parallel, which is fine for a short 3.3 V bus.
- **The shunt is fixed at 15 mΩ, rated 10 A.** That gives ±163.84 mV ÷ 15 mΩ ≈ ±10.9 A full scale, or about ±2.7 A in the chip's high-resolution range (±40.96 mV). If your servo's stall current is under about 2.7 A, that range reads in finer steps.
- **Power the servos from the separate BT1 supply, never from the Teensy's pins,** and connect that supply's ground to the Teensy's GND. Hobby servo wires are usually orange, yellow or white for signal, red for V+, and brown or black for ground.
- **Cut the VIN–VUSB pad first** if USB will be plugged in while the supply is on (see [Teensy power](#teensy-power)).

## What this was checked against

- **Servo pins 4, 5, 6:** `submodule/Legs/app.overlay` routes them to FlexPWM2 submodules 0, 1 and 2, output A (pads GPIO_EMC_06, GPIO_EMC_08 and GPIO_B0_10), at 50 Hz.
- **I²C pins 18 (SDA) and 19 (SCL):** Zephyr 4.4's `boards/pjrc/teensy4/teensy4-pinctrl.dtsi` puts LPI2C1 SDA on GPIO_AD_B1_01 (pin 18) and SCL on GPIO_AD_B1_00 (pin 19). Zephyr's INA228 driver (`ti,ina228`) needs `rshunt-micro-ohms = <15000>` for this board's shunt.
- **Firmware:** `app.overlay` turns on the three INA228s at `0x40`, `0x41` and `0x44` with `adc-mode = "Bus and shunt voltage continuous"` (ADC_CONFIG B081h), watches the ALRT pins on 7, 8 and 9 (GPIO2 pins 17, 16 and 11), and sends the console over USB (`cdc_acm_uart0`). Zephyr's board files leave LPUART4 (Serial2, pins 7 and 8) off.
- **Adafruit INA228 board:** Adafruit's PCB files (`Adafruit-INA228-PCB`, Eagle schematic) show no regulator or level shifter. They show the 10 kΩ SDA and SCL pull-ups to VIN, A0 and A1 jumpers to VIN with 10 kΩ pull-downs, the VBUS jumper between VBUS and VIN+, a 15 mΩ shunt between VIN+ and VIN−, 0.1 µF and 10 µF on VIN, and two STEMMA QT ports carrying GND, V+, SDA and SCL. ALRT runs only from the chip to header pin 8, with no pull-up. The product page and learn guide give the 10 A rating, default address 0x40, and high-side wiring (VIN+ to the supply, VIN− to the load).
- **INA228 chip:** TI datasheet SLYS021A (Rev. A, May 2022):
  - Addresses: Table 7-2
  - Shunt input range: Electrical Characteristics (6.5)
  - Pin functions: Table 5-1
  - ALRT maximum of VS + 0.3 V: Absolute Maximum Ratings (6.1)
  - ALRT open-drain, and the alert sources: 7.3.7
  - 75 µs alert response: Features
  - VBUS to "the voltage powering the load": Figure 10-1
- **The schematic:** `leg.kicad_sch`, checked with kicad-cli 10.0.8. Its netlist has 14 nets, all matching the wire list. ERC reports no errors on the INA228 boards, servos, resistors, battery or C1. Its remaining errors are the Teensy's unused pins and the power symbols without a power flag, plus 3 warnings that some nets have two names (`+5V` and `PowerSupply1+`, `+3.3V` and `Vout`, `GND` and `PowerSupply1-`).
- **The schematic image:** made from `leg.kicad_sch` by `__Scripts__/export_schematic_svg.py`. It runs `kicad-cli sch export svg --exclude-drawing-sheet`, then crops the result to the drawing and shrinks the file without changing the drawing.
- **The power-loop figure:** checked for overlapping labels, loose wire ends, and arrows that aren't on a wire.

The local LegPower symbol is based on the repository Teensy symbol by XenGi. Pin 46 supplies 3.3 V and pin 47 is ground. NC marks describe unused header pins in this specific bench harness. This schematic is a wiring guide. The leg PCB is empty.
