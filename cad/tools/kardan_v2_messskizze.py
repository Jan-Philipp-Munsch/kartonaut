"""Kardan v2: Messskizze für Servo, Motor und Rohr A vor dem Druck.

    python cad/tools/kardan_v2_messskizze.py      ->  docs/img/cad/kardan_v2_messen.png

Zeigt, welche Maße am W5652H, am Alu-Hebel, am Motor und an Rohr A nachzumessen sind, mit den Werten, die
cad/kardan_v2.py heute annimmt. Alle Zahlen kommen aus cad/kardan_v2.py.
"""
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "cad"))
import kardan_v2 as K        # noqa: E402

import matplotlib            # noqa: E402
matplotlib.use("Agg")
import matplotlib.pyplot as plt                         # noqa: E402
from matplotlib.patches import Rectangle, Circle        # noqa: E402

plt.rcParams.update({"font.family": "DejaVu Sans", "font.size": 9})
INK, DIM, EST, BODY = "#222", "#1f4e9c", "#c0392b", "#dfe6ee"
S, TB = K.SERVO, K.TAB


def fmt(v):
    return f"{v:.1f}".replace(".", ",").replace(",0", "") if abs(v - round(v)) < 1e-6 else f"{v:.1f}".replace(".", ",")


def dim(ax, p0, p1, off, text, c=DIM, vertical=False, fs=8.5):
    """Maßlinie zwischen p0 und p1, um off versetzt (senkrecht zur Linie)."""
    (x0, y0), (x1, y1) = p0, p1
    if vertical:
        xa = x0 + off
        ax.plot([x0, xa], [y0, y0], lw=0.4, c=c); ax.plot([x1, xa], [y1, y1], lw=0.4, c=c)
        ax.annotate("", (xa, y0), (xa, y1), arrowprops=dict(arrowstyle="<->", lw=0.8, color=c, shrinkA=0, shrinkB=0))
        ax.text(xa + (0.6 if off > 0 else -0.6), (y0 + y1) / 2, text, color=c, fontsize=fs, va="center",
                ha="left" if off > 0 else "right")
    else:
        ya = y0 + off
        ax.plot([x0, x0], [y0, ya], lw=0.4, c=c); ax.plot([x1, x1], [y1, ya], lw=0.4, c=c)
        ax.annotate("", (x0, ya), (x1, ya), arrowprops=dict(arrowstyle="<->", lw=0.8, color=c, shrinkA=0, shrinkB=0))
        ax.text((x0 + x1) / 2, ya + (0.5 if off > 0 else -0.5), text, color=c, fontsize=fs, ha="center",
                va="bottom" if off > 0 else "top")


def servo_side(ax):
    """Ansicht auf die Breitseite (die an der Wand liegt): Welle rechts, waagrecht aus der Stirnseite."""
    L, H = S["L"], S["H"]
    ax.add_patch(Rectangle((0, 0), H, L, fc=BODY, ec=INK, lw=1.2))
    zs = L - S["shaft_off"]
    ax.add_patch(Rectangle((H, zs - 2.0), S["spline"], 4.0, fc="#bbb", ec=INK, lw=0.9))          # Verzahnung
    ax.add_patch(Rectangle((H + S["spline"], zs - 1.0 - K.R_A), K.HORN_T, K.R_A + 4.5, fc="#999", ec=INK, lw=0.6, alpha=0.6))
    ax.add_patch(Circle((H + S["spline"] + K.HORN_T / 2, zs - K.R_A), 0.9, fc="white", ec=INK, lw=0.6))
    ax.plot([H - 3, H + 8], [zs, zs], lw=0.5, c=INK, ls=(0, (6, 2, 1, 2)))
    x1 = H - TB["front"]; x0 = x1 - TB["t"]                                                       # Laschenplatte
    ax.add_patch(Rectangle((x0, -TB["out"]), TB["t"], L + 2 * TB["out"], fc="#f3d9c8", ec=EST, lw=1.0))
    for zh in (-TB["hole_off"], L + TB["hole_off"]):
        ax.plot([x0 - 0.8, x1 + 0.8], [zh, zh], lw=0.6, c=EST, ls=(0, (3, 1.5)))
    ax.add_patch(Rectangle((-2.0, 0.4), 2.0, 3.5, fc="#f3d9c8", ec=EST, lw=1.0))                    # Kabel
    dim(ax, (0, L + TB["out"]), (H, L + TB["out"]), 4.5, f"{fmt(H)}  (1)")
    dim(ax, (0, 0), (0, L), -4.5, f"{fmt(L)}  (1)", vertical=True)
    dim(ax, (H, zs), (H, L), 9.0, f"{fmt(S['shaft_off'])}  (2)", vertical=True, c=EST)
    dim(ax, (H, zs + 2.0), (H + S["spline"], zs + 2.0), 3.0, f"{fmt(S['spline'])}  (3)", fs=8)
    dim(ax, (x1, -TB["out"]), (H, -TB["out"]), -3.0, f"{fmt(TB['front'])}  (4)", c=EST)
    dim(ax, (0, -TB["out"]), (x0, -TB["out"]), -3.0, f"{fmt(H - TB['front'] - TB['t'])}", c=DIM, fs=8)
    dim(ax, (x1, -TB["hole_off"]), (x1, L + TB["hole_off"]), 3.0, f"{fmt(L + 2 * TB['hole_off'])}  (5)", vertical=True)
    ax.text(H / 2 - 4.5, L / 2 + 2, "Breitseite\n(liegt an der Wand)", ha="center", va="center", fontsize=8.5, color="#555")
    ax.text(0.5, 5.5, "Kabel?  (9)", ha="left", va="center", fontsize=8.5, color=EST)
    ax.text(H + S["spline"] + 2.2, zs - K.R_A - 1.6, "Loch für\nden Draht  (8)", fontsize=8, color="#555")
    ax.set_title("Servo W5652H, Blick auf die Breitseite", fontsize=10, loc="left")


def servo_end(ax):
    """Blick auf die schmale Stirnseite mit der Verzahnung; dahinter die Laschenplatte."""
    L, T = S["L"], S["T"]
    ax.add_patch(Rectangle((-TB["w"] / 2, -TB["out"]), TB["w"], L + 2 * TB["out"], fc="#f3d9c8", ec=EST, lw=1.0))
    ax.add_patch(Rectangle((-T / 2, 0), T, L, fc=BODY, ec=INK, lw=1.2))
    zs = L - S["shaft_off"]
    ax.add_patch(Circle((0, zs), 2.0, fc="#bbb", ec=INK, lw=0.9))
    for zh in (-TB["hole_off"], L + TB["hole_off"]):
        ax.add_patch(Circle((0, zh), 0.8, fc="white", ec=EST, lw=0.8))
    dim(ax, (-T / 2, 0), (T / 2, 0), -6.0, f"{fmt(T)}  (1)")
    dim(ax, (-TB["w"] / 2, L + TB["out"]), (TB["w"] / 2, L + TB["out"]), 2.0, f"{fmt(TB['w'])}  (6)", c=EST)
    ax.text(0, zs - 3.2, "Welle\nmittig?  (7)", ha="center", va="top", fontsize=8.5, color=EST)
    ax.set_title("Stirnseite", fontsize=10, loc="left")


def table(ax):
    ax.axis("off")
    rows = [
        ("", "Was messen", "Modell", "gemessen"),
        ("(1)", "Gehäuse L × H × D (ohne Laschen)", f"{fmt(S['L'])} × {fmt(S['H'])} × {fmt(S['T'])}", ""),
        ("(2)", "Wellenmitte bis Ende des Gehäuses", fmt(S["shaft_off"]), ""),
        ("(3)", "Verzahnung: Überstand über der Stirnseite", fmt(S["spline"]), ""),
        ("(4)", "Laschen: Abstand zur Stirnseite; Dicke (Zeichnung: 10,5 über dem Boden)", f"{fmt(TB['front'])}; {fmt(TB['t'])}", ""),
        ("(5)", "Laschen: Lochabstand; Loch Ø; Schrauben dabei?", f"{fmt(S['L'] + 2 * TB['hole_off'])}; M2", ""),
        ("(6)", "Laschenplatte: Breite; mittig in der Dicke?", f"{fmt(TB['w'])}; ja", ""),
        ("(7)", "Welle mittig in der Dicke?", "ja", ""),
        ("(8)", "Alu-Hebel: Nabe Ø; Loch für Draht A / B", f"{fmt(2 * K.HUB_R)}; {fmt(K.R_A)} / {fmt(K.R_B)}", ""),
        ("(9)", "Kabel: Seite und Abstand vom Ende", "Rückseite, unten", ""),
        ("(10)", "Motor E12: Ø; Länge", f"{fmt(K.MOTOR_D)}; {fmt(K.MOTOR_L)}", "24 (Jan)"),
        ("(11)", "Rohr A: außen Ø (innen gemessen 72,5)", fmt(K.TUBE_ID + 2 * K.TUBE_WALL), ""),
        ("(12)", "Stahldraht: Ø (Löcher in Hebel und Laschen 2,2)", fmt(K.WIRE_D), ""),
    ]
    y = 0.97
    for i, r in enumerate(rows):
        w = "bold" if i == 0 else "normal"
        ax.text(0.00, y, r[0], fontsize=9, weight=w, va="top", color=EST if i in (2, 4, 6, 9) else INK)
        ax.text(0.05, y, r[1], fontsize=9, weight=w, va="top")
        ax.text(0.70, y, r[2], fontsize=9, weight=w, va="top")
        ax.text(0.88, y, r[3] if (i == 0 or r[3]) else "______", fontsize=9, weight=w, va="top", color=INK if (i == 0 or r[3]) else "#999")
        y -= 0.068
    ax.text(0.0, y - 0.01,
            "Blau = aus der FrSky-Zeichnung des W5652, rot = geschätzt; davon hängen Halter und Tasche ab.\n"
            "Wenn (1)–(9) passen, zuerst die beiden Probestücke drucken (Halter A, Tasche B).\n"
            "(8): Loch im Hebel für den Draht auf Ø 2,1–2,2 aufbohren, Abstand zur Wellenmitte wie angegeben.\n"
            "(10) passt: Bohrung 24,5 mit Quetschrippen auf 23,9 hält Motoren von etwa 23,9 bis 24,4 mm.",
            fontsize=8.5, va="top", color="#444", linespacing=1.4)


def main():
    fig = plt.figure(figsize=(15, 7.2))
    a1 = fig.add_axes([0.02, 0.06, 0.30, 0.86]); a2 = fig.add_axes([0.32, 0.06, 0.12, 0.86]); a3 = fig.add_axes([0.47, 0.06, 0.52, 0.86])
    servo_side(a1); servo_end(a2); table(a3)
    a1.set_xlim(-12, 33); a1.set_ylim(-11, 33)
    a2.set_xlim(-8, 8); a2.set_ylim(-11, 33)
    for a in (a1, a2):
        a.set_aspect("equal"); a.axis("off")
    fig.suptitle("Kardan v2: vor dem Druck nachmessen (Maße in mm)", x=0.02, ha="left", fontsize=12, weight="bold")
    out = K.IMG / "kardan_v2_messen.png"
    fig.savefig(out, dpi=120)
    print("geschrieben:", out.relative_to(ROOT))


if __name__ == "__main__":
    main()
