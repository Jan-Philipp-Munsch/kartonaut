"""Kardan v2: Skizze der Einbaudrehungen (Blick von oben), für die Bauanleitung.

    python cad/tools/kardan_v2_montage_skizze.py   ->  docs/img/cad/kardan_v2_montage.png

Links: Motorrohr um TUBE_IN verdreht von oben in den Innenrahmen (mit Servo B) senken, dann zurückdrehen, bis sein
Finger in der Gabel bei −x sitzt. Rechts: Innenrahmen mit Motorrohr um RING_IN verdreht von oben in den Außenrahmen
senken, dann zurückdrehen, bis der Finger in der Gabel bei 225° sitzt. Winkel und Radien aus cad/kardan_v2.py; der Einbauweg selbst ist in
kardan_v2.montage_check() mit den echten Körpern geprüft.
"""
import math
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "cad"))
import kardan_v2 as K        # noqa: E402

import matplotlib            # noqa: E402
matplotlib.use("Agg")
import matplotlib.pyplot as plt                                   # noqa: E402
from matplotlib.patches import Circle, Wedge, FancyArrowPatch     # noqa: E402

plt.rcParams.update({"font.family": "DejaVu Sans", "font.size": 9})
C_OUT, C_RING, C_TUBE, C_SERVO = "#7a9e63", "#a87b66", "#4073bf", "#999"


def pol(r, phi):
    return r * math.cos(math.radians(phi)), r * math.sin(math.radians(phi))


def finger(ax, r0, r1, phi, w, c, alpha=1.0, ls="-"):
    """Finger als radiales Rechteck der Breite w bei Winkel phi."""
    u = (math.cos(math.radians(phi)), math.sin(math.radians(phi)))
    t = (-u[1], u[0])
    pts = [(r0 * u[0] + s * w / 2 * t[0], r0 * u[1] + s * w / 2 * t[1]) for s in (-1, 1)]
    pts += [(r1 * u[0] + s * w / 2 * t[0], r1 * u[1] + s * w / 2 * t[1]) for s in (1, -1)]
    ax.add_patch(plt.Polygon(pts, fc=c, ec="#222", lw=0.8, alpha=alpha, ls=ls))


def fork(ax, r0, r1, phi, w, open_side):
    """Gabel (Draufsicht): zwei Wangen, die Wange auf der offenen Seite fehlt in Höhe des Schlitzes (gestrichelt)."""
    u = (math.cos(math.radians(phi)), math.sin(math.radians(phi)))
    t = (-u[1], u[0])
    for s in (-1, 1):
        ls = "--" if s == open_side else "-"
        a = (r0 * u[0] + s * w / 2 * t[0], r0 * u[1] + s * w / 2 * t[1])
        b = (r1 * u[0] + s * w / 2 * t[0], r1 * u[1] + s * w / 2 * t[1])
        ax.plot([a[0], b[0]], [a[1], b[1]], c="#222", lw=2.4 if s != open_side else 1.0, ls=ls)


def arrow(ax, r, phi0, phi1, c, text):
    ax.add_patch(FancyArrowPatch(pol(r, phi0), pol(r, phi1), connectionstyle=f"arc3,rad={-0.25 if phi1 > phi0 else 0.25}",
                                 arrowstyle="-|>", mutation_scale=14, lw=1.6, color=c))
    x, y = pol(r + 6.5, (phi0 + phi1) / 2)
    ax.text(x, y, text, color=c, ha="center", va="center", fontsize=9, weight="bold")


def rect(ax, x0, x1, y0, y1, c, alpha=1.0, ls="-", rot=0.0):
    """Rechteck (Draufsicht), um rot° um die Rohrachse gedreht."""
    a = math.radians(rot)
    pts = [(x * math.cos(a) - y * math.sin(a), x * math.sin(a) + y * math.cos(a)) for x, y in ((x0, y0), (x1, y0), (x1, y1), (x0, y1))]
    ax.add_patch(plt.Polygon(pts, fc=c, ec="#222", lw=0.8, alpha=alpha, ls=ls))


def axes_labels(ax):
    for phi, t in ((0, "x"), (180, "x"), (90, "y"), (270, "y")):
        x, y = pol(K.R_T + 3.0, phi)
        ax.text(x, y, t, ha="center", va="center", fontsize=9, color="#555")


def ring_parts(ax, rot=0.0, alpha=1.0, ls="-"):
    """Innenrahmen mit Lasche A und Servo B in seiner Tasche (Draufsicht)."""
    for r in (K.IR_RO, K.IR_RI):
        ax.add_patch(Circle((0, 0), r, fc="none", ec=C_RING, lw=1.5, ls=ls, alpha=alpha))
    la = K.LUG_A
    rect(ax, la.x - K.LUG_T / 2, la.x + K.LUG_T / 2, 16.0, K.A_A + 2.5, C_RING, alpha, ls, rot)
    sb = K.SV_B
    rect(ax, sb["N"] - K.SERVO["T"] / 2, sb["N"] + K.SERVO["T"] / 2, sb["Ss"] - K.GAP - K.SERVO["H"], sb["Ss"] - K.GAP,
         C_SERVO, alpha * 0.8, ls, rot)


def main():
    fig, (a1, a2) = plt.subplots(1, 2, figsize=(12, 6.2))
    # Schritt 1: Motorrohr in den Innenrahmen (Servo B sitzt schon in seiner Tasche), außerhalb des Außenrahmens
    a1.set_title(f"1. Motorrohr um {K.TUBE_IN:+.0f}° verdreht in den Innenrahmen, zurückdrehen", fontsize=10, loc="left")
    ring_parts(a1)
    fork(a1, K.MT_RO, K.YF["r"][1] + 3.4, 180.0, 6.6, 1)
    a1.add_patch(Circle((0, 0), K.MT_RO, fc="none", ec=C_TUBE, lw=1.5))
    finger(a1, K.MT_RO - 0.5, K.YF["r"][1], 180.0 + K.TUBE_IN, K.YF["w"], C_TUBE, alpha=0.35, ls="--")
    finger(a1, K.MT_RO - 0.5, K.YF["r"][1], 180.0, K.YF["w"], C_TUBE)
    for phi in (90, 270):
        finger(a1, K.MT_RO - 0.5, K.IR_RI - 0.3, phi, K.YBOSS["w"], C_TUBE, alpha=0.8)
        finger(a1, K.MT_RO - 0.5, K.IR_RI - 0.3, phi + K.TUBE_IN, K.YBOSS["w"], C_TUBE, alpha=0.25, ls="--")
    lb = K.LUG_B
    for rot, al, ls in ((K.TUBE_IN, 0.3, "--"), (0.0, 1.0, "-")):
        rect(a1, 6.0, K.A_B + 2.5, lb.y - K.LUG_T / 2, lb.y + K.LUG_T / 2, C_TUBE, al, ls, rot)
    arrow(a1, K.YF["r"][1] + 9, 180.0 + K.TUBE_IN, 182.0, C_TUBE, f"{-K.TUBE_IN:+.0f}°")
    x, y = pol(K.YF["r"][1] + 14, 160)
    a1.text(x, y, "Gabel y-Anschlag\nam Innenrahmen", fontsize=8, ha="center")
    a1.text(30, 25, "Lasche B schwenkt\nüber Lasche A", fontsize=8, ha="center", color=C_TUBE)
    a1.text(K.SV_B["N"] + 9, -4, "Servo B", fontsize=8, ha="left", color="#555")
    a1.text(0, -2, "y-Schrauben M3\njetzt eindrehen", ha="center", va="center", fontsize=8, color="#555")
    axes_labels(a1)
    # Schritt 2: Innenrahmen mit Motorrohr und Servo B in den Außenrahmen
    a2.set_title(f"2. Innenrahmen mit Motorrohr um {K.RING_IN:+.0f}° verdreht einsetzen, zurückdrehen", fontsize=10, loc="left")
    a2.add_patch(Circle((0, 0), K.OR_RO, fc="none", ec=C_OUT, lw=2.0))
    a2.add_patch(Circle((0, 0), K.OR_RI, fc="none", ec=C_OUT, lw=1.0))
    fork(a2, K.XFORK_R0, K.OR_RI, K.XSTOP_PHI, 7.2, -1)
    sa = K.SV_A                                                    # Halter A (Servo A kommt danach)
    rect(a2, sa["Ss"] - K.GAP - K.SERVO["H"], sa["Ss"] - K.GAP, sa["N"] - 6.5, sa["N"] + K.SERVO["T"] / 2, C_OUT, 0.5)
    a2.text(-2, sa["N"] + 7.5, "Halter A (Servo A danach)", fontsize=8, ha="center", color="#4d6b3a")
    ring_parts(a2, K.RING_IN, 0.35, "--")
    ring_parts(a2)
    finger(a2, K.IR_RO, K.XF["r"][1], K.XSTOP_PHI + K.RING_IN, K.XF["w"], C_RING, alpha=0.35, ls="--")
    finger(a2, K.IR_RO, K.XF["r"][1], K.XSTOP_PHI, K.XF["w"], C_RING)
    arrow(a2, K.XF["r"][1] + 3.5, K.XSTOP_PHI + K.RING_IN, K.XSTOP_PHI - 2, C_RING, f"{-K.RING_IN:+.0f}°")
    x, y = pol(K.XF["r"][1] + 9, K.XSTOP_PHI + 22)
    a2.text(x, y, "Gabel x-Anschlag\n(auf dieser Seite offen)", fontsize=8, ha="center")
    a2.text(0, -2, "von oben gesehen\nSpitze zum Betrachter", ha="center", va="center", fontsize=8, color="#555")
    axes_labels(a2)
    for ax in (a1, a2):
        ax.set_xlim(-46, 46); ax.set_ylim(-46, 46); ax.set_aspect("equal"); ax.axis("off")
    fig.suptitle("Kardan v2: Einbau der Anschlagfinger (grün Außenrahmen, braun Innenrahmen, blau Motorrohr, grau Servo B)",
                 x=0.02, ha="left", fontsize=11, weight="bold")
    fig.tight_layout(rect=(0, 0, 1, 0.93))
    out = K.IMG / "kardan_v2_montage.png"
    fig.savefig(out, dpi=120)
    print("geschrieben:", out.relative_to(ROOT))


if __name__ == "__main__":
    main()
