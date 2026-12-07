# "El bocadillo": a big ski-jump hill on a sunny winter afternoon (Z up, metres; jumpers go down the in-run towards +X).
#   hill.py gives the profile: start bar at (0, 0, ZG), take-off edge (XT, 0, ZT), landing hill land(u), u = x - XT, out-run ~z 0.
#   Top deck (x -14..0) with the start hut, the weighing scale (dial needle 'scale_needle') and a snack table.
#   Landing hill with coloured distance lines, K / HS lines, boards; judges' tower; out-run with stands, crowd, flags, arch.
#   Spruce forests, snowy mountains, a valley village of painted chalets. Skis rigged per jumper (see build_skis).
# Run: /home/user/bvenv/bin/python salto.py  ->  sets/salto.blend
import json, bpy, bmesh, math, random, os, sys, time
import numpy as np
from mathutils import Vector, Matrix
from mathutils.bvhtree import BVHTree
sys.path.insert(0, "/home/user/traje")
import bk
from bk import hexc
import ci as CI
CI.SUN = Vector((-0.42, -0.80, 0.43)).normalized()          # towards the sun: south-south-west, ~25 deg high (warm afternoon)
CI.HAZE = (0.55, 0.70, 0.98, 1)
import circuito_tex as CT
import circuito_parts as CP
from circuito_parts import MB, V
import hill as HL
from hill import inrun, land, halfw, XT, ZT, ZG, S_T, dist_u, K, HS
T0 = time.time()
nn, math_, mixc, mrange, attr, principled, newmat, haze, img = CI.nn, CI.math_, CI.mixc, CI.mrange, CI.attr, CI.principled, CI.newmat, CI.haze, CI.img
Ph = CI.Ph; mesh_obj = CI.mesh_obj; scatter = CI.scatter; proto_coll = CI.proto_coll
def sstep(a, b, x): t = np.clip((np.asarray(x, float) - a) / (b - a), 0, 1); return t * t * (3 - 2 * t)
nsamp = CI.nsamp
W_IN = 1.8                         # in-run half width

# ================================================================= ground
G_SLOPE = math.tan(math.radians(22.0))
def base(x):
    """valley floor along the hill axis: the mountain slope under the in-run, the landing hill, the out-run, the valley"""
    x = np.asarray(x, float); u = x - XT
    up = land(0.0) + np.maximum(0, -u) * G_SLOPE + 0.0
    lh = np.interp(u, HL._U, HL._H)
    b = np.where(u < 0, up, lh)
    b = np.where(u > 330, HL._H[-1] - 0.02 * (u - 330), b)
    return b
def hw(x):
    u = np.asarray(x, float) - XT
    w = np.where(u < -2, 5.0, 9.0 + 10.0 * sstep(0, 130, u) + 22.0 * sstep(150, 215, u))
    return np.where(u > 330, 41.0 + 0.0 * u, w)
def height(x, y):
    x = np.asarray(x, float); y = np.asarray(y, float); ay = np.abs(y); w = hw(x); yo = np.maximum(0, ay - w)
    n1 = nsamp(1, x, y, 900.0); n2 = nsamp(2, x, y, 2600.0, 2.2); n3 = nsamp(3, x, y, 300.0)
    u = x - XT
    bank_k = np.where(u < -2, 0.55, np.where(u < 190, 0.34, 0.22))                   # steep forested sides, gentler round the out-run
    bank = yo * bank_k * sstep(0, 6, yo) + 14 * (n3 - 0.5) * sstep(20, 80, yo)
    d = np.hypot(np.maximum(0, x - 450) * 0.6, ay)                                    # distance into the mountains
    mount = (380 + 700 * n2) * sstep(260, 1700, np.maximum(ay, -x + 0)) * (0.55 + 0.6 * n1)
    behind = sstep(-40, -500, x) * (120 + 300 * n1)                                    # the mountain rises behind the start tower
    valley = np.where(u > 330, -8 * sstep(330, 700, u), 0.0)
    return base(x) + bank + mount + behind + valley
def terrain(C, mat):
    def axis(c0, c1, step, far, n=24):
        inner = np.arange(c0, c1 + 1e-6, step); lo = c0 - np.geomspace(step, far, n); hi = c1 + np.geomspace(step, far, n)
        return np.concatenate([lo[::-1], inner, hi])
    xs = axis(-60, 520, 2.0, 7000); ys = axis(-110, 110, 2.0, 7000)
    X, Y = np.meshgrid(xs, ys, indexing="xy"); Z = height(X, Y)
    nx, ny = len(xs), len(ys); co = np.stack([X, Y, Z], -1).reshape(-1, 3)
    i = np.arange(nx - 1); j = np.arange(ny - 1); I, J = np.meshgrid(i, j); a = (J * nx + I).ravel()
    quads = np.stack([a, a + 1, a + 1 + nx, a + nx], -1)
    U = X - XT; groom = (1 - sstep(-0.3, 0.3, np.abs(Y) - hw(X))) * sstep(-3, 0, U)
    # steep ground shows rock: slope from the height field
    gz = np.gradient(Z, axis=1) / np.gradient(X, axis=1); gy = np.gradient(Z, axis=0) / np.gradient(Y, axis=0); slope = np.hypot(gz, gy)
    ob = mesh_obj("terrain", co, quads, C, mat, {"groom": groom.ravel(), "u": U.ravel(), "rock": sstep(0.75, 1.25, slope).ravel(),
                                                "forest": CI.sstep(0.45, 0.6, nsamp(5, X, Y, 700.0, 2.0)).ravel()}, smooth=True)
    bvh = BVHTree.FromPolygons([tuple(v) for v in co], [tuple(q) for q in quads])
    return ob, bvh
def ground(bvh, x, y):
    hit = bvh.ray_cast(V((x, y, 4000)), V((0, 0, -1))); return hit[0].z if hit[0] else 0.0

# ================================================================= materials
def snow_mat(name):
    """terrain: fresh snow (sparkly, blue in shadow), groomed hill smoother and brighter, rock on steep ground, forest floor"""
    m, nt, out = newmat(name); tc = nn(nt, "ShaderNodeTexCoord")
    n1 = nn(nt, "ShaderNodeTexNoise", i_Scale=0.08, i_Detail=4); nt.links.new(tc.outputs["Object"], n1.inputs["Vector"])
    n2 = nn(nt, "ShaderNodeTexNoise", i_Scale=1.5, i_Detail=6); nt.links.new(tc.outputs["Object"], n2.inputs["Vector"])
    vor = nn(nt, "ShaderNodeTexVoronoi", i_Scale=60.0); nt.links.new(tc.outputs["Object"], vor.inputs["Vector"])
    snow = mixc(nt, mrange(nt, n1.outputs["Fac"], 0.3, 0.7), "#e4eaf3", "#d3ddec")
    rock = mixc(nt, mrange(nt, n2.outputs["Fac"], 0.35, 0.65), "#6a5e58", "#4a4248")
    rock = mixc(nt, mrange(nt, n1.outputs["Fac"], 0.45, 0.6), rock, "#eef2f8")                     # snow patches on the rock
    c = mixc(nt, attr(nt, "rock"), snow, rock)
    groom = attr(nt, "groom")
    # groomed hill: corduroy lines down the hill (u), a touch whiter
    u = attr(nt, "u"); cord = math_(nt, "SINE", math_(nt, "MULTIPLY", u, 9.0))
    gcol = mixc(nt, mrange(nt, cord, -1, 1), "#e8eef7", "#d6e0ee")
    c = mixc(nt, groom, c, gcol)
    b = principled(nt, c, 0.55, Specular_IOR_Level=0.45, Subsurface_Weight=0.05)
    sp = mrange(nt, vor.outputs["Distance"], 0.0, 0.06, 1.0, 0.0)                                    # glints
    bump = nn(nt, "ShaderNodeBump", i_Strength=0.25, i_Distance=0.2); nt.links.new(math_(nt, "ADD", n2.outputs["Fac"], math_(nt, "MULTIPLY", sp, 0.2)), bump.inputs["Height"]); nt.links.new(bump.outputs["Normal"], b.inputs["Normal"])
    nt.links.new(b.outputs[0], out.inputs["Surface"])
    return haze(m, 7000.0, 0.6)
def ice_mat(name):
    """in-run: white deck with two blue ice tracks (attribute 'lat' across, metres)"""
    m, nt, out = newmat(name); lat = attr(nt, "lat"); al = math_(nt, "ABSOLUTE", lat)
    tr = math_(nt, "MULTIPLY", mrange(nt, al, 0.06, 0.09), mrange(nt, al, 0.28, 0.25))
    c = mixc(nt, tr, "#f2f5fa", "#7fb6ec")
    edge = mrange(nt, al, W_IN - 0.35, W_IN - 0.3)
    c = mixc(nt, edge, c, "#e03a2a")
    b = principled(nt, c, 0.4, Specular_IOR_Level=0.6); nt.links.new(mrange(nt, tr, 0, 1, 0.45, 0.08), b.inputs["Roughness"])
    nt.links.new(b.outputs[0], out.inputs["Surface"]); return haze(m, 3500.0)
def ads_mat(name):
    """advertising boards: one 8 m board per unit of U, a random row of the abstract ads atlas (as CI.wall_mat's face)"""
    m, nt, out = newmat(name); uv = nn(nt, "ShaderNodeUVMap"); sp = nn(nt, "ShaderNodeSeparateXYZ"); nt.links.new(uv.outputs[0], sp.inputs[0])
    U, Vv = sp.outputs[0], sp.outputs[1]
    k = math_(nt, "FLOOR", U); hsh = math_(nt, "FRACT", math_(nt, "MULTIPLY", math_(nt, "SINE", math_(nt, "MULTIPLY", k, 12.9898)), 43758.5453))
    row = math_(nt, "FLOOR", math_(nt, "MULTIPLY", hsh, 8.0))
    vv = math_(nt, "DIVIDE", math_(nt, "ADD", row, math_(nt, "MINIMUM", math_(nt, "MAXIMUM", Vv, 0.0), 1.0)), 8.0)
    cb = nn(nt, "ShaderNodeCombineXYZ"); nt.links.new(math_(nt, "FRACT", U), cb.inputs[0]); nt.links.new(vv, cb.inputs[1])
    ad = img(nt, CT.ads_png(), cb.outputs[0], interp="Cubic", ext="EXTEND").outputs["Color"]
    b = principled(nt, ad, 0.4); nt.links.new(b.outputs[0], out.inputs["Surface"]); return haze(m, 5000.0, 0.6)
def tinted_mat(name, attr_name="tint", rough=0.8): return CI.tinted(name, rough, attr_name, 0.2, 3500.0, 1.5, 0.6)

def mats():
    M = CI.mats()
    M["snow"] = snow_mat("sa_snow"); M["ice"] = ice_mat("sa_ice")
    for k, c in (("p_red", "#e3262a"), ("p_orange", "#ff7a14"), ("p_yellow", "#ffcf1a"), ("p_blue", "#1f63e6"), ("p_green", "#1fb456"),
                 ("p_pink", "#ff4f9a"), ("p_purple", "#8a3cf0"), ("p_teal", "#10b8b0"), ("p_navy", "#183070"), ("p_white", "#f6f4ee")):
        M[k] = Ph("sa_" + k, c, rough=0.35, noise=0.05, bump=0.0, coat=0.25)
    M["wood"] = Ph("sa_wood", "#b07a48", rough=0.75, noise=0.35, nscale=6, bump=0.25, bscale=20)
    M["wood_dk"] = Ph("sa_wooddk", "#7a4a2a", rough=0.75, noise=0.3, nscale=6, bump=0.25, bscale=20)
    M["deck"] = Ph("sa_deck", "#c08a52", rough=0.7, noise=0.3, nscale=8, bump=0.3, bscale=30)
    M["concrete"] = Ph("sa_concrete", "#d8d2c8", rough=0.85, noise=0.15, nscale=2, bump=0.15, bscale=8)
    M["snowcap"] = Ph("sa_snowcap", "#f4f7fc", rough=0.6, noise=0.1, bump=0.1)
    M["glass"] = Ph("sa_glass", "#1a3a5a", rough=0.04, noise=0.05, bump=0.0, spec=0.9)
    M["dial"] = Ph("sa_dial", "#fffaf0", rough=0.4, noise=0.0, bump=0.0)
    M["spruce"] = tinted_mat("sa_spruce", "tint", 0.85)
    M["bark"] = Ph("sa_bark", "#5a3a26", rough=0.9, noise=0.3, bump=0.3)
    M["chalet"] = tinted_mat("sa_chalet", "tint", 0.75)
    M["cloth"] = cloth_mat("sa_cloth")
    M["line_blue"] = Ph("sa_lblue", "#1d6ef0", rough=0.6, noise=0.1, bump=0.0); M["line_red"] = Ph("sa_lred", "#e8202a", rough=0.6, noise=0.1, bump=0.0)
    M["line_green"] = Ph("sa_lgreen", "#16b84c", rough=0.6, noise=0.1, bump=0.0); M["spruce_line"] = Ph("sa_sline", "#1f6a2e", rough=0.9, noise=0.4, nscale=20, bump=0.3, bscale=40)
    M["net_o"] = net_mat("sa_neto", "#ff6a10"); M["net_b"] = net_mat("sa_netb", "#1f63e6")
    return M
def cloth_mat(name):
    """a red / white checked tablecloth"""
    m, nt, out = newmat(name); uv = nn(nt, "ShaderNodeUVMap"); sp = nn(nt, "ShaderNodeSeparateXYZ"); nt.links.new(uv.outputs[0], sp.inputs[0])
    k = math_(nt, "MODULO", math_(nt, "ADD", math_(nt, "FLOOR", math_(nt, "MULTIPLY", sp.outputs[0], 8)), math_(nt, "FLOOR", math_(nt, "MULTIPLY", sp.outputs[1], 8))), 2.0)
    b = principled(nt, mixc(nt, k, "#e8262a", "#fbf8f2"), 0.8); nt.links.new(b.outputs[0], out.inputs["Surface"]); return haze(m, 3000.0)
def net_mat(name, col):
    m, nt, out = newmat(name); uv = nn(nt, "ShaderNodeUVMap"); sp = nn(nt, "ShaderNodeSeparateXYZ"); nt.links.new(uv.outputs[0], sp.inputs[0])
    gx = math_(nt, "ABSOLUTE", math_(nt, "SINE", math_(nt, "MULTIPLY", sp.outputs[0], 40.0))); gy = math_(nt, "ABSOLUTE", math_(nt, "SINE", math_(nt, "MULTIPLY", sp.outputs[1], 40.0)))
    a = math_(nt, "MAXIMUM", mrange(nt, gx, 0.85, 0.95), mrange(nt, gy, 0.85, 0.95))
    b = principled(nt, col, 0.7); tr = nn(nt, "ShaderNodeBsdfTransparent"); ms = nn(nt, "ShaderNodeMixShader")
    nt.links.new(math_(nt, "MAXIMUM", a, 0.35), ms.inputs[0]); nt.links.new(tr.outputs[0], ms.inputs[1]); nt.links.new(b.outputs[0], ms.inputs[2]); nt.links.new(ms.outputs[0], out.inputs["Surface"])
    m.blend_method = "HASHED" if hasattr(m, "blend_method") else None
    return m

# ================================================================= the in-run, the tower, the top deck
def P3(s, lat, dz=0.0):
    x, z, _ = inrun(s); return V((x, lat, z + dz))
def build_inrun(M, bvh):
    C = bk.collection("inrun")
    ss = np.concatenate([np.arange(0.0, S_T, 0.5), [S_T]])
    lats = np.linspace(-W_IN, W_IN, 25)
    co, lat_a, quads = [], [], []
    for s in ss:
        for la in lats: q = P3(s, la, 0.0); co.append(tuple(q)); lat_a.append(la)
    nj = len(lats)
    for i in range(len(ss) - 1):
        for j in range(nj - 1): quads.append((i * nj + j, i * nj + j + 1, (i + 1) * nj + j + 1, (i + 1) * nj + j))
    mesh_obj("inrun_track", co, np.array(quads), C, M["ice"], {"lat": lat_a})
    # side walls with ads (both sides), coping in red; the girder under the deck; columns down to the ground
    mb = MB("inrun_struct")
    for side in (-1, 1):
        G = []; UV = []
        for s in ss[::2]:
            q0 = P3(s, side * (W_IN + 0.05), -0.05); q1 = P3(s, side * (W_IN + 0.05), 0.5)
            G.append([q0, q1]); UV.append([(s / 9.0 + (0.31 if side > 0 else 0.0), 0.0), (s / 9.0 + (0.31 if side > 0 else 0.0), 1.0)])
        mb.grid(G, M["ads_wall"], UV, smooth=False, flip=(side > 0))
        G = [[P3(s, side * (W_IN + 0.05), 0.5), P3(s, side * (W_IN + 0.35), 0.5), P3(s, side * (W_IN + 0.35), -0.6)] for s in ss[::2]]
        mb.grid(G, M["p_red"], None, smooth=False, flip=(side < 0))
    # box girder 2.4 m deep under the deck, orange
    G = [[P3(s, -W_IN - 0.35, -0.6), P3(s, -W_IN, -2.6), P3(s, W_IN, -2.6), P3(s, W_IN + 0.35, -0.6)] for s in ss[::2]]
    mb.grid(G, M["p_orange"], None, smooth=False)
    # the walkway / stairs on the +y side: a stepped strip with a blue rail
    for s in np.arange(0.5, S_T - 6, 0.7):
        a = P3(s, W_IN + 0.4, 0.1); b = P3(s + 0.7, W_IN + 1.6, 0.1)
        mb.box(a.x, a.y, b.z - 0.1, b.x, b.y, a.z, M["grating"])
    for s in np.arange(0.0, S_T - 6, 2.0):
        a = P3(s, W_IN + 1.6, 0.0); mb.cyl(a, a + V((0, 0, 1.1)), 0.03, M["p_blue"], 6)
    rail = [P3(s, W_IN + 1.6, 1.1) for s in np.arange(0.0, S_T - 5, 1.0)]; mb.tube(rail, 0.04, M["p_blue"], 6)
    # columns every 9 m from the girder down to the ground (lattice-like: two legs + braces), red
    for s in np.arange(6.0, S_T - 4, 9.0):
        for side in (-1, 1):
            top = P3(s, side * (W_IN - 0.2), -2.6); g = ground(bvh, top.x, top.y)
            if top.z - g < 1.0: continue
            mb.cyl(V((top.x, top.y + side * 1.4, g - 1)), top, 0.28, M["p_red"], 8)
        topm = P3(s, 0, -2.6); g = ground(bvh, topm.x, 0)
        for k in range(int((topm.z - g) / 4)):
            z0 = g + k * 4; mb.cyl(V((topm.x, -W_IN - 1.0, z0)), V((topm.x, W_IN + 1.0, z0 + 4)), 0.07, M["galv"], 5)
    # the take-off table end: a red-white striped lip
    e = P3(S_T, 0, 0); mb.box(e.x - 0.05, -W_IN - 0.35, e.z - 3.2, e.x + 0.15, W_IN + 0.35, e.z + 0.02, M["p_red"])
    for k in range(6): mb.box(e.x + 0.15, -W_IN - 0.35 + k * 0.7, e.z - 0.5, e.x + 0.2, -W_IN + 0.0 + k * 0.7, e.z, M["p_white"] if k % 2 else M["p_red"])
    mb.done(C)
    return C

def build_top(M, bvh):
    """the start deck at the top: bar, hut, the weighing scale, a snack table, flags"""
    C = bk.collection("top"); mb = MB("top_deck")
    z = ZG; x0, x1, y0, y1 = -15.0, 0.6, -6.5, 6.5
    mb.box(x0, y0, z - 0.5, x1, -W_IN - 0.4, z, M["deck"]); mb.box(x0, W_IN + 0.4, z - 0.5, x1, y1, z, M["deck"]); mb.box(x0, -W_IN - 0.4, z - 0.5, -0.3, W_IN + 0.4, z - 0.02, M["deck"])
    # railings round the deck (yellow), posts
    for (a, b) in (((x0, y0), (x1, y0)), ((x0, y1), (x1, y1)), ((x0, y0), (x0, y1))):
        A = V((a[0], a[1], z + 1.1)); B = V((b[0], b[1], z + 1.1)); mb.cyl(A, B, 0.04, M["p_yellow"], 6); mb.cyl(A - V((0, 0, 0.55)), B - V((0, 0, 0.55)), 0.03, M["p_yellow"], 6)
        for t in np.linspace(0, 1, 9): P = A.lerp(B, t); mb.cyl(P - V((0, 0, 1.1)), P, 0.035, M["p_yellow"], 6)
    # glass panels on the outer railing (ads)
    # the start bar across the in-run (jumpers sit on it), padded blue, on two posts
    for yy in (-W_IN - 0.2, W_IN + 0.2): mb.cyl(V((0.0, yy, z - 0.4)), V((0.0, yy, z + 0.75)), 0.06, M["galv"], 6)
    mb.cyl(V((0.0, -W_IN - 0.25, z + 0.55)), V((0.0, W_IN + 0.25, z + 0.55)), 0.07, M["p_blue"], 10)
    # the start hut behind the deck (x -15..-9), red with white trims, windows, flat roof with a snow cap
    hx0, hx1, hy0, hy1 = -15.0, -10.0, -1.6, 6.5
    mb.box(hx0, hy0, z, hx1, hy1, z + 3.2, M["p_red"])
    mb.box(hx0 - 0.2, hy0 - 0.2, z + 3.2, hx1 + 0.2, hy1 + 0.2, z + 3.45, M["p_white"]); mb.box(hx0 - 0.1, hy0 - 0.1, z + 3.45, hx1 + 0.1, hy1 + 0.1, z + 3.75, M["snowcap"])
    for yy in (0.0, 2.4, 4.6): mb.box(hx1 - 0.02, yy - 0.7, z + 1.1, hx1 + 0.03, yy + 0.7, z + 2.5, M["glass"]); mb.box(hx1 - 0.01, yy - 0.8, z + 1.0, hx1 + 0.06, yy + 0.8, z + 1.1, M["p_white"])
    mb.box(hx0 + 1.0, hy0 - 0.03, z, hx0 + 2.2, hy0 + 0.02, z + 2.3, M["p_yellow"])                     # door (on the -y face)
    # a wooden bench and a coat rack with spare suits by the hut (where the father stands)
    bx, by = -5.6, -0.9
    mb.box(bx - 1.0, by - 0.22, z + 0.42, bx + 1.0, by + 0.22, z + 0.48, M["wood"])
    for dx in (-0.9, 0.9): mb.box(bx + dx - 0.05, by - 0.2, z, bx + dx + 0.05, by + 0.2, z + 0.42, M["wood_dk"])
    rx, ry = -3.2, -0.8
    for dx in (-0.8, 0.8): mb.cyl(V((rx + dx, ry, z)), V((rx + dx, ry, z + 1.9)), 0.035, M["galv"], 6)
    mb.cyl(V((rx - 0.85, ry, z + 1.85)), V((rx + 0.85, ry, z + 1.85)), 0.03, M["galv"], 6)
    for k, (dx, col) in enumerate(((-0.55, "p_green"), (-0.15, "p_purple"), (0.25, "p_orange"), (0.6, "p_teal"))):
        mb.rbox((rx + dx, ry, z + 1.45), (0.34, 0.12, 0.75), M[col], 0.05); mb.rbox((rx + dx, ry, z + 1.84), (0.08, 0.03, 0.06), M["galv"], 0.01)
        mb.rbox((rx + dx - 0.07, ry, z + 0.82), (0.12, 0.1, 0.55), M[col], 0.04); mb.rbox((rx + dx + 0.07, ry, z + 0.82), (0.12, 0.1, 0.55), M[col], 0.04)
    # snack table at the -y side, nearer the hut: checked cloth, plates, a thermos, a cake stand
    tx, ty = -8.6, -4.6
    mb.box(tx - 0.8, ty - 0.45, z + 0.72, tx + 0.8, ty + 0.45, z + 0.78, M["cloth"])
    for dx in (-0.7, 0.7):
        for dy in (-0.35, 0.35): mb.cyl(V((tx + dx, ty + dy, z)), V((tx + dx, ty + dy, z + 0.72)), 0.03, M["wood_dk"], 5)
    # a sewing table: a sewing machine, bolts of coloured cloth, spools of thread, a pincushion, a tape measure
    T0 = z + 0.78
    mb.rbox((tx + 0.25, ty + 0.05, T0 + 0.08), (0.5, 0.24, 0.16), M["p_teal"], 0.04); mb.rbox((tx + 0.42, ty + 0.05, T0 + 0.3), (0.14, 0.2, 0.32), M["p_teal"], 0.04)
    mb.rbox((tx + 0.2, ty + 0.05, T0 + 0.44), (0.5, 0.2, 0.12), M["p_teal"], 0.04); mb.rbox((tx - 0.02, ty + 0.05, T0 + 0.3), (0.08, 0.1, 0.2), M["galv"], 0.02)
    mb.cyl(V((tx + 0.48, ty - 0.08, T0 + 0.44)), V((tx + 0.48, ty - 0.12, T0 + 0.44)), 0.07, M["p_white"], 12)
    for k, (dx, col) in enumerate(((-0.62, "p_red"), (-0.42, "p_yellow"), (-0.22, "p_purple"))):
        mb.cyl(V((tx + dx, ty - 0.32, T0 + 0.09)), V((tx + dx, ty + 0.3, T0 + 0.09)), 0.09, M[col], 14)
    for k, (dx, col) in enumerate(((0.05, "p_pink"), (0.13, "p_green"), (0.21, "p_orange"), (0.29, "p_blue"))):
        mb.cyl(V((tx + dx, ty - 0.33, T0)), V((tx + dx, ty - 0.33, T0 + 0.08)), 0.03, M[col], 10)
    mb.sphere((tx + 0.65, ty - 0.3, T0 + 0.04), 0.06, M["p_red"])
    mb.cyl(V((tx - 0.05, ty + 0.3, T0)), V((tx - 0.05, ty + 0.3, T0 + 0.04)), 0.07, M["p_yellow"], 14)
    # a dress-form (mannequin) beside the table, with a half-made suit
    mx, my = tx - 1.25, ty + 0.1
    mb.cyl(V((mx, my, z)), V((mx, my, z + 1.0)), 0.03, M["wood_dk"], 6); mb.sphere((mx, my, z + 1.3), 0.26, M["p_orange"], sc=(1.0, 0.75, 1.35)); mb.sphere((mx, my, z + 1.68), 0.08, M["wood_dk"])
    # flags on poles along the +y edge and a banner arch over the start
    for k, xx in enumerate(np.linspace(-14, -1, 6)):
        P = V((xx, y1 + 0.3, z)); mb.cyl(P, P + V((0, 0, 6.5)), 0.05, M["galv"], 6)
        G = [[P + V((0.05 + 1.4 * t, 0.12 * math.sin(t * 5 + k), 6.4 - 0.9 * j - 0.05 * t)) for j in (1, 0)] for t in np.linspace(0, 1, 5)]
        cell = (k * 5) % 16; u0, v0 = (cell % 4) * 0.25, 1 - (cell // 4 + 1) * 0.25
        mb.grid(G, M["flags_pole"], [[(u0 + 0.25 * t, v0), (u0 + 0.25 * t, v0 + 0.25)] for t in np.linspace(0, 1, 5)])
    # deck support: the tower under the top deck down to the ground (concrete core + red frames)
    g = ground(bvh, -7.0, 0.0)
    mb.box(-14.5, -6.0, g - 2, -10.5, 6.0, z - 0.5, M["concrete"])
    for xx in (-1.0, -6.0):
        for yy in (-6.0, 6.0): mb.cyl(V((xx, yy, ground(bvh, xx, yy) - 1)), V((xx, yy, z - 0.5)), 0.3, M["p_red"], 8)
    mb.done(C)
    return C

# ================================================================= the landing hill: lines, boards, nets, judges' tower, coach stand
def strip_across(name, C, mat, u, wd, dz=0.04):
    W = halfw(u) - 0.3; co = []; faces = []
    for k, la in enumerate(np.linspace(-W, W, 30)):
        for du in (-wd / 2, wd / 2): co.append((XT + u + du, la, land(u + du) + dz))
    for k in range(29): faces.append((2 * k, 2 * k + 1, 2 * k + 3, 2 * k + 2))
    return mesh_obj(name, co, np.array(faces), C, mat)
def build_hill(M, bvh):
    C = bk.collection("hill"); rs = np.random.RandomState(3)
    # distance lines every 10 m (blue), K (red, thick), HS (green, thick)
    for d in range(60, 150, 10):
        if d in (K, HS): continue
        strip_across(f"line{d}", C, M["line_blue"], dist_u(d), 0.35)
    strip_across("lineK", C, M["line_red"], dist_u(K), 0.8); strip_across("lineHS", C, M["line_green"], dist_u(HS), 0.8)
    # spruce-twig lines along both edges of the groomed hill
    for side in (-1, 1):
        co = []; faces = []; us = np.arange(0, 300, 1.0)
        for u in us:
            w = halfw(u) - 0.4
            for dl in (-0.35, 0.35): co.append((XT + u, side * (w + dl), land(u) + 0.06))
        for k in range(len(us) - 1): faces.append((2 * k, 2 * k + 2, 2 * k + 3, 2 * k + 1))
        mesh_obj(f"edge{side}", co, np.array(faces), C, M["spruce_line"])
    # boards along the edges (ads), numbered distance boards, orange / blue nets behind
    mb = MB("hill_boards")
    for side in (-1, 1):
        G = []; UV = []; Gn = []; UVn = []
        for u in np.arange(-6, 320, 2.0):
            w = halfw(u) + 0.8; g = land(u); a = V((XT + u, side * w, g - 0.2)); G.append([a, a + V((0, 0, 1.3))]); UV.append([(u / 8.0 + (0.5 if side > 0 else 0), 0.0), (u / 8.0 + (0.5 if side > 0 else 0), 1.0)])
            b = V((XT + u, side * (w + 1.6), g - 0.2)); Gn.append([b, b + V((0, 0, 3.2))]); UVn.append([(u / 10, 0), (u / 10, 3.2 / 10)])
        mb.grid(G, M["ads_wall"], UV, smooth=False, flip=(side < 0)); mb.grid(Gn, M["net_o"] if side < 0 else M["net_b"], UVn, smooth=False, flip=(side < 0))
        for u in np.arange(-6, 320, 6.0):
            w = halfw(u) + 2.4; g = land(u); mb.cyl(V((XT + u, side * w, g - 0.5)), V((XT + u, side * w, g + 3.4)), 0.05, M["galv"], 5)
    mb.done(C)
    for d in range(60, 150, 10):
        u = dist_u(d)
        for side in (-1, 1):
            mat = CI.image_mat(f"sa_num{d}", CT.number_png(str(d), "#ffffff" if d not in (K, HS) else "#ffe14a", "#14204a"), 0.4, alpha=True)
            w = halfw(u) + 1.0; g = land(u)
            CI.board_obj(f"num{d}{side}", M, mat, 1.6, 1.0, (XT + u, side * w, g + 1.5), CI.facing_yaw(0, -side), legs=0, C=C, depth=0.1)
    # judges' tower on the -y side... (+y side, so that it shows behind the flights seen from -y)
    jx = XT + 62.0; jy = halfw(62) + 26.0; g = ground(bvh, jx, jy); jt = MB("judges")
    jt.box(jx - 2.0, jy - 2.0, g - 2, jx + 2.0, jy + 2.0, land(70) + 14, M["concrete"])
    zb = land(70) + 14
    jt.box(jx - 6.0, jy - 3.5, zb, jx + 6.0, jy + 3.0, zb + 3.6, M["p_blue"])
    jt.box(jx - 6.05, jy - 3.55, zb + 1.0, jx + 6.05, jy - 3.45, zb + 3.1, M["glass"])
    jt.box(jx - 6.3, jy - 3.8, zb + 3.6, jx + 6.3, jy + 3.3, zb + 4.0, M["p_yellow"]); jt.box(jx - 6.2, jy - 3.7, zb + 4.0, jx + 6.2, jy + 3.2, zb + 4.25, M["snowcap"])
    for k in range(5): jt.box(jx - 5.5 + k * 2.4, jy - 3.56, zb + 0.2, jx - 4.3 + k * 2.4, jy - 3.5, zb + 0.9, [M["p_red"], M["p_orange"], M["p_yellow"], M["p_green"], M["p_pink"]][k])
    jt.done(C)
    # coaches' platform by the take-off (+y side), with flags
    cx = XT - 6; cy = 9.0; g = ground(bvh, cx, cy); cp = MB("coaches")
    cp.box(cx - 3, cy - 1.5, ZT - 1.2, cx + 3, cy + 1.5, ZT - 1.0, M["grating"])
    for dx in (-2.8, 2.8):
        for dy in (-1.3, 1.3): cp.cyl(V((cx + dx, cy + dy, g - 1)), V((cx + dx, cy + dy, ZT - 1.0)), 0.08, M["p_yellow"], 6)
    cp.cyl(V((cx - 3, cy - 1.5, ZT)), V((cx + 3, cy - 1.5, ZT)), 0.04, M["p_yellow"], 6)
    cp.done(C)
    return C

# ================================================================= the out-run: stands, crowd, arch, screen, flags
def build_outrun(M, bvh, rs):
    C = bk.collection("outrun")
    # side stands (both sides, facing the out-run), and the end stand across it
    for side, sec in ((-1, 0.0), (1, 5.0)):
        w = 41.0 + 4.0; p0 = (XT + 205, side * w, land(205) + 0.0); p1 = (XT + 315, side * w, land(205) + 0.0)
        frames = CI.line_frames(p0, p1, (0, side, 0))
        if side > 0: frames = CI.line_frames(p1, p0, (0, side, 0))
        CI.stand(f"stand_{'s' if side < 0 else 'n'}", frames, M, rs, (12, 8), True, 1.6, 0.9, sec=sec)
    xe = XT + 340; ze = land(330)
    CI.stand("stand_end", CI.line_frames((xe, -40, ze), (xe, 40, ze), (1, 0, 0)), M, rs, (14, 10), True, 1.8, 0.92, sec=9.0)
    CI.crowd_instances(M)
    # the finish arch over the out-run (colourful), a big screen, flagpoles
    a = MB("arch"); ax = XT + 268; g = land(268)
    a.tube([V((ax, -36 + 72 * t, g + 11 * math.sin(math.pi * t))) for t in np.linspace(0, 1, 40)], 1.2, M["p_pink"], 12)
    a.tube([V((ax, -34 + 68 * t, g + 10.4 * math.sin(math.pi * t))) for t in np.linspace(0, 1, 40)], 0.5, M["p_yellow"], 8)
    a.done(C)
    CI.screen("screen", M, (XT + 300, 52, land(300) + 0.0), CI.facing_yaw(0, -1), 14.0, 8.0, 8.0, C)
    build_control(M, bvh, C)
    CI.flagpoles("flags_out", M, [(XT + u, s * 43.5, ground(bvh, XT + u, s * 43.5)) for u in np.arange(190, 330, 12) for s in (-1, 1)], C, rs, 9.0)
    return C

def build_control(M, bvh, C):
    """the equipment control at the out-run: a blue cabin with white trims, windows, a measuring wall, a table, barriers"""
    mb = MB("control"); u0 = 236.0; cx = XT + u0 + 1.6; y0, y1 = 2.8, 5.8; g = min(ground(bvh, cx + dx, yy) for dx in (-2, 2) for yy in (y0, y1)) - 0.05
    mb.box(cx - 2.0, y0, g - 0.3, cx + 2.0, y1, g + 2.9, M["p_blue"])
    mb.box(cx - 2.15, y0 - 0.15, g + 2.9, cx + 2.15, y1 + 0.15, g + 3.1, M["p_white"]); mb.box(cx - 2.1, y0 - 0.1, g + 3.1, cx + 2.1, y1 + 0.1, g + 3.4, M["snowcap"])
    mb.box(cx - 2.03, y0 - 0.05, g + 0.0, cx + 2.03, y0 + 0.02, g + 0.25, M["p_white"])
    mb.box(cx + 0.3, y0 - 0.04, g + 1.1, cx + 1.7, y0 + 0.01, g + 2.3, M["glass"]); mb.box(cx + 0.22, y0 - 0.07, g + 1.02, cx + 1.78, y0 - 0.02, g + 1.1, M["p_white"])
    mb.box(cx - 1.7, y0 - 0.04, g + 0.0, cx - 0.8, y0 + 0.01, g + 2.2, M["p_yellow"]); mb.cyl(V((cx - 0.95, y0 - 0.08, g + 1.1)), V((cx - 0.95, y0 - 0.02, g + 1.1)), 0.04, M["galv"], 8)
    # the measuring wall beside the door: alternating coloured bands (like a height chart)
    for k in range(10): mb.box(cx - 0.65, y0 - 0.05, g + 0.25 + 0.2 * k, cx + 0.05, y0 - 0.02, g + 0.45 + 0.2 * k, M[("p_yellow", "p_white", "p_orange", "p_white", "p_pink")[k % 5]])
    # an orange lamp over the door, a step, a table with a stool
    mb.sphere((cx - 1.25, y0 - 0.15, g + 2.55), 0.12, M["p_orange"]); mb.box(cx - 1.8, y0 - 0.45, g - 0.2, cx - 0.7, y0, g + 0.12, M["concrete"])
    tx = cx + 2.9
    mb.box(tx - 0.6, y0 + 0.2, g + 0.75, tx + 0.6, y0 + 1.0, g + 0.8, M["p_white"])
    for dx in (-0.55, 0.55):
        for dy in (0.25, 0.95): mb.cyl(V((tx + dx, y0 + dy, g - 0.2)), V((tx + dx, y0 + dy, g + 0.75)), 0.03, M["galv"], 5)
    mb.cyl(V((tx - 0.2, y0 + 0.6, g + 0.8)), V((tx - 0.2, y0 + 0.6, g + 0.86)), 0.12, M["p_yellow"], 16); mb.rbox((tx + 0.25, y0 + 0.55, g + 0.83), (0.3, 0.22, 0.04), M["p_navy"], 0.01)
    # striped barriers along the out-run edge behind the spot
    for k in range(9):
        bx = XT + u0 - 9 + 2.2 * k
        if abs(bx - cx) < 2.4 or abs(bx - tx) < 0.9: continue
        gz = ground(bvh, bx, 2.4) - 0.05
        for dx in (-0.9, 0.9): mb.cyl(V((bx + dx, 2.4, gz)), V((bx + dx, 2.4, gz + 1.0)), 0.04, M["galv"], 5)
        mb.box(bx - 1.0, 2.37, gz + 0.55, bx + 1.0, 2.43, gz + 0.95, M[("p_red", "p_yellow", "p_green", "p_purple")[k % 4]])
    mb.done(C)

# ================================================================= vegetation: snowy spruces; village chalets
def spruce_proto(name, M, rs, h=16.0):
    mb = MB(name); mb.cyl((0, 0, -0.5), (0, 0, h * 0.3), 0.28, M["bark"], 6, r1=0.2)
    n = 6
    for k in range(n):
        t = k / n; z0 = h * (0.12 + 0.8 * t); r = h * 0.24 * (1 - t) + 0.4; hh = h * 0.24
        mb.cyl((0, 0, z0), (0, 0, z0 + hh), r, M["spruce"], 10, r1=0.05)
        mb.cyl((0, 0, z0 + hh * 0.35), (0, 0, z0 + hh * 0.95), r * 0.72, M["snowcap"], 10, r1=0.03, cap=False)
    return mb.mesh()
def chalet_proto(name, M, W, D, fl, rs):
    mb = MB(name); H = 2.9 * fl
    mb.box(-W / 2, -D / 2, -0.5, W / 2, D / 2, H, M["chalet"])
    mb.box(-W / 2 - 0.05, -D / 2 - 0.05, -0.5, W / 2 + 0.05, D / 2 + 0.05, 0.8, M["concrete"])
    # windows with white frames on the -y face (front) and sides; a balcony
    for f in range(fl):
        for xx in np.linspace(-W / 2 + 1.2, W / 2 - 1.2, max(2, int(W / 2.4))):
            z0 = 1.3 + f * 2.9; mb.box(xx - 0.5, -D / 2 - 0.06, z0, xx + 0.5, -D / 2 + 0.02, z0 + 1.2, M["p_white"]); mb.box(xx - 0.4, -D / 2 - 0.08, z0 + 0.1, xx + 0.4, -D / 2 + 0.0, z0 + 1.1, M["glass"])
    if fl > 1: mb.box(-W / 2 + 0.5, -D / 2 - 1.0, 3.0, W / 2 - 0.5, -D / 2, 3.15, M["wood_dk"]); mb.box(-W / 2 + 0.5, -D / 2 - 1.05, 3.15, W / 2 - 0.5, -D / 2 - 0.95, 4.0, M["wood"])
    # gable roof (ridge along x) with snow on top, eaves overhang
    r = 0.9; hr = 0.45 * D
    for sgn in (-1, 1):
        mb.face([(-W / 2 - r, sgn * (D / 2 + r), H - 0.3), (W / 2 + r, sgn * (D / 2 + r), H - 0.3), (W / 2 + r, 0, H + hr), (-W / 2 - r, 0, H + hr)][::(1 if sgn < 0 else -1)], M["snowcap"])
        mb.face([(-W / 2 - r, sgn * (D / 2 + r), H - 0.5), (W / 2 + r, sgn * (D / 2 + r), H - 0.5), (W / 2 + r, 0, H + hr - 0.2), (-W / 2 - r, 0, H + hr - 0.2)][::(-1 if sgn < 0 else 1)], M["wood_dk"])
    for sgn in (-1, 1): mb.face([(sgn * W / 2, -D / 2, H), (sgn * W / 2, D / 2, H), (sgn * W / 2, 0, H + hr - 0.25)][::(1 if sgn > 0 else -1)], M["chalet"])
    mb.cyl((W / 4, D / 4, H), (W / 4, D / 4, H + hr + 0.8), 0.35, M["p_white"], 6)
    return mb.mesh()
def vegetation(M, bvh, rs):
    VC = bk.collection("vegetation")
    protos = [spruce_proto(f"spruce{k}", M, rs, rs.uniform(13, 20)) for k in range(5)]
    pc = proto_coll("p_spruce", protos)
    greens = [(0.03, 0.12, 0.05), (0.02, 0.09, 0.04), (0.05, 0.15, 0.06), (0.03, 0.13, 0.08)]
    pos, pid, rot, scl, tint = [], [], [], [], []
    def busy(x, y):
        u = x - XT; ay = abs(y)
        if -30 < x < XT + 345 and ay < float(hw(x)) + (9 if u < 190 else 60): return True     # hill, edges, stands
        if -22 < x < 5 and ay < 12: return True                                              # tower
        if XT + 40 < x < XT + 90 and 20 < y < 50: return True                                # judges
        return False
    n = 0
    for _ in range(90000):
        x = rs.uniform(-900, 2200); y = rs.uniform(-1600, 1600)
        if busy(x, y): continue
        if x > XT + 380 and abs(y) < 420 and rs.rand() < 0.85: continue                        # the valley (village) stays open
        z = ground(bvh, x, y)
        if z > 650: continue
        f = float(CI.sstep(0.35, 0.55, nsamp(5, x, y, 700.0, 2.0)))
        near = abs(y) < 260 and x < XT + 400
        if rs.rand() > (0.25 + 0.75 * f) * (1.0 if near else 0.7): continue
        pos.append((x, y, z - 0.3)); pid.append(rs.randint(5)); rot.append((0, 0, rs.uniform(0, 6.28))); s = rs.uniform(0.75, 1.25); scl.append((s, s, s * rs.uniform(0.9, 1.15)))
        tint.append(greens[rs.randint(4)]); n += 1
    scatter("spruces", pc, pos, pid, rot, scl, {"tint": tint}, VC)
    json.dump([[round(a, 1), round(b, 1), round(c, 1), round(float(d[2]), 2)] for (a, b, c), d in zip(pos, scl) if -80 < a < 560 and abs(b) < 140], open("/home/user/traje/sets/trees.json", "w"))
    print("spruces", n)
    # the village in the valley below the out-run: painted chalets
    TC = bk.collection("village"); protos = []; spec = []
    for W in (8.0, 10.0, 13.0):
        for fl in (2, 3):
            protos.append(chalet_proto(f"chalet_{W}_{fl}", M, W, 9.0, fl, rs)); spec.append((W, fl))
    pc = proto_coll("p_chalet", protos)
    cols = ["#e3262a", "#ffcf1a", "#1f63e6", "#1fb456", "#ff7a14", "#ff4f9a", "#10b8b0", "#8a3cf0", "#f6f1e6", "#b07a48", "#b07a48"]
    pos, pid, rot, tint = [], [], [], []
    for _ in range(9000):
        x = rs.uniform(XT + 360, 1500); y = rs.uniform(-480, 480)
        if rs.rand() > 0.35 * (1 - CI.sstep(300, 480, abs(y))) + 0.05: continue
        if any((x - p[0]) ** 2 + (y - p[1]) ** 2 < 260 for p in pos[-60:]): continue
        z = ground(bvh, x, y); k = rs.randint(len(protos))
        yaw = math.atan2(-(XT + 200 - x), (0 - y)) + rs.uniform(-0.3, 0.3)
        pos.append((x, y, z - 0.2)); pid.append(k); rot.append((0, 0, yaw)); tint.append(hexc(cols[rs.randint(len(cols))])[:3])
        if len(pos) > 700: break
    scatter("chalets", pc, pos, pid, rot, None, {"tint": tint}, TC)
    print("chalets", len(pos))

# ================================================================= the skis (rigged per jumper)
def ski_mesh(name, M, col, col2):
    """one ski along +X: tail at x = -1.15, tip at +1.45 curving up; binding at the origin; colour + stripe"""
    mb = MB(name); xs = np.linspace(-1.15, 1.45, 40); w = 0.058
    G = []; Gs = []
    for x in xs:
        z = 0.02 + (0.16 * ((x - 1.2) / 0.25) ** 2 if x > 1.2 else 0.0)
        G.append([V((x, -w, z)), V((x, w, z))]); Gs.append([V((x, -w, z + 0.025)), V((x, w, z + 0.025))])
    mb.grid(G, M[col], None, smooth=True, flip=True); mb.grid(Gs, M[col], None, smooth=True)
    for i in range(len(xs) - 1):
        for yy in (-w, w):
            a, b = G[i][0 if yy < 0 else 1], G[i + 1][0 if yy < 0 else 1]; mb.face([a, b, b + V((0, 0, 0.025)), a + V((0, 0, 0.025))][::(1 if yy < 0 else -1)], M[col2])
    mb.box(-0.35, -0.03, 0.046, 0.9, 0.03, 0.05, M[col2])                                       # stripe
    mb.rbox((0.0, 0.0, 0.1), (0.32, 0.12, 0.1), M["black"], 0.03)                              # binding
    return mb
def build_skis(M):
    C = bk.collection("skis")
    for who, col, col2 in (("E", "p_orange", "p_navy"), ("T", "p_green", "p_yellow")):
        root = bpy.data.objects.new(f"ski{who}", None); C.objects.link(root); root.location = (0, 0, ZG)
        for side in ("L", "R"):
            ob = ski_mesh(f"ski{who}{side}", M, col, col2).done(C); ob.parent = root
    return C

# ================================================================= build
def build(quick=False):
    sc = bk.reset(); bk.setup_render(sc, samples=6)
    protos = bpy.data.collections.new("protos")
    rs = np.random.RandomState(11); random.seed(11)
    M = mats(); M["ads_wall"] = ads_mat("sa_ads"); CI.light(sc); print("mats", round(time.time() - T0, 1))
    sun = bpy.data.objects.get("sun")
    if sun: sun.data.energy = 4.2; sun.data.color = (1.0, 0.90, 0.76)
    LC = bk.collection("land")
    ter, bvh = terrain(LC, M["snow"]); print("terrain", round(time.time() - T0, 1))
    gx = np.arange(-60, 522, 2.0); gy = np.arange(-110, 112, 2.0); GX, GY = np.meshgrid(gx, gy, indexing="xy")
    json.dump({"x0": -60, "y0": -110, "d": 2.0, "nx": len(gx), "ny": len(gy), "z": [round(float(v), 2) for v in height(GX, GY).ravel()]}, open("/home/user/traje/sets/ground.json", "w"))
    build_inrun(M, bvh); build_top(M, bvh); print("inrun", round(time.time() - T0, 1))
    build_hill(M, bvh); print("hill", round(time.time() - T0, 1))
    build_outrun(M, bvh, rs); print("outrun", round(time.time() - T0, 1))
    if not quick: vegetation(M, bvh, rs); print("veg", round(time.time() - T0, 1))
    build_skis(M)
    sc.frame_set(1)
    out = "/home/user/traje/sets/salto.blend"
    bpy.context.preferences.filepaths.save_version = 0
    bpy.ops.wm.save_as_mainfile(filepath=out, compress=True)
    print("SAVED", out, round(time.time() - T0, 1), "s")

if __name__ == "__main__":
    build(quick="--quick" in sys.argv)
