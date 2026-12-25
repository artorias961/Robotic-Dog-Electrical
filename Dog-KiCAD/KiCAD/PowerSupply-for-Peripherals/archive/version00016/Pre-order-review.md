# B1.16 | Order on hold

The B1.15 source matched commit eae8372 and PCB hash prefix ce5b8354. The review correctly identified missing independent leg shutdown, inadequate standalone transient performance and the absence of a Q5 gate clamp. Its predicted peaks are model-dependent. U14 already provided local protection. B1.15 TP17 included U22 permission as well as U15 power-good.

## Review disposition

| Finding | B1.16 response and remaining work |
|---|---|
| 1. Leg converter failure | Added U23, R105–106, C138, D36–38 and RT4. The unloaded B1.15 EN4 divider would reach 7.5 V at 24 V, above the [TPS25947](https://www.ti.com/lit/ds/symlink/tps25947.pdf) 6.5 V absolute limit. Check clamp voltage and latch timing on all four rails. A TVS alone cannot contain a sustained converter short. |
| 2. Load transients | All 24 modeled steps and 6 boot profiles stayed in band with the onboard banks. Verify real cable loss, ESR and [TPS56637](https://www.ti.com/lit/ds/symlink/tps56637.pdf) stability before attaching computers. |
| 3. Gate margin | D39, R96 and R110 address the gate stress. A modeled live short reached 12.08 V gate-to-source. Verify actual clamp dynamics, low-input drive and [Q5 safe operating area](https://www.aosmd.com/sites/default/files/res/datasheets/AOD4184A.pdf) over hot repeated starts. The fast case reached 37.0 W and 6.06 A, near or above nominal U15 limiting. Maximum startup energy was 0.409 J. |
| 4–5. J2 | Resistive 2.412 Ω cases started with the new bank. No added external capacitor is required by this model. The precheck can reject constant-current loads. Gate them externally. J2 can remain live with Q5 off. Check TP21 and the terminal itself. |
| 6–7. J3/J8 | Longer ramps reduced modeled loaded peaks to 3.33 and 3.48 A. U17 overload still settled at 2.69 V. A persistent low rail has no independent timed shutdown. Verify both outputs under overload and require brownout isolation at the load. |
| 8–9. Restart and sensors | Automatic recovery remains possible. Require an explicit controller re-arm after a fault before allowing motion. Open sensors can defeat temperature protection. Check all four thermistors at assembly and verify hot inhibit and recovery. No firmware changes are included. |
| 10. Legs | Separate fault pads added. Shared reset remains. Confirm capacitor charging does not trigger the [TPS2553-1](https://www.ti.com/lit/ds/symlink/tps2553-1.pdf) latch and measure transients against its 7 V absolute limit. The downstream TVS cannot guarantee this limit. |
| 11–12. Cooling and F2 | At 40 °C ambient with the specified cooled plate the modeled board peaks were 79.5 and 94.0 °C. Check actual capacitor, Q5, U4, U13, U14 and fuse temperatures. F2 carries 71% of nominal at 5 A. Applying a 75% design factor requires a temperature factor of at least 0.952. Verify the actual [451 curve](https://www.littelfuse.com/assetdocs/fuse-451-and-453-datasheet?assetguid=533cd5cc-956c-4243-867f-6ab5a62f6ba1) before sustained operation. |
| 13–14. Copper | Wider RAMP12 dropped about 10.2 mV at 5 A and 20 °C. [JLCPCB](https://jlcpcb.com/capabilities/pcb-capabilities) lists 0.16 mm track and spacing for two layers at 2 oz. The 0.20 mm rule exceeds this. Confirm pad, drill, mask and assembly tolerances separately. |
| 15–16. Assembly | Pull-up notes added. Check every rotation against Assembly-orientation.csv in the JLC preview, especially L5–L9, C40–C41, Q1, Q5, U23, D5, D36–D39 and polarized parts. Verify pin pitch, orientation, body clearance and mating locks. |
| 17–18. Procurement and documentation | Catalog snapshot covered 94 codes. C417330 showed 19 units for three per board. Recheck lifecycle and stock before ordering. Updated output capacitance, wiring, archive links and version history. |

## Fault test priority

A simulated 20 mΩ live short after 80 ms shut J2 off. The cable peak was 114 A, while the modeled source peaked near 34 A. The capacitor bank discharges locally. These numbers are sensitive to loop inductance, wiring, device models and ESR. They do not qualify the protection. Verify the pulse ratings of [R111–R113](https://www.vishay.com/docs/30100/wsl.pdf), L9 saturation, D35, Q5, F2, connector and wiring. The TI macro does not establish U15 current limiting at 12 V. Check U5/U10 backup, remaining outputs and clearing time with an instrumented energy-limited test fixture and dummy loads. Do not use a direct wire short.

The PC hot branch estimate was 17.31 mΩ and 4.856 V at CN2, including assumed contact and wire losses. Confirm with four-wire measurements. Validate chassis fit, EMI, plug-in surge and actual robot loads before release. No battery or servo operation is approved by these checks.
