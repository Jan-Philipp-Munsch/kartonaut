"""Kardan v2: Wie die Übersetzung 4–5 zustande kommt (Skizze, 06.12.2026)

    python cad/tools/kardan_v2_uebersetzung.py     # schreibt docs/img/cad/kardan_v2_uebersetzung.png

Übersetzung = a / r: a = Abstand des Kugelkopfs am Magazin von der Kippachse, senkrecht zur Stange gemessen; r = Radius
des Servohebels. Stangen parallel zur Rohrachse, Kugelkopf auf Höhe des Drehpunkts auf der jeweils anderen Achse: dann
bewegt das Kippen um die andere Achse den Kugelkopf praktisch nicht (entkoppelt). Links: Seitenansicht, rechts: Kennlinie
mit Kugelköpfen (Hebel in der Mitte senkrecht zur Stange)."""
import math
import sys
from pathlib import Path
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import Rectangle, Circle, FancyArrowPatch, Arc

sys.stdout.reconfigure(encoding="utf-8", errors="replace")
OUT = Path(__file__).resolve().parents[2] / "docs" / "img" / "cad" / "kardan_v2_uebersetzung.png"
INK, INK2, BLUE, ORANGE, GREY = "#191919", "#666666", "#257de0", "#f47230", "#bbbbbb"
A, R_HORN, ROD = 24.0, 5.5, 38.0     # mm: Kugelkopf am Magazin, Servohebel, Stangenlänge
H = 80.0                             # Drehpunkt über der Düse
R_TUBE = 36.25

plt.rcParams.update({"font.family": "DejaVu Sans", "font.size": 10})
fig, (sx, kx) = plt.subplots(1, 2, figsize=(12.5, 6.2), gridspec_kw={"width_ratios": [1.15, 1]})

# --- Seitenansicht, Kippen um die Achse senkrecht zum Bild durch (0, H)
th = math.radians(8.0)


def rot(x, z, t=th):
    dz = z - H
    return x * math.cos(t) + dz * math.sin(t), H - x * math.sin(t) + dz * math.cos(t)


edge = H - 8.0
for sgn in (-1, 1):
    sx.add_patch(Rectangle((R_TUBE if sgn > 0 else -R_TUBE - 1.2, edge), 1.2, 175 - edge, color=GREY))
sx.text(R_TUBE + 2, edge + 2, "Rohr A\n(endet am\nKardan)", fontsize=8, color=INK2, va="bottom")
mag = [rot(x, z) for x, z in ((-16, 0), (16, 0), (16, 170), (-16, 170))]
sx.add_patch(plt.Polygon(mag, closed=True, facecolor=ORANGE, alpha=0.25, edgecolor=ORANGE))
sx.text(*rot(-2, 30), "Magazin", fontsize=8.5, color=INK, ha="center", rotation=-8)
# Lasche mit Kugelkopf auf Höhe des Drehpunkts
lug = [rot(x, z) for x, z in ((16, H - 4), (A + 3, H - 4), (A + 3, H + 4), (16, H + 4))]
sx.add_patch(plt.Polygon(lug, closed=True, facecolor=ORANGE, alpha=0.6, edgecolor=ORANGE))
bx, bz = rot(A, H)
sx.add_patch(Circle((bx, bz), 1.6, color=INK, zorder=5))
sx.plot(0, H, "o", color=INK, ms=5, zorder=5)
sx.text(-2, H - 1.5, "Drehpunkt", fontsize=8.5, ha="right", va="top", color=INK)
# Servo oben, Hebel waagrecht in der Mitte
sz = H + ROD
servo_c = (A + R_HORN, sz)
sx.add_patch(Rectangle((26.0, sz - 2), 8, 19, facecolor="#333333", alpha=0.85))
sx.text(R_TUBE + 2, sz + 8, "Servo\nW5652H\n(fest im Rumpf)", fontsize=8, color=INK, va="center")
# Hebelwinkel, der die Stange senkrecht hält: Kugelkopf ist um bx - A versetzt, Höhe passt die Stange an
dz_ball = bz - H
phi = math.asin(max(-1, min(1, (A - bx) / R_HORN))) if False else math.asin((bz - H) / R_HORN * 0) or 0.0
# Stange folgt dem Kugelkopf: Servohebel muss die Höhenänderung dz = bz - H liefern
phi = math.asin(max(-1.0, min(1.0, (bz - H) / R_HORN)))
hx, hz = servo_c[0] - R_HORN * math.cos(phi), servo_c[1] + R_HORN * math.sin(phi)
sx.plot([servo_c[0], hx], [servo_c[1], hz], color=INK, lw=3, solid_capstyle="round")
sx.add_patch(Circle(servo_c, 1.2, color="white", ec=INK, zorder=6))
sx.add_patch(Circle((hx, hz), 1.3, color=INK, zorder=6))
sx.plot([bx, hx], [bz, hz], color=BLUE, lw=2)
sx.text((bx + hx) / 2 + 1.5, (bz + hz) / 2, "Stange Ø 2\nmit Kugelköpfen", fontsize=8, color=BLUE, va="center")
# Maße a und r
sx.annotate("", (0, H - 10), (A, H - 10), arrowprops=dict(arrowstyle="<->", color=INK2, lw=0.9))
sx.text(A / 2, H - 11, f"a ≈ {A:.0f} mm", fontsize=9, ha="center", va="top", color=INK)
sx.annotate("", (servo_c[0], sz - 5), (servo_c[0] - R_HORN, sz - 5), arrowprops=dict(arrowstyle="<->", color=INK2, lw=0.9))
sx.text(servo_c[0] - R_HORN / 2 - 1, sz - 6, f"r ≈ {R_HORN:.1f}", fontsize=9, ha="center", va="top", color=INK)
sx.set_aspect("equal")
sx.set_xlim(-40, 62)
sx.set_ylim(40, 172)
sx.set_xticks([]); sx.set_yticks([])
for s in sx.spines.values():
    s.set_visible(False)
sx.set_title(f"Übersetzung = a / r = {A:.0f} / {R_HORN:.1f} ≈ {A / R_HORN:.1f}".replace(".", ",") + "\nSeitenansicht, Kardan 8° gekippt (schematisch)", color=INK, loc="left", fontsize=11)

# --- Kennlinie: Servowinkel -> Kardanwinkel mit Kugelköpfen
kx.spines[["top", "right"]].set_visible(False)
kx.spines[["left", "bottom"]].set_color(INK2)
kx.tick_params(colors=INK2)
kx.grid(color="#e6e6e6", lw=0.8)
kx.set_axisbelow(True)
for r, c, lab in ((R_HORN, ORANGE, f"r {R_HORN:.1f} mm → {A / R_HORN:.1f}"), (A / 4, BLUE, f"r {A / 4:.1f} mm → 4,0"),
                  (A / 3.2, INK2, "r 7,5 mm → 3,2 (wie heute gemessen)")):
    phi = np.radians(np.linspace(-60, 60, 241))
    theta = np.degrees(np.arcsin(np.clip(r * np.sin(phi) / A, -1, 1)))
    kx.plot(np.degrees(phi), theta, color=c, lw=2, label=lab.replace(".", ","))
kx.axhspan(-9, 9, color="#f2f2f2", zorder=0)
kx.text(58, 8.6, "±9° Kardan", fontsize=8.5, color=INK2, ha="right", va="top")
kx.set_xlim(-60, 60)
kx.set_ylim(-14, 14)
kx.set_xlabel("Servowinkel [°]", color=INK)
kx.set_ylabel("Kardanwinkel [°]", color=INK)
kx.set_title(f"Kennlinie mit a = {A:.0f} mm", color=INK, loc="left", fontsize=11)
kx.legend(frameon=False, fontsize=8.5, loc="upper left", labelcolor=INK)
fig.text(0.01, 0.01, "Größere Übersetzung: mehr Moment und feinere Auflösung, aber langsamer und mehr Servoweg. Spiel im Servogetriebe "
         "wirkt geteilt durch die Übersetzung, Spiel in den Kugelköpfen geteilt durch a.\nDie Kennlinie flacht an den Enden ab "
         "(Sinus); die Werkbank misst sie ohnehin (E02) und die Firmware rechnet sie heraus.", fontsize=7.5, color=INK2)
fig.tight_layout(rect=(0, 0.06, 1, 1))
fig.savefig(OUT, dpi=150)
print("ok", OUT)
