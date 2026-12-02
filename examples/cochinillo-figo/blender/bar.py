# Manolo's bar next to the stadium (2002): hydraulic floor tiles, tiled dado, marble-topped wooden counter with brass
# foot rail and stools, back bar with mirror, bottles, coffee machine and till, hanging hams, beer taps, tapas vitrine,
# CRT TV on a wall bracket, slot machine, round tables, ceiling fans, pendant lamps, night street behind the windows.
# Z-up metres; room x -4.5..4.5, y -4..3, z 0..3.1. The counter runs along x at y 0.9..1.5; back wall at y = 3.
import bpy, bmesh, math, random, os, sys
import numpy as np
from mathutils import Vector
sys.path.insert(0, "/home/user/coch")
import bk
from bk import hexc

X0, X1, Y0, Y1, H = -4.5, 4.5, -4.0, 3.0, 3.1
TV_C = (3.72, 2.5, 2.45); TV_YAW = math.radians(-32)     # CRT centre and facing (front = -y rotated by yaw)

# ---------------------------------------------------------------- textures
def wood_png(name="bwood", c0=(0.36, 0.20, 0.10), c1=(0.20, 0.10, 0.05), N=1024, seed=2):
    y, x = np.mgrid[0:N, 0:N] / N
    n = bk.fbm(N, N, 5, seed=seed, base=3)
    rings = np.sin((y * 26 + n * 3.0 + 0.15 * np.sin(x * 6)) * 2 * np.pi * 4) * 0.5 + 0.5
    fine = bk.fbm(N, N, 3, seed=seed + 1, base=64)
    t = np.clip(rings ** 1.6 * 0.45 + fine * 0.35 + 0.1, 0, 1)[..., None]
    return bk.save_png(np.clip(np.array(c0) * (1 - t) + np.array(c1) * t, 0, 1), name)

def floor_png():
    """hydraulic tiles: cream / terracotta checker with a small diamond, grout, wear"""
    N = 2048; n = 8; y, x = np.mgrid[0:N, 0:N]; c = N // n
    ix, iy = x // c, y // c; u, v = (x % c) / c - 0.5, (y % c) / c - 0.5
    a = np.array([0.62, 0.56, 0.44]); b = np.array([0.36, 0.17, 0.12]); d = np.array([0.14, 0.18, 0.20])
    chk = ((ix + iy) % 2)[..., None]
    col = a * (1 - chk) + b * chk
    dia = ((np.abs(u) + np.abs(v)) < 0.2)[..., None]
    col = np.where(dia, np.where(chk > 0, a, d), col)
    rs = np.random.RandomState(3); tv = rs.rand(n, n)[iy % n, ix % n][..., None]
    col = col * (0.9 + 0.2 * tv)
    grout = ((np.abs(u) > 0.485) | (np.abs(v) > 0.485))[..., None]
    col = np.where(grout, np.array([0.30, 0.27, 0.23]), col)
    dirt = bk.fbm(N, N, 6, seed=11, base=3)[..., None]; fine = bk.fbm(N, N, 3, seed=12, base=90)[..., None]
    col = col * (0.62 + 0.34 * dirt) * (0.95 + 0.1 * fine)
    col = col * 0.8 + col.mean(axis=2, keepdims=True) * 0.2
    return bk.save_png(np.clip(col, 0, 1), "barfloor")

def walltile_png():
    """glazed 15 cm tiles, bottle green with a cream band row"""
    N = 1024; n = 8; y, x = np.mgrid[0:N, 0:N]; c = N // n
    u, v = (x % c) / c - 0.5, (y % c) / c - 0.5; iy = y // c; ix = x // c
    g = np.array([0.10, 0.30, 0.24]); cr = np.array([0.82, 0.78, 0.66])
    col = np.where((iy == 1)[..., None], cr, g) * np.ones((N, N, 3))
    rs = np.random.RandomState(5); tv = rs.rand(n, n)[iy % n, ix % n][..., None]; col = col * (0.88 + 0.24 * tv)
    r = np.maximum(np.abs(u), np.abs(v)); col = col * (1 - 0.25 * np.clip((r - 0.38) / 0.1, 0, 1))[..., None]
    grout = (r > 0.475)[..., None]; col = np.where(grout, np.array([0.72, 0.70, 0.64]), col)
    return bk.save_png(np.clip(col, 0, 1), "walltile")

def marble_png():
    N = 1024; f = bk.fbm(N, N, 6, seed=31, base=3); g = bk.fbm(N, N, 6, seed=32, base=5)
    vein = np.clip(1 - np.abs(np.sin((f * 6 + g * 3) * np.pi)) * 3.2, 0, 1) ** 2
    col = np.array([0.62, 0.60, 0.57]) * (0.88 + 0.24 * g[..., None]) - vein[..., None] * np.array([0.30, 0.28, 0.25])
    return bk.save_png(np.clip(col, 0, 1), "marble")

def plaster_png():
    N = 1024; f = bk.fbm(N, N, 6, seed=41, base=3); g = bk.fbm(N, N, 4, seed=42, base=40)
    y = np.mgrid[0:N, 0:N][0] / N
    col = np.array([0.66, 0.58, 0.44]) * (0.80 + 0.34 * f[..., None]) * (0.96 + 0.08 * g[..., None])
    col = col * (1 - 0.18 * np.clip((y - 0.75) / 0.25, 0, 1))[..., None]      # smoke-darkened towards the ceiling (v up = row 0 at top)
    return bk.save_png(np.clip(col, 0, 1), "plaster")

def stripes_png(name, cols, n=8, horiz=False, N=256):
    a = np.zeros((N, N, 3)); w = N // n
    for k in range(n):
        if horiz: a[k * w:(k + 1) * w, :] = cols[k % len(cols)]
        else: a[:, k * w:(k + 1) * w] = cols[k % len(cols)]
    f = bk.fbm(N, N, 4, seed=7, base=32)[..., None]
    return bk.save_png(np.clip(a * (0.9 + 0.2 * f), 0, 1), name)

def slot_png():
    """slot machine front: reels window, coloured buttons, lights (no text)"""
    from PIL import Image, ImageDraw
    path = f"{bk.TEX}/slot.png"
    if os.path.exists(path): return path
    W, Hh = 512, 1024; im = Image.new("RGB", (W, Hh), (150, 20, 30)); d = ImageDraw.Draw(im)
    d.rectangle([20, 20, W - 20, 300], fill=(250, 200, 40)); d.rectangle([40, 40, W - 40, 280], fill=(30, 20, 90))
    rs = random.Random(2)
    for k in range(14):
        x, y = rs.randint(60, W - 60), rs.randint(60, 260); c = rs.choice([(255, 80, 60), (90, 220, 120), (255, 230, 90), (255, 255, 255), (90, 170, 255)])
        d.ellipse([x - 16, y - 16, x + 16, y + 16], fill=c)
    d.rectangle([50, 340, W - 50, 560], fill=(245, 245, 235))
    for k, c in enumerate([(220, 40, 40), (250, 190, 30), (60, 170, 70)]):
        x = 90 + k * 130; d.rectangle([x - 50, 350, x + 50, 550], outline=(40, 40, 40), width=5); d.ellipse([x - 34, 410, x + 34, 480], fill=c)
    for k in range(5):
        x = 70 + k * 92; d.ellipse([x - 28, 610, x + 28, 666], fill=[(255, 60, 60), (255, 220, 60), (80, 220, 110), (80, 160, 255), (255, 140, 40)][k], outline=(20, 20, 20), width=4)
    d.rectangle([60, 720, W - 60, 980], fill=(40, 30, 110))
    for k in range(9):
        x, y = 100 + (k % 3) * 150, 770 + (k // 3) * 75; d.ellipse([x - 22, y - 22, x + 22, y + 22], fill=(255, 220, 90) if k % 2 else (255, 90, 90))
    im.save(path); return path

def street_png():
    """night street behind the windows: dark facades with a few lit windows, a street lamp glow"""
    from PIL import Image, ImageDraw, ImageFilter
    path = f"{bk.TEX}/street.png"
    if os.path.exists(path): return path
    W, Hh = 2048, 768; im = Image.new("RGB", (W, Hh), (10, 14, 30)); d = ImageDraw.Draw(im); rs = random.Random(9)
    for y in range(Hh): d.line([(0, y), (W, y)], fill=(int(8 + 18 * y / Hh), int(12 + 20 * y / Hh), int(34 + 30 * y / Hh)))
    x = 0
    while x < W:
        w = rs.randint(180, 320); h = rs.randint(380, 640); c = rs.randint(18, 34)
        d.rectangle([x, Hh - h, x + w, Hh], fill=(c, c, c + 8))
        for wy in range(Hh - h + 30, Hh - 120, 70):
            for wx in range(x + 24, x + w - 40, 58):
                lit = rs.random() < 0.3
                d.rectangle([wx, wy, wx + 30, wy + 42], fill=(255, 205, 120) if lit else (26, 30, 44))
        x += w + 6
    glow = Image.new("RGB", (W, Hh), (0, 0, 0)); g = ImageDraw.Draw(glow)
    for cx in (350, 1100, 1750): g.ellipse([cx - 120, 250, cx + 120, 490], fill=(255, 170, 70))
    glow = glow.filter(ImageFilter.GaussianBlur(70)); im = Image.blend(im, Image.eval(glow, lambda v: v), 0.0)
    from PIL import ImageChops
    im = ImageChops.add(im, glow)
    d = ImageDraw.Draw(im)
    for cx in (350, 1100, 1750): d.rectangle([cx - 5, 370, cx + 5, Hh], fill=(20, 22, 26)); d.ellipse([cx - 22, 348, cx + 22, 392], fill=(255, 235, 190))
    im.save(path); return path

def chalk_png():
    from PIL import Image, ImageDraw
    path = f"{bk.TEX}/chalk.png"
    if os.path.exists(path): return path
    W, Hh = 512, 768; im = Image.new("RGB", (W, Hh), (26, 34, 30)); d = ImageDraw.Draw(im); rs = random.Random(4)
    for k in range(9):       # scribbled "menu lines" (no letters) with prices as dashes
        y = 110 + k * 62; x = 50
        while x < 300: w = rs.randint(18, 60); d.line([(x, y + rs.randint(-3, 3)), (x + w, y + rs.randint(-3, 3))], fill=(230, 230, 220), width=7); x += w + 14
        d.line([(360, y), (440, y)], fill=(250, 220, 120), width=7)
    d.line([(50, 60), (460, 60)], fill=(240, 120, 110), width=9)
    im.save(path); return path

def poster_png(k):
    from PIL import Image, ImageDraw
    path = f"{bk.TEX}/poster{k}.png"
    if os.path.exists(path): return path
    rs = random.Random(20 + k); W, Hh = 256, 320; bg = [(214, 196, 150), (60, 90, 120), (200, 170, 120), (90, 120, 80), (180, 150, 130)][k % 5]
    im = Image.new("RGB", (W, Hh), bg); d = ImageDraw.Draw(im)
    if k % 3 == 0:      # team photo: two rows of heads
        d.rectangle([0, 200, W, Hh], fill=(70, 120, 60))
        for r in range(2):
            for i in range(6): x = 30 + i * 38 + r * 10; y = 120 + r * 60; d.ellipse([x - 13, y - 13, x + 13, y + 13], fill=(240, 205, 170)); d.rectangle([x - 15, y + 13, x + 15, y + 50], fill=(150, 20, 60) if i % 2 else (30, 60, 140))
    elif k % 3 == 1:    # a cup
        d.polygon([(90, 60), (166, 60), (150, 170), (106, 170)], fill=(235, 190, 60)); d.rectangle([118, 170, 138, 220], fill=(235, 190, 60)); d.rectangle([90, 220, 166, 240], fill=(120, 80, 30))
    else:               # landscape
        d.ellipse([150, 40, 210, 100], fill=(250, 220, 120)); d.polygon([(0, 220), (90, 120), (170, 220)], fill=(60, 80, 70)); d.polygon([(90, 240), (190, 150), (256, 240)], fill=(40, 60, 60))
    im.save(path); return path

# ---------------------------------------------------------------- pieces
def tplane(name, w, h, loc, rot, mat, C, reps=None):
    p = bk.plane(name, w, h, loc, rot, mat)
    if reps:
        uvl = p.data.uv_layers.active.data
        for l in uvl: l.uv = (l.uv[0] * reps[0], l.uv[1] * reps[1])
    bk.move(p, C); return p

def bottle(C, x, y, z, h, r, mat, lab=None, cap=None):
    obs = [bk.cyl("btl", (x, y, z), (x, y, z + h * 0.62), r, mat, 12), bk.cyl("btln", (x, y, z + h * 0.62), (x, y, z + h * 0.78), r * 0.72, mat, 12),
           bk.cyl("btlk", (x, y, z + h * 0.78), (x, y, z + h), r * 0.36, mat, 10)]
    for o in obs: bk.move(o, C)
    if lab: bk.move(bk.cyl("lbl", (x, y, z + h * 0.18), (x, y, z + h * 0.5), r * 1.03, lab, 12, cap=False), C)
    if cap: bk.move(bk.cyl("cap", (x, y, z + h), (x, y, z + h + 0.012), r * 0.4, cap, 10), C)

def stool(C, x, y, m_chrome, m_seat):
    bk.move(bk.cyl("stseat", (x, y, 0.70), (x, y, 0.76), 0.17, m_seat, 24), C)
    bk.move(bk.cyl("strim", (x, y, 0.68), (x, y, 0.70), 0.175, m_chrome, 24), C)
    bk.move(bk.cyl("stpole", (x, y, 0.03), (x, y, 0.68), 0.03, m_chrome, 12), C)
    bk.move(bk.cyl("stbase", (x, y, 0), (x, y, 0.03), 0.2, m_chrome, 24), C)
    bpy.ops.mesh.primitive_torus_add(major_radius=0.15, minor_radius=0.011, major_segments=24, minor_segments=6, location=(x, y, 0.28))
    o = bpy.context.object; o.data.materials.append(m_chrome); bk.move(o, C)

def table(C, x, y, m_marble, m_iron):
    bk.move(bk.cyl("ttop", (x, y, 0.72), (x, y, 0.75), 0.36, m_marble, 32), C)
    bk.move(bk.cyl("trim", (x, y, 0.705), (x, y, 0.72), 0.365, m_iron, 32), C)
    bk.move(bk.cyl("tpole", (x, y, 0.03), (x, y, 0.71), 0.035, m_iron, 12), C)
    bk.move(bk.cyl("tbase", (x, y, 0), (x, y, 0.035), 0.24, m_iron, 24), C)

def chair(C, x, y, yaw, m_wood, m_seat):
    obs = [bk.box("chseat", -0.2, -0.2, 0.43, 0.2, 0.2, 0.47, m_seat, bevel=0.01)]
    for (lx, ly) in [(-0.17, -0.17), (0.17, -0.17)]: obs.append(bk.cyl("chleg", (lx, ly, 0), (lx, ly, 0.43), 0.016, m_wood, 8))
    for (lx, ly) in [(-0.17, 0.17), (0.17, 0.17)]: obs.append(bk.cyl("chleg", (lx, ly, 0), (lx, ly + 0.03, 0.9), 0.016, m_wood, 8))
    for z in (0.66, 0.84): obs.append(bk.box("chslat", -0.18, 0.175, z, 0.18, 0.2, z + 0.07, m_wood, bevel=0.005))
    o = bk.join(obs, "chair"); o.location = (x, y, 0); o.rotation_euler = (0, 0, yaw); bk.move(o, C)

def ham(C, x, y, z, m_ham, m_fat, m_rope, sw=0.0):
    """a cured ham hanging from the rail: leg + hoof + rope + drip cone"""
    bpy.ops.mesh.primitive_uv_sphere_add(segments=16, ring_count=10, radius=1, location=(x, y, z - 0.42))
    o = bpy.context.object; o.scale = (0.105, 0.075, 0.26); o.rotation_euler = (sw, 0, random.uniform(-0.5, 0.5)); o.data.materials.append(m_ham)
    for p in o.data.polygons: p.use_smooth = True
    bk.move(o, C)
    bk.move(bk.cyl("hamshin", (x, y, z - 0.2), (x, y, z - 0.03), 0.022, m_fat, 8), C)
    bk.move(bk.cyl("hamrope", (x, y, z - 0.03), (x, y, z + 0.1), 0.004, m_rope, 5), C)
    bpy.ops.mesh.primitive_cone_add(vertices=12, radius1=0.035, radius2=0.004, depth=0.07, location=(x, y, z - 0.715), rotation=(math.pi, 0, 0))
    c = bpy.context.object; c.data.materials.append(m_rope); bk.move(c, C)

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

def build(sc):
    random.seed(11)
    C = bk.collection("bar")
    m_floor = bk.imgmat("barfloor", floor_png(), rough=0.42, bump=0.05, spec=0.5)
    m_tile = bk.imgmat("walltile", walltile_png(), rough=0.16, bump=0.12, spec=0.7)
    m_plaster = bk.imgmat("plaster", plaster_png(), rough=0.9, bump=0.05)
    m_ceil = bk.pbr("barceil", "#d8c9a4", rough=0.9, noise=0.12, nscale=2, bump=0.1, bscale=60)
    m_wood = bk.imgmat("barwood", wood_png(), rough=0.32, bump=0.02, spec=0.6)
    m_woodD = bk.imgmat("barwoodD", wood_png("bwood2", (0.22, 0.11, 0.06), (0.11, 0.05, 0.03), seed=9), rough=0.36, spec=0.6)
    m_marble = bk.imgmat("marble", marble_png(), rough=0.12, spec=0.7)
    m_brass = bk.pbr("barbrass", "#b98f3c", rough=0.22, metal=1.0, noise=0.1)
    m_chrome = bk.pbr("chrome", "#c8ccd0", rough=0.12, metal=1.0, noise=0.05)
    m_steel = bk.pbr("inox", "#9a9ea2", rough=0.3, metal=1.0, noise=0.12, bump=0.02)
    m_iron = bk.pbr("castiron", "#1b1b1e", rough=0.5, metal=0.7, noise=0.2)
    m_red = bk.pbr("vinylred", "#9a1f24", rough=0.35, noise=0.15, coat=0.3)
    m_black = bk.pbr("blackp", "#141416", rough=0.4)
    m_white = bk.pbr("whitep", "#eeeae0", rough=0.5, noise=0.05)
    m_paper = bk.pbr("napkin", "#f6f4ee", rough=0.9, noise=0.03)
    m_mirror = bk.pbr("mirror", "#c9cdd0", rough=0.03, metal=1.0, noise=0.0, bump=0.0)
    m_ham = bk.pbr("ham", "#4a1c12", rough=0.5, noise=0.4, nscale=3, bump=0.15, bscale=40, base2="#6e3520", coat=0.25)
    m_fat = bk.pbr("hamfat", "#c9a468", rough=0.5, noise=0.2)
    m_rope = bk.pbr("rope", "#e8e2d0", rough=0.8)
    m_glass = glass_mat("vitrine")
    T = 0.14
    # ------------- shell
    tplane("floor", X1 - X0, Y1 - Y0, (0, (Y0 + Y1) / 2, 0), (0, 0, 0), m_floor, C, reps=((X1 - X0) / 1.76, (Y1 - Y0) / 1.76))
    tplane("ceiling", X1 - X0, Y1 - Y0, (0, (Y0 + Y1) / 2, H), (math.pi, 0, 0), m_ceil, C)
    for y in np.arange(Y0 + 0.6, Y1, 1.15): bk.move(bk.box("beam", X0, y - 0.07, H - 0.16, X1, y + 0.07, H, m_woodD), C)
    def wall(name, a, b): bk.move(bk.box(name, *a, *b, m_plaster), C)
    # back wall with the kitchen doorway (x 3.0..3.8, z 0..2.1) -- bead curtain inside
    wall("wb1", (X0, Y1, 0), (3.0, Y1 + T, H)); wall("wb2", (3.8, Y1, 0), (X1, Y1 + T, H)); wall("wb3", (3.0, Y1, 2.1), (3.8, Y1 + T, H))
    bk.move(bk.box("kitchen", 2.6, Y1 + T, 0, 4.2, Y1 + 2.0, H, bk.emit("kitchenglow", "#ffd9a0", 0.8)), C)
    for k, x in enumerate(np.arange(3.02, 3.8, 0.04)):
        col = ["#c9373a", "#e9b93c", "#2f8a5a", "#3f6fc9", "#f2efe6"][k % 5]
        bk.move(bk.box("bead", x, Y1 + 0.02, 0.12 + 0.05 * (k % 3), x + 0.028, Y1 + 0.03, 2.1, bk.pbr(f"bead{k % 5}", col, rough=0.4)), C)
    for (a, b) in [((2.94, Y1 - 0.03, 0), (3.0, Y1 + 0.04, 2.16)), ((3.8, Y1 - 0.03, 0), (3.86, Y1 + 0.04, 2.16)), ((2.94, Y1 - 0.03, 2.1), (3.86, Y1 + 0.04, 2.16))]: bk.move(bk.box("kframe", *a, *b, m_woodD), C)
    # left wall (solid), right wall (solid)
    wall("wl", (X0 - T, Y0, 0), (X0, Y1, H)); wall("wr", (X1, Y0, 0), (X1 + T, Y1, H))
    # front wall: door (x -4.0..-3.0, z 0..2.2) and two windows (x -2.2..0.2 and 1.0..3.6, z 0.95..2.35)
    fw = [(-4.0, -3.0, 0.0, 2.2), (-2.2, 0.2, 0.95, 2.35), (1.0, 3.6, 0.95, 2.35)]
    xs = [X0, -4.0, -3.0, -2.2, 0.2, 1.0, 3.6, X1]
    for i in range(0, len(xs), 2): wall(f"wf{i}", (xs[i], Y0 - T, 0), (xs[i + 1], Y0, H))
    for (a, b, z0, z1) in fw:
        if z0 > 0: wall("wfs", (a, Y0 - T, 0), (b, Y0, z0))
        wall("wfh", (a, Y0 - T, z1), (b, Y0, H))
        for (p, q) in [((a - 0.06, Y0 - 0.05, z0 - (0.06 if z0 else 0)), (a, Y0 + 0.03, z1 + 0.06)), ((b, Y0 - 0.05, z0 - (0.06 if z0 else 0)), (b + 0.06, Y0 + 0.03, z1 + 0.06)),
                       ((a, Y0 - 0.05, z1), (b, Y0 + 0.03, z1 + 0.06)), (((a + b) / 2 - 0.025, Y0 - 0.04, z0), ((a + b) / 2 + 0.025, Y0 + 0.01, z1))]:
            bk.move(bk.box("wframe", *p, *q, m_woodD), C)
        if z0 > 0: bk.move(bk.box("wsill", a - 0.08, Y0 - 0.02, z0 - 0.05, b + 0.08, Y0 + 0.14, z0, m_marble, bevel=0.008), C)
        tplane("wglass", b - a, z1 - z0, ((a + b) / 2, Y0 - 0.04, (z0 + z1) / 2), (math.pi / 2, 0, 0), m_glass, C)
    # the street outside
    tplane("street", 26, 9.75, (0, Y0 - 7.0, 3.6), (math.pi / 2, 0, 0), bk.imgmat("streetglow", street_png(), emis_s=0.9, rough=1.0), C)
    bk.move(bk.plane("pavement", 30, 8, (0, Y0 - 4, -0.02), mat=bk.pbr("pavement", "#2a2c30", rough=0.5, noise=0.3)), C)
    light(C, "streetlamp", "SPOT", (-1.0, Y0 - 3.0, 4.2), 2600, (1.0, 0.62, 0.3), 0.25, spot=(100, 0.6), look=(-0.6, Y0 + 2.0, 0.6))
    # tiled dado (1.35 m) + rail on every wall, plaster above is the wall box itself
    D = 1.35; rep = lambda L: (L / 1.2, D / 1.2)
    def dado(a, b, wallk):
        L = abs(b - a); c = (a + b) / 2
        if wallk == "B": tplane("dado", L, D, (c, Y1 - 0.006, D / 2), (math.pi / 2, 0, 0), m_tile, C, reps=rep(L)); bk.move(bk.box("rail", a, Y1 - 0.045, D, b, Y1, D + 0.06, m_woodD), C)
        if wallk == "F": tplane("dado", L, D, (c, Y0 + 0.006, D / 2), (math.pi / 2, 0, math.pi), m_tile, C, reps=rep(L))
        if wallk == "L": tplane("dado", L, D, (X0 + 0.006, c, D / 2), (math.pi / 2, 0, math.pi / 2), m_tile, C, reps=rep(L)); bk.move(bk.box("rail", X0, a, D, X0 + 0.045, b, D + 0.06, m_woodD), C)
        if wallk == "R": tplane("dado", L, D, (X1 - 0.006, c, D / 2), (math.pi / 2, 0, -math.pi / 2), m_tile, C, reps=rep(L)); bk.move(bk.box("rail", X1 - 0.045, a, D, X1, b, D + 0.06, m_woodD), C)
    dado(X0, 2.94, "B"); dado(3.86, X1, "B"); dado(Y0, Y1, "L"); dado(Y0, Y1, "R")
    for (a, b) in [(X0, -4.06), (-2.94, -2.26), (0.26, 0.94), (3.66, X1)]: dado(a, b, "F")
    for (a, b, z0, z1) in fw[1:]: tplane("dado", b - a, 0.9, ((a + b) / 2, Y0 + 0.006, 0.45), (math.pi / 2, 0, math.pi), m_tile, C, reps=((b - a) / 1.2, 0.75))
    # ------------- the counter (x -3.3..2.6, y 0.9..1.5) with an L return to the back wall at x 2.0..2.6
    CX0, CX1, CY0, CY1, CH = -3.3, 2.6, 0.9, 1.5, 1.08
    bk.move(bk.box("counter", CX0, CY0 + 0.05, 0.1, CX1, CY1, CH, m_wood), C)
    bk.move(bk.box("counterL", 2.0, CY1, 0.1, CX1, Y1 - 0.6, CH, m_wood), C)
    bk.move(bk.box("plinth", CX0 - 0.0, CY0 + 0.1, 0, CX1, CY1, 0.1, m_black), C)
    bk.move(bk.box("ctop", CX0 - 0.06, CY0 - 0.06, CH, CX1 + 0.06, CY1 + 0.04, CH + 0.045, m_marble, bevel=0.012), C)
    bk.move(bk.box("ctopL", 1.96, CY1, CH, CX1 + 0.06, Y1 - 0.56, CH + 0.045, m_marble, bevel=0.012), C)
    for x in np.arange(CX0 + 0.05, CX1 - 0.3, 0.74):      # raised front panels
        bk.move(bk.box("panel", x, CY0 + 0.02, 0.2, x + 0.66, CY0 + 0.06, CH - 0.1, m_woodD, bevel=0.012), C)
        bk.move(bk.box("panelin", x + 0.07, CY0 + 0.005, 0.27, x + 0.59, CY0 + 0.03, CH - 0.17, m_wood, bevel=0.01), C)
    bk.move(bk.box("endpanel", CX0 - 0.03, CY0 + 0.05, 0.1, CX0, CY1, CH, m_woodD), C)
    bk.move(bk.cyl("footrail", (CX0 + 0.1, CY0 - 0.12, 0.2), (CX1 - 0.05, CY0 - 0.12, 0.2), 0.022, m_brass, 12), C)
    for x in np.arange(CX0 + 0.3, CX1, 1.1):
        bk.move(bk.cyl("railarm", (x, CY0 - 0.12, 0.2), (x, CY0 + 0.05, 0.2), 0.012, m_brass, 8), C); bk.move(bk.cyl("railleg", (x, CY0 - 0.12, 0), (x, CY0 - 0.12, 0.2), 0.012, m_brass, 8), C)
    for x in (-2.75, -1.95, -1.15, -0.35, 0.45, 1.25): stool(C, x, 0.42, m_chrome, m_red)
    # ------------- back bar (y 2.5..3.0)
    BY = 2.5
    bk.move(bk.box("backcab", -3.9, BY, 0, 2.8, Y1, 0.92, m_steel, bevel=0.004), C)
    for x in np.arange(-3.85, 2.7, 0.82):
        bk.move(bk.box("fridgedoor", x, BY - 0.02, 0.1, x + 0.76, BY, 0.86, m_steel, bevel=0.008), C)
        bk.move(bk.cyl("handle", (x + 0.68, BY - 0.045, 0.3), (x + 0.68, BY - 0.045, 0.7), 0.012, m_chrome, 8), C)
    bk.move(bk.box("backtop", -3.92, BY - 0.04, 0.92, 2.82, Y1, 0.96, m_marble, bevel=0.008), C)
    tplane("mirror", 5.6, 1.25, (-0.55, Y1 - 0.02, 1.78), (math.pi / 2, 0, 0), m_mirror, C)
    for (a, b) in [((-3.42, Y1 - 0.07, 1.1), (-3.35, Y1, 2.46)), ((2.25, Y1 - 0.07, 1.1), (2.32, Y1, 2.46)), ((-3.42, Y1 - 0.09, 2.4), (2.32, Y1, 2.56)), ((-0.6, Y1 - 0.06, 1.15), (-0.54, Y1, 2.4))]:
        bk.move(bk.box("mframe", *a, *b, m_woodD, bevel=0.006), C)
    bk.move(bk.box("cornice", -3.5, Y1 - 0.42, 2.5, 2.4, Y1, 2.6, m_woodD, bevel=0.01), C)
    gold = bk.pbr("trophy", "#c9a23c", rough=0.2, metal=1.0, noise=0.08); silver = bk.pbr("trophyS", "#c4c8cc", rough=0.2, metal=1.0, noise=0.08)
    for i, x in enumerate((-2.9, -2.2, -1.2, 0.3, 1.2, 1.9)):
        mt = gold if i % 2 == 0 else silver; hh = 0.22 + 0.06 * (i % 3)
        bk.move(bk.box("trbase", x - 0.06, Y1 - 0.26, 2.6, x + 0.06, Y1 - 0.14, 2.64, m_woodD), C)
        bk.move(bk.cyl("trstem", (x, Y1 - 0.2, 2.64), (x, Y1 - 0.2, 2.64 + hh * 0.45), 0.014, mt, 10), C)
        bpy.ops.mesh.primitive_cone_add(vertices=20, radius1=0.035, radius2=0.075, depth=hh * 0.55, location=(x, Y1 - 0.2, 2.64 + hh * 0.72)); o = bpy.context.object; o.data.materials.append(mt); bk.move(o, C)
        for p in o.data.polygons: p.use_smooth = True
    cols = [("#1f4a2a", 0.4), ("#5a2f12", 0.35), ("#d9d2b8", 0.25), ("#7a1820", 0.3), ("#16283a", 0.3), ("#b8862a", 0.3), ("#e8e4da", 0.2)]
    bm_ = [bk.pbr(f"btl{i}", c, rough=0.08, noise=0.05, spec=0.9, coat=0.6, bump=0.0) for i, (c, _) in enumerate(cols)]
    lm_ = [bk.pbr(f"lab{i}", c, rough=0.6, noise=0.05, bump=0.0) for i, c in enumerate(["#f2ead2", "#c9373a", "#e9c860", "#1d2a4a", "#f4f1ea", "#2f6a3a"])]
    cap_ = bk.pbr("capgold", "#c9a23c", rough=0.3, metal=1.0)
    for si, z in enumerate((1.3, 1.67, 2.04)):
        bk.move(bk.box("shelf", -3.34, Y1 - 0.26, z - 0.02, 2.24, Y1 - 0.03, z, m_glass if si else m_woodD), C)
        x = -3.25
        while x < 2.15:
            if -0.68 < x < -0.46: x += 0.1; continue
            r = random.uniform(0.034, 0.044); h = random.uniform(0.26, 0.33); k = random.randrange(len(bm_))
            bottle(C, x, Y1 - 0.14 + random.uniform(-0.03, 0.03), z, h, r, bm_[k], random.choice(lm_), cap_ if random.random() < 0.6 else None)
            x += r * 2 + random.uniform(0.012, 0.05)
    for x in np.arange(-3.2, 2.3, 0.55): light(C, "undercornice", "SPOT", (x, Y1 - 0.3, 2.49), 22, (1.0, 0.85, 0.62), 0.03, spot=(110, 0.7), look=(x, Y1 - 0.12, 1.3))
    # coffee machine
    cm = [bk.box("cmbody", -2.95, 2.52, 0.96, -2.05, 2.95, 1.42, m_chrome, bevel=0.02), bk.box("cmtop", -2.97, 2.5, 1.42, -2.03, 2.97, 1.46, m_red, bevel=0.01)]
    for x in (-2.7, -2.3): cm.append(bk.cyl("group", (x, 2.5, 1.18), (x, 2.5, 1.26), 0.045, m_chrome, 16)); cm.append(bk.cyl("porta", (x, 2.5, 1.17), (x, 2.34, 1.15), 0.014, m_black, 8))
    cm.append(bk.box("cmtray", -2.9, 2.4, 0.96, -2.1, 2.52, 0.985, m_steel))
    cm.append(bk.cyl("steam", (-2.08, 2.5, 1.3), (-2.0, 2.4, 1.05), 0.008, m_chrome, 6))
    for o in cm: bk.move(o, C)
    for k in range(10):
        x, y = -2.85 + (k % 5) * 0.17, 2.62 + (k // 5) * 0.17
        bk.move(bk.cyl("cup", (x, y, 1.46), (x, y, 1.52), 0.035, m_white, 12), C)
    # till, glasses rack, plates stack
    bk.move(bk.box("till", 1.15, 2.6, 0.96, 1.6, 2.95, 1.12, bk.pbr("tillc", "#d6cfbd", rough=0.45), bevel=0.012), C)
    t2 = bk.box("tilltop", 1.2, 2.72, 1.12, 1.55, 2.9, 1.3, bk.pbr("tillc2", "#c9c2b0", rough=0.45), bevel=0.012); bk.move(t2, C)
    bk.move(bk.box("tilldisp", 1.26, 2.715, 1.2, 1.49, 2.72, 1.27, bk.emit("tillglow", "#7dffb0", 1.5)), C)
    for k in range(18):
        x, y = -1.7 + (k % 6) * 0.085, 2.62 + (k // 6) * 0.085
        bk.move(bk.cyl("glass", (x, y, 0.96), (x, y, 1.08), 0.033, m_glass, 12, cap=False), C)
    for k in range(9): bk.move(bk.cyl("plate", (0.5, 2.75, 0.96 + k * 0.012), (0.5, 2.75, 0.97 + k * 0.012), 0.11, m_white, 20), C)
    # ------------- on the counter: beer taps, vitrine with tapas, napkin holders, toothpicks, ashtrays, olives
    tx = -0.65
    bk.move(bk.box("tapbase", tx - 0.16, CY1 - 0.34, CH + 0.045, tx + 0.16, CY1 - 0.1, CH + 0.075, m_steel), C)
    bk.move(bk.cyl("tapcol", (tx, CY1 - 0.2, CH + 0.07), (tx, CY1 - 0.2, CH + 0.5), 0.05, m_chrome, 20), C)
    bk.move(bk.box("taphead", tx - 0.17, CY1 - 0.25, CH + 0.44, tx + 0.17, CY1 - 0.15, CH + 0.54, m_chrome, bevel=0.02), C)
    for dx, col in ((-0.1, "#b8262c"), (0.1, "#1d2a4a")):
        bk.move(bk.cyl("spout", (tx + dx, CY1 - 0.25, CH + 0.47), (tx + dx, CY1 - 0.33, CH + 0.4), 0.012, m_chrome, 8), C)
        bk.move(bk.cyl("taphandle", (tx + dx, CY1 - 0.27, CH + 0.54), (tx + dx, CY1 - 0.3, CH + 0.72), 0.018, bk.pbr(f"tap{col}", col, rough=0.3, coat=0.4), 10), C)
    bk.move(bk.box("driptray", tx - 0.2, CY0 + 0.02, CH + 0.045, tx + 0.2, CY1 - 0.34, CH + 0.06, m_steel), C)
    vx0, vx1 = 0.75, 1.85
    bk.move(bk.box("vitbase", vx0, CY0 + 0.12, CH + 0.045, vx1, CY1 - 0.06, CH + 0.07, m_steel), C)
    for (a, b) in [((vx0, CY0 + 0.12, CH + 0.07), (vx1, CY0 + 0.125, CH + 0.36)), ((vx0, CY1 - 0.065, CH + 0.07), (vx1, CY1 - 0.06, CH + 0.36)), ((vx0, CY0 + 0.12, CH + 0.355), (vx1, CY1 - 0.06, CH + 0.36)),
                   ((vx0, CY0 + 0.12, CH + 0.07), (vx0 + 0.005, CY1 - 0.06, CH + 0.36)), ((vx1 - 0.005, CY0 + 0.12, CH + 0.07), (vx1, CY1 - 0.06, CH + 0.36))]:
        bk.move(bk.box("vitglass", *a, *b, m_glass), C)
    for (a, b) in [((vx0, CY0 + 0.11, CH + 0.35), (vx1, CY0 + 0.13, CH + 0.37)), ((vx0, CY1 - 0.07, CH + 0.35), (vx1, CY1 - 0.05, CH + 0.37))]: bk.move(bk.box("vitrim", *a, *b, m_chrome), C)
    m_tort = bk.pbr("tortilla", "#e2b33c", rough=0.6, noise=0.25, nscale=20, base2="#c98a2a"); m_croq = bk.pbr("croqueta", "#b9772a", rough=0.7, noise=0.3, nscale=30, bump=0.4, bscale=80)
    m_olive = bk.pbr("olive", "#5a6a22", rough=0.25, coat=0.5); m_tom = bk.pbr("pimiento", "#b8261c", rough=0.3, coat=0.4)
    for i, x in enumerate((0.93, 1.3, 1.67)):
        bk.move(bk.cyl("vplate", (x, 1.2, CH + 0.07), (x, 1.2, CH + 0.082), 0.14, m_white, 24), C)
        if i == 0: bk.move(bk.cyl("tortilla", (x, 1.2, CH + 0.082), (x, 1.2, CH + 0.125), 0.115, m_tort, 28), C)
        elif i == 1:
            for k in range(9):
                a = k * 0.7; bpy.ops.mesh.primitive_uv_sphere_add(segments=10, ring_count=6, radius=0.028, location=(x + 0.07 * math.cos(a) * (0.4 + 0.6 * (k % 2)), 1.2 + 0.07 * math.sin(a), CH + 0.105 + 0.02 * (k % 3 == 0)))
                o = bpy.context.object; o.scale = (1.5, 1, 0.9); o.rotation_euler = (0, 0, a); o.data.materials.append(m_croq); bk.move(o, C)
        else:
            for k in range(22):
                a = k * 2.4; r = 0.1 * math.sqrt((k + 0.5) / 22); bpy.ops.mesh.primitive_uv_sphere_add(segments=8, ring_count=5, radius=0.013, location=(x + r * math.cos(a), 1.2 + r * math.sin(a), CH + 0.094))
                o = bpy.context.object; o.data.materials.append(m_olive if k % 4 else m_tom); bk.move(o, C)
    for x in (-2.9, -1.5, 0.3, 2.25):       # napkin holder + toothpicks
        bk.move(bk.box("napholder", x - 0.07, 1.06, CH + 0.045, x + 0.07, 1.14, CH + 0.16, m_chrome, bevel=0.006), C)
        bk.move(bk.box("napkins", x - 0.06, 1.045, CH + 0.06, x + 0.06, 1.155, CH + 0.145, m_paper), C)
        bk.move(bk.cyl("picks", (x + 0.16, 1.1, CH + 0.045), (x + 0.16, 1.1, CH + 0.1), 0.02, m_white, 10), C)
    m_ash = bk.pbr("ashtray", "#6a7a8a", rough=0.1, coat=0.6, spec=0.9)
    for x in (-2.3, -0.1, 2.3): bk.move(bk.cyl("ashtray", (x, 1.0, CH + 0.045), (x, 1.0, CH + 0.07), 0.06, m_ash, 16), C)
    # newspaper on the counter end
    bk.move(bk.box("newspaper", -3.15, 1.0, CH + 0.045, -2.75, 1.3, CH + 0.058, bk.pbr("newsp", "#e9d9c0", rough=0.8, noise=0.1, nscale=30)), C)
    # ------------- hams, sausages and garlic hanging over the counter
    bk.move(bk.cyl("hamrail", (CX0 + 0.2, 1.15, 2.72), (1.9, 1.15, 2.72), 0.014, m_iron, 8), C)
    for x in np.arange(CX0 + 0.3, 1.9, 1.2): bk.move(bk.cyl("hamhanger", (x, 1.15, 2.72), (x, 1.15, H), 0.008, m_iron, 6), C)
    for x in np.arange(-2.9, -1.0, 0.36): ham(C, x, 1.15 + random.uniform(-0.02, 0.02), 2.62, m_ham, m_fat, m_rope, random.uniform(-0.05, 0.05))
    for x in np.arange(0.5, 1.8, 0.36): ham(C, x, 1.15 + random.uniform(-0.02, 0.02), 2.62, m_ham, m_fat, m_rope, random.uniform(-0.05, 0.05))
    m_chor = bk.pbr("chorizo", "#5e1410", rough=0.4, noise=0.35, nscale=30, coat=0.3, base2="#7a2a16")
    for x in (-0.55, -0.3, -0.05, 0.2):
        bpy.ops.mesh.primitive_torus_add(major_radius=0.042, minor_radius=0.012, major_segments=20, minor_segments=8, location=(x, 1.15, 2.47), rotation=(math.pi / 2, 0, random.uniform(0.9, 1.4)))
        o = bpy.context.object; o.scale = (1, 1, 2.9); o.data.materials.append(m_chor); bk.move(o, C)
        bk.move(bk.cyl("chstring", (x, 1.15, 2.6), (x, 1.15, 2.72), 0.003, m_rope, 4), C)
    m_garlic = bk.pbr("garlic", "#ece6d6", rough=0.6)
    for k in range(9):
        bpy.ops.mesh.primitive_uv_sphere_add(segments=8, ring_count=6, radius=0.03, location=(2.3 + 0.025 * math.sin(k * 2.4), 1.2 + 0.025 * math.cos(k * 2.4), 2.65 - k * 0.045)); o = bpy.context.object; o.data.materials.append(m_garlic); bk.move(o, C)
    # ------------- CRT TV on a bracket in the back-right corner
    cyaw, syaw = math.cos(TV_YAW), math.sin(TV_YAW)
    tv = [bk.box("tvbody", -0.4, -0.3, -0.32, 0.4, 0.3, 0.32, m_black, bevel=0.03), bk.box("tvbezel", -0.42, -0.33, -0.34, 0.42, -0.28, 0.34, bk.pbr("tvgrey", "#2a2b30", rough=0.4), bevel=0.02)]
    tvo = bk.join(tv, "tv"); tvo.location = TV_C; tvo.rotation_euler = (0, 0, TV_YAW); bk.move(tvo, C)
    scr = bk.box("tvscreen", -0.35, -0.334, -0.27, 0.35, -0.33, 0.27, bk.pbr("tvglass", "#0c1210", rough=0.06, spec=0.9)); scr.location = TV_C; scr.rotation_euler = (0, 0, TV_YAW); bk.move(scr, C)
    bk.move(bk.box("tvshelf", TV_C[0] - 0.5, TV_C[1] - 0.45, TV_C[2] - 0.38, X1, Y1, TV_C[2] - 0.34, m_woodD), C)
    bk.move(bk.cyl("tvbrace", (TV_C[0], TV_C[1], TV_C[2] - 0.36), (X1 - 0.02, Y1 - 0.02, TV_C[2] - 0.9), 0.015, m_iron, 8), C)
    # ------------- slot machine on the right wall, cigarette machine next to it
    sx0, sy0 = 3.82, -2.3
    bk.move(bk.box("slotbody", sx0, sy0, 0, X1 - 0.02, sy0 + 0.66, 1.78, bk.pbr("slotc", "#3a1220", rough=0.35, coat=0.3), bevel=0.02), C)
    tplane("slotface", 0.6, 1.5, (sx0 - 0.004, sy0 + 0.33, 0.98), (math.pi / 2, 0, -math.pi / 2), bk.imgmat("slotglow", slot_png(), emis_s=1.6, rough=0.2), C)
    bk.move(bk.cyl("slotarm", (sx0 + 0.2, sy0 - 0.03, 0.9), (sx0 + 0.2, sy0 - 0.03, 1.3), 0.012, m_chrome, 8), C)
    bpy.ops.mesh.primitive_uv_sphere_add(segments=12, ring_count=8, radius=0.04, location=(sx0 + 0.2, sy0 - 0.03, 1.32)); o = bpy.context.object; o.data.materials.append(m_red); bk.move(o, C)
    light(C, "slotlight", "POINT", (sx0 - 0.5, sy0 + 0.33, 1.2), 28, (1.0, 0.45, 0.5), 0.2)
    bk.move(bk.box("cigmachine", 3.9, -1.3, 0, X1 - 0.02, -0.6, 1.55, bk.pbr("cigc", "#4a3a2a", rough=0.4, noise=0.2), bevel=0.015), C)
    for k in range(8): bk.move(bk.box("cigbtn", 3.89, -1.24 + k * 0.08, 1.12, 3.9, -1.19 + k * 0.08, 1.32, bk.pbr(f"cig{k % 4}", ["#c9373a", "#f2efe6", "#1d2a6a", "#e9b93c"][k % 4], rough=0.4)), C)
    # ------------- tables + chairs in the front half
    m_seat = bk.pbr("chairseat", "#7a5a34", rough=0.6, noise=0.2, bump=0.2, bscale=60)
    for (x, y) in [(-2.6, -2.1), (0.2, -2.7), (2.3, -1.9)]:
        table(C, x, y, m_marble, m_iron)
        for k in range(3):
            a = k * 2.1 + x; chair(C, x + 0.62 * math.cos(a), y + 0.62 * math.sin(a), a - math.pi / 2, m_woodD, m_seat)
        bk.move(bk.cyl("tash", (x + 0.12, y - 0.1, 0.75), (x + 0.12, y - 0.1, 0.77), 0.055, m_ash, 16), C)
        bk.move(bk.box("tnap", x - 0.2, y + 0.02, 0.75, x - 0.08, y + 0.1, 0.86, m_chrome, bevel=0.005), C)
    # ------------- walls: scarves, framed photos, calendar, chalkboard, clock, coat hooks, beer crates
    blau = stripes_png("blaugrana", [(0.52, 0.02, 0.16), (0.02, 0.16, 0.48)], 8)
    sen = stripes_png("senyera", [(0.86, 0.66, 0.06), (0.72, 0.06, 0.06)], 9, horiz=True)
    m_blau = bk.imgmat("scarfblau", blau, rough=0.95, bump=0.1); m_sen = bk.imgmat("flagsen", sen, rough=0.95, bump=0.1)
    tplane("scarf0", 1.9, 0.24, (-0.5, Y1 - 0.012, 2.86), (math.pi / 2, 0, 0), m_blau, C, reps=(4, 1))
    tplane("scarf1", 1.5, 0.22, (X1 - 0.012, 0.6, 2.45), (math.pi / 2, 0, -math.pi / 2), m_blau, C, reps=(3, 1))
    tplane("scarf2", 1.4, 0.2, (X0 + 0.012, -1.2, 2.5), (math.pi / 2, 0, math.pi / 2), m_blau, C, reps=(3, 1))
    tplane("flag", 1.1, 0.7, (X0 + 0.012, 1.4, 2.2), (math.pi / 2, 0, math.pi / 2), m_sen, C)
    k = 0
    for (wallk, c, z, w, h) in [("R", -3.0, 1.95, 0.5, 0.62), ("R", -0.05, 1.9, 0.6, 0.45), ("R", 1.3, 1.85, 0.42, 0.52), ("L", -2.6, 1.85, 0.5, 0.62), ("L", -0.2, 1.95, 0.62, 0.46), ("L", 0.6, 1.8, 0.4, 0.5),
                            ("L", 2.4, 1.9, 0.45, 0.56), ("B", -4.05, 1.95, 0.5, 0.62), ("B", 4.2, 1.9, 0.42, 0.52), ("F", -2.6, 2.72, 0.5, 0.3), ("F", 0.6, 1.9, 0.5, 0.62)]:
        pm = bk.imgmat(f"poster{k}", poster_png(k), rough=0.5); k += 1
        if wallk == "R": tplane("pic", w, h, (X1 - 0.02, c, z), (math.pi / 2, 0, -math.pi / 2), pm, C); bk.move(bk.box("picframe", X1 - 0.018, c - w / 2 - 0.03, z - h / 2 - 0.03, X1, c + w / 2 + 0.03, z + h / 2 + 0.03, m_woodD), C)
        if wallk == "L": tplane("pic", w, h, (X0 + 0.02, c, z), (math.pi / 2, 0, math.pi / 2), pm, C); bk.move(bk.box("picframe", X0, c - w / 2 - 0.03, z - h / 2 - 0.03, X0 + 0.018, c + w / 2 + 0.03, z + h / 2 + 0.03, m_woodD), C)
        if wallk == "B": tplane("pic", w, h, (c, Y1 - 0.02, z), (math.pi / 2, 0, 0), pm, C); bk.move(bk.box("picframe", c - w / 2 - 0.03, Y1 - 0.018, z - h / 2 - 0.03, c + w / 2 + 0.03, Y1, z + h / 2 + 0.03, m_woodD), C)
        if wallk == "F": tplane("pic", w, h, (c, Y0 + 0.02, z), (math.pi / 2, 0, math.pi), pm, C); bk.move(bk.box("picframe", c - w / 2 - 0.03, Y0, z - h / 2 - 0.03, c + w / 2 + 0.03, Y0 + 0.018, z + h / 2 + 0.03, m_woodD), C)
    tplane("chalkboard", 0.62, 0.92, (X0 + 0.03, 2.35, 1.95), (math.pi / 2, 0, math.pi / 2), bk.imgmat("chalk", chalk_png(), rough=0.9), C)
    bk.move(bk.box("chalkframe", X0, 2.0, 1.45, X0 + 0.025, 2.7, 2.45, m_wood), C)
    bk.move(bk.cyl("clock", (-4.1, Y1 - 0.03, 2.62), (-4.1, Y1, 2.62), 0.17, m_white, 32), C)
    bpy.ops.mesh.primitive_torus_add(major_radius=0.17, minor_radius=0.015, major_segments=32, minor_segments=6, location=(-4.1, Y1 - 0.03, 2.62), rotation=(math.pi / 2, 0, 0)); o = bpy.context.object; o.data.materials.append(m_black); bk.move(o, C)
    for (a, L) in ((0.6, 0.11), (-1.9, 0.08)): bk.move(bk.cyl("hand", (-4.1, Y1 - 0.045, 2.62), (-4.1 + L * math.sin(a), Y1 - 0.045, 2.62 + L * math.cos(a)), 0.006, m_black, 5), C)
    for kx, col in enumerate(["#c9373a", "#e9b93c", "#c9373a", "#2f6a3a"]):
        z = (kx // 2) * 0.3; x = -4.42 + (kx % 2) * 0.0
        bk.move(bk.box("crate", X0 + 0.05, 2.9 - 0.42 - (kx % 2) * 0.45, z, X0 + 0.36 + 0.0, 2.9 - (kx % 2) * 0.45, z + 0.28, bk.pbr(f"crate{col}", col, rough=0.5, noise=0.15), bevel=0.01), C)
    for kx in range(5): bk.move(bk.cyl("hook", (X0 + 0.01, -3.2 + kx * 0.18, 1.75), (X0 + 0.07, -3.2 + kx * 0.18, 1.78), 0.008, m_brass, 6), C)
    # door: wooden with a glass pane (shut)
    bk.move(bk.box("doorleaf", -3.98, Y0 - 0.03, 0.02, -3.02, Y0 + 0.02, 0.95, m_woodD, bevel=0.01), C)
    bk.move(bk.cyl("doorhandle", (-3.15, Y0 + 0.06, 0.95), (-3.15, Y0 + 0.06, 1.3), 0.014, m_brass, 8), C)
    # ------------- futbolin (table football) by the front wall, neon mug in the window, umbrella stand, ice-cream chest
    fx, fy = 2.3, -3.25
    bk.move(bk.box("futbody", fx - 0.7, fy - 0.38, 0.62, fx + 0.7, fy + 0.38, 0.9, m_wood, bevel=0.01), C)
    bk.move(bk.box("futpitch", fx - 0.64, fy - 0.32, 0.86, fx + 0.64, fy + 0.32, 0.875, bk.pbr("futgreen", "#2f7a3a", rough=0.6, noise=0.1)), C)
    for (lx, ly) in [(-0.62, -0.3), (0.62, -0.3), (-0.62, 0.3), (0.62, 0.3)]: bk.move(bk.box("futleg", fx + lx - 0.04, fy + ly - 0.04, 0, fx + lx + 0.04, fy + ly + 0.04, 0.62, m_woodD), C)
    for i, dx in enumerate(np.linspace(-0.52, 0.52, 8)):
        bk.move(bk.cyl("futrod", (fx + dx, fy - 0.6, 0.98), (fx + dx, fy + 0.6, 0.98), 0.008, m_chrome, 8), C)
        bk.move(bk.cyl("futgrip", (fx + dx, fy + (0.6 if i % 2 else -0.6), 0.98), (fx + dx, fy + (0.74 if i % 2 else -0.74), 0.98), 0.018, m_black, 8), C)
        mt = bk.pbr("futA", "#a51d2a", rough=0.4) if i in (0, 1, 3, 5) else bk.pbr("futB", "#f2efe6", rough=0.4)
        for dy in ((0,) if i in (0, 7) else (-0.16, 0.16) if i in (1, 6) else (-0.2, 0, 0.2)):
            bk.move(bk.box("futman", fx + dx - 0.015, fy + dy - 0.02, 0.89, fx + dx + 0.015, fy + dy + 0.02, 1.02, mt, bevel=0.006), C)
    neon = bk.emit("neonglow", "#ff3a6a", 12.0); nx, nz = -1.0, 1.75
    for (a, b) in [((nx - 0.16, nz - 0.22), (nx + 0.12, nz - 0.22)), ((nx - 0.16, nz + 0.18), (nx + 0.12, nz + 0.18)), ((nx - 0.16, nz - 0.22), (nx - 0.16, nz + 0.18)), ((nx + 0.12, nz - 0.22), (nx + 0.12, nz + 0.18))]:
        bk.move(bk.cyl("neon", (a[0], Y0 + 0.08, a[1]), (b[0], Y0 + 0.08, b[1]), 0.012, neon, 8), C)
    bpy.ops.mesh.primitive_torus_add(major_radius=0.1, minor_radius=0.012, major_segments=20, minor_segments=6, location=(nx + 0.14, Y0 + 0.08, nz - 0.02), rotation=(math.pi / 2, 0, 0)); o = bpy.context.object; o.data.materials.append(neon); bk.move(o, C)
    neon2 = bk.emit("neonglowW", "#fff0c0", 10.0)
    for k in range(3):
        bpy.ops.mesh.primitive_torus_add(major_radius=0.055, minor_radius=0.012, major_segments=16, minor_segments=6, location=(nx - 0.11 + k * 0.09, Y0 + 0.08, nz + 0.25), rotation=(math.pi / 2, 0, 0)); o = bpy.context.object; o.data.materials.append(neon2); bk.move(o, C)
    light(C, "neonL", "POINT", (nx, Y0 + 0.4, nz), 45, (1.0, 0.25, 0.45), 0.15)
    bk.move(bk.cyl("umbstand", (-2.7, Y0 + 0.25, 0), (-2.7, Y0 + 0.25, 0.5), 0.12, m_brass, 16, cap=False), C)
    for k, col in enumerate(["#1d2a4a", "#7a1820", "#2a2a2e"]): bk.move(bk.cyl("umbrella", (-2.7 + 0.04 * k - 0.04, Y0 + 0.25, 0.05), (-2.62 + 0.06 * k - 0.1, Y0 + 0.3, 0.95), 0.02, bk.pbr(f"umb{k}", col, rough=0.6), 8), C)
    bk.move(bk.box("icechest", 0.3, Y0 + 0.08, 0, 0.9, Y0 + 0.62, 0.86, m_white, bevel=0.02), C)
    bk.move(bk.box("icelid", 0.3, Y0 + 0.08, 0.86, 0.9, Y0 + 0.62, 0.9, bk.pbr("icelid", "#3f8fc9", rough=0.3, coat=0.4), bevel=0.01), C)
    # ------------- floor litter by the foot rail (napkins, a few olive stones)
    for k in range(70):
        x = random.uniform(CX0, CX1); y = CY0 - random.uniform(0.05, 0.75) ** 1.0; s = random.uniform(0.035, 0.06)
        bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=1, radius=s, location=(x, y, s * 0.3)); o = bpy.context.object
        o.scale = (1, random.uniform(0.6, 1), 0.35); o.rotation_euler = (random.uniform(-0.4, 0.4), random.uniform(-0.4, 0.4), random.uniform(0, 3)); o.data.materials.append(m_paper); bk.move(o, C)
    # ------------- ceiling: two fans, fluorescent tubes, pendant lamps over the counter
    for (x, y) in [(-1.8, -1.6), (1.9, -1.4)]:
        bk.move(bk.cyl("fanrod", (x, y, H - 0.4), (x, y, H), 0.015, m_brass, 8), C); bk.move(bk.cyl("fanhub", (x, y, H - 0.5), (x, y, H - 0.38), 0.09, m_brass, 16), C)
        for k in range(4):
            b = bk.box("fanblade", 0.1, -0.07, -0.006, 0.72, 0.07, 0.006, m_woodD, bevel=0.004); b.location = (x, y, H - 0.44); b.rotation_euler = (0.18, 0, k * math.pi / 2 + 0.5 * x); bk.move(b, C)
    tube = bk.emit("tubeglow", "#f2f6ff", 9.0)
    for (x, y) in [(-2.2, -2.9), (2.0, -2.9), (-0.2, -0.6)]:
        bk.move(bk.box("tubebase", x - 0.65, y - 0.06, H - 0.2, x + 0.65, y + 0.06, H - 0.16, m_white), C)
        bk.move(bk.cyl("tube", (x - 0.6, y, H - 0.225), (x + 0.6, y, H - 0.225), 0.018, tube, 8), C)
        light(C, "tubeL", "AREA", (x, y, H - 0.26), 120, (0.93, 0.96, 1.0), 1.2, size_y=0.12)
    m_shade = bk.pbr("enamel", "#1f4a34", rough=0.25, coat=0.6)
    for x in (-2.6, -1.2, 0.2, 1.6):
        bk.move(bk.cyl("pcord", (x, 0.95, 2.25), (x, 0.95, H), 0.006, m_black, 5), C)
        bpy.ops.mesh.primitive_cone_add(vertices=24, radius1=0.2, radius2=0.05, depth=0.16, location=(x, 0.95, 2.2)); o = bpy.context.object; o.data.materials.append(m_shade); bk.move(o, C)
        bpy.ops.mesh.primitive_uv_sphere_add(segments=12, ring_count=8, radius=0.045, location=(x, 0.95, 2.14)); o = bpy.context.object; o.data.materials.append(bk.emit("bulbglow", "#ffd9a0", 14.0)); bk.move(o, C)
        light(C, "pendant", "SPOT", (x, 0.95, 2.1), 420, (1.0, 0.82, 0.58), 0.05, spot=(125, 0.5), look=(x, 0.95, 0))
    light(C, "backbarfill", "AREA", (-0.5, 2.0, 2.9), 260, (1.0, 0.86, 0.66), 2.5, rot=(0, 0, 0), size_y=0.8)
    light(C, "roomfill", "AREA", (0, -1.8, H - 0.1), 150, (1.0, 0.9, 0.76), 5.0, rot=(0, 0, 0), size_y=3.0)
    for mm in bpy.data.materials:
        if "glow" in mm.name:
            try: mm.cycles.emission_sampling = "NONE"
            except Exception: pass
    w = bpy.data.worlds.new("barworld"); sc.world = w
    try: w.use_nodes = True
    except Exception: pass
    bg = w.node_tree.nodes.get("Background")
    if bg: bg.inputs[0].default_value = (0.01, 0.014, 0.03, 1)

if __name__ == "__main__":
    sc = bk.reset(); build(sc); bk.setup_render(sc)
    bpy.ops.wm.save_as_mainfile(filepath="/home/user/coch/sets/bar.blend")
    print("TVSCREEN", TV_C[0] + math.sin(TV_YAW) * 0.346, TV_C[1] - math.cos(TV_YAW) * 0.346, TV_C[2])
    print("SAVED")
