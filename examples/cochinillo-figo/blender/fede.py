# The federation office (from the UFC reel office, redressed): carpet, painted walls, a window with venetian blinds and sun striping through them, an
# executive desk with CRT, phone, lamp and papers, a whiteboard, a visitor chair, shelves, a plant, a door.
# Z-up metres; room x -3..3, y -4..2.5, z 0..2.8. Back wall (window + whiteboard) at y = 2.5.
import bpy, bmesh, math, random, os, sys
import numpy as np
from mathutils import Vector
sys.path.insert(0, "/home/user/coch")
import bk
from bk import hexc

def wood_png(name="wood", c0=(0.36, 0.20, 0.10), c1=(0.22, 0.11, 0.05), N=1024, seed=2):
    y, x = np.mgrid[0:N, 0:N] / N
    n = bk.fbm(N, N, 5, seed=seed, base=3)
    rings = np.sin((y * 9 + n * 2.5 + 0.15 * np.sin(x * 6)) * 2 * np.pi * 4) * 0.5 + 0.5
    fine = bk.fbm(N, N, 3, seed=seed + 1, base=64)
    t = np.clip(rings ** 1.6 * 0.7 + fine * 0.3, 0, 1)[..., None]
    col = np.array(c0) * (1 - t) + np.array(c1) * t
    return bk.save_png(np.clip(col, 0, 1), name)

def carpet_png():
    N = 1024; a = bk.fbm(N, N, 3, seed=5, base=128); b = bk.fbm(N, N, 4, seed=6, base=6)
    base = np.array([0.30, 0.09, 0.10])
    col = base * (0.85 + 0.3 * a[..., None]) * (0.92 + 0.16 * b[..., None])
    return bk.save_png(np.clip(col, 0, 1), "carpet")

def build(sc):
    random.seed(7)
    C = bk.collection("fede")
    m_carpet = bk.imgmat("carpet", carpet_png(), rough=0.95, bump=0.3, scale=(3, 3))
    m_wall = bk.pbr("wallpaint", "#b9c0b0", rough=0.8, noise=0.08, nscale=3, bump=0.06, bscale=90)
    m_ceil = bk.pbr("ceiltile", "#e4e1da", rough=0.9, noise=0.05, bump=0.2, bscale=120)
    m_base = bk.pbr("baseboard", "#5a4636", rough=0.5)
    m_wood = bk.imgmat("deskwood", wood_png(), rough=0.35, bump=0.02, scale=(1.5, 1.5), spec=0.6)
    m_woodD = bk.imgmat("darkwood", wood_png("wood2", (0.25, 0.13, 0.07), (0.13, 0.06, 0.03), seed=9), rough=0.4, scale=(2, 2))
    m_alu = bk.pbr("alu", "#c9ccd0", rough=0.3, metal=1.0, noise=0.08)
    m_beige = bk.pbr("beige", "#d6cfbd", rough=0.45, noise=0.08, bump=0.05)
    m_black = bk.pbr("blackplastic", "#18181b", rough=0.4)
    m_leather = bk.pbr("leather", "#1f1a18", rough=0.42, noise=0.25, bump=0.25, bscale=30, coat=0.2)
    m_fabric = bk.pbr("chairfabric", "#5b2f2f", rough=0.95, noise=0.2, bump=0.3, bscale=150)
    m_paper = bk.pbr("paper", "#f4f1e8", rough=0.7)
    m_brass = bk.pbr("brass", "#b08a3e", rough=0.25, metal=1.0)
    m_white = bk.pbr("whiteboard", "#f3f4f2", rough=0.12, noise=0.02, spec=0.6, coat=0.5)
    m_glass = bk.pbr("screen", "#0e1512", rough=0.08, spec=0.8)
    m_green = bk.pbr("leaf", "#2f6a2a", rough=0.5, noise=0.3, base2="#4a8a3a")
    m_pot = bk.pbr("pot", "#8a4a2a", rough=0.7, noise=0.2)
    X0, X1, Y0, Y1, H = -3.0, 3.0, -4.0, 2.5, 2.8
    # floor + ceiling
    fl = bk.plane("floor", X1 - X0, Y1 - Y0, (0, (Y0 + Y1) / 2, 0), mat=m_carpet); bk.move(fl, C)
    me = fl.data; uvl = me.uv_layers.active.data
    for li, lp in enumerate(me.loops): co = me.vertices[lp.vertex_index].co; uvl[li].uv = (co.x / 2, co.y / 2)
    ce = bk.plane("ceiling", X1 - X0, Y1 - Y0, (0, (Y0 + Y1) / 2, H), (math.pi, 0, 0), m_ceil); bk.move(ce, C)
    # ceiling grid + two fluorescent panels
    for x in np.arange(X0, X1 + 0.01, 0.6): bk.move(bk.box("tgrid", x - 0.012, Y0, H - 0.02, x + 0.012, Y1, H, m_alu), C)
    for y in np.arange(Y0, Y1 + 0.01, 0.6): bk.move(bk.box("tgrid", X0, y - 0.012, H - 0.02, X1, y + 0.012, H, m_alu), C)
    for (x, y) in [(-0.9, -0.6), (0.9, -2.4)]:
        bk.move(bk.box("flpanel", x - 0.3, y - 0.6, H - 0.03, x + 0.3, y + 0.6, H - 0.005, bk.emit("flglow", "#f4f7ff", 3.0)), C)
        ld = bpy.data.lights.new("fl", "AREA"); ld.shape = "RECTANGLE"; ld.size = 0.6; ld.size_y = 1.2; ld.energy = 140; ld.color = (0.95, 0.97, 1.0)
        ob = bpy.data.objects.new("fl", ld); C.objects.link(ob); ob.location = (x, y, H - 0.04); ob.rotation_euler = (0, 0, 0)
    # walls with a window opening (back wall) and a door (right wall)
    wx0, wx1, wz0, wz1 = 0.2, 2.4, 0.85, 2.35
    def wallbox(name, a, b): bk.move(bk.box(name, *a, *b, m_wall), C)
    T = 0.12
    wallbox("wl", (X0 - T, Y0, 0), (X0, Y1, H))
    wallbox("wf", (X0, Y0 - T, 0), (X1, Y0, H))
    # back wall pieces round the window
    wallbox("wb1", (X0, Y1, 0), (wx0, Y1 + T, H)); wallbox("wb2", (wx1, Y1, 0), (X1, Y1 + T, H))
    wallbox("wb3", (wx0, Y1, 0), (wx1, Y1 + T, wz0)); wallbox("wb4", (wx0, Y1, wz1), (wx1, Y1 + T, H))
    # right wall with door gap y -1.3..-0.4
    wallbox("wr1", (X1, Y0, 0), (X1 + T, -1.3, H)); wallbox("wr2", (X1, -0.4, 0), (X1 + T, Y1, H)); wallbox("wr3", (X1, -1.3, 2.1), (X1 + T, -0.4, H))
    # door leaf ajar (opened outwards) + frame
    for (a, b) in [((X1 - 0.03, -1.36, 0), (X1 + 0.03, -1.3, 2.12)), ((X1 - 0.03, -0.4, 0), (X1 + 0.03, -0.34, 2.12)), ((X1 - 0.03, -1.36, 2.1), (X1 + 0.03, -0.34, 2.16))]:
        bk.move(bk.box("doorframe", *a, *b, m_woodD), C)
    dl = bk.box("door", 0, -0.02, 0, 0.9, 0.02, 2.08, m_woodD, bevel=0.005); dl.location = (X1 + 0.05, -0.42, 0); dl.rotation_euler = (0, 0, -1.2); bk.move(dl, C)
    # baseboards
    for (a, b) in [((X0, Y0, 0), (X0 + 0.02, Y1, 0.1)), ((X0, Y1 - 0.02, 0), (X1, Y1, 0.1)), ((X1 - 0.02, -0.4, 0), (X1, Y1, 0.1)), ((X1 - 0.02, Y0, 0), (X1, -1.36, 0.1))]:
        bk.move(bk.box("base", *a, *b, m_base), C)
    # window frame, sill, blinds
    for (a, b) in [((wx0 - 0.06, Y1 - 0.03, wz0 - 0.06), (wx1 + 0.06, Y1 + 0.02, wz0)), ((wx0 - 0.06, Y1 - 0.03, wz1), (wx1 + 0.06, Y1 + 0.02, wz1 + 0.06)),
                   ((wx0 - 0.06, Y1 - 0.03, wz0), (wx0, Y1 + 0.02, wz1)), ((wx1, Y1 - 0.03, wz0), (wx1 + 0.06, Y1 + 0.02, wz1)), (((wx0 + wx1) / 2 - 0.03, Y1 - 0.02, wz0), ((wx0 + wx1) / 2 + 0.03, Y1 + 0.02, wz1))]:
        bk.move(bk.box("wframe", *a, *b, m_beige), C)
    bk.move(bk.box("sill", wx0 - 0.12, Y1 - 0.18, wz0 - 0.08, wx1 + 0.12, Y1, wz0 - 0.04, m_beige, bevel=0.01), C)
    slats = []
    for z in np.arange(wz0 + 0.12, wz1 - 0.02, 0.06):
        s = bk.box("slat", wx0 + 0.02, -0.024, -0.002, wx1 - 0.02, 0.024, 0.002, m_alu)
        s.location = (0, Y1 - 0.09, z); s.rotation_euler = (math.radians(-12), 0, 0); slats.append(s)
    bl = bk.join(slats, "blinds"); bk.move(bl, C)
    bk.move(bk.box("blindrail", wx0, Y1 - 0.13, wz1 - 0.05, wx1, Y1 - 0.05, wz1, m_alu), C)
    for x in (wx0 + 0.4, wx1 - 0.4): bk.move(bk.cyl("cord", (x, Y1 - 0.09, wz0 + 0.1), (x, Y1 - 0.09, wz1), 0.002, m_beige, 4), C)
    # outside: building facade across the street
    m_fac = bk.pbr("facade", "#8a7a6a", rough=0.8, noise=0.2, nscale=1, bump=0.2)
    for i, (x0, h) in enumerate([(-6, 12), (2, 10), (9, 14)]):
        bk.move(bk.box("bldg", x0, 22, 0, x0 + 7.5, 30, h, m_fac), C)
        for wy in np.arange(3, h - 1, 2.2):
            for wxx in np.arange(x0 + 0.6, x0 + 7.2, 1.3):
                bk.move(bk.box("bwin", wxx, 21.95, wy, wxx + 0.8, 22.0, wy + 1.2, bk.pbr("bglass", "#2a3a4a", rough=0.05, spec=0.9)), C)
    # ------------- furniture
    # desk: top + pedestals + modesty panel facing -y
    bk.move(bk.box("desktop", -0.95, 0.28, 0.72, 0.95, 1.02, 0.76, m_wood, bevel=0.008), C)
    for x0 in (-0.92, 0.47): bk.move(bk.box("pedestal", x0, 0.3, 0, x0 + 0.45, 1.0, 0.72, m_wood, bevel=0.005), C)
    bk.move(bk.box("modesty", -0.47, 0.3, 0.12, 0.47, 0.33, 0.72, m_wood), C)
    for x0 in (-0.92, 0.47):
        for k in range(3):
            z0 = 0.06 + k * 0.22
            bk.move(bk.box("drawer", x0 + 0.02, 0.27, z0, x0 + 0.43, 0.3, z0 + 0.2, m_woodD, bevel=0.004), C)
            bk.move(bk.cyl("knob", (x0 + 0.225, 0.27, z0 + 0.1), (x0 + 0.225, 0.25, z0 + 0.1), 0.012, m_brass, 10), C)
    # telephone (beige, coiled cord suggestion)
    bk.move(bk.box("phonebase", 0.35, 0.45, 0.76, 0.58, 0.68, 0.83, m_beige, bevel=0.015), C)
    bk.move(bk.box("handset", 0.34, 0.5, 0.83, 0.6, 0.58, 0.86, m_beige, bevel=0.012), C)
    # papers, folders, mug, lamp, pen cup
    for i in range(7):
        p = bk.box("paper", -0.15, -0.105, 0, 0.15, 0.105, 0.002, m_paper); p.location = (0.05 + random.uniform(-0.05, 0.05), 0.6 + random.uniform(-0.04, 0.04), 0.761 + i * 0.003); p.rotation_euler = (0, 0, random.uniform(-0.3, 0.3)); bk.move(p, C)
    for i, col in enumerate(["#3b5b9a", "#c9473f", "#e9b93c"]):
        p = bk.box("folder", -0.16, -0.12, 0, 0.16, 0.12, 0.012, bk.pbr(f"folder{i}", col, rough=0.6)); p.location = (0.6, 0.85, 0.762 + i * 0.013); p.rotation_euler = (0, 0, 0.1 * i); bk.move(p, C)
    bk.move(bk.cyl("mug", (0.25, 0.85, 0.76), (0.25, 0.85, 0.86), 0.04, bk.pbr("mugc", "#f2efe8", rough=0.2), 24), C)
    bk.move(bk.cyl("lampbase", (0.75, 0.55, 0.76), (0.75, 0.55, 0.78), 0.08, m_brass, 24), C)
    bk.move(bk.cyl("lamparm", (0.75, 0.55, 0.78), (0.72, 0.6, 1.15), 0.01, m_brass, 8), C)
    bpy.ops.mesh.primitive_cone_add(vertices=32, radius1=0.12, radius2=0.05, depth=0.14, location=(0.68, 0.6, 1.12), rotation=(0.0, 0.5, 0))
    sh = bpy.context.object; sh.data.materials.append(bk.pbr("lampshade", "#1f4a2e", rough=0.3, coat=0.5)); bk.move(sh, C)
    ld = bpy.data.lights.new("desklamp", "POINT"); ld.energy = 15; ld.color = (1, 0.85, 0.6); ld.shadow_soft_size = 0.03
    ob = bpy.data.objects.new("desklamp", ld); C.objects.link(ob); ob.location = (0.66, 0.6, 1.05)
    bk.move(bk.cyl("pencup", (-0.25, 0.85, 0.76), (-0.25, 0.85, 0.87), 0.035, m_black, 16), C)
    for k in range(4): bk.move(bk.cyl("pencil", (-0.25 + 0.01 * k, 0.85, 0.8), (-0.24 + 0.02 * k, 0.86 - 0.01 * k, 0.97), 0.004, bk.pbr("pencilc", "#e9b93c", rough=0.5), 6), C)
    # office chair behind the desk (Davie's card sits in front of its back)
    ch = [bk.box("cseat", -0.27, 1.12, 0.42, 0.27, 1.62, 0.5, m_leather, bevel=0.04), bk.box("cback", -0.26, 1.58, 0.52, 0.26, 1.68, 1.25, m_leather, bevel=0.05)]
    bk.move(bk.join(ch, "officechair"), C)
    bk.move(bk.cyl("cpole", (0, 1.37, 0.08), (0, 1.37, 0.42), 0.025, m_alu, 12), C)
    for k in range(5):
        a = k * 2 * math.pi / 5; bk.move(bk.cyl("cfoot", (0, 1.37, 0.08), (0.3 * math.cos(a), 1.37 + 0.3 * math.sin(a), 0.05), 0.018, m_black, 8), C)
    # visitor chair (card sits at its front edge, y = -0.12)
    vc = [bk.box("vseat", 0.7, -0.13, 0.42, 1.2, 0.37, 0.5, m_fabric, bevel=0.03), bk.box("vback", 0.7, 0.33, 0.5, 1.2, 0.4, 0.98, m_fabric, bevel=0.03)]
    bk.move(bk.join(vc, "visitorchair"), C)
    for (x, y) in [(0.73, -0.1), (1.17, -0.1), (0.73, 0.35), (1.17, 0.35)]: bk.move(bk.cyl("vleg", (x, y, 0), (x, y, 0.42), 0.015, m_alu, 8), C)
    # trophy cabinet on the back wall, left of the window
    m_gold = bk.pbr("fgold", "#c9a23c", rough=0.18, metal=1.0, noise=0.08); m_silver = bk.pbr("fsilver", "#c4c8cc", rough=0.18, metal=1.0, noise=0.08)
    bk.move(bk.box("cabback", -2.4, 2.44, 0.0, -0.3, 2.5, 2.25, m_woodD), C)
    for (a_, b_) in [((-2.4, 2.1, 0.0), (-2.35, 2.5, 2.25)), ((-0.35, 2.1, 0.0), (-0.3, 2.5, 2.25)), ((-2.4, 2.1, 2.2), (-0.3, 2.5, 2.25)), ((-2.4, 2.1, 0.0), (-0.3, 2.5, 0.75))]:
        bk.move(bk.box("cabframe", *a_, *b_, m_woodD, bevel=0.006), C)
    for zs in (1.22, 1.7): bk.move(bk.box("cabshelf", -2.35, 2.12, zs, -0.35, 2.46, zs + 0.02, m_wood), C)
    random.seed(3)
    for zs in (0.75, 1.24, 1.72):
        for k, x in enumerate(np.arange(-2.15, -0.45, 0.34)):
            mt = m_gold if (k + int(zs * 10)) % 3 else m_silver; hh = random.uniform(0.2, 0.36); y = 2.3
            bk.move(bk.box("tbase", x - 0.06, y - 0.06, zs, x + 0.06, y + 0.06, zs + 0.04, m_black), C)
            bk.move(bk.cyl("tstem", (x, y, zs + 0.04), (x, y, zs + 0.04 + hh * 0.45), 0.012, mt, 10), C)
            bpy.ops.mesh.primitive_cone_add(vertices=20, radius1=0.03, radius2=0.07, depth=hh * 0.55, location=(x, y, zs + 0.04 + hh * 0.72)); o = bpy.context.object; o.data.materials.append(mt); bk.move(o, C)
            for p_ in o.data.polygons: p_.use_smooth = True
    for k in range(3): ld = bpy.data.lights.new("cabspot", "POINT"); ld.energy = 6; ld.color = (1, 0.9, 0.7); ld.shadow_soft_size = 0.03; ob = bpy.data.objects.new("cabspot", ld); C.objects.link(ob); ob.location = (-2.0 + k * 0.65, 2.2, 2.15)
    # wood wainscot on the left and front walls
    bk.move(bk.box("wainL", X0, Y0, 0.1, X0 + 0.03, Y1, 1.0, m_woodD), C); bk.move(bk.box("wainLcap", X0, Y0, 1.0, X0 + 0.05, Y1, 1.04, m_wood), C)
    bk.move(bk.box("wainB", 2.46, 2.47, 0.1, X1, 2.5, 0.8, m_woodD), C)
    # two flags on poles behind the desk, a football on a stand, a rubber stamp and its pad
    for (x, cols) in [(1.55, ["#b8202a", "#e9c21c", "#b8202a"]), (2.0, ["#1d3a8a", "#1d3a8a", "#1d3a8a"])]:
        bk.move(bk.cyl("fpole", (x, 2.2, 0), (x, 2.2, 2.3), 0.016, m_brass, 10), C); bk.move(bk.cyl("fbase", (x, 2.2, 0), (x, 2.2, 0.04), 0.14, m_brass, 20), C)
        for k, c in enumerate(cols):
            w = 0.5 if len(set(cols)) == 1 or k != 1 else 1.0; z0 = 2.25 - sum((0.25 if (kk != 1 or len(set(cols)) == 1) else 0.5) * 0.8 for kk in range(k))
            hh = (0.25 if (k != 1 or len(set(cols)) == 1) else 0.5) * 0.8
            f_ = bk.box("flagcloth", x - 0.02, 2.17, z0 - hh, x + 0.34, 2.2, z0, bk.pbr(f"flag{c}", c, rough=0.9, noise=0.15, bump=0.3, bscale=40)); f_.rotation_euler = (0, 0.0, 0); bk.move(f_, C)
    bpy.ops.mesh.primitive_uv_sphere_add(segments=24, ring_count=14, radius=0.11, location=(-0.62, 0.8, 0.9)); o = bpy.context.object; o.data.materials.append(bk.pbr("fball", "#f2f0ea", rough=0.35, noise=0.5, nscale=9, base2="#1c1c22", coat=0.3)); bk.move(o, C)
    for p_ in o.data.polygons: p_.use_smooth = True
    bk.move(bk.cyl("ballstand", (-0.62, 0.8, 0.76), (-0.62, 0.8, 0.8), 0.07, m_brass, 20), C)
    bk.move(bk.box("stamppad", -0.3, 0.42, 0.76, -0.12, 0.54, 0.78, bk.pbr("padred", "#7a1420", rough=0.7)), C)
    # left wall: bookshelf with binders, framed posters (abstract), wall clock
    bk.move(bk.box("shelfcase", X0, -2.2, 0, X0 + 0.38, -0.6, 2.0, m_woodD, bevel=0.005), C)
    for k in range(5):
        z = 0.1 + k * 0.38
        bk.move(bk.box("shelf", X0 + 0.02, -2.18, z, X0 + 0.38, -0.62, z + 0.02, m_wood), C)
        x = -2.15
        while x < -0.7:
            w = random.uniform(0.04, 0.08); h = random.uniform(0.22, 0.32)
            col = random.choice(["#3b5b9a", "#c9473f", "#e9b93c", "#2f6a5a", "#f2efe8", "#5a4a6a", "#1d1d22"])
            bk.move(bk.box("book", X0 + 0.06, x, z + 0.02, X0 + 0.32, x + w, z + 0.02 + h, bk.pbr(f"book{col}", col, rough=0.6, noise=0.1)), C)
            x += w + 0.004
    for (y, z, w, h, cols) in [(1.0, 1.5, 0.9, 0.65, ["#d9373a", "#f2c64a", "#1d2a6a"]), (-2.8, 1.55, 0.6, 0.8, ["#2f8a7a", "#f4f1ea", "#e07a3a"])]:
        bk.move(bk.box("pframe", X0 + 0.0, y - w / 2 - 0.03, z - h / 2 - 0.03, X0 + 0.03, y + w / 2 + 0.03, z + h / 2 + 0.03, m_black), C)
        for k, c in enumerate(cols):
            bk.move(bk.box("pstripe", X0 + 0.031, y - w / 2, z - h / 2 + k * h / 3, X0 + 0.034, y + w / 2, z - h / 2 + (k + 1) * h / 3, bk.pbr(f"post{c}", c, rough=0.7)), C)
    bk.move(bk.cyl("clock", (1.6, -3.995, 2.2), (1.6, -3.97, 2.2), 0.16, m_beige, 32), C)
    # filing cabinet + plant in the corner
    bk.move(bk.box("cabinet", 2.45, 1.7, 0, 2.95, 2.4, 1.32, bk.pbr("cabgrey", "#8a8d90", rough=0.4, metal=0.6)), C)
    for k in range(4): bk.move(bk.box("cabdrawer", 2.44, 1.74, 0.04 + k * 0.32, 2.45, 2.36, 0.32 + k * 0.32, bk.pbr("cabgrey2", "#7a7d80", rough=0.35, metal=0.6)), C)
    bk.move(bk.cyl("pot", (-2.6, -3.6, 0), (-2.6, -3.6, 0.45), 0.22, m_pot, 24), C)
    leaves = []
    for k in range(26):
        a = random.uniform(0, 2 * math.pi); h = random.uniform(0.6, 1.6); r = random.uniform(0.15, 0.45)
        bpy.ops.mesh.primitive_uv_sphere_add(segments=12, ring_count=6, radius=1, location=(-2.6 + r * math.cos(a), -3.6 + r * math.sin(a), h))
        lf = bpy.context.object; lf.scale = (0.2, 0.06, 0.02); lf.rotation_euler = (random.uniform(-0.6, 0.6), random.uniform(-0.6, 0.6), a); leaves.append(lf)
        leaves.append(bk.cyl("stem", (-2.6, -3.6, 0.4), (-2.6 + r * math.cos(a) * 0.8, -3.6 + r * math.sin(a) * 0.8, h), 0.008, m_green, 5))
    lv = bk.join(leaves, "plant"); lv.data.materials.clear(); lv.data.materials.append(m_green); bk.move(lv, C)
    # ------------- light: sun through the blinds + sky
    sun = bpy.data.lights.new("sun", "SUN"); sun.energy = 5.5; sun.angle = math.radians(0.6); sun.color = (1.0, 0.93, 0.82)
    so = bpy.data.objects.new("sun", sun); C.objects.link(so); so.rotation_euler = (math.radians(48), 0, math.radians(200))
    w = bpy.data.worlds.new("sky"); sc.world = w
    try: w.use_nodes = True
    except Exception: pass
    nt = w.node_tree; bg = nt.nodes.get("Background")
    sky = nt.nodes.new("ShaderNodeTexSky")
    try: sky.sky_type = "NISHITA"
    except Exception: pass
    try: sky.sun_elevation = math.radians(42); sky.sun_rotation = math.radians(15)
    except Exception: pass
    nt.links.new(sky.outputs[0], bg.inputs[0]); bg.inputs[1].default_value = 0.25

if __name__ == "__main__":
    sc = bk.reset(); build(sc); bk.setup_render(sc)
    os.makedirs("/home/user/coch/sets", exist_ok=True)
    bpy.ops.wm.save_as_mainfile(filepath="/home/user/coch/sets/fede.blend")
    print("SAVED")
