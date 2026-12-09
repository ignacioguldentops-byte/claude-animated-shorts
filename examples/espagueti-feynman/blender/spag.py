# "El espagueti" (why dry spaghetti almost never breaks in two): one blend with three places (Z up, metres, floor z 0).
#  - the grandmother's Italian kitchen: x -2.4..2.4, y -3..4.2 (the camera looks towards +y): a table with a green gingham
#    cloth (top z 0.8, x -0.85..0.85, y 1.5..2.3), the cooker with the big red pot at (1.1, 3.72), majolica tiles, copper pans;
#  - the physicist's kitchen at night, at x 100: a turquoise table (top z 0.8), a blackboard, bongos, a moonlit window;
#  - the lab at x 200: the bench (top z 0.9, y 1.7..2.4) with the twisting machine (clamps at z 1.2, y 2.05).
# Loose objects placed per frame by render.py (props.mv: name -> [x, y, z, rx, ry, rz]):
#  - "mv_s00".."mv_s27": the 28 links of the hero spaghetti (each 25 mm long, along its own x);
#  - "mv_bit0".."mv_bit13": straight broken pieces; "mv_heap0..2": the heaps of pieces in the physicist's kitchen (shown at
#    [0,0,0,0,0,0]); "mv_knob" (the twisting chuck) and "mv_clr" (the sliding clamp) of the machine.
# Run: /home/user/bvenv/bin/python spag.py  ->  sets/spag.blend
import bpy, math, random, os, sys, time, shutil
import numpy as np
sys.path.insert(0, "/home/user/spag")
import bk
import libro as L
import ci as CI
import tosta as T                           # small props (jar, mug, plate, plant, chair, cabinet, table, window, pendant) and materials
from circuito_parts import MB
T0 = time.time()
bk.TEX = "/home/user/spag/tex/spag"; shutil.rmtree(bk.TEX, ignore_errors=True); os.makedirs(bk.TEX, exist_ok=True)
Ph = CI.Ph; tex = L.tex; imat = L.imat; font = L.font; ctext = L.ctext; LAT = L.LAT; PAL = L.PAL; Col = L.Col; light = L.light
GXO, LXO = 100.0, 200.0
SL, SN, SR = 0.70, 28, 0.011                # the hero spaghetti: length, links, radius (cartoon size: the heads are 0.6 m wide)
BITS = [0.30, 0.24, 0.20, 0.34, 0.16, 0.26, 0.22, 0.18, 0.35, 0.35, 0.28, 0.14, 0.21, 0.19]

def mats():
    M = T.mats()
    P = lambda k, c, **kw: M.__setitem__(k, Ph("sp_" + k, c, **kw))
    M["afloor"] = imat("sp_afloor", L.checker_png("sp_check", "#d8562a", "#f8e2b8"), 0.3, repeat=True)
    M["lfloor"] = imat("sp_lfloor", L.checker_png("sp_check3", "#ffc81a", "#fff6da", 2), 0.3, repeat=True)
    M["gingg"] = imat("sp_gingg", T.gingham_png("sp_gingg", "#17a84b"), 0.8, repeat=True)
    M["maj"] = imat("sp_maj", T.tiles_png("sp_maj", ["#1f63e6", "#ffffff", "#ffd21a", "#1f9ad6"]), 0.2, repeat=True)
    M["ltiles"] = imat("sp_ltiles", T.tiles_png("sp_ltiles", ["#ff8a1a", "#ffffff", "#ff8a1a", "#ffd21a"], 4, False), 0.25, repeat=True)
    P("spag", "#f8dc8c", rough=0.5, noise=0.04, bump=0.0, emis="#f4d078", emis_s=0.3)
    P("copper", "#e07a3a", rough=0.22, metal=1.0, noise=0.05, bump=0.0); P("wall_e", "#1f9a6a", rough=0.9, noise=0.08, nscale=3, bump=0.1, bscale=60)
    P("wall_v", "#7350e0", rough=0.9, noise=0.08, nscale=3, bump=0.1, bscale=60); P("wall_s", "#49a8f4", rough=0.9, noise=0.08, nscale=3, bump=0.1, bscale=60)
    P("wall_c", "#fff0c4", rough=0.9, noise=0.08, nscale=3, bump=0.1, bscale=60); P("sauce", "#e23a1a", rough=0.3, noise=0.1, bump=0.1, coat=0.5)
    P("water", "#7fd0ff", rough=0.08, noise=0.02, bump=0.0, coat=0.8); P("navy", "#24348a", rough=0.5, noise=0.06, bump=0.0, coat=0.2)
    P("bottle", "#1f7a3a", rough=0.1, noise=0.02, bump=0.0, coat=0.8); P("wine", "#7a1030", rough=0.12, noise=0.02, bump=0.0, coat=0.8)
    P("straw", "#e0b860", rough=0.9, noise=0.4, nscale=30, bump=0.4, bscale=80); P("garlic", "#fff6e6", rough=0.6, noise=0.05, bump=0.0)
    P("cheese", "#ffd04a", rough=0.5, noise=0.1, bump=0.1); P("flour", "#fffaf0", rough=0.95, noise=0.05, bump=0.0)
    P("salami", "#a8322a", rough=0.6, noise=0.5, nscale=40, bump=0.2); P("rubber", "#2a2a34", rough=0.7, noise=0.05, bump=0.0)
    M["screen"] = bk.emit("sp_screen", "#3fff8a", 2.0); M["led"] = bk.emit("sp_led", "#ff3a2a", 4.0); M["moon"] = bk.emit("sp_moon", "#fff6c8", 3.0)
    def coast(d, im):                                                                  # the Italian kitchen's window: sea, a village, cypresses
        for y in range(256): d.line([(0, y), (384, y)], (int(70 + y * 0.5), int(170 + y * 0.3), 255))
        d.ellipse([290, 16, 350, 76], fill="#fff27a"); [d.ellipse([x, 40 + (x % 30), x + 90, 76 + (x % 30)], fill="#ffffff") for x in (20, 170)]
        d.rectangle([0, 150, 384, 256], "#1f8ae0"); [d.line([(x, 170 + (x % 50)), (x + 30, 170 + (x % 50))], "#ffffff", 3) for x in range(10, 380, 46)]
        d.polygon([(0, 256), (0, 150), (120, 110), (210, 190), (240, 256)], fill="#4fb83a")
        for k, (x, y) in enumerate(((20, 150), (60, 132), (100, 142), (40, 186), (96, 180), (150, 190))): d.rectangle([x, y, x + 36, y + 34], PAL[(k * 5 + 1) % 12]); d.polygon([(x - 4, y), (x + 18, y - 16), (x + 40, y)], fill="#d2532a")
        for x in (150, 176, 200): d.ellipse([x, 120, x + 16, 200], fill="#1f6a3a")
        d.polygon([(300, 200), (350, 200), (340, 214), (310, 214)], fill="#ffffff"); d.polygon([(322, 200), (322, 160), (346, 196)], fill="#e2201c")
    M["coast"] = imat("sp_coast", tex("sp_coast", 384, 256, coast), 0.5, emis=1.5)
    def nview(d, im):                                                                  # the physicist's window: a night with a big moon and palms
        for y in range(256): d.line([(0, y), (384, y)], (int(30 + y * 0.25), int(30 + y * 0.2), int(110 + y * 0.4)))
        rs = random.Random(4); [d.ellipse([x, y, x + 4, y + 4], fill="#ffffff") for x, y in ((rs.randint(0, 380), rs.randint(0, 170)) for _ in range(60))]
        d.ellipse([60, 26, 150, 116], fill="#fff6c8"); d.ellipse([84, 50, 104, 70], fill="#f0e2a0"); d.ellipse([112, 80, 126, 94], fill="#f0e2a0")
        for x in (250, 320):
            d.line([(x, 256), (x + 6, 120)], "#12203a", 9)
            for a in range(7): t = math.radians(200 + a * 23); d.line([(x + 6, 120), (x + 6 + 56 * math.cos(t), 120 + 36 * math.sin(t) + 14)], "#12203a", 7)
        for k in range(8): x = k * 50 - 8; h = 40 + (k * 37) % 50; d.rectangle([x, 256 - h, x + 44, 256], "#1a2a5a"); [d.rectangle([x + 8 + j * 14, 256 - h + 10 + i * 16, x + 16 + j * 14, 256 - h + 20 + i * 16], "#ffe27a") for j in range(2) for i in range(h // 18) if (k + i + j) % 3]
    M["nview"] = imat("sp_nview", tex("sp_nview", 384, 256, nview), 0.5, emis=1.2)
    def campus(d, im):
        for y in range(256): d.line([(0, y), (384, y)], (int(110 + y * 0.4), int(190 + y * 0.2), 255))
        [d.ellipse([x, 30 + (x % 30), x + 90, 66 + (x % 30)], fill="#ffffff") for x in (30, 220)]
        d.rectangle([110, 140, 280, 256], "#f4e2b8"); d.pieslice([140, 80, 250, 200], 180, 360, fill="#8ad0c0"); [d.rectangle([118 + k * 20, 150, 128 + k * 20, 256], "#ffffff") for k in range(8)]
        d.rectangle([0, 170, 100, 256], "#e2603a"); d.rectangle([290, 160, 384, 256], "#c84a8a"); [d.rectangle([8 + (k % 4) * 22, 180 + (k // 4) * 26, 22 + (k % 4) * 22, 198 + (k // 4) * 26], "#bfe8ff") for k in range(12)]
        d.rectangle([0, 236, 384, 256], "#4fb83a")
    M["campus"] = imat("sp_campus", tex("sp_campus", 384, 256, campus), 0.5, emis=1.5)
    def scrib(d, im):                                                                  # the physicist's blackboard: bent rods and question marks
        d.rectangle([0, 0, 1024, 820], "#1f5a3c"); W = "#f6fff0"; Y = "#ffe14a"; R = "#ff7a6a"
        d.arc([80, 120, 480, 520], 200, 340, fill=W, width=12); d.line([(90, 240), (60, 300)], Y, 8); d.line([(470, 240), (500, 300)], Y, 8)
        d.arc([560, 120, 960, 520], 200, 262, fill=W, width=12); d.arc([560, 120, 960, 520], 278, 340, fill=W, width=12); d.line([(740, 90), (780, 150)], R, 10); d.line([(780, 90), (740, 150)], R, 10)
        f = font(LAT, 120); d.text((90, 520), "1 + 1 = 3", font=f, fill=W); d.text((640, 500), "¿?", font=font(LAT, 200), fill=Y)
        d.line([(80, 690), (560, 690)], R, 10); d.text((90, 700), "F = ...", font=font(LAT, 80), fill=W)
    M["scrib"] = imat("sp_scrib", tex("sp_scrib", 1024, 820, scrib), 0.8, emis=0.25)
    def wboard(d, im):                                                                 # the lab's whiteboard: twist, then bend, two pieces
        d.rectangle([0, 0, 1280, 800], "#fffdf6"); K = "#1a1a20"; B = "#1750e0"; R = "#e2201c"; G = "#17a84b"
        d.line([(80, 160), (560, 160)], "#e0a82a", 16); d.arc([230, 90, 390, 230], 300, 240, fill=B, width=10); d.polygon([(250, 96), (300, 84), (276, 130)], fill=B)
        d.arc([700, 100, 1180, 560], 200, 340, fill="#e0a82a", width=16); d.line([(700, 250), (760, 250)], R, 10); d.line([(1180, 250), (1120, 250)], R, 10)
        d.line([(120, 520), (330, 480)], "#e0a82a", 16); d.line([(380, 480), (590, 520)], "#e0a82a", 16)
        f = font(LAT, 130); d.text((250, 560), "= 2", font=f, fill=G); d.line([(700, 690), (800, 760)], G, 22); d.line([(800, 760), (960, 600)], G, 22)
        d.rectangle([6, 6, 1274, 794], outline="#c8ccd4", width=12)
    M["wboard"] = imat("sp_wboard", tex("sp_wboard", 1280, 800, wboard), 0.4, emis=0.25)
    def pbox(d, im):                                                                   # the packet of spaghetti
        d.rectangle([0, 0, 200, 420], "#1750e0"); d.rectangle([0, 0, 200, 70], "#e2201c"); d.rectangle([0, 350, 200, 420], "#17a84b")
        d.rounded_rectangle([40, 110, 160, 320], 24, fill="#fff6da"); [d.line([(56 + k * 11, 124), (56 + k * 11, 306)], "#e8b83a", 6) for k in range(9)]
        d.ellipse([70, 14, 130, 58], fill="#ffd21a")
    M["pbox"] = imat("sp_pbox", tex("sp_pbox", 200, 420, pbox), 0.5)
    def colosseo(d, im):
        d.rectangle([0, 0, 256, 320], "#ffd98a"); d.ellipse([150, 20, 220, 90], fill="#ff8a1a"); d.rounded_rectangle([20, 120, 236, 290], 30, fill="#e8b070", outline="#1a1a20", width=5)
        for r in range(3):
            for c in range(6): d.pieslice([32 + c * 34, 134 + r * 50, 60 + c * 34, 186 + r * 50], 180, 360, fill="#7a4a2a"); d.rectangle([32 + c * 34, 160 + r * 50, 60 + c * 34, 176 + r * 50], "#7a4a2a")
        d.rectangle([4, 4, 252, 316], outline="#1a1a20", width=5)
    M["colosseo"] = imat("sp_colosseo", tex("sp_colosseo", 256, 320, colosseo), 0.6, emis=0.1)
    return M

# ================================================================= small props
def rod(mb, M, a, b, r=SR): mb.cyl(a, b, r, M["spag"], 6)

def bits_flat(mb, M, rs, n, x0, x1, y0, y1, z, lmin=0.1, lmax=0.3, pile=0.0):
    """n broken pieces lying on a surface at height z"""
    for _ in range(n):
        x, y, a, l = rs.uniform(x0, x1), rs.uniform(y0, y1), rs.uniform(0, math.pi), rs.uniform(lmin, lmax); h = z + SR + rs.uniform(0, pile); dz = rs.uniform(-0.3, 0.3) * pile
        rod(mb, M, (x - l / 2 * math.cos(a), y - l / 2 * math.sin(a), h - dz), (x + l / 2 * math.cos(a), y + l / 2 * math.sin(a), h + dz))

def pasta_box(mb, M, x, y, z, yaw=0.0, lying=False):
    c, s = math.cos(yaw), math.sin(yaw); w, d, h = 0.13, 0.05, 0.34
    if lying:
        mb.rbox((x, y, z + d / 2), (h, w, d), M["blue"], 0.006)
        for k in range(7): rod(mb, M, (x + h / 2 - 0.02, y - 0.04 + k * 0.013, z + 0.02 + 0.004 * (k % 3)), (x + h / 2 + 0.3 + 0.03 * (k % 3), y - 0.07 + k * 0.024, z + SR))
    else:
        mb.rbox((x, y, z + h / 2), (w, d, h), M["blue"], 0.006)
        mb.face([(x - w / 2, y - d / 2 - 0.001, z), (x + w / 2, y - d / 2 - 0.001, z), (x + w / 2, y - d / 2 - 0.001, z + h), (x - w / 2, y - d / 2 - 0.001, z + h)], M["pbox"], uvs=[(0, 0), (1, 0), (1, 1), (0, 1)])

def pot(mb, M, x, y, z, c="red", r=0.2, h=0.3, sticks=14, rs=None):
    mb.cyl((x, y, z), (x, y, z + h), r, M[c], 20); mb.cyl((x, y, z + h), (x, y, z + h + 0.02), r + 0.012, M[c], 20); mb.cyl((x, y, z + h - 0.03), (x, y, z + h + 0.004), r - 0.016, M["water"], 18)
    for s in (-1, 1): mb.tube([(x + s * r, y, z + h - 0.1), (x + s * (r + 0.07), y, z + h - 0.1), (x + s * (r + 0.07), y, z + h - 0.03), (x + s * r, y, z + h - 0.03)], 0.014, M["black"], 6)
    for k in range(sticks):                                                            # the spaghetti stand in the pot and stick far out
        a = k / sticks * 2 * math.pi + 0.3; l = 0.06 + 0.08 * ((k * 7) % 5) / 5
        rod(mb, M, (x - 0.5 * l * math.cos(a), y - 0.5 * l * math.sin(a), z + 0.04), (x + (r * 0.75 + l) * math.cos(a) * 1.25, y + (r * 0.75 + l) * math.sin(a) * 1.25, z + 0.78 + 0.05 * (k % 3)))

def bottle(mb, M, x, y, z, c="bottle", h=0.3, r=0.04, straw=False):
    mb.cyl((x, y, z), (x, y, z + h * 0.6), r, M[c], 12); mb.cyl((x, y, z + h * 0.6), (x, y, z + h * 0.78), r, M[c], 12, r1=r * 0.35); mb.cyl((x, y, z + h * 0.78), (x, y, z + h), r * 0.35, M[c], 8); mb.cyl((x, y, z + h), (x, y, z + h + 0.02), r * 0.4, M["wood_lt"], 8)
    if straw: mb.sphere((x, y, z + h * 0.26), r * 1.5, M["straw"], 12, 8, (1, 1, 0.9))

def pans(mb, M, x0, x1, y, z, n=5, wall=1):
    """a rail of copper pans on a wall facing -y"""
    mb.cyl((x0, y - 0.05, z), (x1, y - 0.05, z), 0.012, M["black"], 6)
    for k in range(n):
        x = x0 + (k + 0.5) * (x1 - x0) / n; r = 0.1 + 0.03 * ((k * 3) % 3); mb.cyl((x, y - 0.05, z), (x, y - 0.05, z - 0.14), 0.008, M["black"], 5)
        mb.cyl((x, y - 0.07, z - 0.16 - r), (x, y - 0.02, z - 0.16 - r), r, M["copper" if k % 2 == 0 else "steel"], 18); mb.box(x - 0.012, y - 0.06, z - 0.16, x + 0.012, y - 0.03, z - 0.14 + 0.0, M["black"])

def garland(mb, M, x, y, z, kind, n=9):
    for k in range(n):
        if kind == "garlic": mb.sphere((x + 0.03 * math.sin(k * 2.4), y, z - k * 0.06), 0.04, M["garlic"], 8, 6)
        elif kind == "chili": mb.cyl((x + 0.035 * math.sin(k * 2.4), y, z - k * 0.05), (x + 0.07 * math.sin(k * 2.4), y - 0.02, z - k * 0.05 - 0.09), 0.016, M["red"], 6, r1=0.004)
        else: mb.sphere((x + 0.045 * math.sin(k * 2.0), y, z - k * 0.055), 0.04, M["red" if k % 3 else "orange"], 8, 6)
    mb.cyl((x, y, z + 0.1), (x, y, z - n * 0.055), 0.006, M["straw"], 4)

def stool(mb, M, x, y, c="purple", h=0.6):
    mb.cyl((x, y, h - 0.05), (x, y, h), 0.16, M[c], 14)
    for k in range(3): a = k * 2.094; mb.cyl((x + 0.1 * math.cos(a), y + 0.1 * math.sin(a), h - 0.05), (x + 0.17 * math.cos(a), y + 0.17 * math.sin(a), 0), 0.016, M["steel"], 6)

# ================================================================= the grandmother's Italian kitchen
def build_nonna(M, rs):
    C = bk.collection("nonna"); mb = MB("nonna"); B = Col(); X, D, H = 2.4, 4.2, 2.7
    mb.box(-X - 0.2, -3.2, -0.1, X + 0.2, D + 0.2, 0.0, M["cream"], top=M["afloor"]); mb.box(-X - 0.2, -3.2, H, X + 0.2, D + 0.2, H + 0.15, M["ceil"])
    mb.box(-X - 0.2, -3.2, 0, -X, D + 0.2, H, M["wall_e"]); mb.box(X, -3.2, 0, X + 0.2, D + 0.2, H, M["wall_e"]); mb.box(-X, D, 0, X, D + 0.2, H, M["wall_c"]); mb.box(-X, -3.2, 0, X, -3.0, H, M["wall_c"])
    for s in (-1, 1): mb.box(s * X - 0.012 * s, -3.0, 0, s * X, D, 0.1, M["wood_dk"])
    for k in range(4): mb.box(-X, 0.2 + k * 1.2, H - 0.14, X, 0.34 + k * 1.2, H, M["wood_dk"])                                            # ceiling beams
    # back wall: blue cabinets, wooden worktop, majolica tiles, the window on the coast with green shutters, the cooker, a red fridge
    T.cabinet(mb, -2.4, 0.55, 3.6, D, 0.1, 0.86, M, "blue", 5); mb.box(-2.4, 3.62, 0, 0.55, D, 0.1, M["black"]); mb.box(-2.4, 3.56, 0.86, 0.6, D, 0.9, M["wood_lt"])
    mb.face([(-2.4, D - 0.004, 0.9), (1.7, D - 0.004, 0.9), (1.7, D - 0.004, 1.62), (-2.4, D - 0.004, 1.62)], M["maj"]); mb.box(-2.4, D - 0.03, 1.62, 1.7, D, 1.66, M["wood_dk"])
    T.window(mb, -1.5, -0.3, 1.28, 2.24, D - 0.006, M, "coast", None)
    for s, xx in ((-1, -1.56), (1, -0.24)): mb.box(xx - 0.3 if s < 0 else xx, D - 0.05, 1.24, xx if s < 0 else xx + 0.3, D - 0.01, 2.28, M["green"]); [mb.box((xx - 0.28 if s < 0 else xx + 0.02), D - 0.06, 1.3 + k * 0.12, (xx - 0.02 if s < 0 else xx + 0.28), D - 0.05, 1.37 + k * 0.12, M["leaf2"]) for k in range(8)]
    mb.box(-1.6, 3.9, 1.18, -0.2, D, 1.22, M["wood"]); [T.plant(mb, -1.3 + k * 0.4, 4.02, 1.22, M, 0.42, ("leaf2", "leaf", "leaf2")[k], ("pot", "yellow", "red")[k]) for k in range(3)]
    mb.box(0.6, 3.6, 0.0, 1.6, D, 0.9, M["white"]); mb.box(0.68, 3.59, 0.18, 1.52, 3.6, 0.68, M["black"]); mb.cyl((0.72, 3.56, 0.74), (1.48, 3.56, 0.74), 0.014, M["steel"], 6)   # cooker
    for k in range(4): mb.sphere((0.76 + k * 0.22, 3.585, 0.81), 0.022, M["red"], 8, 5)
    for (bx, by) in ((0.84, 3.74), (1.36, 3.74), (0.84, 4.02), (1.36, 4.02)): mb.cyl((bx, by, 0.9), (bx, by, 0.912), 0.11, M["black"], 14)
    pot(mb, M, 1.1, 3.74, 0.912, "red")
    mb.cyl((0.84, 4.02, 0.912), (0.84, 4.02, 1.0), 0.1, M["copper"], 16); mb.cyl((0.72, 4.02, 0.98), (0.46, 3.92, 0.99), 0.012, M["black"], 6); mb.cyl((0.84, 4.02, 0.97), (0.84, 4.02, 1.002), 0.09, M["sauce"], 14)
    mb.box(0.55, 3.75, 2.0, 1.65, D, 2.1, M["copper"]); mb.box(0.8, 3.95, 2.1, 1.4, D, H, M["copper"])                                   # hood
    fx0, fx1 = 1.72, 2.36; mb.rbox(((fx0 + fx1) / 2, 3.86, 0.95), (fx1 - fx0, 0.66, 1.86), M["red"], 0.04); mb.box(fx0, 3.525, 1.22, fx1, 3.53, 1.23, M["black"])
    for z0, z1 in ((0.5, 1.1), (1.34, 1.7)): mb.cyl((fx0 + 0.08, 3.5, z0), (fx0 + 0.08, 3.5, z1), 0.016, M["steel"], 8)
    for k in range(6): mb.rbox((fx0 + 0.24 + (k % 3) * 0.15, 3.522, 1.36 + (k // 3) * 0.18), (0.07, 0.012, 0.07), M[("yellow", "green", "white", "blue", "orange", "pink")[k]], 0.004)
    mb.face([(fx0 + 0.2, 3.523, 0.5), (fx0 + 0.56, 3.523, 0.5), (fx0 + 0.56, 3.523, 0.95), (fx0 + 0.2, 3.523, 0.95)], M["colosseo"], uvs=[(0, 0), (1, 0), (1, 1), (0, 1)])
    # on the worktop: oil, wine, tomatoes, pasta jars, cheese, bread, a mortar
    bottle(mb, M, -2.15, 3.95, 0.9, "bottle", 0.34); bottle(mb, M, -1.95, 4.0, 0.9, "wine", 0.3, 0.05, True); bottle(mb, M, 0.3, 4.0, 0.9, "yellow", 0.3)
    for k in range(3):
        x = -1.72 + k * 0.17; mb.cyl((x, 3.82, 0.9), (x, 3.82, 1.16), 0.06, M["glass"], 12); mb.cyl((x, 3.82, 1.16), (x, 3.82, 1.19), 0.064, M[("red", "wood_lt", "green")[k]], 12)
        for j in range(6): rod(mb, M, (x - 0.03 + j * 0.012, 3.82 + 0.02 * math.sin(j * 2.0), 0.91), (x - 0.03 + j * 0.012, 3.82 + 0.02 * math.sin(j * 2.0), 1.13), 0.006)
    mb.cyl((-0.7, 3.84, 0.9), (-0.7, 3.84, 0.97), 0.13, M["wood"], 14, r1=0.2); [mb.sphere((-0.7 + 0.08 * math.cos(k * 1.26), 3.84 + 0.08 * math.sin(k * 1.26), 1.0 + 0.03 * (k % 2)), 0.055, M["red"], 10, 6) for k in range(5)]
    mb.box(-0.36, 3.76, 0.9, -0.1, 3.96, 0.92, M["wood"]); mb.box(-0.32, 3.8, 0.92, -0.16, 3.9, 1.0, M["cheese"]); mb.rbox((0.22, 3.78, 0.96), (0.3, 0.14, 0.12), M["wood_lt"], 0.05)
    # the wall above: copper pans, garlic, chilies, tomatoes on strings, a shelf with jars, a clock
    pans(mb, M, 0.0, 0.5, D, 2.42, 2); pans(mb, M, -2.3, -1.7, D, 2.42, 3)
    garland(mb, M, -0.12, D - 0.06, 2.3, "garlic"); garland(mb, M, 1.82, 3.48, 2.6, "chili"); garland(mb, M, 2.02, 3.48, 2.6, "tom"); garland(mb, M, 2.22, 3.48, 2.6, "garlic")
    mb.cyl((1.98, 3.49, 2.3), (1.98, 3.5, 2.3), 0.2, M["yellow"], 20) if False else None
    # the left wall: a wooden dresser with plates and jars, salami, pictures
    T.cabinet(mb, -2.4, -1.96, 1.0, 3.3, 0.1, 0.9, M, "wood", 1, face=-1); mb.box(-2.4, 1.0, 0, -1.96, 3.3, 0.1, M["black"]); mb.box(-2.4, 0.96, 0.9, -1.92, 3.34, 0.94, M["wood_lt"])
    for i in range(4): mb.box(-1.962, 1.04 + i * 0.56, 0.14, -1.95, 1.56 + i * 0.56, 0.86, M["yellow"]); mb.sphere((-1.94, 1.5 + i * 0.56, 0.52), 0.018, M["gold"], 8, 5)
    mb.cyl((-2.14, 1.4, 0.94), (-2.14, 1.4, 1.0), 0.1, M["turq"], 14, r1=0.18); [mb.sphere((-2.14 + 0.08 * math.cos(k * 1.3), 1.4 + 0.08 * math.sin(k * 1.3), 1.04), 0.055, M[("yellow", "orange", "yellow", "leaf2", "orange")[k]], 10, 6) for k in range(5)]
    bottle(mb, M, -2.2, 2.0, 0.94, "wine", 0.32, 0.055, True); bottle(mb, M, -2.1, 2.25, 0.94, "bottle", 0.3); T.plant(mb, -2.16, 2.9, 0.94, M, 0.8, "leaf2", "pot")
    for j, z in enumerate((1.4, 1.85, 2.3)):
        mb.box(-2.4, 0.8, z - 0.03, -2.12, 3.5, z, M["wood"])
        for y in (0.9, 2.15, 3.4): mb.box(-2.4, y - 0.02, z - 0.16, -2.36, y + 0.02, z - 0.03, M["wood_dk"])
        y = 0.9
        while y < 3.4:
            r = rs.rand()
            if r < 0.35: T.jar(mb, -2.25, y + 0.06, z, M, ("red", "yellow", "green", "orange", "purple", "pink", "turq")[rs.randint(7)], ("gold", "white", "red")[rs.randint(3)], 0.05, 0.1 + 0.08 * rs.rand()); y += 0.15
            elif r < 0.7: mb.cyl((-2.3, y + 0.12, z + 0.13), (-2.28, y + 0.12, z + 0.13), 0.125, M[("porc", "blue", "yellow", "red")[rs.randint(4)]], 16); mb.cyl((-2.28, y + 0.12, z + 0.13), (-2.275, y + 0.12, z + 0.13), 0.08, M[("red", "turq", "orange", "white")[rs.randint(4)]], 14); y += 0.28
            else: T.mug(mb, -2.24, y + 0.07, z, M, ("red", "blue", "yellow", "green", "pink")[rs.randint(5)]); y += 0.2
    for k in range(3): mb.cyl((-2.3, 0.3 - k * 0.22, 2.3), (-2.3, 0.3 - k * 0.22, 1.9 + 0.1 * (k % 2)), 0.05, M["salami"], 10); mb.cyl((-2.3, 0.3 - k * 0.22, 2.3), (-2.3, 0.3 - k * 0.22, 2.45), 0.005, M["straw"], 4)
    # the right wall: a green door, a rail of pans, pictures, a broom
    mb.box(X - 0.03, 1.6, 0, X, 2.5, 2.06, M["green"]); mb.box(X - 0.05, 1.54, 0, X, 1.6, 2.12, M["white"]); mb.box(X - 0.05, 2.5, 0, X, 2.56, 2.12, M["white"]); mb.box(X - 0.05, 1.54, 2.06, X, 2.56, 2.12, M["white"])
    for z0, z1 in ((0.2, 0.95), (1.1, 1.9)): mb.box(X - 0.04, 1.72, z0, X - 0.03, 2.38, z1, M["leaf2"])
    mb.sphere((X - 0.07, 1.7, 1.02), 0.03, M["gold"], 8, 5)
    for k, (y, z, m) in enumerate(((0.3, 1.2, "colosseo"), (0.85, 1.35, "poster0"), (2.8, 1.25, "poster2"), (2.8, 1.8, "poster1"), (0.3, 1.8, "cal"))): mb.face([(X - 0.004, y + 0.36, z), (X - 0.004, y, z), (X - 0.004, y, z + 0.42), (X - 0.004, y + 0.36, z + 0.42)], M[m], uvs=[(0, 0), (1, 0), (1, 1), (0, 1)])
    mb.cyl((2.3, 3.3, 0.0), (2.34, 3.4, 1.5), 0.016, M["wood_lt"], 6); mb.box(2.16, 3.22, 0.0, 2.36, 3.4, 0.24, M["yellow"])
    mb.cyl((1.9, 0.6, 0), (1.9, 0.6, 0.5), 0.2, M["straw"], 12, r1=0.26); [mb.cyl((1.9 + 0.08 * math.cos(k * 1.6), 0.6 + 0.08 * math.sin(k * 1.6), 0.3), (1.9 + 0.14 * math.cos(k * 1.6), 0.6 + 0.14 * math.sin(k * 1.6), 0.95), 0.03, M["wood_lt"], 6) for k in range(4)]
    # the clock, the lamp, the table: packet of spaghetti, tomatoes, basil, flour, cheese, garlic, a rolling pin
    mb.cyl((2.0, D - 0.03, 2.3), (2.0, D, 2.3), 0.17, M["green"], 20) if False else None
    T.pendant(mb, 0.0, 1.9, 2.2, H, M, "green")
    T.table(mb, -0.85, 0.85, 1.5, 2.3, 0.8, M, "gingg", "wood"); zt = 0.8
    pasta_box(mb, M, -0.62, 2.14, zt); pasta_box(mb, M, -0.5, 1.72, zt, 0, True)
    mb.cyl((0.6, 2.08, zt), (0.6, 2.08, zt + 0.06), 0.1, M["yellow"], 14, r1=0.16); [mb.sphere((0.6 + 0.07 * math.cos(k * 1.26), 2.08 + 0.07 * math.sin(k * 1.26), zt + 0.09 + 0.02 * (k % 2)), 0.052, M["red"], 10, 6) for k in range(5)]
    T.plant(mb, 0.3, 2.18, zt, M, 0.22, "leaf2", "pot"); mb.rbox((-0.25, 2.14, zt + 0.1), (0.16, 0.12, 0.2), M["flour"], 0.03); mb.box(-0.33, 2.079, zt + 0.06, -0.17, 2.08, zt + 0.14, M["blue"])
    mb.box(0.3, 1.62, zt, 0.62, 1.84, zt + 0.02, M["wood"]); mb.box(0.36, 1.68, zt + 0.02, 0.5, 1.78, zt + 0.1, M["cheese"]); mb.cyl((0.66, 1.6, zt + 0.03), (0.8, 1.86, zt + 0.03), 0.03, M["wood_lt"], 10)
    for k in range(3): mb.sphere((0.02 + k * 0.09, 2.2, zt + 0.035), 0.04, M["garlic"], 8, 6)
    T.chair(mb, -1.25, 1.9, M, "red", math.pi / 2); T.chair(mb, 1.25, 1.9, M, "wood", -math.pi / 2)
    mb.done(C); B.done("nonna_books", C, M["books"])
    Lc = bk.collection("nonnalights")
    for x in (-1.1, 1.1): light(Lc, "no_a", "AREA", (x, 2.0, H - 0.2), 86, (1.0, 0.96, 0.88), 1.4, 1.0, look=(x, 2.0, 0))
    light(Lc, "no_w", "AREA", (-0.9, D - 0.3, 1.8), 60, (0.85, 0.92, 1.0), 2.0, 1.2, look=(0, 0, 1.0))
    light(Lc, "no_f", "AREA", (0.4, -1.8, 2.1), 80, (1.0, 0.95, 0.85), 2.0, 1.2, look=(0, 3, 0.9))

# ================================================================= the physicist's kitchen at night
def build_genius(M, rs):
    C = bk.collection("genius"); mb = MB("genius"); B = Col(); OX = GXO; X, D, H = 2.3, 4.2, 2.7; x0, x1 = OX - X, OX + X
    mb.box(x0 - 0.2, -3.2, -0.1, x1 + 0.2, D + 0.2, 0.0, M["wood"], top=M["wfloor"]); mb.box(x0 - 0.2, -3.2, H, x1 + 0.2, D + 0.2, H + 0.15, M["ceil"])
    mb.box(x0 - 0.2, -3.2, 0, x0, D + 0.2, H, M["wall_v"]); mb.box(x1, -3.2, 0, x1 + 0.2, D + 0.2, H, M["wall_v"]); mb.box(x0, D, 0, x1, D + 0.2, H, M["navy"]); mb.box(x0, -3.2, 0, x1, -3.0, H, M["navy"])
    for s, xx in ((-1, x0), (1, x1)): mb.box(xx - (0.012 if s > 0 else 0), -3.0, 0, xx + (0.012 if s < 0 else 0), D, 0.1, M["white"])
    # back wall: yellow cabinets, a turquoise worktop, orange tiles, the night window, an orange fridge, the blackboard
    T.cabinet(mb, x0, OX + 0.7, 3.6, D, 0.1, 0.86, M, "yellow", 5, "black"); mb.box(x0, 3.62, 0, OX + 0.7, D, 0.1, M["black"]); mb.box(x0, 3.56, 0.86, OX + 0.74, D, 0.9, M["turq"])
    mb.face([(x0, D - 0.004, 0.9), (OX + 0.74, D - 0.004, 0.9), (OX + 0.74, D - 0.004, 1.3), (x0, D - 0.004, 1.3)], M["ltiles"])
    T.window(mb, OX - 1.9, OX - 0.7, 1.4, 2.3, D - 0.006, M, "nview", "gingb")
    mb.box(OX - 0.5, D - 0.04, 1.42, OX + 0.92, D, 2.52, M["wood"]); mb.face([(OX - 0.44, D - 0.045, 1.48), (OX + 0.86, D - 0.045, 1.48), (OX + 0.86, D - 0.045, 2.46), (OX - 0.44, D - 0.045, 2.46)], M["scrib"], uvs=[(0, 0), (1, 0), (1, 1), (0, 1)])
    mb.box(OX - 0.5, D - 0.12, 1.38, OX + 0.92, D, 1.42, M["wood"]); [mb.box(OX - 0.3 + k * 0.3, D - 0.1, 1.42, OX - 0.2 + k * 0.3, D - 0.03, 1.45, M[("white", "yellow", "pink")[k]]) for k in range(3)]
    fx0, fx1 = OX + 1.55, OX + 2.24; mb.rbox(((fx0 + fx1) / 2, 3.86, 0.95), (fx1 - fx0, 0.66, 1.86), M["orange"], 0.04); mb.box(fx0, 3.525, 1.22, fx1, 3.53, 1.23, M["black"]); mb.cyl((fx0 + 0.08, 3.5, 0.5), (fx0 + 0.08, 3.5, 1.1), 0.016, M["steel"], 8)
    for k in range(5): mb.face([(fx0 + 0.2 + (k % 3) * 0.15, 3.523, 1.34 + (k // 3) * 0.2), (fx0 + 0.32 + (k % 3) * 0.15, 3.523, 1.34 + (k // 3) * 0.2), (fx0 + 0.32 + (k % 3) * 0.15, 3.523, 1.5 + (k // 3) * 0.2), (fx0 + 0.2 + (k % 3) * 0.15, 3.523, 1.5 + (k // 3) * 0.2)], M[f"poster{k + 3}"], uvs=[(0, 0), (1, 0), (1, 1), (0, 1)])
    bx0, bx1 = OX + 0.82, OX + 1.5
    # things on the worktop: a pot, a toaster, a coffee maker, a radio, a pile of plates
    pot(mb, M, OX - 1.6, 3.86, 0.9, "blue", 0.16, 0.22, 10); mb.rbox((OX - 0.2, 3.86, 1.0), (0.3, 0.2, 0.2), M["red"], 0.03); mb.rbox((OX + 0.3, 3.9, 1.01), (0.34, 0.16, 0.22), M["mint"], 0.03); mb.cyl((OX + 0.22, 3.815, 1.04), (OX + 0.22, 3.82, 1.04), 0.05, M["black"], 12)
    for k in range(5): mb.cyl((OX - 0.9, 3.86, 0.9 + k * 0.018), (OX - 0.9, 3.86, 0.915 + k * 0.018), 0.13, M[("porc", "blue", "porc", "yellow", "porc")[k]], 16)
    # the left wall: the big blackboard with his sums, books on a shelf; the right wall: a door, posters, the bongos on the floor
    for k, (y, z) in enumerate(((1.0, 1.25), (1.0, 1.8), (1.6, 1.5), (2.7, 1.25), (2.7, 1.8))): mb.face([(x0 + 0.008, y, z), (x0 + 0.008, y + 0.36, z), (x0 + 0.008, y + 0.36, z + 0.42), (x0 + 0.008, y, z + 0.42)], M[("colosseo", "poster2", "cal", "poster0", "poster1")[k]], uvs=[(0, 0), (1, 0), (1, 1), (0, 1)])
    mb.box(x1 - 0.03, 1.4, 0, x1, 2.3, 2.06, M["turq"]); mb.box(x1 - 0.05, 1.34, 0, x1, 1.4, 2.12, M["white"]); mb.box(x1 - 0.05, 2.3, 0, x1, 2.36, 2.12, M["white"]); mb.box(x1 - 0.05, 1.34, 2.06, x1, 2.36, 2.12, M["white"]); mb.sphere((x1 - 0.07, 1.5, 1.02), 0.03, M["gold"], 8, 5)
    for k, (y, z, m) in enumerate(((2.7, 1.2, "poster4"), (2.7, 1.75, "poster6"), (0.5, 1.3, "poster7"), (0.5, 1.85, "poster5"))): mb.face([(x1 - 0.004, y + 0.36, z), (x1 - 0.004, y, z), (x1 - 0.004, y, z + 0.42), (x1 - 0.004, y + 0.36, z + 0.42)], M[m], uvs=[(0, 0), (1, 0), (1, 1), (0, 1)])
    mb.box(x1 - 0.3, 2.6, 2.0, x1, 3.5, 2.03, M["wood"]); yb = 2.64
    for k in range(12): w = rs.uniform(0.03, 0.06); B.box((x1 - 0.02, yb), (0, 1), (-1, 0), 0, w, 0, 0.22, 2.03, 2.03 + rs.uniform(0.2, 0.3), PAL[rs.randint(len(PAL))]); yb += w + 0.003
    for k, (bx, r, h) in enumerate(((OX + 1.55, 0.15, 0.36), (OX + 1.86, 0.19, 0.4))): mb.cyl((bx, 1.3, 0), (bx, 1.3, h), r * 0.82, M["orange"], 16, r1=r); mb.cyl((bx, 1.3, h), (bx, 1.3, h + 0.015), r + 0.01, M["cream"], 16); mb.cyl((bx, 1.3, h - 0.04), (bx, 1.3, h - 0.02), r + 0.012, M["steel"], 16)
    mb.box(OX + 1.66, 1.26, 0.16, OX + 1.74, 1.34, 0.24, M["wood_dk"])
    T.plant(mb, OX - 1.95, 0.7, 0, M, 1.5, "leaf", "yellow"); stool(mb, M, OX - 1.7, 1.7, "red", 0.5)
    # the pendant lamp, the table: a plate of spaghetti with tomato, the packet, a glass; chairs
    T.pendant(mb, OX, 2.0, 2.2, H, M, "yellow")
    T.table(mb, OX - 0.85, OX + 0.85, 1.6, 2.4, 0.8, M, "turq", "wood_lt", 0.03); zt = 0.8
    T.plate(mb, OX - 0.55, 2.16, zt, M, 0.19); rr = random.Random(5)
    for k in range(9): a0 = rr.uniform(0, 6.28); mb.tube([(OX - 0.55 + (0.03 + 0.09 * (j % 2)) * math.cos(a0 + j * 1.9), 2.16 + (0.03 + 0.09 * (j % 2)) * math.sin(a0 + j * 1.9), zt + 0.03 + 0.012 * (k % 4)) for j in range(7)], 0.012, M["spag"], 5)
    mb.sphere((OX - 0.55, 2.16, zt + 0.07), 0.07, M["sauce"], 10, 6, (1, 1, 0.5)); pasta_box(mb, M, OX + 0.62, 2.22, zt); mb.cyl((OX + 0.36, 2.26, zt), (OX + 0.36, 2.26, zt + 0.14), 0.04, M["glass"], 12)
    T.chair(mb, OX - 1.25, 2.0, M, "purple", math.pi / 2); T.chair(mb, OX + 1.25, 2.0, M, "orange", -math.pi / 2)
    mb.done(C); B.done("genius_books", C, M["books"])
    # the heaps of broken pieces: on the table, then on the floor, then everywhere
    Hc = bk.collection("heaps"); rh = random.Random(21)
    for k in range(3):
        mh = MB(f"mv_heap{k}")
        if k == 0: bits_flat(mh, M, rh, 46, OX - 0.4, OX + 0.5, 1.68, 2.3, zt, 0.08, 0.26, 0.05)
        elif k == 1: bits_flat(mh, M, rh, 90, OX - 1.1, OX + 1.2, 0.3, 1.5, 0.0, 0.1, 0.3, 0.03); bits_flat(mh, M, rh, 30, OX - 0.6, OX + 0.6, 1.66, 2.34, zt + 0.02, 0.08, 0.26, 0.08)
        else: bits_flat(mh, M, rh, 220, OX - 1.9, OX + 1.9, -0.6, 1.55, 0.0, 0.1, 0.32, 0.07); bits_flat(mh, M, rh, 40, OX - 0.7, OX + 0.7, 1.64, 2.36, zt + 0.04, 0.08, 0.26, 0.12)
        ob = mh.done(Hc); ob.hide_render = True
    Lc = bk.collection("geniuslights")
    for x in (-1.0, 1.0): light(Lc, "ge_a", "AREA", (OX + x, 2.0, H - 0.2), 85, (1.0, 0.9, 0.72), 1.4, 1.0, look=(OX + x, 2.0, 0))
    light(Lc, "ge_w", "AREA", (OX - 1.3, D - 0.3, 1.9), 55, (0.6, 0.7, 1.0), 2.0, 1.2, look=(OX, 0, 1.0))
    light(Lc, "ge_f", "AREA", (OX + 0.4, -1.8, 2.1), 75, (0.95, 0.9, 1.0), 2.0, 1.2, look=(OX, 3, 0.9))

# ================================================================= the lab
MZ, MY = 1.2, 2.05                          # the machine's axis: height and depth
def build_lab(M, rs):
    C = bk.collection("lab"); mb = MB("lab"); B = Col(); OX = LXO; X, D, H = 2.4, 4.4, 2.8; x0, x1 = OX - X, OX + X
    mb.box(x0 - 0.2, -3.2, -0.1, x1 + 0.2, D + 0.2, 0.0, M["cream"], top=M["lfloor"]); mb.box(x0 - 0.2, -3.2, H, x1 + 0.2, D + 0.2, H + 0.15, M["ceil"])
    mb.box(x0 - 0.2, -3.2, 0, x0, D + 0.2, H, M["wall_s"]); mb.box(x1, -3.2, 0, x1 + 0.2, D + 0.2, H, M["wall_s"]); mb.box(x0, D, 0, x1, D + 0.2, H, M["wall_s"]); mb.box(x0, -3.2, 0, x1, -3.0, H, M["wall_s"])
    mb.box(x0, D - 0.006, 1.0, x1, D, 1.14, M["orange"]); mb.box(x0, -3.0, 1.0, x0 + 0.006, D, 1.14, M["orange"]); mb.box(x1 - 0.006, -3.0, 1.0, x1, D, 1.14, M["orange"])
    # back wall: orange cabinets with a white top, the whiteboard, a window on the campus, shelves of coloured boxes and pasta jars
    T.cabinet(mb, x0, x1, 3.8, D, 0.1, 0.88, M, "orange", 8, "steel"); mb.box(x0, 3.82, 0, x1, D, 0.1, M["black"]); mb.box(x0, 3.76, 0.88, x1, D, 0.92, M["white"])
    mb.box(OX - 1.9, D - 0.03, 1.26, OX - 0.2, D, 2.34, M["steel"]); mb.face([(OX - 1.86, D - 0.034, 1.3), (OX - 0.24, D - 0.034, 1.3), (OX - 0.24, D - 0.034, 2.3), (OX - 1.86, D - 0.034, 2.3)], M["wboard"], uvs=[(0, 0), (1, 0), (1, 1), (0, 1)])
    mb.box(OX - 1.9, D - 0.1, 1.22, OX - 0.2, D, 1.26, M["steel"]); [mb.cyl((OX - 1.6 + k * 0.16, D - 0.06, 1.275), (OX - 1.5 + k * 0.16, D - 0.06, 1.275), 0.012, M[("red", "blue", "green", "black")[k]], 6) for k in range(4)]
    T.window(mb, OX + 0.3, OX + 1.5, 1.36, 2.3, D - 0.006, M, "campus", None)
    for z in (1.45, 1.95):
        mb.box(OX + 1.62, D - 0.3, z - 0.03, x1, D, z, M["white"]); xx = OX + 1.66
        while xx < x1 - 0.14:
            w = rs.uniform(0.1, 0.18); h = rs.uniform(0.14, 0.3); mb.rbox((xx + w / 2, D - 0.16, z + h / 2), (w, 0.22, h), M[("red", "yellow", "turq", "purple", "green", "pink", "blue")[rs.randint(7)]], 0.01); xx += w + 0.02
    # on the back bench: an oscilloscope, a laptop, jars of pasta, a microscope, a 3D printer box
    mb.rbox((OX - 1.9, 3.98, 1.08), (0.4, 0.3, 0.32), M["turq"], 0.02); mb.box(OX - 2.04, 3.826, 1.0, OX - 1.8, 3.83, 1.18, M["screen"]); [mb.sphere((OX - 1.76, 3.82, 1.02 + k * 0.06), 0.014, M[("red", "yellow", "white")[k]], 6, 4) for k in range(3)]
    mb.box(OX - 1.3, 3.86, 0.92, OX - 0.9, 4.12, 0.94, M["steel"]); mb.box(OX - 1.3, 4.11, 0.94, OX - 0.9, 4.13, 1.2, M["steel"]); mb.box(OX - 1.27, 4.105, 0.96, OX - 0.93, 4.11, 1.18, M["screen"])
    for k in range(4):
        x = OX - 0.5 + k * 0.2; mb.cyl((x, 3.96, 0.92), (x, 3.96, 1.2), 0.07, M["glass"], 12); mb.cyl((x, 3.96, 1.2), (x, 3.96, 1.23), 0.074, M[("red", "blue", "green", "yellow")[k]], 12)
        for j in range(7): rod(mb, M, (x - 0.036 + j * 0.012, 3.96 + 0.025 * math.sin(j * 2.0), 0.93), (x - 0.036 + j * 0.012, 3.96 + 0.025 * math.sin(j * 2.0), 1.17), 0.006)
    mb.rbox((OX + 0.75, 4.0, 1.14), (0.44, 0.4, 0.44), M["purple"], 0.03); mb.box(OX + 0.6, 3.795, 1.0, OX + 0.9, 3.8, 1.3, M["glass"]); T.plant(mb, OX + 1.35, 4.05, 0.92, M, 0.7, "leaf2", "yellow")
    mb.rbox((OX + 1.95, 4.0, 1.02), (0.5, 0.36, 0.2), M["white"], 0.02); [pasta_box(mb, M, OX + 1.8 + k * 0.15, 3.98, 1.12) for k in range(3)]
    # the walls: posters, a red extinguisher, a first-aid box, a coat rack with coloured coats, a cart with boxes
    for k, (y, z) in enumerate(((0.6, 1.3), (0.6, 1.85), (2.6, 1.3), (2.6, 1.85))): mb.face([(x0 + 0.008, y, z), (x0 + 0.008, y + 0.36, z), (x0 + 0.008, y + 0.36, z + 0.42), (x0 + 0.008, y, z + 0.42)], M[f"poster{(k * 3 + 1) % 8}"], uvs=[(0, 0), (1, 0), (1, 1), (0, 1)])
    for k, (y, z) in enumerate(((0.6, 1.3), (0.6, 1.85), (2.7, 1.5))): mb.face([(x1 - 0.008, y + 0.36, z), (x1 - 0.008, y, z), (x1 - 0.008, y, z + 0.42), (x1 - 0.008, y + 0.36, z + 0.42)], M[f"poster{(k * 3 + 2) % 8}"], uvs=[(0, 0), (1, 0), (1, 1), (0, 1)])
    mb.cyl((x1 - 0.14, 3.4, 0.2), (x1 - 0.14, 3.4, 0.7), 0.08, M["red"], 12); mb.cyl((x1 - 0.14, 3.4, 0.7), (x1 - 0.14, 3.4, 0.8), 0.03, M["black"], 8)
    mb.rbox((x0 + 0.06, 1.6, 1.6), (0.1, 0.4, 0.3), M["white"], 0.02); mb.box(x0 + 0.112, 1.56, 1.52, x0 + 0.114, 1.64, 1.68, M["red"]); mb.box(x0 + 0.112, 1.5, 1.57, x0 + 0.114, 1.7, 1.63, M["red"])
    for k, c in enumerate(("yellow", "pink", "turq")): mb.sphere((x0 + 0.1, 3.0 + k * 0.22, 1.86), 0.03, M["steel"], 6, 4); mb.rbox((x0 + 0.1, 3.0 + k * 0.22, 1.4), (0.1, 0.18, 0.9), M[c], 0.04)
    cx, cy = OX + 1.75, 1.3; mb.box(cx - 0.3, cy - 0.22, 0.14, cx + 0.3, cy + 0.22, 0.18, M["steel"]); mb.box(cx - 0.3, cy - 0.22, 0.6, cx + 0.3, cy + 0.22, 0.64, M["steel"])
    for a, b in ((-0.28, -0.2), (0.28, -0.2), (-0.28, 0.2), (0.28, 0.2)): mb.cyl((cx + a, cy + b, 0.08), (cx + a, cy + b, 0.9), 0.014, M["steel"], 6); mb.sphere((cx + a, cy + b, 0.04), 0.04, M["rubber"], 8, 5)
    for k in range(4): mb.rbox((cx - 0.16 + (k % 2) * 0.3, cy, 0.3 + (k // 2) * 0.46), (0.26, 0.3, 0.22), M[("red", "yellow", "turq", "pink")[k]], 0.01)
    # the high-speed camera on a tripod, pointing at the machine
    tx, ty = OX - 1.55, 1.25
    for k in range(3): a = k * 2.094 + 0.5; mb.cyl((tx, ty, 1.12), (tx + 0.42 * math.cos(a), ty + 0.42 * math.sin(a), 0), 0.018, M["black"], 6)
    mb.rbox((tx, ty, 1.24), (0.3, 0.2, 0.2), M["black"], 0.02); mb.cyl((tx + 0.12, ty + 0.1, 1.24), (tx + 0.3, ty + 0.25, 1.22), 0.07, M["rubber"], 14); mb.cyl((tx + 0.3, ty + 0.25, 1.22), (tx + 0.31, ty + 0.26, 1.22), 0.06, M["glass"], 14); mb.sphere((tx - 0.1, ty - 0.11, 1.3), 0.016, M["led"], 6, 4)
    stool(mb, M, OX - 1.45, 2.9, "purple", 0.62); stool(mb, M, OX + 1.35, 2.2, "turq", 0.62)
    for x in (-1.1, 1.1): mb.box(OX + x - 0.5, 1.4, H - 0.08, OX + x + 0.5, 2.6, H - 0.02, M["white"]); mb.box(OX + x - 0.45, 1.45, H - 0.085, OX + x + 0.45, 2.55, H - 0.08, M["lamp"])
    # the bench and the machine: a base plate, a rail, the left tower with the motor (the chuck is mv_knob), the scale
    mb.box(OX - 1.0, 1.7, 0.84, OX + 1.0, 2.4, 0.9, M["white"]); mb.box(OX - 0.94, 1.76, 0.1, OX + 0.94, 2.34, 0.84, M["purple"]); mb.box(OX - 0.96, 1.74, 0.0, OX + 0.96, 2.36, 0.1, M["black"])
    for i in range(4): mb.box(OX - 0.9 + i * 0.46, 1.752, 0.16, OX - 0.5 + i * 0.46, 1.76, 0.78, M["pink"]); mb.sphere((OX - 0.56 + i * 0.46, 1.74, 0.47), 0.018, M["steel"], 8, 5)
    mb.rbox((OX, MY, 0.915), (1.3, 0.34, 0.03), M["navy"], 0.01); mb.cyl((OX - 0.6, MY, 0.96), (OX + 0.6, MY, 0.96), 0.016, M["steel"], 8)
    for k in range(13): mb.box(OX - 0.6 + k * 0.1 - 0.002, MY - 0.165, 0.93, OX - 0.6 + k * 0.1 + 0.002, MY - 0.11 - 0.02 * (k % 2), 0.932, M["white"])
    lx = OX - 0.35; mb.rbox((lx - 0.1, MY, 1.08), (0.12, 0.2, 0.3), M["turq"], 0.02); mb.cyl((lx - 0.3, MY, MZ), (lx - 0.03, MY, MZ), 0.07, M["orange"], 16); mb.cyl((lx - 0.33, MY, MZ), (lx - 0.3, MY, MZ), 0.05, M["black"], 12)
    mb.tube([(lx - 0.33, MY, MZ), (lx - 0.45, MY + 0.05, MZ - 0.1), (lx - 0.5, MY + 0.1, 0.94)], 0.008, M["red"], 5); mb.sphere((lx - 0.1, MY - 0.105, 1.16), 0.014, M["led"], 6, 4)
    mb.rbox((OX + 0.7, 1.92, 0.97), (0.22, 0.16, 0.1), M["yellow"], 0.015); mb.sphere((OX + 0.66, 1.9, 1.03), 0.018, M["red"], 8, 5); mb.sphere((OX + 0.74, 1.9, 1.03), 0.018, M["green"], 8, 5)
    pasta_box(mb, M, OX - 0.78, 2.24, 0.9); bits_flat(mb, M, random.Random(3), 7, OX + 0.5, OX + 0.9, 2.16, 2.34, 0.9, 0.1, 0.2, 0.0)
    mb.done(C); B.done("lab_books", C, M["books"])
    Lc = bk.collection("lablights")
    for x in (-1.1, 1.1): light(Lc, "la_a", "AREA", (OX + x, 2.0, H - 0.25), 100, (0.96, 0.98, 1.0), 1.4, 1.0, look=(OX + x, 2.0, 0))
    light(Lc, "la_w", "AREA", (OX + 0.9, D - 0.3, 1.9), 55, (0.9, 0.95, 1.0), 2.0, 1.2, look=(OX, 0, 1.0))
    light(Lc, "la_f", "AREA", (OX + 0.4, -1.8, 2.1), 85, (1.0, 0.96, 0.9), 2.0, 1.2, look=(OX, 3, 0.9))

def movers(M):
    """the hero spaghetti's links, the loose pieces and the machine's moving parts (all centred on their own origin)"""
    Tc = bk.collection("movers"); obs = []
    for k in range(SN):
        m = MB(f"mv_s{k:02d}"); l = SL / SN; m.cyl((-l * 0.56, 0, 0), (l * 0.56, 0, 0), SR, M["spag"], 10); m.sphere((-l / 2, 0, 0), SR, M["spag"], 10, 6); obs.append(m.done(Tc))
    for k, l in enumerate(BITS):
        m = MB(f"mv_bit{k}"); m.cyl((-l / 2, 0, 0), (l / 2, 0, 0), SR, M["spag"], 10); obs.append(m.done(Tc))
    m = MB("mv_knob")                                                                  # the chuck that twists: axis x, a white mark to see it turn
    m.cyl((-0.03, 0, 0), (0.0, 0, 0), 0.085, M["yellow"], 20); m.cyl((0.0, 0, 0), (0.035, 0, 0), 0.04, M["steel"], 14); m.box(-0.031, -0.012, 0.02, 0.001, 0.012, 0.086, M["red"])
    m.box(-0.026, -0.014, 0.05, -0.004, 0.014, 0.15, M["red"]); m.sphere((-0.015, 0, 0.16), 0.034, M["red"], 12, 8)                 # a crank handle: the turn reads from the front
    for k in range(8): a = k * math.pi / 4; m.box(-0.032, 0.07 * math.cos(a) - 0.006, 0.07 * math.sin(a) - 0.006, -0.03, 0.07 * math.cos(a) + 0.006, 0.07 * math.sin(a) + 0.006, M["black"])
    obs.append(m.done(Tc))
    m = MB("mv_clr")                                                                   # the sliding clamp: origin on the axis, the tower below it
    m.rbox((0.1, 0, -0.12), (0.12, 0.2, 0.3), M["pink"], 0.02); m.cyl((0.0, 0, 0), (0.05, 0, 0), 0.04, M["steel"], 14); m.cyl((0.05, 0, 0), (0.2, 0, 0), 0.06, M["blue"], 16); m.box(0.04, -0.12, -0.265, 0.16, 0.12, -0.24, M["steel"])
    obs.append(m.done(Tc))
    for ob in obs: ob.location = (0, 0, -5); ob.hide_render = True

def build():
    sc = bk.reset(); bk.setup_render(sc, samples=6)
    rs = np.random.RandomState(11); random.seed(11)
    M = mats(); CI.light(sc); print("mats", round(time.time() - T0, 1))
    build_nonna(M, rs); print("nonna", round(time.time() - T0, 1))
    build_genius(M, rs); print("genius", round(time.time() - T0, 1))
    build_lab(M, rs); print("lab", round(time.time() - T0, 1))
    movers(M)
    sc.frame_set(1); bpy.context.preferences.filepaths.save_version = 0
    bpy.ops.wm.save_as_mainfile(filepath="/home/user/spag/sets/spag.blend", compress=True)
    print("SAVED", round(time.time() - T0, 1), "s")

if __name__ == "__main__":
    build()
