"""Wie weit kann das Motorrohr im 72,6-mm-Rohr kippen, abhängig von der Höhe des Kardanpunkts? (04.12.2026)

    python cad/tools/pivot_study.py        # schreibt docs/img/cad/kardan_drehpunkt_studie.png

Obergrenze nur aus der Rohrwand: Motorrohr Ø 33,5 (bzw. Ø 28 ohne Adapter 29→24) über die ganze Motorlänge, Rohr A
beginnt an der Düsenebene (Motor bündig, Modulbauweise), 1 mm Luft zur Wand, Rahmen begrenzen nicht. Ein Motor:
0…95 mm, zwei gestapelte E12: 0…195 mm. Hebelarm zum Schwerpunkt mit CG 260 mm über der Düse (cad/mass_stand2b.md).
Dazu die mit cad/tools/gimbal_stops.py gefundenen echten Anschläge des gebauten Kardans und des K-9 Gen 2."""
import math
from pathlib import Path
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

R_AV = 72.6 / 2 - 1.0
Z_TUBE = 0.0
CG = 260.0
PIVOT_BUILT = 41.5          # cad/modular_params.py GIMBAL_PIVOT_Z
PIVOT_K9 = 6.0              # K-9: Achsen 6 mm über der Unterkante des Motorrohrs (STEP v8)
STOPS_BUILT = (5.25, 8.25)  # symmetrisch nutzbar je Achse (Innenrahmen um x, Motorrohr um y)
STOPS_K9 = (6.25, 4.0)
OUT = Path(__file__).resolve().parents[2] / "docs" / "img" / "cad" / "kardan_drehpunkt_studie.png"


def max_angle(h, z_top, r_m=16.75):
    lim = 90.0
    for z in (Z_TUBE, z_top):
        a = abs(z - h)
        if math.hypot(a, r_m) <= R_AV:
            continue
        # a sin d + r cos d <= R  ->  d = asin(R / sqrt(a² + r²)) - atan(r / a)
        lim = min(lim, math.degrees(math.asin(R_AV / math.hypot(a, r_m)) - math.atan2(r_m, a)))
    return lim


h = np.linspace(2, 130, 400)
one = np.array([max_angle(x, 95) for x in h])
two = np.array([max_angle(x, 195) for x in h])
one28 = np.array([max_angle(x, 95, 14.0) for x in h])
two28 = np.array([max_angle(x, 195, 14.0) for x in h])
for x in (PIVOT_K9, PIVOT_BUILT, 75, 97.5):
    print(f"h={x:5.1f}: 1 Motor {max_angle(x, 95):5.1f}°  2 Motoren {max_angle(x, 195):5.1f}°  "
          f"(Ø28: {max_angle(x, 95, 14):5.1f} / {max_angle(x, 195, 14):5.1f})  Hebel {CG - x:.0f} mm")

BLUE, ORANGE, INK, INK2, GRID = "#257de0", "#f47230", "#191919", "#666666", "#e6e6e6"
plt.rcParams.update({"font.family": "DejaVu Sans", "font.size": 10})
fig, (ax, bx) = plt.subplots(1, 2, figsize=(11, 4.6), gridspec_kw={"width_ratios": [2.2, 1]})
for a in (ax, bx):
    a.spines[["top", "right"]].set_visible(False)
    a.spines[["left", "bottom"]].set_color(INK2)
    a.tick_params(colors=INK2)
    a.grid(color=GRID, lw=0.8)
    a.set_axisbelow(True)

ax.plot(h, one, color=BLUE, lw=2, label="1 × E12, Motorrohr Ø 33,5")
ax.plot(h, two, color=ORANGE, lw=2, label="2 × E12 gestapelt, Ø 33,5")
ax.plot(h, one28, color=BLUE, lw=1.2, ls=(0, (4, 3)), label="1 × E12, Rohr Ø 28 (ohne Adapter)")
ax.plot(h, two28, color=ORANGE, lw=1.2, ls=(0, (4, 3)), label="2 × E12, Rohr Ø 28")
ax.set_ylim(0, 30)
ax.set_xlim(2, 130)
ax.set_xlabel("Höhe des Kardanpunkts über der Düse [mm]", color=INK)
ax.set_ylabel("größter Kippwinkel bis zur Rohrwand [°]", color=INK)
ax.set_title("Platz im 72,6-mm-Rohr und echte Anschläge", color=INK, loc="left", fontsize=11)
for x, lab, y in [(PIVOT_K9, "K-9", 29.3), (PIVOT_BUILT, "gebaut\n41,5 mm", 18.5), (97.5, "Mitte des\nDoppelstapels", 29.3)]:
    ax.axvline(x, color=INK2, lw=0.8, ls=":")
    ax.text(x - 1.5 if x == PIVOT_BUILT else x + 1.5, y, lab, color=INK2, fontsize=8.5, va="top",
            ha="right" if x == PIVOT_BUILT else "left")
ax.scatter([PIVOT_BUILT] * 2, STOPS_BUILT, s=42, color=INK, zorder=5)
ax.scatter([PIVOT_K9] * 2, STOPS_K9, s=42, facecolor="white", edgecolor=INK, zorder=5)
ax.annotate("gebaut: Anschlag ±5,25° (x) / ±8,25° (y)\nK-9 (offen): ±6,25° / ±4,0°", (PIVOT_BUILT, 6.8), (52, 2.2),
            fontsize=8.5, color=INK, arrowprops=dict(arrowstyle="-", color=INK2, lw=0.8))
ax.legend(frameon=False, fontsize=8.5, loc="upper right", bbox_to_anchor=(1.0, 0.86), labelcolor=INK)

bx.plot(h, CG - h, color=BLUE, lw=2)
bx.set_xlim(2, 130)
bx.set_ylim(100, 270)
bx.set_xlabel("Höhe des Kardanpunkts [mm]", color=INK)
bx.set_ylabel("Hebelarm zum Schwerpunkt [mm]", color=INK)
bx.set_title("Steuermoment je Grad ∝ Hebelarm", color=INK, loc="left", fontsize=11)
for x in (PIVOT_BUILT, 69.5, 97.5):
    bx.axvline(x, color=INK2, lw=0.8, ls=":")
    bx.scatter([x], [CG - x], s=30, color=BLUE if x != 69.5 else "white", edgecolor=BLUE, zorder=5)
    bx.text(x + 3, CG - x + 4, f"{CG - x:.0f}" + (" (alt)" if x == 69.5 else ""), fontsize=8.5, color=INK)
fig.text(0.01, 0.01, "Kurven: Obergrenze nur aus der Rohrwand (Rohr A ab der Düsenebene, 1 mm Luft, Rahmen begrenzen nicht, eine Achse; "
         "diagonal je Achse ≈ Wert/√2).\nPunkte: Anschläge aus cad/tools/gimbal_stops.py. Schwerpunkt 260 mm (Massenmodell, ungewogen); "
         "„alt“ = bis 04.12.2026 angenommener Drehpunkt 69,5 mm.", fontsize=7.5, color=INK2)
fig.tight_layout(rect=(0, 0.07, 1, 1))
fig.savefig(OUT, dpi=150)
print("ok", OUT)
