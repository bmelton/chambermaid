# Drawings

All sizes are in millimeters. The blue dimensions are measured on the files in `print/`, not typed in. For the notes and tables, check by hand after a change.

[All sheets as one PDF](chambermaid-v1-drawings.pdf), A4 landscape.

| Sheet | Shows | You need it to |
|---|---|---|
| [1](sheet-01.svg) | Exploded view with item numbers | Find a part |
| [2](sheet-02.svg) | **Riser interface**: pad, rails, port, catch, probe notch | Fit another printer |
| [3](sheet-03.svg) | Snapmaker U1 riser | Check it against your printer and SAMLA |
| [4](sheet-04.svg) | Riser seams | Split a riser into pieces, or tune the fit |
| [5](sheet-05.svg) | Housing | Design a different cartridge or fan mount |
| [6](sheet-06.svg) | **Housing fits**: slots, catch, **controller opening**, probe collar, cord post | Make a tray, or another box for the same riser |
| [7](sheet-07.svg) | Controller tray and board sizes | Add a board |
| [8](sheet-08.svg) | Back and fan guard | Use another fan |
| [9](sheet-09.svg) | Carbon cartridge, lid and handle | Make another filter |
| [10](sheet-10.svg) | Wiring and pins | Wire it, or add a board |
| [11](sheet-11.svg) | **Closures**: hooks, trapped nuts and handle pins | Design a different back or cartridge lid |
| [12](sheet-12.svg) | **Add-on mount** and the 4 inch hose adapter | Make something that bolts to the back |

## Redrawing them

After a part in `print/` changes:

```
cd docs/drawings
pip install -r requirements.txt
python make_drawings.py
```

If a feature has moved, the script stops and names the sheet and the point it couldn't find. Update that dimension in `make_drawings.py`, then look over the sheets by eye.
