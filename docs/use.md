# Using it

**Plugged in means "keep the chamber cool".** Plug it in for PLA. Unplug it for ABS or ASA, which need a hot chamber. It can't yet tell which material you're printing.

## What it does

| Chamber | Fan |
|---|---|
| Reaches 38 °C (100 °F) | Starts at 35 % speed |
| 38 to 45 °C | Speeds up with the temperature |
| 45 °C (113 °F) or more | Full speed |
| Falls to 35 °C (95 °F) | Stops |
| Probe missing or broken | Full speed |

To change these, edit the four numbers at the top of `firmware/chambermaid/chambermaid.ino` and upload it again.

## If something's wrong

Plug the board into a computer and open the serial monitor at 115200 baud. It prints a line about every three seconds.

| What you see | What to check |
|---|---|
| `PROBE NOT FOUND`, fan always at full speed | The probe's three wires, and the 4.7 kΩ resistor between data and 3V3 |
| `FAN NOT TURNING` | If it's still: its plug, its 5 V supply, and anything touching the blades. If it's spinning: its speed wire. |
| The board restarts when the fan starts | The USB port can't give enough power. The fan alone can draw 0.35 A. Use a separate USB supply rated for 1 A or more. |
| No fan and no fault on an ESP32-S3 board | The 5V pin. See [the check in the assembly guide](assembly.md#2-load-the-program-and-test-the-board). |
| Chamber stays hot at full speed | The room's temperature, tired or dusty carbon, blocked slots, or something close behind the guard |

## Looking after it

- Replace the carbon when you start to smell the filament again. How long it lasts hasn't been measured.
- To change the carbon, unplug USB and take the box off the riser as in [step 7](assembly.md#7-mount-it). Remove the screw in the top of the box, tilt the back's top away and lift its hooks out. Then lift the handle and pull the cartridge straight out. One screw frees its lid, which slides off. The [assembly guide](assembly.md#5-build-the-fan-box) covers filling and closing.
- Brush dust off the guard and the fan.

## Limits

- Carbon takes up odors and some vapors. It doesn't catch fine particles, so keep the room ventilated.
- A [hose](assembly.md#optional-add-a-4-inch-hose) cuts the airflow, more so if it's long or bent. The flow with one hasn't been measured. Venting also draws room air into the printer, so watch the chamber temperature.
- This is a cooling aid for PLA. It isn't a certified fume extractor or a safety device.
- The Noctua fan is rated for air up to 60 °C.
- Snapmaker doesn't publish how much current the U1's USB port gives, so try it with the fan at full speed before you rely on it.
