# Shared pieces of the "folio" reel sets: the paper and tower materials, the loose props (render.py places every object
# called mv_<name> per frame: [x, y, z, rx, ry, rz, sx, sy, sz]; hidden when the frame does not list it), a sky, lights.
import bpy, bmesh, math, os, sys
import numpy as np
sys.path.insert(0, "/home/user/folio")
import bk
from circuito_parts import MB
from mathutils import Vector
from PIL import Image, ImageDraw, ImageFont
FONT = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"
PAL = ["#e3262a", "#1f63e6", "#ffcf1a", "#17a84b", "#f5701a", "#ee4c96", "#0c9c8c", "#7a2fd0", "#ff8fb0", "#3fd0ff", "#a8e04a", "#ffb03a"]

def N(nt, t, **kw):
    n = nt.nodes.new(t)
    for k, v in kw.items(): setattr(n, k, v)
    return n
def mth(nt, op, a, b=None, clamp=False):
    n = N(nt, "ShaderNodeMath", operation=op); n.use_clamp = clamp
    for i, x in enumerate((a, b)):
        if x is None: continue
        if isinstance(x, (int, float)): n.inputs[i].default_value = x
        else: nt.links.new(x, n.inputs[i])
    return n.outputs[0]

def paper_mat(name="paper"):
    """a folded sheet (a unit cube scaled per frame; its local y is the thickness): white, and on the edge faces one dark
    line per layer; the number of layers comes from the object's colour (red channel), set per frame"""
    m, nt, out = bk._nodes(name); lk = nt.links.new
    tc = N(nt, "ShaderNodeTexCoord"); sp = N(nt, "ShaderNodeSeparateXYZ"); lk(tc.outputs["Object"], sp.inputs[0])
    oi = N(nt, "ShaderNodeObjectInfo"); sc = N(nt, "ShaderNodeSeparateColor"); lk(oi.outputs["Color"], sc.inputs[0])
    f = mth(nt, "FRACT", mth(nt, "MULTIPLY", mth(nt, "ADD", sp.outputs["Y"], 0.5), mth(nt, "MINIMUM", sc.outputs[0], 44.0)))
    line = mth(nt, "GREATER_THAN", mth(nt, "ABSOLUTE", mth(nt, "SUBTRACT", f, 0.5)), 0.34)
    nm = N(nt, "ShaderNodeSeparateXYZ"); lk(tc.outputs["Normal"], nm.inputs[0])
    side = mth(nt, "LESS_THAN", mth(nt, "ABSOLUTE", nm.outputs["Y"]), 0.5)
    k = mth(nt, "MULTIPLY", side, line, clamp=True)                          # (never more than 44 lines: beyond that they would not read)
    mx = N(nt, "ShaderNodeMix", data_type="RGBA"); lk(k, mx.inputs["Factor"]); mx.inputs[6].default_value = bk.hexc("#fffdf4"); mx.inputs[7].default_value = bk.hexc("#5a68a8")
    bs = N(nt, "ShaderNodeBsdfPrincipled"); lk(mx.outputs[2], bs.inputs["Base Color"]); bs.inputs["Roughness"].default_value = 0.8
    lk(mx.outputs[2], bs.inputs["Emission Color"]); bs.inputs["Emission Strength"].default_value = 0.16
    lk(bs.outputs[0], out.inputs["Surface"]); return m

def tower_mat(name="tower", pitch=0.05, emis=0.3):
    """the paper tower: white with a dark line every `pitch` metres of height (world z), whatever the object's scale"""
    m, nt, out = bk._nodes(name); lk = nt.links.new
    g = N(nt, "ShaderNodeNewGeometry"); sp = N(nt, "ShaderNodeSeparateXYZ"); lk(g.outputs["Position"], sp.inputs[0])
    f = mth(nt, "FRACT", mth(nt, "MULTIPLY", sp.outputs["Z"], 1.0 / pitch))
    line = mth(nt, "LESS_THAN", f, 0.22)
    nm = N(nt, "ShaderNodeSeparateXYZ"); lk(g.outputs["Normal"], nm.inputs[0]); side = mth(nt, "LESS_THAN", mth(nt, "ABSOLUTE", nm.outputs["Z"]), 0.7)
    mx = N(nt, "ShaderNodeMix", data_type="RGBA"); lk(mth(nt, "MULTIPLY", line, side), mx.inputs["Factor"]); mx.inputs[6].default_value = bk.hexc("#fffdf4"); mx.inputs[7].default_value = bk.hexc("#9aa6cc")
    bs = N(nt, "ShaderNodeBsdfPrincipled"); lk(mx.outputs[2], bs.inputs["Base Color"]); bs.inputs["Roughness"].default_value = 0.8
    lk(mx.outputs[2], bs.inputs["Emission Color"]); bs.inputs["Emission Strength"].default_value = emis
    lk(bs.outputs[0], out.inputs["Surface"]); return m

def unit_cube(name, mat, C, origin=(0, 0, 0)):
    """a 1 m cube; origin (ox, oy, oz) in -0.5..0.5 = the point of the cube that sits at the object's location"""
    bm = bmesh.new(); bmesh.ops.create_cube(bm, size=1.0)
    for v in bm.verts: v.co -= Vector(origin)
    me = bpy.data.meshes.new(name); bm.to_mesh(me); bm.free(); me.materials.append(mat)
    ob = bpy.data.objects.new(name, me); C.objects.link(ob); return ob

def tex(name, w, h, fn):
    os.makedirs(bk.TEX, exist_ok=True); im = Image.new("RGB", (w, h), "#ffffff"); fn(ImageDraw.Draw(im), im); p = f"{bk.TEX}/{name}.png"; im.save(p); return p
def font(s): return ImageFont.truetype(FONT, s)
def uvface(mb, pts, mat):
    """a quad with the whole image on it: pts = bottom-left, bottom-right, top-right, top-left"""
    mb.face(pts, mat, uvs=[(0, 0), (1, 0), (1, 1), (0, 1)])

def light(C, name, kind, loc, energy, color=(1, 1, 1), size=0.1, size_y=None, look=None):
    ld = bpy.data.lights.new(name, kind); ld.energy = energy; ld.color = color
    if kind == "AREA":
        ld.size = size
        if size_y: ld.shape = "RECTANGLE"; ld.size_y = size_y
    elif kind == "SUN": ld.angle = math.radians(size)
    else: ld.shadow_soft_size = size
    ob = bpy.data.objects.new(name, ld); C.objects.link(ob); ob.location = loc
    if look: ob.rotation_mode = "QUATERNION"; ob.rotation_quaternion = (Vector(look) - Vector(loc)).to_track_quat("-Z", "Y")
    ob.visible_camera = False; return ob

def toilet_roll(C, M, name="mv_roll", r=0.3, w=0.3):
    """a giant toilet roll, axis along x, centre at the origin"""
    mb = MB(name); mb.cyl((-w / 2, 0, 0), (w / 2, 0, 0), r, M["tp"], 40); mb.cyl((-w / 2 - 0.004, 0, 0), (w / 2 + 0.004, 0, 0), r * 0.3, M["core"], 24)
    mb.cyl((-w / 2 - 0.006, 0, 0), (w / 2 + 0.006, 0, 0), r * 0.24, M["dark"], 20)
    mb.box(-w / 2, -r - 0.004, -r * 0.2, w / 2, -r + 0.006, -r * 1.25, M["tp"])       # the loose end hanging at the front
    for k in range(14):                                                                # the perforations: they show it turning
        an = k * math.tau / 14 + 0.2; mb.cyl((-w / 2 + 0.004, r * math.cos(an), r * math.sin(an)), (w / 2 - 0.004, r * math.cos(an), r * math.sin(an)), 0.0035, M["perf"], 6)
    return mb.done(C)

def roll_mats(M):
    M["tp"] = bk.pbr("f_tp", "#fffdf8", rough=0.95, noise=0.04, nscale=40, bump=0.5, bscale=120, emis="#fffaf0", emis_s=0.22)
    M["core"] = bk.pbr("f_core", "#c9a06a", rough=0.9, noise=0.1); M["dark"] = bk.pbr("f_dark", "#3a2a1a", rough=0.9, noise=0.0, bump=0.0)
    M["tpl"] = M["tp"]; M["perf"] = bk.pbr("f_perf", "#aab4d8", rough=0.9, noise=0.0, bump=0.0)

def sky_world(sc, top=(0.05, 0.28, 0.9), mid=(0.3, 0.6, 1.0), hor=(0.85, 0.93, 1.0), strength=1.0):
    w = bpy.data.worlds.new("sky"); sc.world = w; w.use_nodes = True; nt = w.node_tree; nt.nodes.clear(); lk = nt.links.new
    out = N(nt, "ShaderNodeOutputWorld"); tc = N(nt, "ShaderNodeTexCoord"); sp = N(nt, "ShaderNodeSeparateXYZ"); lk(tc.outputs["Generated"], sp.inputs[0])
    cr = N(nt, "ShaderNodeValToRGB"); lk(sp.outputs["Z"], cr.inputs["Fac"]); e = cr.color_ramp
    e.elements[0].position = 0.0; e.elements[0].color = (*hor, 1); e.elements[1].position = 0.75; e.elements[1].color = (*top, 1); el = e.elements.new(0.22); el.color = (*mid, 1)
    bg = N(nt, "ShaderNodeBackground"); lk(cr.outputs["Color"], bg.inputs["Color"]); bg.inputs["Strength"].default_value = strength; lk(bg.outputs[0], out.inputs["Surface"])
