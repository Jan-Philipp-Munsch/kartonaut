"""Proberinge für die Passung der Zapfen im Papprohr (Schlitten mit Spant, Zapfen B und C).

Der Zapfen ist mit Ø 72,1 konstruiert (gemessenes Rohr innen 72,5 minus 0,4, `modular_params.SPIGOT_OD`).
Die ersten drei Proberinge (Nov. 2026) waren im Rohr alle zu klein. Diese Reihe geht darüber hinaus; jeder Ring
trägt seinen Außendurchmesser als Prägung auf einer Lasche innen.

    python cad/proberinge.py                      # Ø 72,4 / 72,6 / 72,8
    python cad/proberinge.py 72.5 72.7 72.9       # eigene Reihe

Drucken wie den Schlitten (PETG, 3 Wände, Ring flach auf dem Bett, keine Stützen). Passend ist der Ring, der sich mit
leichtem Druck ins Rohr schieben lässt und nicht wackelt. Den Durchmesser dann in `modular_params.py` eintragen
(SPIGOT_OD) und `MS_CONFIG=erstflug python cad/modular.py` neu laufen lassen.
"""
import sys
from pathlib import Path

import cadquery as cq

OUT = Path(__file__).resolve().parent / "export" / "proberinge"
WALL = 2.0       # wie SPIGOT_WALL
HEIGHT = 8.0
TAB = (16.0, 9.0)  # Lasche innen für die Prägung (Breite tangential, Tiefe radial)
TEXT_H, TEXT_DEPTH = 5.0, 0.6


def ring(od):
    r_out, r_in = od / 2, od / 2 - WALL
    body = cq.Workplane("XY").circle(r_out).circle(r_in).extrude(HEIGHT)
    tab = (cq.Workplane("XY").center(0, r_in - TAB[1] / 2 + 0.5).rect(TAB[0], TAB[1]).extrude(HEIGHT / 2)
           .intersect(cq.Workplane("XY").circle(r_in + 0.5).extrude(HEIGHT)))
    body = body.union(tab)
    label = (cq.Workplane("XY").workplane(offset=HEIGHT / 2 - TEXT_DEPTH)
             .center(0, r_in - TAB[1] / 2 - 0.3)
             .text(f"{od:.1f}", TEXT_H, TEXT_DEPTH + 0.1, kind="bold", halign="center", valign="center"))
    return body.cut(label)


def main(sizes):
    OUT.mkdir(parents=True, exist_ok=True)
    for od in sizes:
        path = OUT / f"Probering_Zapfen_D{od:.1f}.stl".replace(".", "-", 1)
        cq.exporters.export(ring(od), str(path))
        print(path.relative_to(Path.cwd()) if path.is_relative_to(Path.cwd()) else path)


if __name__ == "__main__":
    main([float(a.replace(",", ".")) for a in sys.argv[1:]] or [72.4, 72.6, 72.8])
