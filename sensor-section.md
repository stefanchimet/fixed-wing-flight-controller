# Sensor section design, v0.1

Status: designed on paper from the makers' datasheets. Not built or tested. Pin assignments are in [pin-map.csv](pin-map.csv).

Each IMU has its own supply, its own SPI bus and its own data-ready line. The only things they share are 5V_SYS, ground and the processor.

## 1. IMU 1: ICM-42688-P (U8)

| U8 pin | Net | Parts |
|---|---|---|
| 1 SDO | PA6 (30) | |
| 14 SDI | PA7 (31) | |
| 13 SCLK | PA5 (29) | 22 ohm in series at the processor |
| 12 CS | PA4 (28) | 10 k to 3V3_IMU1 |
| 4 INT1 | PC4 (32) | Data ready |
| 5 VDDIO | 3V3_IMU1 | 10 nF at the pin |
| 8 VDD | 3V3_IMU1 | 0.1 uF + 2.2 uF at the pin |
| 6 GND, 7 reserved | GND | Pin 7 must be grounded |
| 9 INT2/FSYNC/CLKIN | GND | Unused |
| 2, 3, 10, 11 reserved | Not connected | |

SPI up to 24 MHz.

## 2. IMU 2: BMI270 (U9)

| U9 pin | Net | Parts |
|---|---|---|
| 1 SDO | PE13 (43) | |
| 14 SDx | PE14 (44) | |
| 13 SCx | PE12 (42) | 22 ohm in series at the processor |
| 12 CSB | PE11 (41) | 10 k to 3V3_IMU2 |
| 4 INT1 | PE15 (45) | Data ready |
| 5 VDDIO | 3V3_IMU2 | 100 nF at the pin |
| 8 VDD | 3V3_IMU2 | 100 nF at the pin |
| 6 GNDIO, 7 GND | GND | |
| 2 ASDx, 3 ASCx | Not connected | **Do not ground these** |
| 9 INT2, 10 OCSB, 11 OSDO | Not connected | |

SPI up to 10 MHz. After every power-up, firmware must do one throwaway read to select SPI, then load Bosch's 8 kB setup file. That takes about 6.6 ms at 10 MHz.

## 3. Barometer: DPS368 (U10)

| U10 pin | Net | Parts |
|---|---|---|
| 5 SDO | PB14 (53) | |
| 3 SDI | PB15 (54) | |
| 4 SCK | PB13 (52) | |
| 2 CSB | PB12 (51) | 10 k to 3V3 |
| 6 VDDIO, 8 VDD | 3V3 | 100 nF at each pin |
| 1, 7 GND | GND | |

- **SPI mode 3 only**, up to 10 MHz. Both IMUs also accept mode 3, so use it for all three.
- It has no interrupt line in this wiring. Firmware reads it on a timer.

## 4. Turning an IMU off and on

This is the feature that lets the board recover a stuck sensor. The pins must not be driven above the sensor's supply: the limit is supply + 0.3 V on the BMI270 and + 0.5 V on the ICM-42688-P. So the order matters:

1. Set that bus's CS, clock and data-out pins low. Turn on the pull-down on data-in and data-ready.
2. Turn off the regulator (PD10 or PD11 low).
3. Wait 20 ms. The regulator's built-in 150 ohm discharge empties about 3.3 uF in roughly 3 ms.
4. Turn the regulator on and wait 5 ms. It takes up to about 1.2 ms to start.
5. Set CS high, then set the sensor up again.

At power-up both regulators are off. **Firmware must keep the SPI pins low until each rail is on.**

## Layout priorities

1. Put both IMUs close together near the board's center of mass, with their axes lined up. Any rotation between them must be written down and fixed in firmware.
2. Keep them away from the bucks, inductors, mounting holes, board edges and the USB connector. Heat and board bending both shift the readings.
3. Route no signals under either IMU.
4. Give each IMU its own regulator, capacitors and routes, with no shared vias. A single fault should not reach both.
5. Put the barometer away from heat, with open-cell foam over its vent hole. Do not wash the board or blow air into the hole. Use no-clean solder paste.
6. Add test points on both IMU rails and on each CS, clock and data line.

## Check before ordering boards

- [ ] ICM-42688-P pins and capacitors against the newest datasheet (I used revision 1.2; revision 1.9 exists)
- [ ] Both IMUs running on breakout boards, including the off/on sequence above
- [ ] IMU footprints and pin 1 direction against the makers' drawings
- [ ] Vibration: decide on soft mounting for the whole board

## Sources

[ICM-42688-P](https://media.digikey.com/pdf/Data%20Sheets/TDK%20PDFs/ICM-42688-P_DS_Rev1.2.pdf) rev 1.2, [BMI270](https://www.bosch-sensortec.com/media/boschsensortec/downloads/datasheets/bst-bmi270-ds000.pdf) rev 08, [DPS368](https://www.infineon.com/dgdl/Infineon-DPS368-DataSheet-v01_01-EN.pdf?fileId=5546d46269e1c019016a0c45105d4b40) v1.1, [TPS7A20](https://www.ti.com/lit/ds/symlink/tps7a20.pdf). Series resistors and mounting advice are general practice, not from these datasheets.
