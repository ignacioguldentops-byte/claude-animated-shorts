# The home dressing room: wooden cubbies with a bench all round, a blue shirt hanging in each place, boots under the bench,
# a tactics board on an easel, a massage table, a table with bottles and fruit. Z-up metres; room x -3.5..3.5,
# y -3.5..2.5, z 0..2.8. Back wall at y = 2.5; the door to the corridor on the right wall (x = 3.5, y -2.6..-1.7).
import bpy, bmesh, math, random, os, sys
import numpy as np
from mathutils import Vector
sys.path.insert(0, "/home/user/cesto")
import bk, kit
from bk import hexc
from kit import light, BLUE, BLUE_D, RED, YEL, GRN, ORG, PNK, TEAL
from fede_tex import wood_png

def board_png():
    """tactics board: a green pitch with white lines on a white board"""
    N = 1024; y, x = np.mgrid[0:N, 0:N] / N
    col = np.ones((N, N, 3)) * np.array([0.95, 0.95, 0.93])
    inp = (x > 0.08) & (x < 0.92) & (y > 0.08) & (y < 0.92)
    col = np.where(inp[..., None], np.array([0.22, 0.55, 0.30]) * (0.94 + 0.1 * ((y * 10).astype(int) % 2))[..., None], col)
    ln = (np.abs(y - 0.5) < 0.004) | (np.abs(np.hypot(x - 0.5, y - 0.5) - 0.1) < 0.004)
    for yy in (0.08, 0.92):
        ln |= (np.abs(x - 0.5) < 0.2) & (np.abs(np.abs(y - yy) - 0.14) < 0.004) | (np.abs(np.abs(x - 0.5) - 0.2) < 0.004) & (np.abs(y - yy) < 0.14)
    ln |= ((np.abs(x - 0.08) < 0.004) | (np.abs(x - 0.92) < 0.004)) & (y > 0.08) & (y < 0.92) | ((np.abs(y - 0.08) < 0.004) | (np.abs(y - 0.92) < 0.004)) & (x > 0.08) & (x < 0.92)
    col = np.where((ln & (x > 0.07) & (x < 0.93) & (y > 0.07) & (y < 0.93))[..., None], np.array([0.97, 0.97, 0.95]), col)
    return bk.save_png(np.clip(col, 0, 1), "tboard")

def rubber_png():
    N = 1024; rs = np.random.RandomState(8); sp = rs.rand(N, N); base = np.array([0.10, 0.50, 0.20])
    col = np.ones((N, N, 3)) * base; col = np.where((sp > 0.94)[..., None], col * 1.5, col); col = np.where((sp < 0.05)[..., None], col * 0.6, col)
    col = col * (0.8 + 0.3 * bk.fbm(N, N, 5, seed=3, base=3)[..., None])
    return bk.save_png(np.clip(col, 0, 1), "turffloor")

def build(sc):
    rs = random.Random(9)
    C = bk.collection("vest")
    X0, X1, Y0, Y1, H = -3.5, 3.5, -3.5, 2.5, 2.8
    m_floor = bk.imgmat("rubber", rubber_png(), rough=0.55, bump=0.08, spec=0.4)
    m_wall = bk.pbr("vwall", "#fbe08a", rough=0.8, noise=0.05, nscale=2.5, bump=0.05, bscale=90)
    m_ceil = bk.pbr("vceil", "#ecebe6", rough=0.9, noise=0.05, bump=0.15, bscale=120)
    m_wood = bk.imgmat("lockwood", wood_png("lockwood2", (0.80, 0.47, 0.17), (0.56, 0.29, 0.09), seed=4), rough=0.38, bump=0.02, scale=(2, 2), spec=0.55)
    m_woodD = bk.imgmat("lockwoodD", wood_png("lockwoodD2", (0.48, 0.24, 0.08), (0.28, 0.13, 0.04), seed=6), rough=0.4, bump=0.02, scale=(2, 2))
    m_blue = bk.pbr("kitblue", BLUE, rough=0.8, noise=0.12, bump=0.3, bscale=180)
    m_blueD = bk.pbr("kitblueD", BLUE_D, rough=0.8, noise=0.12, bump=0.3, bscale=180)
    m_white = bk.pbr("towel", "#f1efe8", rough=0.95, noise=0.08, bump=0.5, bscale=220)
    m_steel = bk.pbr("steel", "#c3c7cc", rough=0.3, metal=1.0, noise=0.1)
    m_dark = bk.pbr("darkplastic", "#23252b", rough=0.4)
    m_yel = bk.pbr("bibyellow", YEL, rough=0.8, noise=0.1, bump=0.3, bscale=180); m_red = bk.pbr("bibred", RED, rough=0.8, noise=0.1, bump=0.3, bscale=180)
    m_pad = bk.pbr("pad", RED, rough=0.5, noise=0.2, bump=0.2, bscale=40, coat=0.2)
    fl = bk.plane("floor", X1 - X0, Y1 - Y0, (0, (Y0 + Y1) / 2, 0), mat=m_floor); bk.move(fl, C); kit.uvscale(fl, 0.5, 0.5)
    ce = bk.plane("ceiling", X1 - X0, Y1 - Y0, (0, (Y0 + Y1) / 2, H), (math.pi, 0, 0), m_ceil); bk.move(ce, C)
    for (p0, p1) in [((X0, Y1), (X1, Y1)), ((X1, Y1), (X1, Y0)), ((X1, Y0), (X0, Y0)), ((X0, Y0), (X0, Y1))]: kit.wallplane(C, "wall", p0, p1, 0, H, m_wall, 1)
    # white rectangle mat in the middle of the floor (plain: no crest)
    bk.move(bk.box("mat", -1.5, -1.9, 0.0, 1.5, 0.6, 0.012, bk.pbr("mat", "#f4f1ea", rough=0.7, noise=0.08, bump=0.2, bscale=160), bevel=0.004), C)
    bk.move(bk.box("matin", -1.3, -1.7, 0.012, 1.3, 0.4, 0.016, bk.pbr("matin", BLUE, rough=0.7, noise=0.1, bump=0.2, bscale=160)), C)
    # blue band round the walls above the cubbies + ceiling cove
    for (a, b) in [((X0, Y1 - 0.012, 2.12), (X1, Y1, 2.3)), ((X0, Y0, 2.12), (X0 + 0.012, Y1, 2.3)), ((X1 - 0.012, Y0, 2.12), (X1, Y1, 2.3))]: bk.move(bk.box("band", *a, *b, bk.pbr("band", BLUE, rough=0.4, coat=0.3)), C)
    # ---- cubbies: back wall and both side walls
    SEAT, D, TOP, PW = 0.46, 0.5, 1.98, 0.78
    def cubby_run(n, origin, ux, uy, nx, ny, skip=()):
        """n places from origin along (ux, uy); (nx, ny) = direction into the room"""
        def P(a, d, z): return (origin[0] + ux * a + nx * d, origin[1] + uy * a + ny * d, z)
        def bx(name, a0, d0, z0, a1, d1, z1, mat, bevel=0.0):
            p, q = P(a0, d0, z0), P(a1, d1, z1); return bk.move(bk.box(name, min(p[0], q[0]), min(p[1], q[1]), z0, max(p[0], q[0]), max(p[1], q[1]), z1, mat, bevel=bevel), C)
        Ltot = n * PW
        bx("lback", 0, 0, 0, Ltot, 0.03, TOP, m_wood)
        bx("lseat", 0, 0, SEAT - 0.05, Ltot, D, SEAT, m_wood, 0.008); bx("lplinth", 0, 0.06, 0, Ltot, 0.1, SEAT - 0.05, m_woodD)
        bx("ltop", 0, 0, TOP - 0.03, Ltot, D * 0.8, TOP, m_wood, 0.006); bx("lshelf", 0, 0, 1.62, Ltot, D * 0.7, 1.65, m_wood, 0.004)
        yaw = math.atan2(ny, nx) + math.pi / 2   # shirts face into the room
        for i in range(n + 1): bx("ldiv", i * PW - 0.015, 0, SEAT, i * PW + 0.015, D * 0.8, TOP, m_woodD, 0.004)
        for i in range(n):
            if i in skip: continue
            a = (i + 0.5) * PW
            p = P(a, 0.16, 1.56); kit.shirt(C, p[0], p[1], p[2], yaw + rs.uniform(-0.08, 0.08), m_blue, m_white, m_steel, s=1.0)
            p = P(a, 0.06, 1.58); bk.move(bk.cyl("lhook", P(a, 0.03, 1.58), P(a, 0.16, 1.57), 0.008, m_steel, 8), C)
            # white shorts folded + socks on the seat, towel roll and wash bag on the shelf, boots under the bench
            q = P(a - 0.16, 0.25, SEAT); kit.folded(C, q[0], q[1], SEAT, 2, [m_white, m_yel, m_white, m_blue][i % 4], w=0.26, d=0.22, rs=rs)
            q = P(a + 0.2, 0.2, 1.65); r = bk.cyl("towelroll", P(a + 0.08, 0.2, 1.72), P(a + 0.3, 0.2, 1.72), 0.065, [m_white, m_yel, m_blue, m_red][i % 4], 16); bk.move(r, C)
            q = P(a - 0.2, 0.2, 1.65); b = bk.box("washbag", q[0] - 0.09, q[1] - 0.09, 1.65, q[0] + 0.09, q[1] + 0.09, 1.76, [m_red, m_blueD, m_yel][i % 3], bevel=0.03); bk.move(b, C)
            for dd in (-0.09, 0.09):
                q = P(a + 0.12 + dd, 0.3, 0); col = ["#16161a", "#f4f1ea", "#e23a3a", "#f2c81e", "#2a8a4a"][(i * 3) % 5]
                b = bk.box("boot", q[0] - 0.05, q[1] - 0.05, 0, q[0] + 0.05, q[1] + 0.05, 0.1, bk.pbr(f"vboot{(i * 3) % 5}", col, rough=0.35, coat=0.3), bevel=0.03)
                b.scale = (1 + 1.6 * abs(nx), 1 + 1.6 * abs(ny), 1); bk.move(b, C)
    cubby_run(9, (X0, Y1), 1, 0, 0, -1)                    # back wall
    cubby_run(7, (X0, Y0 + 0.2), 0, 1, 1, 0, skip=())      # left wall
    cubby_run(4, (X1, Y1 - 0.5), 0, -1, -1, 0)             # right wall (up to the door)
    # ---- door to the corridor on the right wall, with a porthole
    DY0, DY1 = -2.6, -1.7
    bk.move(bk.box("vdoorframe", X1 - 0.06, DY0 - 0.06, 0, X1, DY1 + 0.06, 2.16, m_woodD), C)
    bk.move(bk.box("vdoor", X1 - 0.07, DY0, 0, X1 - 0.03, DY1, 2.1, bk.pbr("vdoor", BLUE_D, rough=0.35, coat=0.4), bevel=0.006), C)
    bk.move(bk.cyl("porthole", (X1 - 0.075, (DY0 + DY1) / 2, 1.55), (X1 - 0.06, (DY0 + DY1) / 2, 1.55), 0.17, bk.pbr("portglass", "#b9d6e8", rough=0.1, emis="#cfe6f4", emis_s=1.2), 32), C)
    bpy.ops.mesh.primitive_torus_add(major_radius=0.17, minor_radius=0.02, major_segments=32, minor_segments=8, location=(X1 - 0.075, (DY0 + DY1) / 2, 1.55), rotation=(0, math.pi / 2, 0)); t = bpy.context.object; t.data.materials.append(m_steel); bpy.ops.object.shade_smooth(); bk.move(t, C)
    bk.move(bk.box("vhandle", X1 - 0.12, DY1 - 0.16, 1.0, X1 - 0.07, DY1 - 0.04, 1.03, m_steel, bevel=0.008), C)
    # ---- tactics board on an easel (left of centre, turned to the room)
    tb = bpy.data.objects.new("tboardRoot", None); C.objects.link(tb)
    parts = [bk.box("tb", -0.62, -0.02, 0.95, 0.62, 0.02, 1.95, bk.pbr("tbframe", "#d9dce0", rough=0.3, metal=0.8), bevel=0.01)]
    pl = bk.plane("tbface", 1.16, 0.92, (0, -0.022, 1.45), (math.pi / 2, 0, 0), bk.imgmat("tboard", board_png(), rough=0.18, spec=0.6)); parts.append(pl)
    for sx in (-0.5, 0.5):
        parts.append(bk.cyl("tbleg", (sx, 0.0, 1.9), (sx * 1.15, -0.25, 0), 0.016, m_steel, 8)); parts.append(bk.cyl("tbleg", (sx, 0.0, 1.9), (sx * 1.05, 0.4, 0), 0.016, m_steel, 8))
    parts.append(bk.box("tbtray", -0.6, -0.08, 0.92, 0.6, -0.02, 0.95, m_steel))
    for k, (mx, mz, col) in enumerate([(-0.3, 1.25, BLUE), (-0.1, 1.2, BLUE), (0.12, 1.25, BLUE), (0.3, 1.2, BLUE), (-0.2, 1.42, BLUE), (0.2, 1.42, BLUE), (0.0, 1.55, BLUE), (-0.25, 1.68, "#d33a34"), (0.0, 1.72, "#d33a34"), (0.25, 1.68, "#d33a34"), (0.1, 1.38, "#d33a34")]):
        parts.append(bk.cyl("magnet", (mx, -0.024, mz), (mx, -0.036, mz), 0.03, bk.pbr(f"mag{col}", col, rough=0.3, coat=0.5), 16))
    for k, col in enumerate(["#d33a34", "#1f1f24", "#2a8a4a"]): parts.append(bk.cyl("marker", (-0.4 + k * 0.1, -0.05, 0.955), (-0.28 + k * 0.1, -0.05, 0.955), 0.01, bk.pbr(f"marker{k}", col, rough=0.4), 8))
    for o in parts:
        bk.move(o, C); o.parent = tb
    tb.location = (-1.75, 1.15, 0); tb.rotation_euler = (0, 0, 0.5)
    # ---- massage table (right) and the drinks table (centre back)
    bk.move(bk.box("mtable", 1.2, 0.3, 0.62, 3.0 - 0.9, 1.25 + 0.75, 0.72, m_pad, bevel=0.03), C)
    for (x, y) in [(1.28, 0.4), (2.02, 0.4), (1.28, 1.9), (2.02, 1.9)]: bk.move(bk.cyl("mleg", (x, y, 0), (x, y, 0.62), 0.02, m_steel, 10), C)
    bk.move(bk.box("mtowel", 1.22, 0.9, 0.72, 2.08, 1.5, 0.74, m_white, bevel=0.006), C); bk.move(bk.cyl("mroll", (1.3, 1.85, 0.79), (2.0, 1.85, 0.79), 0.07, m_white, 16), C)
    bk.move(bk.box("dtable", -0.6, 0.95, 0.7, 0.6, 1.5, 0.74, m_wood, bevel=0.008), C)
    for (x, y) in [(-0.54, 1.0), (0.54, 1.0), (-0.54, 1.45), (0.54, 1.45)]: bk.move(bk.box("dleg", x - 0.02, y - 0.02, 0, x + 0.02, y + 0.02, 0.7, m_steel), C)
    m_pet = bk.pbr("pet", "#bfe3f4", rough=0.1, spec=0.8, coat=0.6)
    for k in range(10):
        x, y = -0.5 + (k % 5) * 0.11, 1.32 + (k // 5) * 0.1
        bk.move(bk.cyl("bottle", (x, y, 0.74), (x, y, 0.93), 0.032, m_pet, 14), C); bk.move(bk.cyl("bcap", (x, y, 0.93), (x, y, 0.96), 0.018, bk.pbr("bcap", BLUE, rough=0.4), 10), C)
    for k in range(4):
        x = 0.2 + k * 0.1; bk.move(bk.cyl("isoton", (x, 1.38, 0.74), (x, 1.38, 0.9), 0.034, bk.pbr(f"iso{k % 2}", ["#f08a2c", "#3fb85a"][k % 2], rough=0.2, coat=0.5), 14), C)
    m_ban = bk.pbr("banana", "#f2d23a", rough=0.5, noise=0.1)
    bk.move(bk.cyl("bowl", (0.2, 1.1, 0.74), (0.2, 1.1, 0.8), 0.17, bk.pbr("bowl", "#f4f1ea", rough=0.2, coat=0.5), 28), C)
    for k in range(5):
        a = k * 1.2; b = bk.cyl("banana", (0.2 - 0.1 * math.cos(a), 1.1 - 0.1 * math.sin(a), 0.84 + k * 0.012), (0.2 + 0.1 * math.cos(a), 1.1 + 0.1 * math.sin(a), 0.85 + k * 0.012), 0.022, m_ban, 10); bk.move(b, C)
    for k in range(3):
        bpy.ops.mesh.primitive_uv_sphere_add(radius=0.04, segments=16, ring_count=10, location=(-0.3 + k * 0.09, 1.08, 0.78)); o = bpy.context.object; o.data.materials.append(bk.pbr("orange", "#f08a2c", rough=0.5, bump=0.3, bscale=200)); bpy.ops.object.shade_smooth(); bk.move(o, C)
    # a ball and a kit bag on the floor, a bin
    bpy.ops.mesh.primitive_uv_sphere_add(radius=0.11, segments=24, ring_count=12, location=(-2.3, -0.9, 0.11)); b = bpy.context.object; b.data.materials.append(bk.pbr("ballw", "#f4f3ee", rough=0.4)); bpy.ops.object.shade_smooth(); bk.move(b, C)
    bk.move(bk.box("kitbag", 2.2, -0.9, 0, 2.95, -0.5, 0.34, bk.pbr("kitbagO", ORG, rough=0.6, noise=0.1, bump=0.2, bscale=120), bevel=0.1), C); bk.move(bk.box("kitbagstrap", 2.3, -0.72, 0.33, 2.85, -0.68, 0.37, m_dark, bevel=0.01), C)
    bk.move(bk.cyl("bin", (-3.0, -3.1, 0), (-3.0, -3.1, 0.5), 0.2, m_steel, 24), C)
    # wall clock + framed pictures on the back wall above the cubbies
    for k, x in enumerate((-2.4, -0.9, 0.9, 2.4)):
        bk.move(bk.box("frame", x - 0.42, Y1 - 0.03, 2.36, x + 0.42, Y1, 2.74 - 0.04, m_woodD, bevel=0.004), C)
        kit.tplane("pic", 0.76, 0.28, (x, Y1 - 0.032, 2.53), (math.pi / 2, 0, 0), bk.imgmat(f"picture{k}", kit.picture_png(k), rough=0.3), C)
    # ---- lights: downlights in the ceiling + soft front fill
    for (x, y) in [(-2.2, 1.2), (0, 1.2), (2.2, 1.2), (-2.2, -1.2), (0, -1.2), (2.2, -1.2)]:
        bk.move(bk.cyl("dlight", (x, y, H - 0.012), (x, y, H), 0.13, bk.emit("dglow", "#fff4e2", 5.0), 24), C)
        light(C, "dl", "AREA", (x, y, H - 0.04), 62, (1.0, 0.96, 0.88), size=0.3)
    for (a, b) in [((X0 + 0.5, 2.38), (X1 - 0.5, 2.38))]:
        light(C, "cubbyglow", "AREA", (0, 2.2, 2.06), 36, (1.0, 0.9, 0.75), size=5.5, size_y=0.1, look=(0, 2.3, 0))
    light(C, "fill", "AREA", (0.5, -3.2, 2.1), 40, (0.95, 0.97, 1.0), size=2.5, look=(0, 1.0, 1.0))
    w = bpy.data.worlds.new("vworld"); sc.world = w; w.use_nodes = True; w.node_tree.nodes["Background"].inputs[0].default_value = (0.02, 0.022, 0.026, 1)

if __name__ == "__main__":
    sc = bk.reset(); build(sc); kit.basket(sc, at=(1.3, -1.6, 0), yaw=0.2); bk.setup_render(sc)
    bpy.ops.wm.save_as_mainfile(filepath="/home/user/cesto/sets/vest.blend"); print("saved vest")
