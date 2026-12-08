"""Kardan v2: Gestänge maßstäblich und Servo-Tempo gegen Übersetzung (06.12.2026)

    python cad/tools/kardan_v2_gestaenge.py
        -> docs/img/cad/kardan_v2_gestaenge.png   (Draufsicht und zwei Seitenansichten, 1 Kästchen = 10 mm)
        -> docs/img/cad/kardan_v2_servo_tempo.png (Drehzahl-Moment-Gerade der W5652H am Kardan je Übersetzung)

Anordnung (Entwurf, noch kein CAD): Ursprung = Kardanpunkt, z nach oben. Außenrahmen als Ring an der Wand von Rohr A,
das 8 mm unter dem Drehpunkt endet. Innenrahmen kippt um x (Bolzen in ±x), Magazin kippt im Innenrahmen um y
(Bolzen in ±y). Servos liegen flach an der Wand (8 mm radial), Welle radial nach innen, Hebel in der Ebene
tangential/axial. Stangen senkrecht:
  Servo A bei +y treibt den Innenrahmen: Kugelkopf am Bolzenauge des Innenrahmens bei +y, Höhe des Drehpunkts.
  Servo B bei +x treibt das Magazin: Kugelkopf an einer Lasche des Magazins bei +x, 14 mm über dem Drehpunkt.
Jeder Kugelkopf liegt (fast) auf der jeweils anderen Kippachse, damit stören sich die Achsen kaum.
Maße der W5652H: 23 × 19 × 8, Welle 5 mm aus der Mitte der Längsseite [Annahme, cad/params.py]; Kugelkopf M2 Ø 5,
Stange Mitte–Mitte 18 mm (zwei Kugelpfannen Rücken an Rücken) [Annahme]."""
import math
import sys
from pathlib import Path
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import Rectangle, Circle, Wedge, Polygon

sys.stdout.reconfigure(encoding="utf-8", errors="replace")
IMG = Path(__file__).resolve().parents[2] / "docs" / "img" / "cad"
INK, INK2, GRID = "#191919", "#666666", "#ececec"
C_WALL, C_OUT, C_IN, C_MAG, C_SERVO, C_ROD = "#b5b5b5", "#7fa36b", "#b08b7d", "#f6b48f", "#3a3a3a", "#257de0"

R_WALL, T_WALL = 36.25, 1.5
EDGE = -8.0                      # Unterkante Rohr A
R_MAG = 13.4                     # Motorrohr Ø 24 + 2 × 1,4; Klinken des Magazins zwischen den Stangen (45°)
IN_R = (18.0, 22.5)              # Innenrahmen-Ring
IN_Z = (-5.0, 5.0)
OUT_R = (30.0, R_WALL)           # Außenrahmen-Ring an der Wand
OUT_Z = (EDGE, 6.0)
R_HORN = 5.5                     # Servohebel -> Übersetzung A / R_HORN
ROD = 18.0                       # Stange Mitte–Mitte
LUG_Z = 14.0                     # Lasche am Magazin für Servo B
SERVO = (23.0, 19.0, 8.0)        # tangential, axial, radial
SHAFT_OFF = 5.0
TILT = 9.0


def servo_geom(joint_z):
    """Lage eines Servos über seinem Kugelkopf (radiale Richtung = +u, tangential = +v): Welle bei v = -R_HORN."""
    shaft_z = joint_z + ROD
    shaft_v = -R_HORN
    body_v = (shaft_v + SHAFT_OFF - SERVO[0] / 2, shaft_v + SHAFT_OFF + SERVO[0] / 2)   # Gehäuse mittig über dem Kugelkopf
    # Außenfläche an die Wand: an der äußersten tangentialen Ecke muss der Wandradius reichen
    vmax = max(abs(body_v[0]), abs(body_v[1]))
    u_out = math.sqrt(R_WALL ** 2 - vmax ** 2) - 0.3
    body_u = (u_out - SERVO[2], u_out)
    return dict(shaft_z=shaft_z, shaft_v=shaft_v, v=body_v, u=body_u, z=(shaft_z - SERVO[1] / 2, shaft_z + SERVO[1] / 2))


A = 0.0
SA = servo_geom(0.0)       # Servo A bei +y, treibt Innenrahmen
SB = servo_geom(LUG_Z)     # Servo B bei +x, treibt Magazin
A = SA['u'][0] - 2.0 - 1.0   # Wellenüberstand 2, Hebelmitte 1 mm davor: dort hängt die Stange
RATIO = A / R_HORN
print(f"Übersetzung {RATIO:.2f}; Servo A z {SA['z'][0]:.1f}…{SA['z'][1]:.1f}, radial {SA['u'][0]:.1f}…{SA['u'][1]:.1f}; "
      f"Servo B z {SB['z'][0]:.1f}…{SB['z'][1]:.1f}; Bauhöhe {EDGE:.0f} … {SB['z'][1]:.1f} mm")
phi = math.degrees(math.asin(A * math.sin(math.radians(TILT)) / R_HORN))
print(f"Servoweg für ±{TILT:.0f}°: ±{phi:.1f}°")


def setup(ax, xlim, ylim, title):
    ax.set_aspect("equal")
    ax.set_xlim(*xlim)
    ax.set_ylim(*ylim)
    ax.set_xticks(np.arange(math.ceil(xlim[0] / 10) * 10, xlim[1] + 1, 10))
    ax.set_yticks(np.arange(math.ceil(ylim[0] / 10) * 10, ylim[1] + 1, 10))
    ax.tick_params(colors=INK2, labelsize=7.5)
    ax.grid(color=GRID, lw=0.7)
    ax.set_axisbelow(True)
    for s in ax.spines.values():
        s.set_color("#dddddd")
    ax.set_title(title, color=INK, loc="left", fontsize=10.5)


plt.rcParams.update({"font.family": "DejaVu Sans", "font.size": 9})
fig, (tv, sa, sb) = plt.subplots(1, 3, figsize=(16.5, 5.9), gridspec_kw={"width_ratios": [1, 1, 1]})

# ---------------- Draufsicht (Schnitt knapp über dem Drehpunkt, Servos darüber gestrichelt umrandet)
setup(tv, (-42, 42), (-42, 42), "Draufsicht (x nach rechts, y nach oben)")
tv.add_patch(Wedge((0, 0), R_WALL + T_WALL, 0, 360, width=T_WALL, color=C_WALL))
tv.add_patch(Wedge((0, 0), OUT_R[1], 0, 360, width=OUT_R[1] - OUT_R[0], color=C_OUT, alpha=0.55))
tv.add_patch(Wedge((0, 0), IN_R[1], 0, 360, width=IN_R[1] - IN_R[0], color=C_IN, alpha=0.8))
tv.add_patch(Circle((0, 0), R_MAG, color=C_MAG, alpha=0.8))
tv.add_patch(Circle((0, 0), 12.0, fc="white", ec=C_MAG, lw=1))
tv.text(0, 0, "Motor\nØ 24", ha="center", va="center", fontsize=8, color=INK)
for s in (-1, 1):   # Bolzen: Innenrahmen in x (zum Außenrahmen), Magazin in y (zum Innenrahmen)
    tv.add_patch(Rectangle((s * 20.5 - 1.5 if s > 0 else -32, -1.5), 11.5, 3, color=INK, alpha=0.75))
    tv.add_patch(Rectangle((-1.5, s * 14.0 if s > 0 else -23.5), 3, 9.5, color=INK, alpha=0.75))
# Bolzenauge des Innenrahmens bei +y mit Kugelkopf, Lasche des Magazins bei +x
tv.add_patch(Rectangle((-3.5, IN_R[1] - 0.5), 7, A - IN_R[1] + 3, color=C_IN))
tv.add_patch(Rectangle((R_MAG - 0.5, -3.5), A - R_MAG + 3, 7, color=C_MAG))
for (x, y) in ((0, A), (A, 0)):
    tv.add_patch(Circle((x, y), 2.5, color=C_ROD, zorder=5))
# Servos
tv.add_patch(Rectangle((SA["v"][0], SA["u"][0]), SERVO[0], SERVO[2], fc=C_SERVO, alpha=0.85, zorder=4))
tv.add_patch(Rectangle((SB["u"][0], -SB["v"][1]), SERVO[2], SERVO[0], fc=C_SERVO, alpha=0.85, zorder=4))
tv.plot([SA["shaft_v"], 0], [A, A], color=INK, lw=2.5, zorder=6)
tv.plot([A, A], [-SB["shaft_v"], 0], color=INK, lw=2.5, zorder=6)
tv.text(SA["v"][0] + 1, SA["u"][1] + 2.5, "Servo A (Innenrahmen um x)", fontsize=8, color=INK)
tv.text(SB["u"][1] - 1, -SB["v"][1] - 2.5, "Servo B\n(Magazin um y)", fontsize=8, color=INK, ha="right", va="top")
tv.text(-41, -40, "grün Außenrahmen · braun Innenrahmen · orange Magazin · blau Kugelkopf · schwarz Bolzen/Hebel",
        fontsize=7, color=INK2)

# ---------------- Seitenansicht y–z (Blick entlang x): Servo A, Innenrahmen um x gekippt
def side(ax, title, joint_z, servo, drives_ring):
    setup(ax, (-42, 42), (-22, 50), title)
    for s in (-1, 1):
        ax.add_patch(Rectangle((s * R_WALL if s > 0 else -R_WALL - T_WALL, EDGE), T_WALL, 58, color=C_WALL))
        ax.add_patch(Rectangle((s * OUT_R[0] if s > 0 else -OUT_R[1], OUT_Z[0]), OUT_R[1] - OUT_R[0], OUT_Z[1] - OUT_Z[0],
                               color=C_OUT, alpha=0.55))
    ax.text(R_WALL + T_WALL + 0.5, EDGE - 1, "Rohrkante", fontsize=7.5, color=INK2, va="top", ha="right")
    for t, alpha, ls in ((0.0, 0.85, "-"), (-TILT, 0.3, "--")):
        tr = math.radians(t)

        def R(x, z):
            return x * math.cos(tr) - z * math.sin(tr), x * math.sin(tr) + z * math.cos(tr)

        # Magazin (kippt in beiden Fällen mit), Innenrahmen nur, wenn er angetrieben wird
        mag = [R(x, z) for x, z in ((-R_MAG, -22), (R_MAG, -22), (R_MAG, 50), (-R_MAG, 50))]
        ax.add_patch(Polygon(mag, closed=True, fc=C_MAG, alpha=alpha * 0.6, ec=C_MAG, ls=ls))
        ring_t = tr if drives_ring else 0.0
        for s in (-1, 1):
            pts = [(x * math.cos(ring_t) - z * math.sin(ring_t), x * math.sin(ring_t) + z * math.cos(ring_t))
                   for x, z in ((s * IN_R[0], IN_Z[0]), (s * IN_R[1], IN_Z[0]), (s * IN_R[1], IN_Z[1]), (s * IN_R[0], IN_Z[1]))]
            ax.add_patch(Polygon(pts, closed=True, fc=C_IN, alpha=alpha, ec=C_IN, ls=ls))
        if drives_ring:
            lug = [R(x, z) for x, z in ((IN_R[1], -3.5), (A + 3, -3.5), (A + 3, 3.5), (IN_R[1], 3.5))]
            ax.add_patch(Polygon(lug, closed=True, fc=C_IN, alpha=alpha, ec=C_IN, ls=ls))
        else:
            lug = [R(x, z) for x, z in ((R_MAG - 0.5, joint_z - 3.5), (A + 3, joint_z - 3.5), (A + 3, joint_z + 3.5),
                                        (R_MAG - 0.5, joint_z + 3.5))]
            ax.add_patch(Polygon(lug, closed=True, fc=C_MAG, alpha=alpha, ec=C_MAG, ls=ls))
        jx, jz = R(A, joint_z)
        # Servohebel: Welle bei z = shaft_z, Hebelende muss senkrecht über dem Kugelkopf stehen (Stange senkrecht genähert)
        hz = jz + ROD
        dz = hz - servo["shaft_z"]
        ph = math.asin(max(-1, min(1, dz / R_HORN)))
        ax.add_patch(Circle((jx, jz), 2.5, color=C_ROD, alpha=alpha, zorder=6))
        ax.plot([jx, A], [jz, hz], color=C_ROD, lw=2, alpha=alpha, ls=ls, zorder=6)
        ax.add_patch(Circle((A, hz), 2.5, color=C_ROD, alpha=alpha, zorder=6))
    # Servo (Blick tangential): radial u, axial z; Hebel in der Ebene senkrecht zum Bild, hier als Punkt der Welle
    ax.add_patch(Rectangle((servo["u"][0], servo["z"][0]), SERVO[2], SERVO[1], fc=C_SERVO, alpha=0.85, zorder=4))
    ax.add_patch(Rectangle((A - 1.0, servo["shaft_z"] - 1.0), servo["u"][0] - A + 1.0, 2.0, fc=INK, zorder=5))
    ax.plot(0, 0, "o", color=INK, ms=4, zorder=7)
    ax.annotate("", (A + 4.5, joint_z), (A + 4.5, joint_z + ROD), arrowprops=dict(arrowstyle="<->", color=INK2, lw=0.8))
    ax.text(A + 5.5, joint_z + ROD / 2, f"{ROD:.0f}", fontsize=8, color=INK, va="center")
    ax.annotate("", (0, -14), (A, -14), arrowprops=dict(arrowstyle="<->", color=INK2, lw=0.8))
    ax.text(A / 2, -15, f"a = {A:.0f}", fontsize=8, color=INK, ha="center", va="top")
    ax.text(-41, 47, f"gestrichelt: {TILT:.0f}° gekippt", fontsize=7.5, color=INK2, va="top")


side(sa, "Seitenansicht y–z: Servo A kippt den Innenrahmen um x", 0.0, SA, True)
side(sb, "Seitenansicht x–z: Servo B kippt das Magazin um y", LUG_Z, SB, False)
fig.suptitle(f"Kardan v2, Gestänge maßstäblich (Entwurf): Hebel am Servo {R_HORN:.0f} mm, Kugelkopf {A:.0f} mm von der Achse → "
             f"Übersetzung {RATIO:.1f}, Stange {ROD:.0f} mm, Bauhöhe ab Rohrkante {SB['z'][1] - EDGE:.0f} mm".replace(".", ","),
             x=0.01, ha="left", fontsize=11.5, color=INK)
fig.text(0.01, 0.01, f"Servo W5652H 23 × 19 × 8 flach an der Wand, Welle radial nach innen [Lage der Welle: Annahme]. Für ±{TILT:.0f}° "
         f"fährt der Servohebel ±{phi:.0f}°. Die Seitenansichten zeigen den Hebel von der Kante; er dreht in der Ebene "
         "senkrecht zum Bild.\nKugelköpfe M2 (Ø 5), Stangen M2. Alle Maße Entwurf; Rahmenquerschnitte vereinfacht, Schrauben und "
         "Lagerbuchsen nicht gezeichnet.", fontsize=7.5, color=INK2)
fig.tight_layout(rect=(0, 0.05, 1, 0.95))
fig.savefig(IMG / "kardan_v2_gestaenge.png", dpi=140)
print("ok gestaenge")

# ---------------- Servo-Tempo: Drehzahl-Moment-Gerade am Kardan
W0 = 60.0 / 0.057          # Servo-Grad/s leer am 2S (0,05 s/60° bei 8,4 V, 0,10 s bei 4,2 V)
TS = 0.41                  # N·m Blockiermoment am 2S (4,8 kg·cm bei 8,4 V)
fig2, ax = plt.subplots(figsize=(8.5, 5.0))
ax.spines[["top", "right"]].set_visible(False)
ax.spines[["left", "bottom"]].set_color(INK2)
ax.tick_params(colors=INK2)
ax.grid(color=GRID, lw=0.8)
ax.set_axisbelow(True)
M = np.linspace(0, 2.2, 300)
for n, c, ls in ((3.2, INK2, "-"), (4.2, "#f47230", "-"), (5.0, "#257de0", "-")):
    w = W0 / n * (1 - M / (n * TS))
    ax.plot(M, np.clip(w, 0, None), color=c, lw=2, ls=ls, label=f"Übersetzung {n:.1f}".replace(".", ","))
ax.axvspan(0, 0.52, color="#f2f2f2", zorder=0)
ax.text(0.5, 345, "Spitzenmoment\nAufstieg 0,52 N·m", fontsize=8.5, color=INK2, ha="right", va="top")
ax.axhspan(0, 36, color="#d62728", alpha=0.10, zorder=0)
ax.text(2.15, 38, "was der Regler in der Simulation braucht: bis 36 °/s am Kardan", fontsize=8.5, color="#a01818",
        ha="right", va="bottom")
ax.set_xlim(0, 2.2)
ax.set_ylim(0, 360)
ax.set_xlabel("Moment am Kardan [N·m]", color=INK)
ax.set_ylabel("Kardan-Geschwindigkeit [°/s]", color=INK)
ax.set_title("W5652H am 2S: schneller ohne Last, stärker mit Last", color=INK, loc="left", fontsize=11)
ax.legend(frameon=False, fontsize=9, labelcolor=INK)
fig2.text(0.01, 0.01, "Gerade eines Gleichstrommotors zwischen Leerlauf (1050 Servo-Grad/s) und Blockieren (0,41 N·m), "
          "Datenblatt auf 7,4 V umgerechnet.\nBedarf: simulation/README.md "
          "(Kardanrate max 27–36 °/s); E02 hat am Kardan sogar 430 °/s gemessen. Die Geraden kreuzen sich erst bei ~0,8 N·m.", fontsize=7.5, color=INK2)
fig2.tight_layout(rect=(0, 0.07, 1, 1))
fig2.savefig(IMG / "kardan_v2_servo_tempo.png", dpi=150)
print("ok tempo")
