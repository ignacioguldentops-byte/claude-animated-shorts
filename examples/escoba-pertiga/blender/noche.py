# The Olympic pole vault final at night: a floodlit athletics stadium in two zones far apart (one .blend; cameras mostly look +y):
#   V "pertiga" (0, 100, 0): runway along y (white lines x +-0.61) ending at the planting box (0, 99.2); free floor x +-3.5, y 86..99;
#                            standards beside the mat at x +-2.85 with arms to +-2.25 at y 100 (bar = a card at z 4.90); landing pit
#                            x +-3, y 100..105.5, top z 0.85, front wings |x| 0.5..3 over y 99..100. Officials' table at (4.3, 97.4)
#                            top z 0.76 (judge stands at (4.3, 96.7)); athletes' bench at x -4.2..-6.2, y 93..95; photographers' row
#                            at x 6..8, y 101..104; pole rack x 3.6..4.2 around y 91..94. Stands behind (+y) and along +x.
#   P "podio" (0, 200, 0):   victory podium: top step x +-1.5, y 200..201, top z 0.6; second x -2.7..-1.5 (z 0.4); third 1.5..2.7
#                            (z 0.25); free floor x +-4, y 193..199.9; LED backdrop wall at y 202.6, 3.4 m tall; flowers; flags.
# Night: deep blue sky with city glow and stars, four floodlight towers (real spot lights + glowing lamp banks), LED ribbon boards,
# a giant screen. Z-up metres, ground z = 0. Textures in tex/noche. No text, no logos, no national flags.
# Run: /home/user/bvenv/bin/python noche.py  ->  sets/noche.blend
import bpy, math, random, os, sys
import numpy as np
from mathutils import Vector
sys.path.insert(0, "/home/user/escoba")
import bk
import estadio as E
from estadio import MB, texmat, flagpole, pennants, fans, sstep
bk.TEX = "/home/user/escoba/tex/noche"; os.makedirs(bk.TEX, exist_ok=True)

SEATC = ["#e8262a", "#ff8a12", "#ffd21a", "#22b04a", "#16a6e8", "#2850e0", "#c02fd0", "#ff4f9a"]
def T(n): return f"{bk.TEX}/{n}.png"
def have(*n): return all(os.path.exists(T(k)) for k in n)
def fb(N, oct=5, seed=0, base=4): return bk.fbm(N, N, oct, seed=seed, base=base)

# ================================================================= textures
def sky_png():
    """night: deep navy overhead, violet then a warm city glow at the horizon, stars, a few faint lit clouds"""
    if have("n_sky"): return T("n_sky")
    W, H = 4096, 2048; v = (np.arange(H)[::-1] + 0.5) / H
    stops = [(0.0, (0.62, 0.36, 0.30)), (0.05, (0.42, 0.22, 0.38)), (0.14, (0.16, 0.12, 0.34)), (0.35, (0.05, 0.06, 0.20)), (1.0, (0.012, 0.02, 0.07))]
    grad = np.stack([np.interp(v, [s[0] for s in stops], [s[1][k] for s in stops]) for k in range(3)], -1)
    img = np.repeat(grad[:, None, :], W, 1)
    n1 = bk.fbm(H, W, 5, seed=5, base=8); n2 = bk.fbm(H, W, 4, seed=6, base=60)
    cl = np.clip((n1 - 0.55) * 4, 0, 1) * np.clip((v[:, None] - 0.06) * 6, 0, 1) * np.clip((0.45 - v[:, None]) * 4, 0, 1)
    img = img * (1 - 0.6 * cl[..., None]) + cl[..., None] * np.array([0.30, 0.18, 0.26]) * (0.7 + 0.6 * n2[..., None])
    rs = np.random.RandomState(4); n = 2600
    ys = (rs.rand(n) ** 0.7 * 0.85 * H).astype(int); xs = rs.randint(0, W, n); b = rs.rand(n) ** 3
    for y, x, bb in zip(ys, xs, b):
        if v[y] < 0.2: continue
        img[y, x] = np.maximum(img[y, x], 0.35 + 0.65 * bb)
        if bb > 0.7: img[max(0, y - 1):y + 2, max(0, x - 1):x + 2] = np.maximum(img[max(0, y - 1):y + 2, max(0, x - 1):x + 2], 0.35 * bb)
    return bk.save_png(np.clip(img, 0, 1), "n_sky")

def tartan_png():
    """rubber track: red with three tones of granules, worn lighter lanes, spike scuffs, dust (colour + height), 2 m tile"""
    if have("n_tartan", "n_tartan_h"): return T("n_tartan"), T("n_tartan_h")
    N = 2048; rs = np.random.RandomState(3)
    g = rs.rand(N, N); wear = E.tnoise(N, 1.7, seed=7); dust = E.tnoise(N, 2.2, seed=8); fine = fb(N, 3, 9, 200)
    base = np.array([0.66, 0.13, 0.07]); dark = np.array([0.36, 0.06, 0.04]); lite = np.array([0.86, 0.30, 0.17]); blk = np.array([0.10, 0.06, 0.05])
    c = base[None, None] * (0.82 + 0.36 * wear[..., None]) * (0.94 + 0.12 * fine[..., None])
    c = np.where((g > 0.84)[..., None], dark, c); c = np.where((g < 0.08)[..., None], lite, c); c = np.where((g > 0.985)[..., None], blk, c)
    sp = np.zeros((N, N))                                                                  # clusters of spike marks
    for _ in range(140):
        cx, cy = rs.randint(0, N, 2); k = rs.randint(4, 12)
        for _ in range(k):
            x = (cx + rs.randint(-30, 30)) % N; y = (cy + rs.randint(-45, 45)) % N; sp[y:y + 3, x:x + 3] = 1
    c = c * (1 - 0.45 * sp[..., None])
    c = c * (1 - 0.12 * np.clip((dust - 0.5) * 3, 0, 1))[..., None] + np.array([0.18, 0.12, 0.10]) * 0.25 * np.clip((dust - 0.6) * 3, 0, 1)[..., None]
    h = 0.5 + 0.35 * (g - 0.5) - 0.3 * sp + 0.12 * (wear - 0.5)
    return bk.save_png(np.clip(c, 0, 1), "n_tartan"), bk.save_png(np.repeat(np.clip(h, 0, 1)[..., None], 3, -1), "n_tartan_h")

def mattop_png():
    """the landing pit's top cover: deep blue vinyl with a quilted waffle grid, chalk smudges, scuffs; 1.5 m tile"""
    if have("n_mattop", "n_mattop_h"): return T("n_mattop"), T("n_mattop_h")
    N = 1024; y, x = np.mgrid[0:N, 0:N]; c = 64; u = (x % c) / c - 0.5; v = (y % c) / c - 0.5
    r = np.maximum(np.abs(u), np.abs(v)); puff = np.clip(1 - (r / 0.5) ** 3, 0, 1)
    f = fb(N, 5, 11, 3); g = fb(N, 3, 12, 60); chalk = np.clip((E.tnoise(N, 2.0, seed=13) - 0.62) * 5, 0, 1)
    col = np.array([0.04, 0.13, 0.52]) * (0.55 + 0.5 * puff[..., None]) * (0.85 + 0.3 * f[..., None]) * (0.95 + 0.1 * g[..., None])
    col = col * (1 - 0.6 * chalk[..., None]) + 0.6 * chalk[..., None] * np.array([0.75, 0.76, 0.80])
    return bk.save_png(np.clip(col, 0, 1), "n_mattop"), bk.save_png(np.repeat(np.clip(0.3 + 0.6 * puff + 0.05 * g, 0, 1)[..., None], 3, -1), "n_mattop_h")

def matside_png():
    """the pit's sides: blue vinyl panels with one bold orange-gold swoosh each, white piping and stitching, grime at the bottom"""
    if have("n_matside2"): return T("n_matside2")
    W, H = 2048, 512; y, x = np.mgrid[0:H, 0:W]; xx = (x / W * 4) % 1; yy = 1 - y / H
    col = np.ones((H, W, 3)) * np.array([0.04, 0.14, 0.58])
    sw = np.abs(yy - (0.32 + 0.38 * xx + 0.06 * np.sin(xx * 6))) 
    col = np.where((sw < 0.09)[..., None], np.array([1.0, 0.42, 0.03]), col); col = np.where(((sw >= 0.09) & (sw < 0.13))[..., None], np.array([1.0, 0.80, 0.08]), col)
    for yl in (0.1, 0.9):
        pip = np.abs(yy - yl) < 0.025; col = np.where(pip[..., None], np.array([0.95, 0.95, 0.92]), col)
        st = (np.abs(yy - (yl + (0.05 if yl < 0.5 else -0.05))) < 0.006) & ((x // 9) % 2 == 0); col = np.where(st[..., None], np.array([0.85, 0.86, 0.9]), col)
    seam = (x % (W // 4)) < 5; col = np.where(seam[..., None], col * 0.5, col)
    f = fb(H, 5, 21, 3); f = np.tile(f, (1, W // H))[:, :W]; g = fb(H, 3, 22, 50); g = np.tile(g, (1, W // H))[:, :W]
    col = col * (0.8 + 0.32 * f[..., None]) * (0.95 + 0.1 * g[..., None]) * (1 - 0.4 * np.clip((0.2 - yy) / 0.2, 0, 1))[..., None]
    return bk.save_png(np.clip(col, 0, 1), "n_matside2")

def concrete_png():
    if have("n_conc"): return T("n_conc")
    N = 1024; f = fb(N, 6, 31, 3); g = fb(N, 3, 32, 90); st = np.clip((E.tnoise(N, 1.8, seed=33) - 0.6) * 3, 0, 1)
    col = np.array([0.60, 0.58, 0.55]) * (0.8 + 0.3 * f[..., None]) * (0.95 + 0.1 * g[..., None]) * (1 - 0.3 * st[..., None])
    return bk.save_png(np.clip(col, 0, 1), "n_conc")

def led_png(k):
    """LED ribbon board graphics (no text): bold colour fields with chevrons, waves, dots and stars"""
    n = f"n_led{k}"
    if have(n): return T(n)
    W, H = 1024, 128; y, x = np.mgrid[0:H, 0:W]; xx = x / W; yy = y / H
    pal = [((1.0, 0.10, 0.55), (1.0, 0.55, 0.05)), ((0.05, 0.75, 1.0), (0.25, 0.20, 1.0)), ((1.0, 0.85, 0.05), (1.0, 0.30, 0.10)), ((0.10, 0.90, 0.45), (0.05, 0.50, 1.0)),
           ((0.75, 0.15, 1.0), (1.0, 0.15, 0.40)), ((1.0, 0.45, 0.05), (1.0, 0.95, 0.30))][k % 6]
    a, b = np.array(pal[0]), np.array(pal[1]); t = xx[..., None]; col = a * (1 - t) + b * t
    if k % 3 == 0: m = ((xx * 16 + np.abs(yy - 0.5) * 2) % 1) < 0.22
    elif k % 3 == 1: m = np.abs(yy - 0.5 - 0.25 * np.sin(xx * 25)) < 0.09
    else: m = (np.hypot((xx * 24) % 1 - 0.5, yy - 0.5) < 0.28)
    col = np.where(m[..., None], np.array([1.0, 1.0, 0.98]), col)
    pix = ((x % 4) < 1) | ((y % 4) < 1); col = col * np.where(pix[..., None], 0.7, 1.0)
    return bk.save_png(np.clip(col, 0, 1), n)

def screen_png():
    """the giant screen: a colourful abstract graphic of a vaulter's arc over a bar, stars, bands (no text)"""
    if have("n_screen"): return T("n_screen")
    W, H = 1600, 900; y, x = np.mgrid[0:H, 0:W]; xx = x / W; yy = 1 - y / H
    col = np.array([0.05, 0.08, 0.35]) * (1 - yy[..., None]) + np.array([0.45, 0.06, 0.55]) * yy[..., None]
    for i, (cc, r) in enumerate(((np.array([1.0, 0.85, 0.1]), 0.62), (np.array([1.0, 0.4, 0.1]), 0.55), (np.array([1.0, 0.15, 0.5]), 0.48))):
        d = np.abs(np.hypot((xx - 0.5) * 1.6, yy - 0.05) - r); col = np.where((d < 0.018)[..., None], cc, col)
    col = np.where(((np.abs(yy - 0.62) < 0.012) & (np.abs(xx - 0.5) < 0.3))[..., None], np.array([1.0, 1.0, 1.0]), col)
    rs = np.random.RandomState(8)
    for _ in range(60):
        cx, cy, rr = rs.rand(), rs.rand(), rs.uniform(0.003, 0.01); col = np.where((np.hypot((xx - cx) * 1.78, yy - cy) < rr)[..., None], np.array([1.0, 0.95, 0.7]), col)
    pix = ((x % 3) < 1) | ((y % 3) < 1); col = col * np.where(pix[..., None], 0.75, 1.0)
    return bk.save_png(np.clip(col, 0, 1), "n_screen")

def backdrop_png():
    """the podium's LED wall: diagonal waves of magenta, orange, gold, teal and blue with a starburst (no text)"""
    if have("n_back"): return T("n_back")
    W, H = 2048, 560; x, y = np.meshgrid(np.arange(W) / W * 4, np.arange(H)[::-1] / H)
    cols = np.array([[0.95, 0.10, 0.50], [1.0, 0.45, 0.06], [1.0, 0.80, 0.10], [0.05, 0.75, 0.65], [0.10, 0.36, 0.95], [0.55, 0.18, 0.90]])
    t = (x * 1.3 + y * 1.6 + 0.18 * np.sin(x * 5.0)) % 1.0 * len(cols); i = t.astype(int) % len(cols); f = t - np.floor(t)
    img = cols[i]; img = np.where((f < 0.05)[..., None], 1.0, img)
    ang = np.arctan2(y - 0.5, (x - 2) / 4 * 2); rays = (np.sin(ang * 14) > 0.6) & (np.hypot((x - 2) / 2, y - 0.5) < 0.45)
    img = np.where(rays[..., None], img * 0.6 + 0.4, img)
    pix = ((np.arange(W)[None, :] % 4) < 1) | ((np.arange(H)[:, None] % 4) < 1); img = img * np.where(pix[..., None], 0.78, 1.0)
    return bk.save_png(np.clip(img, 0, 1), "n_back")

def stripes_png(name, cols, n=8, horiz=False, N=256):
    if have(name): return T(name)
    a = np.zeros((N, N, 3)); w = N // n
    for k in range(n):
        if horiz: a[k * w:(k + 1) * w, :] = cols[k % len(cols)]
        else: a[:, k * w:(k + 1) * w] = cols[k % len(cols)]
    f = fb(N, 4, 7, 32)[..., None]
    return bk.save_png(np.clip(a * (0.88 + 0.24 * f), 0, 1), name)

def scale_png():
    """a measuring scale for the standards: white with black ticks every 5 cm, bigger every 50 cm (no numbers)"""
    if have("n_scale"): return T("n_scale")
    W, H = 64, 2048; img = np.ones((H, W, 3)) * 0.93; y = np.arange(H)[::-1]
    for i in range(H):
        cm = y[i] / H * 600
        if cm % 5 < 0.9: img[i, : (60 if cm % 50 < 0.9 else (36 if cm % 10 < 0.9 else 20))] = 0.06
    return bk.save_png(img, "n_scale")

# ================================================================= materials
def mats():
    M = {}
    pc, ph = tartan_png(); M["tartan"] = texmat("n_tartanm", pc, ph, tile=2.0, rough=0.82, bstr=0.6, bdist=0.004, vary=0.06, vscale=0.12)
    mc, mh = mattop_png(); M["mattop"] = texmat("n_mattopm", mc, mh, tile=1.5, rough=0.5, bstr=0.8, bdist=0.03, vary=0.05, vscale=0.4, spec=0.45)
    M["matside"] = texmat("n_matsidem", matside_png(), rough=0.45, spec=0.5)
    M["grass"] = E.ground_mat("n_grass")
    M["line"] = bk.pbr("n_line", "#f4f3ec", rough=0.65, noise=0.12, nscale=40, bump=0.25, bscale=500)
    M["conc"] = texmat("n_concm", concrete_png(), tile=3.0, rough=0.85, vary=0.08)
    M["yel"] = bk.pbr("n_yel", "#ffc814", rough=0.3, noise=0.1, coat=0.5, bump=0.05, bscale=200); M["red"] = bk.pbr("n_red", "#e2221f", rough=0.3, noise=0.1, coat=0.5)
    M["blue"] = bk.pbr("n_blue", "#1448e0", rough=0.35, noise=0.1, coat=0.4); M["green"] = bk.pbr("n_green", "#16a84a", rough=0.4, noise=0.1, coat=0.3)
    M["orange"] = bk.pbr("n_orange", "#ff7a10", rough=0.4, noise=0.1, coat=0.3); M["magenta"] = bk.pbr("n_magenta", "#e0208a", rough=0.4, noise=0.1, coat=0.3)
    M["cyan"] = bk.pbr("n_cyan", "#14b8e8", rough=0.4, noise=0.1, coat=0.3); M["purple"] = bk.pbr("n_purple", "#7a2fd0", rough=0.4, noise=0.1, coat=0.3)
    M["white"] = bk.pbr("n_white", "#f2f1ea", rough=0.45, noise=0.08, bump=0.05, bscale=80)
    M["steel"] = bk.pbr("n_steel", "#c9cfd8", rough=0.28, metal=1.0, noise=0.15, nscale=30, bump=0.05, bscale=400)
    M["alu"] = bk.pbr("n_alu", "#dfe3ea", rough=0.2, metal=1.0, noise=0.08, nscale=60, bump=0.08, bscale=900)
    M["dark"] = bk.pbr("n_dark", "#22242c", rough=0.5, noise=0.15, bump=0.1, bscale=300); M["black"] = bk.pbr("n_black", "#0c0c10", rough=0.35, noise=0.05)
    M["rubber"] = bk.pbr("n_rubber", "#1a1a1e", rough=0.85, noise=0.1, bump=0.2, bscale=300)
    M["gold"] = bk.pbr("n_gold", "#f2b52a", rough=0.22, metal=1.0, noise=0.1); M["silver"] = bk.pbr("n_silver", "#d8dde4", rough=0.2, metal=1.0, noise=0.08)
    M["bronze"] = bk.pbr("n_bronze", "#c7783a", rough=0.25, metal=1.0, noise=0.1)
    M["glass"] = bk.pbr("n_glass", "#0e1622", rough=0.05, coat=1.0, spec=0.9); M["lens"] = bk.pbr("n_lens", "#f1f0ea", rough=0.3, noise=0.05, coat=0.4)
    M["seats"] = [bk.pbr(f"n_seat{i}", c, rough=0.35, noise=0.08, coat=0.3) for i, c in enumerate(SEATC)]
    M["led"] = [texmat(f"n_ledm{k}", led_png(k), rough=0.4, emis=2.2) for k in range(6)]
    M["screen"] = texmat("n_screenm", screen_png(), rough=0.3, emis=2.0)
    M["back"] = texmat("n_backm", backdrop_png(), rough=0.35, emis=1.4)
    M["scale"] = texmat("n_scalem", scale_png(), rough=0.4)
    M["flood"] = bk.emit("n_floodglow", "#fff6e6", 40.0); M["floodw"] = bk.emit("n_floodglow2", "#eaf2ff", 30.0)
    M["cloth"] = [bk.pbr(f"n_cloth{i}", c, rough=0.8, noise=0.08, bump=0.15, bscale=200) for i, c in enumerate(["#e8262a", "#ffcf14", "#1d63f0", "#16b050", "#ff7a10", "#c02fd0", "#14b8e8", "#ff4f9a"])]
    M["string"] = bk.pbr("n_string", "#f1e6c8", rough=0.8, noise=0.0, bump=0.0)
    M["skirt"] = texmat("n_skirtm", stripes_png("n_skirt", [(0.06, 0.30, 0.85), (0.06, 0.30, 0.85), (1.0, 0.55, 0.05)], 6), tile=0.6, rough=0.85)
    M["towels"] = [texmat(f"n_towelm{i}", stripes_png(f"n_towel{i}", cs, 8, horiz=True), tile=0.5, rough=0.95) for i, cs in enumerate((
        [(0.95, 0.95, 0.92), (0.9, 0.15, 0.2)], [(1.0, 0.8, 0.1), (0.1, 0.4, 0.9)], [(0.1, 0.7, 0.5), (0.95, 0.95, 0.92)]))]
    M["bag"] = [bk.pbr(f"n_bag{i}", c, rough=0.55, noise=0.15, nscale=8, bump=0.2, bscale=150, coat=0.2) for i, c in enumerate(["#e0208a", "#14b8e8", "#ffcf14", "#16a84a", "#ff7a10"])]
    M["screenon"] = bk.emit("n_laptopglow", "#9fd8ff", 2.5)
    M["leaf"] = bk.pbr("n_leaf", "#2a9a3a", rough=0.55, noise=0.3, nscale=8, bump=0.5, bscale=30, base2="#4cc040")
    M["flower"] = [bk.pbr(f"n_flower{i}", c, rough=0.5, noise=0.15) for i, c in enumerate(["#ff2f6a", "#ffd21a", "#ff7a10", "#ffffff", "#c02fd0"])]
    M["paper"] = bk.pbr("n_paper", "#f7f4ea", rough=0.8, noise=0.05); M["clip"] = bk.pbr("n_clipb", "#7a4b2a", rough=0.6, noise=0.2)
    M["water"] = bk.pbr("n_bottle", "#7cc8f2", rough=0.08, coat=0.9, spec=0.8); M["cap"] = bk.pbr("n_cap", "#1448e0", rough=0.4)
    M["carpet"] = bk.pbr("n_carpet", "#1640c4", rough=0.9, noise=0.1, nscale=3, bump=0.3, bscale=500)
    return M

# ================================================================= helpers
def light(C, name, kind, loc, energy, color=(1, 1, 1), size=0.5, look=None, spot=None):
    ld = bpy.data.lights.new(name, kind); ld.energy = energy; ld.color = color
    if kind in ("AREA",): ld.size = size
    else: ld.shadow_soft_size = size
    if spot: ld.spot_size = math.radians(spot[0]); ld.spot_blend = spot[1]
    ob = bpy.data.objects.new(name, ld); C.objects.link(ob); ob.location = loc
    if look: ob.rotation_mode = "QUATERNION"; ob.rotation_quaternion = (Vector(look) - Vector(loc)).to_track_quat("-Z", "Y")
    return ob

def stand(s, M, crowd, cmesh, cmats, rs, x0, x1, ys, axis="y", NR=20, RD=0.85, RH=0.5, Z0=1.4, aisle=14.3):
    """a straight stand rising away from the field: along y (front edge y = ys, rows go +y) or along x (front x = ys, rows go +x)"""
    def B(a0, b0, z0, a1, b1, z1, m):
        if axis == "y": s.box(a0, b0, z0, a1, b1, z1, m)
        else: s.box(b0, a0, z0, b1, a1, z1, m)
    xs = np.arange(x0 + 0.3, x1 - 0.3, 0.55)
    for k in range(NR):
        y0 = ys + k * RD; z = Z0 + k * RH
        B(x0, y0, z - RH - 0.5, x1, y0 + RD, z, M["conc"]); B(x0, y0 - 0.005, z - 0.05, x1, y0 + 0.04, z, M["white"])
        keep = []
        for x in xs:
            if abs((x + aisle / 2) % aisle - aisle / 2) < 0.5: continue
            mi = int(abs(math.sin(x * 0.21 + k * 0.37) * 3.1 + math.sin(x * 0.05 - k * 0.11) * 4.4 + k * 0.5)) % len(SEATC)
            m = M["seats"][mi]; yy = y0 + 0.25
            B(x - 0.23, yy, z, x + 0.23, yy + 0.4, z + 0.42, m); B(x - 0.23, yy + 0.36, z + 0.42, x + 0.23, yy + 0.44, z + 0.85, m); keep.append(x)
        if k >= 1:
            if axis == "y": fans(crowd, cmesh, cmats, keep, y0 + 0.3, z, 0.95, 0.9, rs)
            else:
                for x in keep:
                    if rs.random() > 0.9: continue
                    ob = bpy.data.objects.new("fan", cmesh); crowd.objects.link(ob); ob.location = (y0 + 0.3, x + rs.uniform(-0.05, 0.05), z)
                    ob.rotation_euler = (0, 0, math.pi / 2 + rs.uniform(-0.15, 0.15)); k_ = 0.95 * rs.uniform(0.94, 1.05); ob.scale = (k_, k_, k_)
                    ob.material_slots[0].link = "OBJECT"; ob.material_slots[0].material = rs.choice(cmats)
        # aisle stairs (yellow nosings)
        for x in np.arange(x0, x1, aisle):
            xa = x + aisle / 2 - 0.4
            if xa + 0.8 < x1: B(xa, y0, z - 0.02, xa + 0.8, y0 + 0.06, z + 0.01, M["yel"])
    return ys + NR * RD, Z0 + NR * RH

def flood_tower(s, M, L, x, y, h, look, e=60000):
    """a lattice-ish tower with a head of lamps (glowing) and a real spot light aimed at the field"""
    s.cyl((x, y, 0), (x, y, h - 1.5), 0.45, M["conc"], 10, r1=0.3)
    d = (Vector(look) - Vector((x, y, h))); d.z = 0; d.normalize(); side = Vector((-d.y, d.x, 0))
    c = Vector((x, y, h))
    for i in range(4):
        for j in range(6):
            p = c + side * (j - 2.5) * 0.75 + Vector((0, 0, (i - 1.5) * 0.75))
            s.box(p.x - 0.32, p.y - 0.32, p.z - 0.32, p.x + 0.32, p.y + 0.32, p.z + 0.32, M["dark"])
            q = p + d * 0.33; s.box(q.x - 0.27, q.y - 0.27, q.z - 0.27, q.x + 0.27, q.y + 0.27, q.z + 0.27, M["flood"])
    light(L, f"tower{x:.0f}_{y:.0f}", "SPOT", tuple(c + d * 1.5), e, (1.0, 0.96, 0.9), 2.5, look=look, spot=(60, 0.6))

# ================================================================= the field around a zone
def surroundings(M, C, L, crowd, cmesh, cmats, Y0, rs, apron=(-16.0, 7.0), side=True, XW=34.0):
    s = MB(f"surr{int(Y0)}")
    s.box(-XW, Y0 + apron[0], -0.02, XW, Y0 + apron[1], 0.0, M["tartan"])                                  # apron
    g = bk.plane(f"grass{int(Y0)}", 2 * XW, 2.4, (0, Y0 + apron[1] + 1.2, -0.005), mat=M["grass"]); bk.move(g, C)
    s.box(-XW, Y0 + apron[1] + 2.4, -0.02, XW, Y0 + apron[1] + 2.55, 0.06, M["white"])                     # kerb
    yl0 = Y0 + apron[1] + 2.55; NL = 4; LW = 1.22
    s.box(-XW, yl0, -0.02, XW, yl0 + NL * LW + 0.6, 0.0, M["tartan"])
    for k in range(NL + 1): s.box(-XW, yl0 + k * LW, 0.0, XW, yl0 + k * LW + 0.05, 0.003, M["line"])
    yb = yl0 + NL * LW + 0.6                                                                                  # LED ribbon boards
    for i, x in enumerate(np.arange(-XW, XW, 6.0)):
        s.box(x, yb, 0, x + 5.98, yb + 0.15, 0.1, M["dark"]); s.box(x + 0.02, yb - 0.01, 0.1, x + 5.96, yb + 0.12, 1.0, M["led"][(i + int(Y0) // 50) % 6])
    s.box(-XW, yb + 0.15, 0, XW, yb + 0.95, 1.3, M["conc"]); s.box(-XW, yb + 0.1, 1.25, XW, yb + 0.95, 1.38, M["white"])
    ys = yb + 0.95
    ytop, ztop = stand(s, M, crowd, cmesh, cmats, rs, -XW, XW, ys)
    s.box(-XW, ytop, ztop - 3, XW, ytop + 0.5, ztop + 3.0, M["conc"])
    # giant screen on the top of the stand, on a frame
    sx0, sx1, sz0 = -6.0, 6.0, ztop + 3.4
    s.box(sx0 - 0.3, ytop - 0.1, sz0 - 0.3, sx1 + 0.3, ytop + 0.4, sz0 + 6.9, M["black"])
    s.face([(sx0, ytop - 0.12, sz0), (sx1, ytop - 0.12, sz0), (sx1, ytop - 0.12, sz0 + 6.6), (sx0, ytop - 0.12, sz0 + 6.6)], M["screen"], uvs=[(0, 0), (1, 0), (1, 1), (0, 1)])
    for x in (-4, 4): s.cyl((x, ytop + 0.3, ztop), (x, ytop + 0.3, sz0), 0.2, M["steel"], 8)
    for i, x in enumerate(np.arange(-XW + 2, XW - 1, 4.6)):                                                 # flags on top
        if sx0 - 1 < x < sx1 + 1: continue
        flagpole(s, x, ytop + 0.2, ztop + 3.0, ztop + 7.0, M["white"], M["cloth"][i % 8], 1.6, 0.9, tri=(i % 2 == 0), r=0.05, m_ball=M["yel"], rs=rs)
    for i in range(1, 7):
        for sgn in (-1, 1): pennants(s, (sgn * (i - 1) * 5.5, ys + 0.2, 8.4), (sgn * i * 5.5, ys + 0.2, 8.4), 0.5, 12, M["cloth"], M["string"], w=0.35, h=0.45, rs=rs)
    # the stand along +x (front at x = 11), with its boards
    if side:
        for i, y in enumerate(np.arange(Y0 - 24, Y0 + 7, 6.0)):
            s.box(10.0, y, 0, 10.15, y + 5.98, 0.1, M["dark"]); s.box(9.99, y + 0.02, 0.1, 10.12, y + 5.96, 1.0, M["led"][(i + 3) % 6])
        s.box(10.15, Y0 - 24, 0, 10.95, Y0 + 7.0, 1.3, M["conc"])
        xt, zt = stand(s, M, crowd, cmesh, cmats, rs, Y0 - 24, Y0 + 7.0, 10.95, axis="x", NR=16)
        s.box(xt, Y0 - 24, zt - 3, xt + 0.5, Y0 + 7, zt + 3, M["conc"])
        for i, y in enumerate(np.arange(Y0 - 22, Y0 + 6, 4.6)): flagpole(s, xt + 0.2, y, zt + 3.0, zt + 6.5, M["white"], M["cloth"][(i + 3) % 8], 1.4, 0.8, tri=(i % 2 == 1), r=0.05, m_ball=M["yel"], rs=rs)
    # roof ring with a band of lamps under its front edge
    zr = ztop + 11.0
    s.box(-XW, ys + 6, zr, XW, ytop + 0.5, zr + 0.5, M["white"]); s.box(-XW, ys + 5.9, zr - 0.3, XW, ys + 6.4, zr, M["dark"])
    for x in np.arange(-XW + 1, XW, 2.6): s.box(x - 0.7, ys + 5.85, zr - 0.5, x + 0.7, ys + 6.2, zr - 0.3, M["floodw"])
    s.done(C)
    # floodlight towers in the four corners, aimed at the zone
    t = MB(f"towers{int(Y0)}")
    for (tx, ty, h) in ((-30, Y0 - 28, 38), (30, Y0 - 28, 38), (-28, Y0 + 30, 44), (28, Y0 + 30, 44)): flood_tower(t, M, L, tx, ty, h, (0, Y0 - 3, 0), 90000)
    t.done(C)
    for o in bpy.data.objects:
        if o.name.startswith(f"towers{int(Y0)}"): o.visible_shadow = False
    return ys

# ================================================================= zone V: the pole vault
def zone_v(M, L, crowd, cmesh, cmats):
    C = bk.collection("pertiga"); rs = random.Random(41); Y0 = 100.0
    surroundings(M, C, L, crowd, cmesh, cmats, Y0, rs, apron=(-60.0, 7.0))
    s = MB("pertiga")
    for sx in (-1, 1): s.box(sx * 0.61 - 0.025, 45.0, 0.0, sx * 0.61 + 0.025, Y0 - 0.8, 0.003, M["line"])  # runway lines
    for k in range(1, 26): s.box(0.61, Y0 - 0.8 - k * 1.0, 0, 0.76, Y0 - 0.8 - k * 1.0 + 0.04, 0.003, M["line"])  # metre ticks
    for (y, m) in ((84.5, "yel"), (88.0, "cyan"), (91.3, "magenta"), (86.2, "orange")):                       # athletes' check marks
        s.box(-0.7, y - 0.04, 0, -0.5, y + 0.04, 0.003, M[m]); s.box(0.5, y + 0.3 - 0.04, 0, 0.7, y + 0.3 + 0.04, 0.003, M[m])
    # the planting box: sunken steel trough with a dark inside, a rubber collar pad behind it
    s.face([(-0.3, Y0 - 1.8, 0.002), (0.3, Y0 - 1.8, 0.002), (0.08, Y0 - 0.8, 0.002), (-0.08, Y0 - 0.8, 0.002)], M["black"])
    for (a, b) in (((-0.3, -1.8), (-0.08, -0.8)), ((0.3, -1.8), (0.08, -0.8))): s.cyl((a[0], Y0 + a[1], 0.006), (b[0], Y0 + b[1], 0.006), 0.016, M["steel"], 8)
    s.box(-0.34, Y0 - 1.86, 0, 0.34, Y0 - 1.8, 0.01, M["steel"])
    # the landing pit: base blocks with printed sides, quilted top cover with piping, wings round the box, handles
    def pad(x0, y0, x1, y1, h=0.72, top=0.85):
        s.box(x0, y0, 0.0, x1, y1, h, M["matside"]); s.box(x0 + 0.03, y0 + 0.03, h, x1 - 0.03, y1 - 0.03, top, M["mattop"])
        for (a, b) in (((x0, y0), (x1, y0)), ((x1, y0), (x1, y1)), ((x1, y1), (x0, y1)), ((x0, y1), (x0, y0))):
            s.cyl((a[0], a[1], h), (b[0], b[1], h), 0.025, M["white"], 6)                                     # piping round the cover
            s.cyl((a[0], a[1], 0.04), (b[0], b[1], 0.04), 0.03, M["rubber"], 6)
    pad(-3.0, Y0, 3.0, Y0 + 5.5)
    for sx in (-1, 1): x0, x1 = sorted((sx * 0.5, sx * 3.0)); pad(x0, Y0 - 1.0, x1, Y0 + 0.02, 0.72, 0.84)
    for x in (-1.5, 0.0, 1.5): s.box(x - 0.015, Y0 + 0.05, 0.84, x + 0.015, Y0 + 5.45, 0.852, M["dark"])     # cover seams
    for y in np.arange(Y0 + 0.8, Y0 + 5.2, 1.1):                                                               # side handles
        for sx in (-1, 1): s.box(sx * 3.0 - 0.02, y - 0.18, 0.35, sx * 3.0 + 0.02, y + 0.18, 0.42, M["black"])
    # standards: steel uprights on wheeled sliding bases, yellow arms, scales, crank wheels, counterweights
    for sx in (-1, 1):
        x = sx * 2.85
        for yy in (Y0 - 1.3, Y0 + 1.3): s.box(x - 0.08, yy - 0.04, 0, x + 0.08, yy + 0.04, 0.06, M["steel"])     # rails
        s.box(x - 0.08, Y0 - 1.3, 0.02, x + 0.08, Y0 + 1.3, 0.05, M["steel"])
        s.box(x - 0.4, Y0 - 0.55, 0.05, x + 0.4, Y0 + 0.55, 0.24, M["dark"]); s.box(x - 0.42, Y0 - 0.57, 0.18, x + 0.42, Y0 + 0.57, 0.22, M["yel"])
        for (dx, dy) in ((-0.32, -0.45), (0.32, -0.45), (-0.32, 0.45), (0.32, 0.45)): s.cyl((x + dx, Y0 + dy - 0.06, 0.06), (x + dx, Y0 + dy + 0.06, 0.06), 0.06, M["rubber"], 10)
        s.box(x - 0.07, Y0 - 0.07, 0.24, x + 0.07, Y0 + 0.07, 5.7, M["alu"])
        sc_ = bk.plane(f"scale{sx}", 0.06, 5.2, (x - sx * 0.072, Y0 - 0.0, 0.35 + 2.6), rot=(math.pi / 2, 0, math.pi / 2), mat=M["scale"]); bk.move(sc_, C)
        s.box(x - 0.11, Y0 - 0.11, 4.75, x + 0.11, Y0 + 0.11, 4.95, M["red"])                                   # sliding carriage
        s.box(min(x, sx * 2.25), Y0 - 0.04, 4.82, max(x, sx * 2.25), Y0 + 0.04, 4.88, M["yel"])                 # arm
        s.box(min(sx * 2.25, sx * 2.15), Y0 - 0.012, 4.86, max(sx * 2.25, sx * 2.15), Y0 + 0.012, 4.885, M["steel"])  # peg
        s.cyl((x + sx * 0.1, Y0 - 0.25, 1.1), (x + sx * 0.1, Y0 - 0.25, 1.14), 0.16, M["red"], 16)               # crank wheel
        s.cyl((x, Y0 - 0.12, 1.12), (x, Y0 - 0.25, 1.12), 0.02, M["steel"], 6)
        s.box(x - 0.15, Y0 + 0.35, 0.24, x + 0.15, Y0 + 0.5, 0.6, M["dark"])                                    # counterweight
        s.sphere((x, Y0, 5.76), 0.09, M["red"], 10, 6)
        s.cyl((x, Y0 + 0.07, 5.5), (x + sx * 0.3, Y0 + 0.5, 0.24), 0.008, M["dark"], 4)                          # cable
    # pole rack on the right: trestles, poles with grip tape, pole bags (long tubes)
    for yy in (90.6, 94.0):
        for xx in (3.6, 4.2): s.box(xx - 0.03, yy - 0.04, 0, xx + 0.03, yy + 0.04, 0.95, M["steel"])
        for z in (0.62, 0.86): s.box(3.55, yy - 0.05, z, 4.25, yy + 0.05, z + 0.04, M["steel"])
    pc = [M["blue"], M["yel"], M["magenta"], M["green"], M["orange"], M["red"], M["cyan"], M["purple"]]
    for i, (x, z) in enumerate(((3.66, 0.69), (3.8, 0.69), (3.94, 0.69), (4.08, 0.69), (4.18, 0.69), (3.72, 0.93), (3.9, 0.93), (4.1, 0.93))):
        s.cyl((x, 89.5, z), (x, 95.0, z), 0.021, pc[i], 10); s.cyl((x, 94.4, z), (x, 95.0, z), 0.024, M["black"], 10); s.cyl((x, 89.45, z), (x, 89.55, z), 0.025, M["rubber"], 10)
    for i, (x, m) in enumerate(((4.7, 0), (4.95, 1), (5.2, 3))):                                                 # pole bags lying on the grass side
        s.cyl((x, 88.5, 0.11), (x, 94.8, 0.11), 0.11, M["bag"][m], 12); s.cyl((x, 94.8, 0.11), (x, 94.95, 0.11), 0.1, M["black"], 12)
    # officials' table: striped skirt, laptop, clipboards, flags in a holder, bottles, a wind gauge, chairs
    tx, ty = 4.3, 97.6
    s.box(tx - 0.8, ty - 0.35, 0.73, tx + 0.8, ty + 0.35, 0.76, M["white"]); s.box(tx - 0.82, ty - 0.37, 0.3, tx + 0.82, ty - 0.35, 0.76, M["skirt"])
    for sx_ in (-1, 1): s.box(tx + sx_ * 0.82 - 0.01, ty - 0.37, 0.3, tx + sx_ * 0.82 + 0.01, ty + 0.35, 0.76, M["skirt"])
    for dx in (-0.75, 0.75):
        for dy in (-0.3, 0.3): s.box(tx + dx - 0.02, ty + dy - 0.02, 0, tx + dx + 0.02, ty + dy + 0.02, 0.73, M["steel"])
    s.box(tx - 0.45, ty - 0.1, 0.76, tx - 0.05, ty + 0.15, 0.78, M["dark"])                                  # laptop
    s.face([(tx - 0.45, ty + 0.15, 0.78), (tx - 0.05, ty + 0.15, 0.78), (tx - 0.05, ty + 0.22, 1.02), (tx - 0.45, ty + 0.22, 1.02)], M["dark"])
    s.face([(tx - 0.43, ty + 0.145, 0.8), (tx - 0.07, ty + 0.145, 0.8), (tx - 0.07, ty + 0.21, 1.0), (tx - 0.43, ty + 0.21, 1.0)], M["screenon"])
    for i, dx in enumerate((0.15, 0.4)):
        s.box(tx + dx - 0.11, ty - 0.2, 0.76, tx + dx + 0.11, ty + 0.1, 0.775, M["clip"]); s.box(tx + dx - 0.1, ty - 0.18, 0.775, tx + dx + 0.1, ty + 0.06, 0.78, M["paper"])
    s.cyl((tx + 0.65, ty + 0.15, 0.76), (tx + 0.65, ty + 0.15, 0.9), 0.04, M["dark"], 10)                     # flag holder
    for i, (dx, m) in enumerate(((-0.03, "red"), (0.0, "white"), (0.03, "yel"))):
        s.cyl((tx + 0.65 + dx, ty + 0.15, 0.85), (tx + 0.65 + dx, ty + 0.15, 1.25), 0.008, M["dark"], 5)
        s.box(tx + 0.65 + dx, ty + 0.145, 1.08, tx + 0.65 + dx + 0.18, ty + 0.155, 1.24, M[m])
    for i, dx in enumerate((-0.7, -0.6, 0.55)): s.cyl((tx + dx, ty + 0.2, 0.76), (tx + dx, ty + 0.2, 0.98), 0.033, M["water"], 10); s.cyl((tx + dx, ty + 0.2, 0.98), (tx + dx, ty + 0.2, 1.01), 0.02, M["cap"], 8)
    for dx in (-0.4, 0.4):                                                                                      # chairs behind
        cx, cy = tx + dx, ty + 0.75
        s.box(cx - 0.22, cy - 0.2, 0.44, cx + 0.22, cy + 0.2, 0.48, M["blue"]); s.box(cx - 0.22, cy + 0.17, 0.48, cx + 0.22, cy + 0.21, 0.92, M["blue"])
        for (ex, ey) in ((-0.2, -0.18), (0.2, -0.18), (-0.2, 0.18), (0.2, 0.18)): s.cyl((cx + ex, cy + ey, 0), (cx + ex, cy + ey, 0.44), 0.012, M["steel"], 6)
    wx, wy = 1.6, 98.6                                                                                          # wind gauge on a tripod
    for a in (0, 2.1, 4.2): s.cyl((wx, wy, 1.1), (wx + 0.35 * math.cos(a), wy + 0.35 * math.sin(a), 0), 0.012, M["steel"], 5)
    s.cyl((wx, wy, 1.1), (wx, wy, 1.5), 0.015, M["steel"], 6); s.box(wx - 0.08, wy - 0.06, 1.5, wx + 0.08, wy + 0.06, 1.64, M["yel"])
    s.cyl((wx, wy - 0.06, 1.57), (wx, wy - 0.25, 1.57), 0.03, M["dark"], 10)
    # height display: a tall black LED board on legs beside the runway (the numbers are gag cards)
    hx, hy = -3.4, 98.2
    for dx in (-0.45, 0.45): s.box(hx + dx - 0.04, hy - 0.04, 0, hx + dx + 0.04, hy + 0.04, 1.2, M["steel"])
    s.box(hx - 0.62, hy - 0.08, 1.2, hx + 0.62, hy + 0.04, 2.1, M["black"]); s.box(hx - 0.58, hy - 0.085, 1.24, hx + 0.58, hy - 0.08, 2.06, M["led"][1])
    # athletes' bench: towels, bags, bottles, spikes, a chalk bucket, a cool box
    bx0, bx1, by = -6.2, -4.2, 94.0
    s.box(bx0, by - 0.2, 0.42, bx1, by + 0.2, 0.46, M["alu"]); s.box(bx0, by + 0.18, 0.46, bx1, by + 0.24, 0.85, M["alu"])
    for x in (bx0 + 0.1, bx1 - 0.1): s.box(x - 0.03, by - 0.18, 0, x + 0.03, by + 0.2, 0.42, M["steel"])
    s.box(-6.05, by - 0.17, 0.46, -5.55, by + 0.17, 0.5, M["towels"][0]); s.box(-6.0, by + 0.17, 0.5, -5.6, by + 0.21, 0.82, M["towels"][0])
    s.box(-4.9, by - 0.15, 0.46, -4.35, by + 0.15, 0.49, M["towels"][1])
    s.cyl((-5.3, by - 0.02, 0.62), (-4.95, by - 0.02, 0.62), 0.16, M["bag"][0], 14); s.cyl((-5.6, by - 0.55, 0.15), (-5.1, by - 0.55, 0.15), 0.15, M["bag"][2], 14)
    s.box(-4.6, by - 0.75, 0, -4.15, by - 0.45, 0.32, M["bag"][1]); s.box(-4.62, by - 0.77, 0.3, -4.13, by - 0.43, 0.36, M["white"])
    for i, x in enumerate((-5.85, -5.75, -4.6)): s.cyl((x, by - 0.32, 0), (x, by - 0.32, 0.24), 0.035, M["water"], 10); s.cyl((x, by - 0.32, 0.24), (x, by - 0.32, 0.27), 0.02, M["cap"] if i % 2 else M["red"], 8)
    s.cyl((-3.9, by + 0.1, 0), (-3.9, by + 0.1, 0.3), 0.15, M["white"], 14, r1=0.17); s.cyl((-3.9, by + 0.1, 0.3), (-3.9, by + 0.1, 0.31), 0.155, M["paper"], 14)
    for (x, y, a, m) in ((-5.2, by - 0.95, 0.3, 0), (-5.0, by - 0.9, 0.1, 1)):                               # spike shoes
        s.box(x - 0.13, y - 0.05, 0, x + 0.13, y + 0.05, 0.03, M["rubber"]); s.box(x - 0.11, y - 0.045, 0.03, x + 0.1, y + 0.045, 0.09, M["bag"][3 + m])
    # photographers' corner: tripods with long white lenses, a TV camera on a pedestal
    for i, (x, y) in enumerate(((6.4, 101.2), (6.9, 102.4), (6.5, 103.6), (7.2, 104.6))):
        for a in (0.3, 2.4, 4.5): s.cyl((x, y, 0.9), (x + 0.28 * math.cos(a), y + 0.28 * math.sin(a), 0), 0.01, M["dark"], 5)
        d = Vector((-1, -0.25 * (i - 1.5), 0.15)).normalized(); p = Vector((x, y, 0.98))
        s.box(x - 0.08, y - 0.07, 0.9, x + 0.08, y + 0.07, 1.06, M["black"]); s.cyl(p, p + d * 0.42, 0.055, M["lens"], 12); s.cyl(p + d * 0.42, p + d * 0.46, 0.06, M["black"], 12)
    cx, cy = 7.6, 97.6
    s.cyl((cx, cy, 0), (cx, cy, 1.25), 0.07, M["dark"], 10); s.cyl((cx, cy, 0.05), (cx, cy, 0.12), 0.35, M["dark"], 16)
    s.box(cx - 0.35, cy - 0.15, 1.25, cx + 0.2, cy + 0.15, 1.6, M["white"]); s.cyl((cx - 0.35, cy, 1.42), (cx - 0.75, cy - 0.1, 1.42), 0.09, M["black"], 14)
    s.box(cx + 0.2, cy - 0.12, 1.3, cx + 0.42, cy + 0.12, 1.5, M["dark"]); s.cyl((cx, cy - 0.1, 1.25), (cx + 0.6, cy - 0.5, 1.1), 0.012, M["steel"], 5)
    # windsock
    s.cyl((-5.5, 99.5, 0), (-5.5, 99.5, 3.6), 0.035, M["white"], 8)
    for i in range(6):
        t0, t1 = i / 6, (i + 1) / 6; r0, r1 = 0.22 - 0.1 * t0, 0.22 - 0.1 * t1
        s.cyl((-5.5 + 1.1 * t0, 99.5 - 0.2 * t0, 3.45 - 0.25 * t0 * t0), (-5.5 + 1.1 * t1, 99.5 - 0.2 * t1, 3.45 - 0.25 * t1 * t1), r0, M["orange"] if i % 2 == 0 else M["white"], 14, r1=r1, cap=False)
    s.done(C)

# ================================================================= zone P: the podium
def zone_p(M, L, crowd, cmesh, cmats):
    C = bk.collection("podio"); rs = random.Random(51); Y0 = 200.0
    surroundings(M, C, L, crowd, cmesh, cmats, Y0, rs, apron=(-12.0, 4.5), side=True)
    s = MB("podio")
    s.box(-6.0, Y0 - 7.0, 0, 6.0, Y0 + 2.6, 0.006, M["carpet"])
    for (x0, x1, h, m) in ((-1.5, 1.5, 0.6, "gold"), (-2.7, -1.5, 0.4, "silver"), (1.5, 2.7, 0.25, "bronze")):
        s.box(x0, Y0, 0, x1, Y0 + 1.0, h, M["white"]); s.box(x0 - 0.006, Y0 - 0.006, h - 0.09, x1 + 0.006, Y0 + 1.006, h - 0.03, M[m])
        s.box(x0 - 0.006, Y0 - 0.006, 0, x1 + 0.006, Y0 + 1.006, 0.06, M["dark"])
    s.box(-0.9, Y0 - 0.007, 0.16, 0.9, Y0, 0.42, M["gold"])
    WY, WH, WX = Y0 + 2.6, 3.4, 6.6
    s.face([(-WX, WY, 0), (WX, WY, 0), (WX, WY, WH), (-WX, WY, WH)], M["back"], uvs=[(0, 0), (1, 0), (1, 1), (0, 1)])
    s.box(-WX - 0.15, WY, WH, WX + 0.15, WY + 0.3, WH + 0.2, M["dark"])
    for sx in (-1, 1): s.box(sx * WX - 0.15, WY, 0, sx * WX + 0.15, WY + 0.3, WH + 0.2, M["dark"])
    for x in np.arange(-5.8, 5.81, 0.85):                                                                       # flower boxes
        if abs(x) < 3.1: continue
        s.box(x - 0.36, WY - 0.5, 0, x + 0.36, WY - 0.06, 0.36, M["white"])
        for k in range(9):
            fx = x + rs.uniform(-0.3, 0.3); fy = WY - 0.28 + rs.uniform(-0.14, 0.14); fz = 0.42 + rs.uniform(0, 0.16)
            s.sphere((fx, fy, fz), 0.1, M["leaf"], 8, 5); s.sphere((fx + 0.04, fy - 0.08, fz + 0.08), 0.06, M["flower"][k % 5], 8, 5)
    for sx in (-1, 1):
        x = sx * 5.3; s.cyl((x, Y0 - 0.6, 0), (x, Y0 - 0.6, 0.55), 0.35, M["magenta"], 16, r1=0.42)
        for k in range(10): s.sphere((x + rs.uniform(-0.3, 0.3), Y0 - 0.6 + rs.uniform(-0.3, 0.3), 0.75 + rs.uniform(0, 0.6)), 0.27, M["leaf"], 10, 6)
        for k in range(8): s.sphere((x + rs.uniform(-0.35, 0.35), Y0 - 0.6 + rs.uniform(-0.35, 0.35), 0.8 + rs.uniform(0, 0.7)), 0.07, M["flower"][k % 5], 8, 5)
    for i, x in enumerate((-7.8, -4.9, 4.9, 7.8)): flagpole(s, x, WY + 0.5, 0, 6.4, M["white"], M["cloth"][(i * 2 + 1) % 8], 1.5, 0.9, tri=False, r=0.05, m_ball=M["gold"], rs=rs)
    for sx in (-1, 1):                                                                                          # confetti cannons
        s.cyl((sx * 3.6, Y0 + 1.6, 0), (sx * 3.4, Y0 + 1.4, 0.9), 0.11, M["dark"], 12); s.cyl((sx * 3.4, Y0 + 1.4, 0.9), (sx * 3.35, Y0 + 1.35, 0.98), 0.12, M["gold"], 12)
    pal = [M["cloth"][i] for i in range(8)] + [M["gold"]]
    for k in range(260):                                                                                        # confetti on the carpet
        x = rs.uniform(-4.5, 4.5); y = rs.uniform(Y0 - 5.5, Y0 - 0.1); a = rs.uniform(0, 3.14)
        s.face([(x, y, 0.008), (x + 0.04 * math.cos(a), y + 0.04 * math.sin(a), 0.008), (x + 0.04 * math.cos(a) - 0.02 * math.sin(a), y + 0.04 * math.sin(a) + 0.02 * math.cos(a), 0.008),
                (x - 0.02 * math.sin(a), y + 0.02 * math.cos(a), 0.008)], pal[k % 9])
    s.done(C)

# ================================================================= light and sky
def night(sc):
    w = bpy.data.worlds.new("night"); sc.world = w; w.use_nodes = True; nt = w.node_tree; nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputWorld"); lp = nt.nodes.new("ShaderNodeLightPath"); mx = nt.nodes.new("ShaderNodeMixShader")
    b1 = nt.nodes.new("ShaderNodeBackground"); b1.inputs["Color"].default_value = (0.10, 0.12, 0.22, 1); b1.inputs["Strength"].default_value = 0.6
    b2 = nt.nodes.new("ShaderNodeBackground"); tx = nt.nodes.new("ShaderNodeTexEnvironment"); tx.image = bpy.data.images.load(sky_png())
    tc = nt.nodes.new("ShaderNodeTexCoord"); mp = nt.nodes.new("ShaderNodeMapping"); mp.inputs["Rotation"].default_value = (0, 0, math.radians(90))
    bk._link(nt, tc.outputs["Generated"], mp.inputs["Vector"]); bk._link(nt, mp.outputs["Vector"], tx.inputs["Vector"])
    bk._link(nt, tx.outputs["Color"], b2.inputs["Color"]); b2.inputs["Strength"].default_value = 1.0
    bk._link(nt, lp.outputs["Is Camera Ray"], mx.inputs["Fac"]); bk._link(nt, b1.outputs["Background"], mx.inputs[1]); bk._link(nt, b2.outputs["Background"], mx.inputs[2])
    bk._link(nt, mx.outputs["Shader"], out.inputs["Surface"])
    L = bk.collection("lights")
    # a soft cool sky fill from above, warm-white key from the camera side for the faces
    ob = light(L, "fillV", "AREA", (0, 96, 30), 40000, (0.75, 0.82, 1.0), 40); ob.visible_camera = False
    ob = light(L, "fillP", "AREA", (0, 196, 30), 30000, (0.75, 0.82, 1.0), 40); ob.visible_camera = False
    ob = light(L, "keyV", "AREA", (8, 88, 14), 30000, (1.0, 0.92, 0.82), 12, look=(0, 98, 1.5)); ob.visible_camera = False
    ob = light(L, "keyP", "AREA", (6, 190, 10), 16000, (1.0, 0.92, 0.82), 10, look=(0, 200, 1.5)); ob.visible_camera = False
    return L

def build(sc):
    L = night(sc); M = mats()
    files = sorted(__import__("glob").glob("/home/user/escoba/cards/crowd/f*_0.png"))
    cmesh = bk.card_mesh("crowdcard"); cmats = [bk.card_mat(fp, emit_k=0.45, lit_k=0.7) for fp in files]; cmesh.materials.append(cmats[0])
    crowd = bk.collection("crowd")
    zone_v(M, L, crowd, cmesh, cmats); zone_p(M, L, crowd, cmesh, cmats)
    for mm in bpy.data.materials:
        if "glow" in mm.name:
            try: mm.cycles.emission_sampling = "NONE"
            except Exception: pass

if __name__ == "__main__":
    sc = bk.reset(); build(sc); bk.setup_render(sc)
    os.makedirs("/home/user/escoba/sets", exist_ok=True)
    bpy.ops.wm.save_as_mainfile(filepath="/home/user/escoba/sets/noche.blend")
    print("objects", len(bpy.data.objects), "fans", len([o for o in bpy.data.objects if o.name.startswith("fan")]), "SAVED")
