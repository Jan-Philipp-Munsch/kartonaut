"""Kardan v2 für Kartonaut (Entwurf 06.12.2026): Außenrahmen, Innenrahmen, Motorrohr, Servohalter, Gestänge.

    python cad/kardan_v2.py              bauen, prüfen, STL nach cad/export/kardan_v2/, Bilder docs/img/cad/kardan_v2_*.png
    python cad/kardan_v2.py --no-render  ohne Blender-Renders
    python cad/kardan_v2.py --quick      nur bauen und Massen, ohne Kollisionsprüfung

Designziele (Gespräch mit Jan, 06.12.2026, Studien in cad/tools/kardan_v2_*.py):
  * Drehpunkt 80 mm über der Düse des unteren Motors (Kompromiss: Aufstieg mit 2 Motoren am Trägheitsminimum, mit einem
    Motor noch klein). Rohr A endet 8 mm unter dem Drehpunkt; Motor und später die Drossel schauen unten heraus.
  * Firmware-Fenster ±9° je Achse, mechanische Anschläge bei ±10,5°: kein Servo drückt je gegen einen Anschlag.
  * Gestänge wie am alten Kardan: gerade Stahldrähte Ø 2 mit Z-Biegung an beiden Enden, kein Kugelgelenk (Jan, 06.12.).
    Dafür liegt jedes Gestänge in einer Ebene senkrecht zu seiner Kippachse, und die Achsen bleiben unabhängig:
    Servo A sitzt fest im Außenrahmen, Welle parallel zu x, und kippt den Innenrahmen um x. Servo B sitzt auf dem
    Innenrahmen, Welle parallel zu y, schwenkt mit ihm und kippt das Motorrohr um y. Die Laschen mit dem Drahtloch liegen
    in der Hebelebene; Hebel, Draht und Lasche bilden ein ebenes Viergelenk.
  * Servos (FrSky W5652H, Maße aus der Zeichnung des W5652, Jan 07.12.) mit der Breitseite an der Wand, lange Kante
    senkrecht, Welle oben aus der schmalen Stirnseite (Jan, 06.12.). Fest verschraubt: je zwei M2 × 8 durch die Laschen
    (Unterseite 10,5 über dem Boden), parallel zur Welle, in eine 3 mm dicke Halteplatte; dazu Wände und Boden am Gehäuse.
  * Übersetzung ≈ 4 (Abstand Drahtloch–Kippachse / Hebelradius).
  * Servos, Hebel und Drähte bleiben außerhalb der Hülle des späteren Magazins (r 16, 205 mm), solange Rohr A es
    kippen lässt (9°).
  * Lagerung mit M3-Schrauben (Jan: Schrauben reichen): x-Achse von außen durch Rohr A und Außenrahmen (Gewinde im
    Außenrahmen) in den Innenrahmen; y-Achse von außen durch den Innenrahmen (Gewinde) ins Motorrohr.
  * Schub über einen Kragen unter der Rohrkante direkt in die Pappe, nicht über die Schrauben.
  * PETG, alle Teile stützenfrei druckbar (Überhänge mit 45°-Fasen, Brücken nur über Fenster und Schlitze).
Koordinaten: Ursprung im Kardanpunkt, z zur Spitze. Düse bei z = -80, Rohrkante bei z = -8.
Alle Maße Entwurf; Servo 23,5 × 18,8 × 8, Lage der Welle, Dicke der Laschen und Kabelaustritt geschätzt (Messskizze)."""
import json
import math
import sys
import time
from pathlib import Path

import cadquery as cq
from cadquery import exporters, Vector

sys.stdout.reconfigure(encoding="utf-8", errors="replace")
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
from common import tube, cyl, cyl_between, box_from  # noqa: E402

OUT = HERE / "export" / "kardan_v2"
IMG = HERE.parent / "docs" / "img" / "cad"

# --------------------------------------------------------------------------- Rumpf und Motor
TUBE_ID, TUBE_WALL = 72.5, 1.25         # Rohr A innen gemessen (modular_params.TUBE_ID_MEASURED), außen 75,0 (Klima)
R_T = TUBE_ID / 2
EDGE = -8.0                             # Rohrkante unter dem Drehpunkt
FIT_OD = 72.4                           # wie SPIGOT_OD: passt "perfekt" (Probering, Jan 04.12.2026)
NOZZLE = -80.0                          # Düse des unteren Motors
MOTOR_D, MOTOR_L = 24.0, 95.0           # TSP E12 (Jan gemessen 24 mm), E20; E20 64 g
MOTOR_TOP = NOZZLE + MOTOR_L            # +15

# --------------------------------------------------------------------------- Motorrohr
MT_BORE, MT_RIB_D, MT_WALL = 24.5, 23.9, 1.2
MT_RI, MT_RO = MT_BORE / 2, MT_BORE / 2 + MT_WALL      # 12,25 / 13,65
MT_STOP_T, MT_STOP_ID = 2.0, 19.0       # Kragen über dem Motor
MT_BOT_RING = 6.0                       # voller Ring unten (Klemmring der Drossel später hier)
YBOSS = dict(r_out=16.6, w=7.0, z=(-4.0, 4.0))          # Lageraugen in ±y
SHAFT_Y_Z = 0.0

# --------------------------------------------------------------------------- Innenrahmen
IR_RI, IR_RO = 17.0, 20.5
IR_Z = (-4.5, 1.5)                      # Ring; Lageraugen ±x/±y bis +3,5
IR_LUG_Z = (-4.5, 3.5)
IR_LUG_W = 9.0

# --------------------------------------------------------------------------- Außenrahmen
OR_RO, OR_RI = FIT_OD / 2, FIT_OD / 2 - 2.0
OR_Z = (EDGE, 1.0)
LIP = dict(ro=R_T + TUBE_WALL, t=1.2)                   # Kragen unter der Rohrkante
XBOSS = dict(ri=IR_RO + 0.5, w=7.5, z=(-4.5, 3.5))
# Lage in der Rakete: Modellwinkel 0° (+x, Servo B) liegt bei PHI_ROCKET der Längslinie 0° von Rohr A (Kartonaut-
# Bauanleitung; von außen gesehen, Spitze oben, wächst der Winkel nach rechts). So liegt kein Schraubenkopf in den
# Rampenführungen bei 45°/135°/250° (modular_params.RAMP_GUIDE_PHI, je ±14,4° plus Kopf), und die Kippachsen bleiben
# auf den Linien 0°/90°/180°/270° wie die Achsen der Platine.
PHI_ROCKET = 90.0
# Befestigung im Rohr: die beiden M3 der x-Achse und die M3 in die obere Leiste von Halter A (drei Punkte, nicht auf
# einer Linie); den Schub trägt der Kragen. Eigene Befestigungsaugen gibt es nicht mehr (Jan, 07.12.).
SCREW_PHI = ()
SCREW_Z = -3.5

# --------------------------------------------------------------------------- Servos und Gestänge
# FrSky W5652 (Zeichnung des W5652, Jan 07.12.): 23,5 lang × 18,8 hoch (entlang der Welle) × 8 dick, 10 g, Verzahnung
# bis 22,4 über der Unterseite (3,6 über der Stirnseite), Ø 4, 15 Zähne. Laschen: 29,5 über alles, Lochabstand 26,5,
# Löcher parallel zur Welle; Unterseite der Laschen 10,5 über der Unterseite des Gehäuses, Dicke 1,6 [geschätzt].
# Welle ca. 7 mm vom Ende [geschätzt, nachmessen], Kabel aus der Rückseite am wellenfernen Ende [geschätzt].
# Befestigung: je zwei M2 durch die Laschen, parallel zur Welle, in eine 3 mm dicke Halteplatte (Kernloch Ø 1,6).
SERVO = dict(L=23.5, H=18.8, T=8.0, shaft_off=7.0, spline=3.6, m=10.0)
TAB = dict(front=6.7, t=1.6, out=3.0, w=7.0, hole_off=1.5, hole=1.6)   # Laschen 6,7…8,3 hinter der Stirnseite
SCREW_M2 = dict(l=8.0, head_d=3.0, head_h=1.4)                         # Laschenschrauben M2 × 8 (beim Servo dabei)
HORN_T, HORN_W = 1.5, 4.5
HUB_R = 3.5                             # Nabe des Alu-Hebels (Radius) [Annahme]
GAP = SERVO["spline"] + HORN_T / 2     # Stirnseite bis Hebelebene
TAB_S = (-GAP - TAB["front"] - TAB["t"], -GAP - TAB["front"])          # Laschen in Wellenrichtung (s), -12,65…-11,05
WIRE_D, LUG_T, LUG_HOLE, TAIL = 2.0, 2.4, 2.2, 3.0     # Stahldraht Ø 2, Lasche 2,4 dick mit Loch Ø 2,2, Z-Ende 3 mm
ROD_S = LUG_T / 2 + WIRE_D / 2 + 0.5   # Draht 2,7 mm vor der Hebelebene (0,5 mm Luft zur Lasche)
PLATE_T = 3.0                           # Halteplatte für die Laschen
_W = R_T - 0.3                          # 0,3 mm Luft zur Rohrwand


def _n_s(x):
    """Abstand der Wellenachse von der Rohrachse (senkrecht zur Wand), wenn die Hebelebene x vom Lotfußpunkt liegt:
    begrenzt durch die Nabe in der Hebelebene und die hintere Gehäuseecke (festes Servo)."""
    return min(math.sqrt(_W ** 2 - x ** 2) - HUB_R - 0.6,
               math.sqrt(_W ** 2 - (x - GAP - SERVO["H"]) ** 2) - SERVO["T"] / 2)


# Servo A (fest): Hebelebene entlang der Sehne so, dass das Gehäuse so nah wie möglich an der Wand liegt
S_A = max((x / 50 for x in range(250, 1000)), key=_n_s)
N_A = _n_s(S_A)
R_A, ROD_A, J_A = 6.0, 16.0, 5.0        # Hebelloch, Drahtlänge (Loch bis Loch), Höhe des Laschenlochs am Innenrahmen
# Servo B (auf dem Innenrahmen): schwenkt ±10,5° um x mit; Gehäuse so weit innen und in y mittig, dass Ecken und Nabe
# dabei vor der Rohrwand bleiben (am Anschlag ~0,7 mm) und die Hülle des Magazins frei bleibt (scratchpad-Abschätzung
# servo_b_fit: Ecken, Laschen, Kabel und Nabe beim Kippen um x)
N_B, S_B = 26.8, 12.0
R_B, ROD_B, J_B = 5.4, 12.0, 18.0
A_A, A_B = N_A - R_A, N_B - R_B          # Drahtloch der Lasche bis zur Kippachse
RATIO_A, RATIO_B = A_A / R_A, A_B / R_B

# Anschläge und Fenster
WINDOW_DEG, STOP_DEG = 9.0, 10.5

RHO_PETG = 1.27e-3                      # g/mm³

# Montage (Anschlagfinger in ihre Gabeln einschwenken): erst Servo B in den Innenrahmen, dann das Motorrohr um TUBE_IN°
# verdreht von oben in den Innenrahmen senken und zurückdrehen (y-Schrauben rein), dann Innenrahmen mit Motorrohr um
# RING_IN° verdreht von oben in den Außenrahmen senken und zurückdrehen. Servo A, Hebel und Drähte zuletzt.
# Die Gabeln sind dafür auf der Seite offen, von der der Finger kommt.
RING_IN, TUBE_IN = -20.0, 35.0

# ============================================================================ Hilfen


def rot(shape, axis, deg, center=(0, 0, 0)):
    c = Vector(*center)
    return shape.rotate(c, c + Vector(*axis), deg)


def prism_rz(profile, w, phi=0.0):
    """Profil in der (r, z)-Ebene (Liste von Punkten), symmetrisch ±w/2 quer, um z auf den Winkel phi gedreht."""
    s = cq.Workplane("XZ").polyline(profile).close().extrude(w / 2, both=True)
    return rot(s, (0, 0, 1), phi)


def prism_yz(profile, x0, x1):
    """Profil in der (y, z)-Ebene, von x0 bis x1."""
    s = cq.Workplane("YZ").polyline(profile).close().extrude((x1 - x0) / 2, both=True)
    return s.translate(((x0 + x1) / 2, 0, 0))


def prism_xz(profile, y0, y1):
    """Profil in der (x, z)-Ebene, von y0 bis y1."""
    s = cq.Workplane("XZ").polyline(profile).close().extrude((y1 - y0) / 2, both=True)
    return s.translate((0, (y0 + y1) / 2, 0))


def u_dir(phi):
    return Vector(math.cos(math.radians(phi)), math.sin(math.radians(phi)), 0)


def t_dir(phi):
    return Vector(-math.sin(math.radians(phi)), math.cos(math.radians(phi)), 0)


def pose_ring(shape, tx):
    return rot(shape, (1, 0, 0), tx)


def pose_tube(shape, tx, ty):
    return rot(rot(shape, (0, 1, 0), ty), (1, 0, 0), tx)


def pt_ring(p, tx):
    a = math.radians(tx)
    x, y, z = p
    return Vector(x, y * math.cos(a) - z * math.sin(a), y * math.sin(a) + z * math.cos(a))


def pt_tube(p, tx, ty):
    b = math.radians(ty)
    x, y, z = p
    q = (x * math.cos(b) + z * math.sin(b), y, -x * math.sin(b) + z * math.cos(b))
    return pt_ring(q, tx)


# ============================================================================ Teile

# --- Anschlag x (Innenrahmen gegen Außenrahmen): Finger am Innenrahmen bei 225°, Gabel am Außenrahmen
XSTOP_PHI = 225.0
XF = dict(r=(IR_RO - 0.5, 28.0), w=5.0, z=(-1.5, 1.5))
XFORK_R0 = 23.5                         # Gabel beginnt hier; innen davon hat der Finger seine Druckfase
# --- Anschlag y (Motorrohr gegen Innenrahmen): Finger am Motorrohr bei 180° über dem Innenrahmen, Gabel am Innenrahmen
YF = dict(r=(MT_RO - 0.5, 18.6), w=5.0, z=(10.5, 13.5))


def _finger_contact_z(profile, w, phi, axis, deg, r_min):
    """Höchster und tiefster z-Wert der Fingerkanten (Profilpunkte (r, z) ab r_min, ±w/2 quer), wenn der Finger um die
    Achse (x oder y) um ±deg gedreht wird. Das ist die Lage der Anschlagflächen der Gabel."""
    zs = []
    for r, z in profile:
        if r < r_min - 1e-9:
            continue
        for s in (-1, 1):
            p = u_dir(phi) * r + t_dir(phi) * (s * w / 2)
            for d in (deg, -deg):
                a = math.radians(d)
                if axis == "x":
                    zz = p.y * math.sin(a) + z * math.cos(a)
                else:
                    zz = -p.x * math.sin(a) + z * math.cos(a)
                zs.append(zz)
    return min(zs), max(zs)


def yfinger_profile():
    d = YF["r"][1] - (MT_RO - 0.5)
    return [(MT_RO - 0.5, YF["z"][0] - d), (YF["r"][1], YF["z"][0]), (YF["r"][1], YF["z"][1]), (MT_RO - 0.5, YF["z"][1])]


def _profile_points(prof, r_from, n=12):
    """Kantenpunkte des Profils, auf den Kanten verdichtet, ab r_from."""
    pts = []
    for (r0, z0), (r1, z1) in zip(prof, prof[1:] + prof[:1]):
        for k in range(n + 1):
            r, z = r0 + (r1 - r0) * k / n, z0 + (z1 - z0) * k / n
            if r >= r_from:
                pts.append((r, z))
    return pts


XSLOT = _finger_contact_z([(XF["r"][1], XF["z"][0]), (XF["r"][1], XF["z"][1]), (XFORK_R0, XF["z"][0]), (XFORK_R0, XF["z"][1])],
                          XF["w"], XSTOP_PHI, "x", STOP_DEG, XFORK_R0)
YSLOT_TOP = _finger_contact_z(_profile_points(yfinger_profile(), 0.0), YF["w"], 180.0, "y", STOP_DEG, 0.0)[1]
YBAR_R = 14.6                           # Innenkante der unteren Anschlagleiste (Rohrwand bleibt beim Kippen innerhalb)


def _y_bottom_z(deg):
    """Tiefster Punkt der Fingerunterseite über der unteren Leiste (|x| >= YBAR_R nach dem Kippen um y um -deg)."""
    a = math.radians(deg)
    zs = []
    for r, z in _profile_points(yfinger_profile(), 0.0, n=40):
        x = -r
        xr, zr = x * math.cos(a) - z * math.sin(a), x * math.sin(a) + z * math.cos(a)   # Ry(-deg) um die y-Achse
        if abs(xr) >= YBAR_R:
            zs.append(zr)
    return min(zs)


YSLOT = (min(_y_bottom_z(STOP_DEG), _y_bottom_z(-STOP_DEG)), YSLOT_TOP)


def servo_frame(phi, sgn, N, S, R, rod, J):
    """Lage eines Servos. Lokales System: u = u_dir(phi) senkrecht zur Wand (außen), t = t_dir(phi); die Welle e_s = sgn·t
    zeigt zum Hebel. Hebelebene bei S entlang t, Wellenachse N von der Rohrachse, Welle auf Höhe J + rod (Hebel waagrecht
    nach innen, wenn der Kardan gerade steht; Draht senkrecht zum Laschenloch auf Höhe J)."""
    u, t = u_dir(phi), t_dir(phi)
    shaft_z = J + rod
    Sv = u * N + t * (sgn * S) + Vector(0, 0, shaft_z)
    return dict(phi=phi, sgn=sgn, u=u, t=t, es=t * sgn, en=u, S=Sv, N=N, Ss=S, R=R, rod=rod, J=J, shaft_z=shaft_z,
                z_top=shaft_z + SERVO["shaft_off"], z_bot=shaft_z - (SERVO["L"] - SERVO["shaft_off"]))


SV_A = servo_frame(90.0, -1, N_A, S_A, R_A, ROD_A, J_A)     # bei +y, Welle nach +x, Gehäuse zur -x-Seite
SV_B = servo_frame(0.0, 1, N_B, S_B, R_B, ROD_B, J_B)       # bei +x auf dem Innenrahmen, Welle nach +y


def sbox(sv, s0, s1, n0, n1, z0, z1):
    """Quader in Servo-Koordinaten: s entlang der Welle ab der Hebelebene (Gehäuse bei s < 0), n senkrecht zur Wand ab
    der Wellenachse (außen positiv), z absolut."""
    t0, t1 = sorted((sv["sgn"] * (sv["Ss"] + s0), sv["sgn"] * (sv["Ss"] + s1)))
    return rot(box_from(sv["N"] + n0, sv["N"] + n1, t0, t1, z0, z1), (0, 0, 1), sv["phi"])


def spt(sv, s, n, z):
    """Punkt in Servo-Koordinaten."""
    return sv["u"] * (sv["N"] + n) + sv["t"] * (sv["sgn"] * (sv["Ss"] + s)) + Vector(0, 0, z)


LUG_A = spt(SV_A, 0.0, -R_A, J_A)       # Drahtloch der Lasche am Innenrahmen (in der Hebelebene von Servo A)
LUG_B = spt(SV_B, 0.0, -R_B, J_B)       # Drahtloch der Lasche am Motorrohr (in der Hebelebene von Servo B)


def servo_body(sv):
    H, T = SERVO["H"], SERVO["T"]
    zt, zb = sv["z_top"], sv["z_bot"]
    b = sbox(sv, -GAP - H, -GAP, -T / 2, T / 2, zb, zt)
    b = b.union(sbox(sv, TAB_S[0], TAB_S[1], -TAB["w"] / 2, TAB["w"] / 2, zb - TAB["out"], zt + TAB["out"]))
    b = b.union(sbox(sv, -GAP - H - 2.0, -GAP - H, -3.5, 2.0, zb, zb + 3.5))     # Kabelaustritt [geschätzt]
    sh = cyl_between(4.0, sv["S"] - sv["es"] * GAP, sv["S"] - sv["es"] * (HORN_T / 2))
    return b.union(sh)


def tab_holes(shape, sv, s_from, s_to):
    """Kernlöcher M2 (Ø 1,6) für die Laschenschrauben, parallel zur Welle."""
    for z in (sv["z_bot"] - TAB["hole_off"], sv["z_top"] + TAB["hole_off"]):
        shape = shape.cut(cyl_between(TAB["hole"], spt(sv, s_from, 0.0, z), spt(sv, s_to, 0.0, z)))
    return shape


# Hülle des Magazins für Teile auf dem Innenrahmen: kippt dort nur um y (±9°); Kegel r 16 + 0,6 + |z|·tan 9°
def mag_cone():
    k = math.tan(math.radians(9.0))
    up = cq.Solid.makeCone(16.6, 16.6 + 50 * k, 50.0, Vector(0, 0, 0), Vector(0, 0, 1))
    dn = cq.Solid.makeCone(16.6, 16.6 + 12 * k, 12.0, Vector(0, 0, 0), Vector(0, 0, -1))
    return cq.Workplane().add(up.fuse(dn))


def cradle_a(sv=SV_A):
    """Halter für Servo A am Außenrahmen (Welle parallel zu x, bei +y). Halteplatte senkrecht zur Welle auf der Wellenseite
    der Laschen (Servo von hinten durch das Fenster schieben, Laschen von hinten anschrauben), darunter und darüber Leisten,
    innen eine Wand längs des Gehäuses, hinten eine Wand zur Rohrwand. Alles steht senkrecht auf dem Druckbett
    (Unterkante des Außenrahmens) oder auf dem Rahmenring; das Fenster wird überbrückt."""
    H, T = SERVO["H"], SERVO["T"]
    zt, zb, z0 = sv["z_top"], sv["z_bot"], OR_Z[0]
    S, N = sv["Ss"], sv["N"]
    x0 = S + TAB_S[1]                    # Vorderseite der Laschen = Rückseite der Platte
    x1 = x0 + PLATE_T
    y0, yi, yo = N - 6.5, N - T / 2 - 0.2, N + T / 2 + 0.2
    xf = S - GAP                         # Stirnseite
    parts = [box_from(x0, x1, y0, 40.0, z0, zt + 4.0).cut(box_from(x0 - 1, x1 + 1, yi, yo, zb - 0.2, zt + 0.2)),
             prism_xz([(x0, z0), (x1, z0), (x1, zb - 4.0), (x1 + 3.8, zb - 0.2), (x0, zb - 0.2)], y0, 40.0),   # Leiste unten
             prism_xz([(x0, zt + 0.2), (x1, zt + 0.2), (x1 + 2.3, zt + 2.5), (x1 + 2.3, zt + 4.0), (x0, zt + 4.0)], y0, 40.0),
             box_from(S - GAP - H + 3.1, xf - 0.1, y0, yi - 0.2, z0, zt + 4.0),      # Innenwand
             box_from(S - GAP - H + 3.1, S - GAP - H + 4.7, y0, 40.0, z0, zb - 0.2),  # Steg hinten unter dem Gehäuse
             box_from(S - GAP - H + 5.1, xf - 1.0, yo, 40.0, OR_Z[1] - 0.5, zt - 2.0)]  # Rückwand zur Rohrwand
    c = parts[0]
    for q in parts[1:]:
        c = c.union(q)
    c = c.intersect(cyl(2 * (R_T - 0.2), z0 - 1, 60))
    c = tab_holes(c, sv, TAB_S[0], -4.0)
    # Durchgang für den Schraubendreher zur unteren Laschenschraube (von hinten, durch den Steg unter dem Gehäuse)
    zl = zb - TAB["hole_off"]
    c = c.cut(cyl_between(4.0, spt(sv, TAB_S[0] - SCREW_M2["head_h"] - 0.3, 0.0, zl), spt(sv, -GAP - H - 8.0, 0.0, zl)))
    # M3 durch Rohr A radial in die obere Leiste
    p0 = tube_screw_a()
    radial = Vector(p0.x, p0.y, 0).normalized()
    c = c.cut(cyl_between(2.6, Vector(0, 0, p0.z) + radial * (R_T + 2.0), Vector(0, 0, p0.z) + radial * (R_T - 6.0)))
    return c


def servo_screws(sv, head_side):
    """Die beiden Laschenschrauben M2 × 8, parallel zur Welle. head_side -1: Kopf hinter der Lasche (Servo A, von hinten
    geschraubt), +1: Kopf vor der Lasche (Servo B, von vorn geschraubt)."""
    L, D, h = SCREW_M2["l"], SCREW_M2["head_d"], SCREW_M2["head_h"]
    out = None
    for z in (sv["z_bot"] - TAB["hole_off"], sv["z_top"] + TAB["hole_off"]):
        if head_side < 0:
            s_seat, s_tip, s_head = TAB_S[0], TAB_S[0] + L, TAB_S[0] - h
        else:
            s_seat, s_tip, s_head = TAB_S[1], TAB_S[1] - L, TAB_S[1] + h
        sc = cyl_between(2.0, spt(sv, s_seat, 0.0, z), spt(sv, s_tip, 0.0, z))
        sc = sc.union(cyl_between(D, spt(sv, s_head, 0.0, z), spt(sv, s_seat, 0.0, z)))
        out = sc if out is None else out.union(sc)
    return out


def tube_screw_a():
    """Lage der M3-Schraube durch Rohr A in die obere Leiste des Halters A (auf der Rohrwand)."""
    sv = SV_A
    x = sv["Ss"] + TAB_S[1] + PLATE_T / 2 + 0.6
    z = sv["z_top"] + 2.3
    y = math.sqrt(R_T ** 2 - x ** 2)
    return Vector(x, y, z)


def pocket_b(sv=SV_B):
    """Tasche für Servo B auf dem Innenrahmen bei +x (Welle parallel zu y). Halteplatte senkrecht zur Welle hinter den
    Laschen (Servo von vorn einschieben, Laschen von vorn anschrauben), unter dem hinteren Teil des Gehäuses ein Boden auf
    einer Wand, die vom Druckbett (Unterseite des Innenrahmens) neben dem Lagerbock des Außenrahmens hochsteht; der Boden
    läuft mit 45°-Fasen über den Lagerbock. Innen- und Außenwand am hinteren Teil des Gehäuses. Innen beschnitten auf die
    Hülle des Magazins."""
    zt, zb = sv["z_top"], sv["z_bot"]
    S, N, T = sv["Ss"], sv["N"], SERVO["T"]
    y1 = S + TAB_S[0]                    # Rückseite der Laschen = Vorderseite der Platte (-1,35)
    y0 = y1 - PLATE_T
    yr = S - GAP - SERVO["H"] - 0.25     # hinter der Rückseite des Gehäuses
    xi, xo, X1 = N - T / 2 - 0.2, N + T / 2 + 0.2, N + T / 2 + 1.5
    X1p = N + T / 2 + 2.6                # Platte und Außenwand: Steg außen 2,4 (oben bleibt beim Schwenken Platz zur Rohrwand)
    YW = (-7.4, -5.8)                    # Wand vom Bett: neben dem Lagerbock (|y| <= 3,75), 1,6 dick
    parts = [box_from(15.0, X1, yr, y1, IR_Z[0], zb - 0.2),                                   # Block (wird gefast)
             box_from(15.0, X1p, y0, y1, IR_Z[0], zt + 4.0).cut(box_from(xi, xo, y0 - 1, y1 + 1, zb - 0.2, zt + 0.2)),
             prism_yz([(y1, zt + 0.2), (y0, zt + 0.2), (y0 - 2.3, zt + 2.5), (y0 - 2.3, zt + 4.0), (y1, zt + 4.0)], 15.0, xo),
             # Innenwand bis an die obere Leiste: hält die obere Laschenschraube (der Kegel der Magazin-Hülle lässt
             # hinten, bei y -8…-11, auch oben noch 1–3 mm stehen; vorn neben dem Fenster fast nichts)
             box_from(15.0, xi, yr, y1, zb - 0.2, zt + 4.0),
             # Außenwand bis oben, nach oben schmaler (am Anschlag frei von Rohr A), unten 45° unter dem Überstand
             prism_yz([(y1, zb - 0.2), (-6.0, zb - 0.2), (-6.0, 24.0), (-4.2, zt + 4.0), (y1, zt + 4.0)], xo, X1p),
             prism_xz([(X1, zb - 0.2 - (X1p - X1)), (X1p, zb - 0.2), (X1, zb - 0.2)], -6.0, y1)]
    c = parts[0]
    for q in parts[1:]:
        c = c.union(q)
    # Fasen: vor der Wand (über dem Lagerbock), hinter der Wand, außen über den Rahmenring hinaus
    c = c.cut(prism_yz([(YW[1], -10), (YW[1], 4.0), (10.0, 19.8), (10.0, -10)], 10.0, 40.0))
    c = c.cut(prism_yz([(YW[0], -10), (YW[0], 7.0), (-20.0, 19.6), (-20.0, -10)], 10.0, 40.0))
    c = c.cut(prism_xz([(31.0, -10), (31.0, 4.0), (45.0, 18.0), (45.0, -10)], -20.0, 10.0))
    c = c.cut(mag_cone())
    return tab_holes(c, sv, TAB_S[1], TAB_S[0] - PLATE_T - 4.0)


def lug_a():
    """Lasche für den Draht von Servo A am Innenrahmen bei +y, in der Hebelebene x = S_A; unten 45° gefast."""
    yE, zT = A_A + 2.5, J_A + 2.5
    prof = [(16.0, IR_Z[0]), (20.5, IR_Z[0]), (yE, IR_Z[0] + (yE - 20.5)), (yE, zT), (18.0, zT), (18.0, IR_Z[1]), (16.0, IR_Z[1])]
    lug = prism_yz(prof, LUG_A.x - LUG_T / 2, LUG_A.x + LUG_T / 2)
    return lug.cut(cyl_between(LUG_HOLE, LUG_A - Vector(3, 0, 0), LUG_A + Vector(3, 0, 0)))


def lug_b():
    """Lasche für den Draht von Servo B am Motorrohr, in der Hebelebene y = S_B; unten 45° gefast (Drucklage stehend)."""
    xE, zT = A_B + 2.5, J_B + 2.5
    prof = [(0.0, -6.5), (11.5, 5.0), (xE, 5.0 + (xE - 11.5)), (xE, zT), (0.0, zT)]
    lug = prism_xz(prof, LUG_B.y - LUG_T / 2, LUG_B.y + LUG_T / 2)
    lug = lug.cut(cyl(MT_BORE, -20, 40))
    return lug.cut(cyl_between(LUG_HOLE, LUG_B - Vector(0, 3, 0), LUG_B + Vector(0, 3, 0)))


def outer_frame():
    ring = tube(2 * OR_RO, 2 * OR_RI, OR_Z[0], OR_Z[1])
    lip = tube(2 * LIP["ro"], 2 * OR_RO - 1.0, OR_Z[0] - LIP["t"], OR_Z[0])
    f = ring.union(lip)
    # Lagerböcke ±x
    for s in (-1, 1):
        # Profil (r, z): Auge um die Achse, darunter 45°-Stütze zum Ring (stützenfrei, leicht)
        z0, z1, ri = XBOSS["z"][0], XBOSS["z"][1], XBOSS["ri"]
        prof = [(ri, z0), (ri, z1), (OR_RO - 0.5, z1), (OR_RO - 0.5, OR_Z[0]), (ri + (z0 - OR_Z[0]), OR_Z[0])]
        b = prism_rz(prof, XBOSS["w"], 0.0).intersect(cyl(2 * OR_RO, OR_Z[0], z1))
        b = b.cut(prism_rz([(ri + 6.0, OR_Z[0] + 1.6), (OR_RI - 0.4, OR_Z[0] + 1.6), (OR_RI - 0.4, z1 - 5.5), (ri + 6.0 + (z1 - 7.1 - OR_Z[0]), z1 - 5.5)], XBOSS["w"] + 2, 0.0))
        f = f.union(rot(b, (0, 0, 1), 0 if s > 0 else 180))
    # Augen für die Befestigungsschrauben
    for phi in SCREW_PHI:
        b = box_from(OR_RI - 3.0, OR_RO - 0.5, -4.0, 4.0, OR_Z[0], OR_Z[1]).intersect(cyl(2 * OR_RO, OR_Z[0], OR_Z[1]))
        f = f.union(rot(b, (0, 0, 1), phi))
    # Gabel des x-Anschlags bei 225°: Block mit Schlitz, oben Brücke
    gz0, gz1 = XSLOT[0] - 0.0, XSLOT[1] + 0.0
    g = box_from(XFORK_R0, OR_RI + 0.5, -5.0, 5.0, OR_Z[0], gz1 + 2.0)
    g = g.cut(box_from(XFORK_R0 - 1.0, XF["r"][1] + 1.5, -6.0, 3.6, gz0, gz1))      # offen zur Einschwenkseite
    f = f.union(rot(g, (0, 0, 1), XSTOP_PHI))
    # Gewicht: Fenster im Ring zwischen den Augen
    for phi in (22.5, 67.5, 112.5, 157.5, 202.5, 247.5, 292.5, 337.5):
        w = box_from(OR_RI - 4, OR_RO + 4, -6.5, 6.5, OR_Z[0] + 1.5, OR_Z[1] - 2.0)
        f = f.cut(rot(w, (0, 0, 1), phi))
    # Halter für Servo A
    f = f.union(cradle_a())
    # Bohrungen: x-Achse (Kernloch M3 im Lagerbock), Befestigung (Kernloch M3)
    for s in (-1, 1):
        f = f.cut(cyl_between(2.5, (s * (R_T + 2), 0, SHAFT_Y_Z), (s * (XBOSS["ri"] - 1), 0, SHAFT_Y_Z)))
    for phi in SCREW_PHI:
        p0 = u_dir(phi) * (R_T + 2) + Vector(0, 0, SCREW_Z)
        f = f.cut(cyl_between(2.6, p0, p0 - u_dir(phi) * 9))
    return f


def inner_ring():
    r = tube(2 * IR_RO, 2 * IR_RI, *IR_Z)
    # Lageraugen: ±x (zum Außenrahmen, Durchgang Ø 3,2), ±y (zum Motorrohr, Kernloch M3)
    for phi in (0, 90, 180, 270):
        b = box_from(IR_RI, IR_RO, -IR_LUG_W / 2, IR_LUG_W / 2, *IR_LUG_Z).intersect(cyl(2 * IR_RO, -10, 10))
        r = r.union(rot(b, (0, 0, 1), phi))     # Ecken rund (r ≤ IR_RO): beim Einschwenken frei vom Lagerbock
    # Fase 2 × 2 innen oben bei 52°: dort schwenkt die untere 45°-Kante von Lasche B beim Kippen um y vorbei
    r = r.cut(prism_rz([(IR_RI - 1.0, IR_Z[1] - 3.0), (IR_RI + 3.5, IR_Z[1] + 1.5), (IR_RI - 1.0, IR_Z[1] + 1.5)], 12.0, 52.0))
    # Finger x-Anschlag (bei 225°), über die ganze Ringhöhe
    fz0, fz1 = XF["z"]
    prof = [(IR_RI + 1.0, IR_Z[0]), (IR_RO, IR_Z[0]), (XFORK_R0 - 0.6, fz0), (XF["r"][1], fz0), (XF["r"][1], fz1), (IR_RI + 1.0, fz1)]
    r = r.union(prism_rz(prof, XF["w"], XSTOP_PHI))
    # Gabel für den y-Anschlag auf dem Lagerauge bei -x
    yz0, yz1 = YSLOT
    post = box_from(-(IR_RO + 0.1), -IR_RI, -5.0, 5.0, IR_LUG_Z[1] - 0.5, yz1 + 2.0).intersect(cyl(2 * IR_RO, -10, 40))
    post = post.union(box_from(-(IR_RO + 3.8), -IR_RI, -5.0, 5.0, 9.0, yz1 + 2.0))          # oben tiefer (Finger wandert nach außen)
    post = post.union(box_from(-IR_RI - 0.5, -14.6, -5.0, 5.0, yz1, yz1 + 2.0))           # Brücke oben nach innen (Finger wandert beim Heben nach innen)
    post = post.union(box_from(-IR_RI - 0.5, -YBAR_R, -5.0, 5.0, yz0 - 1.4, yz0))          # Leiste unten nach innen (über der M3-Spitze)
    post = post.cut(box_from(-(YF["r"][1] + 3.4), -14.0, -6.0, 3.3, yz0, yz1))     # offen zur Einschwenkseite (-y)
    # Lasche für den Draht von Servo A, Tasche für Servo B
    r = r.union(lug_a()).union(pocket_b())
    # Innen bei ±y eben (Anlage der Lageraugen des Motorrohrs, deren Ecken beim Kippen um y bis r 5,3 um die Achse kreisen)
    for s in (-1, 1):
        r = r.cut(box_from(-5.9, 5.9, -IR_RI if s < 0 else 0, IR_RI if s > 0 else 0, -6, 6))
    r = r.cut(cyl(2 * IR_RI, -6, 6))
    r = r.union(post)                   # erst nach der Bohrung: Leiste und Brücke ragen nach innen
    # Bohrungen
    for s in (-1, 1):
        r = r.cut(cyl_between(3.2, (s * (IR_RI - 1), 0, 0), (s * (IR_RO + 1), 0, 0)))
        r = r.cut(cyl_between(2.5, (0, s * (IR_RI - 1), 0), (0, s * (IR_RO + 1), 0)))
    return r


def motor_tube():
    z0, z1 = NOZZLE, MOTOR_TOP + MT_STOP_T
    t = tube(2 * MT_RO, 2 * MT_RI, z0, z1)
    t = t.union(tube(2 * MT_RO, MT_STOP_ID, MOTOR_TOP, z1))                      # Kragen über dem Motor
    for phi in (45, 135, 225, 315):                                              # Quetschrippen
        rib = box_from(MT_RIB_D / 2, MT_RI + 0.2, -0.6, 0.6, z0 + 1.0, MOTOR_TOP)
        t = t.union(rot(rib, (0, 0, 1), phi))
    t = t.cut(cq.Workplane("XY").add(cq.Solid.makeCone(MT_RI + 0.8, MT_RI - 0.2, 1.0, Vector(0, 0, z0 - 0.001))))  # Einführschräge
    # Lageraugen ±y mit Fase darunter (stützenfrei)
    for phi in (90, 270):
        d = YBOSS["r_out"] - (MT_RO - 0.5)
        prof = [(MT_RO - 0.5, YBOSS["z"][0] - d), (YBOSS["r_out"], YBOSS["z"][0]), (YBOSS["r_out"], YBOSS["z"][1]),
                (MT_RO - 0.5, YBOSS["z"][1])]
        t = t.union(prism_rz(prof, YBOSS["w"], phi).intersect(cyl(2 * (IR_RI - 0.3), -20, 20)))   # Ecken rund: geht durch die Ringbohrung
    # Finger des y-Anschlags bei -x, mit Fase darunter
    t = t.union(prism_rz(yfinger_profile(), YF["w"], 180.0))
    # Rauten im Rohr außerhalb des Rumpfs (z NOZZLE + Ring … -14), 45°-Kanten: stützenfrei
    n, w, h, pitch = 8, 8.0, 11.0, 6.5
    k, zc = 0, NOZZLE + MT_BOT_RING + h / 2 + 1.0
    while zc + h / 2 < -14.0:
        for i in range(n):
            phi = 360.0 / n * i + (22.5 if k % 2 else 0.0)
            dia = cq.Workplane("YZ").polyline([(0, -h / 2), (w / 2, 0), (0, h / 2), (-w / 2, 0)]).close().extrude(6.0)
            dia = dia.translate((MT_RI - 1.0, 0, zc))
            t = t.cut(rot(dia, (0, 0, 1), phi))
        k += 1
        zc += pitch
    # Rauten auch im Rumpf, zwischen Lageraugen, Lasche und Finger (bei 45° nur unten: dort sitzt oben die Lasche B)
    for zc in (-10.0, 9.5):
        for phi in (45, 135, 225, 315):
            if phi == 45 and zc > 0:
                continue
            dia = cq.Workplane("YZ").polyline([(0, -4.0), (3.6, 0), (0, 4.0), (-3.6, 0)]).close().extrude(6.0)
            t = t.cut(rot(dia.translate((MT_RI - 1.0, 0, zc)), (0, 0, 1), phi))
    # Lasche für den Draht von Servo B
    t = t.union(lug_b())
    # Bohrungen: y-Achse Durchgang Ø 3,2
    for s in (-1, 1):
        t = t.cut(cyl_between(3.2, (0, s * (MT_RI - 0.5), 0), (0, s * (YBOSS["r_out"] + 1), 0)))
    return t


def motor():
    return cyl(MOTOR_D, NOZZLE, MOTOR_TOP)


def rohr_a():
    return tube(2 * (R_T + TUBE_WALL), 2 * R_T, EDGE, 60.0)


# ============================================================================ Gestänge je Lage


def joint_points(tx, ty):
    """Laschenlöcher: A in Weltkoordinaten (Innenrahmen um x gekippt), B im System des Innenrahmens (Motorrohr um y)."""
    return pt_ring(LUG_A, tx), pt_tube(LUG_B, 0.0, ty)


def horn_dir(sv, phi_deg):
    p = math.radians(phi_deg)
    return sv["en"] * (-math.cos(p)) + Vector(0, 0, 1) * math.sin(p)       # Mitte: waagrecht nach innen


def horn_hole(sv, phi_deg):
    """Loch im Servohebel (in der Hebelebene)."""
    return sv["S"] + horn_dir(sv, phi_deg) * sv["R"]


def solve_horn(sv, lug):
    """Servowinkel, bei dem Hebelloch und Laschenloch genau eine Drahtlänge auseinander liegen (nahe der Mitte).
    Beide Löcher liegen in der Hebelebene: das Gestänge ist eben."""
    f = lambda d: (horn_hole(sv, d) - lug).Length - sv["rod"]
    lo, hi = -80.0, 80.0
    # der Draht hängt nach unten: größerer Winkel hebt das Hebelloch; f steigt mit d
    if f(lo) > 0 or f(hi) < 0:
        return None
    for _ in range(60):
        mid = (lo + hi) / 2
        if f(mid) > 0:
            hi = mid
        else:
            lo = mid
    return (lo + hi) / 2


def linkage(sv, lug, phi):
    """Hebel, Draht (gerade, ROD_S vor der Hebelebene) und die beiden Z-Enden durch Hebel- und Laschenloch."""
    es, c0 = sv["es"], sv["S"]
    hdir = horn_dir(sv, phi)
    pl = cq.Plane(origin=c0.toTuple(), xDir=hdir.toTuple(), normal=es.toTuple())
    horn = cq.Workplane(pl).center((sv["R"] + 2.5) / 2, 0).box(sv["R"] + 2.5, HORN_W, HORN_T).val()
    horn = horn.fuse(cyl_between(2 * HUB_R, c0 - es * (HORN_T / 2), c0 + es * (HORN_T / 2)).val())
    top, bot = horn_hole(sv, phi) + es * ROD_S, lug + es * ROD_S
    d = (top - bot).normalized()
    rod = cyl_between(WIRE_D, top, bot).val()
    a1 = top - es * (ROD_S + HORN_T / 2 + WIRE_D / 2)
    b1 = bot - es * (ROD_S + LUG_T / 2 + WIRE_D / 2)
    z = cyl_between(WIRE_D, top, a1).val().fuse(cyl_between(WIRE_D, a1, a1 + d * TAIL).val())
    z = z.fuse(cyl_between(WIRE_D, bot, b1).val()).fuse(cyl_between(WIRE_D, b1, b1 - d * TAIL).val())
    return {"Hebel": horn, "Draht": rod, "Z-Ende": z}


# ============================================================================ Baugruppe


class Model:
    def __init__(self):
        t0 = time.time()
        self.outer = outer_frame().val()
        self.ring = inner_ring().val()
        self.tube = motor_tube().val()
        self.motor = motor().val()
        self.servo_a = servo_body(SV_A).val()
        self.servo_b = servo_body(SV_B).val()
        self.rohr = rohr_a().val()
        self.pocket = pocket_b().val()          # nur für die Prüfung (steckt auch im Innenrahmen)
        self.lug_a = lug_a().val()
        self.lug_b = lug_b().val()
        self.screws_a = servo_screws(SV_A, -1).val()
        self.screws_b = servo_screws(SV_B, +1).val()
        print(f"  gebaut in {time.time() - t0:.1f} s")

    def pose(self, tx=0.0, ty=0.0):
        """Alle Teile in der Lage (tx um x, ty um y). Gibt dict name -> (shape, gruppe) zurück, oder None ohne Lösung."""
        pa, pb = joint_points(tx, ty)
        fa, fb = solve_horn(SV_A, pa), solve_horn(SV_B, pb)
        if fa is None or fb is None:
            return None, (fa, fb)
        d = {"Außenrahmen": (self.outer, "fest"), "Servo A": (self.servo_a, "fest"), "Rohr A": (self.rohr, "rumpf"),
             "Innenrahmen": (pose_ring(self.ring, tx), "ring"), "Tasche B": (pose_ring(self.pocket, tx), "ring"),
             "Lasche A": (pose_ring(self.lug_a, tx), "ring"), "Servo B": (pose_ring(self.servo_b, tx), "ring"),
             "Motorrohr": (pose_tube(self.tube, tx, ty), "rohr"), "Motor": (pose_tube(self.motor, tx, ty), "rohr"),
             "Lasche B": (pose_tube(self.lug_b, tx, ty), "rohr"),
             "Schrauben A": (self.screws_a, "fest"), "Schrauben B": (pose_ring(self.screws_b, tx), "ring")}
        for k, s in linkage(SV_A, pa, fa).items():
            d[f"{k} A"] = (s, "gestänge A")
        for k, s in linkage(SV_B, pb, fb).items():
            d[f"{k} B"] = (pose_ring(s, tx), "gestänge B")
        return d, (fa, fb)


# Gewollte Berührungen: Hebel auf der Welle, Z-Enden in Hebel- und Laschenloch, Motor im Rohr, Rahmen im Rohr A
ALLOWED = {frozenset(p) for p in [("Hebel A", "Servo A"), ("Hebel B", "Servo B"), ("Motor", "Motorrohr"),
                                  ("Rohr A", "Außenrahmen"), ("Servo A", "Außenrahmen"),
                                  ("Z-Ende A", "Hebel A"), ("Z-Ende B", "Hebel B"), ("Z-Ende A", "Draht A"),
                                  ("Z-Ende B", "Draht B"), ("Z-Ende A", "Innenrahmen"), ("Z-Ende A", "Lasche A"),
                                  ("Z-Ende B", "Motorrohr"), ("Z-Ende B", "Lasche B")]}
# Anschlagpaare (dort berühren sich Innenrahmen/Außenrahmen bzw. Motorrohr/Innenrahmen nur an den Anschlägen und über die
# Schrauben, Spalt 0,4–0,5). Tasche B, Lasche A und Lasche B stehen als eigene Teile in der Prüfung, damit ihr Spalt
# auch außerhalb des Fensters zählt.
STOP_PAIRS = {frozenset(("Innenrahmen", "Außenrahmen")): "x", frozenset(("Motorrohr", "Innenrahmen")): "y"}


def pair_distances(d, names=None):
    names = names or list(d)
    out = []
    for i, a in enumerate(names):
        for b in names[i + 1:]:
            ga, gb = d[a][1], d[b][1]
            if ga == gb or {ga, gb} <= {"fest", "rumpf"}:
                continue
            if frozenset((a, b)) in ALLOWED:
                continue
            sa, sb = d[a][0], d[b][0]
            ba, bb = sa.BoundingBox(), sb.BoundingBox()
            gap = max(ba.xmin - bb.xmax, bb.xmin - ba.xmax, ba.ymin - bb.ymax, bb.ymin - ba.ymax, ba.zmin - bb.zmax, bb.zmin - ba.zmax)
            if gap > 3.0:
                continue
            out.append((a, b, sa.distance(sb)))
    return out


def check(model):
    print("Kollisionsprüfung (kleinster Abstand je Paar, mm):")
    res = {}
    poses = [(tx, ty) for tx in (-STOP_DEG, -WINDOW_DEG, 0.0, WINDOW_DEG, STOP_DEG) for ty in (-STOP_DEG, -WINDOW_DEG, 0.0, WINDOW_DEG, STOP_DEG)]
    worst_window = (99.0, None)
    worst_stop = (99.0, None)
    per_pose = {}                       # kleinster Abstand je Lage ohne die Anschlagpaare: (mm, Paar)
    for tx, ty in poses:
        d, (fa, fb) = model.pose(tx, ty)
        if d is None:
            print(f"  ({tx:+.1f}, {ty:+.1f}): Gestänge ohne Lösung")
            continue
        for a, b, dist in pair_distances(d):
            key = frozenset((a, b))
            in_window = abs(tx) <= WINDOW_DEG + 1e-6 and abs(ty) <= WINDOW_DEG + 1e-6
            is_stop = key in STOP_PAIRS
            res.setdefault(key, []).append((tx, ty, dist))
            if in_window and not is_stop and dist < worst_window[0]:
                worst_window = (dist, (a, b, tx, ty))
            if not in_window and not is_stop and dist < worst_stop[0]:
                worst_stop = (dist, (a, b, tx, ty))
    # Raster je Lage: nur Paare, deren Abstand sich beim Schwenken ändert (feste Spalte wie die Hebelnabe an der Wand
    # stehen getrennt) und keine Anschlagpaare
    const = {k: v[0][2] for k, v in res.items() if max(r[2] for r in v) - min(r[2] for r in v) < 0.02}
    for k, v in res.items():
        if k in STOP_PAIRS or k in const:
            continue
        for tx, ty, dist in v:
            if dist < per_pose.get((tx, ty), (99.0, None))[0]:
                per_pose[(tx, ty)] = (dist, tuple(sorted(k)))
    per_pose["const"] = sorted(((d, tuple(sorted(k))) for k, d in const.items()))[:2]
    rows = sorted(((min(v, key=lambda r: r[2]), k) for k, v in res.items()), key=lambda r: r[0][2])
    for (tx, ty, dist), k in rows[:16]:
        a, b = sorted(k)
        print(f"  {a:14s} ↔ {b:14s} {dist:5.2f} bei ({tx:+5.1f}°, {ty:+5.1f}°){'  fest' if k in const else ''}")
    print(f"  im Fenster ±{WINDOW_DEG:.0f}° (ohne die Anschlagpaare): kleinster Abstand {worst_window[0]:.2f} mm {worst_window[1]}")
    print(f"  bis zum Anschlag ±{STOP_DEG}° (ohne die Anschlagpaare): kleinster Abstand {worst_stop[0]:.2f} mm {worst_stop[1]}")
    return rows, worst_window, worst_stop, per_pose


MAG_R, MAG_TOP = 16.0, 205.0 + NOZZLE     # späteres Magazin (2 × E12 mit Kolben, Klinken), Hülle r 16 bis 205 mm über der Düse
MAG_DEG = 9.0                            # so weit lässt Rohr A das Magazin kippen (cad/tools/kardan_v2_drehpunkt.py)


def magazine_check(model, deg=MAG_DEG, n=16):
    """Hülle des späteren Magazins (Zylinder r 16, Düse bis 205 mm darüber) um deg in n Richtungen gekippt: Abstand zu
    allem außer Motorrohr, Motor, Lasche B (das Magazin ersetzt sie) und dem Ring des Innenrahmens selbst (das Magazin
    läuft darin). Servo B, seine Tasche, Hebel und Draht B schwenken mit dem Innenrahmen und zählen."""
    mag = cyl(2 * MAG_R, NOZZLE, MAG_TOP).val()
    worst = (99.0, None)
    for i in range(n):
        psi = 360.0 * i / n
        tx, ty = -deg * math.sin(math.radians(psi)), deg * math.cos(math.radians(psi))
        d, _ = model.pose(tx, ty)
        if d is None:
            continue
        m = pose_tube(mag, tx, ty)
        for name, (shape, group) in d.items():
            if group == "rohr" or name == "Innenrahmen" or name == "Z-Ende B":
                continue
            dist = m.distance(shape)
            if dist < worst[0]:
                worst = (dist, (name, round(tx, 1), round(ty, 1)))
    print(f"Magazin-Hülle (r {MAG_R:.0f}, bis {MAG_TOP - NOZZLE:.0f} mm über der Düse) bei {deg:.0f}° Kippung in {n} Richtungen: "
          f"kleinster Abstand {worst[0]:.2f} mm {worst[1]}")
    return worst


SHORT = {"Außenrahmen": "Rahmen", "Innenrahmen": "Ring", "Motorrohr": "Rohr"}


def plot_check(per_pose, sa, servo_range):
    """Prüfbild: kleinster Abstand je Lage (ohne Anschlagpaare) als Raster, dazu die gemessenen Anschläge."""
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    from matplotlib.colors import LinearSegmentedColormap
    angs = (-STOP_DEG, -WINDOW_DEG, 0.0, WINDOW_DEG, STOP_DEG)
    grid = [[per_pose.get((tx, ty), (float("nan"), None))[0] for tx in angs] for ty in angs[::-1]]
    INK, INK2 = "#191919", "#666666"
    plt.rcParams.update({"font.family": "DejaVu Sans", "font.size": 10})
    fig, ax = plt.subplots(figsize=(8.6, 7.0))
    cmap = LinearSegmentedColormap.from_list("blau", ["#f2f7fd", "#257de0"])
    ax.imshow(grid, cmap=cmap, vmin=0.0, vmax=3.0)
    for i, ty in enumerate(angs[::-1]):
        for j, tx in enumerate(angs):
            v, pair = per_pose.get((tx, ty), (float("nan"), None))
            lab = "" if pair is None else " ↔ ".join(SHORT.get(n, n) for n in pair)
            ax.text(j, i - 0.12, f"{v:.2f} mm".replace(".", ","), ha="center", va="center", fontsize=10.5, color=INK)
            ax.text(j, i + 0.22, lab, ha="center", va="center", fontsize=7.4, color=INK2)
    ax.add_patch(plt.Rectangle((0.5, 0.5), 3, 3, fill=False, ec=INK, lw=1.6))
    ax.text(3.45, 0.62, f"Fenster ±{WINDOW_DEG:.0f}°", ha="right", va="top", fontsize=8.5, color=INK)
    lbl = [f"{a:+.1f}°".replace(".", ",") for a in angs]
    ax.set_xticks(range(5), lbl)
    ax.set_yticks(range(5), lbl[::-1])
    ax.set_xlabel("Kippen um x (Innenrahmen, Servo A)", color=INK)
    ax.set_ylabel("Kippen um y (Motorrohr, Servo B)", color=INK)
    for sp in ax.spines.values():
        sp.set_visible(False)
    ax.tick_params(colors=INK2, length=0)
    st = {f"{k[0]}{'+' if k[1] > 0 else '−'}": v for k, v in sa.items()}
    ax.set_title("Kardan v2: kleinster Spalt je Lage (ohne die Anschläge selbst)", color=INK, loc="left", fontsize=11)
    de = lambda x, f=".1f": format(x, f).replace(".", ",")
    sv = "; ".join(f"({de(a, '+.0f')}°, {de(b, '+.0f')}°): A {de(c, '+.0f')}°, B {de(d, '+.0f')}°" for a, b, c, d in servo_range[2:])
    line1 = "Anschläge am Modell gemessen: " + ", ".join(f"{k} {de(abs(v))}°" for k, v in st.items() if v is not None)
    line2 = (f"Servowinkel {sv}. Übersetzung A {de(RATIO_A, '.2f')} (Hebel {de(R_A)} mm, Draht {de(ROD_A, '.0f')} mm), "
             f"B {de(RATIO_B, '.2f')} (Hebel {de(R_B)} mm, Draht {de(ROD_B, '.0f')} mm).")
    cst = ", ".join(f"{' ↔ '.join(SHORT.get(n, n) for n in pr)} {de(d, '.2f')} mm" for d, pr in per_pose.get("const", []))
    line3 = f"Nicht gezählt: Axialspiel 0,40 mm an den Lageraugen (gewollt); feste Spalte {cst}."
    fig.text(0.02, 0.015, line1 + "\n" + line2 + "\n" + line3, fontsize=7.6, color=INK2)
    fig.tight_layout(rect=(0, 0.08, 1, 1))
    fig.savefig(IMG / "kardan_v2_pruefung.png", dpi=150)
    plt.close(fig)


def montage_check(model):
    """Einbauweg prüfen. 1) Motorrohr um TUBE_IN verdreht von oben in den Innenrahmen (mit Servo B) senken, zurückdrehen.
    2) Innenrahmen mit Motorrohr und Servo B um RING_IN verdreht von oben in den Außenrahmen senken, zurückdrehen (Servo A
    kommt danach). Gibt den kleinsten Abstand je Weg zurück."""
    res = {}
    for name, moving, obst, ang, z_top in (("Motorrohr", [model.tube], [model.ring, model.servo_b], TUBE_IN, 45.0),
                                           ("Innenrahmen", [model.ring, model.tube, model.servo_b], [model.outer], RING_IN, 45.0)):
        worst = (99.0, None)
        steps = [(ang, z) for z in [z_top - k * 1.5 for k in range(int(z_top / 1.5) + 1)]]
        steps += [(ang * (1 - k / 10), 0.0) for k in range(1, 11)]
        for a, z in steps:
            for part in moving:
                q = rot(part, (0, 0, 1), a).translate(Vector(0, 0, z))
                for o in obst:
                    dist = q.distance(o)
                    if dist < worst[0]:
                        worst = (dist, (round(a, 1), round(z, 1)))
        res[name] = worst
        print(f"Montage {name}: um {ang:+.0f}° verdreht von oben einsetzen und zurückdrehen, kleinster Abstand "
              f"{worst[0]:.2f} mm bei (Drehung, z) = {worst[1]}")
    return res


def probe_pockets(model):
    """Probestücke zum Anprobieren der Servos vor dem großen Druck: Halter A mit einem Stück Außenrahmen, Tasche B mit
    einem Stück Innenrahmen."""
    pa = cq.Workplane().add(model.outer).intersect(box_from(-16.0, 12.0, 20.0, 40.0, OR_Z[0] - 2.0, 60.0)).val()
    pb = cq.Workplane().add(model.ring).intersect(box_from(14.0, 40.0, -14.0, 3.0, -10.0, 60.0)).val()
    return pa, pb


def stop_angles(model):
    """Wo die Anschläge wirklich greifen: Winkel, bei dem Finger und Gabel sich berühren (Bisektion auf den Abstand)."""
    out = {}
    for axis in ("x", "y"):
        for sgn in (1, -1):
            lo, hi = 0.0, STOP_DEG + 2.0       # nicht weiter: dort dreht sich der Finger im Modell an der Gabel vorbei

            def dist(a):
                tx, ty = (sgn * a, 0.0) if axis == "x" else (0.0, sgn * a)
                if axis == "x":
                    return pose_ring(model.ring, tx).distance(model.outer)
                return pose_tube(model.tube, 0.0, ty).distance(model.ring)
            if dist(hi) > 0.01:
                out[(axis, sgn)] = None
                continue
            for _ in range(22):
                mid = (lo + hi) / 2
                if dist(mid) > 0.005:
                    lo = mid
                else:
                    hi = mid
            out[(axis, sgn)] = sgn * (lo + hi) / 2
    return out


# ============================================================================ Massen und Festigkeit

WIRE_LEN = (ROD_A + 2 * (ROD_S + 3.0 + TAIL)) + (ROD_B + 2 * (ROD_S + 3.0 + TAIL))   # Draht gestreckt, beide Gestänge


def masses(model):
    wire = 7.85e-3 * math.pi * (WIRE_D / 2) ** 2 * WIRE_LEN
    rows = [("Außenrahmen mit Halter A (PETG)", model.outer.Volume() * RHO_PETG),
            ("Innenrahmen mit Tasche B (PETG)", model.ring.Volume() * RHO_PETG),
            ("Motorrohr (PETG)", model.tube.Volume() * RHO_PETG),
            ("2 × Servo W5652H", 2 * SERVO["m"]),
            ("2 Alu-Hebel", 1.6),
            ("Schrauben M3 (2 × 20, 3 × 8), 4 × M2 (Servolaschen)", 4.4),
            (f"Stahldraht Ø 2 ({WIRE_LEN:.0f} mm)", wire)]
    return rows


def strength():
    """Handrechnung der kritischen Stellen. Lasten: Schubspitze 30 N [E20, Annahme], 10 g Stoß auf die schwenkende
    Masse (~0,15 kg), Drahtkraft aus dem Spitzenmoment 0,52 N·m (cad/tools/kardan_v2_traegheit.py)."""
    F_T, F_shock = 30.0, 0.15 * 9.81 * 10
    rows = []
    # M3-Achsen: je Seite die Hälfte der Last, Biegung über den Spalt (0,5 mm) + halbe Lochlänge
    for name, span in (("Achse x (M3, Außen- zu Innenrahmen)", 0.5 + 2.0), ("Achse y (M3, Innenrahmen zu Motorrohr)", 0.4 + 1.8)):
        F = max(F_T, F_shock) / 2
        sig = F * span / (math.pi * 2.4 ** 3 / 32)
        rows.append((name, f"{F:.0f} N je Schraube, Biegung {sig:.0f} MPa (Stahl 8.8: 640)"))
    rows.append(("Lochleibung Motorrohr (Ø 3 × 3,6 mm)", f"{max(F_T, F_shock) / 2 / (3 * 3.6):.1f} MPa (PETG ~50, Kriechen ab ~10)"))
    rows.append(("Lochleibung Innenrahmen ±x (Ø 3 × 4 mm)", f"{max(F_T, F_shock) / 2 / (3 * 4):.1f} MPa"))
    tau = F_T / (math.pi * MT_BORE * MT_STOP_T)
    rows.append(("Kragen über dem Motor, Abscheren", f"{tau:.2f} MPa"))
    W = XBOSS["w"] * (XBOSS["z"][1] - XBOSS["z"][0]) ** 2 / 6
    rows.append(("Lagerbock Außenrahmen, Biegung", f"{max(F_T, F_shock) / 2 * 6 / W:.1f} MPa"))
    area = math.pi * (LIP["ro"] ** 2 - R_T ** 2)
    rows.append(("Kragen auf der Rohrkante (Pappe)", f"{F_T / area:.2f} MPa auf {area:.0f} mm²"))
    for tag, a, r, rod in (("A", A_A, R_A, ROD_A), ("B", A_B, R_B, ROD_B)):
        F = 0.52 / (a * 1e-3)
        euler = math.pi ** 2 * 200e3 * (math.pi * WIRE_D ** 4 / 64) / rod ** 2
        rows.append((f"Draht {tag} im Spitzenmoment", f"{F:.0f} N; Servomoment {F * r * 1e-3:.3f} N·m "
                     f"({F * r * 1e-3 / 0.41 * 100:.0f} % des Blockiermoments); Knicklast {euler:.0f} N; "
                     f"Lochleibung Lasche {F / (WIRE_D * LUG_T):.1f} MPa"))
    # Servobefestigung: Drahtkraft (parallel zur Rohrachse) greift in der Hebelebene an, GAP + front vor den Laschen. Das
    # kippt das Servo um die Laschen; die beiden M2 (26,5 auseinander) nehmen das als Zug/Druck parallel zur Welle auf.
    F = 0.52 / (min(A_A, A_B) * 1e-3)
    pull = F * (GAP + TAB["front"]) / (SERVO["L"] + 2 * TAB["hole_off"])
    thread = math.pi * TAB["hole"] * PLATE_T                     # Scherfläche des Gewindes in der Platte (nur Platte)
    rows.append(("Laschenschrauben M2", f"Querkraft {F / 2:.0f} N je Schraube, Zug {pull:.0f} N; Gewinde in 3 mm PETG "
                 f"{pull / thread:.1f} MPa Scherung (gedruckt ~15). Wand zwischen Loch und Fenster "
                 f"{TAB['hole_off'] - TAB['hole'] / 2 - 0.2:.1f} mm, vom Gehäuse hinterlegt"))
    # Tasche B oben: die obere Laschenschraube zieht/drückt mit `pull` quer (y) auf die obere Leiste; die Wände tragen das
    # als Biegung quer zu den Druckschichten. Querschnitt der Tasche auf halber Höhe zwischen z 26 und der Schraube,
    # numerisch über ein Raster (Platte mit Fenster, Innen- und Außenwand, beschnitten auf den Kegel der Magazin-Hülle)
    sv = SV_B
    N, S, T, zt, zb = sv["N"], sv["Ss"], SERVO["T"], sv["z_top"], sv["z_bot"]
    y1, xi, xo, X1p = S + TAB_S[0], N - T / 2 - 0.2, N + T / 2 + 0.2, N + T / 2 + 2.6
    y0, yr = y1 - PLATE_T, S - GAP - SERVO["H"] - 0.25
    zs = 30.0
    rc = 16.6 + zs * math.tan(math.radians(9.0))
    yb = -6.0 + (zs - 24.0) / (zt + 4.0 - 24.0) * 1.8
    pts, h = [], 0.05
    for i in range(int((X1p - 15.0) / h)):
        x = 15.0 + (i + 0.5) * h
        for j in range(int((y1 - yr) / h)):
            y = yr + (j + 0.5) * h
            if math.hypot(x, y) < rc:
                continue
            if (x <= xi) or (x >= xo and y >= yb) or (y >= y0 and not xi < x < xo):
                pts.append(y)
    A = len(pts) * h * h
    yc = sum(pts) / len(pts)
    I = sum((y - yc) ** 2 for y in pts) * h * h
    Wb = I / max(y1 - yc, yc - yr)
    lever = zt + TAB["hole_off"] - 26.0
    rows.append(("Tasche B oben (z 30), Biegung quer", f"{A:.0f} mm², W {Wb:.0f} mm³; {pull:.0f} N × {lever:.1f} mm → "
                 f"{pull * lever / Wb:.1f} MPa quer zu den Schichten (~15–20)"))
    lig = 2.5 - LUG_HOLE / 2
    rows.append(("Laschen am Draht, Steg über dem Loch", f"{lig:.1f} mm; Ausscheren {F / (2 * lig * LUG_T):.1f} MPa "
                 f"(zwischen den Schichten ~15–20)"))
    return rows


# ============================================================================ Ausgabe


def export(model):
    OUT.mkdir(parents=True, exist_ok=True)
    for f in OUT.glob("Kardan_v2_Probe_Servotasche.stl"):
        f.unlink()
    # Drucklage: Außenrahmen mit dem Kragen aufs Bett, Innenrahmen mit der Unterseite, Motorrohr stehend (Düsenende unten)
    pa, pb = probe_pockets(model)
    items = [("Kardan_v2_Aussenrahmen.stl", model.outer, OR_Z[0] - LIP["t"]),
             ("Kardan_v2_Innenrahmen.stl", model.ring, IR_Z[0]),
             ("Kardan_v2_Motorrohr_E12_E20.stl", model.tube, NOZZLE),
             ("Kardan_v2_Probe_Halter_A.stl", pa, OR_Z[0] - LIP["t"]),
             ("Kardan_v2_Probe_Tasche_B.stl", pb, IR_Z[0])]
    for fn, s, zmin in items:
        exporters.export(cq.Workplane().add(s.translate(Vector(0, 0, -zmin))), str(OUT / fn), tolerance=0.02, angularTolerance=0.1)
    return [i[0] for i in items]


def export_assembly(model, tx=0.0, ty=0.0, exts=("glb", "step")):
    """Ganzer Kardan zusammengebaut (Lage tx/ty) als farbige Baugruppe: GLB für 3D-Viewer, STEP für CAD. Rohr A halb
    durchsichtig. Tasche B, Lasche A und Lasche B stecken schon in Innenrahmen bzw. Motorrohr und fehlen deshalb."""
    d, _ = model.pose(tx, ty)
    assy = cq.Assembly(name="Kardan_v2")
    for k, (shape, _g) in d.items():
        if k in ("Tasche B", "Lasche A", "Lasche B"):
            continue
        r, g, b = colour(k)
        a = 0.25 if k == "Rohr A" else 1.0
        assy.add(shape, name=k.replace(" ", "_").replace("ß", "ss").replace("ä", "ae").replace("Ä", "Ae"),
                 color=cq.Color(r, g, b, a))
    out = []
    tag = "" if (tx, ty) == (0.0, 0.0) else f"_{tx:+.0f}_{ty:+.0f}"
    for ext in exts:
        f = OUT / f"Kardan_v2_Baugruppe{tag}.{ext}"
        assy.save(str(f))
        out.append(f.name)
    return out


def manifest(parts, name):
    import build
    d = build.EXPORT / "render" / name
    d.mkdir(parents=True, exist_ok=True)
    for f in d.glob("*.stl"):
        f.unlink()
    items = []
    for i, (pname, shape, col) in enumerate(parts):
        f = d / f"{i:03d}.stl"
        exporters.export(cq.Workplane().add(shape), str(f), tolerance=0.03, angularTolerance=0.15)
        items.append({"file": f.name, "name": pname, "color": col, "group": "kardan"})
    (d / "manifest.json").write_text(json.dumps(items, indent=1, ensure_ascii=False), encoding="utf-8")
    return d


COL = {"Außenrahmen": (0.45, 0.62, 0.38), "Innenrahmen": (0.66, 0.48, 0.40), "Motorrohr": (0.25, 0.45, 0.75),
       "Motor": (0.65, 0.35, 0.20), "Servo": (0.15, 0.15, 0.15), "Gestänge": (0.80, 0.80, 0.85), "Rohr A": (0.93, 0.90, 0.82),
       "Schrauben": (0.85, 0.75, 0.30)}


def colour(name):
    for k, v in COL.items():
        if name.startswith(k):
            return v
    if name.startswith(("Hebel", "Draht", "Z-Ende")):
        return COL["Gestänge"]
    return (0.5, 0.5, 0.5)


RENDER_SKIP = ("Rohr A", "Tasche B", "Lasche A", "Lasche B")     # doppelt (stecken in Innenrahmen bzw. Motorrohr)


def main():
    t0 = time.time()
    print(f"Kardan v2: Übersetzung A {RATIO_A:.2f} (a = {A_A:.1f} mm, Hebel {R_A}), B {RATIO_B:.2f} (a = {A_B:.1f} mm, Hebel {R_B}); "
          f"Servo A N {N_A:.2f} S {S_A:.2f}, Welle z {SV_A['shaft_z']:.1f}; Servo B N {N_B} S {S_B}, Welle z {SV_B['shaft_z']:.1f}; "
          f"Schlitze x-Anschlag z {XSLOT[0]:.2f}…{XSLOT[1]:.2f}, y-Anschlag z {YSLOT[0]:.2f}…{YSLOT[1]:.2f}")
    m = Model()
    rows = masses(m)
    print("Massen (Volumen × 1,27 g/cm³, voll gedruckt; Kaufteile geschätzt):")
    for n, g in rows:
        print(f"  {n:52s} {g:5.1f} g")
    print(f"  {'gesamt':52s} {sum(g for _, g in rows):5.1f} g")
    for n, v in strength():
        print(f"  {n:42s} {v}")
    files = export(m)
    print("STL:", ", ".join(files))
    print("Baugruppe:", ", ".join(export_assembly(m) + export_assembly(m, WINDOW_DEG, WINDOW_DEG, ("glb",))))
    if "--quick" in sys.argv:
        return
    sa = stop_angles(m)
    print("Anschläge (gemessen am Modell):", {f"{k[0]}{'+' if k[1] > 0 else '-'}": (None if v is None else round(v, 2)) for k, v in sa.items()})
    rows_c, ww, ws, per_pose = check(m)
    servo_range = []
    for tx, ty in ((STOP_DEG, STOP_DEG), (-STOP_DEG, -STOP_DEG), (WINDOW_DEG, WINDOW_DEG), (-WINDOW_DEG, -WINDOW_DEG)):
        _, (fa, fb) = m.pose(tx, ty)
        servo_range.append((tx, ty, fa, fb))
    for tx, ty, fa, fb in servo_range:
        print(f"  Servowinkel bei ({tx:+.1f}°, {ty:+.1f}°): A {fa:+.1f}°, B {fb:+.1f}°")
    mag = magazine_check(model=m)
    mon = montage_check(m)
    json.dump({"ratio": {"A": RATIO_A, "B": RATIO_B}, "a_mm": {"A": A_A, "B": A_B}, "horn_mm": {"A": R_A, "B": R_B},
               "rod_mm": {"A": ROD_A, "B": ROD_B}, "stops": {f"{k[0]}{k[1]:+d}": v for k, v in sa.items()},
               "window_min_mm": ww[0], "stop_min_mm": ws[0], "masses_g": dict(rows),
               "servo": [dict(tx=a, ty=b, A=c, B=d) for a, b, c, d in servo_range],
               "magazine_min_mm": mag[0], "montage_min_mm": {k: v[0] for k, v in mon.items()}},
              open(OUT / "kardan_v2_check.json", "w", encoding="utf-8"), indent=1, ensure_ascii=False, default=str)
    plot_check(per_pose, sa, servo_range)
    if "--no-render" not in sys.argv:
        import build
        for name, (tx, ty), view in (("kardan_v2_iso", (0, 0), "tvc"), ("kardan_v2_gekippt", (WINDOW_DEG, WINDOW_DEG), "tvc"),
                                     ("kardan_v2_anschlag", (STOP_DEG, -STOP_DEG), "kardan_top")):
            d, _ = m.pose(tx, ty)
            parts = [(k, s, colour(k)) for k, (s, g) in d.items() if k not in RENDER_SKIP]
            build.render(manifest(parts, name), IMG / f"{name}.png", view)
        # Gestänge von +x/+y, ohne das lange Motorrohr (nur seine Lasche), damit die Kamera auf den Kardan zielt
        d, _ = m.pose(0.0, 0.0)
        skip = ("Rohr A", "Tasche B", "Lasche A", "Motorrohr", "Motor")
        parts = [(k, s, colour("Motorrohr" if k == "Lasche B" else k)) for k, (s, g) in d.items() if k not in skip]
        build.render(manifest(parts, "kardan_v2_gestaenge_z"), IMG / "kardan_v2_gestaenge_z.png", "kardan_link")
        # Servohalter von -x/+y: Servo A wird von hinten verschraubt, Servo B von vorn (Schrauben gelb)
        build.render(manifest(parts, "kardan_v2_servohalter"), IMG / "kardan_v2_servohalter.png", "kardan_back")
    print(f"fertig in {time.time() - t0:.0f} s")


if __name__ == "__main__":
    main()
