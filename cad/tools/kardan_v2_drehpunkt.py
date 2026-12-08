"""Kardan v2: Wo muss der Drehpunkt liegen, wenn später zwei Motoren im Magazin und die Schubdrossel mitschwenken? (06.12.2026)

    python cad/tools/kardan_v2_drehpunkt.py        # schreibt docs/img/cad/kardan_v2_drehpunkt.png

Jan, 06.12.2026: Die Drossel darf unten aus dem Rohr schauen, Rohr A kann an den Schraubpunkten des Kardans enden.
Dann begrenzt nur noch, was oberhalb der Rohrkante im Rohr schwenkt, also das obere Ende des Magazins. Gerechnet mit
der Rohrkante ROHRKANTE mm unter dem Drehpunkt (Schraubring des Außenrahmens). Zum Vergleich gestrichelt: Rohr bis
zur Düse wie heute (dann stößt unten die Drossel an).

Hüllkurven der schwenkenden Einheit (z = 0 Düse des unteren Motors, r = Abstand von der Achse):
  Drossel:  Träger, Servo und Gestänge der Schlitzscheibe z 0…23, wirksamer Radius 27,6. Abgeglichen an
            docs/Motorwechsel_und_Huepfer_2026-11-15.md (Drehpunkt 69,5: 2,7 mm Luft bei 5°, 0,5 mm bei 7°).
  1 Motor:  Motorrohr r 13,7 (Ø 24 + 2 × 1,4 Wand); reicht mindestens bis 10 mm über den Drehpunkt (Lager).
  Magazin:  r 16 (Klinken, Kolben, Hitzeschild) bis z 205 (zwei Motoren mit Kolben) bzw. 260 (Druckfeder obenauf).
Rohr A innen Ø 72,5, 1 mm Luft. Rahmen und Servos des Kardans sind hier nicht drin, sie werden für den gewählten Punkt
ausgelegt. Beide Achsen zugleich: gleicher Winkel je Achse, Gesamtkippung = acos(cos² θ)."""
import math
import sys
from pathlib import Path
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import Polygon, Rectangle

sys.stdout.reconfigure(encoding="utf-8", errors="replace")
R_TUBE = 72.5 / 2
R_OK = R_TUBE - 1.0
ROHRKANTE = 8.0            # Rohr A endet so weit unter dem Drehpunkt (Schraubring des Außenrahmens) [Annahme]
H_NOW = 43.0               # gebauter Kardan über der Düse (Lagerbohrungen z = 5 über der Grundfläche)
THR = (0.0, 23.0, 27.6)
MAG, MAG_SPRING = 205.0, 260.0
OUT = Path(__file__).resolve().parents[2] / "docs" / "img" / "cad" / "kardan_v2_drehpunkt.png"


def segs_for(case, h):
    if case == "huepfer":
        return [THR, (23.0, max(97.0, h + 10.0), 13.7)]
    top = MAG if case == "magazin" else MAG_SPRING
    return [THR, (23.0, top, 16.0)]


def amax(h, segs, edge, step=0.05):
    """Größter Kippwinkel (eine Achse durch (0, h)), bis ein Punkt oberhalb der Rohrkante die Rohrwand erreicht."""
    for th in np.arange(0.0, 30.0, step):
        t = math.radians(th)
        for z0, z1, r in segs:
            for z in np.linspace(z0, z1, 12):
                for x in (r, -r):
                    xr = x * math.cos(t) + (z - h) * math.sin(t)
                    zr = h - x * math.sin(t) + (z - h) * math.cos(t)
                    if zr >= edge and abs(xr) > R_OK:
                        return float(th)
    return 30.0


def both_axes(single):
    """Gleicher Winkel je Achse, bei dem die Gesamtkippung den Einachs-Grenzwert erreicht."""
    return math.degrees(math.acos(math.sqrt(math.cos(math.radians(single)))))


H = np.arange(30, 141, 1.0)
CASES = [("huepfer", "Hüpfer: 1 Motor + Drossel", "#257de0"),
         ("magazin", "Magazin 205 mm (2 × E12) + Drossel", "#f47230"),
         ("feder", "Magazin mit Feder obenauf, 260 mm", "#9b59b6")]
cut = {k: np.array([amax(h, segs_for(k, h), h - ROHRKANTE) for h in H]) for k, _, _ in CASES}
old = np.array([amax(h, segs_for("magazin", h), 0.0) for h in H])
for k, n, _ in CASES:
    print(f"{n:38s}" + "  ".join(f"h={h:3.0f}: {cut[k][int(h - H[0])]:4.1f}° (beide {both_axes(cut[k][int(h - H[0])]):4.1f}°)"
                                 for h in (43, 60, 80, 100, 110)))

INK, INK2, GRID = "#191919", "#666666", "#e6e6e6"
plt.rcParams.update({"font.family": "DejaVu Sans", "font.size": 10})
fig, (ax, sx) = plt.subplots(1, 2, figsize=(12.5, 5.8), gridspec_kw={"width_ratios": [2.0, 1]})
ax.spines[["top", "right"]].set_visible(False)
ax.spines[["left", "bottom"]].set_color(INK2)
ax.tick_params(colors=INK2)
ax.grid(color=GRID, lw=0.8)
ax.set_axisbelow(True)
for k, n, c in CASES[1:]:
    ax.plot(H, cut[k], color=c, lw=2, label=n + ", Rohr endet am Kardan")
ax.text(139, 19.4, "Hüpfer (1 Motor + Drossel): über 20° bei jedem Drehpunkt,\nbegrenzt nur noch durch den Kardan selbst",
        ha="right", va="top", fontsize=8.5, color="#257de0")
ax.plot(H, np.array([both_axes(v) for v in cut["magazin"]]), color="#f47230", lw=1.3, ls=(0, (4, 3)),
        label="Magazin 205, beide Achsen zugleich (je Achse)")
ax.plot(H, old, color=INK2, lw=1.2, ls=(0, (1, 2)), label="Magazin 205, Rohr bis zur Düse (bisher)")
ax.axhspan(0, 5, color="#f2f2f2", zorder=0)
ax.text(139, 4.6, "Simulation braucht ±5°", ha="right", va="top", fontsize=8.5, color=INK2)
ax.axhline(8, color=INK2, lw=0.8, ls="--")
ax.text(31, 8.2, "Ziel ±8°", ha="left", va="bottom", fontsize=8.5, color=INK2)
ax.axvspan(97, 110, color="#257de0", alpha=0.08)
ax.text(103.5, 16.9, "Mitte des\nStapels", ha="center", va="top", fontsize=8.5, color=INK)
ax.axvline(H_NOW, color=INK2, lw=0.8, ls=":")
ax.text(H_NOW + 1, 19.6, "heute\n43 mm", ha="left", va="top", fontsize=8.5, color=INK2)
ax.set_xlim(30, 140)
ax.set_ylim(0, 20)
ax.set_xlabel("Höhe des Kardanpunkts über der Düse des unteren Motors [mm]", color=INK)
ax.set_ylabel("größter Kippwinkel bis zur Rohrwand [°]", color=INK)
ax.set_title(f"Rohr A endet {ROHRKANTE:.0f} mm unter dem Drehpunkt, alles darunter schwenkt frei",
             color=INK, loc="left", fontsize=11)
ax.legend(frameon=False, fontsize=8.2, loc="upper left", bbox_to_anchor=(0.0, 0.86), labelcolor=INK)

# Skizze: Magazin 205 + Drossel bei h = 100, gekippt bis zum Anschlag
h = 100.0
segs = segs_for("magazin", h)
th = amax(h, segs, h - ROHRKANTE)
t = math.radians(th)


def tilt(x, z):
    dz = z - h
    return x * math.cos(t) + dz * math.sin(t), h - x * math.sin(t) + dz * math.cos(t)


edge = h - ROHRKANTE
for sgn in (-1, 1):
    sx.add_patch(Rectangle((sgn * R_TUBE if sgn > 0 else -R_TUBE - 1.2, edge), 1.2, 230 - edge, color="#bbbbbb"))
sx.plot([-48, -R_TUBE - 1.2], [edge, edge], color=INK2, lw=0.6, ls=":")
sx.text(-47, edge - 3, "Rohrkante", fontsize=8, va="top", color=INK2)
for (z0, z1, r), col in zip(segs, ("#257de0", "#f47230")):
    pts = [tilt(x, z) for x, z in ((-r, z0), (r, z0), (r, z1), (-r, z1))]
    sx.add_patch(Polygon(pts, closed=True, facecolor=col, alpha=0.35, edgecolor=col, lw=1.2))
px, pz = tilt(16.0, MAG)
sx.plot(px, pz, "o", color="#d62728", ms=6)
sx.plot(0, h, "o", color=INK, ms=5)
sx.text(3, h, f" Drehpunkt {h:.0f}", fontsize=8.5, va="center", color=INK)
sx.text(-6, 160, "Motor 2", ha="center", fontsize=8.5, color=INK)
sx.text(5, 50, "Motor 1", ha="center", fontsize=8.5, color=INK)
sx.text(10, 6, "Drossel", ha="center", fontsize=8.5, color=INK)
sx.set_aspect("equal")
sx.set_xlim(-50, 50)
sx.set_ylim(-8, 215)
sx.set_xticks([])
sx.set_yticks([0, 50, 100, 150, 200])
sx.tick_params(colors=INK2, labelsize=8.5)
for s in sx.spines.values():
    s.set_visible(False)
sx.set_title(f"Drehpunkt in der Stapelmitte:\n{th:.1f}° bis zur Wand (rot), unten frei", color=INK, loc="left", fontsize=10)
fig.text(0.01, 0.01, "Hüllkurven: Drossel = Schlitzscheibe (cad/throttle_plate.py), r 27,6 bis 23 mm über der Düse; Motorrohr r 13,7; "
         "Magazin r 16. Rohr A Ø 72,5 innen, 1 mm Luft, endet 8 mm unter dem Drehpunkt.\nNur die Rohrwand: Rahmen und Servos "
         "des Kardans werden für den gewählten Drehpunkt ausgelegt. „Beide Achsen“ = gleicher Winkel je Achse.", fontsize=7.5, color=INK2)
fig.tight_layout(rect=(0, 0.06, 1, 1))
fig.savefig(OUT, dpi=150)
print("ok", OUT)
