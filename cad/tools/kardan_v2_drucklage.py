"""Kardan v2: Drucklage der drei Teile, so wie sie in den STLs liegen (Bild für die Bauanleitung).

Aufruf:  python cad/tools/kardan_v2_drucklage.py
Schreibt docs/img/cad/kardan_v2_drucklage.png.
"""
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent))
import cadquery as cq                       # noqa: E402
from cadquery import Vector                 # noqa: E402
import kardan_v2 as K                       # noqa: E402
import build                                # noqa: E402
import matplotlib                           # noqa: E402
matplotlib.use("Agg")
import matplotlib.pyplot as plt             # noqa: E402
import matplotlib.image as mpimg            # noqa: E402

OUT = HERE.parent.parent / "docs" / "img" / "cad" / "kardan_v2_drucklage.png"
BED = (0.30, 0.30, 0.32)


def on_bed(shape, zmin):
    """Teil wie im STL auf z = 0 legen und eine dünne Druckplatte darunter."""
    s = shape.translate(Vector(0, 0, -zmin))
    bb = s.BoundingBox()
    m = 6.0
    bed = cq.Workplane().box(bb.xlen + 2 * m, bb.ylen + 2 * m, 0.8, centered=(True, True, False)) \
        .translate((bb.center.x, bb.center.y, -0.8)).val()
    return s, bed, bb.zlen


def main():
    m = K.Model()
    rows = [("druck_aussen", m.outer, K.OR_Z[0] - K.LIP["t"], K.COL["Außenrahmen"],
             "Außenrahmen: Kragen nach unten aufs Bett"),
            ("druck_innen", m.ring, K.IR_Z[0], K.COL["Innenrahmen"],
             "Innenrahmen: Unterseite aufs Bett, Tasche B zeigt nach oben"),
            ("druck_rohr", m.tube, K.NOZZLE, K.COL["Motorrohr"],
             "Motorrohr: stehend, Düsenende unten, mit Brim")]
    outs = []
    for name, shape, zmin, col, title in rows:
        part, bed, h = on_bed(shape, zmin)
        out = build.EXPORT / "render" / f"{name}.png"
        build.render(K.manifest([("Bett", bed, BED), (name, part, col)], name), out, "kardan_print")
        outs.append((out, f"{title}\n(Höhe {h:.0f} mm)"))

    fig, axs = plt.subplots(1, 3, figsize=(13.5, 5.2))
    for ax, (f, t) in zip(axs, outs):
        ax.imshow(mpimg.imread(str(f)))
        ax.set_title(t, fontsize=10)
        ax.axis("off")
    fig.suptitle("Kardan v2 im Slicer: so aufs Bett legen (so liegen die STLs schon). PETG, ohne Stützen.", fontsize=11)
    fig.tight_layout(rect=(0, 0, 1, 0.94))
    fig.savefig(OUT, dpi=100)
    print("ok", OUT)


if __name__ == "__main__":
    main()
