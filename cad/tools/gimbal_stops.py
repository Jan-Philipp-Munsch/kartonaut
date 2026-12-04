"""Anschläge eines Kardans in Blender finden (Dreieck-gegen-Dreieck, BVHTree.overlap) und rendern.

    blender -b --factory-startup -P cad/tools/gimbal_stops.py -- <asbuilt|k9> <outdir> [k9-stl-Ordner]

asbuilt: die Netze aus cad/export/asbuilt/ (gedruckter Kardan). k9: K-9 TVC Gimbal Gen 2 von CanineRocketTechnologies
(Thingiverse 4593287, CC BY-NC), nicht im Repo; die STEP-Datei mit cad/tools/k9_export.py in Einzel-STL zerlegen und
den Ordner als drittes Argument geben. Bildtafel danach mit cad/tools/gimbal_stops_panel.py <outdir>.

Je Achse und Richtung wird in 0,25°-Schritten gedreht, bis ein Dreieckspaar neu überlappt, das bei 0° nicht
überlappte. Ausgenommen sind nur die Lagerstellen an den Wänden (bis BEARING_R um die Achse und mehr als 12 mm
seitlich vom Drehpunkt). Ergebnis: JSON und je Fall ein Bild (Blick entlang der Drehachse, Röntgenansicht,
Anschlag als rote Kugeln, Drehpunkt schwarz). Ergebnisse 04.12.2026: docs/Kardan_Anschlaege_2026-12-04.md."""
import bpy, bmesh, sys, math, json, os
from mathutils import Matrix, Vector
from mathutils.bvhtree import BVHTree

_a = sys.argv[sys.argv.index("--") + 1:]
model, OUT = _a[:2]
OUT = os.path.abspath(OUT); os.makedirs(OUT, exist_ok=True)
AS = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "export", "asbuilt")
K9 = _a[2] if len(_a) > 2 else ""
STEP, MAXDEG, BEARING_R = 0.25, 30.0, 6.0

GREEN, BROWN, BLUE, DARK, GREY = (0.45, 0.6, 0.35, 1), (0.6, 0.45, 0.4, 1), (0.35, 0.45, 0.75, 1), (0.15, 0.15, 0.15, 1), (0.8, 0.8, 0.8, 1)

if model == "asbuilt":
    # Bezugssystem der Druckdatei: Grundfläche z = 0, Rohr A reicht von z = -38 bis 87 (Grundfläche 38 mm über der Unterkante)
    PIV = Vector((0, 0, 3.5))
    PARTS = [  # name, Quelle, Gruppe, Farbe
        ("Außenrahmen", ("stl", os.path.join(AS, "Outer_Gimbal_1.001.stl")), "outer", GREEN),
        ("Innenrahmen", ("stl", os.path.join(AS, "Inner_Gimbal.002.stl")), "inner", BROWN),
        ("Motorrohr", ("stl", os.path.join(AS, "MotorTube.003.stl")), "motor", BLUE),
        ("Adapter Ø29 unter dem Motorrohr", ("cyl", (0, 0, -30.0), 14.5, 26.0), "motor", (0.55, 0.3, 0.2, 1)),
        ("Motor Ø24 (Düse bündig mit Rohr A)", ("cyl", (0, 0, -38.0), 12.0, 8.0), "motor", (0.55, 0.3, 0.2, 1)),
        # W5652H 23 tangential × 19 axial × 8 radial, Lage aus cad/modular_params.py SERVOS
        ("Servo Außenrahmen", ("box", (-5.2, -28.97, 31.5), (23, 8, 19)), "outer", DARK),
        ("Servo Innenrahmen", ("box", (25.02, 4.0, 31.5), (8, 23, 19)), "inner", DARK),
        ("Rohr A (Ø 72,6 innen)", ("tube", (0, 0, -38.0), 36.3, 38.0, 125.0), "body", GREY),
    ]
    CASES = [("Innenrahmen um x", Vector((1, 0, 0)), ["inner", "motor"], ["outer", "body"]),
             ("Motorrohr um y", Vector((0, 1, 0)), ["motor"], ["inner", "outer", "body"])]
    PRE = Matrix.Identity(4)
else:
    PIV = Vector((0, 0, 6.0))      # nach der Drehung y oben -> z oben
    f = lambda n: ("stl", os.path.join(K9, "k9_" + n + ".stl"))
    PARTS = [("Außenrahmen", f("outer"), "outer", GREEN), ("Grundring", f("base"), "outer", GREEN),
             ("Innenrahmen", f("inner"), "inner", BROWN), ("Motorrohr", f("motortube"), "motor", BLUE),
             ("Servo Innenrahmen", f("servo_inner"), "inner", DARK), ("Abtrieb innen", f("drive_inner"), "inner", DARK),
             ("Hebel innen", f("horn_inner"), "inner", DARK), ("Servo Außenrahmen", f("servo_outer"), "outer", DARK),
             ("Abtrieb außen", f("drive_outer"), "outer", DARK), ("Hebel außen", f("horn_outer"), "outer", DARK)]
    CASES = [("Innenrahmen um x", Vector((1, 0, 0)), ["inner", "motor"], ["outer"]),
             ("Motorrohr um y", Vector((0, 1, 0)), ["motor"], ["inner", "outer"])]
    PRE = Matrix.Rotation(math.radians(90), 4, "X")   # STEP y oben -> Blender z oben

bpy.ops.wm.read_factory_settings(use_empty=True)
scene = bpy.context.scene


def mat(rgba):
    m = bpy.data.materials.new("m"); m.diffuse_color = rgba; return m


def make_obj(name, src, rgba):
    if src[0] == "stl":
        bpy.ops.wm.stl_import(filepath=src[1])
        o = bpy.context.selected_objects[0]; o.name = name
        o.matrix_world = PRE
        bpy.ops.object.transform_apply(location=True, rotation=True, scale=True)
    else:
        bm = bmesh.new()
        if src[0] == "box":
            bmesh.ops.create_cube(bm, size=1.0)
            bmesh.ops.scale(bm, vec=Vector(src[2]), verts=bm.verts)
            bmesh.ops.translate(bm, vec=Vector(src[1]), verts=bm.verts)
        elif src[0] == "cyl":
            bmesh.ops.create_cone(bm, cap_ends=True, segments=64, radius1=src[2], radius2=src[2], depth=src[3])
            bmesh.ops.translate(bm, vec=Vector(src[1]) + Vector((0, 0, src[3] / 2)), verts=bm.verts)
            vert_e = [e for e in bm.edges if abs(e.verts[0].co.z - e.verts[1].co.z) > 1]
            bmesh.ops.subdivide_edges(bm, edges=vert_e, cuts=int(src[3] / 2))
        else:   # Rohr als dünne Hülle innen r, außen r + 1
            for r in (src[2], src[2] + 1.0):
                g = bmesh.ops.create_cone(bm, cap_ends=False, segments=96, radius1=r, radius2=r, depth=src[4])
                bmesh.ops.translate(bm, vec=Vector(src[1]) + Vector((0, 0, src[4] / 2)), verts=g["verts"])
            vert_e = [e for e in bm.edges if abs(e.verts[0].co.z - e.verts[1].co.z) > 1]
            bmesh.ops.subdivide_edges(bm, edges=vert_e, cuts=int(src[4] / 2))
        me = bpy.data.meshes.new(name); bm.to_mesh(me); bm.free()
        o = bpy.data.objects.new(name, me); scene.collection.objects.link(o)
    bm = bmesh.new(); bm.from_mesh(o.data); bmesh.ops.triangulate(bm, faces=bm.faces); bm.to_mesh(o.data); bm.free()
    o.data.materials.append(mat(rgba)); o.color = rgba
    return o


objs = [(make_obj(n, s, c), g) for n, s, g, c in PARTS]
BASE = {o.name: o.matrix_world.copy() for o, _ in objs}


def rot(axis, deg):
    return Matrix.Translation(PIV) @ Matrix.Rotation(math.radians(deg), 4, axis) @ Matrix.Translation(-PIV)


def tris(objlist, M):
    V, P, owner = [], [], []
    for o in objlist:
        W = M @ BASE[o.name]
        off = len(V)
        V += [W @ v.co for v in o.data.vertices]
        for p in o.data.polygons:
            P.append([off + i for i in p.vertices]); owner.append(o.name)
    return V, P, owner


def dist_axis(p, axis):
    d = p - PIV
    return (d - d.dot(axis) * axis).length


results = []
for cname, axis, mov_g, fix_g in CASES:
    mov = [o for o, g in objs if g in mov_g]
    fix = [o for o, g in objs if g in fix_g]
    Vf, Pf, of = tris(fix, Matrix.Identity(4)); Bf = BVHTree.FromPolygons(Vf, Pf)
    V0, P0, om = tris(mov, Matrix.Identity(4))
    base = set(BVHTree.FromPolygons(V0, P0).overlap(Bf))
    for sign in (+1, -1):
        hit = None
        a = 0.0
        while a < MAXDEG:
            a += STEP
            Vm, Pm, _ = tris(mov, rot(axis, sign * a))
            pairs = [p for p in BVHTree.FromPolygons(Vm, Pm).overlap(Bf) if p not in base]
            pts = []
            for i, j in pairs:
                c = sum((Vm[k] for k in Pm[i]), Vector()) / len(Pm[i])
                if dist_axis(c, axis) > BEARING_R or abs((c - PIV).dot(axis)) < 12.0:   # Lager nur an den Wänden
                    pts.append((c, om[i], of[j]))
            if pts:
                hit = pts; break
        res = dict(case=cname, sign=sign, deg=(sign * a if hit else None),
                   pairs=sorted({f"{m} ↔ {f}" for _, m, f in (hit or [])}),
                   points=[list(map(lambda x: round(x, 1), p)) for p, _, _ in (hit or [])][:400])
        results.append(res)
        print("RESULT", cname, sign, res["deg"], res["pairs"])

        # Bild: Lage am Anschlag, Röntgenansicht, Blick entlang der Achse
        M = rot(axis, sign * (a if hit else MAXDEG))
        for o, g in objs:
            o.matrix_world = (M @ BASE[o.name]) if g in mov_g else BASE[o.name]
            o.hide_render = (g == "body")
        marks = []
        for p, _, _ in (hit or [])[:60]:
            bpy.ops.mesh.primitive_uv_sphere_add(radius=1.6, location=p, segments=12, ring_count=8)
            s = bpy.context.object; s.color = (0.9, 0.05, 0.05, 1); s.show_in_front = True; marks.append(s)
        bpy.ops.mesh.primitive_uv_sphere_add(radius=1.4, location=PIV, segments=12, ring_count=8)
        pv = bpy.context.object; pv.color = (0.05, 0.05, 0.05, 1); pv.show_in_front = True; marks.append(pv)
        sc = scene
        sc.render.engine = "BLENDER_WORKBENCH"
        sc.display.shading.light = "STUDIO"; sc.display.shading.color_type = "OBJECT"
        sc.display.shading.show_xray = True; sc.display.shading.xray_alpha = 0.55
        sc.display.shading.show_cavity = False
        sc.render.resolution_x = sc.render.resolution_y = 800
        if not sc.world:
            sc.world = bpy.data.worlds.new("w")
        sc.world.color = (1, 1, 1)
        cam = bpy.data.objects.get("cam") or bpy.data.objects.new("cam", bpy.data.cameras.new("cam"))
        if cam.name not in sc.collection.objects:
            sc.collection.objects.link(cam)
        cam.data.type = "ORTHO"; cam.data.ortho_scale = 105 if model == "asbuilt" else 95
        center = Vector((0, 0, 20 if model == "asbuilt" else 25))
        cam.location = center + axis * 400
        back = axis.normalized(); up = Vector((0, 0, 1)); right = up.cross(back)
        cam.rotation_euler = Matrix((right, up, back)).transposed().to_euler()
        sc.camera = cam
        sc.render.filepath = os.path.join(OUT, f"{model}_{'x' if axis.x else 'y'}_{'p' if sign > 0 else 'm'}.png")
        bpy.ops.render.render(write_still=True)
        for s in marks:
            bpy.data.objects.remove(s)

json.dump(results, open(os.path.join(OUT, f"{model}_stops.json"), "w"), indent=1, ensure_ascii=False)
