"""Proberinge für die Passungen der Druckteile im Papprohr und im Kuppler.

Zapfen (Schlitten mit Spant, Zapfen B und C) im Rohr: konstruiert war Ø 72,1 (gemessenes Rohr innen 72,5 minus 0,4,
`modular_params.SPIGOT_OD`). Die ersten drei Proberinge (Nov. 2026) waren im Rohr alle zu klein.
Ergebnis [Jan 04.12.2026]: Zapfen Ø 72,4 passt perfekt (72,6 zu stramm, 72,1 zu klein); als SPIGOT_OD = 72.4
eingetragen und der Schlitten damit neu exportiert. Das ist das konstruierte Maß, das der Drucker so ausgibt,
dass es sitzt.

Kuppler (Schraubring J1 Ø 69,8 und untere Scheibe Ø 69,6) im halben Klima-Kuppler: die Teile gehen vom Nennmaß innen
70,2 aus, gemessen ist es nicht. Der Schraubring wird eingeklebt (0,2 mm Spalt gewollt), die Scheibe sitzt lose.
Der Schlitten braucht das Kupplermaß nicht. Jan hält 70,0 für richtig; COUPLER_ID steht seit 07.12.2026 vorläufig auf
70,0 (Scheibe und Schraubring vorab exportiert), entschieden wird mit den Kuppler-Proberingen K69.8, K70.0 und K70.2.
Die erste Reihe 69,4/69,6/69,8 lag zu tief (beim Zapfen passte 0,1 unter dem gemessenen Maß) und ist gelöscht.

Jeder Ring trägt sein Maß als Prägung auf einer Lasche innen, Kupplerringe zusätzlich ein „K“.

    python cad/proberinge.py                          # erster Tipp: Zapfen Ø 72,6 und Kuppler Ø 70,3 (04.12.2026)
    python cad/proberinge.py kuppler 69.8 70.0 70.2   # Kuppler-Reihe (07.12.2026), steht noch aus
    python cad/proberinge.py zapfen 72.4 72.6 72.8    # eigene Reihe
    python cad/proberinge.py kuppler 70.1 70.3

Warum 72,6 und 70,3: Ø 72,1 (0,4 unter dem Rohr) war deutlich zu klein, der Drucker gibt Außenmaße offenbar etwas
kleiner aus, als konstruiert. Der Tipp liegt deshalb 0,1 über dem gemessenen bzw. genannten Innenmaß. Ist der
Zapfenring noch zu klein, als Nächstes 72,8; geht er nicht hinein, 72,4. Beim Kuppler entsprechend ±0,2.

Drucken wie den Schlitten (PETG, 3 Wände, Ring flach auf dem Bett, keine Stützen). Passend ist der Ring, der sich mit
leichtem Druck ins Rohr schieben lässt und nicht wackelt. Den Durchmesser dann in `modular_params.py` eintragen
(Zapfen: SPIGOT_OD; Kuppler: das Maß minus 0,4 für den Schraubring, minus 0,6 für die Scheibe) und
`MS_CONFIG=erstflug python cad/modular.py` neu laufen lassen.
"""
import sys
from pathlib import Path

import cadquery as cq

OUT = Path(__file__).resolve().parent / "export" / "proberinge"
WALL = 2.0       # wie SPIGOT_WALL
HEIGHT = 8.0
TAB = (20.0, 9.0)  # Lasche innen für die Prägung (Breite tangential, Tiefe radial)
TEXT_H, TEXT_DEPTH = 5.0, 0.6
BEST_GUESS = [("zapfen", 72.6), ("kuppler", 70.3)]


def ring(od, label):
    r_out, r_in = od / 2, od / 2 - WALL
    body = cq.Workplane("XY").circle(r_out).circle(r_in).extrude(HEIGHT)
    tab = (cq.Workplane("XY").center(0, r_in - TAB[1] / 2 + 0.5).rect(TAB[0], TAB[1]).extrude(HEIGHT / 2)
           .intersect(cq.Workplane("XY").circle(r_in + 0.5).extrude(HEIGHT)))
    body = body.union(tab)
    text = (cq.Workplane("XY").workplane(offset=HEIGHT / 2 - TEXT_DEPTH)
            .center(0, r_in - TAB[1] / 2 - 0.3)
            .text(label, TEXT_H, TEXT_DEPTH + 0.1, kind="bold", halign="center", valign="center"))
    return body.cut(text)


def main(jobs):
    OUT.mkdir(parents=True, exist_ok=True)
    for kind, od in jobs:
        name = "Zapfen" if kind == "zapfen" else "Kuppler"
        label = f"{od:.1f}" if kind == "zapfen" else f"K{od:.1f}"
        path = OUT / f"Probering_{name}_D{od:.1f}.stl".replace(".", "-", 1)
        cq.exporters.export(ring(od, label), str(path))
        print(path)


if __name__ == "__main__":
    args = sys.argv[1:]
    if args and args[0] in ("zapfen", "kuppler"):
        main([(args[0], float(a.replace(",", "."))) for a in args[1:]])
    else:
        main(BEST_GUESS)
