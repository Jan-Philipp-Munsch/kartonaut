"""Supermario_frei mit Schrift im Stil des Mario-Logos (eine Zeile, Arial Black, Buchstaben gekippt).

Nimmt Platte und Ring aus dem bestehenden STL, entfernt die alte Schrift oberhalb der Plattenoberkante
(z = 2,4 mm) und setzt neue Buchstaben auf (2,4 -> 3,6 mm, oben 0,2 mm abgesetzt wie eine Fase).
Jeder Buchstabe ist ein eigenes Teil mit mindestens 0,6 mm Abstand, damit er sich einzeln bemalen laesst.

Aufruf (braucht manifold3d und trimesh, Schrift Arial Black aus Windows):
    python cad/tools/schluesselanhaenger_mario.py \
        cad/export/schluesselanhaenger_2026/Supermario_frei.stl \
        cad/export/schluesselanhaenger_2026/Supermario_frei_Logo.stl
"""
import sys
import numpy as np
import trimesh
from manifold3d import Manifold, Mesh, CrossSection, JoinType
from matplotlib.font_manager import FontProperties
from matplotlib.textpath import TextPath
from matplotlib.transforms import Affine2D

src, out = sys.argv[1], sys.argv[2]

PLATE_TOP = 2.4
TOP = 3.6
X0, X1 = -35.6, 28.4          # Platz fuer die Schrift (alte Schrift: -35.6 .. 28.5, Ring ab 30.1)
GAP = 0.6
XSCALE = 0.74
TEXT = "SUPERMARIO"
ROTS = [8, -5, 4, -6, 5, -7, 4, -5, 6, -4]
DYS = [0.5, -0.35, 0.25, -0.4, 0.4, -0.25, 0.4, -0.35, 0.25, -0.4]   # in mm

fp = FontProperties(fname="C:/Windows/Fonts/ariblk.ttf")


def letter_polys(ch, size):
    p = TextPath((0, 0), ch, size=size, prop=fp)
    polys = [np.asarray(q, float) for q in p.to_polygons(closed_only=True)]
    def sa(q):
        return 0.5 * np.sum(q[:-1, 0] * q[1:, 1] - q[1:, 0] * q[:-1, 1]) + 0.5 * (q[-1, 0] * q[0, 1] - q[0, 0] * q[-1, 1])
    big = max(polys, key=lambda q: abs(sa(q)))
    if sa(big) < 0:
        polys = [q[::-1] for q in polys]
    return polys


def make_text(size):
    """Liefert Liste (polys je Buchstabe) bereits positioniert, und Gesamtbreite."""
    letters = []
    for i, ch in enumerate(TEXT):
        polys = letter_polys(ch, size)
        allp = np.vstack(polys)
        cx, cy = (allp[:, 0].min() + allp[:, 0].max()) / 2, (allp[:, 1].min() + allp[:, 1].max()) / 2
        t = Affine2D().translate(-cx, -cy).scale(XSCALE, 1).rotate_deg(ROTS[i]).translate(0, DYS[i])
        polys = [t.transform(q) for q in polys]
        letters.append(polys)
    # nebeneinander setzen mit GAP zwischen den tatsaechlichen Umrissen
    placed = []
    x = 0.0
    prev = None
    for polys in letters:
        cs = CrossSection(polys)
        if prev is None:
            b = cs.bounds()
            shift = -b[0]
        else:
            # kleinste Verschiebung, bei der der Abstand zum Vorgaenger >= GAP ist
            b = cs.bounds()
            lo, hi = prev_right - b[2] , prev_right - b[0] + GAP + 0.01
            for _ in range(40):
                mid = (lo + hi) / 2
                if (prev.offset(GAP, JoinType.Round) ^ cs.translate((mid, 0))).area() > 1e-6:
                    lo = mid
                else:
                    hi = mid
            shift = hi
        cs = cs.translate((shift, 0))
        placed.append(cs)
        prev = cs
        prev_right = cs.bounds()[2]
    width = prev_right - placed[0].bounds()[0]
    return placed, width


# Groesse so waehlen, dass die Zeile genau in den Platz passt
lo, hi = 4.0, 20.0
for _ in range(25):
    mid = (lo + hi) / 2
    _, w = make_text(mid)
    if w > X1 - X0:
        hi = mid
    else:
        lo = mid
placed, w = make_text(lo)
allb = np.array([c.bounds() for c in placed])
dx = X0 - allb[:, 0].min()
dy = -(allb[:, 1].min() + allb[:, 3].max()) / 2
placed = [c.translate((dx, dy)) for c in placed]
allb = np.array([c.bounds() for c in placed])
print(f"Schriftgroesse {lo:.2f} mm, Zeile {allb[:,0].min():.2f}..{allb[:,2].max():.2f} x {allb[:,1].min():.2f}..{allb[:,3].max():.2f} mm")

# Platte + Ring aus dem alten STL, alte Schrift weg
old = trimesh.load(src)
base = Manifold(Mesh(vert_properties=np.asarray(old.vertices, np.float32), tri_verts=np.asarray(old.faces, np.uint32)))
cut = Manifold.cube((X1 - X0 + 1.4, 30, 5)).translate((X0 - 0.6, -15, PLATE_TOP))
base = base - cut

body = base
for cs in placed:
    lower = cs.extrude(TOP - 0.2 - (PLATE_TOP - 0.1)).translate((0, 0, PLATE_TOP - 0.1))
    upper = cs.offset(-0.25, JoinType.Round).extrude(0.2).translate((0, 0, TOP - 0.2))
    body = body + lower + upper

m = body.to_mesh()
res = trimesh.Trimesh(np.asarray(m.vert_properties)[:, :3], np.asarray(m.tri_verts), process=True)
print("watertight", res.is_watertight, "bounds", res.bounds.round(2).tolist(), "vol", round(res.volume, 1))
# kleinste Strichstaerke grob: kleinster Abstand zwischen Buchstaben
gaps = [((placed[i].offset(GAP - 0.05, JoinType.Round)) ^ placed[i + 1]).area() for i in range(len(placed) - 1)]
print("Ueberlappung bei GAP-0.05 (soll ~0):", [round(g, 3) for g in gaps])
res.export(out)
