# lookdev still of sets/circuito.blend (no cards), f/9 lens, vertical 9:16 camera (as render.py):
#   python circuito_look.py <out.png> <px,py,pz> <lx,ly,lz> <vfov> [pct] [spp] [exposure]
# cars are posed from env vars: CARL="x,y,yaw_deg,drs(0/1),steer_deg"  CARD="..."  (wheels get a spin from y so the spokes vary)
import bpy, sys, math, os, time
sys.path.insert(0, "/home/user/f1")
import bk
from mathutils import Vector
a = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else sys.argv[1:]
OUT = a[0]; pos = Vector([float(v) for v in a[1].split(",")]); look = Vector([float(v) for v in a[2].split(",")]); fov = float(a[3])
pct = int(a[4]) if len(a) > 4 else 50; spp = int(a[5]) if len(a) > 5 else 6; expo = float(a[6]) if len(a) > 6 else 0.0
bpy.ops.wm.open_mainfile(filepath=os.environ.get("CIRCUITO_BLEND", "/home/user/f1/sets/circuito.blend"))
sc = bpy.context.scene; bk.setup_render(sc, samples=spp); sc.render.resolution_percentage = pct; sc.view_settings.exposure = expo
O = bpy.data.objects

def pose(p, spec):
    v = [float(q) for q in spec.split(",")]; x, y, yaw = v[0], v[1], v[2]; drs = v[3] if len(v) > 3 else 0.0; steer = v[4] if len(v) > 4 else 0.0
    r = O[p]; r.location = (x, y, 0); r.rotation_mode = "XYZ"; r.rotation_euler = (0, 0, math.radians(yaw))
    O[p + "_drs"].rotation_euler.x = 0.8 * drs
    for s in ("steerL", "steerR"): O[f"{p}_{s}"].rotation_euler.z = math.radians(steer)
    for w in ("FL", "FR", "RL", "RR"): O[f"{p}_w{w}"].rotation_euler.x = -y / 0.36
    if os.environ.get("RAIN"): bpy.data.materials[p + "_rain"].node_tree.nodes["Principled BSDF"].inputs["Emission Strength"].default_value = float(os.environ["RAIN"])
    if os.environ.get("DISC"): bpy.data.materials[p + "_disc"].node_tree.nodes["Principled BSDF"].inputs["Emission Strength"].default_value = float(os.environ["DISC"])

for p, env in (("carL", "CARL"), ("carD", "CARD")):
    if os.environ.get(env): pose(p, os.environ[env])

cd = bpy.data.cameras.new("c"); cd.sensor_fit = "VERTICAL"; cd.sensor_height = 24.0; cd.clip_start = 0.05; cd.clip_end = 3000
cam = bpy.data.objects.new("c", cd); sc.collection.objects.link(cam); sc.camera = cam
d = look - pos; cam.location = pos; cam.rotation_mode = "QUATERNION"; cam.rotation_quaternion = d.to_track_quat("-Z", "Y")
cd.lens = 12.0 / math.tan(math.radians(fov) / 2); cd.dof.use_dof = True; cd.dof.aperture_fstop = 9.0; cd.dof.focus_distance = d.length
sc.render.filepath = OUT; t0 = time.time(); bpy.ops.render.render(write_still=True); print("OK", OUT, "render", round(time.time() - t0, 1), "s")
