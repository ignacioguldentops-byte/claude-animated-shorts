# lookdev still of sets/bahia.blend (no cards), f/9 lens, vertical 9:16 camera:
#   python bahia_look.py <out.png> <px,py,pz> <lx,ly,lz> <fov> [pct] [spp] [exposure]
# boats are posed from env vars (angles in degrees; variant S / P / F; wake = local Y scale of <p>_wake):
#   BOATY="x,y,yaw,heel,boom,jib,variant[,wake]"   BOATB="..."   RIB="x,y,yaw[,heel,wake]"
import bpy, sys, math, os, time
sys.path.insert(0, "/home/user/regata")
import bk
from mathutils import Vector
a = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else sys.argv[1:]
OUT = a[0]; pos = Vector([float(v) for v in a[1].split(",")]); look = Vector([float(v) for v in a[2].split(",")]); fov = float(a[3])
pct = int(a[4]) if len(a) > 4 else 50; spp = int(a[5]) if len(a) > 5 else 6; expo = float(a[6]) if len(a) > 6 else 0.0
bpy.ops.wm.open_mainfile(filepath=os.environ.get("BAHIA_BLEND", "/home/user/regata/sets/bahia.blend"))
sc = bpy.context.scene; bk.setup_render(sc, samples=spp); sc.render.resolution_percentage = pct; sc.view_settings.exposure = expo
O = bpy.data.objects

def pose_boat(p, spec):
    v = spec.split(","); x, y, yaw, heel, boom, jib = (float(q) for q in v[:6]); var = v[6] if len(v) > 6 else "S"; wk = float(v[7]) if len(v) > 7 else 1.0
    r = O[p]; r.location = (x, y, 0); r.rotation_euler = (0, math.radians(heel), math.radians(yaw))
    O[p + "_boom"].rotation_euler = (0, 0, math.radians(boom)); O[p + "_jib"].rotation_euler = (0, 0, math.radians(jib))
    for s in ("main", "jib"):
        for k in "SPF":
            o = O[f"{p}_{s}_{k}"]; o.hide_render = o.hide_viewport = (k != var)
    O[p + "_wake"].scale = (1, wk, 1)

for p, env in (("boatY", "BOATY"), ("boatB", "BOATB")):
    if os.environ.get(env): pose_boat(p, os.environ[env])
if os.environ.get("RIB"):
    v = [float(q) for q in os.environ["RIB"].split(",")]
    O["rib"].location = (v[0], v[1], 0); O["rib"].rotation_euler = (0, math.radians(v[3]) if len(v) > 3 else 0, math.radians(v[2]))
    if len(v) > 4: O["rib_wake"].scale = (1, v[4], 1)

cd = bpy.data.cameras.new("c"); cd.sensor_fit = "VERTICAL"; cd.sensor_height = 24.0; cd.clip_start = 0.05; cd.clip_end = 30000
cam = bpy.data.objects.new("c", cd); sc.collection.objects.link(cam); sc.camera = cam
d = look - pos; cam.location = pos; cam.rotation_mode = "QUATERNION"; cam.rotation_quaternion = d.to_track_quat("-Z", "Y")
if os.environ.get("ROLL"):
    from mathutils import Quaternion
    cam.rotation_quaternion = cam.rotation_quaternion @ Quaternion((0, 0, 1), math.radians(float(os.environ["ROLL"])))
cd.lens = 12.0 / math.tan(math.radians(fov) / 2); cd.dof.use_dof = True; cd.dof.aperture_fstop = 9.0; cd.dof.focus_distance = d.length
sc.render.filepath = OUT; t0 = time.time(); bpy.ops.render.render(write_still=True); print("OK", OUT, "render", round(time.time() - t0, 1), "s")
