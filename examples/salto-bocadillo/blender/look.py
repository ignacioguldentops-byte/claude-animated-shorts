# lookdev still of sets/salto.blend (no cards), f/9 lens, vertical 9:16 camera (as render.py):
#   python circuito_look.py <out.png> <px,py,pz> <lx,ly,lz> <vfov> [pct] [spp] [exposure]
# cars are posed from env vars: CARL="x,y,yaw_deg,drs(0/1),steer_deg"  CARD="..."  (wheels get a spin from y so the spokes vary)
import bpy, sys, math, os, time
sys.path.insert(0, "/home/user/salto")
import bk
from mathutils import Vector
a = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else sys.argv[1:]
OUT = a[0]; pos = Vector([float(v) for v in a[1].split(",")]); look = Vector([float(v) for v in a[2].split(",")]); fov = float(a[3])
pct = int(a[4]) if len(a) > 4 else 50; spp = int(a[5]) if len(a) > 5 else 6; expo = float(a[6]) if len(a) > 6 else 0.0
bpy.ops.wm.open_mainfile(filepath=os.environ.get("SALTO_BLEND", "/home/user/salto/sets/salto.blend"))
sc = bpy.context.scene; bk.setup_render(sc, samples=spp); sc.render.resolution_percentage = pct; sc.view_settings.exposure = expo
O = bpy.data.objects

cd = bpy.data.cameras.new("c"); cd.sensor_fit = "VERTICAL"; cd.sensor_height = 24.0; cd.clip_start = 0.05; cd.clip_end = 3000
cam = bpy.data.objects.new("c", cd); sc.collection.objects.link(cam); sc.camera = cam
d = look - pos; cam.location = pos; cam.rotation_mode = "QUATERNION"; cam.rotation_quaternion = d.to_track_quat("-Z", "Y")
cd.lens = 12.0 / math.tan(math.radians(fov) / 2); cd.dof.use_dof = True; cd.dof.aperture_fstop = 9.0; cd.dof.focus_distance = d.length
sc.render.filepath = OUT; t0 = time.time(); bpy.ops.render.render(write_still=True); print("OK", OUT, "render", round(time.time() - t0, 1), "s")
