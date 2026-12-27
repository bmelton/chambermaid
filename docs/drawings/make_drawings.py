"""Draws every sheet in this folder from the STL files in ../../print.

    pip install -r requirements.txt
    python make_drawings.py          # all sheets, and the PDF
    python make_drawings.py 5 7      # only these sheets

The blue dimensions are measured. The numbers in the notes and tables are typed, so check those by hand.
It stops with an error if a dimension no longer matches the part. When that happens after
a design change, move the two points of that dimension to where the feature is now.
"""

import io
import sys
from multiprocessing import Pool
from pathlib import Path

import numpy as np
import shapely
import trimesh

from draw import DIM, INK, THIN, Exact, Sheet, iso, load

HERE = Path(__file__).parent
PRINT = HERE.parent.parent / "print"

# How each print file sits in the design's own axes: x right, y to the rear, z up.
FLAT = [[1, 0, 0], [0, 1, 0], [0, 0, 1]]
QUARTER = [[0, 1, 0], [-1, 0, 0], [0, 0, 1]]
PLACES = {
    "housing": ("box/housing", [[1, 0, 0], [0, 0, 1], [0, -1, 0]], [-2.5, 0, 79]),
    "back": ("box/back", FLAT, [21.5, 79, 0]),
    "cartridge": ("box/cartridge", FLAT, [0, 0, 0]),
    "cartridge_lid": ("box/cartridge_lid", FLAT, [0.95, 0, 0]),
    "cartridge_handle": ("box/cartridge_handle", FLAT, [0, 28.65, -1.5]),
    "hose_adapter": ("add-ons/hose_adapter_4in", FLAT, [0, 0, 0]),
    "peg": ("riser/common/peg_print_4", FLAT, [0, 0, 0]),
    "front_left": ("riser/common/front_left", QUARTER, [-103.25, -140.75, 0]),
    "front_right": ("riser/common/front_right", QUARTER, [93.25, -130.75, 0]),
    "middle_left": ("riser/common/middle_left", QUARTER, [-191.75, 23, 0]),
    "middle_right": ("riser/common/middle_right", QUARTER, [191.75, 23, 0]),
    "rear_left": ("riser/rear-vent/rear_left", QUARTER, [-103.25, 194.75, 0]),
    "rear_right": ("riser/rear-vent/rear_right", QUARTER, [93.25, 188.85, 0]),
}
RISER = ["front_left", "front_right", "middle_left", "middle_right", "rear_left", "rear_right"]
UNIT_X, PAD_Y = 84, 316.5  # the fan box's zero line, and the riser's mounting face


def part(name):
    file, turn, move = PLACES[name]
    return load(PRINT / f"{file}.stl", turn, move)


def tray(name):
    """A controller tray the way it prints: lid down, board standing up."""
    return load(PRINT / f"controller-tray/{name}.stl", FLAT, [0, 0, 0])


def fan():
    ring = shapely.box(-60, -60, 60, 60).difference(shapely.Point(0, 0).buffer(57, 32))
    for x in (-52.5, 52.5):
        for y in (-52.5, 52.5):
            ring = ring.difference(shapely.Point(x, y).buffer(2.2, 8))
    hub = shapely.Point(0, 0).buffer(21, 24)
    arms = shapely.union_all([shapely.LineString([(0, 0), (58 * np.cos(a), 58 * np.sin(a))]).buffer(2) for a in np.arange(4) * np.pi / 2 + 0.4])
    body = trimesh.creation.extrude_polygon(ring, 25)
    middle = trimesh.creation.extrude_polygon(hub.union(arms).intersection(shapely.Point(0, 0).buffer(56.9, 32)), 5)
    return trimesh.util.concatenate([body, middle])


def moved(m, x=0, y=0, z=0):
    m = m.copy()
    m.apply_translation([x, y, z])
    return m


def facing_rear(m, x, y, z):
    """Stands a flat part up in the box: its z points to the rear."""
    m = m.copy()
    m.vertices = m.vertices @ np.array([[1, 0, 0], [0, 0, 1], [0, -1, 0]]).T + np.array([x, y, z])
    return m


FAN_X = -24  # the center line of the fan and cartridge, from the zero line


def closed_back():
    """The back in its place on the housing."""
    m = part("back")
    m.vertices = m.vertices @ np.array([[1, 0, 0], [0, 0, -1], [0, 1, 0]]).T + np.array([FAN_X, 80, 0])
    return m


def screw():
    """M3 x 10 button head, head up, with the underside of its head at zero."""
    return trimesh.boolean.union([trimesh.creation.cylinder(1.5, segment=[(0, 0, -10), (0, 0, 0.5)], sections=32), trimesh.creation.cylinder(2.85, segment=[(0, 0, 0), (0, 0, 1.7)], sections=32)])


def nut():
    """M3 hex nut, top at zero."""
    ring = shapely.Polygon([(5.5 / 3**0.5 * np.cos(a), 5.5 / 3**0.5 * np.sin(a)) for a in np.arange(6) * np.pi / 3]).difference(shapely.Point(0, 0).buffer(1.5, 8))
    return moved(trimesh.creation.extrude_polygon(ring, 2.4), z=-2.4)


def mid(view, a, b):
    """Halfway between two real corners."""
    return Exact((view.snap(a) + view.snap(b)) / 2)


def sheet1():
    s = Sheet(1, "parts", "Exploded views, seen from the rear right. Item numbers match docs/BOM.md.")
    side = iso(145, 28)
    apart = dict(front_left=(-45, -60, 70), front_right=(45, -60, 0), middle_left=(-120, -20, 0), middle_right=(75, 0, 70), rear_left=(-60, 110, 70), rear_right=(45, 60, 0))
    v = s.view([moved(part(n), *d) for n, d in apart.items()], side, 78, 88, 0.17, center=(0, 40), res=0.7)

    def spot(view, *xyz):
        return view.at((np.dot(view.right, xyz), np.dot(view.up, xyz)))

    s.text(78, 16, "Riser: six pieces and four pegs", 3.4, anchor="middle", bold=True)
    for n, xyz, to in [
        ("R1", (-160, -311, 110), (-9, -14)), ("R2", (160, -311, 35), (-14, 4)), ("R3", (-326, 0, 35), (10, -14)),
        ("R4", (281, 20, 105), (-14, 12)), ("R5", (-165, 423, 105), (10, 13)), ("R6", (215, 373, 20), (4, 15)),
    ]:
        x, y = spot(v, *xyz)
        s.balloon(x + to[0], y + to[1], n, (x, y))
    s.view(part("peg"), side, 26, 158, 0.9, res=0.12)
    s.balloon(38, 151, "R7", (31, 156))
    s.text(26, 171, "Peg, 4 needed", 2.6, anchor="middle")

    b = moved(closed_back(), y=240)
    t = tray("hosyond-esp32-s3-n16r8")
    t.vertices = t.vertices @ np.array([[0, -1, 0], [1, 0, 0], [0, 0, 1]]).T + np.array([74, 40, -115])
    w = s.view([
        part("housing"), facing_rear(part("cartridge"), -24, 120, 79), facing_rear(part("cartridge_lid"), -24, 165, 79),
        facing_rear(fan(), -24, 215, 79), b, t,
    ], side, 207, 86, 0.25, center=(0, 25), res=0.4)
    s.text(230, 16, "Fan box", 3.4, anchor="middle", bold=True)
    for n, xyz, to in [
        ("P1", (98, 40, 120), (-9, -14)), ("P5", (90, 40, -90), (-11, 4)), ("P3", (51, 130, 90), (3, 41)),
        ("P4", (51, 166, 90), (6, 41)), ("B1", (36, 228, 60), (10, 36)), ("P2", (0, 320, 4), (5, 14)),
    ]:
        x, y = spot(w, *xyz)
        s.balloon(x + to[0], y + to[1], n, (x, y))
    s.view(facing_rear(part("cartridge_handle"), 0, 0, 0), side, 254, 153, 0.4, center=(0, -30), res=0.2)
    s.balloon(275, 151, "P6", (265, 150))
    s.text(254, 175, "Handle, snaps into P4", 2.6, anchor="middle")
    s.table(92, 155, [13, 48, 15, 58], [
        ("Item", "Part", "Item", "Part"),
        ("P1", "Housing", "R1, R2", "Front left, front right"),
        ("P2", "Back with fan guard", "R3, R4", "Middle left, middle right"),
        ("P3, P4", "Carbon cartridge and its lid", "R5, R6", "Rear left, rear right"),
        ("P5", "Controller tray, one for each board type", "R7", "Peg"),
        ("P6", "Cartridge handle", "R1 to R7", "The only parts that change per printer"),
        ("B1", "120 x 120 x 25 mm fan", "", ""),
    ])
    return s


def sheet2():
    s = Sheet(2, "riser interface", "The joint that every riser must match. Shown on the Snapmaker U1's rear vent. It's the same for every printer and side.")
    r = part("rear_right")
    v = s.view(r, "back", 98, 102, 0.95, center=(-UNIT_X, 0), window=(-UNIT_X - 79, -1, -UNIT_X + 79, 79))
    pad = v.snap((-UNIT_X - 75, 1), 0), v.snap((-UNIT_X + 75, 1), 0)
    zero = Exact(((pad[0][0] + pad[1][0]) / 2, 0))
    X = lambda x: zero.p[0] - x  # x along the wall, as in the housing's own drawing
    s.text(98, 14, "A. Mounting face, seen from outside the printer", 3, anchor="middle", bold=True)
    v.axis_line((X(0), 74), (X(0), -38))
    s.text(v.at((X(0), 0))[0], 141.5, "zero line", 2.5, THIN, "middle")

    def rail(x):
        return Exact(((v.snap((X(x - 4), 25), 0)[0] + v.snap((X(x + 4), 25), 0)[0]) / 2, 0))

    a, b = rail(-65), rail(48.5)
    c, _ = v.circle((X(62), 30), 9)
    v.dim_h((X(-11), 1), zero, 6, shift=8)
    v.dim_h(zero, a, 14, "# rail center")
    v.dim_h(b, zero, 14, "# rail center")
    v.dim_h(Exact((c[0], 0)), zero, 21, "# probe center")
    v.dim_h((X(75), 1), (X(-75), 1), 30, "# pad")
    v.dim_v(Exact((X(75), c[1])), Exact((X(75), 0)), -8)
    v.dim_v((X(75), 70), (X(75), 0), -14, "# pad")
    v.dim_v((X(-69), 52), (X(-69), 0), 14, "# rail")
    v.dim_v((X(-58), 48), (X(-58), 12), 29, "# port")
    v.dim_h((X(-58), 30), (X(41.7), 30), -47, "# port, in three windows")
    for p, q in ((-58, -27), (-23.5, 7.5), (10.7, 41.7)):
        v.dim_h((X(p), 30), (X(q), 30), -40)
    v.leader((X(66.5), 60), (-9, -23), "notch,\n9 wide")

    p = s.view(r, "top", 98, 172, 0.95, center=(UNIT_X, PAD_Y), cut=30, window=(UNIT_X - 79, 303, UNIT_X + 79, 323))
    s.text(98, 148, "B. Cut 30 mm above the riser's base, seen from above. The box is at the top.", 3, anchor="middle", bold=True)
    p.dim_v((UNIT_X + 41.7, PAD_Y), (UNIT_X + 41.7, 310.5), -8)

    d = s.view(r, "top", 222, 56, 5, center=(UNIT_X + 48.5, PAD_Y), cut=30, window=(UNIT_X + 40.5, 313, UNIT_X + 56.5, 323))
    s.text(222, 16, "C. Rail, 5 times size", 3, anchor="middle", bold=True)
    c = UNIT_X + 48.5
    d.dim_h((c - 4, PAD_Y + 5.2), (c + 4, PAD_Y + 5.2), -7)
    d.dim_h((c - 2.2, PAD_Y + 2), (c + 2.2, PAD_Y + 2), 31)
    d.dim_v((c + 4, PAD_Y + 5.2), (c + 4, PAD_Y), 32)
    d.dim_v((c + 4, PAD_Y + 5.2), (c + 4, PAD_Y + 3.8), 12)
    d.dim_v((c - 2.2, PAD_Y + 2), (c - 2.2, PAD_Y), -24)

    e = s.view(r, "right", 212, 138, 2.4, center=(PAD_Y, 0), cut=UNIT_X - 8, window=(296, -1, 319, 16))
    s.text(222, 90, "D. Catch, cut 8 mm from the zero line", 3, anchor="middle", bold=True)
    e.dim_v((PAD_Y + 2, 4.5), (PAD_Y, 0), 6)
    e.dim_v((PAD_Y + 2, 8.7), (PAD_Y, 0), 14)
    e.dim_v((PAD_Y - 0.3, 11), (PAD_Y, 0), 27)
    e.dim_h((PAD_Y, 14), (PAD_Y + 2, 8), -6)
    s.notes(178, 153, [
        "TO FIT ANOTHER PRINTER",
        "1. Copy this face exactly: the pad, rails, port, catch and notch.",
        "2. The rails' tops carry the box, so keep them 52 high and flat.",
        "3. The box reaches 103 to the port side of the zero line and 98 to",
        "    the probe side, and stands 158 tall. Keep that space clear.",
        "4. Leave at least 80 behind the box for the exhaust.",
        "5. The slack is all in the box (sheet 6), not in the riser.",
    ])
    return s


def sheet3():
    s = Sheet(3, "riser for the Snapmaker U1", "Rear vent version. Print the peg and check the spacing on your own printer first.")
    parts = [part(n) for n in RISER]
    v = s.view(parts, "bottom", 66, 104, 0.235, center=(0, -31), res=0.35)
    s.text(66, 14, "A. From below, front at the top", 3, anchor="middle", bold=True)
    pegs = [v.circle((x, -y), 15.8)[0] for x, y in ((-184.6, -226.5), (184.6, -226.5), (-184.6, 228.3), (184.6, 228.3))]
    for c in pegs:
        v.center_mark(c, 7.9)
    v.dim_h(Exact(pegs[0]), Exact(pegs[1]), -13, "# pegs")
    v.dim_h((-206.5, 30), (206.5, 30), -67, "# overall")
    v.dim_v(Exact(pegs[0]), Exact(pegs[2]), -9, "# pegs")
    v.dim_v((-60, 251.5), (-60, -313.5), 67.5, "# overall")
    v.leader(pegs[2], (22, -16), "4 holes, dia 15.8,\n5 deep")

    t = s.view(parts, "top", 172, 104, 0.235, center=(0, 31), res=0.35)
    s.text(172, 14, "B. From above, rear at the top", 3, anchor="middle", bold=True)
    t.dim_h((-194, 0), (194, 0), -20, "# recess for the box's rim")
    t.dim_v((-60, 310.5), (-60, -248.5), -5, "# recess")
    t.dim_h((-177, 40), (177, 40), 35, "# opening")

    w = s.view(part("middle_right"), "front", 256, 104, 1, center=(191, 0), cut=-10, window=(170, -1, 208, 78))
    s.text(258, 14, "C. Side wall, cut", 3, anchor="middle", bold=True)
    w.dim_v((206.5, 70), (206.5, 0), 10)
    w.dim_h((177, 70), (194, 70), -14, "# ledge")
    w.dim_h((195.5, 1), (206.5, 1), 6)
    s.notes(225, 122, [
        "CHECK ON YOUR PRINTER",
        "Peg centers, side to side:",
        "    369.2 mm (14 1/2 in)",
        "Peg centers, front to rear:",
        "    454.8 mm (17 7/8 in)",
        "Rim of the SAMLA 45 L box, at most:",
        "    388 x 559 mm (15 1/4 x 22 in)",
        "Fence round the rim: 3 wide, 6 high",
        "Pegs: 15 across, 8 tall. 5 sits in the",
        "    riser and 3 in the printer.",
        "The riser passes the printer's rear",
        "    by about 62 mm (2 1/2 in).",
        "Tallest point: 76",
    ])
    return s


def sheet4():
    s = Sheet(4, "riser seams", "All six seams share this joint. R1, R4 and R5 have the slots. R2, R3 and R6 have the tongues.")
    a, b = part("front_left"), part("front_right")
    k, y0 = 2.9, -251.5
    win = (-26, y0 - 1, 24, y0 + 12)
    v = s.view([a, b], "top", 95, 58, k, center=(0, y0 + 6), cut=30, window=win)
    s.text(90, 16, "A. Tongue in its slot, cut 30 mm up, seen from above", 3, anchor="middle", bold=True)
    s.text(38, 82, "piece with the slot", 2.6, THIN, "middle")
    s.text(135, 82, "piece with the tongue", 2.6, THIN, "middle")
    v.dim_v((-8, y0 + 7), (-8, y0 + 2.4), -14, "# head")
    v.dim_h((-8, y0 + 3), (-3.6, y0 + 3), 24, "#")
    v.dim_h((-8.25, y0 + 7.25), (-0.25, y0 + 10.9), -23, "# slot depth")
    u = s.view([a, b], "top", 95, 132, k, center=(0, y0 + 6), cut=7, window=win)
    s.text(90, 98, "B. The arm and its catch, cut 7 mm up", 3, anchor="middle", bold=True)
    u.dim_v((-20, y0 + 10.8), (-20, y0 + 9.2), -10, "# arm")
    u.dim_h((-14, y0 + 7), (-10, y0 + 7), 34, "# catch")
    u.dim_h((-20, y0 + 10.8), (14, y0 + 10.8), -10, "# arm, from root to tip")
    c = s.view([a, b], "right", 230, 88, 3.4, center=(y0 + 8, 9), cut=-12, window=(y0 - 1, -1, y0 + 14, 20))
    s.text(230, 34, "C. Cut through the catch", 3, anchor="middle", bold=True)
    c.dim_v((y0 + 7, 4.5), (y0 + 9.2, 0), -34)
    c.dim_v((y0 + 10.8, 14), (y0 + 10.8, 0), 14)
    s.notes(178, 143, [
        "FIT",
        "Slack is 0.25 mm on each side of the tongue, all of it in the slot.",
        "Print joint-test first. One dot is 0.15 mm, two are 0.20, three are 0.25.",
        "The riser files match three dots.",
        "TO TAKE IT APART",
        "Pull the arm's free end inward with a fingernail or a small",
        "screwdriver while you lift the piece that has the slots.",
    ])
    return s


def sheet5():
    s = Sheet(5, "housing (P1)", "Prints on its front face, open side up, without supports.")
    m = part("housing")
    k = 0.52
    v = s.view(m, "front", 78, 101, k, center=(-2.5, 0))
    s.text(78, 12, "A. Front, the side that meets the riser", 3, anchor="middle", bold=True)
    left, right, top = v.snap((-103, 10), 0)[0], v.snap((98, 10), 0)[0], v.snap((-80, 158), 1)[1]
    zero = Exact((0, 0))
    v.axis_line((0, 154), (0, -37))
    s.text(v.at((0, 0))[0], 123, "zero line", 2.5, THIN, "middle")
    v.dim_h(Exact((left, 0)), zero, 15)
    v.dim_h(zero, Exact((right, 0)), 15)
    c = v.hole((62, 30), 6.3, (3, -30), "probe,\ndia #")
    v.dim_h(zero, Exact((c.p[0], 0)), 8)
    v.dim_v(Exact((right, c.p[1])), Exact((right, 0)), 8)
    v.dim_v(Exact((left, top)), Exact((left, 0)), -8)
    v.dim_h((-58, 45), (42, 45), -12, "# port")

    r = s.view(m, "back", 220, 101, k, center=(2.5, 0))
    s.text(220, 12, "B. Rear, with the back off", 3, anchor="middle", bold=True)
    cx = 24
    bay = r.snap((cx + 76, 21), 0)[0], r.snap((cx - 76, 21), 0)[0]
    center = sum(bay) / 2
    r.axis_line((center, 150), (center, -15))
    r.axis_line((0, 40), (0, -15))
    r.dim_h(Exact((center, 0)), Exact((0, 0)), 7)
    s.text(r.at((center, 0))[0] - 2, 112, "fan center line", 2.5, THIN, "end")
    s.text(r.at((0, 0))[0] + 14, 112, "zero line", 2.5, THIN)
    x, y = r.at(r.circle((cx - 99, 130), 30)[0])
    s.text(x, y, "cord", 2.6, THIN, "middle")
    s.text(x, y + 3.2, "post", 2.6, THIN, "middle")
    r.dim_h((cx + 76, 21), (cx - 76, 21), -28, "# fan bay")
    r.dim_h((cx - 79, 95), (cx - 119, 95), 0)

    p = s.view(m, "top", 78, 179, k, center=(-2.5, 0), cut=79)
    s.text(78, 129, "C. Cut at mid height, seen from above", 3, anchor="middle", bold=True)
    p.dim_v((-101, 77), (-101, 0), -8)
    p.dim_v((-100, 23), (-97, 0), 26)
    p.dim_h((55, 76), (95, 76), -5)
    for x in (-81.4,):
        p.leader(p.snap((x + 20, 63.6), 1), (6, 14), "slots for the back's\nhooks (sheet 11)")
    s.notes(160, 136, [
        "WHAT GOES WHERE",
        "The cartridge sits on a ledge 23 mm back from the front, on 3 mm foam tape.",
        "The fan hangs on the back and fills the last 25 mm.",
        "The 40 mm bay holds the controller and the probe's cord, away from the hot air.",
        "The back hooks into two slots in the bottom. One screw goes down through",
        "    the top wall, on the fan center line. Sheet 11 has those sizes.",
        "The zero line is the one on sheet 2, so the box isn't centered on it.",
    ])
    return s


def sheet6():
    s = Sheet(6, "housing details (P1)", "The fits: riser slots, catch, probe collar, controller opening and cord post.")
    m = part("housing")
    for cut, name, at, head, neck in ((51, "A. Slot, near its closed top", 50, 4.41, 2.61), (1, "B. Slot, near its mouth", 140, 4.98, 3.18)):
        x0 = -65
        v = s.view(m, "top", at, 48, 4, center=(x0, 4), cut=cut, window=(x0 - 8.5, -1, x0 + 8.5, 9.5))
        s.text(at, 14, name, 3, anchor="middle", bold=True)
        v.dim_h((x0 - head, 6.1), (x0 + head, 6.1), -14)
        v.dim_h((x0 - neck, 0.6), (x0 + neck, 0.6), 9)
        v.dim_v((x0 + head, 6.1), (x0 + 6, 0), 22)
    s.text(95, 82, "The rail is 8 across its head and 4.4 across its neck (sheet 2), so the slack is 0.4 a side at the top and 1.0 at the mouth.", 2.6, anchor="middle")

    c = s.view(m, "right", 216, 68, 3, center=(0, 0), cut=-7, window=(-0.5, -0.5, 18, 14.5))
    s.text(238, 14, "C. Pocket for the riser's catch, cut", 3, anchor="middle", bold=True)
    c.dim_v((2.6, 11.6), (3, 0), -18)
    c.dim_v((1.2, 3.9), (3, 0), -7)
    c.dim_h((0, 11.6), (2.6, 11.6), -14)

    b = s.view(m, "bottom", 48, 133, 1, center=(74, -40), window=(50, -78, 99, 1))
    s.text(48, 90, "D. Controller opening, from below", 3, anchor="middle", bold=True)
    b.dim_h((57.9, -61), (90.1, -61), 23, "# recess")
    b.dim_v((61, -14.2), (61, -65.8), -21, "# recess")
    b.dim_h((90.1, -20), Exact((m.bounds[1][0], -20)), 64)
    b.dim_v((88, 0), (88, -14.2), 16)

    g = s.view(m, "right", 124, 150, 1, center=(40, 0), cut=74, window=(8, -0.5, 72, 24))
    s.text(124, 104, "E. The same opening, cut", 3, anchor="middle", bold=True)
    g.dim_h((18, 18), (62, 18), -9)
    g.dim_h((16.2, 8), (63.8, 8), 16)
    g.dim_v((14.2, 3), (12, 0), -10)
    g.dim_v((66, 19), (66, 0), 14)

    q = s.view(m, "back", 185, 133, 1.7, center=(-62, 30), window=(-72, 19, -52, 41))
    s.text(185, 104, "F. Probe collar", 3, anchor="middle", bold=True)
    q.hole((-62, 30), 11, (-2, -21), "dia #")
    q.hole((-62, 30), 6.3, (-3, 24), "bore, dia #")

    t = s.view(m, "right", 210, 178, 0.9, center=(0, 104), cut=75, window=(-0.5, 104, 78, 159))
    s.text(246, 122, "G. Cord post, cut", 3, anchor="middle", bold=True)
    t.dim_v((20, 143), (20, 117), 0, "dia #")
    t.dim_h((3, 118), (53.4, 115), 6)
    return s


TRAYS = [
    ("hosyond-esp32-s3-n16r8", "Hosyond ESP32-S3 N16R8, default", "58 x 28", "25.4", "Listings, not measured"),
    ("xiao", "Seeed XIAO", "21.1 x 17.8", "15.24", "Published"),
    ("supermini", "ESP32-C3 or S3 SuperMini", "23.6 x 18", "15.24", "Published, varies"),
    ("esp32-devkitc-v4", "Espressif DevKitC V4", "48.3 x 27.9", "25.4", "Published"),
    ("esp32-devkit-v1-30pin", "DevKit V1, 30 pins", "51.6 x 28.3", "25.4", "Published, varies"),
    ("esp32-s3-devkitc-1", "Espressif S3-DevKitC-1", "62.9 x 25.4", "22.86", "Published"),
    ("esp32-c6-devkitc-1", "Espressif C6-DevKitC-1", "51.8 x 25.4", "22.86", "Published"),
    ("perfboard-30x70", "XIAO on perfboard", "70 x 30", "12", "Published"),
]


def sheet7():
    s = Sheet(7, "controller tray (P5)", "Shown for the Hosyond board, the way it prints: lid on the bed. In use the lid faces down, flush with the box's bottom.")
    m = tray(TRAYS[0][0])
    # The board faces +Y here, and its length runs up from the lid.
    v = s.view(m, "back", 50, 96, 1.05)
    s.text(50, 14, "A. The side that holds the board", 3, anchor="middle", bold=True)
    top = m.bounds[1][2]
    v.dim_h((-25.5, 1), (25.5, 1), 8, "# lid")
    v.dim_v(Exact((-25.5, top)), Exact((-25.5, 0)), -8)
    v.dim_h((-14.25, top - 1), (14.25, top - 1), -6, "# between walls")
    c = s.view(m, "right", 118, 96, 1.05, cut=0)
    s.text(118, 14, "B. Cut through the middle", 3, anchor="middle", bold=True)
    c.dim_h((-15.8, 1), (15.8, 1), 8, "# lid")
    c.dim_v((4.8, 61.6), (3.4, 3), 20, "# board space")
    b = s.view(m, "bottom", 196, 42, 1.05)
    s.text(196, 14, "C. Lid, from outside", 3, anchor="middle", bold=True)
    b.dim_h((-13.5, -8), (13.5, -8), -27, "# USB opening")
    h = s.view(m, "top", 196, 87, 1.05, cut=37)
    s.text(196, 68, "D. Cut across the board's catches", 3, anchor="middle", bold=True)
    s.table(148, 109, [44, 24, 19, 34], [("Board (tray file name in BOM.md)", "Board size", "Pin rows", "Where the size is from"), *[(n, a, r, f) for _, n, a, r, f in TRAYS]], size=2.5, gap=4.8)
    s.notes(12, 120, [
        "TO MAKE A TRAY FOR ANOTHER BOARD",
        "1. The box's opening is 28 x 44, with a 3 deep recess for the lid (sheet 6).",
        "    Keep the lid and the two legs exactly as they are.",
        "2. The board can be up to 72 long and 30 wide. Measure the circuit",
        "    board itself, without the USB socket or an overhanging antenna.",
        "3. In the design's controller_tray part, pick board 7 and enter the",
        "    length, width and pin spacing. It resizes the rest.",
        "4. Leave 0.25 beside the board on each side. The pins go through",
        "    the two long slots.",
        "5. The USB socket sits at the lid, centered, facing out.",
        "Measure your board before printing any tray. Copies vary by a few mm.",
    ])
    return s


def sheet8():
    s = Sheet(8, "back with fan guard (P2)", "Prints on its outer face, posts up, without supports. Sheet 11 shows how it closes.")
    m = part("back")
    v = s.view(m, ((-1, 0, 0), (0, 1, 0)), 82, 84, 0.68, center=(-21.5, 79))
    s.text(82, 14, "A. From outside", 3, anchor="middle", bold=True)
    F = {(x, y): v.circle((x, 79 + y), 4.6)[0] for x in (-52.5, 52.5) for y in (-52.5, 52.5)}
    for q in F.values():
        v.center_mark(q, 2)
    v.dim_h(Exact(F[-52.5, 52.5]), Exact(F[52.5, 52.5]), -24, "# fan")
    v.dim_v(Exact(F[52.5, 52.5]), Exact(F[52.5, -52.5]), 23, "# fan")
    mount = v.circle((68, 119), 3.4)[0]
    v.center_mark(mount, 2)
    v.leader(mount, (8, -26), "4 holes for\nadd-ons\n(sheet 12)", start=1.7)
    v.dim_h((-122, 12), (79, 12), 17, "# overall")
    v.dim_v((-112, 158), (-112, 0), -13, "# overall")
    u = s.view(m, "top", 224, 64, 0.47, center=(21.5, 79))
    s.text(224, 14, "B. From inside", 3, anchor="middle", bold=True)
    u.dim_h((-57, 7), (-33, 7), 9)
    u.dim_h((-33, 7), (33, 7), 9)
    u.dim_h((33, 7), (57, 7), 9)
    u.dim_h((-9, 154.7), (9, 154.7), -7, "# block")
    c = s.view(m, "right", 222, 143, 0.6, center=(79, 0), cut=0)
    s.text(222, 114, "C. Cut through the middle, posts up", 3, anchor="middle", bold=True)
    c.dim_v((12.5, 34), (12.5, 3), 20, "# posts")
    c.dim_v((0.8, 3), (0.8, 0), -6)
    s.notes(12, 160, [
        "NOTES",
        "4 fan holes, dia 4.6, for the screws that come with the fan.",
        "Two hooks at the bottom, and one trapped M3 nut in the block at the top.",
        "Four small blocks take M3 nuts for an add-on. Leave them empty without one.",
        "The guard's slots are 7 wide, to keep fingertips off the blades.",
    ])
    s.notes(150, 160, [
        "",
        "The four posts press the cartridge onto its foam tape. They leave it 2.4 of the tape's 3 mm.",
        "The fan's frame sits on the inner side, inside the four posts.",
        "The fan blows out through the guard. Check the arrow on its frame.",
    ])
    return s


def sheet9():
    s = Sheet(9, "carbon cartridge, lid and handle (P3, P4, P6)", "All three print flat, the way they're drawn here, without supports.")
    m, lid, bail = part("cartridge"), part("cartridge_lid"), part("cartridge_handle")
    v = s.view(m, "top", 64, 72, 0.6)
    s.text(64, 13, "A. Cartridge, open side", 3, anchor="middle", bold=True)
    v.dim_h((-75.25, 57), (75.25, 57), -17, "# across, both ways")
    s.text(121, 34, "lid slides in", 2.6, THIN, "middle")
    s.text(121, 37.4, "from this end", 2.6, THIN, "middle")
    w = s.view(lid, "top", 176, 72, 0.6)
    s.text(176, 13, "B. Lid", 3, anchor="middle", bold=True)
    w.dim_h((-73.15, 0), (75.05, 0), -51, "# long")
    w.dim_v((57, 73.15), (57, -73.15), 18)
    h = s.view(bail, "top", 253, 62, 0.7, center=(0, 30))
    s.text(253, 13, "C. Handle", 3, anchor="middle", bold=True)
    h.dim_h((-33.18, 20), (33.18, 20), -34)
    h.dim_h((-28.18, 20), (28.18, 20), 24)
    h.dim_v((25, 60), (30, -2.7), 12)
    c = s.view([m, moved(lid, z=17), moved(bail, z=23.1)], "front", 88, 158, 0.92, center=(0, 0), cut=-0.01)
    s.text(88, 126, "D. Closed cartridge, cut through the middle", 3, anchor="middle", bold=True)
    c.dim_v((-75.25, 20.6), (-75.25, 0), -7)
    s.notes(186, 124, [
        "NOTES",
        "Nine cells, 15 deep, keep the carbon from settling into one gap.",
        "They hold about 300 mL of 4 mm pellets.",
        "The slots are 2.8 wide, so use pellets of 3 mm or more, not granules.",
        "The lid is 3 thick. Its edges slope at 45 degrees on three sides, and slide",
        "    under matching edges in the cartridge.",
        "One M3 x 10 screw and a trapped M3 nut stop it sliding back (sheet 11).",
        "The handle's pins snap into two lugs on the lid. It hangs flat behind the",
        "    fan's frame, which is meant to keep it away from the blades.",
        "Keep a new handle's corners outside a 114 circle around the fan's center.",
    ])
    return s


def sheet10():
    s = Sheet(10, "wiring", "Pin numbers come from firmware/chambermaid/chambermaid.ino. Go by a fan's pin order if its wires are all one color.")

    def box(x, y, w, h, title):
        s.out.append(f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="2" fill="#f5f7f9" stroke="{INK}" stroke-width="0.4"/>')
        s.text(x + w / 2, y + 6, title, 3.2, anchor="middle", bold=True)

    def pin(x, y, name, side):
        s.out.append(f'<circle cx="{x}" cy="{y}" r="1" fill="#fff" stroke="{INK}" stroke-width="0.35"/>')
        s.text(x + (2.6 if side > 0 else -2.6), y + 1, name, 2.8, anchor="start" if side > 0 else "end")

    def resistor(x, y, name, up=False):
        w, h = (3, 9) if up else (9, 3)
        s.out.append(f'<rect x="{x - w / 2}" y="{y - h / 2}" width="{w}" height="{h}" fill="#fff" stroke="{INK}" stroke-width="0.4"/>')
        s.text(x + (3 if up else 0), y + (1 if up else -3), name, 2.8, anchor="start" if up else "middle")

    box(14, 18, 50, 52, "Fan, 5 V PWM")
    box(122, 18, 56, 84, "Controller board")
    box(236, 48, 46, 44, "DS18B20 probe")
    fan_pins = [("1  ground, black", 32, "GND", "#16202a"), ("2  power, yellow", 41, "5V", "#b58900"), ("3  speed, green", 50, "FAN TACH", "#2e7d32"), ("4  PWM, blue", 59, "FAN PWM", "#1565c0")]
    for name, y, to, color in fan_pins:
        s.line((64, y), (122, y), color=color, w=0.6)
        pin(64, y, name, -1)
        pin(122, y, to, 1)
    resistor(93, 59, "1 k\u03a9")
    for name, y, to, color in [("red", 60, "3V3", "#c62828"), ("data", 71, "PROBE", "#8d6e00"), ("black", 82, "GND", "#16202a")]:
        s.line((178, y), (236, y), color=color, w=0.6)
        pin(236, y, name, 1)
        pin(178, y, to, -1)
    s.line((206, 60), (206, 71), w=0.6)
    resistor(206, 65.5, "4.7 k\u03a9", up=True)
    for y in (60, 71):
        s.out.append(f'<circle cx="206" cy="{y}" r="0.9" fill="{INK}"/>')
    s.line((150, 102), (150, 112), w=0.6)
    s.text(150, 116, "USB, from the printer or a 5 V supply", 2.8, anchor="middle")
    s.text(259, 97, "Data is white or yellow.", 2.6, THIN, "middle")
    s.text(259, 100.6, "Ground can be blue.", 2.6, THIN, "middle")
    s.table(14, 122, [34, 46, 40], [
        ("Signal", "Hosyond ESP32-S3 N16R8", "Seeed XIAO ESP32C3"),
        ("FAN PWM", "4", "D1"), ("PROBE", "5", "D2"), ("FAN TACH", "6", "D3"),
        ("5V", "5V, once checked", "5V"), ("3V3", "3V3", "3V3"), ("GND", "GND, any", "GND"),
    ], size=2.8, gap=5.6)
    s.notes(146, 125, [
        "CHECK THE 5V PIN FIRST",
        "On many ESP32-S3 boards the 5V pin gives little or no power from USB until",
        "two pads marked IN-OUT are joined with solder. Before you connect the fan,",
        "plug the board in and measure about 5 V between 5V and GND.",
        "With the pads joined, power the board only by USB.",
        "RULES FOR ANOTHER BOARD",
        "It needs an ESP32 with 3.3 V pins, a 5 V pin that USB feeds, and three free pins.",
        "The fan's speed wire must never be pulled up to 5 V. The program pulls it to 3.3 V.",
        "The fan draws up to 0.35 A, and a USB 2 port may give only 0.5 A, so Wi-Fi is off.",
    ])
    return s


def sheet11():
    s = Sheet(11, "closures (P1, P2, P3, P4, P6)", "How the back and the cartridge close. Any back must match A, B, E and F to fit the housing.")
    box, back = part("housing"), closed_back()
    edge, bottom, top = 77, 0, 158  # the housing's rear edge, underside and top
    a = s.view([box, back], "right", 48, 50, 3.4, center=(70, 7), cut=FAN_X + 45, window=(60, -1, 81, 16))
    s.text(48, 14, "A. Hook in its slot, cut", 3, anchor="middle", bold=True)
    a.dim_h((70, 3.4), (edge, bottom), 17)
    a.dim_h((67, 0.4), (edge, bottom), 13)
    a.dim_h((64.4, 0.4), (edge, bottom), 19)
    a.dim_v((edge, 3.4), (edge, bottom), 16)
    a.dim_v((edge, 7), (edge, bottom), 23)

    b = s.view([box, back, moved(screw(), FAN_X, 70.5, top), moved(nut(), FAN_X, 70.5, 151.5)], "right", 142, 61, 3.4, center=(70, 151), cut=FAN_X, window=(60, 143, 81, 161))
    s.text(142, 14, "B. Screw and nut at the top, cut", 3, anchor="middle", bold=True)
    b.dim_h((68.7, top), (72.3, top), -10)
    b.dim_h(mid(b, (68.7, top), (72.3, top)), (edge, top), -16)
    b.dim_v((edge, top), (edge, 154.7), 17)
    b.dim_v((73.3, 151.5), (73.3, 148.9), 30)
    b.dim_v((68.8, 154.7), (68.8, 146.2), -38)

    lid, bail = moved(part("cartridge_lid"), z=17), moved(part("cartridge_handle"), z=23.1)
    c = s.view([part("cartridge"), lid, moved(screw(), 69, 0, 18.8), moved(nut(), 69, 0, 14)], "front", 238, 56, 3, center=(66, 11), cut=-0.01, window=(54, -1, 77, 23))
    s.text(238, 14, "C. Screw and nut in the cartridge, cut", 3, anchor="middle", bold=True)
    c.dim_h(mid(c, (67.3, 7.5), (70.7, 7.5)), (75.25, 0), 28)
    c.dim_v((75.25, 14), (75.25, 11.4), 7)
    c.dim_v((67.3, 17), (67.3, 7.5), -24)
    c.dim_v((62, 17), (62, 2), -14)

    d = s.view([part("cartridge"), lid, bail], "right", 228, 128, 3, center=(2, 21), cut=25, window=(-10, 13, 14, 28))
    s.text(238, 103, "D. Handle pin in the lid, cut", 3, anchor="middle", bold=True)
    for mesh, size, name, to in ((lid, 4.1, "hole", (30, -6)), (bail, 3.6, "pin", (30, 4))):
        alone = Sheet(0, "", "").view(mesh, "right", 0, 0, 3, cut=25)  # they're too close together to measure in one view
        center, dia = alone.circle((0, 23.1), size)
        d.leader(center, to, f"{name}, dia {dia:.1f}", start=dia / 2)

    e = s.view(box, "bottom", 88, 118, 0.72, center=(-2.5, -64), window=(-104, -78, 99, -50))
    s.text(88, 103, "E. The box's rear edge, from below", 3, anchor="middle", bold=True)
    slots = [e.snap((FAN_X + x, -63.6), 0) for x in (-57.4, -32.6, 32.6, 57.4)]
    for p, q in zip(slots, slots[1:]):
        e.dim_h(Exact(p), Exact(q), 17)
    e.dim_v((FAN_X - 57.4, -63.6), (-103, -77), -20)
    e.dim_v((FAN_X + 32.6, -63.6), (FAN_X + 32.6, -66.9), -8)

    f = s.view(box, "top", 88, 166, 0.72, center=(-2.5, 64), window=(-104, 50, 99, 78))
    s.text(88, 145, "F. The box's rear edge, from above", 3, anchor="middle", bold=True)
    h = f.hole((FAN_X, 70.5), 3.6, (-14, 9), "dia #")
    f.axis_line((0, 78), (0, 50))
    x, y = f.at((0, 50))
    s.text(x, y + 3, "zero line", 2.5, THIN, "middle")
    f.dim_h(h, Exact((0, h.p[1])), 9)
    f.dim_v(h, (98, 77), 92)
    s.notes(186, 159, [
        "FIT",
        "Screws: M3 x 10 button head. Nuts: M3 hex, 5.5 across, 2.4 thick.",
        "The nuts slide in from the side, so no screw threads into plastic.",
        "The slots in E are centered on the fan's center line, 45 either side.",
        "To close the back, tilt its top away about 15 degrees, drop both hooks",
        "    in, then tilt it shut. Tighten both screws gently.",
        "Lid tight in its grooves? Raise \"Slack in the slide\" (0.6) in its source.",
    ])
    return s


def sheet12():
    s = Sheet(12, "add-on mount and 4 inch hose adapter (P2, A1)", "Any add-on that matches A, B and C fits the back. The mount is centered on the fan and leaves the fan's own screws alone.")
    back, hose = part("back"), part("hose_adapter")
    outside = ((-1, 0, 0), (0, 1, 0))
    a = s.view(back, outside, 72, 71, 0.52, center=(-21.5, 79))
    s.text(72, 14, "A. Mount, on the outside of the back", 3, anchor="middle", bold=True)
    M = {(x, y): a.circle((x, 79 + y), 3.4)[0] for x in (-68, 68) for y in (-40, 40)}
    F = {(x, y): a.circle((x, 79 + y), 4.6)[0] for x in (-52.5, 52.5) for y in (-52.5, 52.5)}
    for q in [*M.values(), *F.values()]:
        a.center_mark(q, 2)
    a.dim_h(Exact(M[-68, 40]), Exact(M[68, 40]), -28, "# mount")
    a.dim_v(Exact(M[68, 40]), Exact(M[68, -40]), 12, "# mount")
    a.dim_v(Exact(F[-52.5, 52.5]), Exact(F[-52.5, -52.5]), -24, "# fan screws, both ways")
    center = sum(M.values()) / 4
    a.dim_h(Exact(center), (79, 10), 47)
    a.dim_v(Exact(center), (70, 0), 53)

    fitted = hose.copy()  # turned over, against the outside of the back
    fitted.vertices = fitted.vertices * np.array([1, -1, -1]) + np.array([0, 79, 0])
    bolt, trapped = screw(), nut()
    bolt.vertices = bolt.vertices * np.array([1, -1, -1]) + np.array([68, 119, -4])
    trapped.vertices = trapped.vertices[:, [1, 0, 2]] * np.array([1, 1, -1]) + np.array([68, 119, 3])
    trapped.invert()
    b = s.view([back, fitted, bolt, trapped], "right", 174, 46, 3, center=(119, 0), cut=68, window=(109, -8, 129, 9))
    s.text(174, 14, "B. Screw and nut, cut", 3, anchor="middle", bold=True)
    b.dim_v((123.5, -4), (123.5, 0), 26)
    b.dim_v((123.5, 0), (123.5, 3), 26)
    b.dim_v((124.4, 3), (124.4, 5.6), 34)
    b.dim_h((117.2, 0), (120.8, 0), 24)

    c = s.view(fitted, "right", 257, 46, 3, center=(131.5, 0), cut=52.5, window=(121, -5, 142.1, 1))
    s.text(254, 14, "C. Hollow for a fan screw's head, cut", 3, anchor="middle", bold=True)
    c.dim_h((126, -3.4), (137, -3.4), -20)
    c.dim_v((126, -3.4), (126, 0), -22)

    d = s.view(hose, "top", 72, 157, 0.42)
    s.text(72, 125, "D. Adapter, from outside", 3, anchor="middle", bold=True)
    x0, x1 = hose.bounds[:, 0]
    y0, y1 = hose.bounds[:, 1]
    d.dim_h(Exact((x0, y0 + 10)), Exact((x1, y0 + 10)), 9)
    d.dim_v(Exact((x0 + 10, y1)), Exact((x0 + 10, y0)), -11)
    e = s.view(hose, "front", 226, 122, 0.55, center=(0, 0), cut=-0.01)
    s.text(226, 76, "E. Adapter, cut through the middle", 3, anchor="middle", bold=True)
    e.dim_v((-49.75, 60.9), (-75, 0), -20)
    e.dim_v((75, 5), (75, 0), 7)
    e.dim_h((-49.75, 40), (49.75, 40), -17, "dia # spout")
    e.dim_h((-57, 0), (57, 0), 7, "dia # opening")
    s.notes(132, 139, [
        "TO MAKE YOUR OWN ADD-ON",
        "1. Match the four mount holes, and leave 4 mm of material under each screw head.",
        "2. Leave the hollows in C over all four fan screws.",
        "3. Keep the opening at least 114 across where it meets the back, so the guard stays clear.",
        "4. Screws: four M3 x 10 button head. They go into M3 nuts that slide into the back's blocks.",
        "THE HOSE ADAPTER",
        "Fits 4 inch hose. A small ridge near the end holds the clamp.",
        "Hose loose or tight? Change \"Outside of the spout\" in its source.",
        "Support the hose, so that its weight doesn't hang on the box.",
        "A long or bent hose cuts the airflow. The flow with a hose hasn't been measured.",
    ])
    return s


SHEETS = {k: v for k, v in ((i, globals().get(f"sheet{i}")) for i in range(1, 13)) if v}


def make(n):
    svg = SHEETS[n]().svg()
    (HERE / f"sheet-{n:02d}.svg").write_text(svg)
    return n


if __name__ == "__main__":
    want = [int(a) for a in sys.argv[1:]] or list(SHEETS)
    with Pool(min(3, len(want))) as pool:
        for n in pool.imap(make, want):
            print("sheet", n)
    if len(want) == len(SHEETS):
        import cairosvg
        from pypdf import PdfWriter

        book = PdfWriter()
        for n in want:
            book.append(io.BytesIO(cairosvg.svg2pdf(url=str(HERE / f"sheet-{n:02d}.svg"))))
        book.write(HERE / "chambermaid-v1-drawings.pdf")
        print("chambermaid-v1-drawings.pdf")
