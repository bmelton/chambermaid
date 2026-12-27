# Chambermaid

A USB-powered fan box that draws hot air out of a 3D printer's chamber through activated carbon, to help prevent heat creep when printing PLA. A small ESP32 board reads a temperature probe, runs the fan when the chamber gets too hot, and stops it at normal temperature.

It's made so that you can swap things. Only the riser changes from printer to printer, and only one small tray changes from board to board.

![Exploded view of the riser and the fan box](docs/drawings/sheet-01.svg)

> **Status: version 1 prototype.** The riser and an earlier fan box have been printed for a Snapmaker U1. The current fan box, which closes in a new way, and its controller trays have only been checked in simulation. The program compiles and its fan logic passes tests on a computer, but it hasn't yet run on real hardware. Have someone qualified check the design before you use it.

## Build one

1. [Parts and print settings](docs/BOM.md)
2. [Snapmaker U1 riser: sizes to check and which pieces to print](docs/printers/snapmaker-u1.md)
3. [Assembly and wiring](docs/assembly.md)
4. [Using it](docs/use.md)

The [drawings](docs/drawings/README.md) give every critical size, as separate sheets or [one PDF](docs/drawings/chambermaid-v1-drawings.pdf).

## Change it

[CONTRIBUTING.md](CONTRIBUTING.md) explains how to add a controller board, a printer or a mod, and which sizes must stay as they are so that everyone's parts fit together.

## What's here

| Folder | Contents |
|---|---|
| `print/` | STL and 3MF files, ready to print |
| `step/` | The same parts as STEP files, to edit in FreeCAD, Fusion, Onshape and others |
| `cad/` | The design's source, in the Partdown text format |
| `firmware/chambermaid/` | The Arduino program |
| `firmware/test/` | Tests of the fan logic that run on a computer |
| `joint-test/`, `box-test/` | Small test pieces to print first |
| `docs/` | Parts list, guides and drawings |

## License

MIT. See [LICENSE](LICENSE).

The U1 riser's sizes were measured from "Snapmaker U1 Top Cover Modding for IKEA SAMLA 45L" by Beaver Works, shared by Gur Telem (CC BY-NC-SA). Only its dimensions were used, and none of its files or shapes are included here.
