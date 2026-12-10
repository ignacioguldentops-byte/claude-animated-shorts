# /home/user/bvenv/bin/python tools/look_em.py <blend> <out_prefix> <pct> <spp> "px,py,pz,lx,ly,lz,fov;..." [hide_eat]
import bpy, sys, math, os
sys.path.insert(0, "/home/user/folio"); import bk
from mathutils import Vector
a = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else sys.argv[1:]
blend, pre, pct, spp, cams = a[0], a[1], int(a[2]), int(a[3]), a[4]
bpy.ops.wm.open_mainfile(filepath=blend); sc = bpy.context.scene
bk.setup_render(sc, samples=spp); sc.render.resolution_percentage = pct
if len(a) > 5 and a[5] == "1":
    o = bpy.data.objects.get("wheat_eat"); o.hide_render = True
cd = bpy.data.cameras.new("c"); cd.sensor_fit = "VERTICAL"; cd.sensor_height = 24.0; cd.clip_end = 5000
cam = bpy.data.objects.new("c", cd); sc.collection.objects.link(cam); sc.camera = cam
for i, c in enumerate(cams.split(";")):
    v = [float(t) for t in c.split(",")]; p = Vector(v[:3]); l = Vector(v[3:6])
    cam.location = p; cam.rotation_mode = "QUATERNION"; cam.rotation_quaternion = (l - p).to_track_quat("-Z", "Y"); cd.lens = 12.0 / math.tan(math.radians(v[6]) / 2)
    sc.render.filepath = f"{pre}_{i}.png"; bpy.ops.render.render(write_still=True)
