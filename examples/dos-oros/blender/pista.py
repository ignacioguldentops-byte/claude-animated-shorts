# An athletics stadium in the golden light of a summer evening, in three zones far apart (one .blend, cameras look towards +y):
#   A "altura" (origin):     high jump. Red tartan apron (free floor x -4..4, y -6..1.1), yellow standards at x +-2.05, y 1.3
#                            (bar = a card at z 2.37), blue landing mat x +-2.6, y 1.5..4.6, top z 0.75; officials' table at
#                            (3.6, -0.6) top 0.75; blank height board on a post at (-3.5, 0.6), centre z 1.5, facing -y.
#   B "pertiga" (0, 100, 0): pole vault. Runway along y (white lines x +-0.61) ending at the box (0, 99.2); free floor x +-3.5,
#                            y 92..99; standards x +-2.25, y 100, 5.6 m tall (bar = a card at z 4.90); mat x +-3, y 100..105.5,
#                            top 0.85, front wings |x| 0.5..3 over y 99..100; pole rack x 3.6..4.1 around y 95.5.
#   C "podio" (0, 200, 0):   victory podium: top step x +-1.5, y 200..201, top z 0.6; left step x -2.7..-1.5 (z 0.4), right
#                            1.5..2.7 (z 0.25); free floor x +-4, y 194..199.9; colourful backdrop wall at y 202.5, 3.2 m tall.
# Behind every zone: grass strip, track lanes, ad boards (blank colours) and a stand with a mosaic of bright seats and fans.
# Z-up metres, ground z = 0. Sun low from behind-left of the cameras. Textures only in tex/pista. No text, no logos.
# Run: /home/user/bvenv/bin/python pista.py  ->  sets/pista.blend
import bpy, math, random, os, sys
import numpy as np
from mathutils import Vector, Matrix
sys.path.insert(0, "/home/user/oro")
import bk
import estadio as E
from estadio import MB, texmat, flagpole, pennants, fans, sstep
bk.TEX = "/home/user/oro/tex/pista"; os.makedirs(bk.TEX, exist_ok=True)

SUN = Vector((-0.42, -0.72, 0.40)).normalized()
SEATC = ["#e8262a", "#ff8a12", "#ffd21a", "#22b04a", "#16a6e8", "#2850e0", "#c02fd0", "#ff4f9a"]

def T(n): return f"{bk.TEX}/{n}.png"

def sky_png():
    """golden-hour sky: warm peach at the horizon to deep blue, pink-gold lit clouds (same mapping as the ballpark sky)"""
    if os.path.exists(T("pi_sky")): return T("pi_sky")
    W, H = 4096, 2048; v = (np.arange(H)[::-1] + 0.5) / H
    stops = [(0.0, (1.0, 0.72, 0.42)), (0.08, (1.0, 0.80, 0.58)), (0.22, (0.55, 0.70, 0.98)), (0.5, (0.22, 0.45, 0.92)), (1.0, (0.10, 0.28, 0.80))]
    grad = np.stack([np.interp(v, [s[0] for s in stops], [s[1][k] for s in stops]) for k in range(3)], -1)
    img = np.repeat(grad[:, None, :], W, 1); A, Ee = np.meshgrid((np.arange(W) + 0.5) / W * 120 - 60, v * 60)
    n1 = bk.fbm(H, W, 5, seed=51, base=10); n2 = bk.fbm(H, W, 4, seed=52, base=80); rs = np.random.RandomState(19)
    clouds = [(-12, 15, 14, 2.6), (14, 19, 12, 2.4), (0, 26, 16, 3.0), (-30, 22, 14, 2.8), (32, 28, 15, 3.2), (-46, 14, 12, 2.5),
              (46, 16, 12, 2.6), (-20, 36, 18, 4), (22, 40, 18, 4), (-4, 48, 22, 5), (40, 50, 16, 5), (-44, 44, 16, 5)]
    for (ca, ce, cw, ch) in clouds:
        d = np.zeros((H, W)) - 1
        for i in range(18):
            px = rs.uniform(-0.5, 0.5); r = ch * rs.uniform(0.5, 1.0) * (1 - 0.55 * (2 * px) ** 2); cx = ca + px * cw * 0.9; cy = ce + r * 0.6
            d = np.maximum(d, 1 - np.hypot((A - cx) * 0.8, Ee - cy) / r)
        d = d + 0.38 * (n1 - 0.5) + 0.2 * (n2 - 0.5)
        a = sstep(0.0, 0.2, d) * sstep(ce - 0.2 * ch, ce + 0.3 * ch, Ee) * 0.95
        s = np.clip(0.8 * np.clip((Ee - ce) / (ch * 1.4), 0, 1) + 0.3 * np.clip(d, 0, 1) + 0.2 * (n1 - 0.5), 0, 1)[..., None]
        ccol = np.array([0.98, 0.58, 0.62]) * (1 - s) + np.array([1.0, 0.90, 0.72]) * s
        img = img * (1 - a[..., None]) + ccol * a[..., None]
    return bk.save_png(np.clip(img, 0, 1), "pi_sky")

def tartan_png():
    """granular rubber track: red-orange with fine speckles and soft wear patches (colour + height)"""
    if os.path.exists(T("pi_tartan")): return T("pi_tartan"), T("pi_tartan_h")
    N = 1024; rs = np.random.RandomState(3)
    g = rs.rand(N, N); g2 = np.clip(rs.rand(N, N) * 1.2, 0, 1); wear = E.tnoise(N, 1.8, seed=7)
    base = np.array([0.86, 0.22, 0.12]); dark = np.array([0.62, 0.12, 0.07]); lite = np.array([0.98, 0.40, 0.24])
    c = base[None, None] * (0.9 + 0.2 * wear[..., None])
    c = np.where((g > 0.86)[..., None], dark, c); c = np.where((g < 0.07)[..., None], lite, c)
    h = 0.5 + 0.35 * (g - 0.5) + 0.15 * (wear - 0.5)
    return bk.save_png(np.clip(c, 0, 1), "pi_tartan"), bk.save_png(np.repeat(np.clip(h, 0, 1)[..., None], 3, -1), "pi_tartan_h")

def wall_png():
    """the podium backdrop: bold diagonal waves of magenta, orange, yellow, teal and blue (no text)"""
    if os.path.exists(T("pi_wall")): return T("pi_wall")
    W, H = 2048, 512; x, y = np.meshgrid(np.arange(W) / W * 4, np.arange(H)[::-1] / H)
    cols = np.array([[0.88, 0.10, 0.50], [1.0, 0.45, 0.06], [1.0, 0.80, 0.10], [0.05, 0.70, 0.62], [0.10, 0.36, 0.92], [0.55, 0.18, 0.85]])
    t = (x * 1.3 + y * 1.6 + 0.18 * np.sin(x * 5.0)) % 1.0 * len(cols); i = t.astype(int) % len(cols); f = t - np.floor(t)
    img = cols[i]; edge = (f < 0.04)[..., None]; img = np.where(edge, 1.0, img)
    img = img * (0.92 + 0.08 * y[..., None])
    return bk.save_png(np.clip(img, 0, 1), "pi_wall")

def windsock_png():
    if os.path.exists(T("pi_sock")): return T("pi_sock")
    W, H = 512, 128; x = np.arange(W) / W; img = np.where(((x * 5).astype(int) % 2 == 0)[None, :, None], np.array([1.0, 0.42, 0.05]), np.array([0.98, 0.97, 0.93]))
    return bk.save_png(np.repeat(img, H, 0), "pi_sock")

# ================================================================= materials
def mats():
    M = {}
    pc, ph = tartan_png(); M["tartan"] = texmat("pi_tartanm", pc, ph, tile=1.2, rough=0.78, bstr=0.5, bdist=0.006, vary=0.05, vscale=0.15)
    M["tartanb"] = bk.pbr("pi_tartanblue", "#1b5fd6", rough=0.78, noise=0.12, nscale=3, bump=0.3, bscale=600)
    M["grass"] = E.ground_mat("pi_grass")
    M["line"] = bk.pbr("pi_line", "#fbfbf6", rough=0.6, noise=0.05, bump=0.2, bscale=600)
    M["matblue"] = bk.pbr("pi_matblue", "#1d4fe0", rough=0.55, noise=0.08, nscale=1.5, bump=0.12, bscale=25, base2="#2a62f0")
    M["mattop"] = bk.pbr("pi_mattop", "#1640c4", rough=0.6, noise=0.12, nscale=1.0, bump=0.25, bscale=8)
    M["matred"] = bk.pbr("pi_matred", "#e8262a", rough=0.5, noise=0.08, nscale=2, bump=0.1, bscale=30)
    M["matyel"] = bk.pbr("pi_matyel", "#ffcf14", rough=0.5, noise=0.08, nscale=2, bump=0.1, bscale=30)
    M["yel"] = bk.pbr("pi_yel", "#ffc814", rough=0.35, noise=0.08, coat=0.4); M["red"] = bk.pbr("pi_red", "#e2221f", rough=0.35, noise=0.08, coat=0.4)
    M["blue"] = bk.pbr("pi_blue", "#1448e0", rough=0.35, noise=0.08, coat=0.4); M["green"] = bk.pbr("pi_green", "#16a84a", rough=0.4, noise=0.1, coat=0.3)
    M["orange"] = bk.pbr("pi_orange", "#ff7a10", rough=0.4, noise=0.08, coat=0.3); M["magenta"] = bk.pbr("pi_magenta", "#e0208a", rough=0.4, noise=0.08, coat=0.3)
    M["white"] = bk.pbr("pi_white", "#f6f5ee", rough=0.45, noise=0.05); M["steel"] = bk.pbr("pi_steel", "#c9cfd8", rough=0.3, metal=1.0, noise=0.1)
    M["dark"] = bk.pbr("pi_dark", "#2a2d36", rough=0.5, noise=0.1); M["gold"] = bk.pbr("pi_gold", "#f2b52a", rough=0.25, metal=1.0, noise=0.1)
    M["concrete"] = bk.pbr("pi_concrete", "#d9d2c6", rough=0.85, noise=0.18, nscale=3, bump=0.25, bscale=60)
    M["roof"] = bk.pbr("pi_roof", "#eef0f4", rough=0.5, noise=0.08); M["roofu"] = bk.pbr("pi_roofu", "#9aa3b6", rough=0.6, noise=0.1)
    M["seats"] = [bk.pbr(f"pi_seat{i}", c, rough=0.35, noise=0.06, coat=0.3) for i, c in enumerate(SEATC)]
    M["boards"] = [bk.pbr(f"pi_board{i}", c, rough=0.4, noise=0.05, emis=c, emis_s=0.35) for i, c in enumerate(["#1d63f0", "#ffcf14", "#e8262a", "#16b050", "#ff7a10", "#c02fd0"])]
    M["flood"] = bk.emit("pi_floodglow", "#fff4dc", 18.0)
    M["cloth"] = [bk.pbr(f"pi_cloth{i}", c, rough=0.8, noise=0.06, bump=0.1, bscale=200) for i, c in enumerate(["#e8262a", "#ffcf14", "#1d63f0", "#16b050", "#ff7a10", "#c02fd0"])]
    M["string"] = bk.pbr("pi_string", "#f1e6c8", rough=0.8, noise=0.0, bump=0.0)
    M["wall"] = texmat("pi_wallm", wall_png(), rough=0.55); M["sock"] = texmat("pi_sockm", windsock_png(), rough=0.8)
    M["wood"] = bk.pbr("pi_wood", "#c98a4a", rough=0.6, noise=0.2, nscale=2.5, bump=0.1, bscale=90)
    M["leaf"] = bk.pbr("pi_leaf", "#2a9a3a", rough=0.6, noise=0.3, nscale=8, bump=0.5, bscale=30, base2="#4cc040")
    M["flower"] = [bk.pbr(f"pi_flower{i}", c, rough=0.5, noise=0.1) for i, c in enumerate(["#ff2f6a", "#ffd21a", "#ff7a10", "#ffffff"])]
    return M

# ================================================================= the surroundings of a zone (everything at y >= Y0 + y1)
def surroundings(M, C, crowd, cmesh, cmats, Y0, rs, y_grass=6.5, XW=30.0, apron=(-9.0, 6.5), x_ap=30.0):
    s = MB(f"surr{int(Y0)}")
    s.box(-x_ap, Y0 + apron[0], -0.02, x_ap, Y0 + apron[1], 0.0, M["tartan"])                              # apron
    g = bk.plane(f"grass{int(Y0)}", 2 * XW + 10, 2.2, (0, Y0 + y_grass + 1.1, -0.005), mat=M["grass"]); bk.move(g, C)
    s.box(-XW - 5, Y0 + y_grass + 2.2, -0.02, XW + 5, Y0 + y_grass + 2.35, 0.06, M["white"])               # kerb
    yl0 = Y0 + y_grass + 2.35; NL = 4; LW = 1.22
    s.box(-XW - 5, yl0, -0.02, XW + 5, yl0 + NL * LW + 0.6, 0.0, M["tartan"])                              # lanes
    for k in range(NL + 1): s.box(-XW - 5, yl0 + k * LW, 0.0, XW + 5, yl0 + k * LW + 0.05, 0.003, M["line"])
    yb = yl0 + NL * LW + 0.6                                                                                  # ad boards (blank)
    for i, x in enumerate(np.arange(-XW - 5, XW + 5, 6.0)):
        s.box(x, yb, 0, x + 5.98, yb + 0.12, 0.95, M["boards"][(i + int(Y0) // 100) % len(M["boards"])])
    s.box(-XW - 5, yb + 0.12, 0, XW + 5, yb + 0.9, 1.25, M["concrete"])                                    # barrier wall
    s.box(-XW - 5, yb - 0.01, 0.95, XW + 5, yb + 0.9, 1.3, M["white"])
    # the stand: rows rising, a mosaic of bright seats (one mesh), fans
    ys = yb + 0.9; NR, RD, RH, Z0 = 18, 0.85, 0.48, 1.3
    for k in range(NR):
        y0 = ys + k * RD; z = Z0 + k * RH; s.box(-XW - 5, y0, z - RH - 0.4, XW + 5, y0 + RD, z, M["concrete"])
        s.box(-XW - 5, y0 - 0.005, z - 0.05, XW + 5, y0 + 0.04, z, M["white"])
        xs = np.arange(-XW, XW + 0.01, 0.55)
        for j, x in enumerate(xs):
            if abs((x + 7.15) % 14.3 - 7.15) < 0.5: continue                                                 # aisles
            mi = int(abs(math.sin(x * 0.21 + k * 0.37) * 3.1 + math.sin(x * 0.05 - k * 0.11) * 4.4 + k * 0.5)) % len(SEATC)
            m = M["seats"][mi]; yy = y0 + 0.25
            s.box(x - 0.23, yy, z, x + 0.23, yy + 0.4, z + 0.42, m); s.box(x - 0.23, yy + 0.36, z + 0.42, x + 0.23, yy + 0.44, z + 0.85, m)
        if k >= 1:
            fx = [x for x in xs if abs((x + 7.15) % 14.3 - 7.15) >= 0.5]
            fans(crowd, cmesh, cmats, fx, y0 + 0.3, z, 0.95, 0.86, rs)
    ytop = ys + NR * RD; ztop = Z0 + NR * RH
    s.box(-XW - 5, ytop, ztop - 2, XW + 5, ytop + 0.4, ztop + 2.6, M["concrete"])                          # back wall
    for i, x in enumerate(np.arange(-XW - 3, XW + 3, 4.6)):                                                 # flags on top
        flagpole(s, x, ytop + 0.1, ztop + 2.6, ztop + 6.0, M["white"], M["cloth"][i % len(M["cloth"])], 1.6, 0.9, tri=(i % 2 == 0), r=0.05, m_ball=M["yel"], rs=rs)
    for i in range(1, 7):
        for sx in (-1, 1): pennants(s, (sx * (i - 1) * 6.0, ys + 0.2, 7.6 + 0.0), (sx * i * 6.0, ys + 0.2, 7.6), 0.45, 12, M["cloth"], M["string"], w=0.35, h=0.45, rs=rs)
    # roof canopy over the top rows with a band of floodlights under its front edge
    zr = ztop + 7.0; yr0 = ys + NR * RD * 0.45
    s.box(-XW - 5, yr0, zr, XW + 5, ytop + 0.4, zr + 0.5, M["roof"]); s.box(-XW - 5, yr0 - 0.05, zr - 0.25, XW + 5, yr0 + 0.4, zr, M["roofu"])
    for x in np.arange(-XW, XW + 0.1, 3.0): s.box(x - 0.9, yr0 - 0.1, zr - 0.45, x + 0.9, yr0 + 0.3, zr - 0.25, M["flood"])
    for x in np.arange(-XW, XW + 0.1, 10.0): s.cyl((x, ytop + 0.2, ztop), (x, ytop + 0.2, zr), 0.25, M["roof"], 10)
    s.done(C)
    return ys

# ================================================================= zone A: high jump
def zone_a(M, crowd, cmesh, cmats):
    C = bk.collection("altura"); rs = random.Random(31); Y0 = 0.0
    surroundings(M, C, crowd, cmesh, cmats, Y0, rs)
    s = MB("altura")
    # landing mat: blue body, red skirt band, slightly raised top cushion
    s.box(-2.6, 1.5, 0, 2.6, 4.6, 0.62, M["matblue"]); s.box(-2.62, 1.48, 0.06, 2.62, 4.62, 0.2, M["matred"])
    s.box(-2.55, 1.55, 0.62, 2.55, 4.55, 0.75, M["mattop"])
    for x in (-1.3, 0.0, 1.3): s.box(x - 0.02, 1.54, 0.62, x + 0.02, 4.56, 0.752, M["matblue"])            # seams
    s.box(-2.61, 1.49, 0.3, -1.6, 1.5, 0.52, M["matyel"]); s.box(1.6, 1.49, 0.3, 2.61, 1.5, 0.52, M["matyel"])  # front patches (blank)
    # standards: yellow uprights with white measuring bands, base plates, bar supports at 2.37
    for sx in (-1, 1):
        x = sx * 2.05; y = 1.3
        s.box(x - 0.28, y - 0.28, 0, x + 0.28, y + 0.28, 0.05, M["dark"])
        s.box(x - 0.045, y - 0.045, 0.05, x + 0.045, y + 0.045, 2.95, M["yel"])
        for k in range(12): s.box(x - 0.047, y - 0.047, 0.4 + k * 0.2, x + 0.047, y + 0.047, 0.42 + k * 0.2, M["white"])
        s.box(x - 0.07, y - 0.07, 2.27, x + 0.07, y + 0.07, 2.34, M["red"])                                  # sliding bracket
        s.box(min(x, x - sx * 0.12), y - 0.015, 2.33, max(x, x - sx * 0.12), y + 0.015, 2.35, M["steel"])     # support peg
        s.sphere((x, y, 2.98), 0.06, M["red"], 10, 6)
    # take-off marks (tape)
    for (x, y, m) in ((-1.1, -1.0, "red"), (-0.4, -2.6, "yel"), (0.9, -1.6, "blue")): s.box(x - 0.12, y - 0.03, 0, x + 0.12, y + 0.03, 0.002, M[m])
    # officials' table (yellow cloth), a chair, bottles
    tx, ty = 3.6, -0.6
    s.box(tx - 0.6, ty - 0.3, 0.72, tx + 0.6, ty + 0.3, 0.75, M["white"]); s.box(tx - 0.62, ty - 0.32, 0.4, tx + 0.62, ty - 0.3, 0.75, M["yel"])
    for dx in (-0.55, 0.55):
        for dy in (-0.25, 0.25): s.box(tx + dx - 0.02, ty + dy - 0.02, 0, tx + dx + 0.02, ty + dy + 0.02, 0.72, M["steel"])
    s.box(tx - 0.2, ty + 0.5, 0.42, tx + 0.2, ty + 0.9, 0.46, M["blue"]); s.box(tx - 0.2, ty + 0.86, 0.46, tx + 0.2, ty + 0.9, 0.9, M["blue"])
    for dx, dy in ((-0.18, 0.52), (0.18, 0.52), (-0.18, 0.88), (0.18, 0.88)): s.box(tx + dx - 0.015, ty + dy - 0.015, 0, tx + dx + 0.015, ty + dy + 0.015, 0.42, M["steel"])
    for i, dx in enumerate((-0.35, -0.25, 0.4)): s.cyl((tx + dx, ty + 0.05, 0.75), (tx + dx, ty + 0.05, 0.97), 0.035, [M["blue"], M["green"], M["orange"]][i], 10)
    # blank height board on a post (the result display, left)
    bx, by = -3.5, 0.6
    s.box(bx - 0.04, by - 0.04, 0, bx + 0.04, by + 0.04, 1.1, M["dark"]); s.box(bx - 0.6, by - 0.06, 1.1, bx + 0.6, by, 1.9, M["dark"])
    s.box(bx - 0.52, by - 0.07, 1.18, bx + 0.52, by - 0.06, 1.82, M["boards"][0])
    # a bench with bags behind-left and a windsock
    s.box(-5.6, 2.0, 0.42, -3.9, 2.4, 0.46, M["wood"]); [s.box(x - 0.03, 2.05, 0, x + 0.03, 2.35, 0.42, M["steel"]) for x in (-5.5, -4.0)]
    s.box(-5.4, 2.05, 0.46, -4.9, 2.35, 0.72, M["red"]); s.box(-4.7, 2.08, 0.46, -4.3, 2.32, 0.66, M["green"])
    windsock(s, M, -6.2, 4.5, 3.2, rs)
    s.done(C)

def windsock(s, M, x, y, h, rs):
    s.cyl((x, y, 0), (x, y, h), 0.035, M["white"], 8); n = 6
    for i in range(n):
        t0, t1 = i / n, (i + 1) / n; L = 1.1; r0, r1 = 0.22 - 0.1 * t0, 0.22 - 0.1 * t1
        p0 = (x + L * t0, y - 0.2 * t0, h - 0.15 - 0.25 * t0 * t0); p1 = (x + L * t1, y - 0.2 * t1, h - 0.15 - 0.25 * t1 * t1)
        s.cyl(p0, p1, r0, M["sock"], 14, r1=r1, cap=False)

# ================================================================= zone B: pole vault
def zone_b(M, crowd, cmesh, cmats):
    C = bk.collection("pertiga"); rs = random.Random(41); Y0 = 100.0
    surroundings(M, C, crowd, cmesh, cmats, Y0, rs, y_grass=7.0, apron=(-40.0, 7.0))
    s = MB("pertiga")
    for sx in (-1, 1): s.box(sx * 0.61 - 0.025, 55.0, 0.0, sx * 0.61 + 0.025, Y0 - 0.8, 0.003, M["line"])  # runway lines
    for k in range(1, 16): s.box(0.61, Y0 - 0.8 - k * 1.0, 0, 0.75, Y0 - 0.8 - k * 1.0 + 0.04, 0.003, M["line"])  # metre ticks
    # the box: a dark sunken trapezoid seen from above, steel rim
    s.face([(-0.3, Y0 - 1.8, 0.002), (0.3, Y0 - 1.8, 0.002), (0.08, Y0 - 0.8, 0.002), (-0.08, Y0 - 0.8, 0.002)], M["dark"])
    for (a, b) in (((-0.3, -1.8), (-0.08, -0.8)), ((0.3, -1.8), (0.08, -0.8))): s.cyl((a[0], Y0 + a[1], 0.004), (b[0], Y0 + b[1], 0.004), 0.012, M["steel"], 6)
    s.box(-0.32, Y0 - 1.84, 0, 0.32, Y0 - 1.8, 0.006, M["steel"])
    # mat: main body + front wings around the box, blue with red and yellow bands
    s.box(-3.0, Y0, 0, 3.0, Y0 + 5.5, 0.72, M["matblue"]); s.box(-3.02, Y0 - 0.02, 0.08, 3.02, Y0 + 5.52, 0.26, M["matred"])
    s.box(-2.95, Y0 + 0.05, 0.72, 2.95, Y0 + 5.45, 0.85, M["mattop"])
    for sx in (-1, 1):
        x0, x1 = sorted((sx * 0.5, sx * 3.0))
        s.box(x0, Y0 - 1.0, 0, x1, Y0 + 0.01, 0.72, M["matblue"]); s.box(x0 + 0.03, Y0 - 0.97, 0.72, x1 - 0.03, Y0 + 0.05, 0.85, M["mattop"])
        s.box(x0 - 0.01, Y0 - 1.02, 0.08, x1 + 0.01, Y0 - 0.98, 0.26, M["matyel"])
    for x in (-1.5, 0.0, 1.5): s.box(x - 0.02, Y0 + 0.04, 0.72, x + 0.02, Y0 + 5.46, 0.852, M["matblue"])
    # standards: tall uprights on wheeled bases beside the mat, horizontal arms to y 100, pegs
    for sx in (-1, 1):
        x = sx * 2.25
        s.box(x - 0.35 + sx * 0.6, Y0 - 0.5, 0, x + 0.35 + sx * 0.6, Y0 + 0.5, 0.18, M["dark"])            # base beside the mat
        s.box(x + sx * 0.6 - 0.06, Y0 - 0.06, 0.18, x + sx * 0.6 + 0.06, Y0 + 0.06, 5.6, M["yel"])
        for k in range(24): s.box(x + sx * 0.6 - 0.062, Y0 - 0.062, 0.5 + k * 0.2, x + sx * 0.6 + 0.062, Y0 + 0.062, 0.52 + k * 0.2, M["white"])
        s.box(min(x, x + sx * 0.6), Y0 - 0.04, 4.82, max(x, x + sx * 0.6), Y0 + 0.04, 4.88, M["red"])     # arm
        s.box(min(x, x - sx * 0.1), Y0 - 0.012, 4.86, max(x, x - sx * 0.1), Y0 + 0.012, 4.885, M["steel"])  # peg
        s.sphere((x + sx * 0.6, Y0, 5.66), 0.08, M["red"], 10, 6)
    # pole rack on the right: two trestles, poles in bright colours lying along y
    for yy in (93.6, 97.4):
        s.box(3.55, yy - 0.04, 0, 3.6, yy + 0.04, 0.85, M["steel"]); s.box(4.15, yy - 0.04, 0, 4.2, yy + 0.04, 0.85, M["steel"])
        s.box(3.55, yy - 0.05, 0.62, 4.2, yy + 0.05, 0.66, M["steel"]); s.box(3.55, yy - 0.05, 0.82, 4.2, yy + 0.05, 0.86, M["steel"])
    for i, (x, z, m) in enumerate(((3.66, 0.69, "blue"), (3.82, 0.69, "yel"), (3.98, 0.69, "magenta"), (4.12, 0.69, "green"), (3.72, 0.89, "orange"), (3.9, 0.89, "red"), (4.08, 0.89, "blue"))):
        s.cyl((x, 92.6, z), (x, 98.4, z), 0.022, M[m], 10); s.cyl((x, 98.4, z), (x, 98.55, z), 0.024, M["dark"], 10)
    windsock(s, M, -5.0, 97.0, 3.4, rs)
    s.box(-5.4, 94.0, 0.42, -3.9, 94.4, 0.46, M["wood"]); [s.box(x - 0.03, 94.05, 0, x + 0.03, 94.35, 0.42, M["steel"]) for x in (-5.3, -4.0)]
    s.box(-5.2, 94.05, 0.46, -4.7, 94.35, 0.74, M["magenta"]); s.box(-4.5, 94.08, 0.46, -4.1, 94.32, 0.68, M["yel"])
    s.done(C)

# ================================================================= zone C: the podium
def zone_c(M, crowd, cmesh, cmats):
    C = bk.collection("podio"); rs = random.Random(51); Y0 = 200.0
    surroundings(M, C, crowd, cmesh, cmats, Y0, rs, y_grass=7.5, apron=(-9.0, 2.5))
    s = MB("podio")
    s.box(-6.0, Y0 - 6.5, 0, 6.0, Y0 + 2.5, 0.004, M["tartanb"])                                           # blue ceremony carpet
    for (x0, x1, h, m) in ((-1.5, 1.5, 0.6, "gold"), (-2.7, -1.5, 0.4, "steel"), (1.5, 2.7, 0.25, "orange")):
        s.box(x0, Y0, 0, x1, Y0 + 1.0, h, M["white"]); s.box(x0 - 0.005, Y0 - 0.005, h - 0.08, x1 + 0.005, Y0 + 1.005, h - 0.02, M[m])
        s.box(x0 - 0.005, Y0 - 0.005, 0, x1 + 0.005, Y0 + 1.005, 0.05, M["blue"])
    s.box(-1.0, Y0 - 0.006, 0.18, 1.0, Y0, 0.42, M["gold"])                                                 # a blank gold plaque
    # backdrop wall with colourful waves, white frame, potted plants and flower boxes along its foot
    WY, WH, WX = Y0 + 2.5, 3.2, 6.5
    s.face([(-WX, WY, 0), (WX, WY, 0), (WX, WY, WH), (-WX, WY, WH)], M["wall"], uvs=[(0, 0), (1, 0), (1, 1), (0, 1)])
    s.box(-WX - 0.1, WY, WH, WX + 0.1, WY + 0.25, WH + 0.15, M["white"])
    for sx in (-1, 1): s.box(sx * WX - 0.1, WY, 0, sx * WX + 0.1, WY + 0.25, WH + 0.15, M["white"])
    for x in np.arange(-5.8, 5.81, 0.9):
        if abs(x) < 3.1: continue
        s.box(x - 0.35, WY - 0.45, 0, x + 0.35, WY - 0.05, 0.35, M["white"])
        for k in range(7):
            fx = x + rs.uniform(-0.3, 0.3); fy = WY - 0.25 + rs.uniform(-0.12, 0.12); fz = 0.42 + rs.uniform(0, 0.15)
            s.sphere((fx, fy, fz), 0.11, M["leaf"], 8, 5); s.sphere((fx + 0.04, fy - 0.08, fz + 0.08), 0.06, M["flower"][k % 4], 8, 5)
    for sx in (-1, 1):                                                                                      # big potted bushes at the corners
        x = sx * 5.4; s.cyl((x, Y0 - 0.5, 0), (x, Y0 - 0.5, 0.55), 0.35, M["magenta"], 16, r1=0.42)
        for k in range(9): s.sphere((x + rs.uniform(-0.3, 0.3), Y0 - 0.5 + rs.uniform(-0.3, 0.3), 0.75 + rs.uniform(0, 0.6)), 0.28, M["leaf"], 10, 6)
    # flag poles each side of the backdrop (plain colours, no national flags)
    for i, x in enumerate((-7.6, -4.6, 4.6, 7.6)): flagpole(s, x, WY + 0.4, 0, 6.2, M["white"], M["cloth"][(i * 2) % 6], 1.5, 0.9, tri=False, r=0.05, m_ball=M["gold"], rs=rs)
    s.done(C)

# ================================================================= light and sky
def light(sc):
    """the ballpark world (sky image for camera rays, flat fill for the rest) with this sky, a low warm sun and a warmer fill"""
    E.sky_png = sky_png; E.SUN = SUN; E.daylight(sc)
    ob = bpy.data.objects["sun"]; ob.data.energy = 4.2; ob.data.color = (1.0, 0.86, 0.68)
    for n in sc.world.node_tree.nodes:
        if n.type == "BACKGROUND" and not n.inputs["Color"].is_linked: n.inputs["Color"].default_value = (0.80, 0.80, 0.96, 1); n.inputs["Strength"].default_value = 0.9

def build(sc):
    light(sc); M = mats()
    files = E.crowd_cards(); cmesh = bk.card_mesh("crowdcard"); cmats = [bk.card_mat(fp, emit_k=0.4, lit_k=0.7) for fp in files]; cmesh.materials.append(cmats[0])
    crowd = bk.collection("crowd")
    zone_a(M, crowd, cmesh, cmats); zone_b(M, crowd, cmesh, cmats); zone_c(M, crowd, cmesh, cmats)
    for mm in bpy.data.materials:
        if "glow" in mm.name:
            try: mm.cycles.emission_sampling = "NONE"
            except Exception: pass

if __name__ == "__main__":
    sc = bk.reset(); build(sc); bk.setup_render(sc)
    os.makedirs("/home/user/oro/sets", exist_ok=True)
    bpy.ops.wm.save_as_mainfile(filepath="/home/user/oro/sets/pista.blend")
    print("objects", len(bpy.data.objects), "fans", len([o for o in bpy.data.objects if o.name.startswith("fan")]), "SAVED")
