# Adding to Chambermaid

New controller boards, printers and mods are welcome. Parts stay interchangeable because a few sizes never change, so start with those.

## Sizes that must not change

A part that keeps these fits everyone else's parts. Changing one means a new major version.

| Joint | Between | Drawing |
|---|---|---|
| Riser interface: pad, two rails, port, catch and probe notch | Any riser and any box | [Sheet 2](docs/drawings/sheet-02.svg) |
| Controller opening: 28 x 44 mm with a 32.2 x 51.6 x 3 mm recess | Any tray and the housing | [Sheet 6, D and E](docs/drawings/sheet-06.svg) |
| Back closure: two hook slots in the bottom and one screw hole in the top wall | Any back and the housing | [Sheet 11, A, B, E and F](docs/drawings/sheet-11.svg) |
| Add-on mount: four M3 screws, 136 mm across and 80 mm up, centered on the fan | Any back and any add-on | [Sheet 12, A, B and C](docs/drawings/sheet-12.svg) |

The slack in a joint belongs to one side only. The housing carries it for the rails, and the pieces with slots carry it for the riser's seams. Don't add more on the other side.

## Ways to edit the parts

- **Any CAD program:** open the STEP files in `step/`. They're exact solids, but they have no sliders or history.
- **The source:** the files in `cad/` are Partdown, a text format with named sizes, used by the 3D Builds type of artifact in Claude. Each `param` line is a size meant to be changed.

If you change a part, update its STL and 3MF in `print/`, its STEP in `step/`, and its source in `cad/` if you can. If you can't, say so in the pull request.

## Add a controller board

The board needs an ESP32 with 3.3 V pins, a 5V pin that USB feeds, and three free pins. Its circuit board can be up to 72 x 30 mm.

1. **Measure it** with calipers: length and width of the circuit board, distance between the pin rows, and where the USB socket sits.
2. **Make the tray.** In `cad/controller_tray.part.txt`, choose board 7 and set "Own board" length, width and pin rows. Or edit the closest tray in `step/controller-tray/`. Keep the lid and its two legs as they are. [Sheet 7](docs/drawings/sheet-07.svg) has the sizes.
3. **Choose three pins** for fan PWM, probe data and fan speed. Avoid pins used at start-up, for USB, or for flash and PSRAM.
4. **Add the pins** to the board list at the top of `firmware/chambermaid/chambermaid.ino`.
5. **Test it** with the [bench test](docs/assembly.md#bench-test).
6. **Add rows** to the tables in [BOM.md](docs/BOM.md#controller-boards) and [assembly.md](docs/assembly.md#3-wire-it). Say whether the size was measured, published or guessed.

## Add a printer

Only the riser changes.

1. **Measure the printer's top:** outer width and depth, corner radius, the width of the rim the riser can rest on, and the size and spacing of any holes for pegs. Note anything that stands up near the edge, such as cables or tubes.
2. **Choose the top hat**, and measure its rim.
3. **Make the riser.** In `cad/riser.part.txt`, the `param` lines at the top hold every size that depends on the printer. In another CAD program, start from a U1 rear piece in `step/riser/` and keep its mounting face.
4. **Check the space** for the fan box against sheet 2, and leave 80 mm behind it.
5. **Check every piece against the bed** of the printer that will make it. Use the seam on [sheet 4](docs/drawings/sheet-04.svg) to split it.
6. **Put the files** in `print/riser-<printer>/` and `step/riser-<printer>/`. The U1's stay in `riser/`.
7. **Write a page** in `docs/printers/`, following [the U1's](docs/printers/snapmaker-u1.md): sizes to check first, which pieces to print, and what has been tested.

## Add a mod

Put anything else, such as another fan size, a display or a different filter, in `mods/<name>/`. If it goes on the outside of the back, use the add-on mount on [sheet 12](docs/drawings/sheet-12.svg). An add-on for it needs:

- four 3.6 mm holes, with 4 mm of material under each M3 x 10 screw head
- hollows 11 mm across and 3.4 mm deep over the fan's four screw heads, which are 105 mm apart both ways
- an opening at least 114 mm across where it meets the back

`step/add-ons/hose_adapter_4in.step` is a good one to start from. Include:

- a README with what it does, the parts it replaces by item number, and the parts it adds
- STL and STEP files
- photos, if it's been built

To change the program for everyone, send it as a pull request to `firmware/`. Keep fan decisions in `fan_control.h`, which has no Arduino code, and add tests for them in `firmware/test/`:

```
cd firmware/test
g++ -std=c++17 test_fan_control.cpp -o t && ./t
```

Two rules for the program: a failed probe must run the fan at full speed, and the default settings must work without Wi-Fi.

## Before you send a pull request

- [ ] The parts keep the sizes in the first table, or the pull request says which one changes and why.
- [ ] You've said what was printed, what was run on a real printer, and what was only modeled.
- [ ] The drawings are [redrawn](docs/drawings/README.md#redrawing-them) if a part in `print/` changed.
- [ ] The parts list and guides match.
- [ ] Everything is your own work, or its license lets us share it under MIT. Many printer models are non-commercial (CC BY-NC). You can measure those, but don't copy their shapes.
