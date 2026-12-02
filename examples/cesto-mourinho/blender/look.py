# lookdev still without cards: python look.py <set> <out.png> <px,py,pz> <lx,ly,lz> <fov> [pct] [spp] [exposure]
import bpy, sys, math
sys.path.insert(0, "/home/user/cesto")
import bk
from mathutils import Vector
a = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else sys.argv[1:]
SET, OUT = a[0], a[1]; pos = Vector([float(v) for v in a[2].split(",")]); look = Vector([float(v) for v in a[3].split(",")]); fov = float(a[4])
pct = int(a[5]) if len(a) > 5 else 50; spp = int(a[6]) if len(a) > 6 else 6; expo = float(a[7]) if len(a) > 7 else 0.0
bpy.ops.wm.open_mainfile(filepath=f"/home/user/cesto/sets/{SET}.blend")
sc = bpy.context.scene; bk.setup_render(sc, samples=spp); sc.render.resolution_percentage = pct; sc.view_settings.exposure = expo
cd = bpy.data.cameras.new("c"); cd.sensor_fit = "VERTICAL"; cd.sensor_height = 24.0; cd.clip_start = 0.05; cd.clip_end = 600
cam = bpy.data.objects.new("c", cd); sc.collection.objects.link(cam); sc.camera = cam
d = look - pos; cam.location = pos; cam.rotation_mode = "QUATERNION"; cam.rotation_quaternion = d.to_track_quat("-Z", "Y")
cd.lens = 12.0 / math.tan(math.radians(fov) / 2); cd.dof.use_dof = True; cd.dof.aperture_fstop = 3.2; cd.dof.focus_distance = d.length
sc.render.filepath = OUT; bpy.ops.render.render(write_still=True); print("OK", OUT)
