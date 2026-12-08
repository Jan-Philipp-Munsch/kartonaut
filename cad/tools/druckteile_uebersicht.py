"""Übersichtsbild der Druckteile (docs/img/cad/druckteile_2026-12-07.png): je Gruppe ein Blender-Render, Kachel mit Status.

    python cad/tools/druckteile_uebersicht.py

Die Kardan-v2-STLs liegen auf Branch claude/kardan-v2 (PR #24); das Skript holt sie mit `git show`, solange sie hier
fehlen. Liste und Status: docs/Druckteile_2026-12-07.md.
"""
import subprocess
import sys
import tempfile
from pathlib import Path

from PIL import Image, ImageChops, ImageDraw, ImageFont

ROOT = Path(__file__).resolve().parents[2]
EXP = ROOT / "cad" / "export"
OUT = ROOT / "docs" / "img" / "cad" / "druckteile_2026-12-07.png"
sys.path.insert(0, str(ROOT / "cad"))
from build import BLENDER  # noqa: E402

ORANGE, YELLOW, BLUE, GREEN, GREY = "#d9731a", "#c99a00", "#3d6fb8", "#3a8f3a", "#808080"
RGB = {ORANGE: "0.95,0.55,0.15", YELLOW: "0.95,0.8,0.25", BLUE: "0.45,0.6,0.85", GREEN: "0.4,0.75,0.4", GREY: "0.6,0.6,0.6"}
KV2 = ["Kardan_v2_Aussenrahmen.stl", "Kardan_v2_Innenrahmen.stl", "Kardan_v2_Motorrohr_E12_E20.stl"]
TILES = [
    ("Kuppler-Proberinge K69.8 / 70.0 / 70.2", "OFFEN – zuerst drucken", "3 × 4 g, PETG, flach", ORANGE,
     [f"proberinge/Probering_Kuppler_D{d}.stl" for d in ("69-8", "70-0", "70-2")]),
    ("Untere Scheibe", "OFFEN – vorab Ø 69,4 (Kuppler 70,0)", "7 g, PETG, flach", ORANGE, ["modular/Untere_Scheibe.stl"]),
    ("Schraubring J1", "OFFEN – vorab Ø 69,6 (Kuppler 70,0)", "5 g, PETG, flach", ORANGE, ["modular/Schraubring_J1.stl"]),
    ("Funkbrücke (Bodenstation)", "OFFEN – druckbereit", "31 g, PETG, ohne Stützen", ORANGE,
     ["groundbridge/Funkbruecke_Unterteil.stl", "groundbridge/Funkbruecke_Deckel.stl"]),
    ("Schalterbrett", "WARTET – Teile kaufen, Rahmen neu", "3 g, PETG", YELLOW, ["modular/Schalterbrett.stl"]),
    ("Prüfstand (7 Teile)", "SPÄTER – an Kardan v2 anpassen", "≈ 280 g, PETG", BLUE,
     [f"testrig/{f}.stl" for f in ("Klemmkragen_Haelfte_LukeA", "Klemmkragen_Haelfte_LukeB", "Lagerbock_608",
                                   "Prop_Adapter", "Kaefig_Klemmring_Haelfte")]),
    ("Schlitten mit Spant (Platinenhalter)", "GEDRUCKT 07.12.", "59 g, PETG", GREEN, ["modular/Schlitten_mit_Spant.stl"]),
    ("Kardan v2 (3 Teile)", "GEDRUCKT 07.12. (PR #24)", "28 g, PETG", GREEN, [f"kardan_v2/{f}" for f in KV2]),
    ("Alter PLA-Kardan", "ERSETZT durch Kardan v2", "–", GREY,
     ["asbuilt/Outer_Gimbal_1.001.stl", "asbuilt/Inner_Gimbal.002.stl", "asbuilt/MotorTube.003.stl"]),
]

BLENDER_SCRIPT = r'''
import bpy, sys, math
from mathutils import Vector
argv = sys.argv[sys.argv.index("--") + 1:]
out_png, col, files = argv[0], [float(c) for c in argv[1].split(",")], argv[2:]
bpy.ops.wm.read_factory_settings(use_empty=True)
scene = bpy.context.scene
objs, x = [], 0.0
for f in files:
    bpy.ops.wm.stl_import(filepath=f)
    o = bpy.context.selected_objects[0]
    bb = [Vector(c) for c in o.bound_box]
    mn = Vector((min(p.x for p in bb), min(p.y for p in bb), min(p.z for p in bb)))
    mx = Vector((max(p.x for p in bb), max(p.y for p in bb), max(p.z for p in bb)))
    o.location = Vector((x - mn.x, -(mn.y + mx.y) / 2, -mn.z))
    x += (mx.x - mn.x) + 8.0
    mat = bpy.data.materials.new(o.name); mat.diffuse_color = (col[0], col[1], col[2], 1.0)
    o.data.materials.append(mat)
    try:
        bpy.ops.object.select_all(action="DESELECT"); o.select_set(True)
        bpy.context.view_layer.objects.active = o
        bpy.ops.object.shade_smooth_by_angle(angle=math.radians(30))
    except Exception:
        pass
    objs.append(o)
bpy.context.view_layer.update()
pts = [o.matrix_world @ Vector(c) for o in objs for c in o.bound_box]
mn = Vector((min(p.x for p in pts), min(p.y for p in pts), min(p.z for p in pts)))
mx = Vector((max(p.x for p in pts), max(p.y for p in pts), max(p.z for p in pts)))
ctr, ext = (mn + mx) / 2, mx - mn
scene.render.engine = "BLENDER_WORKBENCH"
sh = scene.display.shading
sh.light = "STUDIO"; sh.color_type = "MATERIAL"; sh.show_cavity = True; sh.cavity_type = "BOTH"
sh.show_shadows = False; sh.show_object_outline = True
scene.display.render_aa = "8"
world = bpy.data.worlds.new("w"); scene.world = world; world.color = (1, 1, 1)
scene.view_settings.view_transform = "Standard"
cd = bpy.data.cameras.new("cam"); cd.type = "ORTHO"
cam = bpy.data.objects.new("cam", cd); scene.collection.objects.link(cam); scene.camera = cam
d = Vector((0.55, -1.0, 0.75)).normalized()
cam.location = ctr + d * max(ext) * 4
cam.rotation_euler = (-d).to_track_quat("-Z", "Y").to_euler()
cd.ortho_scale = max(ext.x, ext.y, ext.z) * 1.25; cd.clip_end = max(ext) * 20
scene.render.resolution_x = scene.render.resolution_y = 700
scene.render.filepath = out_png
bpy.ops.render.render(write_still=True)
'''


def stl_path(rel, tmp):
    p = EXP / rel
    if p.exists():
        return p
    q = tmp / Path(rel).name   # Kardan v2 noch auf seinem Branch
    q.write_bytes(subprocess.run(["git", "-C", str(ROOT), "show", f"claude/kardan-v2:cad/export/{rel}"],
                                 capture_output=True, check=True).stdout)
    return q


def font(sz, bold=False):
    for n in (("segoeuib.ttf" if bold else "segoeui.ttf"), ("arialbd.ttf" if bold else "arial.ttf"),
              ("DejaVuSans-Bold.ttf" if bold else "DejaVuSans.ttf")):
        try:
            return ImageFont.truetype(n, sz)
        except OSError:
            pass
    return ImageFont.load_default()


def trim(im):
    bb = ImageChops.difference(im, Image.new("RGB", im.size, (255, 255, 255))).getbbox()
    return im.crop(bb) if bb else im


def main():
    W, H, IMGH, COLS, TOP = 520, 560, 360, 3, 110
    rows = (len(TILES) + COLS - 1) // COLS
    canvas = Image.new("RGB", (COLS * W, TOP + rows * H), "white")
    d = ImageDraw.Draw(canvas)
    d.text((30, 22), "Kartonaut – Druckteile, Stand 07.12.2026", fill="#222", font=font(44, True))
    d.text((30, 74), "orange = offen  ·  gelb = wartet auf Kaufteile  ·  blau = später  ·  grün = gedruckt  ·  grau = ersetzt",
           fill="#555", font=font(24))
    with tempfile.TemporaryDirectory() as td:
        tmp = Path(td)
        script = tmp / "render_row.py"
        script.write_text(BLENDER_SCRIPT, encoding="utf-8")
        for i, (name, status, info, col, files) in enumerate(TILES):
            png = tmp / f"{i}.png"
            subprocess.run([BLENDER, "-b", "--python", str(script), "--", str(png), RGB[col]]
                           + [str(stl_path(f, tmp)) for f in files], capture_output=True, check=True)
            x0, y0 = (i % COLS) * W, TOP + (i // COLS) * H
            d.rectangle([x0 + 10, y0 + 10, x0 + W - 10, y0 + H - 10], outline=col, width=5)
            im = trim(Image.open(png).convert("RGB"))
            im.thumbnail((W - 60, IMGH))
            canvas.paste(im, (x0 + (W - im.width) // 2, y0 + 25 + (IMGH - im.height) // 2))
            d.rectangle([x0 + 10, y0 + IMGH + 35, x0 + W - 10, y0 + IMGH + 80], fill=col)
            d.text((x0 + 25, y0 + IMGH + 40), status, fill="white", font=font(27, True))
            d.text((x0 + 25, y0 + IMGH + 88), name, fill="#222", font=font(25, True))
            d.text((x0 + 25, y0 + IMGH + 120), info, fill="#555", font=font(23))
    canvas.save(OUT)
    print(OUT.relative_to(ROOT))


if __name__ == "__main__":
    main()
