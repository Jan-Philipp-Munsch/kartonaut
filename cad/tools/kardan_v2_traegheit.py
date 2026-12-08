"""Kardan v2: Trägheit und Servomoment je nach Drehpunkt, für alle Flugphasen (06.12.2026)

    python cad/tools/kardan_v2_traegheit.py        # schreibt docs/img/cad/kardan_v2_traegheit.png

Frage von Jan: Der Drehpunkt in der Mitte des Stapels hilft nur, solange beide Motoren drin sind. Was ist mit nur einem
Motor (Hüpfer, nach dem Wechsel, Landung), und reichen die W5652H für ein großes Trägheitsmoment?

Schwenkende Teile (z = 0 Düse des unteren Motors), Punkt- oder Zylindermassen [Annahmen, nichts davon gewogen]:
  Motor TSP E12/E20 voll 64 g (cad/params.py), leere Hülse 36 g (Motorwechsel-Notiz), Ø 24 × 95.
  Magazinrohr mit Kolben, Klinken, Hitzeschild, Feder: 30 g, gleichmäßig über z 0…205, r 16.
  Kurzes Motorrohr (Hüpfer, Erstflug): 8 g, z 0 bis 10 mm über den Drehpunkt.
  Drossel (cad/throttle_plate.py, 29 g): Scheibe 12,3 g bei z −16, Servo, Träger und Welle 16,7 g bei z 10; beide 15 mm
  neben der Achse. Innenrahmen 10 g als Ring r 25 am Drehpunkt (schwenkt nur um eine Achse mit, hier immer gezählt).
  Servos fest am Rumpf (Vorschlag), schwenken nicht mit.

Moment am Kardan (um die Achse):
  dynamisch  I · α, α = 500 rad/s² (Lauf 1 von E02: bis 430 °/s, Anstieg 14–20 ms)
  statisch   m · a · d · sin 8°  (Schwerpunkt der schwenkenden Teile d vom Drehpunkt; a = 40 m/s² Schub/Masse in der
             Schubspitze, wirkt wie eine Schwerkraft im Rumpf)
  Drossel    1 N Querkraft an der Scheibe × (h + 16 mm) [Annahme], nur wenn die Drossel dran ist
Servo W5652H: 4,8 kg·cm bei 8,4 V, am 2S ~4,3 kg·cm = 0,42 N·m Blockiermoment, am Kardan × Übersetzung (E02: 3,2)."""
import math
import sys
from pathlib import Path
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

sys.stdout.reconfigure(encoding="utf-8", errors="replace")
ALPHA, ACC, TILT = 500.0, 40.0, math.radians(8.0)
F_THR = 1.0
SERVO_STALL = 0.42          # N·m am 2S
H_NOW = 43.0
OUT = Path(__file__).resolve().parents[2] / "docs" / "img" / "cad" / "kardan_v2_traegheit.png"


def cyl(m, z0, z1, r):            # Vollzylinder (Motor) bzw. Hülle: (Masse, Schwerpunkt z, Eigenträgheit quer um den Schwerpunkt)
    L = z1 - z0
    return m, (z0 + z1) / 2, m * (r * r / 4 + L * L / 12)


def shell(m, z0, z1, r):
    L = z1 - z0
    return m, (z0 + z1) / 2, m * (r * r / 2 + L * L / 12)


def point(m, z, r=0.0):
    return m, z, m * r * r


def throttle():
    return [point(12.3, -16.0, 15.0), point(16.7, 10.0, 15.0)]


def parts(case, h):
    full, empty = 64.0, 36.0
    ring = [shell(10.0, h - 5, h + 5, 25.0)]
    if case == "aufstieg":
        return [cyl(full, 0, 95, 12), cyl(full, 105, 200, 12), shell(30, 0, 205, 16)] + throttle() + ring
    if case == "landung":
        return [cyl(full, 0, 95, 12), shell(30, 0, 205, 16)] + throttle() + ring
    if case == "landung_leer":
        return [cyl(empty, 0, 95, 12), shell(30, 0, 205, 16)] + throttle() + ring
    if case == "huepfer":
        return [cyl(full, 0, 95, 12), shell(8, 0, max(95, h + 10), 13.7)] + throttle() + ring
    if case == "erstflug":
        return [cyl(full, 0, 95, 12), shell(8, 0, max(95, h + 10), 13.7)] + ring
    raise ValueError(case)


def loads(case, h):
    P = parts(case, h)
    m = sum(p[0] for p in P) * 1e-3
    zc = sum(p[0] * p[1] for p in P) / sum(p[0] for p in P)
    I = sum(p[2] + p[0] * (p[1] - h) ** 2 for p in P) * 1e-9          # kg m²
    d = abs(zc - h) * 1e-3
    dyn = I * ALPHA
    stat = m * ACC * d * math.sin(TILT)
    thr = F_THR * (h + 16) * 1e-3 if case not in ("erstflug",) else 0.0
    return I, dyn, stat, thr, zc


CASES = [("aufstieg", "Aufstieg: 2 Motoren voll", "#f47230", "-"),
         ("landung", "Landung: 1 Motor voll (nach dem Wechsel)", "#257de0", "-"),
         ("landung_leer", "Landung, Brennschluss: leere Hülse", "#257de0", (0, (4, 3))),
         ("huepfer", "Hüpfer: 1 Motor, kurzes Rohr + Drossel", "#2ca02c", "-"),
         ("erstflug", "Erstflug: 1 Motor, kurzes Rohr, ohne Drossel", "#666666", (0, (1, 2)))]
H = np.arange(30, 131, 1.0)
R = {k: np.array([loads(k, h) for h in H]) for k, _, _, _ in CASES}
for k, n, _, _ in CASES:
    zc = loads(k, 60)[4]
    row = "  ".join(f"h={h:3.0f}: I={loads(k, h)[0] * 1e4:4.1f}e-4  M={sum(loads(k, h)[1:4]):4.2f}" for h in (43, 60, 80, 105))
    print(f"{n:46s} Schwerpunkt {zc:5.1f} mm | {row}")

INK, INK2, GRID = "#191919", "#666666", "#e6e6e6"
plt.rcParams.update({"font.family": "DejaVu Sans", "font.size": 10})
fig, (ax, bx) = plt.subplots(1, 2, figsize=(13, 5.4))
for a in (ax, bx):
    a.spines[["top", "right"]].set_visible(False)
    a.spines[["left", "bottom"]].set_color(INK2)
    a.tick_params(colors=INK2)
    a.grid(color=GRID, lw=0.8)
    a.set_axisbelow(True)
    a.set_xlim(30, 130)
    for x, lab in ((H_NOW, "heute"), (105, "Stapelmitte")):
        a.axvline(x, color=INK2, lw=0.8, ls=":")
    a.axvspan(70, 85, color="#257de0", alpha=0.08)
    a.set_xlabel("Höhe des Kardanpunkts über der Düse des unteren Motors [mm]", color=INK)
for k, n, c, ls in CASES:
    ax.plot(H, R[k][:, 0] * 1e4, color=c, lw=2 if ls == "-" else 1.4, ls=ls, label=n)
    bx.plot(H, R[k][:, 1:4].sum(axis=1), color=c, lw=2 if ls == "-" else 1.4, ls=ls)
ax.set_ylabel("Trägheitsmoment um den Drehpunkt [10⁻⁴ kg·m²]", color=INK)
ax.set_title("Schwenkende Masse: Trägheit je Flugphase", color=INK, loc="left", fontsize=11)
ax.set_ylim(0, 22)
ax.text(H_NOW + 1, 21.5, "heute", fontsize=8.5, color=INK2, va="top")
ax.text(106, 21.5, "Stapel-\nmitte", fontsize=8.5, color=INK2, va="top")
ax.text(77.5, 21.5, "Kompromiss", fontsize=8.5, color=INK, va="top", ha="center")
ax.legend(frameon=False, fontsize=8.3, loc="upper left", bbox_to_anchor=(0.0, 0.9), labelcolor=INK)

for ratio, ls in ((3.2, "--"), (5.0, "-.")):
    lim = 0.5 * SERVO_STALL * ratio
    bx.axhline(lim, color=INK, lw=0.9, ls=ls)
    bx.text(31, lim + 0.01, f"halbes Blockiermoment W5652H bei Übersetzung {ratio:.1f}".replace(".", ","),
            fontsize=8.3, color=INK, va="bottom")
bx.set_ylim(0, 1.25)
bx.set_ylabel("Spitzenmoment am Kardan [N·m]", color=INK)
bx.set_title("Was der Servo stemmen muss (Beschleunigen + Halten + Drossel)", color=INK, loc="left", fontsize=11)
fig.text(0.01, 0.01, "Annahmen: Motor voll 64 g, Hülse 36 g, Magazin 30 g, Drossel 29 g, Innenrahmen 10 g; α = 500 rad/s² (E02 Lauf 1), "
         "Halten bei 8° und 40 m/s² Schubbeschleunigung, 1 N Querkraft an der Drosselscheibe.\nServos fest am Rumpf. "
         "Blockiermoment W5652H am 2S ≈ 0,42 N·m (4,3 kg·cm); Dauerlast besser unter einem Viertel davon (Erwärmung, E02).",
         fontsize=7.5, color=INK2)
fig.tight_layout(rect=(0, 0.07, 1, 1))
fig.savefig(OUT, dpi=150)
print("ok", OUT)
