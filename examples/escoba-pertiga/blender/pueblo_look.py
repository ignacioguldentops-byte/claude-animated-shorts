# lookdev still of the village set (sets/pueblo.blend, or $PUEBLO_BLEND) without cards, f/9 lens, vertical 9:16 camera:
# python pueblo_look.py <out.png> <px,py,pz> <lx,ly,lz> <fov> [pct] [spp] [exposure] [crowd 0/1] [figs "x,y,z;x,y,z"] [emit] [lit]
# (figs: stand-in character cards, billboarded like render.py's, to judge how the doodles sit in the light)
import bpy, sys, math
sys.path.insert(0, "/home/user/escoba")
import bk
from mathutils import Vector
a = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else sys.argv[1:]
OUT = a[0]; pos = Vector([float(v) for v in a[1].split(",")]); look = Vector([float(v) for v in a[2].split(",")]); fov = float(a[3])
pct = int(a[4]) if len(a) > 4 else 50; spp = int(a[5]) if len(a) > 5 else 6; expo = float(a[6]) if len(a) > 6 else 0.0; cheer = int(a[7]) if len(a) > 7 else 0
import os, time
bpy.ops.wm.open_mainfile(filepath=os.environ.get("PUEBLO_BLEND", "/home/user/escoba/sets/pueblo.blend"))
sc = bpy.context.scene; bk.setup_render(sc, samples=spp); sc.render.resolution_percentage = pct; sc.view_settings.exposure = expo
if cheer:   # the same swap render.py does
    for m in bpy.data.materials:
        if m.name.startswith("card:f") and m.node_tree:
            for n in m.node_tree.nodes:
                if n.type == "TEX_IMAGE" and n.image and "/crowd/" in n.image.filepath: n.image = bpy.data.images.load(n.image.filepath.replace("_0.png", "_1.png"), check_existing=True)
cd = bpy.data.cameras.new("c"); cd.sensor_fit = "VERTICAL"; cd.sensor_height = 24.0; cd.clip_start = 0.05; cd.clip_end = 3000
cam = bpy.data.objects.new("c", cd); sc.collection.objects.link(cam); sc.camera = cam
d = look - pos; cam.location = pos; cam.rotation_mode = "QUATERNION"; cam.rotation_quaternion = d.to_track_quat("-Z", "Y")
cd.lens = 12.0 / math.tan(math.radians(fov) / 2); cd.dof.use_dof = True; cd.dof.aperture_fstop = 9.0; cd.dof.focus_distance = d.length
if len(a) > 8 and a[8]:
    from mathutils import Matrix
    em = float(a[9]) if len(a) > 9 else 0.6; lt = float(a[10]) if len(a) > 10 else 0.6; me = bk.card_mesh("figtest")
    for i, q in enumerate(a[8].split(";")):
        p = Vector([float(v) for v in q.split(",")]); ob = bpy.data.objects.new(f"figtest{i}", me.copy()); sc.collection.objects.link(ob)
        ob.data.materials.append(bk.card_mat(f"/home/user/escoba/cards/crowd/f{[0, 5, 2, 9][i % 4]}_{cheer}.png", emit_k=em, lit_k=lt, key=f"t{i}"))
        dv = pos - p; ob.matrix_world = Matrix.Translation(p) @ Matrix.Rotation(math.atan2(dv.x, -dv.y), 4, "Z"); ob.visible_shadow = True
sc.render.filepath = OUT; t0 = time.time(); bpy.ops.render.render(write_still=True); print("OK", OUT, "render", round(time.time() - t0, 1), "s")
