# Assembly

Have everything on the [parts list](BOM.md) ready. Item numbers such as P1 are the ones used there. Allow time to print the test pieces first, since they can save a long reprint.

## 1. Print the test pieces

| Test | File | What should happen |
|---|---|---|
| Riser seams | `joint-test/joint-test.3mf` | The three-dot slot presses onto the tongue by hand and clicks. The riser uses that fit. |
| Fan box slots | `box-test/slot`, with your printed riser or `box-test/rail.stl` | The slot piece drops onto the rails by its own weight and clicks lightly. |
| Pegs | `riser/common/peg_print_4` | Each peg drops into the printer's corner hole. |

If one doesn't fit, fix it before you print the big parts:

- **Riser seams:** change "Slack in the slide-in joints" in the riser pieces with slots.
- **Box slots:** raise "Slack on the riser's rails" in the housing.
- **Pegs:** change their diameter.

## 2. Load the program and test the board

Do this on the bench, before the board goes into its tray.

1. In the Arduino IDE, install the "esp32" board package by Espressif (version 3), and the OneWire and DallasTemperature libraries.
2. Open `firmware/chambermaid/chambermaid.ino` and pick your board:
   - **Hosyond ESP32-S3 N16R8:** "ESP32S3 Dev Module", using the USB-C socket marked COM.
   - **XIAO ESP32C3:** "XIAO_ESP32C3".
3. Upload it. Open the serial monitor at 115200 baud. With nothing connected, it should say `PROBE NOT FOUND`, and soon `FAN NOT TURNING` too.

**On the Hosyond, check the 5V pin now.** On many ESP32-S3 boards of this kind, the 5V pin is only an input and gives little or no power from USB. With the board plugged in, measure between 5V and GND.

- **About 5 V:** carry on.
- **Well below 5 V:** unplug the board, join the two small pads marked IN-OUT with solder, and measure again. From then on, power the board only by USB, and never feed 5 V into the 5V pin.

## 3. Wire it

![Wiring diagram](drawings/sheet-10.svg)

| From | Signal | Hosyond ESP32-S3 N16R8 | XIAO ESP32C3 |
|---|---|---|---|
| Fan pin 1, black | Ground | GND | GND |
| Fan pin 2, yellow | Power | 5V | 5V |
| Fan pin 3, green | Speed | 6 | D3 |
| Fan pin 4, blue | PWM, through the 1 kΩ resistor (B5) | 4 | D1 |
| Probe red | Power | 3V3 | 3V3 |
| Probe black, or blue | Ground | GND | GND |
| Probe white, or yellow | Data | 5 | D2 |
| 4.7 kΩ resistor (B4) | Between data and 3V3 | 5 and 3V3 | D2 and 3V3 |

Unplug USB before you change any wire. Go by the fan's pin order if its wires are all one color. Probe colors vary, so follow the seller's listing if yours differs. If the probe has a fourth, bare wire, that's its shield: connect it to GND or insulate it.

Put heat-shrink or tape over every joint and both resistors.

### Shortening the probe's cable

You don't have to. The cord post in the box holds about 1 m in one layer. If you'd rather cut it:

1. Cut the free end, never the steel tip's end.
2. Leave about 500 mm (20 in). That's an estimate, enough for a wide bend, one turn round the post and 150 mm out through the bottom of the box. Cut long, then trim.
3. Strip and tin the three wires, then solder or crimp on your connectors.
4. Check with a multimeter that no two wires touch, then run the bench test below.

### Bench test

1. At room temperature, the fan is still and the serial monitor shows a sensible temperature.
2. Hold the steel tip in warm water, hotter than 45 °C (113 °F). The fan starts, then reaches full speed.
3. Let the tip cool below 35 °C (95 °F). The fan stops.
4. Unplug the probe. The fan runs at full speed.

Don't go on until all four work. Then unplug the wires from the board, because they go back on in step 6.

## 4. Build the riser

1. Stand R2, R3 and R6 on a flat table. They have the tongues.
2. Lower R1, R4 and R5 over them. Press down over each seam until its arm clicks.
3. Glue a peg into each corner hole underneath, with 3 mm standing out.
4. Run foam tape round the ledge at the top, inside the low fence.

To take it apart, pull an arm's free end inward with a fingernail or small screwdriver while you lift that piece. [Sheet 4](drawings/sheet-04.svg) shows how the catch works.

## 5. Build the fan box

1. **Nuts:** push one M3 nut into the slot in the cartridge's open end, and the other into the slot in the block at the top of the back. Stop when you can see through the screw hole. A dab of glue at the mouth of each slot keeps a loose nut from falling out. Keep the glue off the threads. If you might add a hose adapter later, slide four more nuts into the small blocks beside the fan now. Otherwise leave those empty.
2. **Probe:** push the steel tip through the split collar until it sticks out of the front. Tighten a cable tie round the collar. Bring the cord back and up in a wide bend, and wind the spare round the post. Leave about 150 mm (6 in) free to reach out through the opening in the bottom.
3. **Handle:** spread its legs a little and snap its pins into the two lugs on the cartridge lid. It should swing freely and lie flat.
4. **Carbon:** rinse the dust off the pellets and dry them fully. Fill the nine cells of the cartridge, tapping it so they settle level with the top. Brush any pellets out of the grooves. Slide the lid in from the open end until it's flush, and fit one M3 x 10 screw. Tighten it gently, because it only stops the lid sliding back.
5. **Seal:** run foam tape round the ledge inside the housing. Press the cartridge onto it, lid toward you, with the handle hanging down.
6. **Fan:** screw it to the back's inner side, with the arrow on its frame pointing out through the guard. Lead its cable through the notch into the narrow bay, with about 150 mm free to reach out of the bottom.
7. **Back:** check that the handle lies flat. Tilt the back's top away from the box by about 15 degrees and drop its two hooks into the slots in the box's bottom. Tilt the top in and press until it's flush. The foam pushes back a little. Fit the other M3 x 10 screw down through the top of the box, and tighten it gently. Check that no wire is trapped.

If the lid is tight in its grooves, raise "Slack in the slide" in `cad/cartridge_lid.part.txt`. It's 0.6 mm now. [Sheet 11](drawings/sheet-11.svg) shows both closures in section.

## 6. Fit the board

1. Put the board's USB socket into the opening in the tray's lid first. Then press the other end down until both catches click. The pins go through the two long slots.
2. Reach the fan's and probe's wires out through the bottom of the box and plug them onto the board.
3. Push the tray up until both ends click and its lid is flush.

To take the tray out, unplug USB first. Push a small screwdriver into the slot at one end of the lid and ease that end out, then do the other.

## 7. Mount it

1. Lower the riser straight down onto the printer, long floor at the rear, so the pegs drop into the corner holes. Check that the cables at the rear stand clear.
2. Hold the box level, set its two slots over the tops of the rails, and let it down. It should drop by its own weight and click at the bottom. The probe drops into the notch beside the rails.
3. Set the SAMLA upside down on the foam tape.
4. With the printer off, gently move the toolheads by hand to every corner. Nothing should pinch or touch.
5. Plug the USB cable into the bottom of the box, then into the printer or a USB supply.

To take the box off, lift the SAMLA away first. Then pull the arm inside the riser inward and lift the box. Always lift the whole assembly by the riser's sides, not by the box.

## Optional: add a 4 inch hose

The parts are under [hose adapter](BOM.md#optional-4-inch-hose-adapter) in the parts list.

1. Take the box off the riser and open the back. Slide an M3 nut into each of the four small blocks beside the fan, then close the back again.
2. Stick a thin strip of foam tape round the adapter's opening if you want a better seal. Hold the adapter against the outside of the back and fit four M3 x 10 screws gently. The fan's own screws stay where they are.
3. Push the hose over the ridge and clamp it below the ridge.
4. Hold the hose up with a strap or hook, so that its weight doesn't hang on the box.

The adapter stands about 61 mm (2 3/8 in) out from the back, so leave room for it and for the hose to bend.

If the hose is loose or tight, change "Outside of the spout" in `cad/hose_adapter.part.txt`.
