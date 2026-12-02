# The corner of the big stadium at night (2002): mown pitch with its lines, corner flag, a goal, static advertising
# boards, perimeter track, a curved two-tier stand full of home fans with banners on the balcony, roof with floodlight
# banks. Z-up metres. The corner flag is the origin; the pitch is x >= 0, y >= 0 (touchline along +x, goal line along +y).
# The stand is an arc centred at CC seen from the pitch; everything is built only where the cameras look (the corner).
import bpy, bmesh, math, random, glob, os, sys
import numpy as np
from mathutils import Vector
sys.path.insert(0, "/home/user/coch")
import bk
from bk import hexc

CC = (22.0, 22.0)          # centre of the stand arc
R0 = 34.6                  # front wall radius (3.5 m behind the corner flag)
A0, A1 = math.radians(225 - 66), math.radians(225 + 66)
ROWS, RD, RH, Z0 = 18, 0.8, 0.46, 1.25          # lower tier
UROWS, URD, URH = 10, 0.76, 0.62                # upper tier

def grass_png():
    """mowing stripes (8 bands across the tile) with soft low-frequency variation; fine detail is added in the shader"""
    N = 1024; y, x = np.mgrid[0:N, 0:N] / N
    band = (np.floor(x * 8) % 2)
    edge = np.abs(((x * 8) % 1) - 0.5) * 2
    f = bk.fbm(N, N, 5, seed=3, base=24)
    g1 = np.array([0.20, 0.52, 0.10]); g2 = np.array([0.135, 0.40, 0.075])
    col = g1 * (1 - band[..., None]) + g2 * band[..., None]
    col = col * (0.95 + 0.10 * f[..., None]) * (0.97 + 0.03 * edge[..., None])
    return bk.save_png(np.clip(col, 0, 1), "grass")

def grassdetail_png():
    """turf close-up (tile = 3 m): short blade streaks in several directions + clumps; mean 0.5 (multiplied x2 in the shader).
    Streaks are made by shearing rows with wrap-around (no rotation, so no dark corners) and blurring along the blades."""
    N = 2048; rs = np.random.RandomState(8); acc = np.zeros((N, N), np.float32); rows = np.arange(N)
    for (deg, ln) in [(80, 13), (100, 13), (62, 9), (118, 9), (90, 17)]:
        w = rs.rand(N, N).astype(np.float32); sh = np.round(rows * math.tan(math.radians(deg - 90))).astype(int)
        a = np.stack([np.roll(w[i], sh[i]) for i in range(N)])
        a = sum(np.roll(a, k, axis=0) for k in range(-(ln // 2), ln // 2 + 1)) / ln
        a = np.stack([np.roll(a[i], -sh[i]) for i in range(N)])
        acc += (a - a.mean()) / (a.std() + 1e-6)
    acc /= 5 ** 0.5
    clump = bk.fbm(N, N, 5, seed=13, base=12); clump = (clump - clump.mean()) / clump.std()
    v = np.clip(0.5 + 0.10 * acc + 0.025 * clump, 0, 1)
    col = np.dstack([v * 1.02, v, v * 0.9])
    return bk.save_png(np.clip(col, 0, 1), "grassdetail2")

def grass_mat():
    m, nt, out = bk._nodes("grass")
    bs = nt.nodes.new("ShaderNodeBsdfPrincipled"); bs.inputs["Roughness"].default_value = 0.7; bs.inputs["Specular IOR Level"].default_value = 0.3
    tx = nt.nodes.new("ShaderNodeTexImage"); tx.image = bpy.data.images.load(grass_png(), check_existing=True)
    td = nt.nodes.new("ShaderNodeTexImage"); td.image = bpy.data.images.load(grassdetail_png(), check_existing=True)
    uv = nt.nodes.new("ShaderNodeUVMap"); bk._link(nt, uv.outputs["UV"], tx.inputs["Vector"])
    mp = nt.nodes.new("ShaderNodeMapping"); mp.inputs["Scale"].default_value = (44 / 3.0, 44 / 3.0, 1); bk._link(nt, uv.outputs["UV"], mp.inputs["Vector"]); bk._link(nt, mp.outputs["Vector"], td.inputs["Vector"])
    mx = nt.nodes.new("ShaderNodeMix"); mx.data_type = "RGBA"; mx.blend_type = "MULTIPLY"; mx.inputs["Factor"].default_value = 1.0
    bk._link(nt, tx.outputs["Color"], mx.inputs[6]); bk._link(nt, td.outputs["Color"], mx.inputs[7])
    sc_ = nt.nodes.new("ShaderNodeVectorMath"); sc_.operation = "SCALE"; sc_.inputs["Scale"].default_value = 2.0; bk._link(nt, mx.outputs[2], sc_.inputs[0])
    bk._link(nt, sc_.outputs["Vector"], bs.inputs["Base Color"])
    bp = nt.nodes.new("ShaderNodeBump"); bp.inputs["Strength"].default_value = 0.9; bp.inputs["Distance"].default_value = 0.03
    bk._link(nt, td.outputs["Color"], bp.inputs["Height"]); bk._link(nt, bp.outputs["Normal"], bs.inputs["Normal"])
    bk._link(nt, bs.outputs["BSDF"], out.inputs["Surface"]); return m

def boards_png():
    """a strip of static advertising boards: emblem + bars that read as brand names, no words"""
    from PIL import Image, ImageDraw
    path = f"{bk.TEX}/boards2.png"
    if os.path.exists(path): return path
    n = 12; PW, Hh = 1024, 192; W = PW * n; im = Image.new("RGB", (W, Hh), (240, 240, 240)); d = ImageDraw.Draw(im); rs = random.Random(5)
    pal = [((226, 226, 220), (170, 28, 40)), ((22, 46, 120), (236, 236, 232)), ((226, 186, 34), (24, 24, 34)), ((170, 28, 40), (236, 236, 232)), ((22, 96, 56), (236, 222, 120)), ((232, 232, 228), (22, 46, 120)),
           ((24, 24, 30), (226, 186, 34)), ((236, 236, 232), (22, 96, 56))]
    for k in range(n):
        bg, fg = pal[k % len(pal)]; x0 = k * PW; d.rectangle([x0, 0, x0 + PW - 1, Hh], fill=bg)
        ex = x0 + rs.randint(70, 130); kind = k % 4
        if kind == 0: d.ellipse([ex - 56, 40, ex + 56, 152], fill=fg); d.ellipse([ex - 30, 66, ex + 30, 126], fill=bg)
        elif kind == 1: d.polygon([(ex - 60, 150), (ex, 40), (ex + 60, 150)], fill=fg)
        elif kind == 2: d.rectangle([ex - 54, 44, ex + 54, 148], fill=fg); d.rectangle([ex - 54, 86, ex + 54, 106], fill=bg)
        else: d.polygon([(ex - 58, 96), (ex, 38), (ex + 58, 96), (ex, 154)], fill=fg)
        x = ex + 110
        while x < x0 + PW - 90:      # "letters": blocks of varying width on one baseline
            w = rs.randint(34, 74); t = rs.choice([0, 1, 2])
            if t == 0: d.rectangle([x, 58, x + w, 134], fill=fg)
            elif t == 1: d.ellipse([x, 58, x + 76, 134], fill=fg); d.ellipse([x + 22, 80, x + 54, 112], fill=bg); w = 76
            else: d.rectangle([x, 58, x + w, 82], fill=fg); d.rectangle([x, 58, x + 22, 134], fill=fg); d.rectangle([x, 110, x + w, 134], fill=fg)
            x += w + rs.randint(14, 26)
            if rs.random() < 0.18: x += 40
        d.rectangle([x0, 0, x0 + PW - 1, 7], fill=fg); d.rectangle([x0, Hh - 8, x0 + PW - 1, Hh], fill=fg)
        d.rectangle([x0, 0, x0 + 9, Hh], fill=(40, 40, 46)); d.rectangle([x0 + PW - 10, 0, x0 + PW - 1, Hh], fill=(40, 40, 46))
    im.save(path); return path

def net_png():
    N = 512; y, x = np.mgrid[0:N, 0:N] / N * 16
    d = np.minimum(np.abs((x % 1) - 0.5), np.abs((y % 1) - 0.5))
    a = (d > 0.44).astype(float)
    return bk.save_png(np.dstack([a * 0 + 0.92, a * 0 + 0.92, a * 0 + 0.92, a]), "net")

def stripes_png(name, cols, n=8, horiz=False, N=256):
    a = np.zeros((N, N, 3)); w = N // n
    for k in range(n):
        if horiz: a[k * w:(k + 1) * w, :] = cols[k % len(cols)]
        else: a[:, k * w:(k + 1) * w] = cols[k % len(cols)]
    f = bk.fbm(N, N, 4, seed=7, base=32)[..., None]
    return bk.save_png(np.clip(a * (0.9 + 0.2 * f), 0, 1), name)

def P(r, t, z=0.0): return (CC[0] + r * math.cos(t), CC[1] + r * math.sin(t), z)

def arc_strip(name, r0, z0, r1, z1, mat, a0=A0, a1=A1, n=96, reps=1.0):
    bm = bmesh.new(); uv = bm.loops.layers.uv.new(); ts_ = np.linspace(a0, a1, n + 1)
    for i in range(n):
        t0, t1 = ts_[i], ts_[i + 1]
        vs = [bm.verts.new(P(r0, t0, z0)), bm.verts.new(P(r0, t1, z0)), bm.verts.new(P(r1, t1, z1)), bm.verts.new(P(r1, t0, z1))]
        f = bm.faces.new(vs)
        for l, (u, v) in zip(f.loops, [(i / n * reps, 0), ((i + 1) / n * reps, 0), ((i + 1) / n * reps, 1), (i / n * reps, 1)]): l[uv].uv = (u, v)
    return bk.obj_from_bm(name, bm, mat)

def light(C, name, kind, loc, energy, color=(1, 1, 1), size=0.5, look=None, spot=None, size_y=None):
    ld = bpy.data.lights.new(name, kind); ld.energy = energy; ld.color = color
    if kind == "AREA":
        ld.size = size
        if size_y: ld.shape = "RECTANGLE"; ld.size_y = size_y
    else: ld.shadow_soft_size = size
    if kind == "SPOT" and spot: ld.spot_size = math.radians(spot[0]); ld.spot_blend = spot[1]
    ob = bpy.data.objects.new(name, ld); C.objects.link(ob); ob.location = loc
    if look: ob.rotation_mode = "QUATERNION"; ob.rotation_quaternion = (Vector(look) - Vector(loc)).to_track_quat("-Z", "Y")
    return ob

def build(sc):
    random.seed(6)
    C = bk.collection("stadium"); CL = bk.collection("litter")
    m_grass = grass_mat()
    m_line = bk.pbr("chalkline", "#d4d9cc", rough=0.9, noise=0.3, nscale=60, bump=0.5, bscale=400)
    m_conc = bk.pbr("sconcrete", "#55524c", rough=0.85, noise=0.3, nscale=3.0, bump=0.25, bscale=30)
    m_track = bk.pbr("track", "#5a2a22", rough=0.8, noise=0.25, nscale=30, bump=0.2, bscale=200, base2="#4a221c")
    m_wall = bk.pbr("frontwall", "#1d3a7a", rough=0.5, noise=0.15, nscale=4, coat=0.2)
    m_rail = bk.pbr("yrail", "#e2b21c", rough=0.4, metal=0.3)
    m_seatA = bk.pbr("sseatA", "#1f3f8a", rough=0.4, noise=0.15, coat=0.4)
    m_seatB = bk.pbr("sseatB", "#8a1f36", rough=0.4, noise=0.15, coat=0.4)
    m_white = bk.pbr("goalwhite", "#f0f0ec", rough=0.35, noise=0.04)
    m_dark = bk.pbr("sfascia", "#141822", rough=0.5, noise=0.1, detail=3)
    m_steel = bk.pbr("ssteel", "#3b424e", rough=0.5, metal=0.6, noise=0.2, detail=3)
    # ------------- pitch
    g = bk.plane("pitch", 150, 150, (30, 30, 0), mat=m_grass)
    for l in g.data.uv_layers.active.data: l.uv = (l.uv[0] * 150 / 44, l.uv[1] * 150 / 44)
    bk.move(g, C)
    LW = 0.12; z = 0.006
    def line(x0, y0, x1, y1): bk.move(bk.box("line", min(x0, x1) - (LW / 2 if x0 == x1 else 0), min(y0, y1) - (LW / 2 if y0 == y1 else 0), 0.0, max(x0, x1) + (LW / 2 if x0 == x1 else 0), max(y0, y1) + (LW / 2 if y0 == y1 else 0), z, m_line), C)
    line(0, 0, 70, 0); z = 0.007; line(0, 0, 0, 68); z = 0.006
    line(0, 13.84, 16.5, 13.84); line(16.5, 13.84, 16.5, 54.16); line(0, 54.16, 16.5, 54.16)
    line(0, 24.84, 5.5, 24.84); line(5.5, 24.84, 5.5, 43.16); line(0, 43.16, 5.5, 43.16)
    bm = bmesh.new(); n = 24; z = 0.008
    for i in range(n):
        t0, t1 = i / n * math.pi / 2, (i + 1) / n * math.pi / 2
        bm.faces.new([bm.verts.new(((1 - LW / 2) * math.cos(t0), (1 - LW / 2) * math.sin(t0), z)), bm.verts.new(((1 + LW / 2) * math.cos(t0), (1 + LW / 2) * math.sin(t0), z)),
                      bm.verts.new(((1 + LW / 2) * math.cos(t1), (1 + LW / 2) * math.sin(t1), z)), bm.verts.new(((1 - LW / 2) * math.cos(t1), (1 - LW / 2) * math.sin(t1), z))])
    bk.move(bk.obj_from_bm("cornerarc", bm, m_line), C)
    # corner flag
    bk.move(bk.cyl("flagpole", (0, 0, 0), (0, 0, 1.55), 0.016, bk.pbr("poleyellow", "#e9c21c", rough=0.4), 10), C)
    bm = bmesh.new(); f = bm.faces.new([bm.verts.new((0.012, 0, 1.52)), bm.verts.new((0.012, 0, 1.14)), bm.verts.new((0.5, 0.06, 1.3))]); uvl = bm.loops.layers.uv.new()
    fl = bk.obj_from_bm("cornerflag", bm, bk.pbr("flagred", "#c9202a", rough=0.8, noise=0.1)); fl.rotation_euler = (0, 0, math.radians(215)); bk.move(fl, C)
    # goal (x = 0, y 30.34..37.66) with a net
    gy0, gy1, gh = 30.34, 37.66, 2.44
    for y in (gy0, gy1): bk.move(bk.cyl("post", (0, y, 0), (0, y, gh), 0.06, m_white, 16), C)
    bk.move(bk.cyl("crossbar", (0, gy0, gh), (0, gy1, gh), 0.06, m_white, 16), C)
    m_net = bk.imgmat("net", net_png(), rough=0.8, alpha=True)
    for (pts, reps) in [([(0, gy0, gh), (0, gy1, gh), (-1.0, gy1, gh), (-1.0, gy0, gh)], (30, 4)), ([(-1.0, gy0, gh), (-1.0, gy1, gh), (-2.2, gy1, 0), (-2.2, gy0, 0)], (30, 10)),
                        ([(0, gy0, 0), (0, gy0, gh), (-1.0, gy0, gh), (-2.2, gy0, 0)], (8, 10)), ([(0, gy1, 0), (0, gy1, gh), (-1.0, gy1, gh), (-2.2, gy1, 0)], (8, 10))]:
        bm = bmesh.new(); f = bm.faces.new([bm.verts.new(p) for p in pts]); uvl = bm.loops.layers.uv.new()
        for l, c in zip(f.loops, [(0, 0), (reps[0] / 16, 0), (reps[0] / 16, reps[1] / 16), (0, reps[1] / 16)]): l[uvl].uv = c
        bk.move(bk.obj_from_bm("netp", bm, m_net), C)
    # ------------- perimeter: track ring behind the boards, front wall, rail
    BD_ = 2.6
    bk.move(bk.box("trackA", -70, -70, 0.0, 90, -BD_, 0.012, m_track), C); bk.move(bk.box("trackB", -70, -BD_, 0.0, -BD_, 90, 0.012, m_track), C)
    bk.move(arc_strip("frontwall", R0, 0, R0, Z0, m_wall), C)
    bk.move(arc_strip("frontcap", R0 - 0.05, Z0, R0 + 0.25, Z0, m_conc), C)
    for t in np.linspace(A0, A1, 140):
        bk.move(bk.cyl("railpost", P(R0 + 0.05, t, Z0), P(R0 + 0.05, t, Z0 + 0.55), 0.015, m_rail, 6), C)
    crv = bpy.data.curves.new("rail", "CURVE"); crv.dimensions = "3D"; crv.bevel_depth = 0.02; crv.bevel_resolution = 2
    sp = crv.splines.new("POLY"); ts_ = np.linspace(A0, A1, 200); sp.points.add(len(ts_) - 1)
    for j, t in enumerate(ts_): x, y, z_ = P(R0 + 0.05, t, Z0 + 0.55); sp.points[j].co = (x, y, z_, 1)
    ob = bpy.data.objects.new("rail", crv); ob.data.materials.append(m_rail); C.objects.link(ob)
    # advertising boards along both lines, 2.6 m behind them
    m_board = bk.imgmat("boards", boards_png(), rough=0.3, emis_s=0.05, spec=0.6)
    m_boardb = bk.pbr("boardback", "#2a2c30", rough=0.6)
    BL, BH, BD = 5.0, 0.95, 2.6
    for k in range(9):
        x0 = -BD + k * BL
        b = bk.box("adback", x0, -BD - 0.12, 0, x0 + BL - 0.04, -BD, BH, m_boardb); bk.move(b, C)
        p = bk.plane("adface", BL - 0.04, BH, (x0 + BL / 2, -BD + 0.004, BH / 2), (math.pi / 2, 0, math.pi), m_board)
        for l in p.data.uv_layers.active.data: l.uv = ((k + l.uv[0]) / 12, l.uv[1])
        bk.move(p, C)
        for fx_ in (x0 + 0.6, x0 + BL - 0.7): bk.move(bk.box('adfoot', fx_, -BD - 0.5, 0, fx_ + 0.06, -BD - 0.1, 0.5, m_boardb), C)
        y0 = -BD + k * BL
        b = bk.box("adback", -BD - 0.12, y0, 0, -BD, y0 + BL - 0.04, BH, m_boardb); bk.move(b, C)
        p = bk.plane("adface", BL - 0.04, BH, (-BD + 0.004, y0 + BL / 2, BH / 2), (math.pi / 2, 0, math.pi / 2), m_board)
        for l in p.data.uv_layers.active.data: l.uv = (((k + 5) % 12 + l.uv[0]) / 12, l.uv[1])
        bk.move(p, C)
    # pitch-side dressing: a TV camera on a tripod, ball bag, drinks crate, photographers' stools
    m_cam = bk.pbr("stvcam", "#2a2b30", rough=0.4, metal=0.3)
    for (cx, cy, ang) in [(-4.4, 6.5, 0.2), (9.0, -4.6, 1.4)]:
        for k in range(3):
            a = k * 2 * math.pi / 3; bk.move(bk.cyl("leg", (cx + 0.45 * math.cos(a), cy + 0.45 * math.sin(a), 0), (cx, cy, 1.5), 0.02, m_steel, 6), C)
        o = bk.box("tvbody", -0.4, -0.16, 1.5, 0.4, 0.16, 1.86, m_cam, bevel=0.03); o.location.x += cx; o.location.y += cy; o.rotation_euler = (0, 0, ang); bk.move(o, C)
        bk.move(bk.cyl("tvlens", (cx + 0.4 * math.cos(ang), cy + 0.4 * math.sin(ang), 1.68), (cx + 0.62 * math.cos(ang), cy + 0.62 * math.sin(ang), 1.68), 0.07, m_cam, 12), C)
    for (x, y) in [(3.5, -4.2), (4.3, -4.5), (-4.3, 3.2), (-4.6, 4.1), (6.2, -4.3)]:
        bk.move(bk.cyl("pstool", (x, y, 0), (x, y, 0.34), 0.13, bk.pbr("pstoolc", "#2c2a38", rough=0.6), 12), C)
    bk.move(bk.box("crate", -4.6, -4.6, 0, -4.1, -4.2, 0.32, bk.pbr("scrate", "#2f6fc9", rough=0.5, noise=0.1), bevel=0.01), C)
    # ------------- lower tier: treads, seats, fans
    crowd_files = sorted(glob.glob("/home/user/coch/cards/crowd/f*_0.png"))
    cmesh = bk.card_mesh("crowdcard"); cmats = [bk.card_mat(fp, emit_k=0.16, lit_k=0.7) for fp in crowd_files]; cmesh.materials.append(cmats[0])
    crowd = bk.collection("crowd")
    seat = bk.join([bk.box("seat", -0.22, -0.2, 0, 0.22, 0.2, 0.42, m_seatA), bk.box("seatback", -0.22, 0.14, 0.42, 0.22, 0.2, 0.8, m_seatA)], "seat0")
    meA = seat.data; meB = meA.copy(); meB.materials[0] = m_seatB; bpy.data.objects.remove(seat)
    m_stair = bk.pbr("stairyellow", "#c9a21c", rough=0.6, noise=0.15)
    NA = 13; aisles = [A0 + (A1 - A0) * (k + 0.5) / NA for k in range(NA)]
    def fill_row(rad, z, pitch_, meS, rowi, occ=0.94):
        nseat = int((A1 - A0) * (rad + 0.4) / pitch_)
        for s in range(nseat):
            t = A0 + (s + 0.5) / nseat * (A1 - A0)
            if min(abs(t - a) for a in aisles) * rad < 0.55: continue
            sx, sy, _ = P(rad + 0.45, t)
            st = bpy.data.objects.new("seat", meS); C.objects.link(st); st.location = (sx, sy, z); st.rotation_euler = (0, 0, t - math.pi / 2)
            if random.random() < occ:
                ob = bpy.data.objects.new("fan", cmesh); crowd.objects.link(ob)
                fx, fy, _ = P(rad + 0.38, t); ob.location = (fx, fy, z + 0.02)
                ob.rotation_euler = (0, 0, t + math.pi / 2 + random.uniform(-0.25, 0.25)); ob.scale = (0.92, 0.92, 0.92)
                ob.material_slots[0].link = "OBJECT"; ob.material_slots[0].material = random.choice(cmats)
    for r in range(ROWS):
        rad = R0 + 0.3 + r * RD; z = Z0 + r * RH
        bk.move(arc_strip(f"tread{r}", rad, z, rad + RD, z, m_conc), C)
        bk.move(arc_strip(f"riser{r}", rad, z - RH, rad, z, m_conc), C)
        fill_row(rad, z, 0.56, meB if (r // 6) % 2 else meA, r)
    for a in aisles:
        bk.move(arc_strip("aisle", R0 + 0.3, Z0 + 0.012, R0 + 0.3 + ROWS * RD, Z0 + (ROWS - 1) * RH + 0.3, m_stair, a0=a - 0.45 / 42, a1=a + 0.45 / 42, n=2), C)
    # ------------- balcony: wall with lit vomitories, banners, upper tier
    rb = R0 + 0.3 + ROWS * RD; zb = Z0 + (ROWS - 1) * RH
    m_cw = bk.pbr("sconcwall", "#2a3350", rough=0.6, noise=0.2, nscale=1.0, bump=0.1, bscale=8, detail=3)
    bk.move(arc_strip("walk", rb - 0.05, zb, rb + 0.1, zb, m_conc), C)
    bk.move(arc_strip("concwall", rb, zb, rb, zb + 2.7, m_cw), C)
    vom = bk.emit("vomglow", "#ffc98a", 3.0)
    for a in aisles[1::2]:
        x, y, _ = P(rb - 0.03, a); bk.move(bk.plane("vomglow", 2.0, 2.0, (x, y, zb + 1.0), (math.pi / 2, 0, a + math.pi / 2), vom), C)
    zf = zb + 2.7
    bk.move(arc_strip("fascia", rb - 0.02, zf, rb - 0.02, zf + 1.1, bk.pbr("balcony", "#1d3a7a", rough=0.5, noise=0.1, coat=0.2)), C)
    bk.move(arc_strip("fasciatop", rb - 0.02, zf + 1.1, rb + 0.6, zf + 1.1, m_dark), C)
    blau = bk.imgmat("bannerblau", stripes_png("blaugrana", [(0.52, 0.02, 0.16), (0.02, 0.16, 0.48)], 8), rough=0.95, bump=0.1, emis_s=0.05)
    sen = bk.imgmat("bannersen", stripes_png("senyera", [(0.86, 0.66, 0.06), (0.72, 0.06, 0.06)], 9, horiz=True), rough=0.95, bump=0.1, emis_s=0.05)
    wht = bk.pbr("bannerwhite", "#e9e6dc", rough=0.9, noise=0.1)
    nb = 30
    for k in range(nb):
        a = A0 + (k + 0.5) / nb * (A1 - A0); x, y, _ = P(rb - 0.08, a); w = random.uniform(2.2, 3.4); h = random.uniform(0.8, 1.05)
        p = bk.plane("banner", w, h, (x, y, zf + 0.55 - random.uniform(0, 0.15)), (math.pi / 2, 0, a + math.pi / 2), [blau, sen, blau, wht][k % 4])
        if k % 4 != 1:
            for l in p.data.uv_layers.active.data: l.uv = (l.uv[0] * 2, l.uv[1])
        bk.move(p, C)
    for r in range(UROWS):
        rad = rb + 0.6 + r * URD; z = zf + 1.1 + (r + 1) * URH
        bk.move(arc_strip(f"utread{r}", rad, z, rad + URD, z, m_conc), C)
        bk.move(arc_strip(f"uriser{r}", rad, z - URH, rad, z, m_conc), C)
        fill_row(rad, z, 0.6, meA if (r // 5) % 2 else meB, r, occ=0.92)
    ru = rb + 0.6 + UROWS * URD; zu = zf + 1.1 + UROWS * URH
    bk.move(arc_strip("backwall", ru, zu, ru, zu + 6.5, m_cw), C)
    # ------------- roof with floodlight banks under its edge
    zr = zu + 6.5
    bk.move(arc_strip("roof", rb - 3.0, zr - 0.6, ru + 2.0, zr + 0.4, m_dark), C)
    bk.move(arc_strip("roofedge", rb - 3.0, zr - 1.3, rb - 3.0, zr - 0.6, m_steel), C)
    for k in range(27):
        a = A0 + (k + 0.5) / 27 * (A1 - A0); p0 = P(rb - 3.0, a, zr - 0.9); p1 = P(ru + 1.0, a, zr + 0.1)
        bk.move(bk.cyl("roofbeam", p0, p1, 0.16, m_steel, 8), C)
    lamp = bk.emit("lampglow", "#fff6e6", 55.0)
    for k in range(9):
        a = A0 + (k + 0.5) / 9 * (A1 - A0)
        for i in range(-3, 4):
            for j in range(2):
                da = i * 0.9 / (rb - 3.2); x, y, _ = P(rb - 3.2, a + da)
                o = bk.cyl("lamp", (x, y, zr - 1.45 - j * 0.8), tuple(np.array((x, y, zr - 1.45 - j * 0.8)) + 0.08 * np.array((math.cos(a + math.pi), math.sin(a + math.pi), -0.5))), 0.3, lamp, 12)
                bk.move(o, C)
        x, y, _ = P(rb - 3.4, a); bk.move(bk.box("lampframe", -3.3, -0.1, -1.1, 3.3, 0.1, 1.1, m_steel), C)
        fr = bpy.context.object; fr.location = (CC[0] + (rb - 3.0) * math.cos(a), CC[1] + (rb - 3.0) * math.sin(a), zr - 1.85); fr.rotation_euler = (0, 0, a + math.pi / 2)
    # ------------- 3D litter round the corner flag (shown by props.litter)
    lm = [bk.pbr(f"lighter{i}", c, rough=0.3, coat=0.4) for i, c in enumerate(["#e23a3a", "#2f8fe2", "#e9c21c", "#3fb85a", "#f08a2c"])]
    m_coin = bk.pbr("coin", "#c9a23c", rough=0.3, metal=1.0); m_plast = bk.pbr("pet", "#cfe6f2", rough=0.15, coat=0.5, spec=0.8); m_phone = bk.pbr("phone", "#1d1f26", rough=0.35)
    m_golf = bk.pbr("golf", "#f4f4ee", rough=0.4, bump=0.3, bscale=300)
    bm_ = [bk.pbr(f"billiard{i}", c, rough=0.06, coat=1.0, spec=0.9) for i, c in enumerate(["#e9c21c", "#1d3fb0", "#c9202a", "#16161a", "#e2622a", "#1f7a3a"])]
    def scatter(n, rmax):
        for k in range(n):
            r = rmax * math.sqrt(random.random()); a = random.uniform(-0.3, math.pi / 2 + 0.3); yield (r * math.cos(a) + random.uniform(-0.6, 0.2), r * math.sin(a) + random.uniform(-0.6, 0.2), random.uniform(0, 6.3))
    for (x, y, a) in scatter(26, 5.0):
        o = bk.box("lighter", -0.012, -0.04, 0, 0.012, 0.04, 0.022, random.choice(lm), bevel=0.004); o.location = (x, y, 0.001); o.rotation_euler = (0, 0, a); bk.move(o, CL)
    for (x, y, a) in scatter(36, 5.5): bk.move(bk.cyl("coin", (x, y, 0.001), (x, y, 0.004), 0.013, m_coin, 10), CL)
    for (x, y, a) in scatter(9, 5.5):
        o = bk.cyl("bottle", (0, -0.11, 0.033), (0, 0.11, 0.033), 0.033, m_plast, 12); o.location = (x, y, 0.033); o.rotation_euler = (math.pi / 2, 0, a); bk.move(o, CL)
    for (x, y, a) in scatter(7, 4.5):
        o = bk.box("mobile", -0.024, -0.055, 0, 0.024, 0.055, 0.02, m_phone, bevel=0.006); o.location = (x, y, 0.001); o.rotation_euler = (0, 0, a); bk.move(o, CL)
    for (x, y, a) in scatter(6, 4.5):
        bpy.ops.mesh.primitive_uv_sphere_add(segments=16, ring_count=10, radius=0.0285, location=(x, y, 0.0285)); o = bpy.context.object; o.data.materials.append(random.choice(bm_))
        for p in o.data.polygons: p.use_smooth = True
        bk.move(o, CL)
    for (x, y, a) in scatter(6, 5.0):
        bpy.ops.mesh.primitive_uv_sphere_add(segments=12, ring_count=8, radius=0.021, location=(x, y, 0.021)); o = bpy.context.object; o.data.materials.append(m_golf)
        for p in o.data.polygons: p.use_smooth = True
        bk.move(o, CL)
    # the whisky bottle lying on the grass
    m_wh = bk.pbr("whisky", "#1f4a26", rough=0.06, coat=0.8, spec=0.9); m_wl = bk.pbr("whiskylabel", "#e9d9a0", rough=0.6)
    wb = [bk.cyl("wbody", (0, -0.1, 0), (0, 0.08, 0), 0.04, m_wh, 16), bk.cyl("wneck", (0, 0.08, 0), (0, 0.17, 0), 0.016, m_wh, 12), bk.cyl("wcap", (0, 0.17, 0), (0, 0.185, 0), 0.018, bk.pbr("wcap", "#c9202a", rough=0.3), 12),
          bk.cyl("wlabel", (0, -0.07, 0), (0, 0.03, 0), 0.0412, m_wl, 16, cap=False)]
    w = bk.join(wb, "whiskybottle"); w.location = (1.05, 0.75, 0.041); w.rotation_euler = (0, 0, 0.9); bk.move(w, CL)
    # ------------- light: four floodlight directions + a cool fill on the stand
    L = bk.collection("lights")
    for i, (lx, ly, lz, e) in enumerate([(46, -22, 34, 42000), (-22, 46, 34, 42000), (-24, -24, 30, 26000), (40, 40, 38, 38000)]):
        light(L, f"flood{i}", "SPOT", (lx, ly, lz), e, (1.0, 0.97, 0.92), 1.2, look=(4, 4, 0), spot=(70, 0.5))
    ob = light(L, "standfill", "AREA", (CC[0] + 40 * math.cos(math.radians(225)), CC[1] + 40 * math.sin(math.radians(225)), 30), 42000, (0.72, 0.82, 1.0), 70); ob.visible_camera = False
    ob = light(L, "pitchfill", "AREA", (10, 10, 40), 22000, (0.9, 0.95, 1.0), 40); ob.visible_camera = False
    # the roof and the upper structure must not shade the floodlights (they hang in front of it in a real ground)
    for o in bpy.data.objects:
        if o.name.split(".")[0] in ("roof", "roofedge", "roofbeam", "lamp", "lampframe", "backwall", "fascia", "fasciatop"): o.visible_shadow = False
    for mm in bpy.data.materials:
        if "glow" in mm.name:
            try: mm.cycles.emission_sampling = "NONE"
            except Exception: pass
    w = bpy.data.worlds.new("night"); sc.world = w
    try: w.use_nodes = True
    except Exception: pass
    bg = w.node_tree.nodes.get("Background")
    if bg: bg.inputs[0].default_value = (0.006, 0.009, 0.022, 1)

if __name__ == "__main__":
    sc = bk.reset(); build(sc); bk.setup_render(sc)
    bpy.ops.wm.save_as_mainfile(filepath="/home/user/coch/sets/stadium.blend")
    print("fans", len([o for o in bpy.data.objects if o.name.startswith("fan")]), "SAVED")
