# Parts list

This is for one Chambermaid v1 on a Snapmaker U1. Item numbers match [drawing sheet 1](drawings/sheet-01.svg).

## Printed parts

Print everything in PETG or ASA, not PLA, because it sits in warm air. Use 0.2 mm layers and no supports. The files are already the right way up for printing.

| Item | Part | Qty | File in `print/` | Walls | Infill | Filament |
|---|---|---|---|---|---|---|
| P1 | Housing | 1 | `box/housing` | 3 | 15 % | 316 g |
| P2 | Back with fan guard | 1 | `box/back` | 3 | 20 % | 84 g |
| P3 | Carbon cartridge | 1 | `box/cartridge` | 2 | 20 % | 72 g |
| P4 | Cartridge lid | 1 | `box/cartridge_lid` | 2 | 20 % | 41 g |
| P5 | Controller tray for your board | 1 | `controller-tray/`, see below | 3 | 30 % | about 10 g |
| P6 | Cartridge handle | 1 | `box/cartridge_handle` | 4 | 40 % | 5 g |
| R1 | Riser, front left | 1 | `riser/common/front_left` | 4 | 15 % | 181 g |
| R2 | Riser, front right | 1 | `riser/common/front_right` | 4 | 15 % | 187 g |
| R3 | Riser, middle left | 1 | `riser/common/middle_left` | 4 | 15 % | 60 g |
| R4 | Riser, middle right | 1 | `riser/common/middle_right` | 4 | 15 % | 54 g |
| R5 | Riser, rear left | 1 | `riser/rear-vent/rear_left` | 4 | 15 % | 218 g |
| R6 | Riser, rear right | 1 | `riser/rear-vent/rear_right` | 4 | 15 % | 222 g |
| R7 | Peg | 4 | `riser/common/peg_print_4`, one peg per file, so print 4 copies | 3 | 30 % | about 1 g each |

That's a little under 1.5 kg of PETG: about 530 g for the box and 925 g for the riser. The weights are estimates. R5 and R6 are for the box at the rear. For a side vent, see [the U1 page](printers/snapmaker-u1.md).

## Bought parts

| Item | Part | Qty | What it must be |
|---|---|---|---|
| B1 | Fan | 1 | 5 V, 4-pin PWM, 120 x 120 x 25 mm, with holes 105 mm apart. The design uses the [Noctua NF-A12x25 5V PWM](https://www.noctua.at/en/products/nf-a12x25-5v-pwm/specifications), which draws up to 0.35 A. The 12 V version won't work. |
| B2 | Controller board | 1 | Hosyond ESP32-S3 N16R8, or another board from the table below |
| B3 | DS18B20 temperature probe | 1 | Waterproof type: steel tip 6 mm across and about 30 mm long, three wires, 1 m cable |
| B4 | 4.7 kΩ resistor | 1 | Often supplied with the probe |
| B5 | 1 kΩ resistor | 1 | |
| B6 | M3 hex nut | 2 | Ordinary type, 5.5 mm across and 2.4 mm thick. Lock nuts are too thick for the slots. |
| B7 | M3 x 10 mm button head screw | 2 | 1 for the back, 1 for the cartridge lid. An M3 x 10 thumbscrew also works on the back, but not on the lid. |
| B8 | Activated carbon pellets | about 300 mL | 4 mm pellets. Anything under 3 mm falls through the slots. |
| B9 | Foam tape | about 2.6 m | 5 mm wide, 3 mm thick: 0.6 m for the cartridge, the rest under the SAMLA's rim |
| B10 | Female jumper wires, 2.54 mm | 8 | Or solder the wires straight to the board |
| B11 | Small cable tie | 2 | |
| B12 | USB cable | 1 | USB-A to the board's socket, long enough to reach the printer's port. An inline switch saves unplugging it for ABS. |
| B13 | IKEA SAMLA box, 45 L (12 gallon) | 1 | The top hat, used upside down. The [listing](https://www.ikea.com/us/en/p/samla-box-with-lid-clear-s69440761/) includes a lid, which you don't need. |

The fan's own four screws hold it to the back. You also need heat-shrink tubing or electrical tape, and a drop of glue for each peg and nut.

**Tools:** soldering iron, 2 mm hex key, small Phillips and flat screwdrivers, wire strippers, multimeter.

## Optional: 4 inch hose adapter

Only for venting through a hose. The adapter screws to the back's add-on mount ([sheet 12](drawings/sheet-12.svg)).

| Item | Part | Qty | What it must be |
|---|---|---|---|
| A1 | Hose adapter, printed | 1 | `print/add-ons/hose_adapter_4in`, 3 walls, 25 % infill, 86 g |
| A2 | M3 x 10 mm button head screw | 4 | Same as B7 |
| A3 | M3 hex nut | 4 | Same as B6 |
| A4 | 4 in (100 mm) vent hose | 1 | Short and straight. The spout is 99.5 mm across outside, with a ridge of about 101.3 mm. |
| A5 | Hose clamp for 4 in hose | 1 | |
| A6 | Foam tape | about 0.4 m | Optional thin strip round the opening |

## Controller boards

Measure your board before you print its tray. The size is the circuit board alone, without the USB socket or an antenna that hangs over the end. Copies vary by a few millimeters.

| Board | Tray file | Tray made for | Program | Status |
|---|---|---|---|---|
| Hosyond ESP32-S3 N16R8 | `hosyond-esp32-s3-n16r8` | 58 x 28 mm | Pins set | Board size is from sellers' listings of similar boards, and its 25.4 mm pin spacing is inferred. Neither has been measured. |
| Seeed XIAO ESP32C3 | `xiao` | 21.1 x 17.8 mm | Pins set | Not yet built |
| Other Seeed XIAO boards | `xiao` | 21.1 x 17.8 mm | Add its pins | Not yet built |
| ESP32-C3 or S3 SuperMini | `supermini` | up to 23.6 x 18 mm | Add its pins | Not yet built |
| Espressif ESP32-DevKitC V4 | `esp32-devkitc-v4` | 48.3 x 27.9 mm | Add its pins | Not yet built |
| ESP32 DevKit V1, 30 pins | `esp32-devkit-v1-30pin` | 51.6 x 28.3 mm | Add its pins | Not yet built |
| Espressif ESP32-S3-DevKitC-1 | `esp32-s3-devkitc-1` | 62.9 x 25.4 mm | Pins set, same as the Hosyond | Not yet built. Many copies of this board are 28 mm wide and need the Hosyond tray. |
| Espressif ESP32-C6-DevKitC-1 | `esp32-c6-devkitc-1` | 51.8 x 25.4 mm | Add its pins | Not yet built |
| XIAO soldered to perfboard | `perfboard-30x70` | 70 x 30 mm | Depends on the XIAO | Not yet built. Keep solder off the middle 9 mm of the back. |

[CONTRIBUTING.md](../CONTRIBUTING.md#add-a-controller-board) covers other boards.
