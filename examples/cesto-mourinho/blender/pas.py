# The corridor under the stand, running along x (-12..12), 2.6 m wide (y -1.3..1.3), 2.7 m high. Blue dado, white upper
# wall, doors on the +y wall (the home dressing room door at x = 0), framed pictures, pipes and strip lights on the
# ceiling, a bench, a fire extinguisher, and at the +x end the mouth of the tunnel with the green glow of the pitch.
import bpy, bmesh, math, random, os, sys
import numpy as np
from mathutils import Vector
sys.path.insert(0, "/home/user/cesto")
import bk, kit
from bk import hexc
from kit import light, BLUE, BLUE_D, RED, YEL, GRN, ORG, PNK, TEAL

def build(sc):
    rs = random.Random(3)
    C = bk.collection("pas")
    X0, X1, Y0, Y1, H = -12.0, 12.0, -1.3, 1.3, 2.7
    m_floor = bk.imgmat("pasfloor", kit.vinyl_png("vinylred", (0.74, 0.17, 0.13), seed=7), rough=0.22, bump=0.03, spec=0.55)
    m_up = bk.pbr("pasup", "#fbd95e", rough=0.7, noise=0.06, nscale=2.5, bump=0.05, bscale=90)
    m_dado = bk.pbr("pasdado", BLUE, rough=0.35, noise=0.08, nscale=3, bump=0.04, bscale=80, coat=0.3)
    m_ceil = bk.imgmat("pasceil", kit.concrete_png("ceilp", (0.74, 0.74, 0.72)), rough=0.9, bump=0.15, scale=(6, 1))
    m_steel = bk.pbr("steel", "#c3c7cc", rough=0.3, metal=1.0, noise=0.1)
    m_steelB = bk.pbr("steelbrushed", "#aeb3b9", rough=0.42, metal=1.0, noise=0.12, nscale=12)
    m_dark = bk.pbr("darkplastic", "#23252b", rough=0.4)
    m_door = bk.pbr("pasdoor", BLUE_D, rough=0.35, coat=0.4, noise=0.05)
    m_frame = bk.pbr("pasframe", "#f0f0ec", rough=0.4)
    m_wood = bk.pbr("benchwood", "#a9793f", rough=0.5, noise=0.25, nscale=14, bump=0.1, base2="#8a5d2c")
    m_pipe = bk.pbr("pipe", "#c8cdd0", rough=0.45, metal=0.6, noise=0.1)
    m_pipeR = bk.pbr("pipered", "#b8322c", rough=0.45, noise=0.1)
    fl = bk.plane("floor", X1 - X0, Y1 - Y0, ((X0 + X1) / 2, 0, 0), mat=m_floor); bk.move(fl, C); kit.uvscale(fl, 1 / 2.4, 1 / 2.4)
    ce = bk.plane("ceiling", X1 - X0, Y1 - Y0, ((X0 + X1) / 2, 0, H), (math.pi, 0, 0), m_ceil); bk.move(ce, C)
    DZ = 1.15
    for (p0, p1) in [((X0, Y1), (X1, Y1)), ((X1, Y0), (X0, Y0)), ((X0, Y0), (X0, Y1))]:
        kit.wallplane(C, "dado", p0, p1, 0, DZ, m_dado, 1); kit.wallplane(C, "upper", p0, p1, DZ, H, m_up, 1)
    for sy in (Y0, Y1 - 0.025):
        bk.move(bk.box("dadorail", X0, sy, DZ - 0.03, X1, sy + 0.025, DZ + 0.03, bk.pbr("dadorail", "#f2f2ee", rough=0.3, coat=0.3)), C)
        bk.move(bk.box("skirt", X0, sy, 0, X1, sy + 0.025, 0.12, m_dark), C)
    # a blue guide line on the floor
    bk.move(bk.box("guide", X0, -0.06, 0.0, X1, 0.06, 0.003, bk.pbr("guide", "#f8f4e8", rough=0.3, coat=0.3)), C)
    # ---- doors on both walls; every door has a plain pictogram plaque (no words)
    def door(x, side, plaque, ajar=0.0):
        y = Y1 if side > 0 else Y0; s = -side
        bk.move(bk.box("dframe", x - 0.52, y - 0.04 if side > 0 else y, 0, x + 0.52, y if side > 0 else y + 0.04, 2.18, m_frame), C)
        d = bk.box("dleaf", 0, -0.02, 0, 0.92, 0.02, 2.1, bk.pbr("pasdoor" + plaque, plaque, rough=0.35, coat=0.4, noise=0.05), bevel=0.006); d.location = (x - 0.46, y + s * 0.05, 0); d.rotation_euler = (0, 0, s * -ajar); bk.move(d, C)
        if not ajar:
            bk.move(bk.box("dkick", x - 0.44, y + s * 0.07 - 0.004, 0.02, x + 0.44, y + s * 0.07 + 0.004, 0.3, m_steelB), C)
            bk.move(bk.box("dhandle", x + 0.3, y + s * 0.07 - 0.03, 1.0, x + 0.42, y + s * 0.07 + 0.03, 1.03, m_steel, bevel=0.008), C)
        bk.move(bk.box("plaque", x - 0.17, y + s * 0.012 - 0.004, 2.26, x + 0.17, y + s * 0.012 + 0.004, 2.5, bk.pbr("plaquew", "#f8f4e8", rough=0.3, coat=0.4), bevel=0.004), C)
        bk.move(bk.cyl("plaquedot", (x, y + s * 0.02, 2.38), (x, y + s * 0.012, 2.38), 0.07, bk.pbr("plaquedot" + plaque, plaque, rough=0.3), 24), C)
    door(0.0, 1, BLUE)          # home dressing room
    door(-4.6, 1, GRN); door(4.8, 1, RED); door(-2.4, -1, ORG); door(2.6, -1, GRN); door(7.2, -1, TEAL); door(-7.4, -1, RED); door(-8.6, 1, ORG); door(9.0, 1, TEAL)
    # ---- framed pictures between the doors
    for k, (x, side) in enumerate([(-2.3, 1), (2.4, 1), (-6.6, 1), (6.9, 1), (0.1, -1), (-5.0, -1), (5.0, -1), (-9.6, -1), (9.6, -1)]):
        y = Y1 - 0.02 if side > 0 else Y0 + 0.02
        bk.move(bk.box("pframe", x - 0.5, y - 0.02, 1.42, x + 0.5, y + 0.02, 2.14, m_dark, bevel=0.004), C)
        kit.tplane("pic", 0.9, 0.62, (x, y - side * 0.022, 1.78), (math.pi / 2, 0, 0 if side > 0 else math.pi), bk.imgmat(f"picture{k % 3}", kit.picture_png(k % 3), rough=0.25), C)
    # ---- bench, fire extinguisher, trolley of water crates, bin, cones
    bk.move(bk.box("pbench", -3.6, Y0 + 0.04, 0.42, -1.6 - 1.2, Y0 + 0.42, 0.47, m_wood, bevel=0.008), C)
    for x in (-3.5, -2.9): bk.move(bk.box("pbleg", x - 0.02, Y0 + 0.06, 0, x + 0.02, Y0 + 0.4, 0.42, m_steelB), C)
    m_ext = bk.pbr("extred", "#c8281e", rough=0.3, coat=0.5)
    for x in (1.35, -9.0):
        bk.move(bk.cyl("ext", (x, Y0 + 0.12, 0.55), (x, Y0 + 0.12, 1.02), 0.075, m_ext, 20), C); bk.move(bk.cyl("extneck", (x, Y0 + 0.12, 1.02), (x, Y0 + 0.12, 1.1), 0.03, m_dark, 10), C)
        bk.move(bk.box("extlever", x - 0.03, Y0 + 0.06, 1.1, x + 0.08, Y0 + 0.16, 1.13, m_dark, bevel=0.006), C); bk.move(bk.box("extplate", x - 0.12, Y0, 1.3, x + 0.12, Y0 + 0.008, 1.55, m_ext), C)
    for k in range(3): bk.move(bk.box("crate", 5.6, Y1 - 0.5, 0.02 + k * 0.27, 6.2, Y1 - 0.08, 0.27 + k * 0.27, bk.pbr(f"crate{k}", [GRN, YEL, ORG][k], rough=0.5), bevel=0.012), C)
    for k in range(3):
        bpy.ops.mesh.primitive_cone_add(vertices=24, radius1=0.13, radius2=0.03, depth=0.36, location=(-5.9, Y0 + 0.25, 0.18 + k * 0.06)); c = bpy.context.object; c.data.materials.append(bk.pbr("coneorange", "#f0702a", rough=0.5)); bpy.ops.object.shade_smooth(); bk.move(c, C)
    # ---- ceiling services and strip lights every 3 m
    for (y, r, m) in [(-1.0, 0.05, m_pipe), (-0.82, 0.03, m_pipeR), (0.95, 0.06, m_pipe)]:
        bk.move(bk.cyl("cpipe", (X0, y, H - 0.1 - r), (X1, y, H - 0.1 - r), r, m, 14), C)
        for x in np.arange(X0 + 1, X1, 2.0): bk.move(bk.box("pclamp", x - 0.02, y - r - 0.012, H - 0.1 - 2 * r - 0.012, x + 0.02, y + r + 0.012, H, m_steelB), C)
    bk.move(bk.box("tray", X0, 0.35, H - 0.14, X1, 0.65, H - 0.1, m_steelB), C)
    for x in np.arange(-10.5, 10.6, 3.0):
        bk.move(bk.box("fixture", x - 0.65, -0.2, H - 0.06, x + 0.65, 0.0, H, bk.pbr("fixture", "#e8e8e4", rough=0.5)), C)
        bk.move(bk.cyl("tube", (x - 0.6, -0.1, H - 0.075), (x + 0.6, -0.1, H - 0.075), 0.018, bk.emit("tubeglow", "#f2f6ff", 12.0), 10), C)
        light(C, "fl", "AREA", (x, -0.1, H - 0.11), 90, (1.0, 0.97, 0.9), size=1.2, size_y=0.2)
    # exit signs (plain green boxes with a white arrow shape) and the tunnel mouth at +x with the glow of the pitch
    for x in (-6.0, 6.0):
        bk.move(bk.box("exitbox", x - 0.2, -0.05, H - 0.32, x + 0.2, 0.05, H - 0.16, bk.emit("exitglow", "#34d06a", 3.0)), C)
    bk.move(bk.box("endwallL", X1, Y0, 0, X1 + 0.1, -0.9, H, m_up), C); bk.move(bk.box("endwallR", X1, 0.9, 0, X1 + 0.1, Y1, H, m_up), C); bk.move(bk.box("endwallT", X1, -0.9, 2.2, X1 + 0.1, 0.9, H, m_up), C)
    bk.move(bk.plane("pitchglow", 30, 16, (X1 + 9, 0, 3), (0, -math.pi / 2, 0), bk.emit("pitchsky", "#bfe0ff", 1.3)), C)
    bk.move(bk.plane("pitch", 18, 30, (X1 + 9.2, 0, -0.02), (0, 0, 0), bk.pbr("pitchgreen", "#2f8a3a", rough=0.8, noise=0.2, nscale=1)), C)
    light(C, "daylight", "AREA", (X1 + 0.6, 0, 1.4), 160, (0.85, 0.95, 1.0), size=1.8, size_y=2.2, look=(X1 - 6, 0, 1.0))
    # the far (-x) end: double doors
    bk.move(bk.box("enddoors", X0, -0.9, 0, X0 + 0.05, 0.9, 2.15, m_door, bevel=0.006), C)
    bk.move(bk.box("enddoorgap", X0 + 0.05, -0.006, 0, X0 + 0.056, 0.006, 2.15, m_dark), C)
    w = bpy.data.worlds.new("pworld"); sc.world = w; w.use_nodes = True; w.node_tree.nodes["Background"].inputs[0].default_value = (0.02, 0.022, 0.026, 1)

if __name__ == "__main__":
    sc = bk.reset(); build(sc); kit.basket(sc, at=(2.0, -0.1, 0), yaw=0.0); bk.setup_render(sc)
    bpy.ops.wm.save_as_mainfile(filepath="/home/user/cesto/sets/pas.blend"); print("saved pas")
