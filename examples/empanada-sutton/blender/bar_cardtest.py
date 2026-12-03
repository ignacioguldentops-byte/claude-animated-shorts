# lookdev of the bar WITH two stand-in cards (customer at (0,-0.5), bartender at (0,1.9)); nothing is saved to the set
# python bar_cardtest.py <out.png> <px,py,pz> <lx,ly,lz> <fov> [pct] [spp]
import bpy, sys, math, os, time
sys.path.insert(0, "/home/user/empa")
import bk
from mathutils import Vector
from PIL import Image, ImageDraw
a = sys.argv[1:]; OUT = a[0]; pos = Vector([float(v) for v in a[1].split(",")]); look = Vector([float(v) for v in a[2].split(",")]); fov = float(a[3])
pct = int(a[4]) if len(a) > 4 else 50; spp = int(a[5]) if len(a) > 5 else 6
os.makedirs("/home/user/empa/tex/bar", exist_ok=True)
def card(path, shirt):
    im = Image.new("RGBA", (600, 1000), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    d.rounded_rectangle([170, 420, 430, 800], radius=60, fill=shirt, outline=(20, 20, 20), width=10)
    d.rectangle([200, 790, 280, 960], fill=(60, 60, 90), outline=(20, 20, 20), width=10); d.rectangle([320, 790, 400, 960], fill=(60, 60, 90), outline=(20, 20, 20), width=10)
    d.ellipse([150, 190, 450, 470], fill=(255, 255, 255), outline=(20, 20, 20), width=10); d.ellipse([240, 300, 262, 330], fill=(20, 20, 20)); d.ellipse([338, 300, 360, 330], fill=(20, 20, 20))
    im.save(path); return path
bpy.ops.wm.open_mainfile(filepath="/home/user/empa/sets/bar.blend")
sc = bpy.context.scene; bk.setup_render(sc, samples=spp); sc.render.resolution_percentage = pct
for i, (p, col) in enumerate([((0, -0.5, 0), (250, 170, 12, 255)), ((0, 1.9, 0), (40, 150, 220, 255)), ((-1.0, 0.4, 0), (226, 40, 40, 255))]):
    me = bk.card_mesh(f"t{i}"); me.materials.append(bk.card_mat(card(f"/home/user/empa/tex/bar/emp_testcard{i}.png", col)))
    ob = bpy.data.objects.new(f"t{i}", me); sc.collection.objects.link(ob); ob.location = p
    d2 = Vector((pos.x - p[0], pos.y - p[1], 0)); ob.rotation_euler = (0, 0, math.atan2(d2.x, -d2.y))
cd = bpy.data.cameras.new("c"); cd.sensor_fit = "VERTICAL"; cd.sensor_height = 24.0; cd.clip_start = 0.05; cd.clip_end = 600
cam = bpy.data.objects.new("c", cd); sc.collection.objects.link(cam); sc.camera = cam
d = look - pos; cam.location = pos; cam.rotation_mode = "QUATERNION"; cam.rotation_quaternion = d.to_track_quat("-Z", "Y")
cd.lens = 12.0 / math.tan(math.radians(fov) / 2); cd.dof.use_dof = True; cd.dof.aperture_fstop = 9.0; cd.dof.focus_distance = d.length
t0 = time.time(); sc.render.filepath = OUT; bpy.ops.render.render(write_still=True); print("OK", OUT, "render s", round(time.time() - t0, 1))
