# Snapmaker U1

The riser sits on the printer's open top. It carries the fan box on one side, and an IKEA SAMLA 45 L box, upside down, as the top hat. [Sheet 3](../drawings/sheet-03.svg) has the full drawing.

**Status:** the riser has been printed. It hasn't yet been run with the fan box.

## Check these first

The sizes come from published covers and a tape measure, so check them on your own printer.

| What | Size used |
|---|---|
| Middle of one corner hole to the next, left to right | 369.2 mm (14 1/2 in) |
| Middle of one corner hole to the next, front to back | 454.8 mm (17 7/8 in) |
| Corner pegs | 15 mm across |
| Room for the SAMLA's rim | 388 x 559 mm (15 1/4 x 22 in) |

Print the four pegs and stand them in the printer's corner holes. Lift out any rubber caps first. Measure from middle to middle, and check that each peg drops in with a little play. Then measure your SAMLA's rim. If a size is off, change that number in `cad/riser.part.txt` and export the riser again. [CONTRIBUTING.md](../../CONTRIBUTING.md#ways-to-edit-the-parts) says how the source works.

Also check these:

- The riser runs about 62 mm (2 1/2 in) past the printer's rear. The filament tubes behind the printer need to clear it.
- The printer's four cable holders at the rear stay inside the riser, so nothing should need unplugging.
- Leave at least 80 mm behind the fan guard.

## Which pieces to print

Every riser uses the four pieces and the peg in `print/riser/common`, plus two rear pieces.

| Fan box at | Rear pieces from |
|---|---|
| Rear | `print/riser/rear-vent` |
| Left, as you face the printer | `print/riser/left-vent` |
| Right, as you face the printer | `print/riser/right-vent` |

To move the box later, print the other rear pieces. The front and middle ones stay.

- The rear right piece for the rear vent is 266 mm long, so it only just fits a 270 mm bed. Turn the brim off or keep it small.
- On the sides, the box sits above the printer's top edge. From Snapmaker's drawing, a 200 mm spool on the upper holder should pass about 30 mm below it. That's an estimate, so check it, and check that no filament tube is in the way.
