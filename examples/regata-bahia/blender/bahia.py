# A sunny Mediterranean bay for the two-boat match race (Z up, metres, sea level z = 0, wind from +Y towards -Y).
#   Race area (clear water): x -70..70, y -60..90.  Start line: committee yacht "committee" at (32, 0) (bow +Y) and the
#   orange inflatable "markPin" at (-32, 0).  Finish line: "finishBoat" (blue flag) at (14, 58) and yellow "markFin" at (-14, 58).
#   Boats (rigs posed by render.py every frame), roots are EMPTIES: local +Y bow, +X starboard, +Z up, origin = hull centre on
#   the waterline; set root.location, root.rotation_euler = (0, heel, yaw) (XYZ; heel > 0 leans the mast to starboard,
#   yaw > 0 turns the bow from +Y towards -X, i.e. counter-clockwise seen from above).
#     boatY (Bruno, yellow, "7") at (-10, -30, 0), boatB (Lola, blue, "3") at (10, -30, 0):
#       <p>_boom   pivot at the gooseneck (0, 0.9, 2.7); set rotation_euler = (0, 0, a): a = 0 boom aft on the centreline,
#                  a > 0 boom to starboard.  Children: <p>_boomspar, <p>_main_S / _P / _F (show one), mainsheet (auto).
#       <p>_jibstay fixed tilt along the forestay; its child <p>_jib (pivot at the tack (0, 3.85, 0.85), local Z = forestay):
#                  set rotation_euler = (0, 0, a): a = 0 clew on the centreline, a > 0 clew to starboard.
#                  Children <p>_jib_S / _P / _F; jib sheets follow automatically (STRETCH_TO constraints).
#       <p>_flat   kept level (yaw only) by a world-space Limit Rotation: children <p>_wake (origin at the bow, scale local Y
#                  0.2..1.5 with speed) and <p>_foam (waterline ring) stay flat on the water whatever the heel.
#     rib (umpire RIB) at (0, -45, 0): rib_hull, rib_flat -> rib_wake (origin at the bow) + rib_foam. Umpire spots (+-0.35, -0.9, 0.45).
#   Coast: an arc west -> north -> east 350-700 m out (town + harbour NNE, beach N, lighthouse headland NW), open sea south.
# Run: /home/user/bvenv/bin/python bahia.py  ->  sets/bahia.blend      Look tests: bahia_look.py / bahia_looks.sh
import bpy, bmesh, math, random, os, sys, time
import numpy as np
from mathutils import Vector, Matrix, Euler
from mathutils.bvhtree import BVHTree
sys.path.insert(0, "/home/user/regata")
import bk
from bk import hexc
bk.TEX = "/home/user/regata/tex/bahia"; os.makedirs(bk.TEX, exist_ok=True)
import bahia_tex as BT
import bahia_parts as BP
from bahia_parts import MB, V

T0 = time.time()
SUN = Vector((-0.45, -0.55, 0.70)).normalized()          # towards the sun: south-west, ~44 deg high
HAZE = (0.62, 0.74, 0.92, 1)

# ================================================================= shader helpers
def NT(m): return m.node_tree
def nn(nt, t, **kw):
    n = nt.nodes.new(t)
    for k, v in kw.items():
        if k.startswith("i_"): n.inputs[k[2:].replace("_", " ")].default_value = v
        else: setattr(n, k, v)
    return n
def math_(nt, op, *xs, clamp=False):
    n = nt.nodes.new("ShaderNodeMath"); n.operation = op; n.use_clamp = clamp
    for i, x in enumerate(xs):
        if x is None: continue
        if isinstance(x, (int, float)): n.inputs[i].default_value = x
        else: nt.links.new(x, n.inputs[i])
    return n.outputs[0]
def mixc(nt, f, a, b, blend="MIX"):
    n = nt.nodes.new("ShaderNodeMix"); n.data_type = "RGBA"; n.blend_type = blend
    for sock, x in ((n.inputs["Factor"], f), (n.inputs[6], a), (n.inputs[7], b)):
        if isinstance(x, (int, float)): sock.default_value = x
        elif isinstance(x, tuple): sock.default_value = x
        elif isinstance(x, str): sock.default_value = hexc(x)
        else: nt.links.new(x, sock)
    return n.outputs[2]
def mrange(nt, x, a, b, c=0.0, d=1.0, smooth=False):
    n = nt.nodes.new("ShaderNodeMapRange"); n.inputs["From Min"].default_value = a; n.inputs["From Max"].default_value = b
    n.inputs["To Min"].default_value = c; n.inputs["To Max"].default_value = d
    if smooth: n.interpolation_type = "SMOOTHSTEP"
    nt.links.new(x, n.inputs["Value"]); return n.outputs["Result"]

def haze(m, D=5000.0, mx=0.75, col=HAZE):
    D = D * 1.8 if D <= 3500.0 else D
    """aerial perspective: mix the surface towards the haze colour with distance from the camera"""
    nt = m.node_tree; out = next(n for n in nt.nodes if n.type == "OUTPUT_MATERIAL"); src = out.inputs["Surface"].links[0].from_socket
    cd = nt.nodes.new("ShaderNodeCameraData")
    f = math_(nt, "MULTIPLY", cd.outputs["View Distance"], -1.0 / D); f = math_(nt, "EXPONENT", f); f = math_(nt, "SUBTRACT", 1.0, f); f = math_(nt, "MINIMUM", f, mx)
    em = nt.nodes.new("ShaderNodeEmission"); em.inputs["Color"].default_value = col; em.inputs["Strength"].default_value = 1.0
    ms = nt.nodes.new("ShaderNodeMixShader"); nt.links.new(f, ms.inputs[0]); nt.links.new(src, ms.inputs[1]); nt.links.new(em.outputs[0], ms.inputs[2])
    nt.links.new(ms.outputs[0], out.inputs["Surface"])
    try: m.cycles.emission_sampling = "NONE"
    except Exception: pass
    return m

def principled(nt, col=None, rough=0.5, **kw):
    b = nt.nodes.new("ShaderNodeBsdfPrincipled"); b.inputs["Roughness"].default_value = rough
    if col is not None:
        if isinstance(col, str): b.inputs["Base Color"].default_value = hexc(col)
        elif isinstance(col, tuple): b.inputs["Base Color"].default_value = col
        else: nt.links.new(col, b.inputs["Base Color"])
    for k, v in kw.items(): b.inputs[k.replace("_", " ")].default_value = v
    return b

def newmat(name):
    m, nt, out = bk._nodes(name); return m, nt, out

def imat(name, path, tile=1.0, tint=None, rough=0.6, hpath=None, bstr=0.3, bdist=0.005, nc_alpha=False, **kw):
    m, nt, out = newmat(name); uv = nn(nt, "ShaderNodeUVMap"); mp = nn(nt, "ShaderNodeMapping"); mp.inputs["Scale"].default_value = (1 / tile, 1 / tile, 1)
    nt.links.new(uv.outputs[0], mp.inputs["Vector"])
    tx = nn(nt, "ShaderNodeTexImage"); tx.image = bpy.data.images.load(path, check_existing=True); nt.links.new(mp.outputs[0], tx.inputs["Vector"])
    c = tx.outputs["Color"]
    if tint: c = mixc(nt, 1.0, c, tint, "MULTIPLY")
    b = principled(nt, c, rough, **kw)
    if hpath:
        th = nn(nt, "ShaderNodeTexImage"); th.image = bpy.data.images.load(hpath, check_existing=True); th.image.colorspace_settings.name = "Non-Color"
        nt.links.new(mp.outputs[0], th.inputs["Vector"]); bp = nn(nt, "ShaderNodeBump", i_Strength=bstr, i_Distance=bdist)
        nt.links.new(th.outputs["Color"], bp.inputs["Height"]); nt.links.new(bp.outputs["Normal"], b.inputs["Normal"])
    nt.links.new(b.outputs[0], out.inputs["Surface"]); return m

P = bk.pbr

# ================================================================= materials
def hull_mat(name, gel, stripe, numpng):
    m, nt, out = newmat(name)
    tc = nn(nt, "ShaderNodeTexCoord"); sp = nn(nt, "ShaderNodeSeparateXYZ"); nt.links.new(tc.outputs["Object"], sp.inputs[0])
    x, y, z = sp.outputs[0], sp.outputs[1], sp.outputs[2]
    nz = nn(nt, "ShaderNodeTexNoise", i_Scale=3.0); nt.links.new(tc.outputs["Object"], nz.inputs["Vector"])
    g2 = tuple(c * 0.86 for c in hexc(gel)[:3]) + (1,)
    c = mixc(nt, mrange(nt, nz.outputs["Fac"], 0.35, 0.65, 0.0, 0.25), gel, g2)
    ms = math_(nt, "MULTIPLY", math_(nt, "GREATER_THAN", z, -0.03), math_(nt, "LESS_THAN", z, 0.11))
    c = mixc(nt, ms, c, stripe)
    c = mixc(nt, math_(nt, "LESS_THAN", z, -0.03), c, "#1a1c2e")
    # race number decal on both bow sides (mirrored per side so it reads correctly)
    sg = math_(nt, "SIGN", x); u = math_(nt, "MULTIPLY_ADD", math_(nt, "MULTIPLY", math_(nt, "SUBTRACT", y, 2.35), sg), 1 / 0.86, 0.5)
    v = math_(nt, "MULTIPLY_ADD", math_(nt, "SUBTRACT", z, 0.47), 1 / 0.62, 0.5)
    cb = nn(nt, "ShaderNodeCombineXYZ"); nt.links.new(u, cb.inputs[0]); nt.links.new(v, cb.inputs[1])
    tx = nn(nt, "ShaderNodeTexImage"); tx.image = bpy.data.images.load(numpng, check_existing=True); tx.extension = "CLIP"; nt.links.new(cb.outputs[0], tx.inputs["Vector"])
    side = math_(nt, "GREATER_THAN", math_(nt, "ABSOLUTE", x), 0.25)
    c = mixc(nt, math_(nt, "MULTIPLY", tx.outputs["Alpha"], side), c, tx.outputs["Color"])
    b = principled(nt, c, 0.12, Coat_Weight=0.5, Coat_Roughness=0.03)
    n2 = nn(nt, "ShaderNodeTexNoise", i_Scale=300.0); nt.links.new(tc.outputs["Object"], n2.inputs["Vector"])
    bp = nn(nt, "ShaderNodeBump", i_Strength=0.04, i_Distance=0.002); nt.links.new(n2.outputs["Fac"], bp.inputs["Height"]); nt.links.new(bp.outputs["Normal"], b.inputs["Normal"])
    nt.links.new(b.outputs[0], out.inputs["Surface"]); return m

def sail_mat(name, tex, htex, digit=None, place=None):
    """dyed sailcloth: image panels + seams bump, a little translucency (cheap: no refraction); sail number readable from both
    sides (front faces = starboard side: mirrored placement; back faces: normal placement, lower)"""
    m, nt, out = newmat(name); uv = nn(nt, "ShaderNodeUVMap")
    tx = nn(nt, "ShaderNodeTexImage"); tx.image = bpy.data.images.load(tex, check_existing=True); nt.links.new(uv.outputs[0], tx.inputs["Vector"])
    th = nn(nt, "ShaderNodeTexImage"); th.image = bpy.data.images.load(htex, check_existing=True); th.image.colorspace_settings.name = "Non-Color"; nt.links.new(uv.outputs[0], th.inputs["Vector"])
    c = tx.outputs["Color"]
    if digit:
        u0f, v0f, u0b, v0b, w, h = place
        sp = nn(nt, "ShaderNodeSeparateXYZ"); nt.links.new(uv.outputs[0], sp.inputs[0]); U, Vv = sp.outputs[0], sp.outputs[1]
        fu = math_(nt, "MULTIPLY_ADD", U, -1 / w, (u0f + w) / w); fv = math_(nt, "MULTIPLY_ADD", Vv, 1 / h, -v0f / h)
        bu = math_(nt, "MULTIPLY_ADD", U, 1 / w, -u0b / w); bv = math_(nt, "MULTIPLY_ADD", Vv, 1 / h, -v0b / h)
        geo = nn(nt, "ShaderNodeNewGeometry")
        cu = math_(nt, "ADD", math_(nt, "MULTIPLY", fu, math_(nt, "SUBTRACT", 1.0, geo.outputs["Backfacing"])), math_(nt, "MULTIPLY", bu, geo.outputs["Backfacing"]))
        cv = math_(nt, "ADD", math_(nt, "MULTIPLY", fv, math_(nt, "SUBTRACT", 1.0, geo.outputs["Backfacing"])), math_(nt, "MULTIPLY", bv, geo.outputs["Backfacing"]))
        cb = nn(nt, "ShaderNodeCombineXYZ"); nt.links.new(cu, cb.inputs[0]); nt.links.new(cv, cb.inputs[1])
        dt = nn(nt, "ShaderNodeTexImage"); dt.image = bpy.data.images.load(digit, check_existing=True); dt.extension = "CLIP"; nt.links.new(cb.outputs[0], dt.inputs["Vector"])
        c = mixc(nt, dt.outputs["Alpha"], c, "#101010")
    b = principled(nt, c, 0.42, Specular_IOR_Level=0.35)
    bp = nn(nt, "ShaderNodeBump", i_Strength=0.25, i_Distance=0.004); nt.links.new(th.outputs["Color"], bp.inputs["Height"]); nt.links.new(bp.outputs["Normal"], b.inputs["Normal"])
    tr = nn(nt, "ShaderNodeBsdfTranslucent"); nt.links.new(c, tr.inputs["Color"]); nt.links.new(bp.outputs["Normal"], tr.inputs["Normal"])
    ms = nn(nt, "ShaderNodeMixShader"); ms.inputs[0].default_value = 0.28; nt.links.new(b.outputs[0], ms.inputs[1]); nt.links.new(tr.outputs[0], ms.inputs[2])
    nt.links.new(ms.outputs[0], out.inputs["Surface"]); return m

def foam_mat(name, tint="#7fe6da", fade_attr="fade", base_a=0.55):
    """white foam (alpha texture) over aerated turquoise water; vertex attribute 'fade' (0..1) and the UV u edges fade it out"""
    m, nt, out = newmat(name); uv = nn(nt, "ShaderNodeUVMap")
    mp = nn(nt, "ShaderNodeMapping"); mp.inputs["Scale"].default_value = (1 / 3.0, 1 / 3.0, 1); nt.links.new(uv.outputs[0], mp.inputs["Vector"])
    at = nn(nt, "ShaderNodeAttribute"); at.attribute_name = "wuv"
    mp2 = nn(nt, "ShaderNodeMapping"); mp2.inputs["Scale"].default_value = (1 / 2.2, 1 / 7.0, 1); nt.links.new(at.outputs["Vector"], mp2.inputs["Vector"])
    tx = nn(nt, "ShaderNodeTexImage"); tx.image = bpy.data.images.load(BT.foam_png(), check_existing=True); nt.links.new(mp2.outputs[0], tx.inputs["Vector"])
    fa = nn(nt, "ShaderNodeAttribute"); fa.attribute_name = fade_attr
    fd = fa.outputs["Fac"]
    a = math_(nt, "MULTIPLY", tx.outputs["Alpha"], fd)
    a2 = math_(nt, "MULTIPLY", math_(nt, "POWER", fd, 1.5), base_a)
    alpha = math_(nt, "MAXIMUM", math_(nt, "MULTIPLY", a, 1.4), a2, clamp=True)
    col = mixc(nt, math_(nt, "MULTIPLY", tx.outputs["Alpha"], 1.3, clamp=True), tint, "#f8fbfc")
    b = principled(nt, col, 0.35); nt.links.new(alpha, b.inputs["Alpha"])
    nt.links.new(b.outputs[0], out.inputs["Surface"]); return m

def sea_mat(name):
    m, nt, out = newmat(name)
    geo = nn(nt, "ShaderNodeNewGeometry"); cd = nn(nt, "ShaderNodeCameraData"); dist = cd.outputs["View Distance"]
    pos = geo.outputs["Position"]
    def sc(v, s):
        n = nt.nodes.new("ShaderNodeVectorMath"); n.operation = "MULTIPLY"; n.inputs[1].default_value = s; nt.links.new(v, n.inputs[0]); return n.outputs[0]
    def noise(v, scale, det, rough=0.55, dim="3D"):
        n = nn(nt, "ShaderNodeTexNoise", i_Scale=scale, i_Detail=det, i_Roughness=rough); nt.links.new(v, n.inputs["Vector"]); return n.outputs["Fac"]
    # swell + chop + small waves + ripples (fbm noise, stretched across the wind), each faded out with camera distance
    swell = noise(sc(pos, (0.030, 0.052, 0.0)), 1.0, 2, 0.5)
    sw2 = noise(sc(pos, (0.008, 0.016, 0.0)), 1.0, 1, 0.5)
    chop = noise(sc(pos, (0.26, 0.42, 0.0)), 1.0, 2.5, 0.6)
    chop2 = noise(sc(pos, (1.0, 1.4, 0.0)), 1.0, 3, 0.55)
    rip = noise(sc(pos, (3.6, 4.6, 0.0)), 1.0, 2, 0.5)
    # bump strengths fade with the pixel footprint on the water (distance / cos(incidence)): no aliasing sparkle at grazing angles
    si = nn(nt, "ShaderNodeSeparateXYZ"); nt.links.new(geo.outputs["Incoming"], si.inputs[0])
    g = math_(nt, "DIVIDE", dist, math_(nt, "MAXIMUM", math_(nt, "ABSOLUTE", si.outputs[2]), 0.004))
    f0 = mrange(nt, g, 3000, 40000, 1.0, 0.35); fs = mrange(nt, g, 250, 1800, 1.0, 0.0)
    fc = mrange(nt, g, 70, 400, 1.0, 0.0); fc2 = mrange(nt, g, 20, 110, 1.0, 0.0); fr = mrange(nt, g, 8, 40, 0.6, 0.0)
    b0 = nn(nt, "ShaderNodeBump", i_Distance=2.5); nt.links.new(f0, b0.inputs["Strength"]); nt.links.new(sw2, b0.inputs["Height"])
    b1 = nn(nt, "ShaderNodeBump", i_Distance=1.0); nt.links.new(fs, b1.inputs["Strength"]); nt.links.new(swell, b1.inputs["Height"]); nt.links.new(b0.outputs[0], b1.inputs["Normal"])
    b2 = nn(nt, "ShaderNodeBump", i_Distance=0.22); nt.links.new(fc, b2.inputs["Strength"]); nt.links.new(chop, b2.inputs["Height"]); nt.links.new(b1.outputs[0], b2.inputs["Normal"])
    b2b = nn(nt, "ShaderNodeBump", i_Distance=0.05); nt.links.new(fc2, b2b.inputs["Strength"]); nt.links.new(chop2, b2b.inputs["Height"]); nt.links.new(b2.outputs[0], b2b.inputs["Normal"])
    b3 = nn(nt, "ShaderNodeBump", i_Distance=0.012); nt.links.new(fr, b3.inputs["Strength"]); nt.links.new(rip, b3.inputs["Height"]); nt.links.new(b2b.outputs[0], b3.inputs["Normal"])
    # colour: turquoise near the camera -> deep blue far away; shallow turquoise along the coast (vertex attribute)
    near = mixc(nt, mrange(nt, dist, 12, 260, 0, 1, True), (0.004, 0.060, 0.120, 1), (0.003, 0.020, 0.110, 1))
    sh = nn(nt, "ShaderNodeAttribute"); sh.attribute_name = "shallow"
    col = mixc(nt, sh.outputs["Fac"], near, (0.02, 0.22, 0.21, 1))
    col = mixc(nt, 1.0, col, mrange(nt, math_(nt, "ADD", chop, math_(nt, "MULTIPLY", swell, 0.5)), 0.4, 1.1, 0.7, 1.45), "MULTIPLY")
    # whitecaps (sparse) near
    wc = math_(nt, "MULTIPLY", mrange(nt, math_(nt, "ADD", chop, math_(nt, "MULTIPLY", noise(sc(pos, (0.05, 0.08, 0)), 1.0, 2), 0.5)), 0.92, 1.02), fc)
    wc = math_(nt, "MULTIPLY", wc, mrange(nt, chop2, 0.45, 0.7))
    wc = math_(nt, "MULTIPLY", wc, mrange(nt, dist, 18, 45))                     # no blotchy whitecaps right at the camera
    col = mixc(nt, wc, col, (0.85, 0.9, 0.92, 1))
    rough = math_(nt, "ADD", math_(nt, "ADD", mrange(nt, dist, 6, 60, 0.03, 0.045), mrange(nt, dist, 60, 500, 0.0, -0.015)), math_(nt, "MULTIPLY", wc, 0.5))
    b = principled(nt, col, 0.05, IOR=1.33, Specular_IOR_Level=0.55)
    nt.links.new(rough, b.inputs["Roughness"]); nt.links.new(b3.outputs[0], b.inputs["Normal"])
    nt.links.new(b.outputs[0], out.inputs["Surface"])
    return haze(m, 9000.0, 0.8)

def terrain_mat(name):
    m, nt, out = newmat(name)
    geo = nn(nt, "ShaderNodeNewGeometry"); pos = geo.outputs["Position"]
    sp = nn(nt, "ShaderNodeSeparateXYZ"); nt.links.new(pos, sp.inputs[0]); z = sp.outputs[2]
    sn = nn(nt, "ShaderNodeSeparateXYZ"); nt.links.new(geo.outputs["Normal"], sn.inputs[0]); slope = math_(nt, "SUBTRACT", 1.0, sn.outputs[2])
    def noise(scale, det=4, rough=0.6):
        n = nn(nt, "ShaderNodeTexNoise", i_Scale=scale, i_Detail=det, i_Roughness=rough); nt.links.new(pos, n.inputs["Vector"]); return n.outputs["Fac"]
    n1 = noise(0.012, 5); n2 = noise(0.05, 4); n3 = noise(0.4, 3)
    veg = mixc(nt, mrange(nt, n1, 0.4, 0.62), "#6f9a2a", "#335e1e")
    veg = mixc(nt, mrange(nt, n2, 0.55, 0.66), veg, "#c4a040")                                    # dry golden grass
    veg = mixc(nt, mrange(nt, n2, 0.30, 0.22), veg, "#7aa83a")                                     # fresh green patches
    veg = mixc(nt, 1.0, veg, mrange(nt, n3, 0.3, 0.7, 0.8, 1.15), "MULTIPLY")
    fo = nn(nt, "ShaderNodeAttribute"); fo.attribute_name = "forest"
    veg = mixc(nt, math_(nt, "MULTIPLY", fo.outputs["Fac"], 0.85), veg, "#1f4a16")
    tr = nn(nt, "ShaderNodeTexWave", wave_type="BANDS", bands_direction="Z", i_Scale=1.0, i_Distortion=2.0, i_Detail=2.0)
    vs_ = nt.nodes.new("ShaderNodeVectorMath"); vs_.operation = "MULTIPLY"; vs_.inputs[1].default_value = (0.0, 0.0, 1 / 4.0); nt.links.new(pos, vs_.inputs[0]); nt.links.new(vs_.outputs[0], tr.inputs["Vector"])
    terr = math_(nt, "MULTIPLY", mrange(nt, noise(0.006, 2), 0.55, 0.62), math_(nt, "SUBTRACT", 1.0, fo.outputs["Fac"]))
    veg = mixc(nt, math_(nt, "MULTIPLY", terr, mrange(nt, tr.outputs["Fac"], 0.2, 0.8, 0.0, 0.8)), veg, "#c79a52")    # terraces: dry earth + olive rows
    rock = mixc(nt, mrange(nt, n3, 0.35, 0.65), "#d6bb8a", "#9a7a56")
    rock = mixc(nt, mrange(nt, noise(0.03, 3), 0.4, 0.65), rock, "#b3a690")                       # grey limestone
    rock = mixc(nt, mrange(nt, noise(1.5, 2), 0.55, 0.7), rock, "#7a6450")
    st_ = nn(nt, "ShaderNodeTexWave", wave_type="BANDS", bands_direction="Z", i_Scale=1.0, i_Distortion=14.0, i_Detail=4.0, i_Detail_Scale=1.5)
    vz = nt.nodes.new("ShaderNodeVectorMath"); vz.operation = "MULTIPLY"; vz.inputs[1].default_value = (0.02, 0.02, 1 / 2.2); nt.links.new(pos, vz.inputs[0]); nt.links.new(vz.outputs[0], st_.inputs["Vector"])
    dn = nn(nt, "ShaderNodeTexNoise", i_Scale=0.08, i_Detail=4); nt.links.new(pos, dn.inputs["Vector"])
    dv = nt.nodes.new("ShaderNodeVectorMath"); dv.operation = "MULTIPLY_ADD"; dv.inputs[1].default_value = (9.0, 9.0, 9.0); nt.links.new(dn.outputs["Color"], dv.inputs[0]); nt.links.new(pos, dv.inputs[2])
    vo = nn(nt, "ShaderNodeTexVoronoi", feature="DISTANCE_TO_EDGE", i_Scale=0.33); nt.links.new(dv.outputs[0], vo.inputs["Vector"])
    crack = math_(nt, "MULTIPLY", mrange(nt, vo.outputs["Distance"], 0.0, 0.035, 1.0, 0.0), mrange(nt, noise(0.05, 2), 0.45, 0.6))
    rock = mixc(nt, 1.0, rock, mrange(nt, st_.outputs["Fac"], 0.0, 1.0, 0.86, 1.06), "MULTIPLY")
    rock = mixc(nt, math_(nt, "MULTIPLY", crack, 0.55), rock, "#4a3d30")
    rf = math_(nt, "MAXIMUM", mrange(nt, slope, 0.28, 0.5), mrange(nt, math_(nt, "ADD", z, math_(nt, "MULTIPLY", n2, 8.0)), 9.0, 5.0))
    rf = math_(nt, "MAXIMUM", rf, math_(nt, "MULTIPLY", mrange(nt, z, 380, 750), mrange(nt, n2, 0.5, 0.65, 0.0, 0.8)))
    c = mixc(nt, rf, veg, rock)
    at = nn(nt, "ShaderNodeAttribute"); at.attribute_name = "beach"; c = mixc(nt, at.outputs["Fac"], c, "#ecd7a4")
    tw = nn(nt, "ShaderNodeAttribute"); tw.attribute_name = "town"; c = mixc(nt, math_(nt, "MULTIPLY", tw.outputs["Fac"], mrange(nt, n2, 0.3, 0.7, 0.15, 0.6)), c, "#bfae8a")
    wet = mrange(nt, z, 1.2, 0.3); c = mixc(nt, math_(nt, "MULTIPLY", wet, 0.5), c, "#4a4035")
    fm = math_(nt, "MULTIPLY", mrange(nt, z, 0.45, 0.05), mrange(nt, noise(0.6, 3), 0.35, 0.55)); c = mixc(nt, fm, c, "#f4f7f6")
    b = principled(nt, c, 0.9, Specular_IOR_Level=0.3)
    cdd = nn(nt, "ShaderNodeCameraData"); bs_ = mrange(nt, cdd.outputs["View Distance"], 100, 900, 0.6, 0.05)
    hgt = math_(nt, "ADD", n3, math_(nt, "MULTIPLY", rf, math_(nt, "SUBTRACT", math_(nt, "MULTIPLY", st_.outputs["Fac"], 0.6), math_(nt, "MULTIPLY", crack, 1.5))))
    bp = nn(nt, "ShaderNodeBump", i_Distance=0.5); nt.links.new(bs_, bp.inputs["Strength"]); nt.links.new(hgt, bp.inputs["Height"]); nt.links.new(bp.outputs["Normal"], b.inputs["Normal"])
    nt.links.new(b.outputs[0], out.inputs["Surface"])
    return haze(m, 6500.0, 0.75)

def inst_attr(nt, name, kind="Color"):
    a = nt.nodes.new("ShaderNodeAttribute"); a.attribute_type = "INSTANCER"; a.attribute_name = name; return a.outputs[kind]

def facade_mat(name, path):
    m, nt, out = newmat(name); uv = nn(nt, "ShaderNodeUVMap")
    off = nn(nt, "ShaderNodeCombineXYZ"); nt.links.new(inst_attr(nt, "uvo", "Fac"), off.inputs[0])
    ad = nt.nodes.new("ShaderNodeVectorMath"); ad.operation = "ADD"; nt.links.new(uv.outputs[0], ad.inputs[0]); nt.links.new(off.outputs[0], ad.inputs[1])
    tx = nn(nt, "ShaderNodeTexImage"); img = bpy.data.images.load(path, check_existing=True); img.alpha_mode = "CHANNEL_PACKED"; tx.image = img
    nt.links.new(ad.outputs[0], tx.inputs["Vector"])
    wall = mixc(nt, 1.0, tx.outputs["Color"], inst_attr(nt, "tint"), "MULTIPLY")
    c = mixc(nt, tx.outputs["Alpha"], tx.outputs["Color"], wall)
    b = principled(nt, c, 0.8, Specular_IOR_Level=0.35)
    nt.links.new(b.outputs[0], out.inputs["Surface"]); return haze(m, 3500.0)

def tinted(name, rough=0.6, lo=0.75, hi=1.15, base="#ffffff", D=3500.0, attr="tint", noise=0.0, bump=0.0, bscale=3.0):
    """colour from the instancer's 'tint' attribute (x a little noise), for instanced trees / boats / umbrellas"""
    m, nt, out = newmat(name); c = inst_attr(nt, attr)
    if noise:
        tc = nn(nt, "ShaderNodeTexCoord"); nz = nn(nt, "ShaderNodeTexNoise", i_Scale=bscale, i_Detail=3); nt.links.new(tc.outputs["Object"], nz.inputs["Vector"])
        c = mixc(nt, 1.0, c, mrange(nt, nz.outputs["Fac"], 0.3, 0.7, lo, hi), "MULTIPLY")
    b = principled(nt, c, rough)
    if bump:
        bp = nn(nt, "ShaderNodeBump", i_Strength=bump, i_Distance=0.3); nt.links.new(nz.outputs["Fac"], bp.inputs["Height"]); nt.links.new(bp.outputs["Normal"], b.inputs["Normal"])
    nt.links.new(b.outputs[0], out.inputs["Surface"]); return haze(m, D)

def stripes_mat(name):
    """umbrella canvas: instancer tint stripes alternating with white (UV u * 8 per turn)"""
    m, nt, out = newmat(name); uv = nn(nt, "ShaderNodeUVMap"); sp = nn(nt, "ShaderNodeSeparateXYZ"); nt.links.new(uv.outputs[0], sp.inputs[0])
    s = math_(nt, "GREATER_THAN", math_(nt, "FRACT", sp.outputs[0]), 0.5)
    c = mixc(nt, s, inst_attr(nt, "tint"), "#f8f4ea")
    b = principled(nt, c, 0.7); nt.links.new(b.outputs[0], out.inputs["Surface"]); return haze(m, 3500.0)

def roof_mat(name, inst=True):
    m, nt, out = newmat(name); tc = nn(nt, "ShaderNodeTexCoord")
    nz = nn(nt, "ShaderNodeTexNoise", i_Scale=0.5, i_Detail=3); nt.links.new(tc.outputs["Object"], nz.inputs["Vector"])
    c = mixc(nt, mrange(nt, nz.outputs["Fac"], 0.35, 0.65), "#c8582a", "#9a3e22")
    if inst: c = mixc(nt, 1.0, c, inst_attr(nt, "rooft"), "MULTIPLY")
    wv = nn(nt, "ShaderNodeTexWave", wave_type="BANDS", bands_direction="Z", i_Scale=1.0, i_Distortion=0.0)
    sc_ = nt.nodes.new("ShaderNodeVectorMath"); sc_.operation = "MULTIPLY"; sc_.inputs[1].default_value = (0.0, 0.0, 1 / 0.35 / 1.0); nt.links.new(tc.outputs["Object"], sc_.inputs[0]); nt.links.new(sc_.outputs[0], wv.inputs["Vector"])
    c = mixc(nt, 1.0, c, mrange(nt, wv.outputs["Fac"], 0.0, 1.0, 0.7, 1.05), "MULTIPLY")
    b = principled(nt, c, 0.75)
    bp = nn(nt, "ShaderNodeBump", i_Strength=0.6, i_Distance=0.05); nt.links.new(wv.outputs["Fac"], bp.inputs["Height"]); nt.links.new(bp.outputs["Normal"], b.inputs["Normal"])
    nt.links.new(b.outputs[0], out.inputs["Surface"]); return haze(m, 3500.0)

def banded(name, cols, period, rough=0.4, axis=2, offset=0.0):
    """stripes along the object's z (lighthouse bands, beacons)"""
    m, nt, out = newmat(name); tc = nn(nt, "ShaderNodeTexCoord"); sp = nn(nt, "ShaderNodeSeparateXYZ"); nt.links.new(tc.outputs["Object"], sp.inputs[0])
    s = math_(nt, "GREATER_THAN", math_(nt, "FRACT", math_(nt, "MULTIPLY_ADD", sp.outputs[axis], 1 / period, offset)), 0.5)
    c = mixc(nt, s, cols[0], cols[1]); b = principled(nt, c, rough); nt.links.new(b.outputs[0], out.inputs["Surface"]); return haze(m, 3500.0)

def mats():
    M = {}
    nc, nh = BT.nonskid_png(); M["deck"] = imat("ba_deck", nc, 0.4, "#d6d2c6", 0.75, nh, 0.35, 0.002)
    M["gel"] = P("ba_gel", "#f3f1ea", rough=0.18, noise=0.04, bump=0.02, coat=0.3)
    M["white"] = P("ba_white", "#f4f2ec", rough=0.22, noise=0.05, bump=0.02, coat=0.2)
    M["whitehull"] = P("ba_whitehull", "#f2f2ee", rough=0.15, noise=0.05, bump=0.01, coat=0.4)
    M["window"] = P("ba_window", "#0e141c", rough=0.04, noise=0.05, bump=0.0, spec=0.6)
    M["smoked"] = P("ba_smoked", "#2a2420", rough=0.06, noise=0.05, bump=0.0, spec=0.6)
    M["alu"] = P("ba_alu", "#c8ccd2", rough=0.3, metal=1.0, noise=0.08, bump=0.0)
    M["alu_dark"] = P("ba_alud", "#3a3e44", rough=0.35, metal=0.8, noise=0.08, bump=0.0)
    M["steel"] = P("ba_steel", "#dfe3e8", rough=0.15, metal=1.0, noise=0.05, bump=0.0)
    M["chrome"] = P("ba_chrome", "#eef0f2", rough=0.08, metal=1.0, noise=0.03, bump=0.0)
    M["wire"] = P("ba_wire", "#9aa0a8", rough=0.3, metal=1.0, noise=0.0, bump=0.0)
    M["black"] = P("ba_black", "#141416", rough=0.4, noise=0.05, bump=0.0)
    M["red"] = P("ba_red", "#d81e1e", rough=0.4, noise=0.05, bump=0.0)
    M["green"] = P("ba_green", "#18b040", rough=0.4, noise=0.05, bump=0.0)
    M["mast"] = P("ba_mast", "#1a1b1e", rough=0.22, noise=0.08, nscale=40, bump=0.0, coat=0.6)
    M["teak"] = P("ba_teakm", "#a8703c", rough=0.55, noise=0.25, nscale=30, bump=0.15, bscale=120, base2="#7a4a24")
    M["teakdeck"] = imat("ba_teakdeck", BT.teak_png(), 1.2, None, 0.6)
    for k, c in (("rope_r", "#e0201c"), ("rope_b", "#1a4fe0"), ("rope_y", "#ffd21a"), ("rope_g", "#18a048"), ("rope_o", "#ff6a10"), ("rope_w", "#f0ede4")):
        M[k] = P("ba_" + k, c, rough=0.75, noise=0.25, nscale=200, bump=0.3, bscale=400)
    M["navy"] = P("ba_navy", "#0f1f4a", rough=0.1, noise=0.06, bump=0.01, coat=0.6)
    M["canvas"] = P("ba_canvas", "#16306e", rough=0.85, noise=0.15, nscale=30, bump=0.1, bscale=200)
    M["cushion"] = P("ba_cushion", "#f0e8d6", rough=0.7, noise=0.1, bump=0.1, bscale=60)
    M["fender"] = P("ba_fender", "#1546c8", rough=0.35, noise=0.06, bump=0.0, coat=0.3)
    M["fender_blue"] = M["fender"]
    M["chain"] = P("ba_chain", "#5a5048", rough=0.6, metal=0.8, noise=0.3)
    M["flags"] = imat("ba_flagsm", BT.flags_png(), 1.0, None, 0.7); fl = M["flags"].node_tree
    tx = next(n for n in fl.nodes if n.type == "TEX_IMAGE"); bs = next(n for n in fl.nodes if n.type == "BSDF_PRINCIPLED"); fl.links.new(tx.outputs["Alpha"], bs.inputs["Alpha"])
    M["flag_orange"] = P("ba_flag_or", "#ff6a00", rough=0.7, noise=0.1, bump=0.0)
    M["flag_blue"] = P("ba_flag_bl", "#1036c8", rough=0.7, noise=0.1, bump=0.0)
    M["flag_blueF"] = P("ba_flag_blF", "#0b2fd8", rough=0.7, noise=0.15, nscale=4, bump=0.0)
    M["flag_y"] = P("ba_flag_y", "#ffd400", rough=0.7, noise=0.1, bump=0.0)
    M["lifering"] = P("ba_lifering", "#ff4a10", rough=0.5, noise=0.1, bump=0.0)
    M["stripe_blue"] = P("ba_stripe_blue", "#0b3fd0", rough=0.15, noise=0.05, bump=0.0, coat=0.5)
    M["rib_hull"] = P("ba_ribhull", "#ff6a12", rough=0.15, noise=0.06, bump=0.0, coat=0.5)
    M["rib_deck"] = imat("ba_ribdeck", nc, 0.4, "#8a8e94", 0.8, nh, 0.3, 0.002)
    M["tube"] = P("ba_tube", "#6a7078", rough=0.55, noise=0.08, nscale=3, bump=0.05, bscale=30)
    M["tube_dark"] = P("ba_tubed", "#2a2c30", rough=0.6, noise=0.05, bump=0.0)
    M["screen"] = P("ba_screen", "#4a5a64", rough=0.02, noise=0.0, bump=0.0, spec=0.9)
    M["engine"] = P("ba_engine", "#1c1d20", rough=0.25, noise=0.05, bump=0.0, coat=0.5)
    M["engine2"] = P("ba_engine2", "#2c2e33", rough=0.4, noise=0.05, bump=0.0)
    M["engine_band"] = P("ba_engine_band", "#e02020", rough=0.3, noise=0.05, bump=0.0)
    M["band_reflect"] = P("ba_bandref", "#e8eaee", rough=0.25, metal=0.6, noise=0.05, bump=0.0)
    M["buoy_or"] = P("ba_buoy_or", "#ff5a00", rough=0.22, noise=0.06, nscale=2, bump=0.03, bscale=20, coat=0.4)
    M["buoy_ye"] = P("ba_buoy_ye", "#ffd000", rough=0.22, noise=0.06, nscale=2, bump=0.03, bscale=20, coat=0.4)
    M["furled"] = P("ba_furled", "#e8e6de", rough=0.7, noise=0.1, bump=0.0)
    M["red_hull"] = P("ba_redhull", "#c8141c", rough=0.3, noise=0.12, nscale=3, bump=0.05, coat=0.3)
    M["blue_trim"] = P("ba_bluetrim", "#1a5ad8", rough=0.3, noise=0.05, bump=0.0)
    M["wood"] = P("ba_wood", "#9a6a3a", rough=0.6, noise=0.25, nscale=20, bump=0.2, bscale=60, base2="#6a4422")
    M["net"] = P("ba_net", "#1f8a5a", rough=0.9, noise=0.3, nscale=30, bump=0.5, bscale=80)
    M["float_o"] = P("ba_floato", "#ff7a10", rough=0.4, noise=0.05, bump=0.0)
    M["crate"] = P("ba_crate", "#1a7ad8", rough=0.5, noise=0.08, bump=0.0)
    M["dinghy_in"] = P("ba_dinghyin", "#e6e2d8", rough=0.5, noise=0.08, bump=0.0)
    M["ped_blue"] = P("ba_pedblue", "#1a8ae8", rough=0.3, noise=0.05, bump=0.0)
    M["ped_yel"] = P("ba_pedyel", "#ffcc10", rough=0.3, noise=0.05, bump=0.0)
    M["ped_slide"] = P("ba_pedslide", "#ff3a8a", rough=0.25, noise=0.05, bump=0.0, coat=0.4)
    M["lantern"] = P("ba_lantern", "#ffe9b0", rough=0.1, emis="#ffe2a0", emis_s=0.4)
    return M

# ================================================================= light and sky
def light(sc):
    L = bk.collection("lights")
    ld = bpy.data.lights.new("sun", "SUN"); ld.energy = 4.8; ld.color = (1.0, 0.93, 0.83); ld.angle = math.radians(0.8)
    ob = bpy.data.objects.new("sun", ld); L.objects.link(ob); ob.rotation_mode = "QUATERNION"; ob.rotation_quaternion = (-SUN).to_track_quat("-Z", "Y")
    w = bpy.data.worlds.new("bahia_sky"); sc.world = w
    try: w.use_nodes = True
    except Exception: pass
    nt = w.node_tree; nt.nodes.clear(); N = nt.nodes.new; lk = nt.links.new; out = N("ShaderNodeOutputWorld")
    tc = N("ShaderNodeTexCoord"); sp = N("ShaderNodeSeparateXYZ"); lk(tc.outputs["Generated"], sp.inputs[0])
    cr = N("ShaderNodeValToRGB"); lk(sp.outputs["Z"], cr.inputs["Fac"]); e = cr.color_ramp
    e.elements[0].position = 0.0; e.elements[0].color = (0.70, 0.80, 0.95, 1); e.elements[1].position = 0.6; e.elements[1].color = (0.06, 0.25, 0.85, 1)
    el = e.elements.new(0.05); el.color = (0.45, 0.63, 0.97, 1); el = e.elements.new(0.2); el.color = (0.17, 0.42, 0.96, 1)
    # cumulus on a flat cloud layer, denser near the horizon
    ad = N("ShaderNodeMath"); ad.operation = "ADD"; ad.inputs[1].default_value = 0.05; lk(sp.outputs["Z"], ad.inputs[0])
    dx = N("ShaderNodeMath"); dx.operation = "DIVIDE"; lk(sp.outputs["X"], dx.inputs[0]); lk(ad.outputs[0], dx.inputs[1])
    dy = N("ShaderNodeMath"); dy.operation = "DIVIDE"; lk(sp.outputs["Y"], dy.inputs[0]); lk(ad.outputs[0], dy.inputs[1])
    cb = N("ShaderNodeCombineXYZ"); lk(dx.outputs[0], cb.inputs[0]); lk(dy.outputs[0], cb.inputs[1])
    n1 = N("ShaderNodeTexNoise"); n1.noise_dimensions = "2D"; n1.inputs["Scale"].default_value = 0.32; n1.inputs["Detail"].default_value = 12; n1.inputs["Roughness"].default_value = 0.62; lk(cb.outputs[0], n1.inputs["Vector"])
    cm = N("ShaderNodeMapRange"); cm.inputs["From Min"].default_value = 0.53; cm.inputs["From Max"].default_value = 0.63; lk(n1.outputs["Fac"], cm.inputs["Value"])
    hz = N("ShaderNodeMapRange"); hz.inputs["From Min"].default_value = 0.42; hz.inputs["From Max"].default_value = 0.10; lk(sp.outputs["Z"], hz.inputs["Value"])
    hz2 = N("ShaderNodeMapRange"); hz2.inputs["From Min"].default_value = 0.004; hz2.inputs["From Max"].default_value = 0.03; lk(sp.outputs["Z"], hz2.inputs["Value"])
    hh = N("ShaderNodeMath"); hh.operation = "MULTIPLY"; lk(hz.outputs["Result"], hh.inputs[0]); lk(hz2.outputs["Result"], hh.inputs[1])
    ca = N("ShaderNodeMath"); ca.operation = "MULTIPLY"; lk(cm.outputs["Result"], ca.inputs[0]); lk(hh.outputs[0], ca.inputs[1])
    off = N("ShaderNodeVectorMath"); off.operation = "ADD"; off.inputs[1].default_value = (0.25, 0.18, 0); lk(cb.outputs[0], off.inputs[0])
    n2 = N("ShaderNodeTexNoise"); n2.noise_dimensions = "2D"; n2.inputs["Scale"].default_value = 0.32; n2.inputs["Detail"].default_value = 12; n2.inputs["Roughness"].default_value = 0.62; lk(off.outputs[0], n2.inputs["Vector"])
    sh = N("ShaderNodeMath"); sh.operation = "SUBTRACT"; lk(n1.outputs["Fac"], sh.inputs[0]); lk(n2.outputs["Fac"], sh.inputs[1])
    shm = N("ShaderNodeMapRange"); shm.inputs["From Min"].default_value = -0.05; shm.inputs["From Max"].default_value = 0.08; lk(sh.outputs[0], shm.inputs["Value"])
    ccol = N("ShaderNodeMix"); ccol.data_type = "RGBA"; lk(shm.outputs["Result"], ccol.inputs["Factor"]); ccol.inputs[6].default_value = (0.55, 0.62, 0.80, 1); ccol.inputs[7].default_value = (1.0, 0.97, 0.92, 1)
    mx = N("ShaderNodeMix"); mx.data_type = "RGBA"; lk(ca.outputs[0], mx.inputs["Factor"]); lk(cr.outputs["Color"], mx.inputs[6]); lk(ccol.outputs[2], mx.inputs[7])
    # below the horizon (seen only past the sea's edge): horizon haze
    bl = N("ShaderNodeMath"); bl.operation = "LESS_THAN"; bl.inputs[1].default_value = 0.0; lk(sp.outputs["Z"], bl.inputs[0])
    mx2 = N("ShaderNodeMix"); mx2.data_type = "RGBA"; lk(bl.outputs[0], mx2.inputs["Factor"]); lk(mx.outputs[2], mx2.inputs[6]); mx2.inputs[7].default_value = HAZE
    bgc = N("ShaderNodeBackground"); lk(mx2.outputs[2], bgc.inputs["Color"]); bgc.inputs["Strength"].default_value = 1.0
    bgl = N("ShaderNodeBackground"); bgl.inputs["Color"].default_value = (0.55, 0.72, 1.0, 1); bgl.inputs["Strength"].default_value = 0.9
    lp = N("ShaderNodeLightPath"); mxr = N("ShaderNodeMath"); mxr.operation = "MAXIMUM"; lk(lp.outputs["Is Camera Ray"], mxr.inputs[0]); lk(lp.outputs["Is Glossy Ray"], mxr.inputs[1])
    ms = N("ShaderNodeMixShader"); lk(mxr.outputs[0], ms.inputs[0]); lk(bgl.outputs[0], ms.inputs[1]); lk(bgc.outputs[0], ms.inputs[2])
    lk(ms.outputs[0], out.inputs["Surface"])
    try: w.cycles.sampling_method = "NONE"
    except Exception: pass

# ================================================================= coast geometry
LAND = (-35.0, 215.0)                      # azimuth range of the land (deg, from +X counter-clockwise)
_NZ = {}
def nimg(seed, beta=1.8):
    if seed not in _NZ: _NZ[seed] = BT.tnoise(512, beta, 100 + seed)
    return _NZ[seed]
def nsamp(seed, x, y, period=3000.0, beta=1.8):
    img = nimg(seed, beta); H, W = img.shape; u = (np.asarray(x) / period % 1.0) * W; v = (np.asarray(y) / period % 1.0) * H
    x0 = np.floor(u).astype(int); y0 = np.floor(v).astype(int); fx = u - x0; fy = v - y0; g = lambda a, b: img[b % H, a % W]
    return g(x0, y0) * (1 - fx) * (1 - fy) + g(x0 + 1, y0) * fx * (1 - fy) + g(x0, y0 + 1) * (1 - fx) * fy + g(x0 + 1, y0 + 1) * fx * fy
def gauss(x, c, w): return np.exp(-((np.asarray(x) - c) / w) ** 2)
def sstep(a, b, x): t = np.clip((np.asarray(x) - a) / (b - a), 0, 1); return t * t * (3 - 2 * t)

def rcoast(th):
    """coast radius (m) at azimuth th (deg)"""
    th = np.asarray(th, dtype=float); q = (th - 90.0) / 90.0
    r = 450 + 190 * q ** 2 + 260 * np.clip(np.abs(q) - 1.0, 0, None) ** 1.5 * 4
    r = r - 95 * gauss(th, 152, 6.5)                      # lighthouse headland (NW)
    r = r + 45 * gauss(th, 116, 7.0)                      # beach cove (N)
    r = r - 55 * gauss(th, 20, 9.0)                       # rocky point (E)
    r = r + 10 * np.sin(np.radians(th) * 9) + 5 * np.sin(np.radians(th) * 23 + 1)
    return r

BEACH = lambda th: gauss(th, 116, 6.0)
HARB = lambda th: sstep(46, 52, th) * (1 - sstep(80, 86, th))
TOWN = lambda th, d: sstep(40, 50, th) * (1 - sstep(88, 98, th)) * (1 - sstep(250, 300, d))

def height(th, d, x, y):
    th = np.asarray(th); d = np.asarray(d)
    n1 = nsamp(1, x, y); n2 = nsamp(2, x, y, 1200.0); n3 = nsamp(3, x, y, 6000.0, 2.2)
    cliff = 5 + 22 * n1 + 26 * gauss(th, 152, 6)
    shore = cliff * sstep(-2, 22, d)
    beach = 0.045 * np.maximum(d, 0) + 0.1
    quay = 1.6 + 0.16 * np.maximum(d - 12, 0) * sstep(12, 30, d)
    wb = BEACH(th) * (1 - sstep(60, 120, d)); wh = HARB(th) * (1 - sstep(260, 340, d))
    rug = (nsamp(11, x, y, 300.0, 1.3) - 0.5) * 32 * sstep(-2, 5, d) * (1 - sstep(30, 70, d))
    near = (shore + rug) * (1 - wb) * (1 - wh) + beach * wb + quay * wh
    hills = (85 + 70 * (n2 - 0.5) * 2) * (1 - np.exp(-np.maximum(d, 0) / 320.0)) * (1 - 0.7 * wh * (1 - sstep(150, 300, d))) + 40 * (n1 - 0.4) * sstep(150, 600, d)
    rid = 1 - np.abs(2 * nsamp(8, x, y, 2200.0, 2.0) - 1)
    mount = 520 * sstep(800, 3000, d) * (0.4 + 0.75 * n3 + 0.3 * rid ** 1.5)
    h = near + hills * sstep(0, 60, d) + mount
    under = -1.5 + 0.25 * np.minimum(d, 0)
    return np.where(d < 0, np.minimum(under + 1.5 * sstep(-6, 0, d) * near, near), h)

def forest(x, y):
    """pine-wood density 0..1 (also darkens the ground under the woods)"""
    return sstep(0.47, 0.62, nsamp(5, x, y, 1600.0, 2.0))

def terrain(C, mat):
    ths = np.arange(LAND[0], LAND[1] + 1e-6, 0.2)
    ds = np.array([-60, -25, -10, -4, -1, 1, 3, 6, 10, 15, 21, 28, 36, 46, 58, 72, 88, 106, 126, 150, 178, 210, 246, 286, 330, 380, 440, 510, 590, 680,
                   790, 920, 1070, 1250, 1460, 1700, 1980, 2300, 2700, 3200, 3800, 4500], float)
    TH, D = np.meshgrid(ths, ds, indexing="xy")
    # the land tapers into the sea at both ends of the arc
    endf = sstep(LAND[0], LAND[0] + 25, TH) * (1 - sstep(LAND[1] - 25, LAND[1], TH))
    R = rcoast(TH) + D; X = R * np.cos(np.radians(TH)); Y = R * np.sin(np.radians(TH))
    Z = height(TH, D, X, Y) * endf - 3.0 * (1 - endf)
    nx, ny = len(ths), len(ds)
    co = np.stack([X, Y, Z], -1).reshape(-1, 3).astype(np.float32)
    i = np.arange(nx - 1); j = np.arange(ny - 1); I, J = np.meshgrid(i, j); a = (J * nx + I).ravel()
    quads = np.stack([a, a + 1, a + 1 + nx, a + nx], -1)
    me = bpy.data.meshes.new("terrain"); me.vertices.add(len(co)); me.vertices.foreach_set("co", co.ravel())
    me.loops.add(quads.size); me.loops.foreach_set("vertex_index", quads.ravel().astype(np.int32))
    me.polygons.add(len(quads)); me.polygons.foreach_set("loop_start", (np.arange(len(quads)) * 4).astype(np.int32)); me.polygons.foreach_set("loop_total", np.full(len(quads), 4, np.int32))
    me.polygons.foreach_set("use_smooth", np.ones(len(quads), bool)); me.update(calc_edges=True); me.validate()
    ab = me.attributes.new("beach", "FLOAT", "POINT"); ab.data.foreach_set("value", (BEACH(TH) * (1 - sstep(40, 80, D)) * sstep(-3, 0, D)).ravel().astype(np.float32))
    at = me.attributes.new("town", "FLOAT", "POINT"); at.data.foreach_set("value", (TOWN(TH, D) * sstep(0, 10, D) + HARB(TH) * (1 - sstep(8, 16, D)) * sstep(-1, 2, D)).ravel().astype(np.float32))
    fo = me.attributes.new("forest", "FLOAT", "POINT"); fo.data.foreach_set("value", forest(X, Y).ravel().astype(np.float32))
    me.materials.append(mat); ob = bpy.data.objects.new("terrain", me); C.objects.link(ob)
    bvh = BVHTree.FromPolygons([tuple(v) for v in co], [tuple(q) for q in quads])
    return ob, bvh

def ground(bvh, x, y):
    hit = bvh.ray_cast(V((x, y, 3000)), V((0, 0, -1)))
    return hit[0].z if hit[0] else 0.0

def polar(th, r): return V((r * math.cos(math.radians(th)), r * math.sin(math.radians(th)), 0))

def sea(C, mat):
    ths = np.linspace(0, 360, 721)[:-1]
    rs_ = np.concatenate([[0.0], np.geomspace(4, 280, 30), np.arange(290, 1000, 12.0), np.geomspace(1010, 40000, 30)])
    me = bpy.data.meshes.new("sea"); bm = bmesh.new()
    vs = [[bm.verts.new((r * math.cos(math.radians(t)), r * math.sin(math.radians(t)), 0.0)) for t in ths] for r in rs_[1:]]
    c0 = bm.verts.new((0, 0, 0))
    n = len(ths)
    for k in range(n): bm.faces.new([c0, vs[0][k], vs[0][(k + 1) % n]])
    for i in range(len(vs) - 1):
        for k in range(n): bm.faces.new([vs[i][k], vs[i + 1][k], vs[i + 1][(k + 1) % n], vs[i][(k + 1) % n]])
    bm.to_mesh(me); bm.free()
    co = np.zeros(len(me.vertices) * 3, np.float32); me.vertices.foreach_get("co", co); co = co.reshape(-1, 3)
    th = np.degrees(np.arctan2(co[:, 1], co[:, 0])); th = np.where(th < LAND[0], th + 360, th); r = np.hypot(co[:, 0], co[:, 1])
    inland = (th >= LAND[0]) & (th <= LAND[1])
    gap = rcoast(np.clip(th, LAND[0], LAND[1])) - r
    sh = np.where(inland, np.clip(1 - gap / 70.0, 0, 1) ** 1.5, 0.0) * (1 - 0.6 * HARB(th))
    a = me.attributes.new("shallow", "FLOAT", "POINT"); a.data.foreach_set("value", sh.astype(np.float32))
    me.materials.append(mat); ob = bpy.data.objects.new("sea", me); C.objects.link(ob); return ob

# ================================================================= instancing (geometry nodes: points -> collection instances)
PROTOS = bpy.data.collections.new("protos") if False else None
def scatter(name, coll, pos, pid, rot=None, scl=None, attrs=None, C=None):
    pos = np.asarray(pos, np.float32).reshape(-1, 3); n = len(pos)
    me = bpy.data.meshes.new(name); me.vertices.add(n); me.vertices.foreach_set("co", pos.ravel())
    a = me.attributes.new("pid", "INT", "POINT"); a.data.foreach_set("value", np.asarray(pid, np.int32))
    rot = np.zeros((n, 3), np.float32) if rot is None else np.asarray(rot, np.float32).reshape(-1, 3)
    scl = np.ones((n, 3), np.float32) if scl is None else np.asarray(scl, np.float32).reshape(-1, 3)
    a = me.attributes.new("rot", "FLOAT_VECTOR", "POINT"); a.data.foreach_set("vector", rot.ravel())
    a = me.attributes.new("scl", "FLOAT_VECTOR", "POINT"); a.data.foreach_set("vector", scl.ravel())
    for k, val in (attrs or {}).items():
        val = np.asarray(val, np.float32)
        if val.ndim == 2:
            v4 = np.ones((n, 4), np.float32); v4[:, :val.shape[1]] = val
            a = me.attributes.new(k, "FLOAT_COLOR", "POINT"); a.data.foreach_set("color", v4.ravel())
        else:
            a = me.attributes.new(k, "FLOAT", "POINT"); a.data.foreach_set("value", val)
    ob = bpy.data.objects.new(name, me); (C or bpy.context.scene.collection).objects.link(ob)
    ng = bpy.data.node_groups.new(name + "_gn", "GeometryNodeTree")
    ng.interface.new_socket("Geometry", in_out="INPUT", socket_type="NodeSocketGeometry"); ng.interface.new_socket("Geometry", in_out="OUTPUT", socket_type="NodeSocketGeometry")
    gi = ng.nodes.new("NodeGroupInput"); go = ng.nodes.new("NodeGroupOutput")
    ci = ng.nodes.new("GeometryNodeCollectionInfo"); ci.transform_space = "ORIGINAL"; ci.inputs["Collection"].default_value = coll
    ci.inputs["Separate Children"].default_value = True; ci.inputs["Reset Children"].default_value = True
    io = ng.nodes.new("GeometryNodeInstanceOnPoints"); io.inputs["Pick Instance"].default_value = True
    def na(t, nm):
        x = ng.nodes.new("GeometryNodeInputNamedAttribute"); x.data_type = t; x.inputs["Name"].default_value = nm; return x.outputs["Attribute"]
    ng.links.new(gi.outputs[0], io.inputs["Points"]); ng.links.new(ci.outputs[0], io.inputs["Instance"])
    ng.links.new(na("INT", "pid"), io.inputs["Instance Index"]); ng.links.new(na("FLOAT_VECTOR", "rot"), io.inputs["Rotation"]); ng.links.new(na("FLOAT_VECTOR", "scl"), io.inputs["Scale"])
    ng.links.new(io.outputs[0], go.inputs[0])
    md = ob.modifiers.new("inst", "NODES"); md.node_group = ng
    return ob

def proto_coll(name, meshes):
    c = bpy.data.collections.new(name); bpy.data.collections["protos"].children.link(c)
    for i, me in enumerate(meshes):
        ob = bpy.data.objects.new(f"{name}_{i:02d}", me); c.objects.link(ob)
    return c

# ================================================================= the town, harbour, landmarks, vegetation
def town(C, M, bvh, rs):
    TC = bk.collection("town")
    facs = [facade_mat(f"ba_facade{v}", BT.facade_png(v)) for v in range(3)]
    tints = ["#f4a0b0", "#e9b04a", "#f8d64a", "#de7a4e", "#46c8c0", "#f6f1e6", "#f6f1e6", "#8cc4f2", "#f79a74", "#f2c6d8", "#ffe08a", "#e86a5a", "#9ed27a"]
    Mh = dict(M); Mh["roof"] = roof_mat("ba_roof"); Mh["eave"] = P("ba_eave", "#efe8da", rough=0.8, noise=0.1, bump=0.0)
    Mh["plaster_w"] = P("ba_plw", "#f4f0e6", rough=0.85, noise=0.08, bump=0.0); haze(Mh["plaster_w"], 3500.0)
    Mh["terrace"] = P("ba_terr", "#c9a888", rough=0.9, noise=0.15, bump=0.0); haze(Mh["terrace"], 3500.0)
    Mh["tank"] = P("ba_tank", "#2a2c30", rough=0.4, noise=0.05, bump=0.0); haze(Mh["tank"], 3500.0)
    for k, c in (("awn_r", "#e0262a"), ("awn_g", "#18a050"), ("awn_y", "#ffcc1a"), ("awn_b", "#1d58d0")):
        Mh[k] = P("ba_" + k, c, rough=0.8, noise=0.1, bump=0.0); haze(Mh[k], 3500.0)
    protos = []; spec = []
    for W in (6.0, 8.0, 10.5):
        for fl in (2, 3, 4):
            for roof in ("hip", "flat"):
                for fv in range(3):
                    Mh["facade"] = facs[fv]
                    protos.append(BP.house_proto(f"house_{W}_{fl}_{roof}_{fv}", W, 9.0, fl, roof, Mh, TC, rs)); spec.append((W, fl, roof))
    pc = proto_coll("p_house", protos)
    pos, pid, rot, tint, uvo, rooft = [], [], [], [], [], []
    def put(th, d, W, fl, roof, face_th=None):
        k = [i for i, s_ in enumerate(spec) if s_ == (W, fl, roof)]; k = k[rs.randint(len(k))]
        yaw = math.radians((face_th if face_th is not None else th) - 90.0)
        front = polar(th, float(rcoast(th)) + d); org = front - Matrix.Rotation(yaw, 3, "Z") @ V((W / 2, 0, 0))
        z = min(ground(bvh, front.x, front.y), ground(bvh, (front + Matrix.Rotation(yaw, 3, "Z") @ V((0, 4, 0))).x, (front + Matrix.Rotation(yaw, 3, "Z") @ V((0, 4, 0))).y)) - 0.25
        pos.append((org.x, org.y, z)); pid.append(k); rot.append((0, 0, yaw)); tint.append(hexc(tints[rs.randint(len(tints))])[:3])
        uvo.append(rs.randint(4) * 0.25); rooft.append((1.0 - 0.25 * rs.rand(),) * 3)
    churchP = (71.0, 120.0)
    for d in np.arange(10.0, 270.0, 11.5):
        th = 47.0 + rs.uniform(0, 1.5)
        while th < 93:
            W = rs.choice([6.0, 8.0, 10.5]); fl = rs.choice([2, 3, 3, 4]) if d < 120 else rs.choice([2, 2, 3])
            dth = math.degrees((W + rs.uniform(0.0, 1.6)) / (float(rcoast(th)) + d))
            near_church = abs(th - churchP[0]) < 3.2 and -8 < d - churchP[1] < 34
            dens = 1.0 if 50 < th < 86 else 0.55
            if not near_church and rs.rand() < dens * (1.0 if d < 200 else 0.7):
                put(th, d + rs.uniform(-1.5, 1.5), W, fl, rs.choice(["hip", "hip", "flat"]), th + rs.uniform(-6, 6))
            th += dth
    # scattered villas on the hills elsewhere (with pools)
    for _ in range(70):
        th = rs.uniform(-20, 200); d = rs.uniform(40, 420)
        if 40 < th < 98 or abs(th - 116) < 9 or abs(th - 152) < 8: continue
        put(th, d, rs.choice([8.0, 10.5]), 2, rs.choice(["hip", "flat"]), th + rs.uniform(-20, 20))
    scatter("town_houses", pc, pos, pid, rot, None, {"tint": tint, "uvo": uvo, "rooft": rooft}, TC)
    return TC

def church(C, M, bvh, th, d):
    mb = MB("church"); st = P("ba_stone", "#e9c99a", rough=0.85, noise=0.18, nscale=0.6, bump=0.3, bscale=6); haze(st, 3500.0)
    dome = banded("ba_dome", ("#1a4fd0", "#f2c418"), 1.2, 0.25); dark = P("ba_dark", "#1c1a18", rough=0.8, noise=0.05); haze(dark, 3500.0)
    roofm = roof_mat("ba_roof_ch", False)
    mb.box(-7, 0, -6, 7, 28, 14, st);
    for (a, b) in (((-7.3, -0.3), (7.3, 28.3)),): mb.box(a[0], a[1], 13.6, b[0], b[1], 14.2, st)
    for sx in (-1, 1): mb.face([(sx * 7.5, -0.4, 14.2), (sx * 7.5, 28.4, 14.2), (0, 28.4, 18.5), (0, -0.4, 18.5)][::(1 if sx < 0 else -1)], roofm)
    mb.face([(-7.0, 0, 14.2), (7.0, 0, 14.2), (0, 0, 18.5)], st)
    mb.box(-2.0, -0.4, 0, 2.0, 0.05, 5.5, dark); mb.box(-2.6, -0.6, 0, 2.6, 0.0, 6.2, st)                                # portal
    mb.cyl((0, -0.05, 10.0), (0, -0.2, 10.0), 1.6, dark, 20); mb.cyl((0, -0.15, 10.0), (0, -0.3, 10.0), 1.9, st, 20)    # rose window
    TZ = 36.0                                                                                                              # bell tower
    mb.box(7.0, 0, -6, 13, 6, TZ, st)
    for z in (14.0, 25.0, TZ): mb.box(6.7, -0.3, z, 13.3, 6.3, z + 0.6, st)
    for (x0, x1, y0, y1) in ((8.3, 11.7, -0.05, 0.3), (8.3, 11.7, 5.7, 6.05)): mb.box(x0, y0, 28.5, x1, y1, 34.5, dark)
    for (x0, x1, y0, y1) in ((6.95, 7.3, 1.3, 4.7), (12.7, 13.05, 1.3, 4.7)): mb.box(x0, y0, 28.5, x1, y1, 34.5, dark)
    mb.box(9.6, 2.6, 29.0, 10.4, 3.4, 31.0, P("ba_bell", "#b8862a", rough=0.3, metal=1.0))
    mb.cyl((10, 3, TZ + 0.6), (10, 3, TZ + 4.0), 3.0, dome, 16, r1=1.0); mb.cyl((10, 3, TZ + 4.0), (10, 3, TZ + 6.0), 0.12, dark, 6)
    mb.box(9.0, 2.92, TZ + 5.1, 11.0, 3.08, TZ + 5.3, dark)
    for y in (4.0, 9.0, 14.0, 19.0, 24.0):                                                                                  # nave windows + buttresses
        for x in (-7.05, 7.05):
            if x > 0 and y < 7: continue
            mb.box(x - 0.1, y - 0.6, 6.0, x + 0.1, y + 0.6, 10.5, dark); mb.box(x - 0.6 * (1 if x < 0 else -1) * 0 - 0.5, y + 2.0, -3, x + 0.5, y + 2.8, 11.0, st)
    # crossing dome with blue / yellow glazed tiles and a lantern
    mb.cyl((0, 20, 14.2), (0, 20, 17.5), 5.0, st, 24); mb.sphere((0, 20, 17.5), 5.0, dome, 24, 12, sc=(1, 1, 0.9))
    mb.cyl((0, 20, 21.6), (0, 20, 23.6), 1.0, st, 12); mb.cyl((0, 20, 23.6), (0, 20, 25.0), 1.1, dome, 12, r1=0.1)
    clock = P("ba_clock", "#f6f2e6", rough=0.6); mb.cyl((10, -0.05, 21.0), (10, -0.25, 21.0), 1.3, clock, 20)
    M4 = Matrix.Translation(polar(th, float(rcoast(th)) + d)) @ Matrix.Rotation(math.radians(th - 90), 4, "Z")
    p = polar(th, float(rcoast(th)) + d); z = ground(bvh, p.x, p.y) - 0.3
    ob = mb.done(C); ob.matrix_world = Matrix.Translation(V((0, 0, z))) @ M4 @ Matrix.Translation(V((0, 0, 0)))
    return ob

def lighthouse(C, M, bvh, th, d):
    mb = MB("lighthouse"); bands = banded("ba_lh", ("#f6f4ee", "#d8141c"), 4.0, 0.4, offset=0.25)
    wh = P("ba_lhw", "#f6f4ee", rough=0.6, noise=0.06); haze(wh, 3500.0); blk = P("ba_lhb", "#1a1a1c", rough=0.4); haze(blk, 3500.0)
    glass = P("ba_lhglass", "#2a3a40", rough=0.03, spec=0.8, emis="#fff0c0", emis_s=0.6); haze(glass, 3500.0)
    mb.cyl((0, 0, -4), (0, 0, 16), 2.4, bands, 24, r1=1.8)
    mb.cyl((0, 0, 16), (0, 0, 16.4), 2.7, blk, 24)
    for k in range(24): a = 2 * math.pi * k / 24; mb.cyl((2.6 * math.cos(a), 2.6 * math.sin(a), 16.4), (2.6 * math.cos(a), 2.6 * math.sin(a), 17.4), 0.03, blk, 4)
    mb.tube([V((2.6 * math.cos(a), 2.6 * math.sin(a), 17.4)) for a in np.linspace(0, 2 * math.pi, 25)], 0.05, blk, 5)
    mb.cyl((0, 0, 16.4), (0, 0, 19.0), 1.4, glass, 16); mb.sphere((0, 0, 19.0), 1.5, P("ba_lhdome", "#c8141c", rough=0.3), 16, 8, sc=(1, 1, 0.6))
    mb.cyl((0, 0, 19.8), (0, 0, 21.0), 0.08, blk, 6)
    mb.box(3.5, -4, -4, 12, 3, 4.0, wh); roofm = roof_mat("ba_roof_lh", False)
    mb.face([(3.2, -4.3, 4.0), (12.3, -4.3, 4.0), (12.3, -0.5, 6.0), (3.2, -0.5, 6.0)], roofm); mb.face([(12.3, 3.3, 4.0), (3.2, 3.3, 4.0), (3.2, -0.5, 6.0), (12.3, -0.5, 6.0)], roofm)
    for x in (5.5, 8.5, 10.8): mb.box(x - 0.5, -4.05, 1.0, x + 0.5, -3.95, 2.5, P("ba_lhshut", "#1a7a3a", rough=0.5))
    p = polar(th, float(rcoast(th)) + d); z = ground(bvh, p.x, p.y)
    ob = mb.done(C); ob.matrix_world = Matrix.Translation(V((p.x, p.y, z))) @ Matrix.Rotation(math.radians(th - 90), 4, "Z"); return ob

def harbour(C, M, bvh, rs, rock_coll):
    HC = bk.collection("harbour")
    conc = P("ba_concrete", "#d8d2c4", rough=0.85, noise=0.15, nscale=0.5, bump=0.2, bscale=4); haze(conc, 3500.0)
    # breakwater: a swept trapezoid from the shore out into the bay, rip-rap rocks along both slopes
    path = [polar(82, float(rcoast(82)) + 5), polar(76.5, float(rcoast(76.5)) - 70), polar(69, float(rcoast(69)) - 120), polar(60, float(rcoast(60)) - 140), polar(53, float(rcoast(53)) - 135)]
    pts = []
    for a, b in zip(path[:-1], path[1:]):
        for t in np.linspace(0, 1, 10, endpoint=False): pts.append(a.lerp(b, t))
    pts.append(path[-1])
    prof = [(-9.0, -3.0), (-4.5, 2.2), (3.0, 2.2), (3.0, 4.2), (4.6, 4.2), (9.5, -3.0)]
    mb = MB("breakwater"); G = []
    for i, p in enumerate(pts):
        t = (pts[min(i + 1, len(pts) - 1)] - pts[max(i - 1, 0)]).normalized(); nrm = V((t.y, -t.x, 0))   # right side = seaward
        G.append([p + nrm * a + V((0, 0, b)) for (a, b) in prof])
    mb.grid(G, conc, [[(k, i * 0.5) for k in range(len(prof))] for i in range(len(pts))], smooth=False)
    end = pts[-1]; tl = (pts[-1] - pts[-2]).normalized()
    beacon = banded("ba_beacon", ("#18a048", "#f4f2ec"), 1.6, 0.4)
    mb.cyl(end + V((0, 0, 2.2)), end + V((0, 0, 9.5)), 1.1, beacon, 16, r1=0.8); mb.cyl(end + V((0, 0, 9.5)), end + V((0, 0, 10.6)), 0.5, M["lantern"], 10)
    mb.cyl(end + V((0, 0, 10.6)), end + V((0, 0, 11.0)), 0.7, P("ba_bk2", "#18a048", rough=0.4), 10)
    # second, short jetty from the east with a red beacon
    p0 = polar(47, float(rcoast(47)) + 3); p1 = polar(50.5, float(rcoast(50.5)) - 75)
    jp = [p0.lerp(p1, t) for t in np.linspace(0, 1, 12)]; G2 = []
    for i, p in enumerate(jp):
        t = (jp[min(i + 1, len(jp) - 1)] - jp[max(i - 1, 0)]).normalized(); nrm = V((t.y, -t.x, 0))
        G2.append([p + nrm * a + V((0, 0, b)) for (a, b) in [(-6, -3), (-3, 2.0), (3, 2.0), (6, -3)]])
    mb.grid(G2, conc, [[(k, i * 0.5) for k in range(4)] for i in range(len(jp))], smooth=False)
    rb = banded("ba_beacon_r", ("#d8141c", "#f4f2ec"), 1.6, 0.4)
    mb.cyl(p1 + V((0, 0, 2.0)), p1 + V((0, 0, 8.0)), 0.9, rb, 16, r1=0.7); mb.cyl(p1 + V((0, 0, 8.0)), p1 + V((0, 0, 9.0)), 0.45, M["lantern"], 10)
    # quay lamps along the breakwater top
    for i in range(3, len(pts) - 2, 4):
        p = pts[i]; mb.cyl(p + V((0, 0, 2.2)), p + V((0, 0, 6.0)), 0.08, M["black"], 6); mb.sphere(p + V((0, 0, 6.1)), 0.25, M["lantern"], 8, 5)
    mb.done(HC)
    # rip-rap
    rp, rid, rrot, rsc = [], [], [], []
    for i in range(len(pts) - 1):
        a, b = pts[i], pts[i + 1]; t = (b - a).normalized(); nrm = V((t.y, -t.x, 0))
        for k in range(10):
            q = a.lerp(b, rs.rand()); side = rs.choice([-1, 1]); off = rs.uniform(5.0, 9.5) if side > 0 else -rs.uniform(4.5, 9.0)
            zz = 2.2 - (abs(off) - 4.5) * 1.0 + rs.uniform(-0.5, 0.5)
            p = q + nrm * off; rp.append((p.x, p.y, zz)); rid.append(rs.randint(4)); rrot.append((rs.uniform(-0.4, 0.4), rs.uniform(-0.4, 0.4), rs.uniform(0, 6.3))); s_ = rs.uniform(0.8, 1.6); rsc.append((s_, s_, s_))
    scatter("riprap", rock_coll, rp, rid, rrot, rsc, None, HC)
    # moored boats: along the quay (stern-to) and both sides of a floating pontoon
    hb = [BP.harbour_boat_proto(f"hb_{k}", HM, rs, kind) for k, kind in enumerate(["llaut", "motor", "yacht", "llaut", "motor", "yacht"])]
    pc = proto_coll("p_hboat", hb)
    bp, bid, brot, btint = [], [], [], []
    cols = ["#f4f2ec", "#f4f2ec", "#f4f2ec", "#1a5ad8", "#d8202a", "#18a048", "#ffcc1a", "#0aa0b0", "#f4f2ec"]
    def boat(p, yaw):
        bp.append((p.x, p.y, 0.0)); bid.append(rs.randint(len(hb))); brot.append((0, 0, yaw)); btint.append(hexc(cols[rs.randint(len(cols))])[:3])
    th = 55.0
    while th < 80:
        r = float(rcoast(th)) - 6.5; p = polar(th, r); boat(p, math.radians(th + 90) + rs.uniform(-0.1, 0.1)); th += math.degrees(3.4 / r)
    # pontoon
    pa = polar(57, float(rcoast(57)) - 2); pb = polar(66, float(rcoast(66)) - 90); pd = (pb - pa); L = pd.length; t = pd.normalized(); nrm = V((t.y, -t.x, 0))
    pm = MB("pontoon"); wood = P("ba_pontoon", "#a8875a", rough=0.8, noise=0.2, nscale=1, bump=0.0); haze(wood, 3500.0)
    for k in range(int(L / 2)):
        q = pa + t * (k * 2.0); pm.box(0, 0, 0, 0, 0, 0, wood) if False else None
    corners = [pa + nrm * 1.2, pb + nrm * 1.2, pb - nrm * 1.2, pa - nrm * 1.2]
    pm.face([c + V((0, 0, 0.5)) for c in corners], wood)
    for k in range(0, int(L), 6):
        q = pa + t * k
        for sgn in (-1, 1): pm.cyl(q + nrm * (1.3 * sgn), q + nrm * (1.3 * sgn) + V((0, 0, 0.9)), 0.12, wood, 6)
    pm.done(HC)
    for k in range(3, int(L) - 2, 4):
        q = pa + t * k
        for sgn in (-1, 1): boat(q + nrm * (sgn * 5.0), math.atan2(nrm.y * sgn, nrm.x * sgn) - math.pi / 2)
    # along the inside of the breakwater
    for i in range(6, len(pts) - 6, 2):
        a = pts[i]; tt = (pts[i + 1] - pts[i - 1]).normalized(); nr = V((tt.y, -tt.x, 0))
        boat(a - nr * 10.0, math.atan2(-nr.y, -nr.x) - math.pi / 2)
    scatter("harbour_boats", pc, bp, bid, brot, None, {"tint": btint}, HC)
    return HC

def vegetation(C, M, bvh, rs):
    VC = bk.collection("vegetation")
    Mv = dict(M)
    Mv["pinebark"] = P("ba_pinebark", "#6a4a32", rough=0.9, noise=0.3, bump=0.3); haze(Mv["pinebark"], 3500.0)
    pinel = tinted("ba_pineleaf", 0.8, 0.7, 1.2, noise=1, bump=0.8, bscale=1.2)
    Mv["pineleaf"] = [pinel]; Mv["cypress"] = tinted("ba_cypress", 0.8, 0.7, 1.15, noise=1, bump=0.8, bscale=2.0)
    shr = tinted("ba_shrub", 0.85, 0.7, 1.2, noise=1, bump=0.6, bscale=2.5)
    Mv["palmbark"] = P("ba_palmbark", "#8a6a48", rough=0.9, noise=0.3, bump=0.4, bscale=10); haze(Mv["palmbark"], 3500.0)
    Mv["palmleaf"] = tinted("ba_palmleaf", 0.6, 0.8, 1.1)
    pines = [BP.pine_proto(f"pine{k}", Mv, rs, rs.uniform(11, 15), rs.uniform(5.5, 7.5)) for k in range(4)]
    cyps = [BP.cypress_proto(f"cyp{k}", Mv, rs, rs.uniform(9, 13)) for k in range(2)]
    shrubs = [BP.shrub_proto(f"shrub{k}", Mv, rs, rs.uniform(1.2, 2.0), shr) for k in range(3)]
    palms = [BP.palm_proto(f"palm{k}", Mv, rs, rs.uniform(7, 10)) for k in range(2)]
    pc = proto_coll("p_tree", pines + cyps + shrubs + palms)
    pos, pid, rot, scl, tint = [], [], [], [], []
    greens = [(0.045, 0.15, 0.03), (0.03, 0.10, 0.025), (0.07, 0.19, 0.035), (0.05, 0.17, 0.05), (0.09, 0.18, 0.03)]
    def add(th, d, kind, s=1.0):
        r = float(rcoast(th)) + d; p = polar(th, r); z = ground(bvh, p.x, p.y)
        if z < 0.8: return
        if kind == "pine": k = rs.randint(4)
        elif kind == "cyp": k = 4 + rs.randint(2)
        elif kind == "shrub": k = 6 + rs.randint(3)
        else: k = 9 + rs.randint(2)
        pos.append((p.x, p.y, z - 0.2)); pid.append(k); rot.append((0, 0, rs.uniform(0, 6.283))); ss = s * rs.uniform(0.8, 1.25); scl.append((ss, ss, ss * rs.uniform(0.9, 1.1)))
        g = greens[rs.randint(5)]; tint.append(g if kind != "palm" else (0.10, 0.30, 0.05))
    for _ in range(26000):
        th = rs.uniform(LAND[0] + 12, LAND[1] - 12); d = 12 + rs.exponential(420)
        if d > 1900: continue
        p0 = polar(th, float(rcoast(th)) + d); twn = float(TOWN(th, d)); bch = float(BEACH(th))
        if twn > 0.3 and rs.rand() < 0.8: continue
        if bch > 0.4 and d < 70: continue
        f = float(forest(p0.x, p0.y))
        if rs.rand() > 0.06 + 0.94 * f: continue
        add(th, d, "pine" if rs.rand() < 0.85 else "cyp", 1.0 + 0.3 * (d > 600))
    for _ in range(2500):                                                  # olive groves on the terraces: small grey-green rounds
        th = rs.uniform(LAND[0] + 12, LAND[1] - 12); d = rs.uniform(60, 600); p0 = polar(th, float(rcoast(th)) + d)
        if float(TOWN(th, d)) > 0.3 or float(forest(p0.x, p0.y)) > 0.3: continue
        if float(nsamp(9, p0.x, p0.y, 900.0)) < 0.55: continue
        n0 = len(pos); add(th, d, "shrub", rs.uniform(1.6, 2.2))
        if len(tint) > n0: tint[-1] = (0.10, 0.14, 0.05)
    for _ in range(5000):
        th = rs.uniform(LAND[0] + 10, LAND[1] - 10); d = rs.uniform(4, 260)
        if float(TOWN(th, d)) > 0.3 or (float(BEACH(th)) > 0.4 and d < 60): continue
        add(th, d, "shrub", rs.uniform(0.8, 1.6))
    for _ in range(90):                                                    # cypresses lining the town edges / church
        th = rs.choice([rs.uniform(42, 50), rs.uniform(88, 96), rs.uniform(66, 76)]); d = rs.uniform(60, 280)
        add(th, d, "cyp")
    for th in np.arange(52, 82, 1.6): add(th, 7.0, "palm")                 # palms on the promenade
    for th in np.arange(106, 127, 2.3): add(th, 58 + rs.uniform(-4, 4), "palm")
    scatter("trees", pc, pos, pid, rot, scl, {"tint": tint}, VC)
    return VC

def beach(C, M, bvh, rs):
    BC = bk.collection("beach")
    um = stripes_mat("ba_umbrella")
    pc = proto_coll("p_umb", [BP.umbrella_proto("umb", M, um)])
    pos, rot, tint = [], [], []
    cols = ["#e0262a", "#1d58d0", "#ffcc1a", "#18a050", "#ff6a10", "#e0127a", "#0aa8b8"]
    for row in range(4):
        for th in np.arange(109, 124, 0.62):
            d = 10 + row * 7.5 + rs.uniform(-1, 1); p = polar(th + rs.uniform(-0.15, 0.15), float(rcoast(th)) + d); z = ground(bvh, p.x, p.y)
            if z < 0.15: continue
            pos.append((p.x, p.y, z - 0.1)); rot.append((rs.uniform(-0.08, 0.08), rs.uniform(-0.08, 0.08), rs.uniform(0, 6.3))); tint.append(hexc(cols[rs.randint(len(cols))])[:3])
    scatter("umbrellas", pc, pos, np.zeros(len(pos), int), rot, None, {"tint": tint}, BC)
    # beach kiosk + lifeguard tower
    mb = MB("kiosk"); kc = P("ba_kiosk", "#1aa8d8", rough=0.5); haze(kc, 3500.0)
    th = 116.0; p = polar(th, float(rcoast(th)) + 52); z = ground(bvh, p.x, p.y)
    mb.box(-4, -3, -1, 4, 3, 3.2, kc); mb.box(-5, -4.5, 3.2, 5, 4, 3.5, P("ba_kroof", "#f6f2e6", rough=0.6))
    ob = mb.done(BC); ob.matrix_world = Matrix.Translation(V((p.x, p.y, z))) @ Matrix.Rotation(math.radians(th - 90), 4, "Z")
    mb = MB("lifeguard"); red = P("ba_lgred", "#e0201c", rough=0.5); haze(red, 3500.0)
    for (x, y) in ((-0.8, -0.8), (0.8, -0.8), (0.8, 0.8), (-0.8, 0.8)): mb.cyl((x, y, 0), (x * 0.6, y * 0.6, 3.0), 0.08, M["white"], 6)
    mb.box(-0.9, -0.9, 3.0, 0.9, 0.9, 4.2, red); mb.box(-1.1, -1.1, 4.2, 1.1, 1.1, 4.4, M["white"])
    p = polar(112, float(rcoast(112)) + 14); z = ground(bvh, p.x, p.y); ob = mb.done(BC); ob.location = (p.x, p.y, z)
    return BC

def rocks_along_shore(C, M, bvh, rs, rock_coll):
    pos, pid, rot, scl = [], [], [], []
    for th in np.arange(LAND[0] + 15, LAND[1] - 15, 0.35):
        if float(BEACH(th)) > 0.3 or float(HARB(th)) > 0.3: continue
        for k in range(2):
            d = rs.uniform(-6, 3); p = polar(th + rs.uniform(-0.2, 0.2), float(rcoast(th)) + d)
            pos.append((p.x, p.y, rs.uniform(-0.8, 0.3))); pid.append(rs.randint(4)); rot.append((rs.uniform(-0.5, 0.5), rs.uniform(-0.5, 0.5), rs.uniform(0, 6.3)))
            s_ = rs.uniform(1.0, 3.2); scl.append((s_, s_, s_ * rs.uniform(0.7, 1.2)))
    scatter("shore_rocks", rock_coll, pos, pid, rot, scl, None, bk.collection("coast"))

def island(C):
    mt = terrain_mat("ba_island")
    xs = np.linspace(-900, 900, 120); ys = np.linspace(-420, 420, 60); X, Y = np.meshgrid(xs, ys)
    e = (X / 900) ** 2 + (Y / 420) ** 2; n = nsamp(7, X, Y, 1500.0)
    Z = 170 * np.clip(1 - e, 0, 1) ** 0.8 * (0.6 + 0.8 * n) - 8
    Z = Z - 40 * np.exp(-((X - 250) / 160) ** 2) * (1 - e)
    nx, ny = len(xs), len(ys); co = np.stack([X - 600, Y - 2900, Z], -1).reshape(-1, 3).astype(np.float32)
    me = bpy.data.meshes.new("island"); bm = bmesh.new(); vs = [bm.verts.new(tuple(c)) for c in co]
    for j in range(ny - 1):
        for i in range(nx - 1): bm.faces.new([vs[j * nx + i], vs[j * nx + i + 1], vs[(j + 1) * nx + i + 1], vs[(j + 1) * nx + i]])
    bm.to_mesh(me); bm.free()
    for p in me.polygons: p.use_smooth = True
    me.materials.append(mt); ob = bpy.data.objects.new("island", me); C.objects.link(ob)
    # a white chapel / lighthouse dot on the island
    mb = MB("island_lh"); w = P("ba_isw", "#f6f4ee", rough=0.6); haze(w, 3500.0)
    mb.cyl((-450, -2880, 60), (-450, -2880, 82), 3.0, w, 10); ob2 = mb.done(C)
    return ob

def far_sailboats(C, M, rs):
    FC = bk.collection("far_boats")
    for k, (x, y, yaw, sc_) in enumerate([(-320, -700, 0.6, 1.0), (260, -1150, -1.2, 1.1), (-950, -1700, 2.0, 1.0), (680, -620, 0.3, 0.9), (1300, -2100, 1.0, 1.0), (-1500, -900, -0.5, 1.0), (120, -2500, 2.4, 1.0)]):
        mb = MB(f"farboat{k}"); hull = P(f"ba_fh{k}", ["#f4f2ec", "#1a3ad0", "#d81e1e", "#f4f2ec"][k % 4], rough=0.3); haze(hull, 6000.0)
        sail = P(f"ba_fs{k}", ["#f8f6f0", "#f8f6f0", "#ffcc1a", "#ff5a8a"][k % 4], rough=0.6); haze(sail, 6000.0)
        mb.rbox((0, 0, 0.4), (2.4, 9, 1.2), hull, 0.4)
        mb.face([(0, 1.0, 1.2), (0, -3.5, 1.4), (0, 1.0, 13.0)], sail); mb.face([(0, 1.4, 11.5), (0, 4.4, 1.2), (0, 1.2, 1.2)], sail)
        mb.cyl((0, 1.0, 1.0), (0, 1.0, 13.5), 0.08, M["alu"], 5)
        ob = mb.done(FC); ob.location = (x, y, 0); ob.rotation_euler = (0, math.radians(rs.uniform(-12, 12)), yaw); ob.scale = (sc_,) * 3
    return FC

# ================================================================= rigs
def empty(name, parent=None, loc=(0, 0, 0), rot=(0, 0, 0), size=0.5, C=None, disp="ARROWS"):
    ob = bpy.data.objects.new(name, None); ob.empty_display_type = disp; ob.empty_display_size = size
    (C or bpy.context.scene.collection).objects.link(ob); ob.parent = parent; ob.location = loc; ob.rotation_mode = "XYZ"; ob.rotation_euler = rot
    return ob

def stretch(ob, target, length):
    c = ob.constraints.new("STRETCH_TO"); c.target = target; c.rest_length = length; c.volume = "NO_VOLUME"; c.keep_axis = "SWING_Y"
    return c

def flat_carrier(name, root, C):
    f = empty(name, root, C=C, size=0.3, disp="PLAIN_AXES")
    c = f.constraints.new("LIMIT_ROTATION"); c.owner_space = "WORLD"; c.use_limit_x = True; c.use_limit_y = True
    c.min_x = c.max_x = 0.0; c.min_y = c.max_y = 0.0
    try: c.use_legacy_behavior = False
    except Exception: pass
    return f

def wake_mesh(name, mat, C, parent, L_bow=8.0, beam=1.9, trail=8.0, spread=4.5, bow_side=None):
    """foam on the water in the bow frame (origin at the bow, -Y aft): stern trail + diverging bow waves.
    vertex attributes: 'fade' (0..1) and 'wuv' (world-ish metres for the foam texture)"""
    bm = bmesh.new(); fa = bm.verts.layers.float.new("fade"); wl = bm.verts.layers.float_vector.new("wuv"); z = 0.012
    def strip(rows, fades):
        vv = []
        for row, frow in zip(rows, fades):
            r_ = []
            for p, f in zip(row, frow):
                v = bm.verts.new(p); v[fa] = f; v[wl] = V((p.x, p.y, 0)); r_.append(v)
            vv.append(r_)
        for i in range(len(vv) - 1):
            for j in range(len(vv[0]) - 1): bm.faces.new([vv[i][j], vv[i][j + 1], vv[i + 1][j + 1], vv[i + 1][j]])
    # stern trail: from the transom (y = -L_bow) aft
    rows, fades = [], []
    for i in range(13):
        t = i / 12; y = -L_bow - trail * t; w = beam * 0.5 + (spread * 0.55 - beam * 0.5) * t ** 0.8
        rows.append([V((w * (k / 4 - 1), y, z)) for k in range(9)])
        fades.append([(1 - t) ** 1.2 * (1 - abs(k / 4 - 1) ** 2) * min(1, 0.4 + 2 * t) for k in range(9)])
    strip(rows, fades)
    # bow waves: one per side, from the stem along the hull then spreading out (Kelvin wedge)
    for sx in (-1, 1):
        rows, fades = [], []
        for i in range(15):
            t = i / 14; y = -(L_bow + trail * 0.9) * t
            hw = bow_side(t) if bow_side else beam * 0.5 * min(1, t * 3)
            xin = hw + 0.02 + max(0, t - 0.45) * (spread - beam * 0.5) * 1.1; wdt = 0.25 + 1.6 * t
            rows.append([V((sx * (xin + wdt * k / 4), y, z + 0.002)) for k in range(5)])
            hug = 1 - sstep(0.35, 0.6, t)                                       # against the hull: no inner fade
            fades.append([(1 - t) ** 0.9 * (1 - (k / 4)) ** 1.2 * min(1, 0.3 + 4 * t) * (hug + (1 - hug) * min(1, k / 4 * 3.0)) for k in range(5)])
        strip(rows, fades)
    me = bpy.data.meshes.new(name); bm.to_mesh(me); bm.free(); me.materials.append(mat)
    ob = bpy.data.objects.new(name, me); C.objects.link(ob); ob.parent = parent; return ob

def foam_ring(name, H, mat, C, parent, n=40, w=0.35):
    bm = bmesh.new(); fa = bm.verts.layers.float.new("fade"); wl = bm.verts.layers.float_vector.new("wuv")
    ys = [H.y0 + (H.y1 - H.y0) * i / n for i in range(n + 1)]
    for sx in (-1, 1):
        inner = []; outer = []
        for y in ys:
            hw = H.half_width_at(y, 0.02)
            bowk = max(0.0, (y - (H.y1 - 2.0)) / 2.0)
            for lst, off, f in ((inner, 0.0, 1.0), (outer, w * (1 + 1.5 * bowk), 0.0)):
                p = V((sx * (hw + off - 0.03), y, 0.014)); v = bm.verts.new(p); v[fa] = f * (0.6 + 0.4 * bowk); v[wl] = p; lst.append(v)
        for i in range(n):
            q = [inner[i], inner[i + 1], outer[i + 1], outer[i]]; bm.faces.new(q if sx > 0 else q[::-1])
    me = bpy.data.meshes.new(name); bm.to_mesh(me); bm.free(); me.materials.append(mat)
    ob = bpy.data.objects.new(name, me); C.objects.link(ob); ob.parent = parent; return ob

def keelboat(pfx, M, scheme, num, loc, C):
    RC = bk.collection(pfx)
    root = empty(pfx, None, loc, (0, 0, 0), 1.0, RC, "ARROWS")
    Mb = dict(M)
    Mb["hull"] = hull_mat(f"ba_hull_{pfx}", "#ffc800" if scheme == "Y" else "#0b46d8", "#ff5a00" if scheme == "Y" else "#00d0c8", BT.bownum_png(num))
    BP.keelboat_static(pfx + "_hull", Mb, RC, root)
    mt, mh = BT.sail_png("main", scheme, dict(W=BP.MAIN_W, H=BP.MAIN_H, chord=BP.main_chord, headY=0.4, clew=(3.55, 0.05)))
    jt, jh = BT.sail_png("jib", scheme, dict(W=BP.JIB_W, H=BP.JIB_H, chord=BP.jib_chord, headY=0.0, clew=BP.JIB_CLEW))
    smain = sail_mat(f"ba_main_{pfx}", mt, mh, BT.digit_png(num), (0.15, 0.50, 0.18, 0.33, 0.30, 0.16))
    sjib = sail_mat(f"ba_jib_{pfx}", jt, jh)
    boom = empty(pfx + "_boom", root, (0, 0.9, 2.7), (0, 0, 0), 0.6, RC)
    BP.boom_mesh(pfx + "_boomspar", Mb, RC, boom)
    for v, side in (("S", 1), ("P", -1), ("F", 0)):
        mb = MB(f"{pfx}_main_{v}"); BP.build_main(mb, smain, side); ob = mb.done(RC, boom)
        ob.hide_render = ob.hide_viewport = (v != "S")
    tilt = math.atan2(2.95, 9.15)
    stay = empty(pfx + "_jibstay", root, (0, 3.85, 0.85), (tilt, 0, 0), 0.4, RC, "PLAIN_AXES")
    jib = empty(pfx + "_jib", stay, (0, 0, 0), (0, 0, 0), 0.6, RC)
    for v, side in (("S", 1), ("P", -1), ("F", 0)):
        mb = MB(f"{pfx}_jib_{v}"); BP.build_jib(mb, sjib, side); ob = mb.done(RC, jib)
        ob.hide_render = ob.hide_viewport = (v != "S")
    # running rigging that follows the pivots: mainsheet (boom block -> traveller car), jib sheets (clew -> both leads)
    trav = empty(pfx + "_trav", root, (0, -2.3, 0.47), size=0.1, C=RC, disp="PLAIN_AXES")
    blk = V((0, -3.15, -0.22)); wb = V((0, 0.9, 2.7)) + blk; L = (wb - V((0, -2.3, 0.47))).length
    ms = BP.rope_obj(pfx + "_mainsheet", L, 0.008, Mb["rope_w"], RC, boom, blk); stretch(ms, trav, L)
    ms2 = BP.rope_obj(pfx + "_mainsheet2", L, 0.008, Mb["rope_r"], RC, boom, blk + V((0.03, 0, 0))); stretch(ms2, trav, L)
    clew = V((0, -BP.JIB_CLEW[0], BP.JIB_CLEW[1]))
    for sx, nm in ((1, "S"), (-1, "P")):
        lead = empty(f"{pfx}_lead_{nm}", root, (sx * 0.61, 0.15, BP.ROOF_Z + 0.1), size=0.1, C=RC, disp="PLAIN_AXES")
        cw = V((0, 3.85, 0.85)) + Matrix.Rotation(tilt, 3, "X") @ clew; L = (cw - V(lead.location)).length
        sh = BP.rope_obj(f"{pfx}_jibsheet_{nm}", L, 0.007, Mb["rope_y"] if scheme == "Y" else Mb["rope_b"], RC, jib, clew); stretch(sh, lead, L)
        # fixed tail: lead block -> cockpit winch
        tb = MB(f"{pfx}_sheettail_{nm}"); tb.tube([V((sx * 0.61, 0.15, BP.ROOF_Z + 0.1)), V((sx * 0.75, -0.6, BP.ROOF_Z + 0.02)), V((sx * 1.0, -1.45, BP.deck_z(-1.45, 1.0) + 0.12))], 0.007, Mb["rope_y"] if scheme == "Y" else Mb["rope_b"], 5)
        tb.done(RC, root)
    flat = flat_carrier(pfx + "_flat", root, RC)
    fm = foam_mat(f"ba_wake_{pfx}")
    side = lambda t: BP.KB.half_width_at(4.0 - 8.0 * min(1, t * 1.2), 0.02) if t < 0.45 else BP.KB.half_width_at(-0.0, 0.02)
    wk = wake_mesh(pfx + "_wake", fm, RC, flat, 8.0, 2.0, 8.0, 4.8, side); wk.location = (0, 4.0, 0)
    foam_ring(pfx + "_foam", BP.KB, fm, RC, flat)
    return root

def rib_rig(M, loc, C):
    RC = bk.collection("rib_c")
    root = empty("rib", None, loc, (0, 0, 0), 1.0, RC)
    BP.rib("rib_hull", M, RC, root)
    flat = flat_carrier("rib_flat", root, RC); fm = foam_mat("ba_wake_rib")
    wk = wake_mesh("rib_wake", fm, RC, flat, 5.5, 2.1, 7.0, 4.0); wk.location = (0, 2.75, 0)
    H = BP.Hull(B=[(-2.6, 1.0), (0.6, 1.07), (2.0, 0.8), (2.75, 0.2)], ZD=[(-2.6, 0.5), (2.75, 0.6)], ZK=[(-2.6, -0.2), (0, -0.3), (2.75, 0.4)], NN=[(-2.6, 1.6), (2.75, 1.2)], y0=-2.7, y1=2.75)
    foam_ring("rib_foam", H, fm, RC, flat, 30, 0.3)
    return root

# ================================================================= build
def build():
    sc = bk.reset(); bk.setup_render(sc, samples=6)
    protos = bpy.data.collections.new("protos")          # instance prototypes (not linked to the scene)
    rs = np.random.RandomState(7); random.seed(7)
    M = mats(); global HM
    light(sc)
    CC = bk.collection("coast"); SEA = bk.collection("sea_c")
    sea(SEA, sea_mat("ba_sea"))
    ter, bvh = terrain(CC, terrain_mat("ba_terrain")); print("terrain", round(time.time() - T0, 1))
    rockm = P("ba_rock", "#c9a77a", rough=0.85, noise=0.3, nscale=1.5, bump=0.6, bscale=3, base2="#8a6a4a"); haze(rockm, 3500.0)
    Mr = dict(M); Mr["rock"] = rockm; rock_coll = proto_coll("p_rock", [BP.rock_proto(f"rock{k}", Mr, rs, 1.0) for k in range(4)])
    HM = dict(M); HM["hb_hull"] = tinted("ba_hbhull", 0.25); HM["hb_top"] = tinted("ba_hbtop", 0.5)
    for k in ("white", "wood", "deck", "window", "alu", "wire"): HM[k] = M[k]
    town(CC, M, bvh, rs); print("town", round(time.time() - T0, 1))
    church(CC, M, bvh, 71.0, 120.0); lighthouse(CC, M, bvh, 152.0, 22.0)
    harbour(CC, M, bvh, rs, rock_coll); print("harbour", round(time.time() - T0, 1))
    vegetation(CC, M, bvh, rs); print("veg", round(time.time() - T0, 1))
    beach(CC, M, bvh, rs); rocks_along_shore(CC, M, bvh, rs, rock_coll)
    island(CC); far_sailboats(CC, M, rs)
    # ---- race course: committee yacht, marks, finish boat
    RCC = bk.collection("course")
    cm = BP.committee_boat("committee", M, RCC, None); cm.location = (32, 0, 0)
    BP.inflatable_buoy("markPin", M, RCC, M["buoy_or"], 1.6, 0.6, (-32, 0, 0))
    fb = BP.finish_boat("finishBoat", M, RCC, None); fb.location = (14, 58, 0)
    for o in RCC.objects:
        if o.name.startswith("finishBoat_flag"): o.parent = fb
    BP.inflatable_buoy("markFin", M, RCC, M["buoy_ye"], 1.6, 0.6, (-14, 58, 0))
    fmk = foam_mat("ba_foam_static", base_a=0.2)
    for nm, (x, y), r in (("committee", (32, 0), None), ("markPin", (-32, 0), 0.6), ("markFin", (-14, 58), 0.6), ("finishBoat", (14, 58), None)):
        if r:
            bm = bmesh.new(); fa = bm.verts.layers.float.new("fade"); wl = bm.verts.layers.float_vector.new("wuv"); ring = []
            for k in range(33):
                a = 2 * math.pi * k / 32
                for rr, f in ((r - 0.02, 1.0), (r + 0.45, 0.0)):
                    p = V((rr * math.cos(a), rr * math.sin(a), 0.013)); v = bm.verts.new(p); v[fa] = f * 0.8; v[wl] = p; ring.append(v)
            for k in range(32): bm.faces.new([ring[2 * k], ring[2 * k + 2], ring[2 * k + 3], ring[2 * k + 1]])
            me = bpy.data.meshes.new(nm + "_foam"); bm.to_mesh(me); bm.free(); me.materials.append(fmk)
            o = bpy.data.objects.new(nm + "_foam", me); RCC.objects.link(o); o.parent = bpy.data.objects[nm]
    # ---- spectator boats around the course (|x| 75..110 or y < -70)
    SC = bk.collection("spectators")
    sp = [(BP.fishing_boat("spec_fishing", M, SC), (-92, 38, 0.5)),
          (BP.sailboat_small("spec_yacht", M, SC, M["whitehull"], M["canvas"]), (96, 72, -0.35)),
          (BP.pedalo("spec_pedalo", M, SC), (-80, -22, 1.2)),
          (BP.dinghy("spec_dinghy", M, SC, P("ba_dinghy_r", "#e8e4da", rough=0.3, coat=0.3)), (86, -32, 2.6)),
          (BP.speedboat("spec_speed", M, SC, M["whitehull"], M["red"]), (102, 18, -1.9)),
          (BP.dinghy("spec_dinghy2", M, SC, P("ba_dinghy_g", "#18a058", rough=0.3, coat=0.3), 3.2), (-24, -86, 3.4)),
          (BP.speedboat("spec_speed2", M, SC, P("ba_sp2", "#0a8fd8", rough=0.15, coat=0.5), M["white"]), (34, -96, 0.25)),
          (BP.sailboat_small("spec_yacht2", M, SC, P("ba_navyhull", "#0f2a6a", rough=0.12, coat=0.5), P("ba_cover_r", "#c81e1e", rough=0.8), 10.0, 3.2, 13.0), (-104, 104, 0.15)),
          (BP.fishing_boat("spec_fishing2", M, SC), (72, -112, 2.2))]
    for ob, (x, y, yaw) in sp: ob.location = (x, y, 0); ob.rotation_euler = (0, 0, yaw)
    bpy.data.objects["spec_fishing2"].data.materials[0] = P("ba_redhull2", "#1a5ad8", rough=0.3, coat=0.3) if False else bpy.data.objects["spec_fishing2"].data.materials[0]
    fl = MB("floats"); flagr = P("ba_flr", "#ff2a1a", rough=0.7); flagk = P("ba_flk", "#141414", rough=0.7)
    for (x, y, c, f) in ((-76, -62, M["float_o"], flagr), (-79, -57, M["buoy_ye"], None), (80, 104, M["float_o"], flagk), (87, 96, M["red"], None), (-62, -78, M["buoy_ye"], flagr), (70, -80, M["float_o"], None), (-108, 60, M["fender"], flagk), (108, -50, M["buoy_ye"], None)):
        BP.float_buoy(fl, M, V((x, y, 0)), c, f)
    fl.done(SC)
    # ---- the two racing keelboats and the umpire RIB
    keelboat("boatY", M, "Y", "7", (-10, -30, 0), None)
    keelboat("boatB", M, "B", "3", (10, -30, 0), None)
    rib_rig(M, (0, -45, 0), None)
    # spectator wakes: small static foam rings for realism
    sc.frame_set(1)
    os.makedirs("/home/user/regata/sets", exist_ok=True)
    bpy.ops.wm.save_as_mainfile(filepath="/home/user/regata/sets/bahia.blend", compress=True)
    print("SAVED sets/bahia.blend", round(time.time() - T0, 1), "s")

HM = None
if __name__ == "__main__":
    build()
