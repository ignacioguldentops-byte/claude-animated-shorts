# "La guerra de los emús" (Western Australia, 1932): Bill's wheat farm in the wheat belt (Z up, metres, ground ~ z 0).
# A red dirt track runs along X (y ~ 0) between two fenced wheat fields; the farm yard north of it (x -35..20, y 8..45):
# weatherboard house with a red tin roof and a veranda, windmill, water tank, shed with hay; the dam (charca) at (95, 30)
# with a haystack; gum trees round the yard and the paddocks, low red hills far away, a deep blue sky.
# The army truck is its own object ("truck", front towards +X, origin at the ground under the rear axle centre) moved per frame.
# Cameras look mostly towards +Y, so the props face -Y.
# Run: /home/user/bvenv/bin/python emus.py [--quick]  ->  sets/emus.blend
import json, bpy, math, random, os, sys, time
import numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree
sys.path.insert(0, "/home/user/emus")
import bk
from bk import hexc
import ci as CI
CI.SUN = Vector((0.42, -0.62, 0.66)).normalized()          # a high, hot sun from behind the camera side, a little from the right
CI.HAZE = (0.72, 0.80, 0.95, 1)
import circuito_parts as CP
from circuito_parts import MB, V
T0 = time.time()
nn, math_, mixc, mrange, attr, principled, newmat, haze = CI.nn, CI.math_, CI.mixc, CI.mrange, CI.attr, CI.principled, CI.newmat, CI.haze
Ph = CI.Ph; mesh_obj = CI.mesh_obj; scatter = CI.scatter; proto_coll = CI.proto_coll; nsamp = CI.nsamp
def sstep(a, b, x): t = np.clip((np.asarray(x, float) - a) / (b - a), 0, 1); return t * t * (3 - 2 * t)

# ================================================================= layout
DAM = (95.0, 32.0); DAM_R = 10.0
YARD = (-35.0, 20.0, 8.0, 46.0)                    # x0, x1, y0, y1
def trk_c(x): return 2.5 * np.sin(np.asarray(x, float) / 47.0)          # the track's centre line (y)
TRK = 2.0                                           # half width of the track
FENCE = 3.6                                         # the fences: y = trk_c(x) +- FENCE
def in_yard(x, y, m=0.0): return (YARD[0] - m < x < YARD[1] + m) and (YARD[2] - m < y < YARD[3] + m)
def field_mask(x, y):
    """1 inside the wheat (both sides of the track, minus the yard, the dam and the drive), 0 outside"""
    x = np.asarray(x, float); y = np.asarray(y, float); ay = np.abs(y - trk_c(x))
    f = sstep(FENCE - 0.2, FENCE + 0.6, ay) * (1 - sstep(70, 78, np.abs(y))) * sstep(-140, -130, x) * (1 - sstep(190, 200, x))
    yard = (1 - sstep(0, 1.5, np.maximum(np.maximum(YARD[0] - x, x - YARD[1]), np.maximum(YARD[2] - y, y - YARD[3]))))
    dam = 1 - sstep(DAM_R + 4, DAM_R + 7, np.hypot(x - DAM[0], y - DAM[1]))
    drive = (1 - sstep(2.0, 2.8, np.abs(x + 6))) * sstep(0, 3, y) * (1 - sstep(8, 10, y))
    return f * (1 - yard) * (1 - dam) * (1 - drive)
def height(x, y):
    x = np.asarray(x, float); y = np.asarray(y, float)
    n1 = nsamp(1, x, y, 500.0); n2 = nsamp(2, x, y, 2200.0, 2.2); n3 = nsamp(3, x, y, 60.0)
    r = np.hypot(x - 30, y - 10)
    roll = 1.2 * (n1 - 0.5) * sstep(20, 120, r)                                      # gentle swells
    hills = sstep(260, 900, r) * (25 + 110 * n2)                                       # low red hills far away
    bumps = 0.12 * (n3 - 0.5)
    dd = np.hypot(x - DAM[0], y - DAM[1])
    dam = -1.6 * (1 - sstep(DAM_R - 4, DAM_R + 1, dd)) + 0.7 * np.exp(-((dd - DAM_R - 2.5) / 1.6) ** 2)   # the dug pond and its bank
    track = -0.08 * (1 - sstep(TRK - 0.4, TRK + 0.4, np.abs(y - trk_c(x))))
    flat = 1 - sstep(30, 80, r)
    return (roll * (1 - flat) + bumps + hills + dam + track)

def terrain(C, mat):
    def axis(c0, c1, step, far, n=24):
        inner = np.arange(c0, c1 + 1e-6, step); lo = c0 - np.geomspace(step, far, n); hi = c1 + np.geomspace(step, far, n)
        return np.concatenate([lo[::-1], inner, hi])
    xs = axis(-150, 210, 0.75, 6000); ys = axis(-80, 90, 0.75, 6000)
    X, Y = np.meshgrid(xs, ys, indexing="xy"); Z = height(X, Y)
    nx, ny = len(xs), len(ys); co = np.stack([X, Y, Z], -1).reshape(-1, 3)
    i = np.arange(nx - 1); j = np.arange(ny - 1); I, J = np.meshgrid(i, j); a = (J * nx + I).ravel()
    quads = np.stack([a, a + 1, a + 1 + nx, a + nx], -1)
    ay = np.abs(Y - trk_c(X))
    track = (1 - sstep(TRK - 0.3, TRK + 0.5, ay)) * sstep(-400, -380, X)
    ruts = np.zeros_like(X)
    for s in (-0.85, 0.85): ruts = np.maximum(ruts, 1 - sstep(0.08, 0.22, np.abs(Y - trk_c(X) - s)))
    ruts *= track
    drive = (1 - sstep(1.6, 2.4, np.abs(X + 6))) * sstep(0, 2, Y) * (1 - sstep(9, 11, Y))
    yard = 1 - sstep(0, 3, np.maximum(np.maximum(YARD[0] - X, X - YARD[1]), np.maximum(YARD[2] - Y, Y - YARD[3])))
    dd = np.hypot(X - DAM[0], Y - DAM[1]); mud = (1 - sstep(DAM_R + 1, DAM_R + 5, dd))
    ob = mesh_obj("terrain", co, quads, C, mat, {"field": field_mask(X, Y).ravel(), "track": np.maximum(track, drive).ravel(), "ruts": ruts.ravel(),
                                                "yard": yard.ravel(), "mud": mud.ravel()}, smooth=True)
    bvh = BVHTree.FromPolygons([tuple(v) for v in co], [tuple(q) for q in quads])
    return ob, bvh
def ground(bvh, x, y):
    hit = bvh.ray_cast(V((x, y, 4000)), V((0, 0, -1))); return hit[0].z if hit[0] else 0.0

# ================================================================= materials
def land_mat(name):
    """dry paddock grass, red earth, the stubble-gold ground under the wheat, the red track with ruts, the dam's mud"""
    m, nt, out = newmat(name); tc = nn(nt, "ShaderNodeTexCoord")
    n1 = nn(nt, "ShaderNodeTexNoise", i_Scale=0.05, i_Detail=4); nt.links.new(tc.outputs["Object"], n1.inputs["Vector"])
    n2 = nn(nt, "ShaderNodeTexNoise", i_Scale=0.9, i_Detail=6); nt.links.new(tc.outputs["Object"], n2.inputs["Vector"])
    n3 = nn(nt, "ShaderNodeTexNoise", i_Scale=7.0, i_Detail=4); nt.links.new(tc.outputs["Object"], n3.inputs["Vector"])
    sep = nn(nt, "ShaderNodeSeparateXYZ"); nt.links.new(tc.outputs["Object"], sep.inputs[0])
    grass = mixc(nt, mrange(nt, n1.outputs["Fac"], 0.35, 0.65), "#d8ac4c", "#b8923e")
    grass = mixc(nt, mrange(nt, n2.outputs["Fac"], 0.55, 0.7), grass, "#8e9a3c")                     # greener tufts
    grass = mixc(nt, mrange(nt, n2.outputs["Fac"], 0.3, 0.2), grass, "#c0582c")                      # bare red earth
    red = mixc(nt, mrange(nt, n3.outputs["Fac"], 0.35, 0.65), "#c4592a", "#a8441e")
    rows = math_(nt, "SINE", math_(nt, "MULTIPLY", sep.outputs["Y"], 18.0))
    wheatg = mixc(nt, mrange(nt, rows, -1.0, 1.0), "#c99a38", "#e2b850")
    wheatg = mixc(nt, mrange(nt, n2.outputs["Fac"], 0.3, 0.2), wheatg, "#b0702c")
    c = mixc(nt, attr(nt, "field"), grass, wheatg)
    yard = mixc(nt, mrange(nt, n3.outputs["Fac"], 0.3, 0.7), "#c4602e", "#b45028")
    yard = mixc(nt, mrange(nt, n2.outputs["Fac"], 0.62, 0.72), yard, "#c8a24a")                     # a few dry grass tufts
    c = mixc(nt, attr(nt, "yard"), c, yard)
    c = mixc(nt, attr(nt, "track"), c, red)
    c = mixc(nt, math_(nt, "MULTIPLY", attr(nt, "ruts"), 0.6), c, "#7e3216")
    c = mixc(nt, attr(nt, "mud"), c, mixc(nt, mrange(nt, n3.outputs["Fac"], 0.4, 0.6), "#7a4024", "#5a321e"))
    b = principled(nt, c, 0.85, Specular_IOR_Level=0.3)
    h = math_(nt, "SUBTRACT", n2.outputs["Fac"], math_(nt, "MULTIPLY", attr(nt, "ruts"), 0.6))
    bump = nn(nt, "ShaderNodeBump", i_Strength=0.35, i_Distance=0.15); nt.links.new(h, bump.inputs["Height"]); nt.links.new(bump.outputs["Normal"], b.inputs["Normal"])
    nt.links.new(b.outputs[0], out.inputs["Surface"])
    return haze(m, 5000.0, 0.55)
def tinted_mat(name, attr_name="tint", rough=0.8): return CI.tinted(name, rough, attr_name, 0.2, 3500.0, 1.5, 0.6)
def zlines_mat(name, a, b, per=6.0, w=0.12, rough=0.7):
    """weatherboards: horizontal lines every 1/per m (object Z)"""
    m, nt, out = newmat(name); tc = nn(nt, "ShaderNodeTexCoord"); sp = nn(nt, "ShaderNodeSeparateXYZ"); nt.links.new(tc.outputs["Object"], sp.inputs[0])
    fr = math_(nt, "FRACT", math_(nt, "MULTIPLY", sp.outputs["Z"], per)); k = mrange(nt, fr, 0.0, w, 1.0, 0.0)
    n = nn(nt, "ShaderNodeTexNoise", i_Scale=3.0, i_Detail=3); nt.links.new(tc.outputs["Object"], n.inputs["Vector"])
    base = mixc(nt, mrange(nt, n.outputs["Fac"], 0.35, 0.65), a, CI.mixc(nt, 0.0, a, a) if False else a)
    bb = principled(nt, mixc(nt, k, base, b), rough)
    bump = nn(nt, "ShaderNodeBump", i_Strength=0.4, i_Distance=0.02); nt.links.new(k, bump.inputs["Height"]); nt.links.new(bump.outputs["Normal"], bb.inputs["Normal"])
    nt.links.new(bb.outputs[0], out.inputs["Surface"]); return haze(m, 3000.0)
def corr_mat(name, col, axis="X", per=14.0, metal=0.3):
    """corrugated iron: a sine bump across the ridges (object axis)"""
    m, nt, out = newmat(name); tc = nn(nt, "ShaderNodeTexCoord"); sp = nn(nt, "ShaderNodeSeparateXYZ"); nt.links.new(tc.outputs["Object"], sp.inputs[0])
    s = math_(nt, "SINE", math_(nt, "MULTIPLY", sp.outputs[axis], per * 6.283))
    n = nn(nt, "ShaderNodeTexNoise", i_Scale=2.0, i_Detail=4); nt.links.new(tc.outputs["Object"], n.inputs["Vector"])
    c = mixc(nt, mrange(nt, n.outputs["Fac"], 0.45, 0.75), col, "#a82418" if col != "#c0c6cc" else "#a4aab0")
    bb = principled(nt, c, 0.45, Metallic=metal)
    bump = nn(nt, "ShaderNodeBump", i_Strength=0.5, i_Distance=0.02); nt.links.new(s, bump.inputs["Height"]); nt.links.new(bump.outputs["Normal"], bb.inputs["Normal"])
    nt.links.new(bb.outputs[0], out.inputs["Surface"]); return haze(m, 3000.0)
def water_mat(name):
    m, nt, out = newmat(name); tc = nn(nt, "ShaderNodeTexCoord")
    n = nn(nt, "ShaderNodeTexNoise", i_Scale=1.2, i_Detail=4); nt.links.new(tc.outputs["Object"], n.inputs["Vector"])
    b = principled(nt, "#3f6a5e", 0.04, Specular_IOR_Level=0.6)
    bump = nn(nt, "ShaderNodeBump", i_Strength=0.08, i_Distance=0.05); nt.links.new(n.outputs["Fac"], bump.inputs["Height"]); nt.links.new(bump.outputs["Normal"], b.inputs["Normal"])
    nt.links.new(b.outputs[0], out.inputs["Surface"]); return haze(m, 3000.0)
def mats():
    M = CI.mats()
    M["land"] = land_mat("em_land")
    for k, c in (("p_red", "#e3262a"), ("p_orange", "#ff7a14"), ("p_yellow", "#ffcf1a"), ("p_blue", "#1f63e6"), ("p_green", "#1fb456"),
                 ("p_pink", "#ff4f9a"), ("p_purple", "#8a3cf0"), ("p_teal", "#10b8b0"), ("p_navy", "#183070"), ("p_white", "#f6f4ee")):
        M[k] = Ph("em_" + k, c, rough=0.35, noise=0.05, bump=0.0, coat=0.25)
    M["wood"] = Ph("em_wood", "#b07a48", rough=0.75, noise=0.35, nscale=6, bump=0.25, bscale=20)
    M["wood_dk"] = Ph("em_wooddk", "#6e4226", rough=0.8, noise=0.35, nscale=6, bump=0.3, bscale=20)
    M["post"] = Ph("em_post", "#8a6a4a", rough=0.85, noise=0.45, nscale=10, bump=0.4, bscale=30)
    M["boards"] = zlines_mat("em_boards", "#f4ead2", "#b8a888", 5.0, 0.1)            # cream weatherboards
    M["boards_g"] = zlines_mat("em_boards_g", "#2f8a5a", "#1f5a3a", 5.0, 0.1)         # the green shed boards
    M["roof"] = corr_mat("em_roof", "#d0352a", "X", 12.0, 0.2)                         # red tin roof
    M["iron"] = corr_mat("em_iron", "#c0c6cc", "Z", 12.0, 0.7)                         # galvanised iron (tank, shed)
    M["iron_x"] = corr_mat("em_ironx", "#c0c6cc", "X", 12.0, 0.7)
    M["trim"] = Ph("em_trim", "#f8f6f0", rough=0.5, noise=0.05, bump=0.0)
    M["door"] = Ph("em_door", "#1f8a4a", rough=0.45, noise=0.1, bump=0.05, coat=0.2)
    M["brick"] = Ph("em_brick", "#b0442a", rough=0.85, noise=0.4, nscale=12, bump=0.35, bscale=30)
    M["glass"] = Ph("em_glass", "#20405a", rough=0.04, noise=0.05, bump=0.0, spec=0.9)
    M["curtain"] = Ph("em_curtain", "#ffcf3a", rough=0.8, noise=0.1, bump=0.0)
    M["gum"] = tinted_mat("em_gum", "tint", 0.85)
    M["bark"] = Ph("em_bark", "#e2dccc", rough=0.8, noise=0.5, nscale=3, bump=0.3, bscale=6)
    M["bark2"] = Ph("em_bark2", "#c8a888", rough=0.85, noise=0.5, nscale=3, bump=0.35, bscale=6)
    M["stalk"] = tinted_mat("em_stalk", "tint", 0.7)
    M["ear"] = tinted_mat("em_ear", "tint", 0.6)
    M["hay"] = Ph("em_hay", "#f2c64a", rough=0.95, noise=0.5, nscale=25, bump=0.5, bscale=70)
    M["water"] = water_mat("em_water")
    M["khaki"] = Ph("em_khaki", "#6e7f3a", rough=0.55, noise=0.2, nscale=3, bump=0.08, coat=0.15)      # the army truck
    M["khaki_dk"] = Ph("em_khakidk", "#3f4a24", rough=0.6, noise=0.2, bump=0.1)
    M["tyre"] = Ph("em_tyre", "#1c1c20", rough=0.8, noise=0.1, bump=0.2)
    M["chrome"] = Ph("em_chrome", "#d8dde2", rough=0.15, metal=1.0, noise=0.05, bump=0.0)
    M["head"] = bk.emit("em_head", "#fff2c8", 3.0)
    M["sheet"] = Ph("em_sheet", "#c63a2a", rough=0.6, noise=0.1, bump=0.0)
    M["salt"] = tinted_mat("em_salt", "tint", 0.9)
    M["mound"] = Ph("em_mound", "#c45a2c", rough=0.95, noise=0.5, nscale=6, bump=0.6, bscale=10)
    M["cloud"] = Ph("em_cloud", "#ffffff", rough=0.95, noise=0.0, bump=0.0)
    return M

# ================================================================= prototypes
def gum_proto(name, M, rs, h=13.0):
    """a eucalyptus: pale crooked trunk forking into 3-4 limbs, each carrying flattened clumps of grey-green leaves"""
    mb = MB(name); lean = V((rs.uniform(-0.6, 0.6), rs.uniform(-0.6, 0.6), 0))
    p0 = V((0, 0, -0.5)); fork = V((0, 0, h * rs.uniform(0.3, 0.42))) + lean
    mb.tube([p0, V((0, 0, h * 0.15)) + lean * 0.3, fork], h * 0.028, M["bark"], 10)
    for k in range(rs.randint(3, 5)):
        a = rs.uniform(0, 6.28); r = h * rs.uniform(0.18, 0.32); top = fork + V((r * math.cos(a), r * math.sin(a), h * rs.uniform(0.38, 0.58)))
        mid = (fork + top) / 2 + V((rs.uniform(-0.6, 0.6), rs.uniform(-0.6, 0.6), 0))
        mb.tube([fork, mid, top], h * 0.014, M["bark"], 7)
        for _ in range(rs.randint(2, 4)):                                                         # twigs to the leaf clumps
            tw = top + V((rs.uniform(-1.8, 1.8), rs.uniform(-1.8, 1.8), rs.uniform(-0.6, 1.0))); mb.tube([top, (top + tw) / 2 + V((0, 0, 0.3)), tw], h * 0.005, M["bark2"], 4)
        for _ in range(rs.randint(9, 15)):
            c = top + V((rs.uniform(-2.4, 2.4), rs.uniform(-2.4, 2.4), rs.uniform(-1.4, 1.0))); rr = rs.uniform(0.65, 1.3)
            mb.sphere(c, rr, M["gum"], 8, 5, (1.25, 1.15, 0.55))
    return mb.mesh()
def wheat_proto(name, M, rs, n=16):
    """a clump of ripe wheat: thin stalks bending a little, each with a fat ear and whiskers"""
    mb = MB(name)
    for _ in range(n):
        x, y = rs.uniform(-0.22, 0.22), rs.uniform(-0.22, 0.22); h = rs.uniform(0.8, 1.08); bx, by = rs.uniform(-0.08, 0.08), rs.uniform(-0.08, 0.08)
        top = V((x + bx, y + by, h)); mb.tube([V((x, y, -0.05)), V((x + bx * 0.3, y + by * 0.3, h * 0.6)), top], 0.006, M["stalk"], 3)
        d = (top - V((x + bx * 0.3, y + by * 0.3, h * 0.6))).normalized()
        mb.sphere(top + d * 0.065, 0.024, M["ear"], 6, 4, (1, 1, 3.2))
        for s in (-1, 1): mb.cyl(top + d * 0.1, top + d * 0.2 + V((s * 0.02, 0, 0)), 0.002, M["ear"], 3, r1=0.001, cap=False)
    return mb.mesh()
def salt_proto(name, M, rs):
    mb = MB(name)
    for _ in range(rs.randint(4, 7)): mb.sphere((rs.uniform(-0.4, 0.4), rs.uniform(-0.4, 0.4), rs.uniform(0.15, 0.4)), rs.uniform(0.25, 0.45), M["salt"], 8, 5, (1, 1, 0.8))
    return mb.mesh()

# ================================================================= the truck (its own object)
def build_truck(M):
    """a 1930s army truck, khaki: long bonnet with round mudguards, open cab with a canvas roof, a flat tray with drop sides.
       Front towards +X; origin on the ground under the middle of the rear axle."""
    C = bk.collection("truckc"); mb = MB("truck"); w = 1.0
    mb.box(-1.2, -0.55, 0.55, 4.2, 0.55, 0.75, M["khaki_dk"])                                         # chassis rails
    mb.box(2.7, -0.62, 0.8, 4.35, 0.62, 1.55, M["khaki"])                                             # bonnet
    mb.box(4.35, -0.55, 0.78, 4.45, 0.55, 1.52, M["chrome"])                                          # radiator
    for k in range(9): mb.box(4.44, -0.5 + k * 0.125, 0.84, 4.47, -0.46 + k * 0.125, 1.46, M["khaki_dk"])
    for s in (-1, 1):
        mb.cyl((4.4, s * 0.72, 1.35), (4.62, s * 0.72, 1.35), 0.16, M["chrome"], 12); mb.cyl((4.6, s * 0.72, 1.35), (4.63, s * 0.72, 1.35), 0.13, M["head"], 12)
        # round front mudguard: a half tube over the wheel
        pts = [V((3.55 + 0.78 * math.cos(a), s * 0.95, 0.5 + 0.62 * math.sin(a))) for a in np.linspace(0.1, math.pi - 0.1, 9)]
        for i in range(8): mb.box(min(pts[i].x, pts[i + 1].x) - 0.02, s * 0.73, min(pts[i].z, pts[i + 1].z), max(pts[i].x, pts[i + 1].x) + 0.02, s * 1.13, max(pts[i].z, pts[i + 1].z) + 0.06, M["khaki"])
        mb.box(1.7, s * 0.72, 0.62, 2.8, s * 1.13, 0.68, M["khaki_dk"])                               # running board
    mb.box(1.75, -w, 0.75, 2.75, w, 1.0, M["khaki"])                                                  # cab floor + seat box
    mb.box(1.8, -w + 0.05, 1.0, 2.05, w - 0.05, 1.55, M["khaki"])                                     # seat back
    mb.box(2.6, -w, 1.0, 2.75, w, 1.5, M["khaki"])                                                    # scuttle
    mb.box(2.68, -w + 0.05, 1.5, 2.74, w - 0.05, 2.05, M["glass"])                                    # windscreen
    for s in (-1, 1): mb.cyl((2.71, s * (w - 0.03), 1.5), (2.71, s * (w - 0.03), 2.12), 0.03, M["khaki_dk"], 6); mb.cyl((1.8, s * (w - 0.03), 1.0), (1.8, s * (w - 0.03), 2.12), 0.03, M["khaki_dk"], 6)
    mb.box(1.7, -w - 0.05, 2.1, 2.8, w + 0.05, 2.18, M["sheet"] if False else M["khaki_dk"])          # canvas roof
    mb.cyl((2.35, 0.35, 1.35), (2.55, 0.35, 1.62), 0.2, M["khaki_dk"], 14, r1=0.2)                    # steering wheel (rim)
    mb.box(-1.6, -w - 0.1, 0.8, 1.7, w + 0.1, 0.92, M["wood"])                                        # the tray
    for s in (-1, 1): mb.box(-1.6, s * (w + 0.1) - 0.04, 0.92, 1.7, s * (w + 0.1) + 0.04, 1.35, M["khaki"])
    mb.box(-1.64, -w - 0.1, 0.92, -1.56, w + 0.1, 1.35, M["khaki"]); mb.box(1.62, -w - 0.1, 0.92, 1.7, w + 0.1, 1.6, M["khaki"])
    for xx in (-1.0, 0.0, 1.0):
        for s in (-1, 1): mb.box(xx - 0.04, s * (w + 0.1) - 0.05, 0.92, xx + 0.04, s * (w + 0.1) + 0.05, 1.38, M["khaki_dk"])
    mb.cyl((-1.66, 0.0, 1.1), (-1.74, 0.0, 1.1), 0.45, M["tyre"], 18)                                   # spare wheel at the back
    for xx in (0.0, 3.55):                                                                             # wheels
        for s in (-1, 1):
            mb.cyl((xx, s * 0.78, 0.5), (xx, s * 1.08, 0.5), 0.5, M["tyre"], 20)
            mb.cyl((xx, s * 1.07, 0.5), (xx, s * 1.1, 0.5), 0.3, M["khaki_dk"], 14); mb.cyl((xx, s * 1.09, 0.5), (xx, s * 1.12, 0.5), 0.08, M["chrome"], 8)
    for s in (-1, 1):                                                                                  # rear mudguards
        mb.box(-0.6, s * 0.75, 1.05, 0.6, s * 1.15, 1.1, M["khaki"])
    for xx in (-1.2, -0.4, 0.4, 1.2): mb.cyl((xx, -0.7, 0.93), (xx, 0.7, 0.93), 0.18, M["p_orange"] if False else M["wood_dk"], 8)   # ammo boxes? (rolled swags)
    ob = mb.done(C); return ob

# ================================================================= the farm
def build_farm(M, bvh, rs):
    C = bk.collection("farm"); mb = MB("farm")
    # --- the house: x -14..2, y 28..38, front (veranda) towards -Y
    x0, x1, y0, y1 = -14.0, 2.0, 28.0, 38.0; z = ground(bvh, -6, 33) - 0.05; zf = z + 0.7; zw = zf + 2.8
    mb.box(x0 - 0.2, y0 - 2.8, z, x1 + 0.2, y1 + 0.2, zf, M["wood_dk"])                                 # stumps / floor
    mb.box(x0 - 0.2, y0 - 2.8, zf - 0.08, x1 + 0.2, y0, zf, M["wood"])                                # veranda deck
    mb.box(x0, y0, zf, x1, y1, zw, M["boards"])                                                       # walls
    # hip roof (pyramidal) in red tin, then the veranda roof (skillion)
    ap = V(((x0 + x1) / 2, (y0 + y1) / 2, zw + 2.6)); ap2 = V(((x0 + x1) / 2 + 3, (y0 + y1) / 2, zw + 2.6)); ap1 = V(((x0 + x1) / 2 - 3, (y0 + y1) / 2, zw + 2.6))
    e = 0.45; A, B, Cc, D = V((x0 - e, y0 - e, zw)), V((x1 + e, y0 - e, zw)), V((x1 + e, y1 + e, zw)), V((x0 - e, y1 + e, zw))
    mb.face([A, B, ap2, ap1], M["roof"]); mb.face([B, Cc, ap2], M["roof"]); mb.face([Cc, D, ap1, ap2], M["roof"]); mb.face([D, A, ap1], M["roof"])
    mb.face([V((x0 - 0.3, y0 - 0.1, zw - 0.15)), V((x1 + 0.3, y0 - 0.1, zw - 0.15)), V((x1 + 0.3, y0 - 3.0, zw - 0.75)), V((x0 - 0.3, y0 - 3.0, zw - 0.75))], M["roof"])
    for xx in np.linspace(x0 + 0.1, x1 - 0.1, 7):                                                     # veranda posts + lace rail
        mb.box(xx - 0.07, y0 - 2.85, zf, xx + 0.07, y0 - 2.71, zw - 0.75, M["trim"])
    mb.box(x0, y0 - 2.83, zf + 0.85, x1, y0 - 2.75, zf + 0.92, M["trim"])
    for xx in np.arange(x0 + 0.2, x1, 0.22): mb.box(xx - 0.02, y0 - 2.81, zf, xx + 0.02, y0 - 2.77, zf + 0.88, M["trim"])
    mb.box(-7.0, y0 - 0.06, zf, -5.8, y0 + 0.02, zf + 2.1, M["door"])                                 # front door + windows
    for wx in (-12.0, -9.6, -3.2, -0.8):
        mb.box(wx - 0.6, y0 - 0.07, zf + 0.75, wx + 0.6, y0 + 0.02, zf + 2.15, M["trim"])
        mb.box(wx - 0.5, y0 - 0.1, zf + 0.85, wx + 0.5, y0 - 0.05, zf + 2.05, M["glass"])
        mb.box(wx - 0.5, y0 - 0.12, zf + 1.6, wx + 0.5, y0 - 0.09, zf + 2.05, M["curtain"])
        mb.box(wx - 0.04, y0 - 0.13, zf + 0.85, wx + 0.04, y0 - 0.1, zf + 2.05, M["trim"])
    mb.box(x1 - 2.2, y1 - 1.6, zw - 0.5, x1 - 1.2, y1 - 0.6, zw + 3.4, M["brick"])                    # chimney
    for k in range(3): mb.box(-12.5 + k * 1.0, y0 - 2.4, zf, -12.0 + k * 1.0, y0 - 1.9, zf + 0.45, M["wood"])   # a bench, pots
    mb.cyl((-1.0, y0 - 1.0, zf), (-1.0, y0 - 1.0, zf + 0.5), 0.25, M["p_orange"], 10, r1=0.3); mb.sphere((-1.0, y0 - 1.0, zf + 0.75), 0.35, M["gum"] if False else M["p_green"], 8, 5)
    mb.box(-10.2, y0 - 2.7, zf - 0.7, -2.6, y0 - 2.75, zf, M["wood"])                                  # steps
    for k in range(3): mb.box(-7.4, y0 - 2.8 - 0.3 * (k + 1), z + 0.23 * k, -5.4, y0 - 2.8 - 0.3 * k, z + 0.23 * (k + 1), M["wood"])
    # --- water tank on a stand (x 6, y 34) and the windmill (x -22, y 24)
    zt = ground(bvh, 6, 34)
    for sx in (-1, 1):
        for sy in (-1, 1): mb.cyl((6 + sx * 1.3, 34 + sy * 1.3, zt - 0.2), (6 + sx * 1.3, 34 + sy * 1.3, zt + 3.0), 0.1, M["post"], 6)
    mb.box(4.4, 32.4, zt + 2.9, 7.6, 35.6, zt + 3.1, M["wood"])
    mb.cyl((6, 34, zt + 3.1), (6, 34, zt + 5.6), 1.6, M["iron"], 28); mb.cyl((6, 34, zt + 5.6), (6, 34, zt + 6.1), 1.65, M["iron_x"], 28, r1=0.15)
    zw2 = ground(bvh, -22, 24); H = 11.0
    legs = [V((-22 + sx * 1.4, 24 + sy * 1.4, zw2 - 0.2)) for sx, sy in ((-1, -1), (1, -1), (1, 1), (-1, 1))]
    top = V((-22, 24, zw2 + H))
    for L in legs: mb.cyl(L, top + (L - V((-22, 24, L.z))) * 0.12, 0.06, M["galv"], 6)
    for t in np.linspace(0.12, 0.85, 6):
        ring = [L.lerp(top + (L - V((-22, 24, L.z))) * 0.12, t) for L in legs]
        for i in range(4): mb.cyl(ring[i], ring[(i + 1) % 4], 0.03, M["galv"], 4)
    hub = top + V((0, -0.6, 0.3)); mb.cyl(top, hub, 0.12, M["galv"], 8); mb.sphere(hub, 0.22, M["p_red"], 10, 6)
    for k in range(18):                                                                                # the fan of blades
        a = 2 * math.pi * k / 18; d = V((math.cos(a), 0, math.sin(a)))
        p1 = hub + d * 0.5; p2 = hub + d * 2.3; tt = V((-math.sin(a), 0.25, math.cos(a))) * 0.17
        mb.face([p1 - tt * 0.5, p2 - tt, p2 + tt, p1 + tt * 0.5], M["galv"]); mb.face([p1 + tt * 0.5, p2 + tt, p2 - tt, p1 - tt * 0.5], M["galv"])
    mb.cyl(hub + d * 0, hub + V((0, 0, 0)) + V((0, 0, 0.001)), 0.01, M["galv"], 3)
    mb.cyl(hub - V((0, -0.1, 0)), hub + V((0, 3.2, 0)), 0.05, M["galv"], 6)                           # tail boom + red vane
    mb.face([hub + V((0, 2.2, -0.5)), hub + V((0, 3.6, -0.7)), hub + V((0, 3.6, 0.9)), hub + V((0, 2.2, 0.5))], M["p_red"])
    mb.face([hub + V((0, 2.2, 0.5)), hub + V((0, 3.6, 0.9)), hub + V((0, 3.6, -0.7)), hub + V((0, 2.2, -0.5))], M["p_red"])
    mb.cyl((-21.0, 22.0, zw2 - 0.1), (-21.0, 22.0, zw2 + 0.7), 1.4, M["iron"], 20)                    # the trough under it
    mb.cyl((-21.0, 22.0, zw2 + 0.55), (-21.0, 22.0, zw2 + 0.6), 1.33, M["water"], 20)
    # --- the shed (x 10..18, y 38..44), open front, hay bales and a cart
    zs = ground(bvh, 14, 41)
    mb.box(9.8, 43.8, zs, 18.2, 44.0, zs + 3.6, M["boards_g"]); mb.box(9.8, 38.0, zs, 10.0, 44.0, zs + 3.6, M["boards_g"]); mb.box(18.0, 38.0, zs, 18.2, 44.0, zs + 3.6, M["boards_g"])
    mb.face([V((9.5, 37.6, zs + 3.3)), V((18.5, 37.6, zs + 3.3)), V((18.5, 44.4, zs + 4.2)), V((9.5, 44.4, zs + 4.2))], M["iron_x"])
    for k in range(4): mb.cyl((11.5 + k * 1.6, 41.5, zs + 0.6), (11.5 + k * 1.6, 42.9, zs + 0.6), 0.62, M["hay"], 16)
    for k in range(3): mb.cyl((12.3 + k * 1.6, 41.5, zs + 1.75), (12.3 + k * 1.6, 42.9, zs + 1.75), 0.6, M["hay"], 16)
    # --- the drive: a gate (two posts and a red bar) and the mailbox drum on a post
    yf = float(trk_c(-6)) + FENCE
    for s in (-1, 1): mb.cyl((-6 + s * 2.4, yf, -0.3), (-6 + s * 2.4, yf, 1.7), 0.12, M["post"], 8)
    mb.box(-8.4, yf - 0.04, 1.55, -3.6, yf + 0.04, 1.7, M["p_red"])
    mb.cyl((-9.6, yf - 0.6, -0.2), (-9.6, yf - 0.6, 1.0), 0.06, M["post"], 6)
    mb.cyl((-9.95, yf - 0.6, 1.25), (-9.25, yf - 0.6, 1.25), 0.27, M["p_blue"], 14)
    # --- the dam: water, the haystack the soldiers hide behind, a dead tree
    mb.cyl((DAM[0], DAM[1], -0.9), (DAM[0], DAM[1], -0.85), DAM_R + 0.6, M["water"], 48)
    hx, hy = DAM[0] - 9.0, DAM[1] - 13.5; zh = ground(bvh, hx, hy)
    mb.sphere((hx, hy, zh + 0.6), 2.3, M["hay"], 18, 10, (1.3, 0.9, 0.9))
    mb.sphere((hx - 2.6, hy + 0.6, zh + 0.4), 1.5, M["hay"], 16, 8, (1.0, 0.9, 0.75))
    for k in range(3): mb.cyl((hx + 3.2 + k * 0.1, hy - 0.4 + k * 1.05, zh + 0.55), (hx + 3.2 + k * 0.1, hy + 0.5 + k * 1.05, zh + 0.55), 0.55, M["hay"], 14)
    mb.done(C)
def build_fences(M, bvh):
    C = bk.collection("fences"); mb = MB("fences")
    for s in (-1, 1):
        xs = np.arange(-130.0, 196.0, 3.2); prev = None
        for x in xs:
            if s > 0 and abs(x + 6) < 2.8: prev = None; continue                                       # the gate gap
            y = float(trk_c(x)) + s * FENCE; z = ground(bvh, x, y)
            mb.cyl((x, y, z - 0.3), (x, y, z + 1.15), 0.07, M["post"], 6)
            if prev is not None:
                for hh in (0.45, 0.75, 1.05): mb.cyl((prev[0], prev[1], prev[2] + hh), (x, y, z + hh), 0.007, M["galv"], 3, cap=False)
            prev = (x, y, z)
    mb.done(C)
def build_far(M, rs):
    """a few cumulus clouds (lumpy white spheres) low over the far hills"""
    C = bk.collection("clouds"); mb = MB("clouds")
    for k in range(9):
        a = rs.uniform(math.radians(40), math.radians(140)); d = rs.uniform(1500, 2600); cx, cy = 30 + d * math.cos(a), d * math.sin(a); cz = rs.uniform(260, 420)
        for _ in range(rs.randint(6, 10)):
            mb.sphere((cx + rs.uniform(-90, 90), cy + rs.uniform(-30, 30), cz + rs.uniform(-10, 40)), rs.uniform(40, 80), M["cloud"], 10, 6, (1.3, 1.0, 0.7))
    mb.done(C)

# ================================================================= vegetation: wheat, gum trees, saltbush, termite mounds
def vegetation(M, bvh, rs, quick=False):
    VC = bk.collection("vegetation")
    # wheat clumps in the fields, dense near the action (x -70..150, |y| < 62)
    wp = [wheat_proto(f"wheat{k}", M, rs) for k in range(6)]; wc = proto_coll("p_wheat", wp)
    golds = [(0.80, 0.52, 0.12), (0.86, 0.60, 0.16), (0.74, 0.46, 0.10), (0.90, 0.66, 0.22)]
    step = 0.62 if quick else 0.40
    gx = np.arange(-70, 150, step); gy = np.arange(-62, 62, step); GX, GY = np.meshgrid(gx, gy, indexing="xy")
    GX = GX + rs.uniform(-0.45, 0.45, GX.shape) * step; GY = GY + rs.uniform(-0.45, 0.45, GY.shape) * step
    fm = field_mask(GX, GY); keep = fm > 0.5 + 0.3 * rs.uniform(0, 1, fm.shape)
    clear = (GX > 56.5 + 0.8 * rs.uniform(0, 1, GX.shape)) & (GX < 64.3 - 0.8 * rs.uniform(0, 1, GX.shape)) & (GY > -20.5) & (GY < -10.5 - 0.8 * rs.uniform(0, 1, GX.shape))   # the lookout's trampled clearing
    keep &= ~clear
    hide = (GX > 84.5 + 0.8 * rs.uniform(0, 1, GX.shape)) & (GX < 93.5) & (GY > 10.5 + 0.8 * rs.uniform(0, 1, GX.shape)) & (GY < 18.5)   # the soldiers' trampled hide behind the haystack
    keep &= ~hide
    X = GX[keep]; Y = GY[keep]
    eat = nsamp(11, X, Y, 22.0, 2.0) > 0.52                                                            # the patches the emus eat
    eat |= (np.abs(X - 40) < 70) & (np.abs(Y - trk_c(X)) < 14) & (nsamp(12, X, Y, 9.0) > 0.42)
    for name, sel in (("wheat_keep", ~eat), ("wheat_eat", eat)):
        x = X[sel]; y = Y[sel]; z = np.array([ground(bvh, a, b) for a, b in zip(x, y)])
        n = len(x); s = rs.uniform(0.85, 1.2, n)
        scatter(name, wc, np.stack([x, y, z], -1), rs.randint(0, 6, n), np.stack([rs.uniform(-0.08, 0.08, n), rs.uniform(-0.08, 0.08, n), rs.uniform(0, 6.28, n)], -1),
                np.stack([s, s, s * rs.uniform(0.9, 1.1, n)], -1), {"tint": np.array([golds[i] for i in rs.randint(0, 4, n)])}, VC)
        print(name, n)
    # gum trees: round the yard, along the track at the far ends, by the dam, and scattered in the paddocks
    gp = [gum_proto(f"gum{k}", M, rs, rs.uniform(10, 16)) for k in range(7)]; gc = proto_coll("p_gum", gp)
    greens = [(0.20, 0.30, 0.12), (0.26, 0.34, 0.16), (0.18, 0.26, 0.14), (0.30, 0.36, 0.18), (0.22, 0.32, 0.20)]
    pos, pid, rot, scl, tint = [], [], [], [], []
    def add(x, y, s=1.0):
        pos.append((x, y, ground(bvh, x, y))); pid.append(rs.randint(7)); rot.append((0, 0, rs.uniform(0, 6.28))); ss = s * rs.uniform(0.8, 1.2); scl.append((ss, ss, ss))
        tint.append(greens[rs.randint(5)])
    for x, y in ((-30, 44), (-26, 12), (16, 50), (24, 14), (-34, 30), (6, 48), (-18, 50), (28, 40)): add(x + rs.uniform(-2, 2), y + rs.uniform(-2, 2), 1.15)
    for x, y in ((DAM[0] + 12, DAM[1] + 6), (DAM[0] + 4, DAM[1] + 13), (DAM[0] - 12, DAM[1] + 9)): add(x, y, 1.1)
    for _ in range(30000):
        x = rs.uniform(-1500, 1700); y = rs.uniform(-1500, 1600)
        if field_mask(x, y) > 0.05 or in_yard(x, y, 4) or abs(y - float(trk_c(x))) < 9 or np.hypot(x - DAM[0], y - DAM[1]) < DAM_R + 8: continue
        if rs.rand() > 0.15 + 0.85 * float(CI.sstep(0.45, 0.62, nsamp(5, x, y, 260.0, 2.0))): continue
        add(x, y)
    scatter("gums", gc, pos, pid, rot, scl, {"tint": tint}, VC); print("gums", len(pos))
    json.dump([[round(a, 1), round(b, 1), round(c, 1), round(float(d[2]), 2)] for (a, b, c), d in zip(pos, scl) if -160 < a < 220 and -90 < b < 100], open("/home/user/emus/sets/trees.json", "w"))
    # saltbush and termite mounds in the paddocks near the field edges
    sp = [salt_proto(f"salt{k}", M, rs) for k in range(4)]; sc_ = proto_coll("p_salt", sp)
    pos, pid, rot, scl, tint = [], [], [], [], []
    for _ in range(9000):
        x = rs.uniform(-260, 330); y = rs.uniform(-200, 220)
        if field_mask(x, y) > 0.05 or in_yard(x, y, 1) or abs(y - float(trk_c(x))) < 4.5 or np.hypot(x - DAM[0], y - DAM[1]) < DAM_R + 3: continue
        pos.append((x, y, ground(bvh, x, y))); pid.append(rs.randint(4)); rot.append((0, 0, rs.uniform(0, 6.28))); s = rs.uniform(0.6, 1.4); scl.append((s, s, s))
        tint.append([(0.42, 0.48, 0.34), (0.36, 0.44, 0.30), (0.48, 0.50, 0.36)][rs.randint(3)])
    scatter("saltbush", sc_, pos, pid, rot, scl, {"tint": tint}, VC); print("salt", len(pos))
    MC = bk.collection("mounds"); mb = MB("mounds")
    for _ in range(60):
        x = rs.uniform(-200, 260); y = rs.uniform(-160, 180)
        if field_mask(x, y) > 0.05 or in_yard(x, y, 3) or abs(y - float(trk_c(x))) < 6: continue
        z = ground(bvh, x, y); h = rs.uniform(0.8, 2.2); mb.cyl((x, y, z - 0.2), (x + rs.uniform(-0.2, 0.2), y, z + h), h * 0.35, M["mound"], 9, r1=0.06)
    mb.done(MC)

# ================================================================= build
def build(quick=False):
    sc = bk.reset(); bk.setup_render(sc, samples=6)
    bpy.data.collections.new("protos")
    rs = np.random.RandomState(11); random.seed(11)
    M = mats(); CI.light(sc); print("mats", round(time.time() - T0, 1))
    sun = bpy.data.objects.get("sun"); sun.data.energy = 4.8; sun.data.color = (1.0, 0.93, 0.80)
    LC = bk.collection("land")
    ter, bvh = terrain(LC, M["land"]); print("terrain", round(time.time() - T0, 1))
    gx = np.arange(-150, 212, 1.0); gy = np.arange(-80, 92, 1.0); GX, GY = np.meshgrid(gx, gy, indexing="xy")
    json.dump({"x0": -150, "y0": -80, "d": 1.0, "nx": len(gx), "ny": len(gy), "z": [round(float(v), 3) for v in height(GX, GY).ravel()],
               "trk": [[float(x), round(float(trk_c(x)), 3)] for x in np.arange(-150, 212, 2.0)]}, open("/home/user/emus/sets/ground.json", "w"))
    build_farm(M, bvh, rs); build_fences(M, bvh); build_far(M, rs); build_truck(M); print("props", round(time.time() - T0, 1))
    vegetation(M, bvh, rs, quick); print("veg", round(time.time() - T0, 1))
    sc.frame_set(1); bpy.context.preferences.filepaths.save_version = 0
    bpy.ops.wm.save_as_mainfile(filepath="/home/user/emus/sets/emus.blend", compress=True)
    print("SAVED", round(time.time() - T0, 1), "s")

if __name__ == "__main__":
    build(quick="--quick" in sys.argv)
