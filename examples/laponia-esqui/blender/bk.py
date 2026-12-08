# Blender helpers for the cochinillo reel: procedural PBR materials, mesh builders, cards, render setup.
import bpy, bmesh, math, os, random
import numpy as np
from mathutils import Vector, Matrix, Euler

TEX = "/home/user/laponia/tex"
os.makedirs(TEX, exist_ok=True)

def reset():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    sc = bpy.context.scene
    return sc

# ---------------------------------------------------------------- materials
def _nodes(name):
    m = bpy.data.materials.new(name); m.use_nodes = True
    nt = m.node_tree; nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial"); out.location = (600, 0)
    return m, nt, out

def _link(nt, a, b): nt.links.new(a, b)

def hexc(h, a=1.0):
    h = h.lstrip("#"); r, g, b = (int(h[i:i + 2], 16) / 255 for i in (0, 2, 4))
    f = lambda c: c / 12.92 if c <= 0.04045 else ((c + 0.055) / 1.055) ** 2.4
    return (f(r), f(g), f(b), a)

def pbr(name, base, rough=0.5, metal=0.0, noise=0.15, nscale=6.0, bump=0.15, bscale=40.0, spec=0.5, coat=0.0, base2=None, detail=8.0, emis=None, emis_s=0.0):
    """principled with procedural colour variation (two-colour noise mix) + micro bump + roughness variation"""
    m, nt, out = _nodes(name)
    bs = nt.nodes.new("ShaderNodeBsdfPrincipled"); bs.location = (300, 0)
    tc = nt.nodes.new("ShaderNodeTexCoord"); tc.location = (-900, 0)
    n1 = nt.nodes.new("ShaderNodeTexNoise"); n1.location = (-600, 200); n1.inputs["Scale"].default_value = nscale; n1.inputs["Detail"].default_value = min(detail, 3); n1.inputs["Roughness"].default_value = 0.6
    _link(nt, tc.outputs["Object"], n1.inputs["Vector"])
    mix = nt.nodes.new("ShaderNodeMix"); mix.data_type = "RGBA"; mix.location = (0, 200)
    c1 = hexc(base) if isinstance(base, str) else base
    c2 = hexc(base2) if isinstance(base2, str) else (base2 or tuple(x * (1 - noise) for x in c1[:3]) + (1,))
    mix.inputs[6].default_value = c1; mix.inputs[7].default_value = c2
    ramp = nt.nodes.new("ShaderNodeMapRange"); ramp.location = (-300, 200); ramp.inputs["From Min"].default_value = 0.35; ramp.inputs["From Max"].default_value = 0.65
    _link(nt, n1.outputs["Fac"], ramp.inputs["Value"]); _link(nt, ramp.outputs["Result"], mix.inputs["Factor"])
    _link(nt, mix.outputs[2], bs.inputs["Base Color"])
    # roughness variation
    rr = nt.nodes.new("ShaderNodeMapRange"); rr.location = (-300, -50)
    rr.inputs["To Min"].default_value = max(0.02, rough - 0.12); rr.inputs["To Max"].default_value = min(1, rough + 0.12)
    _link(nt, n1.outputs["Fac"], rr.inputs["Value"]); _link(nt, rr.outputs["Result"], bs.inputs["Roughness"])
    bs.inputs["Metallic"].default_value = metal
    bs.inputs["Specular IOR Level"].default_value = spec
    if coat: bs.inputs["Coat Weight"].default_value = coat
    if bump > 0:
        n2 = nt.nodes.new("ShaderNodeTexNoise"); n2.location = (-600, -300); n2.inputs["Scale"].default_value = bscale; n2.inputs["Detail"].default_value = 3
        _link(nt, tc.outputs["Object"], n2.inputs["Vector"])
        bp = nt.nodes.new("ShaderNodeBump"); bp.location = (0, -300); bp.inputs["Strength"].default_value = bump; bp.inputs["Distance"].default_value = 0.02
        _link(nt, n2.outputs["Fac"], bp.inputs["Height"]); _link(nt, bp.outputs["Normal"], bs.inputs["Normal"])
    if emis:
        bs.inputs["Emission Color"].default_value = hexc(emis) if isinstance(emis, str) else emis; bs.inputs["Emission Strength"].default_value = emis_s
    _link(nt, bs.outputs["BSDF"], out.inputs["Surface"])
    return m

def imgmat(name, path, rough=0.6, metal=0.0, alpha=False, bump=0.0, scale=(1, 1), emis_s=0.0, nonColor=False, spec=0.5, closest=False):
    """principled from an image (object-space UV), optional alpha cut-out and bump from luminance"""
    m, nt, out = _nodes(name)
    bs = nt.nodes.new("ShaderNodeBsdfPrincipled"); bs.location = (300, 0)
    tx = nt.nodes.new("ShaderNodeTexImage"); tx.location = (-300, 0); tx.image = bpy.data.images.load(path, check_existing=True)
    if closest: tx.interpolation = "Closest"
    uv = nt.nodes.new("ShaderNodeUVMap"); uv.location = (-700, 0)
    mp = nt.nodes.new("ShaderNodeMapping"); mp.location = (-500, 0); mp.inputs["Scale"].default_value = (scale[0], scale[1], 1)
    _link(nt, uv.outputs["UV"], mp.inputs["Vector"]); _link(nt, mp.outputs["Vector"], tx.inputs["Vector"])
    _link(nt, tx.outputs["Color"], bs.inputs["Base Color"])
    bs.inputs["Roughness"].default_value = rough; bs.inputs["Metallic"].default_value = metal; bs.inputs["Specular IOR Level"].default_value = spec
    if alpha: _link(nt, tx.outputs["Alpha"], bs.inputs["Alpha"])
    if bump:
        bp = nt.nodes.new("ShaderNodeBump"); bp.location = (0, -300); bp.inputs["Strength"].default_value = bump; bp.inputs["Distance"].default_value = 0.01
        _link(nt, tx.outputs["Color"], bp.inputs["Height"]); _link(nt, bp.outputs["Normal"], bs.inputs["Normal"])
    if emis_s:
        _link(nt, tx.outputs["Color"], bs.inputs["Emission Color"]); bs.inputs["Emission Strength"].default_value = emis_s
    _link(nt, bs.outputs["BSDF"], out.inputs["Surface"])
    return m

def emit(name, col, s=5.0):
    m, nt, out = _nodes(name)
    e = nt.nodes.new("ShaderNodeEmission"); e.inputs["Color"].default_value = hexc(col) if isinstance(col, str) else col; e.inputs["Strength"].default_value = s
    _link(nt, e.outputs[0], out.inputs["Surface"]); return m

def beam_mat(name, col="#fff4e0", s=0.25):
    """fake volumetric light shaft: transparent + emission, fading along the cone (generated Z) and to the edges (facing)"""
    m, nt, out = _nodes(name)
    tr = nt.nodes.new("ShaderNodeBsdfTransparent")
    em = nt.nodes.new("ShaderNodeEmission"); em.inputs["Color"].default_value = hexc(col)
    tc = nt.nodes.new("ShaderNodeTexCoord"); sep = nt.nodes.new("ShaderNodeSeparateXYZ"); _link(nt, tc.outputs["Generated"], sep.inputs[0])
    lw = nt.nodes.new("ShaderNodeLayerWeight"); lw.inputs["Blend"].default_value = 0.5
    inv = nt.nodes.new("ShaderNodeMath"); inv.operation = "SUBTRACT"; inv.inputs[0].default_value = 1.0; _link(nt, lw.outputs["Facing"], inv.inputs[1])
    pw = nt.nodes.new("ShaderNodeMath"); pw.operation = "POWER"; pw.inputs[1].default_value = 2.0; _link(nt, inv.outputs[0], pw.inputs[0])
    m1 = nt.nodes.new("ShaderNodeMath"); m1.operation = "MULTIPLY"; _link(nt, pw.outputs[0], m1.inputs[0]); _link(nt, sep.outputs["Z"], m1.inputs[1])
    m2 = nt.nodes.new("ShaderNodeMath"); m2.operation = "MULTIPLY"; m2.inputs[1].default_value = s; _link(nt, m1.outputs[0], m2.inputs[0])
    _link(nt, m2.outputs[0], em.inputs["Strength"])
    ad = nt.nodes.new("ShaderNodeAddShader"); _link(nt, tr.outputs[0], ad.inputs[0]); _link(nt, em.outputs[0], ad.inputs[1])
    _link(nt, ad.outputs[0], out.inputs["Surface"])
    m.use_backface_culling = False
    return m

# ---------------------------------------------------------------- textures (numpy -> png)
def save_png(arr, name):
    path = f"{TEX}/{name}.png"
    if os.path.exists(path): return path
    from PIL import Image
    a = np.clip(arr * 255, 0, 255).astype(np.uint8)
    Image.fromarray(a).save(path); return path

def fbm(h, w, oct=6, seed=0, base=4):
    rng = np.random.default_rng(seed); out = np.zeros((h, w)); amp = 1.0; tot = 0
    from PIL import Image
    for o in range(oct):
        n = base * 2 ** o; g = rng.random((n + 1, n + 1))
        im = np.array(Image.fromarray((g * 255).astype(np.uint8)).resize((w, h), Image.BICUBIC)) / 255.0
        out += im * amp; tot += amp; amp *= 0.55
    return out / tot

# ---------------------------------------------------------------- meshes
def obj_from_bm(name, bm, mat=None, smooth=False):
    me = bpy.data.meshes.new(name); bm.to_mesh(me); bm.free()
    ob = bpy.data.objects.new(name, me); bpy.context.scene.collection.objects.link(ob)
    if mat: me.materials.append(mat)
    if smooth:
        for p in me.polygons: p.use_smooth = True
    return ob

def box(name, x0, y0, z0, x1, y1, z1, mat=None, bevel=0.0, coll=None):
    bpy.ops.mesh.primitive_cube_add(size=1, location=((x0 + x1) / 2, (y0 + y1) / 2, (z0 + z1) / 2))
    ob = bpy.context.object; ob.name = name; ob.scale = (abs(x1 - x0), abs(y1 - y0), abs(z1 - z0))
    bpy.ops.object.transform_apply(scale=True)
    if mat: ob.data.materials.append(mat)
    if bevel > 0:
        md = ob.modifiers.new("bev", "BEVEL"); md.width = bevel; md.segments = 3; md.limit_method = "ANGLE"
        for p in ob.data.polygons: p.use_smooth = True
        ob.data.shade_smooth() if hasattr(ob.data, "shade_smooth") else None
    if coll: move(ob, coll)
    return ob

def cyl(name, p0, p1, r, mat=None, verts=16, cap=True):
    p0, p1 = Vector(p0), Vector(p1); d = p1 - p0; L = d.length
    bpy.ops.mesh.primitive_cylinder_add(vertices=verts, radius=r, depth=L, location=(p0 + p1) / 2, end_fill_type="NGON" if cap else "NOTHING")
    ob = bpy.context.object; ob.name = name
    ob.rotation_mode = "QUATERNION"; ob.rotation_quaternion = Vector((0, 0, 1)).rotation_difference(d.normalized())
    if mat: ob.data.materials.append(mat)
    for p in ob.data.polygons: p.use_smooth = True
    return ob

def plane(name, w, h, loc, rot=(0, 0, 0), mat=None):
    bpy.ops.mesh.primitive_plane_add(size=1, location=loc, rotation=rot)
    ob = bpy.context.object; ob.name = name; ob.scale = (w, h, 1); bpy.ops.object.transform_apply(scale=True)
    if mat: ob.data.materials.append(mat)
    return ob

def move(ob, coll):
    for c in ob.users_collection: c.objects.unlink(ob)
    coll.objects.link(ob)

def collection(name):
    c = bpy.data.collections.get(name)
    if not c: c = bpy.data.collections.new(name); bpy.context.scene.collection.children.link(c)
    return c

def join(obs, name):
    bpy.ops.object.select_all(action="DESELECT")
    for o in obs: o.select_set(True)
    bpy.context.view_layer.objects.active = obs[0]; bpy.ops.object.join(); obs[0].name = name; return obs[0]

# ---------------------------------------------------------------- cards
_card_mats = {}
def card_mat(path, emit_k=0.85, lit_k=0.35, key=None, soft=False):
    """flat doodle: emission (flat colour) + a little diffuse so it sits in the light; alpha cut-out; casts shadows"""
    key = key or path
    if key in _card_mats: return _card_mats[key]
    m, nt, out = _nodes("card:" + os.path.basename(key))
    tx = nt.nodes.new("ShaderNodeTexImage"); tx.image = bpy.data.images.load(path, check_existing=True); tx.interpolation = "Cubic"
    tx.image.alpha_mode = "STRAIGHT"
    em = nt.nodes.new("ShaderNodeEmission"); _link(nt, tx.outputs["Color"], em.inputs["Color"]); em.inputs["Strength"].default_value = emit_k
    df = nt.nodes.new("ShaderNodeBsdfDiffuse"); _link(nt, tx.outputs["Color"], df.inputs["Color"])
    dm = nt.nodes.new("ShaderNodeMath"); dm.operation = "MULTIPLY"; dm.inputs[1].default_value = 1.0
    ad = nt.nodes.new("ShaderNodeMixShader"); ad.inputs[0].default_value = lit_k; _link(nt, em.outputs[0], ad.inputs[1]); _link(nt, df.outputs[0], ad.inputs[2])
    tr = nt.nodes.new("ShaderNodeBsdfTransparent")
    al = nt.nodes.new("ShaderNodeMath"); al.operation = "MULTIPLY" if soft else "GREATER_THAN"; al.inputs[1].default_value = 1.0 if soft else 0.5; _link(nt, tx.outputs["Alpha"], al.inputs[0])
    mx = nt.nodes.new("ShaderNodeMixShader"); _link(nt, al.outputs[0], mx.inputs[0]); _link(nt, tr.outputs[0], mx.inputs[1]); _link(nt, ad.outputs[0], mx.inputs[2])
    _link(nt, mx.outputs[0], out.inputs["Surface"])
    try: m.cycles.emission_sampling = "NONE"
    except Exception: pass
    _card_mats[key] = m
    return m

SU = 0.00216  # metres per card design unit (1000 units = 2.16 m), sole at 975
def card_mesh(name, w_units=600, h_units=1000, sole=975):
    """vertical plane (in XZ, facing -Y) with the card's sole at the origin"""
    bm = bmesh.new()
    W, H = w_units * SU, h_units * SU; z0 = -(h_units - sole) * SU
    vs = [bm.verts.new(v) for v in [(-W / 2, 0, z0), (W / 2, 0, z0), (W / 2, 0, z0 + H), (-W / 2, 0, z0 + H)]]
    f = bm.faces.new(vs); uv = bm.loops.layers.uv.new()
    for l, c in zip(f.loops, [(0, 0), (1, 0), (1, 1), (0, 1)]): l[uv].uv = c
    me = bpy.data.meshes.new(name); bm.to_mesh(me); bm.free(); return me

# ---------------------------------------------------------------- render setup
def setup_render(sc, samples=16, res=(1080, 1920), pct=100):
    sc.render.engine = "CYCLES"; sc.cycles.device = "CPU"
    sc.cycles.samples = samples; sc.cycles.use_adaptive_sampling = True; sc.cycles.adaptive_threshold = 0.03
    sc.cycles.use_denoising = True; sc.cycles.denoiser = "OPENIMAGEDENOISE"
    try: sc.cycles.denoising_input_passes = "RGB_ALBEDO_NORMAL"; sc.cycles.denoising_prefilter = "FAST"
    except Exception: pass
    sc.cycles.max_bounces = 6; sc.cycles.diffuse_bounces = 2; sc.cycles.glossy_bounces = 2; sc.cycles.transmission_bounces = 2
    sc.cycles.transparent_max_bounces = 24; sc.cycles.volume_bounces = 0; sc.cycles.caustics_reflective = False; sc.cycles.caustics_refractive = False
    sc.cycles.sample_clamp_indirect = 4.0; sc.cycles.blur_glossy = 1.0
    sc.render.resolution_x, sc.render.resolution_y = res; sc.render.resolution_percentage = pct
    sc.render.use_persistent_data = True
    sc.render.film_transparent = False
    try: sc.view_settings.view_transform = "Khronos PBR Neutral"
    except Exception: sc.view_settings.view_transform = "Standard"
    sc.view_settings.look = "None"; sc.view_settings.exposure = 0.0; sc.view_settings.gamma = 1.0
    sc.render.image_settings.file_format = "PNG"; sc.render.image_settings.color_mode = "RGB"; sc.render.image_settings.compression = 15
    sc.render.threads_mode = "AUTO"
