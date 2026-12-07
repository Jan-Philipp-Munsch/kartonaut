"""Ablaufbild für den Plan der neuen Bauanleitung (Stand 3): Kapitel in Bauordnung, Abhängigkeiten.

Run:  python docs/bauanleitung/plan_ablauf.py   ->  docs/img/bauanleitung/plan_ablauf.png
"""
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch

OUT = Path(__file__).resolve().parents[1] / "img" / "bauanleitung" / "plan_ablauf.png"

PHASE = {"vor": "#dbe9f6", "bau": "#f6e7d0", "pruef": "#dff0d8", "flug": "#f2dede", "ext": "#eeeeee"}
EDGE = {"vor": "#2c6aa0", "bau": "#9a6a1f", "pruef": "#3c763d", "flug": "#a94442", "ext": "#888888"}

# (key, x, y, text, phase)
BOX = [
    ("teile", 0, 4, "1  Teile und Werkzeug\nKaufen · Drucken · Vorhanden", "vor"),
    ("druck", 1, 4, "2  Drucken\nKuppler-Probering zuerst", "vor"),
    ("mess", 2, 4, "3  Messen und wiegen\nKuppler · Servo · Rohr", "vor"),
    ("rumpf", 0, 3, "4  Rumpf vorbereiten\nLinie 0° · Rohr A (K2) · B · C", "bau"),
    ("kardan", 1, 3, "5  Kardan v2 bauen\nNacharbeit · Drähte · Servos", "bau"),
    ("j1", 2, 3, "6  Stoß J1 und Kardan\nin Rohr A", "bau"),
    ("schlitten", 0, 2, "7  Avionik-Schlitten\nGPS · Akkus · Platine · LoRa", "bau"),
    ("bergung", 1, 2, "8  Bergung\nCO₂-Modul · Schirm · Rohr C", "bau"),
    ("tisch", 2, 2, "9  Am Tisch in Betrieb\nServofenster · Kennlinie", "pruef"),
    ("wiegen", 0, 1, "10  Wiegen, Schwerpunkt\nConfig.h", "pruef"),
    ("boden", 1, 1, "11  Bodentests\nCO₂ 3× · Funk · Baro", "pruef"),
    ("flug", 2, 1, "12  Wartung und\nFlugvorbereitung", "flug"),
    ("platine", -1.0, 2.5, "Platine rev B1\nLöten + Inbetriebnahme\n(eigene Anleitung)", "ext"),
]
ARROWS = [("teile", "druck"), ("druck", "mess"), ("mess", "rumpf"), ("rumpf", "kardan"), ("kardan", "j1"),
          ("j1", "schlitten"), ("schlitten", "bergung"), ("bergung", "tisch"), ("tisch", "wiegen"),
          ("wiegen", "boden"), ("boden", "flug"), ("platine", "schlitten")]

SX = 1.7
W, H = 1.5, 0.66
pos = {k: (x * SX, y) for k, x, y, *_ in BOX}

fig, ax = plt.subplots(figsize=(12, 6.6))
for k, x, y, txt, ph in BOX:
    cx, cy = pos[k]
    ax.add_patch(FancyBboxPatch((cx - W / 2, cy - H / 2), W, H, boxstyle="round,pad=0.02,rounding_size=0.06",
                                fc=PHASE[ph], ec=EDGE[ph], lw=1.6, ls="--" if ph == "ext" else "-"))
    ax.text(cx, cy, txt, ha="center", va="center", fontsize=9.2)


def edge_point(a, b):
    """Punkt am Rand von Box a in Richtung b."""
    (ax_, ay), (bx, by) = pos[a], pos[b]
    dx, dy = bx - ax_, by - ay
    s = min((W / 2 + 0.03) / abs(dx) if dx else 1e9, (H / 2 + 0.03) / abs(dy) if dy else 1e9)
    return ax_ + dx * s, ay + dy * s


for a, b in ARROWS:
    p0, p1 = edge_point(a, b), edge_point(b, a)
    ext = a == "platine"
    ax.annotate("", xy=p1, xytext=p0, arrowprops=dict(arrowstyle="-|>", color="#888" if ext else "#444",
                                                       lw=1.2, ls="--" if ext else "-", shrinkA=0, shrinkB=0,
                                                       connectionstyle="arc3,rad=0.0"))

# Tore (was vorher entschieden oder da sein muss)
ax.text(1 * SX, 4.45, "Tor: passender Kuppler-Ring → Scheibe, Schraubring", ha="center", fontsize=8, color="#a94442")
ax.text(1 * SX, 3.45, "Rohr A: Variante (b), altes Rohr 125 mm", ha="center", fontsize=8, color="#a94442")
ax.text(0.0, 2.45, "Tor: Schalterbrett-Teile da", ha="center", fontsize=8, color="#a94442")

for i, (ph, lab) in enumerate([("vor", "vorbereiten"), ("bau", "bauen"), ("pruef", "prüfen"), ("flug", "fliegen"),
                               ("ext", "andere Anleitung")]):
    ax.add_patch(FancyBboxPatch((i * 1.25 - 1.6, 0.28), 0.22, 0.14, boxstyle="round,pad=0.01", fc=PHASE[ph], ec=EDGE[ph]))
    ax.text(i * 1.25 - 1.32, 0.35, lab, va="center", fontsize=8.5)

ax.set_xlim(-2.55, 2 * SX + 0.85)
ax.set_ylim(0.15, 4.6)
ax.set_aspect("equal")
ax.axis("off")
ax.set_title("Neue Bauanleitung Kartonaut 1 (Stand 3, Kardan v2): Kapitel in Bauordnung", fontsize=12)
OUT.parent.mkdir(parents=True, exist_ok=True)
fig.savefig(OUT, dpi=130, bbox_inches="tight")
print(OUT)
