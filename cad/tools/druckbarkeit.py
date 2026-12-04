"""Druckbarkeit der Druckteile grob prüfen: Bettfläche und Überhänge je Drucklage, Bild für den Schlitten.

    python cad/tools/druckbarkeit.py                         # alle STL in cad/export/modular und proberinge
    python cad/tools/druckbarkeit.py pfad/teil.stl ...

Überhang = Unterseite steiler als 45° zur Senkrechten, die nicht auf dem Bett liegt (da braucht der Slicer Stützen oder
eine Brücke). Lagen: Teil wie konstruiert (+z oben), gedreht (−z oben), auf der Seite (±x, ±y). Das Bild
`docs/img/cad/schlitten_drucklage.png` zeigt den Schlitten mit Spant in den beiden sinnvollen Lagen.
"""
import struct
import sys
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[2]
LAGEN = {"wie konstruiert": np.eye(3), "gedreht": np.diag([1, -1, -1]),
         "auf +x": np.array([[0, 0, -1], [0, 1, 0], [1, 0, 0]]), "auf -x": np.array([[0, 0, 1], [0, 1, 0], [-1, 0, 0]]),
         "auf +y": np.array([[1, 0, 0], [0, 0, -1], [0, 1, 0]]), "auf -y": np.array([[1, 0, 0], [0, 0, 1], [0, -1, 0]])}


def load(p):
    b = Path(p).read_bytes()
    if b[:5] == b"solid" and b"facet" in b[:300]:
        v = [list(map(float, ln.split()[1:])) for ln in b.decode().splitlines() if ln.strip().startswith("vertex")]
        return np.array(v).reshape(-1, 3, 3)
    n = struct.unpack("<I", b[80:84])[0]
    a = np.frombuffer(b[84:84 + n * 50], dtype=np.dtype([("n", "<3f4"), ("v", "<9f4"), ("a", "<u2")]))
    return a["v"].reshape(-1, 3, 3).astype(float)


def faces(tri, rot):
    t = tri @ rot.T
    t[:, :, 2] -= t[:, :, 2].min()
    n = np.cross(t[:, 1] - t[:, 0], t[:, 2] - t[:, 0])
    a = np.linalg.norm(n, axis=1)
    nz = n[:, 2] / np.maximum(a, 1e-12)
    zc = t[:, :, 2].mean(1)
    bed = (nz < -0.99) & (zc < 0.05)
    over = (nz < -0.7072) & ~bed
    return t, a / 2, bed, over


def report(paths):
    for p in paths:
        tri = load(p)
        size = tri.reshape(-1, 3).max(0) - tri.reshape(-1, 3).min(0)
        print(f"\n{Path(p).name}: {size[0]:.1f} × {size[1]:.1f} × {size[2]:.1f} mm")
        for k, m in LAGEN.items():
            t, a, bed, over = faces(tri, m)
            print(f"  {k:16s} Bett {a[bed].sum() / 100:5.1f} cm²   Überhang {a[over].sum() / 100:5.1f} cm²   "
                  f"Höhe {t[:, :, 2].max():5.1f} mm")


def picture(stl, out):
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    from mpl_toolkits.mplot3d.art3d import Poly3DCollection
    tri = load(stl)
    fig = plt.figure(figsize=(13, 6.8))
    views = (("gedreht", "empfohlen: Zapfen C auf dem Bett,\nStützen nur vom Bett (nur unter der Spantplatte, 15 mm hoch)", 18),
             ("wie konstruiert", "nicht so: Trägerende auf dem Bett,\nZapfenring B hängt 126 mm über dem Bett in der Luft", -18))
    for i, (lage, title, elev) in enumerate(views):
        t, a, bed, over = faces(tri, LAGEN[lage])
        col = np.where(over[:, None], [[0.85, 0.15, 0.1, 1.0]], [[0.62, 0.66, 0.72, 0.35]])
        order = np.argsort(over)
        ax = fig.add_subplot(1, 2, i + 1, projection="3d")
        ax.add_collection3d(Poly3DCollection(t[order], facecolors=col[order], edgecolors="none"))
        ax.set_xlim(-45, 45); ax.set_ylim(-45, 45); ax.set_zlim(0, 170)
        ax.set_box_aspect((90, 90, 170))
        ax.view_init(elev=elev, azim=35)
        ax.set_title(f"{title}\nrot: Überhang > 45°, {a[over].sum() / 100:.0f} cm²", fontsize=10)
        ax.set_axis_off()
    fig.suptitle("Schlitten mit Spant: Drucklage", fontsize=13)
    fig.tight_layout()
    fig.savefig(out, dpi=110)
    print(out)


if __name__ == "__main__":
    args = sys.argv[1:] or sorted(str(p) for d in ("modular", "proberinge") for p in (ROOT / "cad" / "export" / d).glob("*.stl"))
    report(args)
    if not sys.argv[1:]:
        picture(ROOT / "cad" / "export" / "modular" / "Schlitten_mit_Spant.stl", ROOT / "docs" / "img" / "cad" / "schlitten_drucklage.png")
