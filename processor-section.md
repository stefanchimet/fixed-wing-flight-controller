# Processor and USB section design, v0.1

Status: designed on paper from ST's documents. Not built or tested. Pin assignments are in [pin-map.csv](pin-map.csv).

U1 is an STM32H743VIT6 (LQFP-100). Rails such as 3V3 and 5V_SYS come from the [power section](power-section.md).

## 1. Processor power pins

| U1 pin | Net | Parts |
|---|---|---|
| VDD: 11, 27, 50, 75, 100 | 3V3 | 100 nF at each pin, plus 2 x 4.7 uF nearby |
| VSS: 10, 26, 49, 74, 99 | GND | Short, wide connection to the ground plane |
| VCAP: 48, 73 | VCAP | 2.2 uF (ESR under 100 mohm) at each pin. Join the two pins. **Nothing else connects here** |
| VDDA: 21 | VDDA | 3V3 through a ferrite bead (600 ohm at 100 MHz type), then 1 uF + 100 nF |
| VREF+: 20 | VREF | VDDA through 47 ohm, then 1 uF + 100 nF |
| VSSA: 19 | GND | Ground plane |
| VBAT: 6 | 3V3 | 100 nF. No backup battery |

This package has no separate VDDLDO pin; ST ties it to VDD inside the chip. That is why there are two 4.7 uF capacitors.

## 2. Reset and boot

| Net | Pin | Circuit |
|---|---|---|
| NRST | 14 | 100 nF to GND, button to GND, and the debug connector. The chip has its own pull-up |
| BOOT0 | 94 | 10 k to GND, button to 3V3 |

**To load firmware over USB:** unplug the GPS, hold BOOT, tap RESET, release BOOT. The chip's built-in loader then appears as a USB DFU device.

Unplug the GPS because the loader also listens on the GPS serial pins (PA9/PA10). It uses the first port that seems to talk to it, so GPS data could stop it from choosing USB.

## 3. Crystal

| Ref | Part | Connection |
|---|---|---|
| Y1 | 8 MHz, ABM3B-8.000MHZ-10-D1G-T | PH0 (12) and PH1 (13). Ground the case pads |
| CL1, CL2 | 12 pF, C0G | Each crystal pin to GND |

- Rated -40 to +85 C. A similar part number is only rated down to -10 or -20 C, so check the suffix.
- Startup check: the crystal needs about 0.58 mA/V and ST allows up to 1.5 mA/V. This uses 200 ohm ESR, 10 pF load and an assumed 7 pF shunt capacitance.
- 12 pF assumes about 4 pF of stray capacitance. Measure the frequency on the first board and adjust.

## 4. USB-C

| Ref | Part | Connection |
|---|---|---|
| J1 | GCT USB4105-GF-A | VBUS: A4, A9, B4, B9. GND: A1, A12, B1, B12 |
| R41, R42 | 5.1 k, 1% | One from CC1 (A5) to GND, one from CC2 (B5) to GND. **Do not share one resistor** |
| U7 | USBLC6-2SC6 | D+ through pins 1 and 6, D- through pins 3 and 4, GND pin 2, VBUS pin 5 |
| - | D+ (A6 and B6 joined) | Through U7 to PA12 (71) |
| - | D- (A7 and B7 joined) | Through U7 to PA11 (70) |
| R43, R44 | 100 k / 150 k, 1% | USB_VBUS to PC13 (7) / PC13 to GND |

- D+ and D- need no series resistors. ST builds the matching into the chip.
- PC13 sees 3.0 V at 5 V and 3.3 V at 5.5 V. It needs at least 2.31 V to read high.
- PA9 is normally ST's USB power-detect pin, but the GPS uses it. Firmware must turn off VBUS sensing and use PC13 instead.

## 5. Debug, status and safe startup

| Item | Connection |
|---|---|
| Debug connector, 10-pin 1.27 mm Cortex | 1 = 3V3, 2 = SWDIO (PA13), 4 = SWCLK (PA14), 6 = SWO (PB3), 10 = NRST, 3/5/9 = GND, 7/8 = not connected |
| Console test pads | PD8 (out), PD9 (in), GND |
| LED 1, LED 2 | 3V3 to 1 k to LED to PE3 / PE4. On when the pin is low, about 1.3 mA |
| Buzzer, 5 V magnetic | 5V_SYS to buzzer to AO3400A drain, source to GND. PE5 to 100 ohm to gate, 100 k gate to GND, 1N4148W across the buzzer |
| Motor outputs PB0, PB1 | 100 k to GND, so the ESC sees a steady low while the processor resets |
| PA3 (spare) | 100 k to 3V3. The boot loader listens on this pin, so it should not float |

## 6. Clock speed and heat

**Start at 400 MHz instead of the 480 MHz maximum.** ST's worst-case supply current with every peripheral on and a 105 C chip:

| Speed | Processor | With a 0.2 A microSD burst | Fits the 0.6 A budget? |
|---|---|---|---|
| 400 MHz | 416 mA | about 0.62 A | Just about |
| 480 MHz | 550 mA | about 0.75 A | No, the 3.3 V regulator would run hotter than planned |

The regulator is rated for 1 A, so 480 MHz is a heat problem rather than a hard limit. Measure the real current before raising the speed. The microSD figure is an estimate.

## Layout priorities

1. Put each 100 nF capacitor right at its VDD pin, and the VCAP capacitors right at pins 48 and 73.
2. Keep Y1 and its capacitors against pins 12 and 13, with ground underneath and no other signals nearby.
3. Route D+ and D- as a short matched pair over solid ground, with U7 next to the connector.
4. Keep the VDDA and VREF parts away from the bucks and USB.
5. Make the BOOT and RESET buttons reachable with the board installed.

## Check before ordering boards

- [ ] Enter the pins and a 400 MHz clock in STM32CubeMX
- [ ] Crystal shunt capacitance in the Abracon datasheet
- [ ] J1 footprint against GCT's drawing
- [ ] Buzzer current, and that the AO3400A turns on fully from 3.3 V
- [ ] Load firmware over USB on the first board, with and without the GPS plugged in

## Sources

ST: [STM32H743 datasheet](https://www.st.com/resource/en/datasheet/stm32h743vi.pdf) (DS12110 Rev 11), [AN4938](https://www.st.com/resource/en/application_note/an4938-getting-started-with-stm32h74xig-and-stm32h75xig-hardware-development-stmicroelectronics.pdf) hardware guide, [AN2606](https://www.st.com/resource/en/application_note/an2606-stm32-microcontroller-system-memory-boot-mode-stmicroelectronics.pdf) boot loader guide. Listings: [crystal](https://www.digikey.co.uk/en/products/detail/abracon-llc/ABM3B-8-000MHZ-10-D1G-T/5980052), [USB4105](https://www.digikey.com/en/products/detail/gct/USB4105-GF-A/11198441), [USBLC6-2](https://www.st.com/en/product/USBLC6-2).
