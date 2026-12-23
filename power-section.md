# Power section design, v0.1

Status: calculated on paper. Not simulated, built or tested. Part values can be changed in [power_calc.py](power_calc.py).

**Designed for:** 3S-4S battery, about four 9 g servos at 5 V, one ESC. Parts are rated to survive 6S, but call it a 3S-4S board until 6S has been tested.

## How power flows

```
Battery -> P-FET -> VBAT_P -+-> Buck A -> 5V_BUCK -> mux -> 5V_SYS -+-> main LDO  -> 3V3 (MCU, baro, microSD)
                            |                         ^            +-> IMU1 LDO  -> 3V3_IMU1 (on/off: PD10)
                            |              USB VBUS --+            +-> IMU2 LDO  -> 3V3_IMU2 (on/off: PD11)
                            |                                      +-> two current-limited switches -> all cables
                            +-> Buck B -> 5V_SERVO -> servo header only
```

- Motor current goes straight from the battery to the ESC, not through this board.
- Servos have their own regulator, so a stalled servo should not reset the processor.
- USB never powers the servos.
- Both bucks use the same circuit: one layout to debug and fewer unique parts.

## Load budget (estimates, to be measured on the bench)

| Rail | Typical | Peak | Limit |
|---|---|---|---|
| 3V3 (MCU, microSD, baro) | 0.35 A | 0.6 A | 1 A |
| Each IMU rail | under 10 mA | under 10 mA | 300 mA |
| 5V_SYS total, including the 3.3 V rails | 0.75 A | 2.1 A | 2.5 A (mux) |
| 5V_SERVO | 1-2 A | 5 A | about 3 A continuous, 5 A bursts |

The 3V3 figures assume the processor runs at 400 MHz. At 480 MHz the peak could reach about 0.75 A; see [processor-section.md](processor-section.md).

The 5V_SYS peak is mostly the telemetry radio transmitting. It exceeds a standard 500 mA USB port, so don't transmit at high power on USB alone.

## 1. Battery input

| Ref | Part | Connection |
|---|---|---|
| Q1 | DMP6023LE-13, 60 V P-FET | **Drain to battery +**, source to VBAT_P, gate to Q1_G |
| R1 | 100 k | Q1_G to GND |
| D1 | 12 V Zener (BZT52C12 type) | Cathode to VBAT_P, anode to Q1_G |
| D2 | SMBJ28A, unidirectional | Cathode to VBAT_P, anode to GND |
| C1 | 100 uF, 50 V electrolytic | VBAT_P to GND |

- D2 goes **after** Q1. Before it, a reversed battery would short straight through D2.
- C1 is electrolytic on purpose: its resistance damps the voltage spike when the battery is plugged in.
- Q1 heat: about 0.1 W at 1.5 A, 1.1 W at the 4.6 A worst case (3S nearly empty, everything at peak).
- Put a fuse in the battery lead for bench work.

## 2. Bucks A and B (TPS54560, same circuit twice)

Based on TI's 5 V, 5 A, 7-60 V worked example. Buck A uses refs 1xx, buck B 2xx.

| Ref | Part | Connection (TPS54560 pin) |
|---|---|---|
| Cin | 4 x 2.2 uF, 100 V, X7R | VIN (2) to GND (7), tight against the chip |
| Cboot | 0.1 uF, 16 V, X7R | BOOT (1) to SW (8) |
| D | B560C, 60 V 5 A Schottky | Cathode to SW (8), anode to GND |
| L | 6.8 uH, XAL7070-682 | SW (8) to output |
| Cout | 3 x 47 uF, 10 V, X5R/X7R | Output to GND |
| Rtop / Rbot | 53.6 k / 10.2 k, 1% | Output to FB (5) / FB to GND |
| Ruv1 / Ruv2 | 442 k / 90.9 k, 1% | VIN to EN (3) / EN to GND |
| Rt | 243 k, 1% | RT/CLK (4) to GND, sets 400 kHz |
| Rc + Cc | 16.9 k in series with 4.7 nF | COMP (6) to GND |
| Cp | 47 pF, C0G | COMP (6) to GND |
| Pad | Thermal pad | GND, with thermal vias |

**Buck B only:** add 470 uF, 10 V low-ESR (Cbulk) and an SMBJ6.0A clamp from 5V_SERVO to GND. Servos can push energy back into the rail, and the buck cannot absorb it.

| Result | Value |
|---|---|
| Output | 5.00 V, worst case 4.87-5.14 V |
| Turns on / off | 6.5 V / 5.0 V rising / falling |
| Inductor peak at 5 A | 5.7 A on 4S. Part is listed at 12.8 A saturation; chip limit is 6.3-8.8 A |
| Phase margin (simple model) | Buck A about 68 deg. Buck B above 70 deg for bulk ESR from 10 to 300 mohm |

Estimated chip and diode heat, using TI's 42 C/W board figure:

| Load | Chip, 3S empty | Chip, 4S full | Diode, 3S empty / 4S full |
|---|---|---|---|
| 2 A | 0.37 W, +15 C | 0.28 W, +12 C | 0.6 / 0.9 W |
| 3 A | 0.79 W, +33 C | 0.54 W, +23 C | 0.9 / 1.4 W |
| 5 A | 2.12 W, +89 C | 1.34 W, +56 C | 1.4 / 2.4 W |

Two choices to know about:
- **Turn-off is 5.0 V, far below an empty pack, on purpose.** Cutting power in flight to save a battery would crash the plane. Firmware should warn about low battery instead.
- **TI's example inductor was not used.** Listings disagree on its saturation current (6 A or 7.9 A), too close to the chip's limit.

## 3. USB / battery selection

| Ref | Part | Connection |
|---|---|---|
| U3 | TPS2116DRL | VIN1 (3) = 5V_BUCK, VIN2 (6) = USB_VBUS, VOUT (2, 7) = 5V_SYS, GND (1) |
| - | MODE (5) | Tie to VIN1 (priority mode) |
| R31 / R32 | 33 k / 10 k, 1% | 5V_BUCK to PR1 (4) / PR1 to GND |
| - | ST (8) | Open drain, low when on USB. Leave on a test point |
| C31, C32, C33 | 10 uF, 1 uF, 47 uF | On 5V_BUCK, USB_VBUS, 5V_SYS |

It uses the battery supply when that is above about 4.3 V (3.96-4.64 V across tolerance), otherwise USB. This replaces the Schottky pair, which would have dropped the peripheral rail to about 4.6 V.

## 4. 3.3 V rails

| Ref | Part | Connection |
|---|---|---|
| U4 | TLV75733P**DYD** | IN (1) and EN (3) = 5V_SYS, OUT (5) = 3V3, GND (2) and pad. 10 uF in, 10 uF out |
| U5 | TPS7A2033PDBV | IN (1) = 5V_SYS, EN (3) = PD10, OUT (5) = 3V3_IMU1, GND (2). 1 uF in, 1 uF out |
| U6 | TPS7A2033PDBV | IN (1) = 5V_SYS, EN (3) = PD11, OUT (5) = 3V3_IMU2, GND (2). 1 uF in, 1 uF out |

- **Use the DYD package for U4.** It has a heat pad. Estimated rise is 36-55 C at 0.35 A and 62-95 C at 0.6 A, depending on copper, so give it copper and vias.
- Both IMUs stay **off** until firmware turns them on, because the chips pull EN low internally.
- To power-cycle an IMU: drive its SPI and CS pins low, turn EN off, wait 20 ms, turn it on, then set it up again. Otherwise it can stay half-powered through its data pins.

External cables get their 5 V through two current-limited switches. See [connectors-section.md](connectors-section.md).

## 5. Voltage sensing

| Signal | Pin | Divider (top / bottom) | At the pin |
|---|---|---|---|
| Battery | PC0 | 100 k / 10 k | 1.53 V at 16.8 V; full scale 36.3 V |
| 5V_SYS | PA2 | 10 k / 10 k | 2.5 V at 5 V |
| 5V_SERVO | PC5 | 10 k / 10 k | 2.5 V at 5 V |
| Motor current | PC1 | 1 k in series | Depends on the ESC. **Must stay below 3.3 V** |

Add 100 nF from each pin to GND.

## Layout priorities

1. Keep the Cin, chip and catch diode loop as small as possible on both bucks.
2. Keep both bucks and inductors away from the IMUs and compass connector.
3. Route FB away from SW and the inductor.
4. Use an unbroken ground plane. Return servo current to the battery input without crossing the IMU area.
5. Add test points on VBAT_P, 5V_BUCK, 5V_SERVO, 5V_SYS, 3V3 and both IMU rails.

## Check before ordering boards

- [ ] Q1: gate voltage rating and thermal figures in the datasheet (not confirmed yet)
- [ ] U3: starts from USB alone with MODE tied to an unpowered VIN1 (check TI's truth table)
- [ ] Real stall current of the chosen servos
- [ ] Ceramic capacitor values at their working voltage
- [ ] Stock and lifecycle for every part
- [ ] Simulate both bucks, then load-test the first board with a current-limited supply

## Sources

Datasheets: [TPS54560](https://www.ti.com/lit/ds/symlink/tps54560.pdf), [TPS2116](https://www.ti.com/lit/ds/symlink/tps2116.pdf), [TLV757P](https://www.ti.com/lit/ds/symlink/tlv757p.pdf), [TPS7A20](https://www.ti.com/lit/ds/symlink/tps7a20.pdf). Listings: [XAL7070](https://www.coilcraft.com/en-us/products/power/shielded-inductors/molded-inductor/xal/xal7070/), [DMP6023LE](https://diodes.com/part/view/DMP6023LE), [7447798720](https://www.digikey.co.uk/en/products/detail/würth-elektronik/7447798720/2268627). Switching loss and load currents are estimates.
