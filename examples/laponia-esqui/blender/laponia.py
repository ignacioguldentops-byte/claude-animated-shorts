# "Laponia, 1944": a snowy mountain in Lapland (Z up, metres). The Finnish guerrillas' hideout on the ridge at the top
# (x -40..0), the open ski lane straight down the slope towards +X (y ~ 0, forest on both sides), and at the foot the
# soldiers' camp by the valley road (x ~ 250..300): trucks, tents, the sausage tent, a guard tower with a searchlight.
# Cameras look mostly towards +Y, so the props face -Y.
# Run: /home/user/bvenv/bin/python laponia.py  ->  sets/laponia.blend (low golden sun) and sets/laponia_n.blend (night, aurora)
import json, bpy, math, random, os, sys, time
import numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree
sys.path.insert(0, "/home/user/laponia")
import bk
from bk import hexc
import ci as CI
CI.SUN = Vector((0.15, -0.93, 0.33)).normalized()          # low Lapland sun from the south (behind the camera side), ~19 deg high
CI.HAZE = (0.62, 0.70, 0.92, 1)
import circuito_parts as CP
from circuito_parts import MB, V
T0 = time.time()
nn, math_, mixc, mrange, attr, principled, newmat, haze = CI.nn, CI.math_, CI.mixc, CI.mrange, CI.attr, CI.principled, CI.newmat, CI.haze
Ph = CI.Ph; mesh_obj = CI.mesh_obj; scatter = CI.scatter; proto_coll = CI.proto_coll; nsamp = CI.nsamp
def sstep(a, b, x): t = np.clip((np.asarray(x, float) - a) / (b - a), 0, 1); return t * t * (3 - 2 * t)

# ================================================================= ground
ZV = -105.0                          # valley floor
XS0, XS1 = 0.0, 235.0                # the slope
ROAD_X = 272.0                       # the valley road runs along Y
LANE = 12.0                          # half width of the open lane down the slope
def lane_c(x): return 6.0 * np.sin(np.asarray(x, float) / 38.0) * sstep(10, 40, x) * (1 - sstep(200, 240, x))   # the lane wiggles a bit
def height(x, y):
    x = np.asarray(x, float); y = np.asarray(y, float)
    n1 = nsamp(1, x, y, 600.0); n2 = nsamp(2, x, y, 2400.0, 2.2); n3 = nsamp(3, x, y, 90.0)
    prof = ZV * sstep(XS0, XS1, x) + 3.0 * np.sin(x / 9.0) * sstep(20, 60, x) * (1 - sstep(170, 220, x))       # rolls on the slope
    ridge = np.where(x < 0, 0.0 - 0.0 * x, 0.0) * 0
    behind = sstep(-35, -400, x) * (90 + 260 * n1)                                     # peaks behind the ridge
    ay = np.abs(y - lane_c(x))
    side = sstep(LANE, LANE + 40, ay) * (6 + 10 * n3) * sstep(-20, 30, x) * (1 - sstep(220, 260, x))   # the forest banks rise a little
    far = sstep(380, 900, x) * (150 + 420 * n2)                                         # mountains across the valley
    wall = sstep(260, 900, np.abs(y)) * (200 + 500 * n2) * (0.6 + 0.6 * n1)              # valley walls left and right
    bumps = 1.2 * (n3 - 0.5) * sstep(10, 40, x)
    flat_camp = 1 - sstep(30, 70, np.hypot(np.maximum(0, np.abs(x - 275) - 25), np.abs(y)))   # the camp ground is flat
    hide = 1 - sstep(14, 30, np.hypot(x + 12, y - 4))                                     # the hideout's flat spot
    h = prof + behind + side + far + wall + bumps
    h = h * (1 - flat_camp) + (ZV + 0.0) * flat_camp
    return h * (1 - hide) + 0.0 * hide
def terrain(C, mat):
    def axis(c0, c1, step, far, n=24):
        inner = np.arange(c0, c1 + 1e-6, step); lo = c0 - np.geomspace(step, far, n); hi = c1 + np.geomspace(step, far, n)
        return np.concatenate([lo[::-1], inner, hi])
    xs = axis(-80, 360, 1.5, 6000); ys = axis(-140, 140, 1.5, 6000)
    X, Y = np.meshgrid(xs, ys, indexing="xy"); Z = height(X, Y)
    nx, ny = len(xs), len(ys); co = np.stack([X, Y, Z], -1).reshape(-1, 3)
    i = np.arange(nx - 1); j = np.arange(ny - 1); I, J = np.meshgrid(i, j); a = (J * nx + I).ravel()
    quads = np.stack([a, a + 1, a + 1 + nx, a + nx], -1)
    gz = np.gradient(Z, axis=1) / np.gradient(X, axis=1); gy = np.gradient(Z, axis=0) / np.gradient(Y, axis=0); slope = np.hypot(gz, gy)
    road = 1 - sstep(3.2, 4.2, np.abs(X - ROAD_X))
    road = np.maximum(road, (1 - sstep(2.6, 3.4, np.abs(Y + 2))) * sstep(236, 246, X) * (1 - sstep(286, 296, X)))   # the camp's track
    # ski tracks down the lane: three pairs of grooves wiggling
    ly = Y - lane_c(X); trk = np.zeros_like(X)
    for c0, ph in ((-5.0, 0.0), (0.5, 1.7), (6.0, 3.1)):
        cy = c0 + 1.6 * np.sin(X / 7.0 + ph)
        for s in (-0.11, 0.11): trk = np.maximum(trk, 1 - sstep(0.03, 0.07, np.abs(ly - cy - s)))
    trk *= sstep(-6, 4, X) * (1 - sstep(238, 250, X))
    ob = mesh_obj("terrain", co, quads, C, mat, {"rock": sstep(0.95, 1.4, slope).ravel(), "road": road.ravel(), "trk": trk.ravel(),
                                                "u": X.ravel()}, smooth=True)
    bvh = BVHTree.FromPolygons([tuple(v) for v in co], [tuple(q) for q in quads])
    return ob, bvh
def ground(bvh, x, y):
    hit = bvh.ray_cast(V((x, y, 4000)), V((0, 0, -1))); return hit[0].z if hit[0] else 0.0

# ================================================================= materials
def snow_mat(name):
    """fresh snow (blue in shadow, sparkles), rock on steep ground, the packed brown road with tyre ruts, ski tracks"""
    m, nt, out = newmat(name); tc = nn(nt, "ShaderNodeTexCoord")
    n1 = nn(nt, "ShaderNodeTexNoise", i_Scale=0.08, i_Detail=4); nt.links.new(tc.outputs["Object"], n1.inputs["Vector"])
    n2 = nn(nt, "ShaderNodeTexNoise", i_Scale=1.5, i_Detail=6); nt.links.new(tc.outputs["Object"], n2.inputs["Vector"])
    n3 = nn(nt, "ShaderNodeTexNoise", i_Scale=6.0, i_Detail=4); nt.links.new(tc.outputs["Object"], n3.inputs["Vector"])
    vor = nn(nt, "ShaderNodeTexVoronoi", i_Scale=60.0); nt.links.new(tc.outputs["Object"], vor.inputs["Vector"])
    snow = mixc(nt, mrange(nt, n1.outputs["Fac"], 0.3, 0.7), "#eef2fa", "#d9e2f2")
    rock = mixc(nt, mrange(nt, n2.outputs["Fac"], 0.35, 0.65), "#6a5e58", "#4a4248")
    rock = mixc(nt, mrange(nt, n1.outputs["Fac"], 0.45, 0.6), rock, "#eef2f8")
    c = mixc(nt, attr(nt, "rock"), snow, rock)
    road = mixc(nt, mrange(nt, n3.outputs["Fac"], 0.35, 0.65), "#8a7462", "#b8a796")
    road = mixc(nt, mrange(nt, n2.outputs["Fac"], 0.5, 0.62), road, "#e6ebf3")                       # snow left on the road
    c = mixc(nt, attr(nt, "road"), c, road)
    c = mixc(nt, math_(nt, "MULTIPLY", attr(nt, "trk"), 0.55), c, "#9fb6dc")                         # ski grooves (blue shade)
    b = principled(nt, c, 0.55, Specular_IOR_Level=0.45, Subsurface_Weight=0.05)
    sp = mrange(nt, vor.outputs["Distance"], 0.0, 0.06, 1.0, 0.0)
    h = math_(nt, "ADD", n2.outputs["Fac"], math_(nt, "MULTIPLY", sp, 0.2)); h = math_(nt, "SUBTRACT", h, math_(nt, "MULTIPLY", attr(nt, "trk"), 0.8))
    bump = nn(nt, "ShaderNodeBump", i_Strength=0.3, i_Distance=0.2); nt.links.new(h, bump.inputs["Height"]); nt.links.new(bump.outputs["Normal"], b.inputs["Normal"])
    nt.links.new(b.outputs[0], out.inputs["Surface"])
    return haze(m, 6000.0, 0.6)
def tinted_mat(name, attr_name="tint", rough=0.8): return CI.tinted(name, rough, attr_name, 0.2, 3500.0, 1.5, 0.6)
def stripe_mat(name, a, b, n=8.0):
    """awning stripes along U"""
    m, nt, out = newmat(name); uv = nn(nt, "ShaderNodeUVMap"); sp = nn(nt, "ShaderNodeSeparateXYZ"); nt.links.new(uv.outputs[0], sp.inputs[0])
    k = math_(nt, "MODULO", math_(nt, "FLOOR", math_(nt, "MULTIPLY", sp.outputs[0], n)), 2.0)
    bb = principled(nt, mixc(nt, k, a, b), 0.75); nt.links.new(bb.outputs[0], out.inputs["Surface"]); return haze(m, 3000.0)
def mats():
    M = CI.mats()
    M["snow"] = snow_mat("la_snow")
    for k, c in (("p_red", "#e3262a"), ("p_orange", "#ff7a14"), ("p_yellow", "#ffcf1a"), ("p_blue", "#1f63e6"), ("p_green", "#1fb456"),
                 ("p_pink", "#ff4f9a"), ("p_purple", "#8a3cf0"), ("p_teal", "#10b8b0"), ("p_navy", "#183070"), ("p_white", "#f6f4ee")):
        M[k] = Ph("la_" + k, c, rough=0.35, noise=0.05, bump=0.0, coat=0.25)
    M["wood"] = Ph("la_wood", "#b07a48", rough=0.75, noise=0.35, nscale=6, bump=0.25, bscale=20)
    M["wood_dk"] = Ph("la_wooddk", "#6e4226", rough=0.8, noise=0.35, nscale=6, bump=0.3, bscale=20)
    M["log"] = Ph("la_log", "#8a5a36", rough=0.85, noise=0.45, nscale=10, bump=0.4, bscale=30)
    M["snowcap"] = Ph("la_snowcap", "#f4f7fc", rough=0.6, noise=0.1, bump=0.1)
    M["stone"] = Ph("la_stone", "#7d7680", rough=0.8, noise=0.4, nscale=4, bump=0.35, bscale=8)
    M["spruce"] = tinted_mat("la_spruce", "tint", 0.85)
    M["bark"] = Ph("la_bark", "#5a3a26", rough=0.9, noise=0.3, bump=0.3)
    M["army"] = Ph("la_army", "#5e6a52", rough=0.6, noise=0.2, nscale=3, bump=0.1, coat=0.1)        # the trucks: grey-green paint
    M["army_dk"] = Ph("la_armydk", "#3c4436", rough=0.6, noise=0.2, bump=0.1)
    M["canvas"] = Ph("la_canvas", "#9a9a72", rough=0.9, noise=0.3, nscale=8, bump=0.3, bscale=40)
    M["tent"] = Ph("la_tent", "#7f8a62", rough=0.9, noise=0.3, nscale=8, bump=0.3, bscale=40)
    M["tyre"] = Ph("la_tyre", "#1c1c20", rough=0.8, noise=0.1, bump=0.2)
    M["steel"] = Ph("la_steel", "#9aa2ac", rough=0.35, noise=0.1, bump=0.05, metal=0.8) if False else Ph("la_steel", "#9aa2ac", rough=0.35, noise=0.1, bump=0.05)
    M["glass"] = Ph("la_glass", "#1a3a5a", rough=0.04, noise=0.05, bump=0.0, spec=0.9)
    M["sausage"] = Ph("la_sausage", "#c0522e", rough=0.35, noise=0.2, nscale=12, bump=0.1, coat=0.4)
    M["cloth_ck"] = stripe_mat("la_check", "#e8262a", "#fbf8f2", 10.0)
    M["awning"] = stripe_mat("la_awning", "#e8262a", "#fff3d8", 9.0)
    M["awning2"] = stripe_mat("la_awning2", "#1f63e6", "#fff3d8", 9.0)
    M["fire"] = bk.emit("la_fire", "#ff6a10", 6.0); M["fire2"] = bk.emit("la_fire2", "#ffb020", 7.0); M["fire3"] = bk.emit("la_fire3", "#fff0a0", 6.0); M["ember"] = bk.emit("la_ember", "#ff4a10", 5.0)
    M["lamp"] = bk.emit("la_lamp", "#ffd890", 25.0); M["head"] = bk.emit("la_head", "#fff2c8", 8.0)
    M["canvas_k"] = stripe_mat("la_kota", "#c9a77a", "#b8925e", 1.0)
    M["fur"] = Ph("la_fur", "#d8c8b0", rough=0.95, noise=0.4, nscale=20, bump=0.4, bscale=60)
    return M

# ================================================================= prototypes
def spruce_proto(name, M, h=16.0):
    mb = MB(name); mb.cyl((0, 0, -0.5), (0, 0, h * 0.3), 0.28, M["bark"], 6, r1=0.2)
    n = 7
    for k in range(n):
        t = k / n; z0 = h * (0.1 + 0.8 * t); r = h * 0.22 * (1 - t) + 0.4; hh = h * 0.22
        mb.cyl((0, 0, z0), (0, 0, z0 + hh), r, M["spruce"], 12, r1=0.05)
        mb.cyl((0, 0, z0 + hh * 0.3), (0, 0, z0 + hh * 0.95), r * 0.74, M["snowcap"], 12, r1=0.03, cap=False)
    return mb.mesh()
def truck(mb, x, y, z, yaw_y=True, cab_col="army"):
    """a canvas-topped army lorry pointing towards -Y (front at y-), wheels, lamps; ~2.4 x 7 m"""
    M = mb.M_; w = 1.2
    mb.box(x - w, y - 3.6, z + 0.9, x + w, y + 3.4, z + 1.2, M["army_dk"])                                  # chassis
    mb.box(x - w, y - 3.5, z + 1.2, x + w, y - 1.9, z + 2.6, M[cab_col])                                    # cab
    mb.box(x - w + 0.05, y - 4.6, z + 1.0, x + w - 0.05, y - 3.5, z + 2.0, M[cab_col])                      # bonnet
    mb.box(x - w + 0.15, y - 3.55, z + 1.95, x + w - 0.15, y - 3.45, z + 2.45, M["glass"])                  # windscreen
    for s in (-1, 1): mb.box(x + s * w - 0.02 * s, y - 3.1, z + 1.75, x + s * (w + 0.02), y - 2.3, z + 2.4, M["glass"])
    mb.box(x - w + 0.2, y - 4.65, z + 1.05, x + w - 0.2, y - 4.6, z + 1.8, M["steel"])                      # grille
    for s in (-1, 1): mb.cyl((x + s * 0.8, y - 4.6, z + 1.55), (x + s * 0.8, y - 4.72, z + 1.55), 0.16, M["head"], 10)
    mb.box(x - w - 0.1, y - 4.8, z + 0.85, x + w + 0.1, y - 4.62, z + 1.05, M["army_dk"])                   # bumper
    mb.box(x - w, y - 1.8, z + 1.2, x + w, y + 3.4, z + 1.7, M[cab_col])                                    # the bed sides
    # the canvas tilt: arched hoops
    pts = []
    for k in range(9):
        a = math.pi * k / 8; pts.append((x - w * math.cos(a), z + 1.7 + 1.2 * math.sin(a) + 0.4))
    G = [[V((px, yy, pz)) for px, pz in pts] for yy in np.linspace(y - 1.8, y + 3.4, 6)]
    mb.grid(G, M["canvas"], None, smooth=True)
    mb.face([V((px, y - 1.8, pz)) for px, pz in pts], M["canvas"])
    for yy in (y - 2.9, y + 0.6, y + 2.6):                                                               # wheels
        for s in (-1, 1): mb.cyl((x + s * (w - 0.05), yy, z + 0.55), (x + s * (w + 0.3), yy, z + 0.55), 0.55, M["tyre"], 16); mb.cyl((x + s * (w + 0.29), yy, z + 0.55), (x + s * (w + 0.32), yy, z + 0.55), 0.25, M["steel"], 10)
def build_camp(M, bvh, rs):
    C = bk.collection("camp"); mb = MB("camp"); mb.M_ = M; zc = ZV
    # three trucks along the road (fronts towards -Y), a fourth across
    for y in (-30.0, -16.0, -2.0): truck(mb, ROAD_X - 6.0, y + 14.0, zc)
    truck(mb, ROAD_X + 6.0, 6.0, zc)
    # tents behind the road (ridge along X, entrance flap towards -Y)
    for tx, ty, L in ((290.0, -18.0, 7.0), (292.0, 0.0, 8.0), (290.0, 16.0, 6.0)):
        for s in (-1, 1): mb.face([V((tx - L / 2, ty + s * 2.4, zc)), V((tx + L / 2, ty + s * 2.4, zc)), V((tx + L / 2, ty, zc + 2.8)), V((tx - L / 2, ty, zc + 2.8))][::s], M["tent"])
        for s in (-1, 1): mb.face([V((tx + s * L / 2, ty - 2.4, zc)), V((tx + s * L / 2, ty + 2.4, zc)), V((tx + s * L / 2, ty, zc + 2.8))][::s], M["tent"])
        mb.box(tx - L / 2, ty - 0.03, zc + 2.78, tx + L / 2, ty + 0.03, zc + 2.95, M["snowcap"])
    # the sausage tent: a striped awning over a table with strings of sausages, a grill with embers (the guerrillas' target)
    sx, sy = 252.0, -8.0
    for px in (sx - 2.5, sx + 2.5):
        for py in (sy - 1.6, sy + 1.6): mb.cyl((px, py, zc), (px, py, zc + 2.6 + (0.3 if py > sy else 0)), 0.07, M["wood_dk"], 6)
    G = [[V((px, sy - 1.9, zc + 2.45)), V((px, sy, zc + 2.75)), V((px, sy + 1.9, zc + 2.95))] for px in np.linspace(sx - 2.8, sx + 2.8, 9)]
    mb.grid(G, M["awning"], [[(k / 8.0, 0), (k / 8.0, 0.5), (k / 8.0, 1)] for k in range(9)], smooth=False)
    for k in range(10): px = sx - 2.7 + k * 0.6; mb.face([V((px, sy - 1.9, zc + 2.45)), V((px + 0.6, sy - 1.9, zc + 2.45)), V((px + 0.3, sy - 1.9, zc + 2.15))], M["p_red"] if k % 2 == 0 else M["p_white"])
    mb.box(sx - 2.2, sy - 0.8, zc + 0.85, sx + 2.2, sy + 0.8, zc + 0.95, M["cloth_ck"])
    for px in (sx - 2.0, sx + 2.0):
        for py in (sy - 0.6, sy + 0.6): mb.cyl((px, py, zc), (px, py, zc + 0.85), 0.05, M["wood"], 6)
    for k in range(6):                                                                                    # sausages on the table (curved)
        px = sx - 1.6 + k * 0.32; mb.tube([V((px, sy - 0.35, zc + 1.02)), V((px + 0.06, sy - 0.05, zc + 1.03)), V((px, sy + 0.25, zc + 1.02))], 0.065, M["sausage"], 10)
    mb.cyl((sx + 1.2, sy, zc + 0.95), (sx + 1.2, sy, zc + 1.0), 0.35, M["p_white"], 16)
    mb0 = mb
    for row in range(3):                                                                                  # strings of sausages under the awning (chains of fat links)
        if row == 0: mb = MB("saus_row"); mb.M_ = M                                                       # the front string is its own object (Aki steals it)
        else: mb = mb0
        py = sy - 1.2 + row * 1.0; z0 = zc + 2.3 + row * 0.12
        pts = [V((sx - 2.4 + 4.8 * t, py, z0 - 0.45 * math.sin(math.pi * t))) for t in np.linspace(0, 1, 13)]
        for k in range(12): mb.tube([pts[k] + (pts[k + 1] - pts[k]) * u + V((0, 0, -0.04 * math.sin(math.pi * u))) for u in (0.06, 0.3, 0.5, 0.7, 0.94)], 0.075, M["sausage"], 10)
        mb.tube([V((sx - 2.5, py, z0 + 0.1)), pts[0]], 0.012, M["wood_dk"], 4); mb.tube([pts[-1], V((sx + 2.5, py, z0 + 0.1))], 0.012, M["wood_dk"], 4)
        if row == 0: mb.done(C)
    mb = mb0
    gx = sx + 3.4; mb.cyl((gx, sy, zc), (gx, sy, zc + 0.8), 0.04, M["steel"], 6); mb.box(gx - 0.5, sy - 0.35, zc + 0.8, gx + 0.5, sy + 0.35, zc + 0.95, M["army_dk"])
    mb.box(gx - 0.45, sy - 0.3, zc + 0.94, gx + 0.45, sy + 0.3, zc + 0.97, M["ember"])
    for k in range(4): mb.cyl((gx - 0.3 + k * 0.2, sy - 0.25, zc + 1.0), (gx - 0.3 + k * 0.2, sy + 0.25, zc + 1.0), 0.045, M["sausage"], 8)
    # fuel drums (orange / yellow / red), crates
    for k in range(9):
        px = 262.0 + (k % 3) * 0.7; py = -26.0 + (k // 3) * 0.7; col = ("p_orange", "p_yellow", "p_red")[k % 3]
        mb.cyl((px, py, zc), (px, py, zc + 0.9), 0.3, M[col], 14); mb.cyl((px, py, zc + 0.9), (px, py, zc + 0.93), 0.27, M["steel"], 14)
    for k in range(7):
        px = 280.0 + rs.uniform(-1, 1) + (k % 3) * 1.0; py = -32.0 + (k // 3) * 1.0; h = 0.7 * (1 + (k > 3))
        mb.box(px - 0.45, py - 0.45, zc, px + 0.45, py + 0.45, zc + 0.7 * (1 + (k == 5)), M["wood"])
    # the guard tower with the searchlight, a ladder
    tx, ty = 246.0, 18.0
    for s1 in (-1, 1):
        for s2 in (-1, 1): mb.cyl((tx + s1 * 1.6, ty + s2 * 1.6, zc - 0.2), (tx + s1 * 1.2, ty + s2 * 1.2, zc + 7.0), 0.14, M["log"], 8)
    for z in (2.0, 4.5): mb.tube([V((tx - 1.5, ty - 1.5, zc + z)), V((tx + 1.5, ty - 1.5, zc + z + 1.5))], 0.07, M["log"], 6); mb.tube([V((tx + 1.5, ty - 1.5, zc + z)), V((tx + 1.5, ty + 1.5, zc + z + 1.5))], 0.07, M["log"], 6)
    mb.box(tx - 1.6, ty - 1.6, zc + 7.0, tx + 1.6, ty + 1.6, zc + 7.2, M["wood"])
    for s in (-1, 1): mb.box(tx - 1.6, ty + s * 1.55 - 0.05, zc + 7.2, tx + 1.6, ty + s * 1.55 + 0.05, zc + 8.2, M["wood_dk"]); mb.box(tx + s * 1.55 - 0.05, ty - 1.6, zc + 7.2, tx + s * 1.55 + 0.05, ty + 1.6, zc + 8.2, M["wood_dk"])
    for s1 in (-1, 1):
        for s2 in (-1, 1): mb.cyl((tx + s1 * 1.5, ty + s2 * 1.5, zc + 7.2), (tx + s1 * 1.5, ty + s2 * 1.5, zc + 9.2), 0.06, M["log"], 6)
    for s in (-1, 1): mb.face([V((tx - 2.0, ty + s * 2.0, zc + 9.2)), V((tx + 2.0, ty + s * 2.0, zc + 9.2)), V((tx, ty, zc + 10.4))][::s], M["wood_dk"]); mb.face([V((tx + s * 2.0, ty - 2.0, zc + 9.2)), V((tx + s * 2.0, ty + 2.0, zc + 9.2)), V((tx, ty, zc + 10.4))][::-s], M["wood_dk"])
    mb.cyl((tx - 0.6, ty - 1.2, zc + 8.3), (tx - 0.2, ty - 2.0, zc + 8.1), 0.42, M["steel"], 16); mb.cyl((tx - 0.2, ty - 2.0, zc + 8.1), (tx - 0.18, ty - 2.04, zc + 8.1), 0.38, M["head"], 16)
    for k in range(14): z = zc + 0.4 + k * 0.5; mb.box(tx - 0.4, ty - 1.75, z, tx + 0.4, ty - 1.65, z + 0.06, M["log"])
    for s in (-1, 1): mb.cyl((tx + s * 0.42, ty - 1.7, zc), (tx + s * 0.42, ty - 1.7, zc + 7.1), 0.05, M["log"], 6)
    # the road barrier (red / white pole) and a sentry box
    bx, by = ROAD_X, -44.0; mb.box(bx - 4.5, by - 0.2, zc, bx - 4.0, by + 0.2, zc + 1.1, M["wood_dk"])
    for k in range(8): mb.cyl((bx - 4.2 + k * 1.0, by, zc + 1.05), (bx - 3.2 + k * 1.0, by, zc + 1.05), 0.07, M["p_red"] if k % 2 == 0 else M["p_white"], 8)
    sbx = bx - 7.0; mb.box(sbx - 0.8, by - 0.8, zc, sbx + 0.8, by + 0.8, zc + 2.4, M["army"]); mb.box(sbx - 0.95, by - 0.95, zc + 2.4, sbx + 0.95, by + 0.95, zc + 2.6, M["snowcap"])
    for k in range(5): mb.box(sbx - 0.81, by - 0.81 + k * 0.32, zc + 0.2, sbx - 0.79, by - 0.81 + k * 0.32 + 0.16, zc + 2.2, M["p_white"])
    # lamp posts with warm bulbs (they light the camp at night)
    lamps = []
    for (lx, ly) in ((258.0, -22.0), (258.0, 6.0), (284.0, -8.0), (270.0, 24.0)):
        mb.cyl((lx, ly, zc), (lx, ly, zc + 4.2), 0.08, M["wood_dk"], 6); mb.cyl((lx, ly, zc + 4.2), (lx, ly - 0.8, zc + 4.2), 0.05, M["wood_dk"], 6)
        mb.sphere((lx, ly - 0.8, zc + 4.0), 0.16, M["lamp"]); lamps.append((lx, ly - 0.8, zc + 3.8))
    # a log fence on the uphill side of the camp, with a gap for the track
    for py in np.arange(-60.0, 50.0, 2.5):
        if abs(py + 2) < 5: continue
        mb.cyl((240.0, py, zc - 0.3), (240.0, py, zc + 1.4), 0.09, M["log"], 6)
    for z in (0.5, 1.1):
        for (a, b) in ((-60.0, -7.0), (3.0, 50.0)): mb.cyl((240.0, a, zc + z), (240.0, b, zc + z), 0.07, M["log"], 6)
    # a washing line from the last truck to a post: long johns and socks in loud colours
    wl = [V((279.3, 9.0, zc + 2.2)), V((283.0, 12.0, zc + 1.95)), V((286.5, 15.0, zc + 2.2))]; mb.cyl((286.5, 15.0, zc), (286.5, 15.0, zc + 2.3), 0.06, M["wood_dk"], 6); mb.tube(wl, 0.01, M["wood_dk"], 4)
    for k, col in enumerate(("p_red", "p_yellow", "p_pink", "p_blue", "p_red", "p_green")):
        t = (k + 0.5) / 6; px = 279.3 + 7.2 * t; py = 9.0 + 6.0 * t; pz = zc + 2.2 - 0.25 * math.sin(math.pi * t)
        if k % 3 == 1: mb.box(px - 0.12, py - 0.02, pz - 0.45, px + 0.12, py + 0.02, pz, M[col]); mb.box(px - 0.12, py - 0.02, pz - 0.45, px + 0.05, py + 0.02, pz - 0.35, M[col])   # a sock
        else:
            mb.box(px - 0.28, py - 0.03, pz - 0.55, px + 0.28, py + 0.03, pz, M[col])
            for d in (-1, 1): mb.box(px + d * 0.16 - 0.11, py - 0.03, pz - 1.15, px + d * 0.16 + 0.11, py + 0.03, pz - 0.5, M[col])
            mb.box(px - 0.2, py - 0.04, pz - 0.35, px + 0.2, py + 0.04, pz - 0.28, M["p_white"])
    # a snowman by the sentry box, wearing a helmet-pot and a red scarf, carrot nose
    nx, ny = ROAD_X - 10.0, -41.5
    for r, z0 in ((0.62, 0.5), (0.45, 1.35), (0.32, 1.98)): mb.sphere((nx, ny, zc + z0), r, M["snowcap"], 16, 12)
    mb.cyl((nx, ny, zc + 2.22), (nx, ny, zc + 2.5), 0.3, M["army"], 14, r1=0.22); mb.cyl((nx - 0.02, ny - 0.3, zc + 2.0), (nx - 0.02, ny - 0.62, zc + 1.97), 0.06, M["p_orange"], 8, r1=0.005)
    mb.cyl((nx, ny, zc + 1.66), (nx, ny, zc + 1.78), 0.42, M["p_red"], 14); mb.box(nx + 0.15, ny - 0.47, zc + 1.2, nx + 0.33, ny - 0.4, zc + 1.7, M["p_red"])
    for d in (-1, 1): mb.sphere((nx + d * 0.1, ny - 0.28, zc + 2.08), 0.04, M["tyre"], 6, 4)
    for d in (-1, 1): mb.tube([V((nx + d * 0.4, ny, zc + 1.4)), V((nx + d * 0.8, ny - 0.1, zc + 1.7)), V((nx + d * 0.95, ny - 0.1, zc + 1.95))], 0.03, M["wood_dk"], 5)
    # a signpost at the camp's gate, painted arrows
    gx2, gy2 = 243.0, -7.5; mb.cyl((gx2, gy2, zc - 0.2), (gx2, gy2, zc + 2.8), 0.07, M["log"], 6)
    for k, (col, a) in enumerate((("p_yellow", 0.3), ("p_teal", -0.4), ("p_pink", 0.15))):
        z0 = zc + 2.4 - 0.42 * k; dx = 0.75 * math.cos(a); dy = 0.75 * math.sin(a)
        mb.face([V((gx2, gy2 - 0.06, z0)), V((gx2 + 2 * dx, gy2 - 0.06 + 2 * dy, z0)), V((gx2 + 2.3 * dx, gy2 - 0.06 + 2.3 * dy, z0 - 0.15)), V((gx2 + 2 * dx, gy2 - 0.06 + 2 * dy, z0 - 0.3)), V((gx2, gy2 - 0.06, z0 - 0.3))], M[col])
    # firewood stacks and crates of tins by the trucks
    for row in range(4):
        for j in range(5 - row): mb.cyl((261.0 + 0.32 * j + 0.16 * row, -21.8, zc + 0.16 + 0.28 * row), (261.0 + 0.32 * j + 0.16 * row, -20.0, zc + 0.16 + 0.28 * row), 0.15, M["log"], 8)
    for k in range(4):
        px = 269.5 + (k % 2) * 0.8; py = -11.0 + (k // 2) * 0.8; mb.box(px - 0.35, py - 0.35, zc, px + 0.35, py + 0.35, zc + 0.55, M["wood"])
        for j in range(3): mb.cyl((px - 0.2 + j * 0.2, py - 0.15, zc + 0.55), (px - 0.2 + j * 0.2, py - 0.15, zc + 0.7), 0.08, M[("p_red", "p_yellow", "p_blue")[j]], 10)
    # a brazier by the trucks
    mb.cyl((266.0, -20.5, zc), (266.0, -20.5, zc + 0.9), 0.35, M["army_dk"], 12, r1=0.42); mb.cyl((266.0, -20.5, zc + 0.9), (266.0, -20.5, zc + 0.95), 0.38, M["ember"], 12)
    mb.done(C)
    return C, lamps
def build_hideout(M, bvh, rs):
    """the guerrillas' camp on the ridge: a lean-to of logs, a fire with a kettle, log benches, a ski rack, pennants"""
    C = bk.collection("hideout"); mb = MB("hideout"); z = 0.0
    hx, hy = -15.0, 10.0                                                                                  # a kota (Lapland log hut): a cone of poles, canvas, a door flap
    R, H = 3.0, 4.6
    for k in range(16):
        a = 2 * math.pi * k / 16; mb.cyl((hx + R * math.cos(a), hy + R * math.sin(a), z - 0.1), (hx + 0.25 * math.cos(a + 0.6), hy + 0.25 * math.sin(a + 0.6), z + H + 0.6), 0.07, M["log"], 6)
    G = [[V((hx + r * math.cos(a), hy + r * math.sin(a), zz)) for a in np.linspace(-math.pi / 2 + 0.42, 1.5 * math.pi - 0.42, 30)] for r, zz in ((R - 0.05, z), (R * 0.55, z + H * 0.45), (0.35, z + H - 0.2))]
    mb.grid(G, M["canvas_k"], [[(k / 29.0 * 6.0, j / 2.0) for k in range(30)] for j in range(3)], smooth=True)
    G = [[V((hx + r * math.cos(a), hy + r * math.sin(a), zz)) for a in np.linspace(-math.pi / 2 - 0.42, -math.pi / 2 + 0.42, 6)] for r, zz in ((R - 0.05, z + 1.8), (R * 0.55, z + H * 0.45), (0.35, z + H - 0.2))]
    mb.grid(G, M["canvas_k"], None, smooth=True)                                                            # above the door
    for s in (-1, 1): mb.face([V((hx + s * 0.25, hy - R + 0.05, z)), V((hx + s * 1.25, hy - R + 0.3, z)), V((hx + s * 0.5, hy - R + 0.15, z + 1.85))][::s], M["p_red"])   # door flaps tied open
    mb.cyl((hx, hy, z + H - 0.4), (hx + 0.05, hy, z + H + 0.3), 0.3, M["snowcap"], 10, r1=0.1, cap=False)
    for k in range(8):                                                                                   # snow banked round the base
        a = 2 * math.pi * k / 8 + 0.2
        if abs(math.sin(a) + 1) < 0.4: continue
        mb.sphere((hx + (R + 0.1) * math.cos(a), hy + (R + 0.1) * math.sin(a), z), 0.7, M["snowcap"], 10, 6, (1.4, 1.0, 0.45))
    mb.box(hx - 1.6, hy - 2.6, z, hx + 1.6, hy - 1.8, z + 0.06, M["fur"])                              # a reindeer skin at the door
    for k in range(3): mb.rbox((hx + 3.4 + k * 0.9, hy - 1.0 + 0.3 * k, z + 0.35), (0.6, 0.4, 0.55), M[("p_red", "p_blue", "p_yellow")[k]], 0.12)   # rucksacks
    fx, fy = -10.0, 2.5                                                                                   # the fire
    for k in range(10): a = 2 * math.pi * k / 10; mb.sphere((fx + 0.75 * math.cos(a), fy + 0.75 * math.sin(a), z + 0.1), 0.2, M["stone"], 8, 6)
    for k in range(4): a = k * 0.8; mb.cyl((fx - 0.55 * math.cos(a), fy - 0.55 * math.sin(a), z + 0.1), (fx + 0.55 * math.cos(a), fy + 0.55 * math.sin(a), z + 0.3), 0.08, M["log"], 6)
    for k in range(7):                                                                                    # flame tongues: orange outside, yellow, a pale core
        a = 2 * math.pi * k / 7; ox, oy = 0.22 * math.cos(a), 0.22 * math.sin(a)
        mb.cyl((fx + ox, fy + oy, z + 0.2), (fx + ox * 0.3 + 0.05 * math.sin(3 * a), fy + oy * 0.3, z + 0.8 + 0.35 * ((k * 37) % 5) / 5), 0.17, M["fire"], 8, r1=0.01)
    mb.cyl((fx, fy, z + 0.2), (fx + 0.04, fy, z + 1.25), 0.24, M["fire2"], 10, r1=0.01); mb.cyl((fx, fy, z + 0.2), (fx, fy, z + 0.8), 0.12, M["fire3"], 8, r1=0.01)
    for s in (-1, 1): mb.cyl((fx + s * 0.9, fy, z), (fx + s * 0.9, fy, z + 1.5), 0.04, M["wood_dk"], 6)
    mb.cyl((fx - 0.9, fy, z + 1.5), (fx + 0.9, fy, z + 1.5), 0.03, M["wood_dk"], 6)
    mb.cyl((fx, fy, z + 1.05), (fx, fy, z + 1.35), 0.2, M["p_teal"], 14, r1=0.16); mb.cyl((fx, fy, z + 1.35), (fx, fy, z + 1.5), 0.012, M["steel"], 4)   # the kettle
    for (bx, by, a) in ((-10.0, 4.8, 0.0), (-12.6, 2.4, 1.4), (-7.4, 3.6, -1.1)):                     # log benches
        mb.cyl((bx - 1.0 * math.cos(a), by - 1.0 * math.sin(a), z + 0.3), (bx + 1.0 * math.cos(a), by + 1.0 * math.sin(a), z + 0.3), 0.25, M["log"], 10)
    rx, ry = -4.5, 8.0                                                                                    # the ski rack: two posts, a rail, pairs of skis leaning
    for s in (-1, 1): mb.cyl((rx + s * 2.6, ry, z), (rx + s * 2.6, ry, z + 1.6), 0.08, M["log"], 6)
    mb.cyl((rx - 2.7, ry, z + 1.5), (rx + 2.7, ry, z + 1.5), 0.06, M["log"], 6)
    cols = ["p_red", "p_yellow", "p_blue", "p_green", "p_orange", "p_purple", "p_teal", "p_pink"]
    for k in range(8):
        px = rx - 2.3 + k * 0.62
        for d in (-0.06, 0.06): mb.box(px + d - 0.04, ry - 0.35, z, px + d + 0.04, ry - 0.3, z + 2.1, M[cols[k]])
        mb.cyl((px + 0.2, ry - 0.45, z), (px + 0.24, ry - 0.2, z + 1.55), 0.015, M["wood_dk"], 4)       # a pole
    pts = [V((-18.0 + k * 1.4, 12.5 - 0.2 * k, 3.4 - 0.35 * math.sin(math.pi * k / 10))) for k in range(11)]   # pennants
    mb.tube(pts, 0.015, M["wood_dk"], 4)
    for k in range(10):
        p = pts[k]; q = pts[k + 1]; m = (p + q) / 2; mb.face([p + V((0.15, 0, 0)), q - V((0.15, 0, 0)), m - V((0, 0, 0.55))], M[cols[k % 8]])
    for k in range(6): mb.cyl((-20.0 + k * 0.7, 13.5, z), (-20.0 + k * 0.7, 13.5, z + 0.6 + 0.1 * (k % 2)), 0.16, M["log"], 8)   # firewood pile
    mb.done(C)
    return C, (fx, fy, z + 0.9)
def build_signs(M, bvh):
    """wooden marker poles with coloured tops down the lane edge (scale for the descents)"""
    C = bk.collection("signs"); mb = MB("signs")
    for k, x in enumerate(np.arange(15.0, 235.0, 18.0)):
        for s in (-1, 1):
            y = float(lane_c(x)) + s * (LANE - 2.0); z = ground(bvh, x, y)
            mb.cyl((x, y, z - 0.3), (x, y, z + 1.8), 0.05, M["wood_dk"], 6); mb.cyl((x, y, z + 1.4), (x, y, z + 1.85), 0.07, M["p_orange"] if s > 0 else M["p_red"], 8)
    mb.done(C)
def vegetation(M, bvh, rs):
    VC = bk.collection("vegetation")
    protos = [spruce_proto(f"spruce{k}", M, rs.uniform(11, 19)) for k in range(5)]
    pc = proto_coll("p_spruce", protos)
    greens = [(0.03, 0.12, 0.05), (0.02, 0.09, 0.04), (0.05, 0.15, 0.06), (0.03, 0.13, 0.08)]
    pos, pid, rot, scl, tint = [], [], [], [], []
    def busy(x, y):
        if -6 < x < 248 and abs(y - float(lane_c(x))) < LANE: return True                  # the lane
        if -34 < x < 4 and -8 < y < 22: return True                                         # the hideout
        if 228 < x < 300 and -70 < y < 60: return True                                      # the camp (the forest closes it at x 300)
        if abs(x - ROAD_X) < 7: return True                                                 # the road
        return False
    for _ in range(140000):
        x = rs.uniform(-700, 1600); y = rs.uniform(-1400, 1400)
        if busy(x, y): continue
        z = ground(bvh, x, y)
        if z > 420: continue
        near = abs(y) < 200 and -60 < x < 360
        f = float(CI.sstep(0.3, 0.5, nsamp(5, x, y, 500.0, 2.0)))
        if rs.rand() > (0.55 + 0.45 * f) * (1.0 if near else 0.6): continue
        pos.append((x, y, z - 0.3)); pid.append(rs.randint(5)); rot.append((0, 0, rs.uniform(0, 6.28))); s = rs.uniform(0.7, 1.25); scl.append((s, s, s * rs.uniform(0.9, 1.15)))
        tint.append(greens[rs.randint(4)])
    scatter("spruces", pc, pos, pid, rot, scl, {"tint": tint}, VC)
    json.dump([[round(a, 1), round(b, 1), round(c, 1), round(float(d[2]), 2)] for (a, b, c), d in zip(pos, scl) if -80 < a < 360 and abs(b) < 140], open("/home/user/laponia/sets/trees.json", "w"))
    print("spruces", len(pos))
    # boulders with snow caps at the lane edges
    RC = bk.collection("rocks"); mb = MB("rocks")
    for _ in range(80):
        x = rs.uniform(5, 235); s = rs.choice([-1, 1]); y = float(lane_c(x)) + s * rs.uniform(LANE - 1, LANE + 8); z = ground(bvh, x, y); r = rs.uniform(0.6, 1.6)
        mb.sphere((x, y, z), r, M["stone"], 10, 7, (1.2, 1.0, 0.7)); mb.sphere((x, y, z + 0.45 * r), r * 0.85, M["snowcap"], 10, 6, (1.15, 0.95, 0.4))
    mb.done(RC)

# ================================================================= lights: day (low golden sun) or night (aurora, moon, lamps)
def sky_night(sc):
    w = bpy.data.worlds.new("night_sky"); sc.world = w
    try: w.use_nodes = True
    except Exception: pass
    nt = w.node_tree; nt.nodes.clear(); N = nt.nodes.new; lk = nt.links.new; out = N("ShaderNodeOutputWorld")
    tc = N("ShaderNodeTexCoord"); sp = N("ShaderNodeSeparateXYZ"); lk(tc.outputs["Generated"], sp.inputs[0])
    cr = N("ShaderNodeValToRGB"); lk(sp.outputs["Z"], cr.inputs["Fac"]); e = cr.color_ramp
    e.elements[0].position = 0.0; e.elements[0].color = (0.05, 0.08, 0.22, 1); e.elements[1].position = 0.7; e.elements[1].color = (0.005, 0.01, 0.05, 1)
    el = e.elements.new(0.08); el.color = (0.03, 0.05, 0.16, 1)
    # aurora: two wavy curtains (noise on azimuth), green below, magenta on top
    az = N("ShaderNodeMath"); az.operation = "ARCTAN2"; lk(sp.outputs["Y"], az.inputs[0]); lk(sp.outputs["X"], az.inputs[1])
    cb = N("ShaderNodeCombineXYZ"); lk(az.outputs[0], cb.inputs[0]); cb.inputs[1].default_value = 0.3
    n1 = N("ShaderNodeTexNoise"); n1.noise_dimensions = "2D"; n1.inputs["Scale"].default_value = 1.6; n1.inputs["Detail"].default_value = 3; lk(cb.outputs[0], n1.inputs["Vector"])
    band = N("ShaderNodeMath"); band.operation = "SUBTRACT"; lk(sp.outputs["Z"], band.inputs[0]); lk(n1.outputs["Fac"], band.inputs[1])   # z - curtain height
    off = N("ShaderNodeMath"); off.operation = "ADD"; off.inputs[1].default_value = 0.0; lk(band.outputs[0], off.inputs[0])
    g1 = N("ShaderNodeMapRange"); g1.inputs["From Min"].default_value = -0.02; g1.inputs["From Max"].default_value = 0.0; lk(off.outputs[0], g1.inputs["Value"])
    g2 = N("ShaderNodeMapRange"); g2.inputs["From Min"].default_value = 0.0; g2.inputs["From Max"].default_value = 0.22; g2.inputs["To Min"].default_value = 1.0; g2.inputs["To Max"].default_value = 0.0; lk(off.outputs[0], g2.inputs["Value"])
    gm = N("ShaderNodeMath"); gm.operation = "MULTIPLY"; lk(g1.outputs["Result"], gm.inputs[0]); lk(g2.outputs["Result"], gm.inputs[1])
    rays = N("ShaderNodeTexNoise"); rays.noise_dimensions = "2D"; rays.inputs["Scale"].default_value = 40.0; lk(cb.outputs[0], rays.inputs["Vector"])
    rr = N("ShaderNodeMapRange"); rr.inputs["To Min"].default_value = 0.35; lk(rays.outputs["Fac"], rr.inputs["Value"])
    gm2 = N("ShaderNodeMath"); gm2.operation = "MULTIPLY"; lk(gm.outputs[0], gm2.inputs[0]); lk(rr.outputs["Result"], gm2.inputs[1])
    hc = N("ShaderNodeValToRGB"); lk(g2.outputs["Result"], hc.inputs["Fac"]); h = hc.color_ramp
    h.elements[0].color = (0.9, 0.15, 0.85, 1); h.elements[1].color = (0.1, 1.0, 0.45, 1); h.elements[1].position = 0.75
    em = N("ShaderNodeMath"); em.operation = "MULTIPLY"; em.inputs[1].default_value = 3.2; lk(gm2.outputs[0], em.inputs[0])
    mx = N("ShaderNodeMix"); mx.data_type = "RGBA"; lk(em.outputs[0], mx.inputs["Factor"]); lk(cr.outputs["Color"], mx.inputs[6]); lk(hc.outputs["Color"], mx.inputs[7])
    # stars
    vor = N("ShaderNodeTexVoronoi"); vor.inputs["Scale"].default_value = 260.0; lk(tc.outputs["Generated"], vor.inputs["Vector"])
    st = N("ShaderNodeMapRange"); st.inputs["From Min"].default_value = 0.06; st.inputs["From Max"].default_value = 0.0; lk(vor.outputs["Distance"], st.inputs["Value"])
    sa = N("ShaderNodeMix"); sa.data_type = "RGBA"; lk(st.outputs["Result"], sa.inputs["Factor"]); lk(mx.outputs[2], sa.inputs[6]); sa.inputs[7].default_value = (1, 1, 1, 1)
    bg = N("ShaderNodeBackground"); lk(sa.outputs[2], bg.inputs["Color"]); bg.inputs["Strength"].default_value = 0.7
    lk(bg.outputs[0], out.inputs["Surface"])
def night(sc, lamps, fire, M):
    sun = bpy.data.objects.get("sun")
    if sun:
        sun.data.energy = 0.22; sun.data.color = (0.55, 0.7, 1.0)
        sun.rotation_quaternion = (-Vector((-0.3, -0.6, 0.55)).normalized()).to_track_quat("-Z", "Y")
    sky_night(sc)
    hz = CI.HAZE
    for m in bpy.data.materials:
        if not m.node_tree: continue
        for n in m.node_tree.nodes:
            if n.type == "EMISSION" and all(abs(n.inputs["Color"].default_value[i] - hz[i]) < 1e-3 for i in range(3)): n.inputs["Color"].default_value = (0.02, 0.035, 0.09, 1)
    L = bk.collection("nightlights")
    def pl(name, p, col, e, r=0.2):
        ld = bpy.data.lights.new(name, "POINT"); ld.energy = e; ld.color = col; ld.shadow_soft_size = r
        ob = bpy.data.objects.new(name, ld); L.objects.link(ob); ob.location = p
    for i, p in enumerate(lamps): pl(f"lamp{i}", p, (1.0, 0.8, 0.5), 900)
    pl("brazier", (266.0, -20.5, ZV + 1.3), (1.0, 0.5, 0.2), 500); pl("grill", (255.4, -8.0, ZV + 1.4), (1.0, 0.5, 0.2), 300)
    pl("fire", fire, (1.0, 0.55, 0.2), 700, 0.4)
    ld = bpy.data.lights.new("searchlight", "SPOT"); ld.energy = 60000; ld.color = (1.0, 0.95, 0.8); ld.spot_size = math.radians(9); ld.spot_blend = 0.3; ld.shadow_soft_size = 0.2
    ob = bpy.data.objects.new("searchlight", ld); L.objects.link(ob); ob.location = (245.8, 15.8, ZV + 8.1)
    ob.rotation_mode = "QUATERNION"; ob.rotation_quaternion = (Vector((-120.0, -14.0, -40.0)) - Vector((0, 0, 0))).normalized().to_track_quat("-Z", "Y")
def day(sc):
    sun = bpy.data.objects.get("sun")
    if sun: sun.data.energy = 4.4; sun.data.color = (1.0, 0.86, 0.66)

# ================================================================= build
def build(quick=False):
    sc = bk.reset(); bk.setup_render(sc, samples=6)
    bpy.data.collections.new("protos")
    rs = np.random.RandomState(7); random.seed(7)
    M = mats(); CI.light(sc); print("mats", round(time.time() - T0, 1))
    LC = bk.collection("land")
    ter, bvh = terrain(LC, M["snow"]); print("terrain", round(time.time() - T0, 1))
    gx = np.arange(-80, 362, 2.0); gy = np.arange(-140, 142, 2.0); GX, GY = np.meshgrid(gx, gy, indexing="xy")
    json.dump({"x0": -80, "y0": -140, "d": 2.0, "nx": len(gx), "ny": len(gy), "z": [round(float(v), 2) for v in height(GX, GY).ravel()],
               "lane": [[float(x), round(float(lane_c(x)), 3)] for x in np.arange(-10, 260, 2.0)]}, open("/home/user/laponia/sets/ground.json", "w"))
    _, lamps = build_camp(M, bvh, rs); _, fire = build_hideout(M, bvh, rs); build_signs(M, bvh); print("props", round(time.time() - T0, 1))
    if not quick: vegetation(M, bvh, rs); print("veg", round(time.time() - T0, 1))
    sc.frame_set(1); bpy.context.preferences.filepaths.save_version = 0
    day(sc); bpy.ops.wm.save_as_mainfile(filepath="/home/user/laponia/sets/laponia.blend", compress=True)
    night(sc, lamps, fire, M); bpy.ops.wm.save_as_mainfile(filepath="/home/user/laponia/sets/laponia_n.blend", compress=True)
    print("SAVED", round(time.time() - T0, 1), "s")

if __name__ == "__main__":
    build(quick="--quick" in sys.argv)
