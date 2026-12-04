"""Explosionszeichnung Kartonaut 1 (Modulbauweise, Stand 2d): welche Teile wie zusammengehören.

    python cad/explode.py            # docs/img/bauanleitung/explosion.png (Blender 5.x, wie modular.py)

Die Teile kommen unverändert aus `modular.build_all()`. Jede Baugruppe wird entlang der Rakete verschoben (dz), die
Einbauten zusätzlich seitlich aus ihrem Rohr gezogen (dl). Danach wird alles liegend gedreht: Heck links, Spitze
rechts, Blick auf die Seite von Luke B (−y, Schalterbrett). Blender schreibt die Bildlage jedes Teils, damit die
Beschriftung danach an der richtigen Stelle sitzt.
"""
import json
import os
import subprocess
import sys
from pathlib import Path

os.environ.setdefault("MS_CONFIG", "erstflug")
import cadquery as cq
from PIL import Image, ImageDraw, ImageFont

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import modular  # noqa: E402
import build as B  # noqa: E402

OUT = HERE.parent / "docs" / "img" / "bauanleitung" / "explosion.png"

# (Namensanfang, dz entlang der Rakete, dl seitlich nach oben im Bild, Beschriftung oder None, oben/unten)
LAYOUT = [
    ("Motor TSP E12-0", -150, 0, "Motor TSP E12 (von unten ins Motorrohr)", "u"),
    ("Kardan", 0, 150, "Kardan mit 2 × W5652H (gebaut, sitzt in Rohr A)", "o"),
    ("Servo", 0, 150, None, ""),
    ("Gestänge", 0, 150, None, ""),
    ("Drahtbügel", 0, 150, None, ""),
    ("Servohebel", 0, 150, None, ""),
    ("Rohr A", 0, 0, "Rohr A 125 (Antrieb)", "u"),
    ("Schraubring J1", 55, 0, "Schraubring J1 (im Kuppler verklebt, T1 4 × M3)", "o"),
    ("Kuppler J1", 110, 0, "Kuppler J1 (in Rohr B verklebt)", "u"),
    ("Rohr B", 110, 0, "Rohr B 176 (Avionik), Luken A und B", "u"),
    ("Untere Scheibe", 70, 150, "Untere Scheibe (Steckerfenster, LoRa-Wendel)", "o"),
    ("LoRa-Wendel", 70, 150, None, ""),
    ("Schlitten mit Spant", 110, 150, "Schlitten mit Spant (Band, Zapfen B und C, GPS-Halter)", "o"),
    ("Platine rev B1", 110, 150, "Platine rev B1 mit Teensy", "o"),
    ("Teensy", 110, 150, None, ""),
    ("Stecker", 110, 150, None, ""),
    ("Akku 2S", 110, 150, "Akku 2S 450 mAh", "o"),
    ("Akku 1S", 110, 150, "Akku 1S", "o"),
    ("GPS-Modul", 110, 150, "GPS NEO-6M (unter dem Spant)", "o"),
    ("Schalterbrett", 110, 85, "Schalterbrett an Luke B", "u"),
    ("Hauptschalter", 110, 85, None, ""),
    ("USB-C", 110, 85, None, ""),
    ("Lade-LED", 110, 85, None, ""),
    ("XT30 Laden", 110, 85, None, ""),
    ("XH-3", 110, 85, None, ""),
    ("Rohr C", 230, 0, "Rohr C 195 (Bergung), T2/T3 4 × M3", "u"),
    ("CO₂-Modul", 110, 150, "CO2-Modul Ø 13 (Klammern auf dem Spant)", "o"),
    ("Fallschirm", 230, 150, "Fallschirm 125 cm", "o"),
    ("Spitze Schulter", 330, 0, None, ""),
    ("Spitze Holzplatte", 330, 0, None, ""),
    ("Spitze Klima", 330, 0, "Spitze Klima 8539", "u"),
]


def layout_of(name):
    for pre, dz, dl, label, side in LAYOUT:
        if name.startswith(pre):
            return dz, dl, label, side
    return None


def exploded_parts():
    out, labels = [], {}
    for name, shape, col, grp in modular.build_all():
        lay = layout_of(name)
        if lay is None:
            print("  ohne Platz in der Explosion, weggelassen:", name)
            continue
        dz, dl, label, side = lay
        s = shape.translate(cq.Vector(0, 0, dz)) if hasattr(shape, "translate") else shape
        s = s.rotate(cq.Vector(0, 0, 0), cq.Vector(0, 1, 0), 90)        # Rakete liegt: z → x, x → −z
        s = s.translate(cq.Vector(0, 0, dl))
        out.append((name, s, col, grp))
        if label:
            labels[name] = (label, side)
    return out, labels


def place(items, font, d, W):
    """Beschriftungen in Zeilen legen: keine Überlappung, Hinweislinie kreuzt keinen näheren Text."""
    lanes = {}                                   # je Zeile Liste von (x0, x1)
    out = []
    for x, y, label in sorted(items):
        tw = d.textlength(label, font=font)
        x0 = min(max(x - tw / 2, 10), W - tw - 10)
        for strict in (True, False):
            k = next((k for k in range(8) if all(x0 + tw + 18 < a or b + 18 < x0 for a, b in lanes.get(k, []))
                      and (not strict or all(not (a - 6 <= x <= b + 6) for j in range(k) for a, b in lanes.get(j, [])))), None)
            if k is not None:
                lanes.setdefault(k, []).append((x0, x0 + tw))
                out.append((x, y, x0, k, label))
                break
    return out, (max(lanes) + 1 if lanes else 0)


def annotate(png, pos_json, labels):
    pos = json.loads(Path(pos_json).read_text(encoding="utf-8"))
    im = Image.open(png).convert("RGB")
    W, H = im.size
    font = ImageFont.truetype("arial.ttf", 24)
    title = ImageFont.truetype("arialbd.ttf", 32)
    probe = ImageDraw.Draw(im)
    rows = {"o": [], "u": []}
    for name, (label, side) in labels.items():
        if name in pos:
            x, y = pos[name]
            rows[side].append((x * W, (1 - y) * H, label))
    placed = {k: place(v, font, probe, W) for k, v in rows.items()}
    LH = 34
    head = 110
    pad_top = head + placed["o"][1] * LH + 20
    pad_bot = placed["u"][1] * LH + 30
    canvas = Image.new("RGB", (W, H + pad_top + pad_bot), "white")
    canvas.paste(im, (0, pad_top))
    d = ImageDraw.Draw(canvas)
    d.text((24, 18), "Kartonaut 1: Explosionszeichnung (Stand 2e)", fill=(0, 0, 0), font=title)
    d.text((24, 62), "Heck links, Spitze rechts. Unten die Rohre, darüber die Einbauten, aus ihrem Rohr gezogen; "
           "Blick auf die Seite von Luke B. Rote Punkte: Lage des Teils.", fill=(90, 90, 90), font=font)
    for side, (items, n) in placed.items():
        for x, y, x0, k, label in items:
            y += pad_top
            ty = pad_top - 20 - k * LH - LH / 2 if side == "o" else pad_top + H + 15 + k * LH + LH / 2
            d.line((x, y, x, ty + (LH / 2 - 4 if side == "o" else -LH / 2 + 4)), fill=(70, 70, 70), width=2)
            d.ellipse((x - 5, y - 5, x + 5, y + 5), fill=(200, 30, 30))
            d.text((x0, ty), label, fill=(0, 0, 0), font=font, anchor="lm")
    canvas.save(png)


def main():
    parts, labels = exploded_parts()
    d = B.write_render_manifest(parts, "explosion")
    OUT.parent.mkdir(parents=True, exist_ok=True)
    B.render(d, OUT, "explode")
    pos = Path(str(OUT) + ".pos.json")
    if pos.exists():
        annotate(OUT, pos, labels)
        pos.unlink()
        print(OUT)


if __name__ == "__main__":
    main()
