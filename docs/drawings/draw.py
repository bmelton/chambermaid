"""Small technical-drawing kit: turns STL files into dimensioned SVG sheets.

Every dimension is measured on the mesh. A dimension names two points roughly, each point
snaps to the nearest corner of the real shape, and the script stops if none is close by.
So a drawing can't quietly keep an old number after a part changes.
"""

import math

import numpy as np
import shapely
import trimesh
from shapely.geometry import LineString, MultiLineString, Polygon
from shapely.ops import unary_union

SNAP = 0.35  # mm on the part
INK, THIN, DIM = "#16202a", "#5d6975", "#0b5cad"
FONT = "Helvetica, Arial, 'DejaVu Sans', sans-serif"
AXES = {  # name: (right on paper, up on paper), in the part's own axes
    "front": ((1, 0, 0), (0, 0, 1)),  # looking along +Y
    "back": ((-1, 0, 0), (0, 0, 1)),  # looking along -Y
    "top": ((1, 0, 0), (0, 1, 0)),
    "bottom": ((1, 0, 0), (0, -1, 0)),
    "right": ((0, 1, 0), (0, 0, 1)),  # looking along -X
    "left": ((0, -1, 0), (0, 0, 1)),
}


def iso(turn=35, tilt=25):
    a, b = math.radians(turn), math.radians(tilt)
    right = np.array([math.cos(a), math.sin(a), 0])
    toward = np.array([math.sin(a) * math.cos(b), -math.cos(a) * math.cos(b), math.sin(b)])
    return tuple(right), tuple(np.cross(toward, right))


def fmt(x):
    x = abs(x)
    return f"{x:.1f}".rstrip("0").rstrip(".") if abs(x - round(x, 1)) < 0.021 else f"{x:.2f}"


def esc(s):
    return str(s).replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")


def visible_edges(meshes, right, up, res):
    """Outlines and creases that can be seen from this side, as 2D segments."""
    right, up = np.array(right, float), np.array(up, float)
    toward = np.cross(right, up)
    basis = np.array([right, up, toward]).T
    items = [(m, m.vertices @ basis) for m in meshes]
    low = np.min([p.min(0) for _, p in items], 0) - 2 * res
    high = np.max([p.max(0) for _, p in items], 0) + 2 * res
    w, h = np.ceil((high[:2] - low[:2]) / res).astype(int) + 1
    depth = np.full((h, w), -np.inf)
    for m, p in items:
        q = (p[:, :2] - low[:2]) / res
        for f in m.faces[(m.face_normals @ toward) > 1e-6]:
            a, b, c = q[f]
            x0, y0 = np.floor(np.minimum(np.minimum(a, b), c)).astype(int)
            x1, y1 = np.ceil(np.maximum(np.maximum(a, b), c)).astype(int)
            det = (b[0] - a[0]) * (c[1] - a[1]) - (c[0] - a[0]) * (b[1] - a[1])
            if abs(det) < 1e-9:
                continue
            X, Y = np.meshgrid(np.arange(x0, x1 + 1), np.arange(y0, y1 + 1))
            s = ((X - a[0]) * (c[1] - a[1]) - (c[0] - a[0]) * (Y - a[1])) / det
            t = ((b[0] - a[0]) * (Y - a[1]) - (X - a[0]) * (b[1] - a[1])) / det
            inside = (s >= -1e-6) & (t >= -1e-6) & (s + t <= 1 + 1e-6)
            z = p[f[0], 2] + s * (p[f[1], 2] - p[f[0], 2]) + t * (p[f[2], 2] - p[f[0], 2])
            part = depth[y0 : y1 + 1, x0 : x1 + 1]
            part[inside] = np.maximum(part[inside], z[inside])
    # A point on an edge counts as seen if any pixel round it is no nearer than the point itself.
    padded = np.pad(depth, 1, constant_values=-np.inf)
    nearest = np.min([padded[1 + j : 1 + j + h, 1 + i : 1 + i + w] for i in (-1, 0, 1) for j in (-1, 0, 1)], 0)
    out = []
    for m, p in items:
        facing = m.face_normals @ toward
        pair = m.face_adjacency
        crease = m.face_adjacency_angles > math.radians(24)
        fa, fb = facing[pair[:, 0]], facing[pair[:, 1]]
        rim = (fa > 1e-4) != (fb > 1e-4)
        for a, b in m.face_adjacency_edges[(crease & ((fa > -1e-4) | (fb > -1e-4))) | rim]:
            pa, pb = p[a], p[b]
            length = np.linalg.norm(pb[:2] - pa[:2])
            if length < 1e-3:
                continue
            n = max(2, int(length / res) + 1)
            t = (np.arange(n) + 0.5) / n
            pts = pa + t[:, None] * (pb - pa)
            ij = np.round((pts[:, :2] - low[:2]) / res).astype(int)
            seen = pts[:, 2] >= nearest[ij[:, 1], ij[:, 0]] - 0.12 - res * 0.5
            k = 0
            while k < n:
                if seen[k]:
                    j = k
                    while j + 1 < n and seen[j + 1]:
                        j += 1
                    if j > k or n <= 3:
                        out.append(((pa + k / n * (pb - pa))[:2], (pa + (j + 1) / n * (pb - pa))[:2]))
                    k = j
                k += 1
    return out


def merge(segments):
    lines = [LineString(np.round(s, 3)) for s in segments]
    lines = [l for l in lines if l.length > 1e-3]
    if not lines:
        return []
    u = shapely.line_merge(unary_union(lines))
    return list(u.geoms) if isinstance(u, MultiLineString) else [u]


def cut_face(mesh, right, up, at):
    """The shape of the cut at distance `at` along the way out of the paper."""
    right, up = np.array(right, float), np.array(up, float)
    toward = np.cross(right, up)
    path = mesh.section(plane_origin=toward * (at + 1.7e-4), plane_normal=toward)
    if path is None:
        return Polygon()
    rings = [Polygon(np.c_[d @ right, d @ up]).buffer(0) for d in path.discrete if len(d) > 3]
    face = Polygon()
    for r in sorted(rings, key=lambda r: -r.area):
        face = face.symmetric_difference(r)
    return face.simplify(0.002)


class Sheet:
    W, H = 297, 210

    def __init__(self, number, title, subtitle, note=""):
        self.number, self.title, self.subtitle, self.note = number, title, subtitle, note
        self.out = []

    # -- plain drawing, in mm on paper from the top left --
    def line(self, *pts, color=INK, w=0.25, dash="", close=False, fill="none"):
        d = "M" + "L".join(f"{x:.2f} {y:.2f}" for x, y in pts) + ("Z" if close else "")
        self.out.append(f'<path d="{d}" fill="{fill}" stroke="{color}" stroke-width="{w}"' + (f' stroke-dasharray="{dash}"' if dash else "") + "/>")

    def text(self, x, y, s, size=2.8, color=INK, anchor="start", bold=False, turn=0, halo=False):
        extra = f' transform="rotate({turn} {x:.2f} {y:.2f})"' if turn else ""
        if bold:
            extra += ' font-weight="bold"'
        if halo:  # a white copy underneath, since some viewers ignore paint-order
            self.out.append(f'<text x="{x:.2f}" y="{y:.2f}" font-size="{size}" fill="#fff" stroke="#fff" stroke-width="0.9" text-anchor="{anchor}"{extra}>{esc(s)}</text>')
        self.out.append(f'<text x="{x:.2f}" y="{y:.2f}" font-size="{size}" fill="{color}" text-anchor="{anchor}"{extra}>{esc(s)}</text>')

    def notes(self, x, y, lines, size=2.7, gap=4.1):
        for i, s in enumerate(lines):
            self.text(x + 0.8 * (len(s) - len(s.lstrip())), y + i * gap, s.strip(), size, bold=s.isupper())

    def table(self, x, y, widths, rows, size=2.6, gap=5):
        total = sum(widths)
        for i, row in enumerate(rows):
            yy = y + i * gap
            if i == 0:
                self.out.append(f'<rect x="{x}" y="{yy}" width="{total}" height="{gap}" fill="#e8edf2"/>')
            xx = x
            for w, cell in zip(widths, row):
                self.text(xx + 1.2, yy + gap * 0.69, cell, size, bold=i == 0)
                xx += w
            self.line((x, yy + gap), (x + total, yy + gap), color=THIN, w=0.12)
        xx = x
        for w in list(widths) + [0]:
            self.line((xx, y), (xx, y + gap * len(rows)), color=THIN, w=0.12)
            xx += w
        self.line((x, y), (x + total, y), color=THIN, w=0.12)

    def balloon(self, x, y, n, to=None):
        if to:
            self.line((x, y), to, color=DIM, w=0.2)
            self.out.append(f'<circle cx="{to[0]:.2f}" cy="{to[1]:.2f}" r="0.6" fill="{DIM}"/>')
        self.out.append(f'<circle cx="{x}" cy="{y}" r="3.3" fill="#fff" stroke="{DIM}" stroke-width="0.35"/>')
        self.text(x, y + 1.05, n, 3, DIM, "middle", True)

    def view(self, *a, **k):
        return View(self, *a, **k)

    def svg(self):
        W, H = self.W, self.H
        frame = [
            f'<rect width="{W}" height="{H}" fill="#fff"/>',
            f'<rect x="6" y="6" width="{W-12}" height="{H-12}" fill="none" stroke="{INK}" stroke-width="0.4"/>',
            f'<path d="M6 {H-20}H{W-6}M200 {H-20}V{H-6}M262 {H-20}V{H-6}" stroke="{INK}" stroke-width="0.3"/>',
        ]
        body, self.out = self.out, []
        self.text(10, H - 13.6, f"Chambermaid v1: {self.title}", 4.4, bold=True)
        self.text(10, H - 8.7, self.subtitle, 2.6, THIN)
        self.text(203, H - 14.6, "All sizes in mm, measured on the", 2.4, THIN)
        self.text(203, H - 11.4, "print files. Not scaled for plastic", 2.4, THIN)
        self.text(203, H - 8.2, "shrinkage. Don't scale the paper.", 2.4, THIN)
        self.text(265, H - 13.6, f"Sheet {self.number}", 4, bold=True)
        self.text(265, H - 8.7, "MIT license", 2.6, THIN)
        title, self.out = self.out, body
        return (
            f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" width="{W}mm" height="{H}mm" font-family="{FONT}">'
            f"<title>{esc(self.title)}</title>\n" + "\n".join(frame + body + title) + "\n</svg>\n"
        )


class View:
    """One view of some meshes. (x, y) is where the view's own (cx, cy) lands on paper."""

    def __init__(self, sheet, meshes, side, x, y, scale, center=(0, 0), cut=None, window=None, label="", res=None, label_at=None, colors=None):
        self.s, self.x, self.y, self.k, self.c = sheet, x, y, scale, center
        self.right, self.up = AXES[side] if isinstance(side, str) else side
        meshes = meshes if isinstance(meshes, list) else [meshes]
        toward = np.cross(self.right, self.up)
        basis = np.array([self.right, self.up]).T
        face = Polygon()
        shown = meshes
        faces = []
        if cut is not None:
            faces = [cut_face(m, self.right, self.up, cut) for m in meshes]
            shown = [m.slice_plane(toward * cut, -toward, cap=False) for m in meshes]
            shown = [m for m in shown if len(m.faces)]
            for m in shown:
                m.merge_vertices()
        res = res or max(0.12, 0.1 / scale)
        lines = merge(visible_edges(shown, self.right, self.up, res)) if shown else []
        box = shapely.box(*window) if window else None
        if box:
            lines = [l.intersection(box) for l in lines]
            faces = [f.intersection(box) for f in faces]
        for l in lines:
            self._geom(l, 0.18 if cut is not None else 0.25)
        for i, f in enumerate(faces):
            self._hatch(f, 45 if i % 2 == 0 else 135, 1.6 + 0.5 * (i // 2))
            for p in getattr(f, "geoms", [f]):
                if p.geom_type == "Polygon" and not p.is_empty:
                    for ring in [p.exterior, *p.interiors]:
                        self._geom(ring, 0.4)
        pts = [m.vertices @ basis for m in shown]
        for m in shown:  # long straight creases have corners only at their ends, so add points between
            for a, b in (m.vertices @ basis)[m.face_adjacency_edges[m.face_adjacency_angles > 0.4]]:
                n = int(np.hypot(*(b - a)) / 2)
                if n:
                    pts.append(a + np.arange(1, n + 1)[:, None] / (n + 1) * (b - a))
        for f in faces:
            for p in getattr(f, "geoms", [f]):
                if p.geom_type == "Polygon" and not p.is_empty:
                    pts += [np.array(r.segmentize(2).coords) for r in [p.exterior, *p.interiors]]
        self.points = np.unique(np.round(np.vstack(pts), 3), axis=0)
        if label:
            lx, ly = label_at or (x, y)
            sheet.text(lx, ly, label, 3, anchor="middle", bold=True)

    def at(self, p):
        return self.x + (p[0] - self.c[0]) * self.k, self.y - (p[1] - self.c[1]) * self.k

    def _geom(self, g, w):
        for l in getattr(g, "geoms", [g]):
            if l.geom_type in ("LineString", "LinearRing") and not l.is_empty:
                self.s.line(*[self.at(p) for p in l.simplify(0.01).coords], w=w)

    def _hatch(self, face, angle, gap):
        if face.is_empty:
            return
        a = math.radians(angle)
        d, n = np.array([math.cos(a), math.sin(a)]), np.array([-math.sin(a), math.cos(a)])
        x0, y0, x1, y1 = face.bounds
        mid, r = np.array([(x0 + x1) / 2, (y0 + y1) / 2]), math.hypot(x1 - x0, y1 - y0) / 2 + 1
        step = gap / self.k
        lines = [LineString([mid + n * o - d * r, mid + n * o + d * r]) for o in np.arange(-r, r, step)]
        for l in getattr(MultiLineString(lines).intersection(face), "geoms", []):
            if l.geom_type == "LineString":
                self.s.line(*[self.at(p) for p in l.coords], color="#8a96a3", w=0.1)

    def snap(self, p, axis=None):
        """The nearest real corner. With an axis, only that coordinate has to match, within 3 mm along the other."""
        d = np.abs(self.points - np.array(p))
        if axis is None:
            i = np.argmin(np.hypot(d[:, 0], d[:, 1]))
            miss = math.hypot(*d[i])
        else:
            near = d[:, 1 - axis] < 3
            if not near.any():
                raise ValueError(f"sheet {self.s.number}: nothing near {p}")
            i = np.flatnonzero(near)[np.argmin(d[near][:, axis])]
            miss = d[i, axis]
        if miss > SNAP:
            raise ValueError(f"sheet {self.s.number}: nothing within {SNAP} mm of {p}; the nearest corner is {self.points[i]}")
        return self.points[i]

    def circle(self, c, d):
        """Measures a round feature, checking that it's really there. Returns its center and diameter."""
        q = self.points[np.abs(np.hypot(*(self.points - np.array(c)).T) - d / 2) < SNAP]
        if len(q) < 8:
            raise ValueError(f"sheet {self.s.number}: no {d} mm circle at {c}")
        for _ in range(4):  # fit, drop corners that belong to something else, and fit again
            A = np.c_[2 * q, np.ones(len(q))]
            (cx, cy, e), *_ = np.linalg.lstsq(A, (q**2).sum(1), rcond=None)
            r = math.sqrt(e + cx**2 + cy**2)
            miss = np.abs(np.hypot(q[:, 0] - cx, q[:, 1] - cy) - r)
            q = q[miss <= max(0.004, 2 * np.median(miss))]
        return np.array([cx, cy]), 2 * r

    def center_mark(self, c, r):
        x, y = self.at(c)
        r = r * self.k + 1.2
        for a, b in (((x - r, y), (x + r, y)), ((x, y - r), (x, y + r))):
            self.s.line(a, b, color=THIN, w=0.13, dash="2 .6 .5 .6")

    def _dim(self, a, b, u, v, off, text, value, shift=0):
        s = self.s
        s.line(a, (a[0] + v[0] * (off + math.copysign(1.2, off)), a[1] + v[1] * (off + math.copysign(1.2, off))), color=DIM, w=0.12)
        base = (b[0] - a[0]) * v[0] + (b[1] - a[1]) * v[1]
        e = off - base
        s.line(b, (b[0] + v[0] * (e + math.copysign(1.2, e)), b[1] + v[1] * (e + math.copysign(1.2, e))), color=DIM, w=0.12)
        p = (a[0] + v[0] * off, a[1] + v[1] * off)
        q = (b[0] + v[0] * e, b[1] + v[1] * e)
        size = math.hypot(q[0] - p[0], q[1] - p[1])
        text = text.replace("#", fmt(value)) if text else fmt(value)
        need = len(text) * 1.45 + 1
        inside = size > need + 3
        if size > 5:
            s.line(p, q, color=DIM, w=0.18)
        else:
            s.line((p[0] - u[0] * 4, p[1] - u[1] * 4), (q[0] + u[0] * 4, q[1] + u[1] * 4), color=DIM, w=0.18)
        for tip, way in ((p, 1 if size > 5 else -1), (q, -1 if size > 5 else 1)):
            t = (tip[0] + u[0] * 1.9 * way, tip[1] + u[1] * 1.9 * way)
            n = (-u[1] * 0.45, u[0] * 0.45)
            s.line(tip, (t[0] + n[0], t[1] + n[1]), (t[0] - n[0], t[1] - n[1]), color=DIM, w=0.05, close=True, fill=DIM)
        mx, my = (p[0] + q[0]) / 2, (p[1] + q[1]) / 2
        if not inside and size <= 5:
            mx, my = q[0] + u[0] * (4.6 + need / 2), q[1] + u[1] * (4.6 + need / 2)
            if abs(u[1]) < 0.5:
                my += 1.9
            else:
                mx += 0.95 + 0.0
        mx, my = mx + u[0] * shift, my + u[1] * shift
        if abs(u[1]) < 0.5:
            s.text(mx, my - 0.9, text, 2.6, DIM, "middle", halo=True)
        else:
            s.text(mx - 0.9, my, text, 2.6, DIM, "middle", turn=-90, halo=True)

    def dim_h(self, a, b, off, text="", loose=True, shift=0):
        """Horizontal dimension. `off` is mm on paper from point a; negative is up."""
        a, b = (self._fix(p, 0 if loose else None) for p in (a, b))
        if a[0] > b[0]:
            pa, pb = self.at(a), self.at(b)
            off = off + pa[1] - pb[1]
            a, b = b, a
        self._dim(self.at(a), self.at(b), (1, 0), (0, 1), off, text, b[0] - a[0], shift)
        return abs(b[0] - a[0])

    def dim_v(self, a, b, off, text="", loose=True, shift=0):
        """Vertical dimension. `off` is mm on paper from point a; negative is left."""
        a, b = (self._fix(p, 1 if loose else None) for p in (a, b))
        if a[1] < b[1]:
            pa, pb = self.at(a), self.at(b)
            off = off + pa[0] - pb[0]
            a, b = b, a
        self._dim(self.at(a), self.at(b), (0, 1), (1, 0), off, text, b[1] - a[1], shift)
        return abs(b[1] - a[1])

    def _fix(self, p, axis):
        if isinstance(p, Exact):
            return np.array(p.p)
        q = self.snap(p, axis)
        return q if axis is None else np.array([q[0], p[1]] if axis == 0 else [p[0], q[1]])

    def hole(self, c, d, to, text="dia #", mark=True):
        """Round feature with a leader. `to` is where the text goes, on paper from the center."""
        c, d = self.circle(c, d)
        if mark:
            self.center_mark(c, d / 2)
        self.leader(c, to, text.replace("#", fmt(d)), start=d / 2)
        return Exact(c)

    def leader(self, p, to, text, start=0):
        x, y = self.at(p)
        n = math.hypot(*to)
        a = (x + to[0] / n * start * self.k, y + to[1] / n * start * self.k)
        b = (x + to[0], y + to[1])
        side = 1 if to[0] >= 0 else -1
        self.s.line(a, b, (b[0] + side * 2, b[1]), color=DIM, w=0.18)
        self.s.out.append(f'<circle cx="{a[0]:.2f}" cy="{a[1]:.2f}" r="0.5" fill="{DIM}"/>')
        for i, t in enumerate(text.split("\n")):
            self.s.text(b[0] + side * 2.8, b[1] + 0.9 + i * 3.2, t, 2.6, DIM, "start" if side > 0 else "end", halo=True)

    def axis_line(self, a, b, text=""):
        p, q = self.at(a), self.at(b)
        self.s.line(p, q, color=THIN, w=0.15, dash="4 1 1 1")
        if text:
            self.s.text(p[0], p[1] - 1, text, 2.5, THIN, "middle")


class Exact:
    """A point that needs no snapping, because it was measured or is the drawing's zero line."""

    def __init__(self, p):
        self.p = (float(p[0]), float(p[1]))


def load(path, turn, move):
    m = trimesh.load(path)
    m = m.copy()
    m.vertices = m.vertices @ np.array(turn).T + np.array(move)
    m.merge_vertices()
    return m
