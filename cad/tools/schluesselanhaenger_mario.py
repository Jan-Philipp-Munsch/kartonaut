"""Supermario_frei mit Schrift im Stil des Mario-Logos (eine Zeile, eigene eckige Buchstaben).

Die Buchstaben sind von Hand als Polygone gezeichnet, nach dem Vorbild des Logos: blockig, eckiges S,
kaum parallele Kanten, kleine eckige Innenräume. Jeder Buchstabe wird leicht gekippt und versetzt.

Nimmt die Platte aus dem bestehenden STL, entfernt alte Schrift und alten Ring oberhalb der Plattenoberkante
(z = 2,4 mm), setzt einen etwas kleineren Ring (RING_D) mit einem M darin und die neuen Buchstaben auf (2,4 -> 3,6 mm, oben 0,2 mm abgesetzt wie eine Fase).
Jeder Buchstabe ist ein eigenes Teil mit mindestens 0,6 mm Abstand, damit er sich einzeln bemalen lässt.

Aufruf (braucht manifold3d und trimesh):
    python cad/tools/schluesselanhaenger_mario.py \\
        cad/export/schluesselanhaenger_2026/Supermario_frei.stl \\
        cad/export/schluesselanhaenger_2026/Supermario_frei_Logo.stl [vorschau.png]
"""
import sys
import numpy as np
import trimesh
from manifold3d import Manifold, Mesh, CrossSection, JoinType

PLATE_TOP = 2.4
TOP = 3.6
X0 = -35.6                     # linker Rand der Schrift wie bisher
RING_D = 13.5                  # Außendurchmesser des neuen Rings (alter Ring: 16,1 mm)
RING_TEXT_GAP = 1.6            # Abstand Schrift zum Ring wie im alten Modell
GAP = 0.6                      # Mindestabstand zwischen Buchstaben
RING_GAP = 0.8                 # Abstand vom M im Ring zum Ring

# Buchstaben in einem Raster mit Höhe 10: (Außenflächen, Löcher)
GLYPHS = {
    "S": ([
        # kantig wie im Logo: schräg abgeschnittene Enden, dicker diagonaler Mittelstrich
        [(0.9, 9.6), (7.6, 10.2), (8.4, 7.6), (4.0, 7.4), (3.7, 6.8), (8.0, 5.2), (8.6, 3.6), (7.9, 0.6),
         (0.0, 0.4), (0.6, 2.6), (4.8, 2.7), (5.1, 3.3), (0.6, 4.8), (0.0, 6.2)],
    ], []),
    "U": ([
        [(0.0, 10.1), (3.0, 9.9), (3.1, 3.6), (3.6, 3.1), (4.4, 3.1), (4.9, 3.6), (4.9, 9.8), (7.9, 10.1),
         (7.6, 1.6), (6.4, 0.1), (1.5, 0.0), (0.3, 1.4)],
    ], []),
    "P": ([
        [(0.0, 0.0), (0.2, 10.0), (3.4, 10.1), (3.2, 0.2)],
        [(0.2, 10.0), (6.0, 10.3), (7.4, 8.6), (7.0, 4.8), (5.6, 3.7), (0.2, 3.6)],
    ], [
        [(3.3, 8.5), (5.1, 8.4), (5.4, 6.4), (3.3, 5.6)],
    ]),
    "E": ([
        [(0.0, 0.2), (0.4, 10.0), (3.2, 9.9), (3.0, 0.0)],
        [(0.4, 10.0), (6.6, 10.2), (6.3, 7.9), (0.4, 7.6)],
        [(0.4, 6.3), (5.9, 6.5), (5.6, 4.0), (0.4, 3.9)],
        [(0.0, 0.2), (6.9, 0.0), (7.1, 2.5), (0.2, 2.7)],
    ], []),
    "R": ([
        [(0.0, 0.0), (0.3, 10.1), (3.3, 10.0), (3.1, 0.2)],
        [(0.3, 10.1), (6.1, 10.2), (7.4, 8.7), (7.0, 5.4), (5.6, 4.3), (0.3, 4.2)],
        [(3.4, 4.6), (5.6, 5.1), (7.9, 0.3), (4.7, 0.0)],
    ], [
        [(3.3, 8.6), (5.0, 8.5), (5.2, 6.7), (3.3, 6.0)],
    ]),
    "M": ([
        # wie auf Marios Mütze: spitze Spitzen, breite Beine, Füße senkrecht zur Beinrichtung abgeschnitten
        [(0.0, 0.0), (3.96, 10.0), (6.82, 5.0), (9.68, 10.0), (13.64, 0.0),
         (10.22, -1.12), (8.64, 2.88), (6.82, -0.3), (5.0, 2.88), (3.42, -1.12)],
    ], []),
    "A": ([
        [(0.0, 0.0), (2.6, 10.1), (5.9, 10.2), (8.5, 0.2), (5.6, 0.0), (5.3, 1.7), (3.2, 1.8), (2.9, 0.1)],
    ], [
        [(3.5, 3.5), (4.3, 7.6), (5.2, 3.5)],
    ]),
    "I": ([
        [(0.0, 0.2), (0.4, 10.1), (3.3, 10.0), (3.0, 0.0)],
    ], []),
    "O": ([
        [(1.0, 1.0), (0.0, 5.4), (1.4, 9.2), (4.9, 10.3), (8.2, 9.0), (9.2, 5.0), (7.8, 1.0), (4.3, -0.1)],
    ], [
        [(3.7, 3.6), (3.3, 6.0), (4.7, 7.1), (6.1, 6.0), (5.8, 3.7)],
    ]),
}

TEXT = "SUPERMARIO"
ROTS = [7, -5, 4, -6, 5, -6, 4, -5, 6, -4]
DYS = [0.45, -0.35, 0.25, -0.4, 0.35, -0.25, 0.4, -0.3, 0.25, -0.35]   # in Einheiten der Höhe 10
XSQUEEZE = 0.88               # Buchstaben etwas schmaler, damit sie höher werden
SIZES = [1.0, 0.95, 1.0, 0.95, 1.0, 1.04, 0.97, 1.0, 0.95, 1.04]


def ccw(p):
    p = np.asarray(p, float)
    a = np.sum(p[:, 0] * np.roll(p[:, 1], -1) - np.roll(p[:, 0], -1) * p[:, 1])
    return p if a > 0 else p[::-1]


def glyph(ch):
    outers, holes = GLYPHS[ch]
    cs = CrossSection()
    for o in outers:
        cs = cs + CrossSection([ccw(o)])
    for h in holes:
        cs = cs - CrossSection([ccw(h)])
    return cs


def make_text(scale):
    placed, prev, prev_right = [], None, 0.0
    for i, ch in enumerate(TEXT):
        cs = glyph(ch)
        b = cs.bounds()
        cs = cs.translate((-(b[0] + b[2]) / 2, -(b[1] + b[3]) / 2))
        s = scale * SIZES[i]
        cs = cs.scale((s * XSQUEEZE, s)).rotate(ROTS[i]).translate((0, DYS[i] * scale))
        b = cs.bounds()
        if prev is None:
            shift = -b[0]
        else:
            lo, hi = prev_right - b[2], prev_right - b[0] + GAP + 0.01
            grown = prev.offset(GAP, JoinType.Round)
            for _ in range(40):
                mid = (lo + hi) / 2
                if (grown ^ cs.translate((mid, 0))).area() > 1e-6:
                    lo = mid
                else:
                    hi = mid
            shift = hi
        cs = cs.translate((shift, 0))
        placed.append(cs)
        prev, prev_right = cs, cs.bounds()[2]
    return placed, prev_right - placed[0].bounds()[0]


def main():
    src, out = sys.argv[1], sys.argv[2]
    old = trimesh.load(src)
    base = Manifold(Mesh(vert_properties=np.asarray(old.vertices, np.float32),
                         tri_verts=np.asarray(old.faces, np.uint32)))
    # alten Ring vermessen: alles oberhalb der Platte rechts der alten Schrift
    above = base.trim_by_plane((0, 0, 1), PLATE_TOP + 0.05).project()
    old_ring = above ^ CrossSection.square((40, 40)).translate((29.5, -20))
    ob = old_ring.bounds()
    inner_old = [q for q in old_ring.to_polygons() if np.sum(q[:, 0] * np.roll(q[:, 1], -1) - np.roll(q[:, 0], -1) * q[:, 1]) < 0]
    iq = inner_old[0]
    ring_w = ((ob[2] - ob[0]) - (iq[:, 0].max() - iq[:, 0].min())) / 2
    # neuer Ring: rechter Rand bleibt, wo er war; Breite wie beim alten
    r_out = RING_D / 2
    centre = (ob[2] - r_out, (ob[1] + ob[3]) / 2)
    ring = (CrossSection.circle(r_out, 128) - CrossSection.circle(r_out - ring_w, 128)).translate(centre)
    x1 = centre[0] - r_out - RING_TEXT_GAP
    print(f"Ring alt {ob[2] - ob[0]:.1f} mm, neu {RING_D:.1f} mm, Breite {ring_w:.2f} mm; Schrift bis x = {x1:.1f}")
    # alles oberhalb der Platte weg (alte Schrift und alter Ring)
    base = base - Manifold.cube((110, 30, 5)).translate((-55, -15, PLATE_TOP))

    lo, hi = 0.3, 3.0
    for _ in range(30):
        mid = (lo + hi) / 2
        if make_text(mid)[1] > x1 - X0:
            hi = mid
        else:
            lo = mid
    placed, _ = make_text(lo)
    allb = np.array([c.bounds() for c in placed])
    dx = X0 - allb[:, 0].min()
    dy = -(allb[:, 1].min() + allb[:, 3].max()) / 2
    placed = [c.translate((dx, dy)) for c in placed]
    allb = np.array([c.bounds() for c in placed])
    print(f"Buchstabenhöhe {10 * lo:.2f} mm, Zeile {allb[:, 0].min():.2f}..{allb[:, 2].max():.2f} x "
          f"{allb[:, 1].min():.2f}..{allb[:, 3].max():.2f} mm")

    # M wie auf Marios Mütze mittig in den Ring, so groß wie es mit RING_GAP Abstand passt
    inner = CrossSection([ccw(q) for q in ring.to_polygons() if np.sum(q[:, 0] * np.roll(q[:, 1], -1) - np.roll(q[:, 0], -1) * q[:, 1]) < 0])
    ib = inner.bounds()
    room = inner.offset(-RING_GAP, JoinType.Round)
    mg = glyph("M")
    b = mg.bounds()
    mg = mg.translate((-(b[0] + b[2]) / 2, -(b[1] + b[3]) / 2))
    lo_s, hi_s = 0.1, 2.0
    for _ in range(30):
        mid = (lo_s + hi_s) / 2
        if (mg.scale((mid, mid)).translate(centre) - room).area() > 1e-6:
            hi_s = mid
        else:
            lo_s = mid
    ring_m = mg.scale((lo_s, lo_s)).translate(centre)
    rb_ = ring_m.bounds()
    print(f"M im Ring: {rb_[2] - rb_[0]:.1f} x {rb_[3] - rb_[1]:.1f} mm, Innendurchmesser Ring {ib[2] - ib[0]:.1f} mm")

    body = base
    for cs in placed + [ring_m, ring]:
        lower = cs.extrude(TOP - 0.2 - (PLATE_TOP - 0.1)).translate((0, 0, PLATE_TOP - 0.1))
        upper = cs.offset(-0.25, JoinType.Round).extrude(0.2).translate((0, 0, TOP - 0.2))
        body = body + lower + upper
    m = body.to_mesh()
    res = trimesh.Trimesh(np.asarray(m.vert_properties)[:, :3], np.asarray(m.tri_verts), process=True)
    print("geschlossen", res.is_watertight, "Maße", res.bounds.round(2).tolist())
    # kleinste Strichstärke und kleinster Innenraum: was verschwindet beim Schrumpfen?
    for d in (0.4, 0.5, 0.6):
        thin = [TEXT[i] for i, c in enumerate(placed) if c.offset(-d, JoinType.Round).offset(d, JoinType.Round).area() < 0.97 * c.area()]
        print(f"Stellen schmaler als {2 * d:.1f} mm in:", thin or "keine")
    for i, c in enumerate(placed):
        b = c.bounds()
        box = CrossSection.square((b[2] - b[0] + 2, b[3] - b[1] + 2)).translate((b[0] - 1, b[1] - 1))
        holes = box - c
        # Löcher = Teile von holes, die den Rand nicht berühren
        for part in holes.decompose():
            pb = part.bounds()
            if pb[0] > b[0] - 0.5 and pb[2] < b[2] + 0.5 and pb[1] > b[1] - 0.5 and pb[3] < b[3] + 0.5:
                w = 0.0
                for d in np.arange(0.05, 2, 0.05):
                    if part.offset(-d, JoinType.Round).area() < 1e-6:
                        w = 2 * d
                        break
                print(f"Innenraum in {TEXT[i]}: etwa {w:.1f} mm breit")
    res.export(out)
    if len(sys.argv) > 3:
        preview(placed + [ring_m], ring, base, sys.argv[3])


def preview(placed, ring, base, png):
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    from matplotlib.patches import Polygon
    logo = ["#049cd8", "#fbd000", "#e52521", "#43b047", "#fbd000", "#e52521", "#43b047", "#fbd000", "#049cd8", "#43b047", "#e52521"]
    sl = base.slice(PLATE_TOP - 0.05)
    fig, ax = plt.subplots(figsize=(10, 2.6))
    for poly in sl.to_polygons():
        a = np.sum(poly[:, 0] * np.roll(poly[:, 1], -1) - np.roll(poly[:, 0], -1) * poly[:, 1])
        ax.add_patch(Polygon(poly, fc="#151515" if a > 0 else "#e9e6df", ec="none", zorder=1 if a > 0 else 1.5))
    # to_polygons liefert Außenkonturen gegen und Löcher im Uhrzeigersinn: Löcher schwarz darüber
    for k, (c, col) in enumerate([(ring, "#fbd000")] + list(zip(placed, logo))):
        z = 2 if k == 0 else 4      # Ring zuerst, sein Innenraum darf das M im Ring nicht verdecken
        for poly in c.to_polygons():
            a = np.sum(poly[:, 0] * np.roll(poly[:, 1], -1) - np.roll(poly[:, 0], -1) * poly[:, 1])
            ax.add_patch(Polygon(poly, fc=col if a > 0 else "#151515", ec="none", zorder=z + (1 if a < 0 else 0)))
    rb = np.array([p for poly in sl.to_polygons() for p in poly])
    ax.set_xlim(rb[:, 0].min() - 1, rb[:, 0].max() + 1)
    ax.set_ylim(rb[:, 1].min() - 1, rb[:, 1].max() + 1)
    ax.set_aspect("equal")
    ax.axis("off")
    plt.tight_layout()
    plt.savefig(png, dpi=140, facecolor="#e9e6df")


if __name__ == "__main__":
    main()
