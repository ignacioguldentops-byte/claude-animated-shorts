# The kit man's laundry room under the stand: washing machines and dryers, a deep sink, shelves of folded kit, a rail of
# blue shirts, a folding table, pipes and strip lights. Z-up metres; room x -3..3, y -3.5..2.5, z 0..2.8.
# Back wall (machines) at y = 2.5; the folding table at y 0.5..1.2; the camera works from -y.
import bpy, bmesh, math, random, os, sys
import numpy as np
from mathutils import Vector
sys.path.insert(0, "/home/user/cesto")
import bk, kit
from bk import hexc
from kit import light, BLUE, BLUE_D, RED, YEL, GRN, ORG, PNK, TEAL

def build(sc):
    rs = random.Random(5)
    C = bk.collection("lav")
    X0, X1, Y0, Y1, H = -3.0, 3.0, -3.5, 2.5, 2.8
    m_floor = bk.imgmat("vinyl", kit.vinyl_png("vinylterra", (0.80, 0.36, 0.17), seed=3), rough=0.28, bump=0.03, spec=0.5)
    m_tile = bk.imgmat("wtile", kit.tile_png("wtileT", (0.10, 0.66, 0.66), band=(0.97, 0.80, 0.14), grout=(0.86, 0.9, 0.9)), rough=0.16, bump=0.12, spec=0.6)
    m_paint = bk.pbr("lavpaint", "#f8cf3f", rough=0.75, noise=0.06, nscale=2.5, bump=0.05, bscale=90)
    m_ceil = bk.imgmat("lavceil", kit.concrete_png("ceilc", (0.80, 0.80, 0.78)), rough=0.9, bump=0.15, scale=(2, 2))
    m_steel = bk.pbr("steel", "#c3c7cc", rough=0.3, metal=1.0, noise=0.1, nscale=3, bump=0.02)
    m_steelB = bk.pbr("steelbrushed", "#aeb3b9", rough=0.42, metal=1.0, noise=0.12, nscale=12)
    m_dark = bk.pbr("darkplastic", "#23252b", rough=0.4)
    m_rub = bk.pbr("rubber", "#151518", rough=0.7)
    m_glass = bk.pbr("doorglass", "#0d1a2c", rough=0.05, spec=0.9, coat=1.0, emis="#1c3f7a", emis_s=0.25)
    m_glassW = bk.pbr("doorglassw", "#2a1f16", rough=0.05, spec=0.9, coat=1.0, emis="#ffb060", emis_s=0.5)
    m_blue = bk.pbr("kitblue", BLUE, rough=0.8, noise=0.12, bump=0.3, bscale=180)
    m_blueD = bk.pbr("kitblueD", BLUE_D, rough=0.8, noise=0.12, bump=0.3, bscale=180)
    m_white = bk.pbr("towel", "#f1efe8", rough=0.95, noise=0.08, bump=0.5, bscale=220)
    m_yel = bk.pbr("bibyellow", YEL, rough=0.8, noise=0.1, bump=0.3, bscale=180)
    m_red = bk.pbr("bibred", RED, rough=0.8, noise=0.1, bump=0.3, bscale=180); m_grn = bk.pbr("bibgreen", GRN, rough=0.8, noise=0.1, bump=0.3, bscale=180)
    m_orgc = bk.pbr("biborange", ORG, rough=0.8, noise=0.1, bump=0.3, bscale=180); m_pnk = bk.pbr("bibpink", PNK, rough=0.8, noise=0.1, bump=0.3, bscale=180)
    m_org = bk.pbr("coneorange", "#f0702a", rough=0.5, noise=0.08)
    m_pipe = bk.pbr("pipe", "#c8cdd0", rough=0.45, metal=0.6, noise=0.1)
    m_pipeR = bk.pbr("pipered", "#b8322c", rough=0.45, noise=0.1)
    m_wood = bk.pbr("benchwood", "#a9793f", rough=0.5, noise=0.25, nscale=14, bump=0.1, base2="#8a5d2c")
    m_base = bk.pbr("lavbase", "#3a4048", rough=0.5)
    # ---- shell
    fl = bk.plane("floor", X1 - X0, Y1 - Y0, (0, (Y0 + Y1) / 2, 0), mat=m_floor); bk.move(fl, C); kit.uvscale(fl, 1 / 2.4, 1 / 2.4)
    ce = bk.plane("ceiling", X1 - X0, Y1 - Y0, (0, (Y0 + Y1) / 2, H), (math.pi, 0, 0), m_ceil); bk.move(ce, C)
    TZ = 1.5  # tiles up to here, paint above
    for (p0, p1) in [((X0, Y1), (X1, Y1)), ((X1, Y1), (X1, Y0)), ((X1, Y0), (X0, Y0)), ((X0, Y0), (X0, Y1))]:
        kit.wallplane(C, "tiles", p0, p1, 0, TZ, m_tile, 1 / 1.2)
        kit.wallplane(C, "paint", p0, p1, TZ, H, m_paint, 1)
    T = 0.03
    for (a, b) in [((X0, Y1 - T, TZ - 0.02), (X1, Y1, TZ + 0.03)), ((X0, Y0, TZ - 0.02), (X0 + T, Y1, TZ + 0.03)), ((X1 - T, Y0, TZ - 0.02), (X1, Y1, TZ + 0.03)), ((X0, Y0, TZ - 0.02), (X1, Y0 + T, TZ + 0.03))]:
        bk.move(bk.box("tilecap", *a, *b, bk.pbr("tilecap", "#f4f1ea", rough=0.2, coat=0.6)), C)
    for (a, b) in [((X0, Y1 - 0.02, 0), (X1, Y1, 0.1)), ((X0, Y0, 0), (X0 + 0.02, Y1, 0.1)), ((X1 - 0.02, Y0, 0), (X1, Y1, 0.1)), ((X0, Y0, 0), (X1, Y0 + 0.02, 0.1))]:
        bk.move(bk.box("skirt", *a, *b, m_base), C)
    # ---- back wall: two washer+dryer towers, two washers under a shelf, a deep sink, steel shelving
    WY = Y1 - 0.78
    for i, x in enumerate((-2.25, -1.5)):
        kit.washer(C, x, WY, 0, m_steel, m_dark, m_glass, m_rub)
        kit.washer(C, x, WY, 1.0, m_steelB, m_dark, m_glassW, m_rub, h=0.9, glow="#ffb24a", dryer=True)
    for i, x in enumerate((-0.75, 0.0)): kit.washer(C, x, WY, 0, m_steel, m_dark, m_glass, m_rub)
    bk.move(bk.box("wshelf", -1.13, Y1 - 0.5, 1.5, 0.4, Y1, 1.54, m_steelB, bevel=0.005), C)
    for x in (-1.1, 0.37): bk.move(bk.box("wbracket", x - 0.015, Y1 - 0.48, 1.3, x + 0.015, Y1, 1.5, m_steelB), C)
    z = 1.54
    for k, (x, n, m) in enumerate([(-0.92, 6, m_red), (-0.56, 4, m_blue), (-0.2, 7, m_yel), (0.16, 5, m_grn)]): kit.folded(C, x, Y1 - 0.24, z, n, m, w=0.3, d=0.36, rs=rs)
    # detergent on top of the washers
    for k, (x, col, hh) in enumerate([(-0.95, "#e8532f", 0.3), (-0.72, "#2f9be8", 0.26), (-0.5, "#f2f0ea", 0.34), (0.22, "#3fae5a", 0.28)]):
        bk.move(bk.box("jug", x - 0.085, WY + 0.3, 0.98, x + 0.085, WY + 0.42, 0.98 + hh, bk.pbr(f"jug{k}", col, rough=0.35, coat=0.3), bevel=0.03), C)
        bk.move(bk.cyl("jugcap", (x - 0.03, WY + 0.36, 0.98 + hh), (x - 0.03, WY + 0.36, 0.98 + hh + 0.05), 0.03, bk.pbr(f"jugcap{k}", "#f4f1ea", rough=0.4), 14), C)
    bk.move(bk.box("softbox", -0.2, WY + 0.25, 0.98, 0.08, WY + 0.5, 1.22, bk.pbr("softbox", "#f0c33a", rough=0.6), bevel=0.006), C)
    # sink unit x 0.55..1.45
    bk.move(bk.box("sinkbase", 0.55, Y1 - 0.62, 0, 1.45, Y1, 0.82, bk.pbr("sinkcab", "#e9ecee", rough=0.4, noise=0.05), bevel=0.006), C)
    bk.move(bk.box("sinktop", 0.52, Y1 - 0.66, 0.82, 1.48, Y1, 0.9, m_steel, bevel=0.01), C)
    bk.move(bk.box("sinkhole", 0.64, Y1 - 0.56, 0.895, 1.36, Y1 - 0.12, 0.905, bk.pbr("sinkin", "#6f757c", rough=0.3, metal=1.0)), C)
    bk.move(bk.cyl("tap", (1.0, Y1 - 0.07, 0.9), (1.0, Y1 - 0.07, 1.2), 0.016, m_steel, 12), C); bk.move(bk.cyl("tap", (1.0, Y1 - 0.07, 1.2), (1.0, Y1 - 0.3, 1.16), 0.014, m_steel, 12), C)
    for x in (0.86, 1.14): bk.move(bk.cyl("tapk", (x, Y1 - 0.07, 0.9), (x, Y1 - 0.07, 0.97), 0.022, m_steel, 12), C)
    for k in range(2): bk.move(bk.box("sinkdoor", 0.58 + k * 0.44, Y1 - 0.635, 0.06, 0.98 + k * 0.44, Y1 - 0.62, 0.78, bk.pbr("sinkdoor", "#dfe3e6", rough=0.35), bevel=0.004), C)
    # wall clock above the sink (no numerals)
    bk.move(bk.cyl("clock", (1.0, Y1 - 0.05, 2.05), (1.0, Y1, 2.05), 0.2, bk.pbr("clockface", "#f6f4ee", rough=0.3), 40), C)
    bpy.ops.mesh.primitive_torus_add(major_radius=0.2, minor_radius=0.018, major_segments=40, minor_segments=8, location=(1.0, Y1 - 0.05, 2.05), rotation=(math.pi / 2, 0, 0)); t = bpy.context.object; t.data.materials.append(m_dark); bpy.ops.object.shade_smooth(); bk.move(t, C)
    for k in range(12):
        a = k * math.pi / 6; bk.move(bk.cyl("tick", (1.0 + 0.15 * math.sin(a), Y1 - 0.055, 2.05 + 0.15 * math.cos(a)), (1.0 + 0.175 * math.sin(a), Y1 - 0.055, 2.05 + 0.175 * math.cos(a)), 0.006, m_dark, 6), C)
    for (a, L, r) in [(math.radians(-60), 0.1, 0.009), (math.radians(40), 0.15, 0.006)]: bk.move(bk.cyl("hand", (1.0, Y1 - 0.06, 2.05), (1.0 + L * math.sin(a), Y1 - 0.06, 2.05 + L * math.cos(a)), r, m_dark, 6), C)
    # steel shelving x 1.7..2.9 with folded kit
    def shelving(x0, x1, y0, y1, levels, fill):
        for (x, y) in [(x0, y0), (x1, y0), (x0, y1), (x1, y1)]: bk.move(bk.box("upright", x - 0.02, y - 0.02, 0, x + 0.02, y + 0.02, levels[-1] + 0.5, m_steelB), C)
        for li, z in enumerate(levels):
            bk.move(bk.box("shelf", x0 - 0.02, y0 - 0.02, z - 0.03, x1 + 0.02, y1 + 0.02, z, m_steelB, bevel=0.003), C); fill(li, z)
    def fillA(li, z):
        cols = [m_blue, m_red, m_yel, m_grn, m_orgc, m_white, m_pnk]
        for k in range(3): kit.folded(C, 1.92 + k * 0.38, Y1 - 0.26, z, rs.randint(3, 8), cols[(li * 3 + k) % 7], w=0.32, d=0.38, rs=rs)
    shelving(1.72, 2.9, Y1 - 0.48, Y1 - 0.04, [0.25, 0.8, 1.35, 1.9], fillA)
    # ---- left wall: boot racks, cones, ball bag, bibs on hooks
    def fillL(li, z):
        if li < 2:
            for k in range(7):
                y = -1.9 + k * 0.36
                for d in (-0.07, 0.07):
                    b = bk.box("boot", X0 + 0.1, y + d - 0.045, z, X0 + 0.36, y + d + 0.045, z + 0.09, bk.pbr(f"boot{(k + li) % 4}", ["#16161a", "#f4f1ea", "#e23a3a", "#1f1f24"][(k + li) % 4], rough=0.35, coat=0.3), bevel=0.03); bk.move(b, C)
                    bk.move(bk.box("bootc", X0 + 0.1, y + d - 0.04, z + 0.07, X0 + 0.2, y + d + 0.04, z + 0.15, bk.pbr("bootcuff", "#101013", rough=0.5), bevel=0.02), C)
        else:
            for k in range(6): kit.folded(C, X0 + 0.25, -1.85 + k * 0.42, z, rs.randint(3, 7), [m_blue, m_yel, m_red, m_white, m_grn][(k + li) % 5], w=0.36, d=0.3, rs=rs)
    shelving(X0 + 0.06, X0 + 0.46, -2.1, 0.5, [0.18, 0.62, 1.1, 1.6], fillL)
    for k in range(5):
        z = 0.0 + k * 0.06
        bpy.ops.mesh.primitive_cone_add(vertices=24, radius1=0.13, radius2=0.03, depth=0.36, location=(X0 + 0.5, 1.2, z + 0.18)); c = bpy.context.object; c.data.materials.append(m_org); bpy.ops.object.shade_smooth(); bk.move(c, C)
    bk.move(bk.box("conebase", X0 + 0.32, 1.02, 0, X0 + 0.68, 1.38, 0.02, m_org), C)
    # ball net hanging on the left wall
    m_ball = bk.pbr("ballw", "#f4f3ee", rough=0.4, noise=0.05)
    for k, (dy, dz) in enumerate([(0, 0), (0.2, 0.05), (-0.18, 0.08), (0.05, 0.25), (-0.12, 0.3), (0.16, 0.3), (0.02, 0.5)]):
        bpy.ops.mesh.primitive_uv_sphere_add(radius=0.11, segments=24, ring_count=12, location=(X0 + 0.2 + (k % 2) * 0.1, 1.95 + dy, 0.75 + dz)); b = bpy.context.object; b.data.materials.append(m_ball); bpy.ops.object.shade_smooth(); bk.move(b, C)
    bk.move(bk.cyl("ballhook", (X0, 1.95, 1.6), (X0 + 0.2, 1.95, 1.55), 0.012, m_steel, 8), C)
    bk.move(bk.cyl("ballrope", (X0 + 0.2, 1.95, 1.55), (X0 + 0.22, 1.97, 1.3), 0.008, m_white, 6), C)
    # ---- right wall: rail of blue shirts, ironing board
    bk.move(bk.cyl("rail", (X1 - 0.35, -2.6, 1.95), (X1 - 0.35, 1.5, 1.95), 0.016, m_steel, 12), C)
    for y in (-2.6, -0.55, 1.5): bk.move(bk.cyl("railarm", (X1, y, 2.05), (X1 - 0.35, y, 1.95), 0.012, m_steel, 8), C)
    for k in range(19):
        y = -2.45 + k * 0.21
        kit.shirt(C, X1 - 0.35, y, 1.95, math.pi / 2 + rs.uniform(-0.12, 0.12), m_blue if k % 6 != 5 else m_white, m_white if k % 6 != 5 else m_blue, m_steel, sway=rs.uniform(-0.04, 0.04))
    # ironing board + iron
    bk.move(bk.box("iboard", 1.25, -1.75, 0.86, 2.45, -1.4, 0.89, bk.pbr("iboard", PNK, rough=0.9, noise=0.1, bump=0.3, bscale=200), bevel=0.012), C)
    for (a, b) in [((1.45, -1.72, 0.86), (2.25, -1.43, 0.0)), ((2.25, -1.72, 0.86), (1.45, -1.43, 0.0))]: bk.move(bk.cyl("ileg", a, b, 0.012, m_steel, 8), C)
    bk.move(bk.box("iron", 1.95, -1.66, 0.89, 2.2, -1.52, 0.95, m_steel, bevel=0.02), C); bk.move(bk.box("ironh", 1.98, -1.62, 0.99, 2.17, -1.56, 1.02, m_dark, bevel=0.012), C)
    for x in (2.0, 2.15): bk.move(bk.cyl("ironp", (x, -1.59, 0.95), (x, -1.59, 0.99), 0.012, m_dark, 8), C)
    # ---- folding table with stacks and a heap of socks
    TX0, TX1, TY0, TY1, TZT = -0.95, 0.95, 0.5, 1.2, 0.9
    bk.move(bk.box("ftable", TX0, TY0, TZT - 0.04, TX1, TY1, TZT, m_wood, bevel=0.008), C)
    for (x, y) in [(TX0 + 0.06, TY0 + 0.06), (TX1 - 0.06, TY0 + 0.06), (TX0 + 0.06, TY1 - 0.06), (TX1 - 0.06, TY1 - 0.06)]: bk.move(bk.box("fleg", x - 0.02, y - 0.02, 0, x + 0.02, y + 0.02, TZT - 0.04, m_steelB), C)
    bk.move(bk.box("frail", TX0 + 0.06, TY0 + 0.05, 0.2, TX1 - 0.06, TY0 + 0.07, 0.23, m_steelB), C); bk.move(bk.box("frail", TX0 + 0.06, TY1 - 0.07, 0.2, TX1 - 0.06, TY1 - 0.05, 0.23, m_steelB), C)
    kit.folded(C, -0.68, 0.86, TZT, 7, m_blue, w=0.34, d=0.4, rs=rs); kit.folded(C, -0.3, 0.9, TZT, 4, m_yel, w=0.34, d=0.4, rs=rs)
    m_sock = bk.pbr("sock", "#f3f1ea", rough=0.95, noise=0.06, bump=0.5, bscale=260)
    for k in range(46):
        a = rs.uniform(0, 6.28); r = rs.uniform(0, 0.21) ** 0.8 * 0.21 ** 0.2; zz = TZT + 0.035 + (0.21 - r) * 0.75 * rs.uniform(0.0, 1)
        s = bk.cyl("sockroll", (0.62 + r * math.cos(a) - 0.045, 0.84 + r * math.sin(a), zz), (0.62 + r * math.cos(a) + 0.045, 0.84 + r * math.sin(a), zz), 0.036, [m_sock, m_blue, m_sock, m_red, m_sock, m_yel][k % 6], 12); s.rotation_euler = (0, 0, rs.uniform(0, 3)); bk.move(s, C)
    bk.move(bk.cyl("spray", (0.2, 1.05, TZT), (0.2, 1.05, TZT + 0.2), 0.04, bk.pbr("spray", "#7fd1e8", rough=0.2, coat=0.5), 16), C); bk.move(bk.box("sprayh", 0.17, 1.0, TZT + 0.2, 0.23, 1.08, TZT + 0.27, m_dark, bevel=0.01), C)
    # laundry bags on the floor, wet-floor sign, floor drain, bucket
    for k, (x, y, m) in enumerate([(-1.9, 0.9, m_red), (-2.15, 0.35, m_blue), (2.3, 0.6, m_grn)]):
        bpy.ops.mesh.primitive_uv_sphere_add(radius=0.3, segments=24, ring_count=14, location=(x, y, 0.27)); b = bpy.context.object; b.scale = (1, 0.9, 0.95); b.data.materials.append(m); bpy.ops.object.shade_smooth()
        md = b.modifiers.new("d", "DISPLACE"); tx = bpy.data.textures.new("bagn", "CLOUDS"); tx.noise_scale = 0.3; md.texture = tx; md.strength = 0.1; bk.move(b, C)
        bk.move(bk.cyl("bagneck", (x, y, 0.5), (x + 0.03, y, 0.66), 0.07, m, 12), C)
    m_sign = bk.pbr("wetsign", "#f2c81e", rough=0.4)
    for sg in (-1, 1):
        s = bk.box("wsign", -0.15, -0.008, 0, 0.15, 0.008, 0.6, m_sign, bevel=0.004); s.location = (-2.2, -1.2 + sg * 0.1, 0.29); s.rotation_euler = (sg * 0.32, 0, 0.5); bk.move(s, C)
    bk.move(bk.cyl("drain", (0.3, -0.9, 0.0), (0.3, -0.9, 0.004), 0.09, m_steelB, 24), C)
    bk.move(bk.cyl("bucket", (-2.55, -2.9, 0), (-2.55, -2.9, 0.3), 0.16, bk.pbr("bucket", "#d43a34", rough=0.4), 24), C)
    bk.move(bk.cyl("mop", (-2.55, -2.9, 0.05), (-2.85, -3.3, 1.5), 0.014, m_wood, 8), C)
    # noticeboard on the right wall beyond the rail, door on the front wall (behind the camera)
    bk.move(bk.box("cork", X1 - 0.03, 1.75, 1.2, X1, 2.4, 1.9, bk.pbr("cork", "#b98a55", rough=0.9, noise=0.3, nscale=40), bevel=0.004), C)
    for k in range(5): bk.move(bk.box("note", X1 - 0.036, 1.8 + (k % 3) * 0.2, 1.3 + (k // 3) * 0.3 + (k % 2) * 0.05, X1 - 0.03, 1.95 + (k % 3) * 0.2, 1.5 + (k // 3) * 0.3 + (k % 2) * 0.05, bk.pbr(f"note{k}", ["#f6f3ea", "#f2e36a", "#f6f3ea", "#9fd0f0", "#f6f3ea"][k], rough=0.7)), C)
    bk.move(bk.box("door", -0.45, Y0, 0, 0.45, Y0 + 0.05, 2.05, bk.pbr("lavdoor", BLUE_D, rough=0.4, coat=0.3), bevel=0.006), C)
    # ---- two clothes lines across the room with socks and shirts pegged on them
    m_line = bk.pbr("cline", "#e8e4d8", rough=0.8)
    for li, (y, z) in enumerate([(1.55, 2.38), (2.05, 2.22)]):
        bk.move(bk.cyl("cline", (X0, y, z), (X1, y, z), 0.004, m_line, 6), C)
        x = X0 + 0.25; k = 0
        while x < X1 - 0.2:
            r = rs.random()
            if r < 0.34 and li == 1:
                tw = bk.box("ltowel", -0.2, -0.008, -0.5, 0.2, 0.008, 0.0, [m_red, m_yel, m_grn, m_orgc, m_pnk, m_blue][k % 6], bevel=0.006); tw.location = (x + 0.22, y, z - 0.25); tw.rotation_euler = (rs.uniform(-0.05, 0.05), 0, 0); bk.move(tw, C); x += 0.5
            else:
                col = [m_white, m_blue, m_red, m_yel, m_white, m_grn, m_pnk][k % 7]
                kit.sock(C, x, y, z, rs.uniform(-0.1, 0.1) + (math.pi if k % 5 == 3 else 0), col, m_blue if col is not m_blue else m_white, sway=rs.uniform(-0.06, 0.06)); x += rs.uniform(0.2, 0.3)
            k += 1
    # ---- ceiling: pipes, duct, cable tray, strip lights
    for (y, r, m) in [(1.9, 0.05, m_pipe), (2.08, 0.035, m_pipeR), (2.2, 0.03, m_pipe)]:
        bk.move(bk.cyl("cpipe", (X0, y, H - 0.14 - r), (X1, y, H - 0.14 - r), r, m, 14), C)
        for x in (-2.2, -0.6, 1.0, 2.5): bk.move(bk.box("pclamp", x - 0.02, y - r - 0.012, H - 0.14 - 2 * r - 0.012, x + 0.02, y + r + 0.012, H, m_steelB), C)
    bk.move(bk.box("duct", -2.6, -3.5, H - 0.42, -1.9, 2.5, H - 0.06, m_steelB, bevel=0.01), C)
    for y in (-2.4, -1.0, 0.4, 1.6): bk.move(bk.box("ductseam", -2.61, y - 0.015, H - 0.43, -1.89, y + 0.015, H - 0.05, m_steel), C)
    bk.move(bk.cyl("vpipe", (2.75, Y1 - 0.08, 0), (2.75, Y1 - 0.08, H), 0.045, m_pipe, 14), C)
    for (x, y) in [(0.2, 0.6), (0.2, -1.8)]:
        bk.move(bk.box("fixture", x - 0.75, y - 0.09, H - 0.07, x + 0.75, y + 0.09, H, bk.pbr("fixture", "#e8e8e4", rough=0.5)), C)
        for d in (-0.04, 0.04): bk.move(bk.cyl("tube", (x - 0.7, y + d, H - 0.085), (x + 0.7, y + d, H - 0.085), 0.016, bk.emit("tubeglow", "#f2f6ff", 14.0), 10), C)
        light(C, "fl", "AREA", (x, y, H - 0.12), 200, (1.0, 0.97, 0.9), size=1.4, size_y=0.25)
    # warm glow of the dryers, a soft frontal fill from the door side and a cool rim from the right
    light(C, "dryglow", "POINT", (-1.87, WY - 0.3, 1.4), 9, (1.0, 0.72, 0.4), size=0.2)
    light(C, "fill", "AREA", (0.6, -3.2, 2.2), 70, (1.0, 0.95, 0.88), size=2.0, look=(0, 1.0, 1.0))
    w = bpy.data.worlds.new("lavworld"); sc.world = w; w.use_nodes = True; w.node_tree.nodes["Background"].inputs[0].default_value = (0.02, 0.022, 0.026, 1); w.node_tree.nodes["Background"].inputs[1].default_value = 1.0

if __name__ == "__main__":
    sc = bk.reset(); build(sc); kit.basket(sc, at=(1.75, -0.2, 0), yaw=0.25); bk.setup_render(sc)
    bpy.ops.wm.save_as_mainfile(filepath="/home/user/cesto/sets/lav.blend"); print("saved lav")
