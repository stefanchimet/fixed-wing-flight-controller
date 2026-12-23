# Connectors and microSD section design, v0.1

Status: designed on paper. Not built or tested. Pin assignments are in [pin-map.csv](pin-map.csv).

## 1. Protected 5 V for the cables

A shorted GPS or radio cable must not reset the processor, so cables do not connect straight to 5V_SYS.

| Ref | Part | Feeds | Limit resistor (ILIM, pin 5) | Current limit |
|---|---|---|---|---|
| U11 | TPS2553DBVR | 5V_RC: receiver only | 49.9 k, 1% | About 0.52 A |
| U12 | TPS2553DBVR | 5V_EXT: GPS, telemetry, airspeed, spare | 20 k, 1% | About 1.3 A |

Same wiring for both: IN (1) and EN (3) to 5V_SYS, GND (2), OUT (6) to the rail. Use 1 uF on the input and 10 uF on the output.

- FAULT (4) goes low when a cable is overloaded: U11 to PE0 (97), U12 to PE1 (98), each with 10 k to 3V3. Firmware can then warn the pilot.
- The receiver has its own switch, so a GPS or radio fault should not cost you control of the plane.
- The switch turns back on by itself when the short is gone.

## 2. Cable connectors (JST-GH)

Pin orders for J2, J3 and J5 follow the [Pixhawk connector standard](https://raw.githubusercontent.com/pixhawk/Pixhawk-Standards/master/DS-009%20Pixhawk%20Connector%20Standard.pdf), so common modules should plug in. TX and RX are named from this board's side.

| Pin | J2 GPS | J3 Telemetry | J4 Receiver | J5 Airspeed | J6 Spare serial |
|---|---|---|---|---|---|
| Part | SM06B-GHS-TB | SM06B-GHS-TB | SM04B-GHS-TB | SM04B-GHS-TB | SM04B-GHS-TB |
| 1 | 5V_EXT | 5V_EXT | 5V_RC | 5V_EXT | 5V_EXT |
| 2 | TX PA9 (68) | TX PD5 (86) | TX PC6 (63) | SCL PB10 (46) | TX PE8 (38) |
| 3 | RX PA10 (69) | RX PD6 (87) | RX PC7 (64) | SDA PB11 (47) | RX PE7 (37) |
| 4 | SCL PB6 (92) | CTS PD3 (84) | GND | GND | GND |
| 5 | SDA PB7 (93) | RTS PD4 (85) | | | |
| 6 | GND | GND | | | |

- 2.2 k from each SCL and SDA to 3V3.
- **All signals are 3.3 V.** PE7 cannot take 5 V at all. The receiver and airspeed plugs have the same shape but are not interchangeable, so label them clearly.
- Each contact is rated 1 A. A 100 mW SiK radio is listed at about 0.1 A when transmitting. Check the figure for a 500 mW radio.

**Static protection:** four TPD4E05U06DQAR, one next to each group of connectors. Signals on pins 1, 2, 4, 5; ground on 3 and 8.

| Ref | Protects |
|---|---|
| U13 | GPS: TX, RX, SCL, SDA |
| U14 | Telemetry: TX, RX, CTS, RTS |
| U15 | Receiver TX, RX and airspeed SCL, SDA |
| U16 | Spare serial TX, RX |

CAN (PD0, PD1) goes to test pads only in this version.

## 3. Servo and ESC header (J7, 3 x 8 pins, 2.54 mm)

| Channel | Signal pin | Middle pin |
|---|---|---|
| 1-4 servos | PD12 (59), PD13 (60), PD14 (61), PD15 (62) | 5V_SERVO |
| 5-6 servos | PA0 (22), PA1 (23) | 5V_SERVO |
| 7-8 motors | PB0 (34), PB1 (35) | **Not connected** |

- The third row is ground on all eight channels.
- 100 ohm in series with every signal, at the processor. It limits current if a servo wire touches 5 V.
- Channels 7-8 leave the middle pin open so an ESC's built-in 5 V supply cannot fight the servo supply.

## 4. ESC current sensor pads

Two pads: CURRENT, through the 1 k resistor to PC1 (16), and GND. The ESC's output must stay below 3.3 V.

## 5. microSD (J8, Hirose DM3AT-SF-PEJM5)

| J8 contact | Net | Parts |
|---|---|---|
| 1 DAT2 | PC10 (78) | 47 k to 3V3 |
| 2 DAT3 | PC11 (79) | 47 k to 3V3 |
| 3 CMD | PD2 (83) | 47 k to 3V3 |
| 4 VDD | 3V3 | 10 uF + 100 nF at the socket |
| 5 CLK | PC12 (80) | 33 ohm in series, at the processor |
| 6 VSS | GND | |
| 7 DAT0 | PC8 (65) | 47 k to 3V3 |
| 8 DAT1 | PC9 (66) | 47 k to 3V3 |
| Card switch A | GND | |
| Card switch B | PD7 (88) | 10 k to 3V3. Low means a card is in |

- The bus runs up to 50 MHz at 3.3 V. Start at 25 MHz.
- The socket is only rated down to -25 C, so it sets the cold limit for the board.
- Insert the card before powering up. A card's inrush could dip the processor's supply.

## Layout priorities

1. Put each static protection chip right at its connector, before the signal goes anywhere else.
2. Keep the GPS connector away from the bucks and battery wires. The compass is in the GPS module, so give its cable room to sit far from motor current.
3. Put the servo header next to buck B, with a wide 5V_SERVO area and its own ground path back to the battery input.
4. Keep the six microSD lines short, similar in length and over solid ground.
5. Put USB, microSD, BOOT and RESET on an edge you can reach with the board in the plane.
6. Label every connector and mark pin 1.

## Check before ordering boards

- [ ] Chosen GPS and airspeed modules: pin order, and that signals are 3.3 V
- [ ] Peak current of the chosen telemetry radio
- [ ] Short each cable's 5 V on the first board and confirm the processor keeps running
- [ ] Receiver wiring; many receivers come with bare pads
- [ ] JST and Hirose footprints, stock and lifecycle

## Sources

[TPS2553](https://www.ti.com/lit/ds/symlink/tps2553.pdf), [TPD4E05U06](https://www.ti.com/product/TPD4E05U06), [Hirose DM3](https://mm.digikey.com/Volume0/opasdata/d220001/medias/docus/9054/DM3.pdf), [ST AN5200](https://www.st.com/resource/en/application_note/an5200-sdmmc-and-sdio-interfacing-with-stm32-microcontrollers-stmicroelectronics.pdf), [JST GH listing](https://uk.rs-online.com/web/p/pcb-headers/7521800), [SiK radio](https://docs.holybro.com/radio/sik-telemetry-radio-v3). The 47 k, 33 ohm and 100 ohm values are common practice, not from these documents.
