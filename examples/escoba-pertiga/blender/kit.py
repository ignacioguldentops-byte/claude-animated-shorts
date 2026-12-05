# Shared pieces of the "cesto" sets: textures, lights, room shell, hanging shirts, washing machines and the wheeled
# laundry basket (a 3D prop that render.py moves: root "basketRoot", lid "basketLid", collection "basket").
import bpy, bmesh, math, random, os, sys
import numpy as np
from mathutils import Vector
sys.path.insert(0, "/home/user/escoba")
import bk
from bk import hexc

BLUE = "#1450e0"; BLUE_D = "#0f369e"
RED = "#e2332b"; YEL = "#f7c81e"; GRN = "#2fb455"; ORG = "#f5831f"; PNK = "#ee5c96"; TEAL = "#17b8b0"

def light(C, name, kind, loc, energy, color=(1, 1, 1), size=0.1, rot=None, size_y=None, spot=None, look=None):
    ld = bpy.data.lights.new(name, kind); ld.energy = energy; ld.color = color
    if kind == "AREA":
        ld.size = size
        if size_y: ld.shape = "RECTANGLE"; ld.size_y = size_y
    else: ld.shadow_soft_size = size
    if kind == "SPOT" and spot: ld.spot_size = math.radians(spot[0]); ld.spot_blend = spot[1]
    ob = bpy.data.objects.new(name, ld); C.objects.link(ob); ob.location = loc
    if rot: ob.rotation_euler = rot
    if look: ob.rotation_mode = "QUATERNION"; ob.rotation_quaternion = (Vector(look) - Vector(loc)).to_track_quat("-Z", "Y")
    return ob

def glass_mat(name, col="#dfeef0", a=0.12):
    m, nt, out = bk._nodes(name)
    gl = nt.nodes.new("ShaderNodeBsdfGlossy"); gl.inputs["Roughness"].default_value = 0.02; gl.inputs["Color"].default_value = hexc(col)
    tr = nt.nodes.new("ShaderNodeBsdfTransparent")
    mx = nt.nodes.new("ShaderNodeMixShader"); mx.inputs[0].default_value = a
    bk._link(nt, tr.outputs[0], mx.inputs[1]); bk._link(nt, gl.outputs[0], mx.inputs[2]); bk._link(nt, mx.outputs[0], out.inputs["Surface"])
    return m

def tplane(name, w, h, loc, rot, mat, C, reps=None):
    p = bk.plane(name, w, h, loc, rot, mat)
    if reps:
        uvl = p.data.uv_layers.active.data
        for l in uvl: l.uv = (l.uv[0] * reps[0], l.uv[1] * reps[1])
    bk.move(p, C); return p

# ---------------------------------------------------------------- textures
def tile_png(name, base, band=None, grout=(0.62, 0.62, 0.60), n=8, N=1024, var=0.10, seed=5):
    """glazed square tiles with grout; optional colour band on one row"""
    y, x = np.mgrid[0:N, 0:N]; c = N // n
    u, v = (x % c) / c - 0.5, (y % c) / c - 0.5; iy = y // c; ix = x // c
    col = np.ones((N, N, 3)) * np.array(base)
    if band is not None: col = np.where((iy == n // 2)[..., None], np.array(band), col)
    rs = np.random.RandomState(seed); tv = rs.rand(n, n)[iy % n, ix % n][..., None]; col = col * (1 - var + 2 * var * tv)
    r = np.maximum(np.abs(u), np.abs(v)); col = col * (1 - 0.18 * np.clip((r - 0.40) / 0.08, 0, 1))[..., None]
    col = np.where((r > 0.478)[..., None], np.array(grout), col)
    return bk.save_png(np.clip(col, 0, 1), name)

def vinyl_png(name="vinyl2", base=(0.30, 0.36, 0.44), seed=3):
    """speckled sheet vinyl in 60 cm tiles with thin dark joints, scuffs"""
    N = 2048; n = 4; y, x = np.mgrid[0:N, 0:N]; c = N // n
    u, v = (x % c) / c - 0.5, (y % c) / c - 0.5; iy = y // c; ix = x // c
    rs = np.random.RandomState(seed)
    sp = rs.rand(N, N); col = np.ones((N, N, 3)) * np.array(base)
    col = np.where((sp > 0.93)[..., None], col * 1.25, col); col = np.where((sp < 0.06)[..., None], col * 0.7, col)
    col = np.where(((sp > 0.5) & (sp < 0.53))[..., None], col * np.array([0.85, 0.95, 1.15]), col)
    tv = rs.rand(n, n)[iy % n, ix % n][..., None]; col = col * (0.95 + 0.1 * tv)
    r = np.maximum(np.abs(u), np.abs(v)); col = np.where((r > 0.494)[..., None], col * 0.45, col)
    dirt = bk.fbm(N, N, 6, seed=seed + 8, base=3)[..., None]; col = col * (0.74 + 0.3 * dirt)
    return bk.save_png(np.clip(col, 0, 1), name)

def wicker_png(name="wicker", c0=(0.74, 0.56, 0.32), c1=(0.36, 0.23, 0.11)):
    """basket weave: horizontal strands going over and under vertical stakes"""
    N = 1024; nx, ny = 16, 40; y, x = np.mgrid[0:N, 0:N]
    xs = x / (N / nx); ys = y / (N / ny); ci = np.floor(xs); ri = np.floor(ys); fx = xs - ci - 0.5; fy = ys - ri - 0.5
    over = ((ci + ri) % 2 == 0)
    h = np.cos(np.pi * fy) ** 0.7 * (0.62 + 0.38 * np.cos(2 * np.pi * fx) * np.where(over, 1, -1))
    h = np.clip(h, 0, 1); gap = (np.abs(fy) > 0.46)
    n = bk.fbm(N, N, 4, seed=4, base=24); streak = bk.fbm(N, N, 2, seed=6, base=8)
    t = np.clip(h * 0.85 + 0.15 * n, 0, 1); t = np.where(gap, t * 0.35, t)[..., None]
    col = np.array(c1) * (1 - t) + np.array(c0) * t
    col = col * (0.88 + 0.24 * streak[..., None])
    return bk.save_png(np.clip(col, 0, 1), name)

def wickerin_png():
    """the weave seen from inside against the light: dark strands, glowing gaps"""
    N = 1024; nx, ny = 10, 22; y, x = np.mgrid[0:N, 0:N]
    xs = x / (N / nx); ys = y / (N / ny); ci = np.floor(xs); ri = np.floor(ys); fx = xs - ci - 0.5; fy = ys - ri - 0.5
    over = ((ci + ri) % 2 == 0)
    h = np.cos(np.pi * fy) ** 0.7 * (0.62 + 0.38 * np.cos(2 * np.pi * fx) * np.where(over, 1, -1)); h = np.clip(h, 0, 1)
    gap = (np.abs(fy) > 0.44) & (np.abs(fx) > 0.3)
    n = bk.fbm(N, N, 4, seed=4, base=24)
    col = np.array([0.050, 0.030, 0.016]) * (0.5 + 0.9 * h * (0.8 + 0.4 * n))[..., None]
    col = np.where(gap[..., None], np.array([1.0, 0.82, 0.5]) * (0.5 + 0.5 * bk.fbm(N, N, 3, seed=9, base=5)[..., None]), col)
    return bk.save_png(np.clip(col, 0, 1), "wickerin")

def concrete_png(name="concrete", base=(0.62, 0.62, 0.60), seed=21):
    N = 1024; a = bk.fbm(N, N, 6, seed=seed, base=3)[..., None]; b = bk.fbm(N, N, 3, seed=seed + 1, base=80)[..., None]
    return bk.save_png(np.clip(np.array(base) * (0.8 + 0.3 * a) * (0.94 + 0.12 * b), 0, 1), name)

def stripes_png(name, cols, n=8, horiz=False, N=256):
    y, x = np.mgrid[0:N, 0:N]; k = ((y if horiz else x) * n // N) % len(cols)
    col = np.array([hexc(c)[:3] for c in cols])[k] ** (1 / 2.2)
    return bk.save_png(np.clip(col, 0, 1), name)

def picture_png(k):
    """abstract framed pictures (a pitch from above, a cup silhouette, a team line-up of dots): no words, no crests"""
    N = 512; y, x = np.mgrid[0:N, 0:N] / N; rs = np.random.RandomState(40 + k)
    if k % 3 == 0:
        col = np.ones((N, N, 3)) * np.array([0.20, 0.52, 0.26]); st = ((y * 8).astype(int) % 2)[..., None]; col = col * (0.9 + 0.12 * st)
        ln = (np.abs(y - 0.5) < 0.006) | (np.abs(np.hypot(x - 0.5, y - 0.5) - 0.16) < 0.006) | (np.abs(x - 0.06) < 0.006) | (np.abs(x - 0.94) < 0.006) | (np.abs(y - 0.06) < 0.006) | (np.abs(y - 0.94) < 0.006)
        col = np.where(ln[..., None], np.array([0.95, 0.95, 0.92]), col)
    elif k % 3 == 1:
        col = np.ones((N, N, 3)) * np.array([0.12, 0.2, 0.45]); cup = ((np.abs(x - 0.5) < 0.16 * (1 - (y - 0.25) * 1.2)) & (y > 0.25) & (y < 0.62)) | ((np.abs(x - 0.5) < 0.03) & (y >= 0.62) & (y < 0.76)) | ((np.abs(x - 0.5) < 0.13) & (y >= 0.76) & (y < 0.82))
        col = np.where(cup[..., None], np.array([0.88, 0.72, 0.28]), col)
    else:
        col = np.ones((N, N, 3)) * np.array([0.78, 0.8, 0.84])
        for r in range(2):
            for i in range(6):
                cx, cy = 0.14 + i * 0.145, 0.38 + r * 0.26; d = np.hypot(x - cx, y - cy)
                col = np.where((d < 0.05)[..., None], np.array([0.92, 0.78, 0.62]), col)
                body = (np.abs(x - cx) < 0.055) & (y > cy + 0.05) & (y < cy + 0.2)
                col = np.where(body[..., None], np.array([0.12, 0.28, 0.66]), col)
    col = col * (0.92 + 0.12 * rs.rand(N, N, 1))
    return bk.save_png(np.clip(col, 0, 1), f"picture{k}")

# ---------------------------------------------------------------- room shell
def uvscale(ob, sx, sy):
    me = ob.data; uvl = me.uv_layers.active.data
    for li, lp in enumerate(me.loops): co = me.vertices[lp.vertex_index].co; uvl[li].uv = (co.x * sx, co.y * sy)

def wallplane(C, name, p0, p1, z0, z1, mat, reps_per_m=1.0, flip=False):
    """vertical textured wall from (x0,y0) to (x1,y1) between z0 and z1, UV in metres * reps_per_m"""
    bm = bmesh.new(); (x0, y0), (x1, y1) = p0, p1; L = math.hypot(x1 - x0, y1 - y0)
    vs = [bm.verts.new(v) for v in [(x0, y0, z0), (x1, y1, z0), (x1, y1, z1), (x0, y0, z1)]]
    f = bm.faces.new(vs if not flip else vs[::-1]); uv = bm.loops.layers.uv.new()
    uvs = {0: (0, z0 * reps_per_m), 1: (L * reps_per_m, z0 * reps_per_m), 2: (L * reps_per_m, z1 * reps_per_m), 3: (0, z1 * reps_per_m)}
    for l in f.loops: l[uv].uv = uvs[vs.index(l.vert)]
    ob = bk.obj_from_bm(name, bm, mat); bk.move(ob, C); return ob

# ---------------------------------------------------------------- props
def shirt(C, x, y, z, yaw, mat, m_trim, m_hook=None, s=1.0, sway=0.0):
    """a shirt on a hanger: (x, y, z) is the rail point; hangs down"""
    obs = []
    obs.append(bk.box("sh", -0.24 * s, -0.018, -0.78 * s, 0.24 * s, 0.018, -0.14 * s, mat, bevel=0.012))
    for sg in (-1, 1):
        sl = bk.box("sl", -0.11 * s, -0.016, -0.09 * s, 0.11 * s, 0.016, 0.09 * s, mat, bevel=0.01); sl.location = (sg * 0.30 * s, 0, -0.25 * s); sl.rotation_euler = (0, sg * 0.75, 0); obs.append(sl)
        cf = bk.box("cf", -0.035 * s, -0.018, -0.085 * s, 0.035 * s, 0.018, 0.085 * s, m_trim); cf.location = (sg * 0.385 * s, 0, -0.33 * s); cf.rotation_euler = (0, sg * 0.75, 0); obs.append(cf)
    obs.append(bk.box("col", -0.09 * s, -0.022, -0.17 * s, 0.09 * s, 0.022, -0.12 * s, m_trim, bevel=0.006))
    if m_hook:
        obs.append(bk.cyl("hk", (0, 0, -0.13 * s), (0, 0, 0.0), 0.004, m_hook, 6))
        obs.append(bk.cyl("hb", (-0.2 * s, 0, -0.14 * s), (0.2 * s, 0, -0.14 * s), 0.006, m_hook, 6))
    bpy.ops.object.select_all(action="DESELECT")
    for o in obs: o.select_set(True)
    bpy.context.view_layer.objects.active = obs[0]; bpy.ops.object.transform_apply(location=True, rotation=True, scale=True); bpy.ops.object.join()
    ob = obs[0]; ob.name = "shirt"; ob.location = (x, y, z); ob.rotation_euler = (sway, 0, yaw); bk.move(ob, C); return ob

def folded(C, x, y, z, n, mat, w=0.3, d=0.24, t=0.035, jit=0.012, rs=random):
    """a stack of n folded garments"""
    for i in range(n):
        b = bk.box("fold", -w / 2, -d / 2, 0, w / 2, d / 2, t * 0.92, mat, bevel=0.012)
        b.location = (x + rs.uniform(-jit, jit), y + rs.uniform(-jit, jit), z + i * t + t * 0.46); b.rotation_euler = (0, 0, rs.uniform(-0.06, 0.06)); bk.move(b, C)
    return z + n * t

def washer(C, x, y, z0, m_steel, m_dark, m_glass, m_rubber, w=0.7, d=0.72, h=0.98, glow=None, dryer=False):
    """front-loading machine with its front face at y, centred on x, facing -y"""
    bk.move(bk.box("wm", x - w / 2, y, z0 + 0.04, x + w / 2, y + d, z0 + h, m_steel, bevel=0.012), C)
    for sx in (-1, 1):
        for sy in (0.06, d - 0.06): bk.move(bk.cyl("wmfoot", (x + sx * (w / 2 - 0.07), y + sy, z0), (x + sx * (w / 2 - 0.07), y + sy, z0 + 0.05), 0.025, m_rubber, 10), C)
    cz = z0 + h * 0.44
    bpy.ops.mesh.primitive_torus_add(major_radius=0.215, minor_radius=0.032, major_segments=40, minor_segments=10, location=(x, y - 0.012, cz), rotation=(math.pi / 2, 0, 0))
    t = bpy.context.object; t.data.materials.append(m_steel if not dryer else m_dark); bpy.ops.object.shade_smooth(); bk.move(t, C)
    bpy.ops.mesh.primitive_uv_sphere_add(radius=0.19, segments=32, ring_count=12, location=(x, y + 0.03, cz)); g = bpy.context.object; g.scale = (1, 0.32, 1)
    g.data.materials.append(m_glass); bpy.ops.object.shade_smooth(); bk.move(g, C)
    bk.move(bk.box("wmhandle", x + 0.2, y - 0.045, cz - 0.05, x + 0.245, y - 0.01, cz + 0.05, m_dark, bevel=0.008), C)
    bk.move(bk.box("wmpanel", x - w / 2 + 0.03, y - 0.008, z0 + h - 0.17, x + w / 2 - 0.03, y + 0.01, z0 + h - 0.035, m_dark, bevel=0.004), C)
    for k in range(2): bk.move(bk.cyl("wmknob", (x - 0.22 + k * 0.13, y - 0.035, z0 + h - 0.1), (x - 0.22 + k * 0.13, y - 0.006, z0 + h - 0.1), 0.035, m_steel, 20), C)
    bk.move(bk.box("wmdisp", x + 0.04, y - 0.012, z0 + h - 0.135, x + 0.24, y - 0.006, z0 + h - 0.07, bk.emit("wmled" + ("d" if dryer else ""), glow or "#7fe0a0", 2.2)), C)
    for k in range(3): bk.move(bk.cyl("wmbtn", (x + 0.27 + 0, y - 0.016, z0 + h - 0.13 + k * 0.03), (x + 0.27, y - 0.006, z0 + h - 0.13 + k * 0.03), 0.008, m_steel, 8), C)

def sock(C, x, y, z, yaw, mat, m_toe, s=1.0, sway=0.0, peg=True, roll=0.0):
    """a sock pegged by its cuff at (x, y, z), hanging down"""
    obs = [bk.box("sk", -0.04 * s, -0.012, -0.24 * s, 0.04 * s, 0.012, 0.0, mat, bevel=0.012),
           bk.box("sk", -0.04 * s, -0.012, -0.31 * s, 0.13 * s, 0.012, -0.22 * s, mat, bevel=0.014),
           bk.box("sk", 0.1 * s, -0.013, -0.312 * s, 0.135 * s, 0.013, -0.218 * s, m_toe, bevel=0.012),
           bk.box("sk", -0.042 * s, -0.013, -0.035 * s, 0.042 * s, 0.013, 0.002, m_toe, bevel=0.004),
           ]
    if peg: obs.append(bk.box("peg", -0.008, -0.02, -0.03, 0.008, 0.02, 0.03, bk.pbr("pegwood", "#d9b77a", rough=0.6)))
    bpy.ops.object.select_all(action="DESELECT")
    for o in obs: o.select_set(True)
    bpy.context.view_layer.objects.active = obs[0]; bpy.ops.object.transform_apply(location=True, rotation=True, scale=True); bpy.ops.object.join()
    ob = obs[0]; ob.name = "sock"; ob.location = (x, y, z); ob.rotation_euler = (sway, roll, yaw); bk.move(ob, C); return ob

# ---------------------------------------------------------------- the basket
BL, BW, BZ0, BZ1 = 1.04, 0.66, 0.17, 0.88   # outer length (x), width (y), floor and rim heights
def basket(sc, at=(0, 0, 0), yaw=0.0, laundry=True):
    """wheeled wicker laundry hamper. Local frame: length along x, lid hinged on the +y edge, opens upwards (negative X rot)."""
    C = bk.collection("basket"); rs = random.Random(11)
    m_w = bk.imgmat("wicker", wicker_png(), rough=0.62, bump=0.5, scale=(6, 4.5), spec=0.35)
    m_wd = bk.pbr("wickerdark", "#2a1a0e", rough=0.8, noise=0.2)
    m_lea = bk.pbr("strap", "#5a2f18", rough=0.5, noise=0.25, bump=0.2, bscale=60)
    m_st = bk.pbr("bsteel", "#b9bcc2", rough=0.28, metal=1.0, noise=0.08)
    m_rub = bk.pbr("castor", "#1c1c20", rough=0.6)
    m_white = bk.pbr("towel", "#f1efe8", rough=0.95, noise=0.08, bump=0.5, bscale=220)
    m_blue = bk.pbr("kitblue", BLUE, rough=0.8, noise=0.12, bump=0.3, bscale=180)
    root = bpy.data.objects.new("basketRoot", None); C.objects.link(root)
    parts = []
    T = 0.028; L2, W2 = BL / 2, BW / 2
    parts.append(bk.box("bfloor", -L2, -W2, BZ0, L2, W2, BZ0 + T, m_w))
    for (a, b) in [((-L2, -W2, BZ0), (L2, -W2 + T, BZ1)), ((-L2, W2 - T, BZ0), (L2, W2, BZ1)), ((-L2, -W2, BZ0), (-L2 + T, W2, BZ1)), ((L2 - T, -W2, BZ0), (L2, W2, BZ1))]:
        parts.append(bk.box("bwall", *a, *b, m_w, bevel=0.006))
    # dark liner just inside the walls so the interior reads as a deep shadow
    for (a, b) in [((-L2 + T, -W2 + T, BZ0 + T), (L2 - T, -W2 + T + 0.004, BZ1 - 0.01)), ((-L2 + T, W2 - T - 0.004, BZ0 + T), (L2 - T, W2 - T, BZ1 - 0.01)),
                   ((-L2 + T, -W2 + T, BZ0 + T), (-L2 + T + 0.004, W2 - T, BZ1 - 0.01)), ((L2 - T - 0.004, -W2 + T, BZ0 + T), (L2 - T, W2 - T, BZ1 - 0.01)), ((-L2 + T, -W2 + T, BZ0 + T), (L2 - T, W2 - T, BZ0 + T + 0.004))]:
        parts.append(bk.box("bliner", *a, *b, m_wd))
    # rim roll + base rail + corner posts
    for (p0, p1) in [((-L2, -W2, BZ1), (L2, -W2, BZ1)), ((-L2, W2, BZ1), (L2, W2, BZ1)), ((-L2, -W2, BZ1), (-L2, W2, BZ1)), ((L2, -W2, BZ1), (L2, W2, BZ1)),
                     ((-L2, -W2, BZ0 + 0.01), (L2, -W2, BZ0 + 0.01)), ((-L2, W2, BZ0 + 0.01), (L2, W2, BZ0 + 0.01)), ((-L2, -W2, BZ0 + 0.01), (-L2, W2, BZ0 + 0.01)), ((L2, -W2, BZ0 + 0.01), (L2, W2, BZ0 + 0.01))]:
        parts.append(bk.cyl("brim", p0, p1, 0.02, m_w, 10))
    for sx in (-1, 1):
        for sy in (-1, 1): parts.append(bk.cyl("bpost", (sx * L2, sy * W2, BZ0), (sx * L2, sy * W2, BZ1 + 0.005), 0.022, m_w, 10))
    # leather straps with buckles on the front, steel frame, castors, push handle on the +x end
    for x in (-0.3, 0.3):
        parts.append(bk.box("bstrap", x - 0.03, -W2 - 0.006, BZ0 + 0.05, x + 0.03, -W2 + 0.002, BZ1 + 0.01, m_lea))
        parts.append(bk.box("bbuckle", x - 0.04, -W2 - 0.012, BZ1 - 0.2, x + 0.04, -W2 - 0.004, BZ1 - 0.13, m_st, bevel=0.004))
    for sy in (-1, 1): parts.append(bk.cyl("bframe", (-L2 + 0.04, sy * (W2 - 0.05), BZ0 - 0.012), (L2 - 0.04, sy * (W2 - 0.05), BZ0 - 0.012), 0.014, m_st, 8))
    for sx in (-1, 1):
        parts.append(bk.cyl("bframe", (sx * (L2 - 0.08), -W2 + 0.05, BZ0 - 0.012), (sx * (L2 - 0.08), W2 - 0.05, BZ0 - 0.012), 0.014, m_st, 8))
        for sy in (-1, 1):
            cx, cy = sx * (L2 - 0.1), sy * (W2 - 0.07)
            parts.append(bk.cyl("bfork", (cx, cy, BZ0 - 0.02), (cx, cy, 0.075), 0.012, m_st, 8))
            parts.append(bk.cyl("bwheel", (cx, cy - 0.02, 0.052), (cx, cy + 0.02, 0.052), 0.052, m_rub, 20))
            parts.append(bk.cyl("bhub", (cx, cy - 0.023, 0.052), (cx, cy + 0.023, 0.052), 0.02, m_st, 12))
    for sy in (-1, 1): parts.append(bk.cyl("bhandle", (L2, sy * 0.22, BZ1 - 0.1), (L2 + 0.13, sy * 0.22, BZ1 + 0.2), 0.013, m_st, 8))
    parts.append(bk.cyl("bhandle", (L2 + 0.13, -0.22, BZ1 + 0.2), (L2 + 0.13, 0.22, BZ1 + 0.2), 0.016, m_rub, 10))
    # rope handle on the -x end
    bpy.ops.mesh.primitive_torus_add(major_radius=0.07, minor_radius=0.012, major_segments=20, minor_segments=6, location=(-L2 - 0.012, 0, BZ1 - 0.2), rotation=(0, math.pi / 2, 0))
    t = bpy.context.object; t.data.materials.append(m_lea); bpy.ops.object.shade_smooth(); parts.append(t)
    if laundry:
        # laundry along the front and the two ends (the middle stays free for whoever hides inside)
        def lump(x, y, z, r, mat, sq=0.55):
            bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=3, radius=r, location=(x, y, z)); o = bpy.context.object; o.scale = (1 + rs.uniform(-0.2, 0.3), 1 + rs.uniform(-0.2, 0.2), sq)
            o.rotation_euler = (rs.uniform(-0.3, 0.3), rs.uniform(-0.3, 0.3), rs.uniform(0, 3)); o.data.materials.append(mat); bpy.ops.object.shade_smooth()
            md = o.modifiers.new("d", "DISPLACE"); tx = bpy.data.textures.new("lumpn", "CLOUDS"); tx.noise_scale = 0.12; md.texture = tx; md.strength = 0.05; parts.append(o)
        m_c = [m_white, m_blue, bk.pbr('kitred', RED, rough=0.8, noise=0.12, bump=0.3, bscale=180), m_white, bk.pbr('kityel', YEL, rough=0.8, noise=0.12, bump=0.3, bscale=180), m_blue, bk.pbr('kitgrn', GRN, rough=0.8, noise=0.12, bump=0.3, bscale=180)]
        for i in range(9): lump(-0.4 + i * 0.1, -W2 + 0.11 + rs.uniform(-0.02, 0.02), BZ1 - 0.1 + rs.uniform(-0.02, 0.02), 0.085, m_c[i % 7])
        for sx in (-1, 1):
            for i in range(4): lump(sx * (L2 - 0.12), -0.15 + i * 0.12, BZ1 - 0.1 + rs.uniform(-0.02, 0.02), 0.085, m_c[(i * 2 + 1) % 7])
        for i in range(8): lump(-0.36 + i * 0.1, 0.02 + rs.uniform(-0.05, 0.12), BZ1 - 0.26, 0.1, m_c[(i * 3) % 7], 0.5)
        # a towel draped over the front rim at the left
        parts.append(bk.box("btowel", -0.13, -W2 - 0.014, BZ1 - 0.26, 0.13, -W2 - 0.002, BZ1 + 0.02, m_blue, bevel=0.005))
        parts.append(bk.box("btowel", -0.13, -W2 - 0.014, BZ1 + 0.008, 0.13, -W2 + 0.1, BZ1 + 0.02, m_blue, bevel=0.005))
    for o in parts:
        bk.move(o, C); o.parent = root
    # lid: origin on the hinge line (back rim)
    lid = bpy.data.objects.new("basketLid", None); C.objects.link(lid); lid.parent = root; lid.location = (0, W2, BZ1 + 0.022)
    lp = []
    lp.append(bk.box("blid", -L2 - 0.015, -BW - 0.015, 0, L2 + 0.015, 0, 0.03, m_w, bevel=0.008))
    lp.append(bk.box("blidliner", -L2 + 0.02, -BW + 0.02, -0.004, L2 - 0.02, -0.02, 0.0, m_wd))
    for x in (-0.3, 0.3): lp.append(bk.box("blidstrap", x - 0.03, -BW - 0.02, -0.005, x + 0.03, 0.0, 0.036, m_lea))
    for (p0, p1) in [((-L2 - 0.015, -BW - 0.015, 0.015), (L2 + 0.015, -BW - 0.015, 0.015)), ((-L2 - 0.015, -BW - 0.015, 0.015), (-L2 - 0.015, 0, 0.015)), ((L2 + 0.015, -BW - 0.015, 0.015), (L2 + 0.015, 0, 0.015))]:
        lp.append(bk.cyl("blidrim", p0, p1, 0.018, m_w, 10))
    for o in lp:
        bk.move(o, C); o.parent = lid
    root.location = at; root.rotation_euler = (0, 0, yaw)
    return root, lid
