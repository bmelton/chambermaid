# Chambermaid

A USB-powered fan box that draws hot air out of a 3D printer's chamber through activated carbon, to help prevent heat creep when printing PLA. A small controller runs the fan when the chamber gets too hot and stops it at normal temperature.

The first riser is for the Snapmaker U1. Only the riser changes for other printers.

> **Status:** version 1 prototype. The firmware compiles and its fan logic is tested on a computer, but nothing has been printed, wired or run on a printer yet. The U1's top dimensions come from a published top hat design, so measure your printer before printing the riser. Have someone qualified check the design before you use it.

## What's here

| Folder | Contents |
|---|---|
| `firmware/chambermaid/` | Arduino program for the Seeed XIAO ESP32C3 |
| `firmware/test/` | Fan logic tests that run on a computer |
| `print/` | STL files for each part, and 3MF plates for a 270 mm bed |
| `joint-test/`, `box-test/` | Small test pieces to print first |
| `cad/` | Source of the 3D design, in the Partdown text format. `riser.part.txt` holds the sizes that change per printer. |

Powered means "keep the chamber cool". Plug it in for PLA, unplug it for ABS or ASA.

## Riser joints

The four riser quarters slide together with no screws or nuts.

1. Print `joint-test/joint-test.3mf` first (about 45 g). It has one tongue and three slots. One dot is 0.15 mm of slack, two dots 0.20 mm, three dots 0.25 mm. The riser files use 0.20 mm.
2. Lower a slot onto the tongue and press until it clicks. Pick the tightest one that you can press on by hand and that doesn't lift off again.
3. If that isn't the two-dot slot, change "Slack in the slide-in joints" on both riser quarters with slots, then export them again.
4. For the riser, stand the front left and rear right quarters on a flat table. Lower the other two over their tongues and press over each seam until it clicks.
5. To take it apart, pull each arm's free end inward with a fingernail or a small screwdriver while lifting that quarter.

## Box joint

The box slides down over two rails on the riser and clicks. No screws or inserts are needed there.

1. After the joint test, print `box-test/box-test.3mf` (about 60 g). It's a rail piece and a slot piece cut from the real parts.
2. Slide the slot piece down over the rails until it clicks. If the joint test suited a slack other than 0.20 mm, set "Slack on the riser's rails" in the housing to that too.
3. Assemble the whole box first, probe included, then slide it on. The probe drops into the open notch beside the rails.
4. To take it off, pull the arm inside the riser inward with a fingernail or a small screwdriver, and lift the box.

Lift everything by the riser's sides, not by the box.

Both fits are simulated, not yet printed.

## Wiring (Seeed XIAO ESP32C3)

| From | To |
|---|---|
| Fan black (ground) | GND |
| Fan yellow (power) | 5V |
| Fan green (speed) | D3 |
| Fan blue (PWM) | D1, through 1 kΩ |
| Probe red | 3V3 |
| Probe black (blue on some) | GND |
| Probe data (white or yellow) | D2 |
| 4.7 kΩ resistor | between D2 and 3V3 |

Go by the fan's pin order (ground, power, speed, PWM) if its wires are a single color.

## Loading the program

**Arduino IDE:** install the "esp32" board package by Espressif (3.x), and the OneWire and DallasTemperature libraries. Open `firmware/chambermaid/chambermaid.ino`, pick the board "XIAO_ESP32C3", and upload.

**Tests:** `cd firmware/test && g++ -std=c++17 test_fan_control.cpp -o t && ./t`

The serial monitor at 115200 baud shows the chamber temperature, fan speed and any fault.

## How it behaves

- The fan starts at 38 °C at 35 % speed, reaches full speed at 45 °C, and stops at 35 °C. All four numbers are at the top of the program.
- If the probe is missing or fails, the fan runs at full speed.
- If the fan does not turn for about 10 seconds, it says so in the serial monitor and tries full speed.

## Bench test before mounting

1. Power it from a computer. At room temperature the fan should be still.
2. Hold the probe in warm water above 45 °C. The fan should start, then reach full speed.
3. Let it cool below 35 °C. The fan should stop.
4. Unplug the probe. The fan should run at full speed.

## Other printers

Only the riser changes. The housing slides onto the same two rails on every riser. Measure the printer's top edge, corner radius and corner recesses, and set those sizes in the riser.

## License

MIT. See [LICENSE](LICENSE). The U1 top dimensions were measured from [srinn's DIY top hat](https://github.com/srinn/snapmaker-u1-diy-top-hat). None of its files are included here.
