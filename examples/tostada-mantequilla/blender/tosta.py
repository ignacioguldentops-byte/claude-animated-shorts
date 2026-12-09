# "La tostada" (why toast lands butter side down): one blend with four places (Z up, metres, floor z 0).
#  - Paco's kitchen: x -2.4..2.4, y 0..5 (the camera looks towards +y): the breakfast table (top z 0.76, x -0.75..0.75,
#    y 1.45..2.25) with a red gingham cloth, cabinets, cooker, sink, window, fridge, shelves, a door;
#  - the physicist's study at x 100: blackboard with the toast sums, a window on London, a desk with piles of toast;
#  - the classroom at x 200: chalkboard with the tally, a long bench (top z 0.6, y 3.5..3.9), desks, toast on the floor;
#  - the garden at x 300: a lawn, the house front, fences, trees and the 3 m table (top z 3.0) with a tower behind it.
# "mv_toast0".."mv_toast4" are loose slices of toast (butter on +z) placed per frame by render.py (props.mv).
# Run: /home/user/bvenv/bin/python tosta.py  ->  sets/tosta.blend
import bpy, math, random, os, sys, time, shutil
import numpy as np
from mathutils import Vector
sys.path.insert(0, "/home/user/tosta")
import bk
from bk import hexc
import libro as L
import ci as CI
CI.SUN = Vector((0.30, -0.62, 0.72)).normalized()
CI.HAZE = (0.78, 0.84, 0.96, 1)
from circuito_parts import MB
from PIL import Image, ImageDraw, ImageFilter
T0 = time.time()
bk.TEX = "/home/user/tosta/tex/tosta"; shutil.rmtree(bk.TEX, ignore_errors=True); os.makedirs(bk.TEX, exist_ok=True)
Ph = CI.Ph; tex = L.tex; imat = L.imat; font = L.font; ctext = L.ctext; LAT = L.LAT; PAL = L.PAL; Col = L.Col; light = L.light
SXO, CXO, GXO = 100.0, 200.0, 300.0
TW = 0.30                                  # the slice of toast: width (cartoon size, the heads are 0.6 m wide)

def toast_outline(s=1.0):
    """the outline of a slice of bread (x right, y up), counter-clockwise from the bottom left"""
    a = 0.092; pts = [(-a + 0.012, -0.105), (a - 0.012, -0.105), (a, -0.093), (a, 0.02)]
    for k in range(1, 6): t = -math.pi / 2 + k * math.pi / 6; pts.append((a + 0.004 + 0.022 * math.cos(t), 0.046 + 0.026 * math.sin(t)))
    for k in range(0, 9): t = math.radians(22 + k * 17); pts.append((0.104 * math.cos(t), 0.066 + 0.045 * math.sin(t)))
    for k in range(5, 0, -1): t = -math.pi / 2 + k * math.pi / 6; pts.append((-(a + 0.004 + 0.022 * math.cos(t)), 0.046 + 0.026 * math.sin(t)))
    pts += [(-a, 0.02), (-a, -0.093)]
    return [(x * s, y * s) for x, y in pts]
OUTL = toast_outline(TW / 0.208)

def toast_png(name, butter):
    N = 512; im = Image.new("RGB", (N, N), "#8a4614"); d = ImageDraw.Draw(im)
    P = lambda k: [(N / 2 + x / (TW * 1.2) * N * k, N / 2 - y / (TW * 1.2) * N * k) for x, y in OUTL]
    d.polygon(P(0.92), fill="#cf7e22"); d.polygon(P(0.8), fill="#dc9030")
    g = bk.fbm(N, N, 5, seed=5 if butter else 9, base=24); a = np.asarray(im).astype(np.float32) / 255
    a *= (0.86 + 0.28 * g)[..., None]
    if not butter:
        yy, xx = np.mgrid[0:N, 0:N] / N; r = np.hypot(xx - 0.5, yy - 0.52); k = np.clip(1 - r / 0.36, 0, 1)[..., None] * (0.5 + 0.5 * bk.fbm(N, N, 4, seed=2, base=6))[..., None]
        a = a * (1 - 0.5 * k) + np.array([0.48, 0.24, 0.07]) * 0.5 * k
    im = Image.fromarray(np.clip(a * 255, 0, 255).astype(np.uint8)); d = ImageDraw.Draw(im)
    if butter:
        rs = random.Random(3); blob = []
        for k in range(40): t = k / 40 * 2 * math.pi; r = 172 + 20 * math.sin(3 * t + 1) + 12 * math.sin(7 * t) + rs.uniform(-5, 5); blob.append((N / 2 + r * math.cos(t), N / 2 - 4 + r * 1.04 * math.sin(t)))
        d.polygon(blob, fill="#ffdc00"); d.line(blob + blob[:1], fill="#f09a00", width=9)
        for k in range(5): x = 150 + k * 52; d.arc([x - 60, 170 + (k % 2) * 40, x + 60, 330 + (k % 2) * 40], 200, 320, fill="#fff7b0", width=12)
        d.rounded_rectangle([300, 190, 372, 250], 10, fill="#fff06a", outline="#f0b000", width=5); d.ellipse([176, 300, 214, 330], fill="#fff8c0")
        im = im.filter(ImageFilter.GaussianBlur(1.2))
    p = f"{bk.TEX}/{name}.png"; im.save(p); return p

def gingham_png(name, c):
    N = 512; y, x = np.mgrid[0:N, 0:N]; a = ((x // 32) % 2).astype(np.float32); b = ((y // 32) % 2).astype(np.float32); k = (a + b)[..., None] / 2
    col = np.array(hexc("#ffffff")[:3]) ** (1 / 2.2) * (1 - k) + np.array(hexc(c)[:3]) ** (1 / 2.2) * k
    col *= (0.94 + 0.1 * bk.fbm(N, N, 3, seed=1, base=64))[..., None]
    p = f"{bk.TEX}/{name}.png"; Image.fromarray(np.clip(col * 255, 0, 255).astype(np.uint8)).save(p); return p

def tiles_png(name, cols, n=4, deco=True):
    N = 512; im = Image.new("RGB", (N, N), "#f4ead6"); d = ImageDraw.Draw(im); s = N // n
    for j in range(n):
        for i in range(n):
            c = cols[(i + j * 2) % len(cols)]; d.rectangle([i * s + 3, j * s + 3, (i + 1) * s - 3, (j + 1) * s - 3], fill=c)
            if deco and (i + j) % 2 == 0: d.regular_polygon(((i + 0.5) * s, (j + 0.5) * s, s * 0.3), 4, rotation=45, fill="#ffffff"); d.ellipse([(i + 0.5) * s - 10, (j + 0.5) * s - 10, (i + 0.5) * s + 10, (j + 0.5) * s + 10], fill=cols[(i + j * 2 + 1) % len(cols)])
    p = f"{bk.TEX}/{name}.png"; im.save(p); return p

def mats():
    M = {}
    P = lambda k, c, **kw: M.__setitem__(k, Ph("ts_" + k, c, **kw))
    M["kfloor"] = imat("ts_kfloor", L.checker_png("ts_check", "#1f55d8", "#fbf0d8"), 0.3, repeat=True)
    M["wfloor"] = imat("ts_wfloor", L.planks_png("ts_planks", (0.86, 0.58, 0.30), (0.60, 0.34, 0.15)), 0.4, repeat=True)
    M["cfloor"] = imat("ts_cfloor", L.checker_png("ts_check2", "#12a090", "#f6ecd0", 2), 0.35, repeat=True)
    M["ging"] = imat("ts_ging", gingham_png("ts_ging", "#e3262a"), 0.8, repeat=True)
    M["gingb"] = imat("ts_gingb", gingham_png("ts_gingb", "#1f63e6"), 0.8, repeat=True)
    M["ktiles"] = imat("ts_ktiles", tiles_png("ts_ktiles", ["#ffcf1a", "#1f9ad6", "#ffcf1a", "#f5701a"]), 0.2, repeat=True)
    M["toast_b"] = imat("ts_toastb", toast_png("ts_toastb", True), 0.5)
    M["toast_p"] = imat("ts_toastp", toast_png("ts_toastp", False), 0.85)
    P("butter2", "#ffe600", rough=0.22, noise=0.03, bump=0.0, coat=0.7, emis="#ffe000", emis_s=0.55); P("crust", "#8a4614", rough=0.85, noise=0.3, nscale=30, bump=0.4, bscale=90)
    P("wood", "#9a5426", rough=0.5, noise=0.35, nscale=5, bump=0.2, bscale=24, coat=0.25); P("wood_dk", "#55301a", rough=0.5, noise=0.35, nscale=5, bump=0.2, bscale=24, coat=0.25)
    P("wood_lt", "#e0aa62", rough=0.5, noise=0.3, nscale=5, bump=0.15, bscale=24, coat=0.2)
    P("wall_y", "#ffcf4a", rough=0.9, noise=0.08, nscale=3, bump=0.1, bscale=60); P("wall_g", "#2f7a52", rough=0.9, noise=0.1, nscale=3, bump=0.1, bscale=60)
    P("wall_b", "#8ad0f4", rough=0.9, noise=0.08, nscale=3, bump=0.1, bscale=60); P("wall_o", "#ff9a3a", rough=0.9, noise=0.08, nscale=3, bump=0.1, bscale=60)
    P("wall_p", "#f48ab0", rough=0.9, noise=0.08, nscale=3, bump=0.1, bscale=60); P("ceil", "#fbf2dc", rough=0.9, noise=0.06, bump=0.05)
    P("cream", "#fbf0d2", rough=0.7, noise=0.06, bump=0.03); P("white", "#fbfaf4", rough=0.45, noise=0.03, bump=0.0)
    P("red", "#e2201c", rough=0.35, noise=0.05, bump=0.0, coat=0.4); P("coral", "#f2543c", rough=0.4, noise=0.06, bump=0.0, coat=0.35)
    P("blue", "#1750e0", rough=0.35, noise=0.05, bump=0.0, coat=0.4); P("turq", "#12b4b0", rough=0.4, noise=0.06, bump=0.0, coat=0.35)
    P("mint", "#7fe0c0", rough=0.3, noise=0.04, bump=0.0, coat=0.5); P("yellow", "#ffcf1a", rough=0.4, noise=0.05, bump=0.0, coat=0.3)
    P("orange", "#ff8a1a", rough=0.45, noise=0.08, bump=0.05, coat=0.2); P("green", "#1fa84e", rough=0.5, noise=0.1, bump=0.05, coat=0.2)
    P("purple", "#7a3fd6", rough=0.45, noise=0.06, bump=0.0, coat=0.3); P("pink", "#ff7fb4", rough=0.5, noise=0.06, bump=0.0, coat=0.2)
    P("black", "#1a1a20", rough=0.35, noise=0.05, bump=0.0); P("steel", "#c8ccd4", rough=0.25, metal=1.0, noise=0.05, bump=0.0); P("gold", "#f0b830", rough=0.22, metal=1.0, noise=0.05, bump=0.0)
    P("porc", "#ffffff", rough=0.12, noise=0.02, bump=0.0, coat=0.6); P("butter", "#ffd83a", rough=0.3, noise=0.05, bump=0.0, coat=0.5)
    P("glass", "#bfe8ff", rough=0.08, noise=0.02, bump=0.0, coat=0.8); P("juice", "#ff9a10", rough=0.15, noise=0.03, bump=0.0, coat=0.7)
    P("leaf", "#2f9a3e", rough=0.7, noise=0.4, nscale=8, bump=0.4, bscale=14); P("leaf2", "#5fc23a", rough=0.7, noise=0.4, nscale=8, bump=0.4, bscale=14)
    P("pot", "#c05a30", rough=0.7, noise=0.2, bump=0.1); P("paper", "#fffdf2", rough=0.8, noise=0.05, bump=0.0)
    P("lawn", "#4fb83a", rough=0.95, noise=0.5, nscale=3.0, bump=0.5, bscale=60); P("soil", "#6a3e22", rough=0.95, noise=0.4, nscale=20, bump=0.5, bscale=60)
    P("roof", "#d2532a", rough=0.6, noise=0.3, nscale=10, bump=0.3, bscale=30); P("stone", "#d8c8b0", rough=0.85, noise=0.3, nscale=6, bump=0.25, bscale=40)
    P("hill", "#3f9a4a", rough=0.9, noise=0.4, nscale=0.4, bump=0.3, bscale=1.5); P("board", "#1f5a3c", rough=0.8, noise=0.15, nscale=10, bump=0.05)
    M["lamp"] = bk.emit("ts_lamp", "#fff0c8", 6.0); M["books"] = L.tint_mat("ts_books")
    def view(d, im):                                                                   # the kitchen window: a sunny garden
        for y in range(256): d.line([(0, y), (384, y)], (int(90 + y * 0.45), int(180 + y * 0.25), 255))
        d.ellipse([280, 20, 340, 80], fill="#fff27a"); [d.ellipse([x, 60 + (x % 30), x + 90, 100 + (x % 30)], fill="#ffffff") for x in (20, 150)]
        d.ellipse([-80, 150, 220, 380], fill="#4fb83a"); d.ellipse([150, 170, 470, 400], fill="#3aa04a"); d.rectangle([230, 120, 320, 200], "#ff9a3a"); d.polygon([(220, 122), (275, 84), (330, 122)], fill="#d2532a")
        [d.ellipse([60 + k * 44, 200 + (k % 2) * 16, 84 + k * 44, 224 + (k % 2) * 16], fill=PAL[(k * 5) % 12]) for k in range(7)]
    M["view"] = imat("ts_view", tex("ts_view", 384, 256, view), 0.5, emis=1.5)
    def london(d, im):
        for y in range(300): d.line([(0, y), (320, y)], (int(150 + y * 0.3), int(200 + y * 0.15), 255))
        [d.ellipse([x, 30 + (x % 40), x + 110, 80 + (x % 40)], fill="#ffffff") for x in (10, 170)]
        d.rectangle([120, 70, 164, 300], "#d8a84a"); d.polygon([(116, 70), (142, 14), (168, 70)], fill="#3a4a5a"); d.ellipse([126, 84, 158, 116], fill="#ffffff", outline="#1a1a20", width=3); d.line([(142, 100), (142, 88)], "#1a1a20", 3); d.line([(142, 100), (151, 104)], "#1a1a20", 3)
        rs = random.Random(8)
        for k in range(9): x = k * 38 - 6; h = rs.randint(40, 120); d.rectangle([x, 300 - h, x + 34, 300], PAL[rs.randint(0, 11)]) if not 100 < x < 170 else None
        d.rounded_rectangle([190, 236, 300, 290], 8, fill="#e2201c"); [d.rectangle([198 + j * 26, 244, 216 + j * 26, 258], "#fff7c0") for j in range(4)]
    M["london"] = imat("ts_london", tex("ts_london", 320, 300, london), 0.5, emis=1.5)
    def sums(d, im):                                                                   # the physicist's blackboard
        d.rectangle([0, 0, 1024, 720], "#1f5a3c"); W = "#f6fff0"; Y = "#ffe14a"
        d.line([(120, 300), (470, 300)], W, 10); d.line([(150, 300), (150, 620)], W, 10); d.line([(440, 300), (440, 620)], W, 10); d.line([(60, 620), (980, 620)], W, 8)
        for k, (x, y, a) in enumerate([(500, 270, 0), (570, 330, 40), (620, 420, 95), (640, 520, 150), (640, 596, 180)]):
            c, s = math.cos(math.radians(a)), math.sin(math.radians(a)); p = [(x - 46 * c, y - 46 * s), (x + 46 * c, y + 46 * s)]; d.line(p, W, 12); d.line([(p[0][0] + 9 * s, p[0][1] - 9 * c), (p[1][0] + 9 * s, p[1][1] - 9 * c)], Y, 8)
        d.arc([520, 300, 800, 580], 280, 80, fill=Y, width=8); d.polygon([(700, 590), (668, 566), (676, 610)], fill=Y)
        f = font(LAT, 64); d.text((560, 60), "h = 75 cm", font=f, fill=W); d.text((560, 150), "ω t ≈ 180°", font=f, fill=Y); d.text((70, 60), "½ g t²", font=f, fill=W); d.text((70, 150), "t = 0,39 s", font=f, fill=W)
        d.text((800, 420), "½", font=font(LAT, 150), fill=Y); d.line([(880, 300), (880, 620)], W, 5); d.text((895, 330), "h", font=f, fill=W)
    M["sums"] = imat("ts_sums", tex("ts_sums", 1024, 720, sums), 0.8, emis=0.25)
    def tally(d, im):                                                                  # the classroom's chalkboard
        d.rectangle([0, 0, 1280, 512], "#1f5a3c"); W = "#f6fff0"; Y = "#ffe14a"; rs = random.Random(2)
        for r in range(4):
            for g in range(13):
                x = 60 + g * 62; y = 60 + r * 108
                for k in range(4): d.line([(x + k * 10 + rs.randint(-2, 2), y), (x + k * 10 + rs.randint(-2, 2), y + 70)], W, 5)
                d.line([(x - 8, y + 60), (x + 44, y + 10)], Y if r < 3 else W, 5)
        d.rounded_rectangle([900, 60, 1220, 300], 30, outline=W, width=8); d.rounded_rectangle([930, 90, 1190, 270], 22, fill="#e2a23e"); d.ellipse([980, 120, 1140, 240], fill=Y)
        d.line([(1060, 320), (1060, 440)], W, 10); d.polygon([(1060, 470), (1030, 420), (1090, 420)], fill=W)
    M["tally"] = imat("ts_tally", tex("ts_tally", 1280, 512, tally), 0.8, emis=0.25)
    def abc(d, im):
        for k, ch in enumerate("ABCDEFGHIJKL"): d.rectangle([k * 100, 0, k * 100 + 100, 120], PAL[(k * 5) % 12]); ctext(d, (k * 100 + 50, 60), ch, font(LAT, 84), "#ffffff", 4, "#1a1a20")
    M["abc"] = imat("ts_abc", tex("ts_abc", 1200, 120, abc), 0.6, emis=0.2)
    def ruler(d, im):
        d.rectangle([0, 0, 128, 1536], "#ffd21a")
        for k in range(30): y = 1536 - k * 51.2; d.rectangle([0, y - 51.2, 128, y], "#e2201c" if k % 2 else "#ffffff"); 
        for k in range(1, 4): ctext(d, (64, 1536 - k * 512 + 40), f"{k} m", font(LAT, 46), "#1a1a20", 4, "#ffffff")
    M["ruler"] = imat("ts_ruler", tex("ts_ruler", 128, 1536, ruler), 0.5, emis=0.15)
    def poster(k):
        def f(d, im):
            cs = [PAL[(k * 3 + j) % len(PAL)] for j in range(4)]; d.rectangle([0, 0, 256, 320], "#fffdf2" if k % 2 else cs[0])
            if k % 4 == 0: d.ellipse([60, 60, 196, 196], fill="#ffd21a"); [d.line([(128, 128), (128 + 110 * math.cos(a), 128 + 110 * math.sin(a))], "#ffd21a", 8) for a in np.arange(0, 6.28, 0.52)]; d.rectangle([0, 250, 256, 320], "#4fb83a")
            elif k % 4 == 1: d.polygon([(40, 200), (128, 90), (216, 200)], fill=cs[1]); d.rectangle([64, 200, 192, 290], cs[2]); d.rectangle([110, 230, 146, 290], cs[3])
            elif k % 4 == 2: d.ellipse([50, 110, 130, 220], fill=cs[1]); d.ellipse([110, 70, 210, 180], fill=cs[2]); d.line([(128, 220), (128, 300)], "#1fa84e", 10)
            else: d.ellipse([70, 50, 186, 166], fill=cs[1]); d.line([(128, 166), (128, 250)], cs[1], 12); d.line([(80, 200), (176, 200)], cs[1], 12); d.line([(128, 250), (90, 310)], cs[1], 12); d.line([(128, 250), (166, 310)], cs[1], 12)
            d.rectangle([4, 4, 252, 316], outline="#1a1a20", width=5)
        return f
    for k in range(8): M[f"poster{k}"] = imat(f"ts_poster{k}", tex(f"ts_poster{k}", 256, 320, poster(k)), 0.6, emis=0.1)
    def cal(d, im):
        d.rectangle([0, 0, 256, 320], "#fffdf2"); d.rectangle([0, 0, 256, 70], "#e2201c")
        for r in range(5):
            for c in range(7): d.rectangle([14 + c * 33, 86 + r * 44, 40 + c * 33, 120 + r * 44], "#ffe27a" if (r * 7 + c) % 6 == 0 else "#d8e8ff")
    M["cal"] = imat("ts_cal", tex("ts_cal", 256, 320, cal), 0.6, emis=0.1)
    def cereal(d, im): d.rectangle([0, 0, 200, 280], "#ffcf1a"); d.ellipse([30, 90, 170, 230], fill="#e2201c"); d.ellipse([60, 120, 140, 200], fill="#ffffff"); d.rectangle([20, 20, 180, 66], "#1750e0")
    M["cereal"] = imat("ts_cereal", tex("ts_cereal", 200, 280, cereal), 0.5)
    def brick(d, im):
        d.rectangle([0, 0, 512, 512], "#f4d8a0")
        for r in range(8):
            for c in range(5): x = c * 110 - (55 if r % 2 else 0); d.rounded_rectangle([x + 4, r * 64 + 4, x + 104, r * 64 + 58], 6, fill=["#ffb43a", "#ffa02a", "#ffc24a"][(r + c) % 3])
    M["brick"] = imat("ts_brick", tex("ts_brick", 512, 512, brick), 0.85, repeat=True)
    return M

# ================================================================= small props
def toast_mesh(mb, M, c=(0, 0, 0), yaw=0.0, flip=False, th=0.04):
    """a slice lying flat: butter on +z (or on -z when flipped), centre c"""
    cs, sn = math.cos(yaw), math.sin(yaw); T = lambda x, y, z: (c[0] + x * cs - y * sn, c[1] + x * sn + y * cs, c[2] + z)
    uv = [(0.5 + x / (TW * 1.2), 0.5 + y / (TW * 1.2)) for x, y in OUTL]; h = th / 2
    mb.face([T(x, y, h) for x, y in OUTL], M["toast_p" if flip else "toast_b"], uvs=uv)
    mb.face([T(x, y, -h) for x, y in OUTL][::-1], M["toast_b" if flip else "toast_p"], uvs=uv[::-1])
    n = len(OUTL)
    for i in range(n): a, b = OUTL[i], OUTL[(i + 1) % n]; mb.face([T(a[0], a[1], -h), T(b[0], b[1], -h), T(b[0], b[1], h), T(a[0], a[1], h)], M["crust"])
    # the butter: a thick yellow layer and a melting pat on the buttered face
    s = -1 if flip else 1; B = []
    for k in range(26): t = k / 26 * 2 * math.pi; r = TW * (0.345 + 0.035 * math.sin(3 * t + 1) + 0.02 * math.sin(7 * t)); B.append((r * math.cos(t), -0.004 + r * 1.06 * math.sin(t)))
    z0, z1 = s * h, s * (h + 0.011); top = [T(x, y, z1) for x, y in B]; mb.face(top if s > 0 else top[::-1], M["butter2"])
    for i in range(26):
        a, b = B[i], B[(i + 1) % 26]; q = [T(a[0], a[1], z0), T(b[0], b[1], z0), T(b[0], b[1], z1), T(a[0], a[1], z1)]; mb.face(q if s > 0 else q[::-1], M["butter2"])
    px, py = 0.035, 0.02; q = [(px - 0.035, py - 0.026), (px + 0.035, py - 0.026), (px + 0.035, py + 0.026), (px - 0.035, py + 0.026)]; z2 = s * (h + 0.028)
    top = [T(x, y, z2) for x, y in q]; mb.face(top if s > 0 else top[::-1], M["butter"])
    for i in range(4):
        a, b = q[i], q[(i + 1) % 4]; w = [T(a[0], a[1], z1), T(b[0], b[1], z1), T(b[0], b[1], z2), T(a[0], a[1], z2)]; mb.face(w if s > 0 else w[::-1], M["butter"])

def plate(mb, x, y, z, M, r=0.17, mat="porc", rim="blue"):
    mb.cyl((x, y, z), (x, y, z + 0.012), r * 0.7, M[mat], 20, r1=r); mb.cyl((x, y, z + 0.012), (x, y, z + 0.016), r, M[rim], 20, r1=r * 0.96); mb.cyl((x, y, z + 0.0125), (x, y, z + 0.018), r * 0.9, M[mat], 20)

def mug(mb, x, y, z, M, c="red", r=0.05, h=0.11):
    mb.cyl((x, y, z), (x, y, z + h), r, M[c], 14); mb.cyl((x, y, z + h - 0.01), (x, y, z + h + 0.002), r * 0.86, M["wood_dk"], 14)
    for k in range(5): a0 = -1.2 + k * 0.6; a1 = a0 + 0.6; mb.cyl((x + r + 0.03 * math.cos(a0), y, z + h / 2 + 0.035 * math.sin(a0)), (x + r + 0.03 * math.cos(a1), y, z + h / 2 + 0.035 * math.sin(a1)), 0.009, M[c], 6)

def jar(mb, x, y, z, M, c, lid="gold", r=0.045, h=0.12):
    mb.cyl((x, y, z), (x, y, z + h), r, M[c], 12); mb.cyl((x, y, z + h), (x, y, z + h + 0.025), r * 1.05, M[lid], 12); mb.cyl((x, y - r - 0.001, z + h * 0.5), (x, y - r + 0.002, z + h * 0.5), r * 0.6, M["paper"], 10)

def plant(mb, x, y, z, M, s=1.0, leaf="leaf", pot="pot"):
    mb.cyl((x, y, z), (x, y, z + 0.2 * s), 0.09 * s, M[pot], 10, r1=0.13 * s)
    for k in range(8): mb.sphere((x + 0.11 * s * math.cos(k * 0.8), y + 0.11 * s * math.sin(k * 0.8), z + (0.32 + 0.1 * (k % 3)) * s), 0.11 * s, M[leaf], 8, 5)

def chair(mb, x, y, M, c, yaw=0):
    """a kitchen chair: seat z 0.46; yaw 0 = the back on the +y side"""
    cs, sn = math.cos(yaw), math.sin(yaw); R = lambda a, b: (x + a * cs - b * sn, y + a * sn + b * cs)
    for a, b in ((-0.19, -0.19), (0.19, -0.19), (-0.19, 0.19), (0.19, 0.19)): px, py = R(a, b); mb.cyl((px, py, 0), (px, py, 0.44 if b < 0 else 0.98), 0.022, M[c], 8)
    mb.rbox((x, y, 0.45), (0.46, 0.46, 0.04), M[c], 0.012)
    for z in (0.66, 0.8, 0.94): p, q = R(-0.19, 0.19), R(0.19, 0.19); mb.cyl((p[0], p[1], z), (q[0], q[1], z), 0.022, M[c], 8)

def cabinet(mb, x0, x1, y0, y1, z0, z1, M, c, n, knob="gold", face=-1):
    mb.box(x0, y0, z0, x1, y1, z1, M[c]); w = (x1 - x0) / n; yf = y0 if face < 0 else y1
    for i in range(n):
        mb.box(x0 + i * w + 0.02, yf - 0.012 * (1 if face < 0 else -1), z0 + 0.03, x0 + (i + 1) * w - 0.02, yf, z1 - 0.03, M[c])
        mb.box(x0 + i * w + 0.06, yf - 0.018 * (1 if face < 0 else -1), z0 + 0.07, x0 + (i + 1) * w - 0.06, yf - 0.012 * (1 if face < 0 else -1), z1 - 0.07, M["cream"])
        kx = x0 + (i + 1) * w - 0.07 if i % 2 == 0 else x0 + i * w + 0.07; mb.sphere((kx, yf - 0.03 * (1 if face < 0 else -1), (z0 + z1) / 2), 0.018, M[knob], 8, 5)

def table(mb, x0, x1, y0, y1, zt, M, cloth="ging", leg="wood_lt", drop=0.07):
    mb.box(x0, y0, zt - 0.04, x1, y1, zt - 0.004, M[leg]); mb.box(x0 - 0.006, y0 - 0.006, zt - 0.004, x1 + 0.006, y1 + 0.006, zt, M[cloth])
    for (a, b, c2, d2) in ((x0 - 0.008, y0 - 0.008, x1 + 0.008, y0 - 0.004), (x0 - 0.008, y1 + 0.004, x1 + 0.008, y1 + 0.008), (x0 - 0.008, y0, x0 - 0.004, y1), (x1 + 0.004, y0, x1 + 0.008, y1)): mb.box(a, b, zt - drop, c2, d2, zt, M[cloth])
    r = 0.035 if zt < 1.5 else 0.07
    for x in (x0 + 0.08, x1 - 0.08):
        for y in (y0 + 0.08, y1 - 0.08): mb.box(x - r, y - r, 0, x + r, y + r, zt - 0.04, M[leg])
    if zt > 1.5:
        for z in (0.8, 1.9): mb.box(x0 + 0.08, y0 + 0.06, z, x1 - 0.08, y0 + 0.1, z + 0.08, M[leg]); mb.box(x0 + 0.08, y1 - 0.1, z, x1 - 0.08, y1 - 0.06, z + 0.08, M[leg]); mb.box(x0 + 0.06, y0 + 0.08, z, x0 + 0.1, y1 - 0.08, z + 0.08, M[leg]); mb.box(x1 - 0.1, y0 + 0.08, z, x1 - 0.06, y1 - 0.08, z + 0.08, M[leg])

def breakfast(mb, M, ox, zt, y0):
    """the breakfast on a table whose top is at zt, centre x ox, front edge y0 (the plate of the toast at ox + 0.5)"""
    plate(mb, ox + 0.5, y0 + 0.58, zt, M, 0.2)
    mb.rbox((ox - 0.04, y0 + 0.5, zt + 0.012), (0.3, 0.18, 0.024), M["porc"], 0.008); mb.rbox((ox - 0.04, y0 + 0.5, zt + 0.066), (0.21, 0.11, 0.085), M["butter2"], 0.012)
    mb.box(ox + 0.1, y0 + 0.34, zt + 0.004, ox + 0.26, y0 + 0.365, zt + 0.01, M["steel"]); mb.box(ox + 0.02, y0 + 0.337, zt + 0.004, ox + 0.1, y0 + 0.368, zt + 0.018, M["red"])
    jar(mb, ox - 0.33, y0 + 0.66, zt, M, "red"); jar(mb, ox - 0.47, y0 + 0.6, zt, M, "purple", "white")
    mb.cyl((ox - 0.52, y0 + 0.28, zt), (ox - 0.52, y0 + 0.28, zt + 0.1), 0.07, M["steel"], 8, r1=0.05); mb.cyl((ox - 0.52, y0 + 0.28, zt + 0.1), (ox - 0.52, y0 + 0.28, zt + 0.2), 0.05, M["steel"], 8, r1=0.066)
    mb.sphere((ox - 0.52, y0 + 0.28, zt + 0.215), 0.02, M["black"], 6, 4); mb.box(ox - 0.46, y0 + 0.27, zt + 0.11, ox - 0.4, y0 + 0.29, zt + 0.19, M["black"])
    mug(mb, ox + 0.13, y0 + 0.2, zt, M, "blue"); mb.cyl((ox - 0.2, y0 + 0.2, zt), (ox - 0.2, y0 + 0.2, zt + 0.13), 0.038, M["juice"], 12, r1=0.045)
    mb.box(ox - 0.7, y0 + 0.58, zt, ox - 0.58, y0 + 0.64, zt + 0.24, M["yellow"]); mb.face([(ox - 0.7, y0 + 0.579, zt), (ox - 0.58, y0 + 0.579, zt), (ox - 0.58, y0 + 0.579, zt + 0.24), (ox - 0.7, y0 + 0.579, zt + 0.24)], M["cereal"], uvs=[(0, 0), (1, 0), (1, 1), (0, 1)])
    for k, c in enumerate(("orange", "red", "yellow")): mb.sphere((ox + 0.42 + 0.07 * math.cos(k * 2.1), y0 + 0.2 + 0.07 * math.sin(k * 2.1), zt + 0.075), 0.05, M[c], 10, 6)
    mb.cyl((ox + 0.42, y0 + 0.2, zt), (ox + 0.42, y0 + 0.2, zt + 0.05), 0.08, M["turq"], 14, r1=0.14)

def window(mb, x0, x1, z0, z1, y, M, view, curtain="ging"):
    mb.face([(x0, y, z0), (x1, y, z0), (x1, y, z1), (x0, y, z1)], M[view], uvs=[(0, 0), (1, 0), (1, 1), (0, 1)])
    for a, b, c2, d2 in ((x0 - 0.06, z0 - 0.06, x1 + 0.06, z0), (x0 - 0.06, z1, x1 + 0.06, z1 + 0.06), (x0 - 0.06, z0, x0, z1), (x1, z0, x1 + 0.06, z1), ((x0 + x1) / 2 - 0.02, z0, (x0 + x1) / 2 + 0.02, z1)): mb.box(a, y - 0.05, b, c2, y + 0.0, d2, M["white"])
    mb.box(x0 - 0.1, y - 0.14, z0 - 0.1, x1 + 0.1, y, z0 - 0.06, M["white"])
    if curtain:
        w = (x1 - x0) * 0.24
        for s in (0, 1):
            xa = x0 - 0.04 if s == 0 else x1 + 0.04 - w
            for k in range(4): xx = xa + k * w / 4; mb.face([(xx, y - 0.07 - 0.02 * (k % 2), z0 + 0.05), (xx + w / 4, y - 0.07 - 0.02 * ((k + 1) % 2), z0 + 0.05), (xx + w / 4, y - 0.07 - 0.02 * ((k + 1) % 2), z1 + 0.05), (xx, y - 0.07 - 0.02 * (k % 2), z1 + 0.05)], M[curtain])
        mb.cyl((x0 - 0.12, y - 0.08, z1 + 0.08), (x1 + 0.12, y - 0.08, z1 + 0.08), 0.014, M["gold"], 6)

def pendant(mb, x, y, z, H, M, c="red"):
    mb.cyl((x, y, z + 0.22), (x, y, H), 0.008, M["black"], 5); mb.cyl((x, y, z), (x, y, z + 0.22), 0.24, M[c], 16, r1=0.06, cap=False); mb.sphere((x, y, z + 0.03), 0.07, M["lamp"], 10, 6)

def tree(mb, x, y, M, rs, h=3.6, leaf="leaf", n=16, r=0.9):
    mb.cyl((x, y, 0), (x, y, h * 0.62), 0.16, M["wood_dk"], 8, r1=0.1)
    for k in range(n): a = rs.uniform(0, 6.28); d = rs.uniform(0, r); mb.sphere((x + d * math.cos(a), y + d * math.sin(a), h * 0.62 + rs.uniform(-0.2, r)), rs.uniform(0.5, 0.8) * r, M[leaf if k % 3 else "leaf2"], 9, 6)

# ================================================================= the kitchen
def build_kitchen(M, rs):
    C = bk.collection("kitchen"); mb = MB("kitchen"); B = Col(); X, D, H = 2.4, 5.0, 2.7
    mb.box(-X - 0.2, -3.2, -0.1, X + 0.2, D + 0.2, 0.0, M["cream"], top=M["kfloor"]); mb.box(-X - 0.2, -3.2, H, X + 0.2, D + 0.2, H + 0.15, M["ceil"])
    mb.box(-X - 0.2, -3.2, 0, -X, D + 0.2, H, M["wall_o"]); mb.box(X, -3.2, 0, X + 0.2, D + 0.2, H, M["wall_o"]); mb.box(-X, D, 0, X, D + 0.2, H, M["wall_y"]); mb.box(-X, -3.2, 0, X, -3.0, H, M["wall_y"])
    for s in (-1, 1): mb.box(s * X - 0.012 * s, -3.0, 0, s * X, D, 0.1, M["white"])
    # back wall: lower cabinets + worktop, tiles, window over the sink, upper cabinets, cooker with hood, fridge
    cabinet(mb, -1.35, 1.45, 4.4, D, 0.1, 0.86, M, "coral", 5); mb.box(-1.35, 4.42, 0, 1.45, D, 0.1, M["black"]); mb.box(-2.4, 4.36, 0.86, 1.47, D, 0.9, M["wood_lt"])
    mb.face([(-2.4, D - 0.004, 0.9), (1.5, D - 0.004, 0.9), (1.5, D - 0.004, 1.5), (-2.4, D - 0.004, 1.5)], M["ktiles"])
    window(mb, -0.6, 0.6, 1.3, 2.25, D - 0.006, M, "view")
    cabinet(mb, -2.4, -0.82, 4.64, D, 1.55, 2.32, M, "turq", 3); cabinet(mb, 0.82, 1.47, 4.64, D, 1.55, 2.32, M, "turq", 1)
    mb.box(-0.5, 4.5, 0.86, 0.5, 4.95, 0.905, M["steel"]); mb.box(-0.42, 4.55, 0.895, 0.42, 4.9, 0.907, M["black"])                       # sink
    mb.cyl((0, 4.93, 0.9), (0, 4.93, 1.12), 0.018, M["steel"], 8); mb.cyl((0, 4.93, 1.12), (0, 4.76, 1.14), 0.016, M["steel"], 8); mb.cyl((0, 4.76, 1.14), (0, 4.76, 1.08), 0.016, M["steel"], 8)
    mb.box(-2.36, 4.4, 0.0, -1.38, D, 0.86, M["white"]); mb.box(-2.28, 4.39, 0.2, -1.46, 4.4, 0.7, M["black"]); mb.cyl((-2.24, 4.36, 0.76), (-1.5, 4.36, 0.76), 0.014, M["steel"], 6)   # cooker
    for k in range(4): mb.sphere((-2.2 + k * 0.22, 4.385, 0.81), 0.022, M["red"], 8, 5)
    for (bx, by) in ((-2.1, 4.56), (-1.62, 4.56), (-2.1, 4.84), (-1.62, 4.84)): mb.cyl((bx, by, 0.9), (bx, by, 0.912), 0.1, M["black"], 14)
    mb.cyl((-2.1, 4.56, 0.912), (-2.1, 4.56, 1.06), 0.11, M["red"], 16); mb.cyl((-2.1, 4.56, 1.06), (-2.1, 4.56, 1.075), 0.115, M["red"], 16); mb.sphere((-2.1, 4.56, 1.09), 0.022, M["black"], 6, 4)
    mb.cyl((-1.62, 4.84, 0.912), (-1.62, 4.84, 0.96), 0.12, M["blue"], 16); mb.cyl((-1.5, 4.84, 0.95), (-1.26, 4.7, 0.95), 0.012, M["black"], 6)
    mb.box(-2.36, 4.55, 1.2, -1.38, D, 1.3, M["steel"]); mb.box(-2.1, 4.75, 1.3, -1.64, D, 1.55, M["steel"])                              # hood
    fx0, fx1 = 1.52, 2.34; mb.rbox(((fx0 + fx1) / 2, 4.65, 0.97), (fx1 - fx0, 0.7, 1.9), M["mint"], 0.04); mb.box(fx0, 4.295, 1.2, fx1, 4.3, 1.21, M["black"])
    for z0, z1 in ((0.5, 1.1), (1.32, 1.7)): mb.cyl((fx0 + 0.08, 4.27, z0), (fx0 + 0.08, 4.27, z1), 0.016, M["steel"], 8)
    for k in range(7): mx = fx0 + 0.24 + (k % 3) * 0.2; mz = 1.32 + (k // 3) * 0.2; mb.rbox((mx, 4.292, mz), (0.07, 0.012, 0.07), M[("red", "yellow", "blue", "green", "orange", "pink", "purple")[k]], 0.004)
    mb.face([(fx0 + 0.26, 4.293, 0.55), (fx0 + 0.62, 4.293, 0.55), (fx0 + 0.62, 4.293, 1.0), (fx0 + 0.26, 4.293, 1.0)], M["poster0"], uvs=[(0, 0), (1, 0), (1, 1), (0, 1)])
    mb.box(1.6, 4.4, 1.92, 1.82, 4.7, 2.2, M["yellow"]); mb.box(1.86, 4.45, 1.92, 2.06, 4.7, 2.16, M["red"]); mb.cyl((2.2, 4.6, 1.92), (2.2, 4.6, 2.06), 0.1, M["wood_lt"], 10, r1=0.13)
    # on the worktop: toaster, kettle, jars, bread, knife block, a plant, a dish rack
    tx = 0.98; mb.rbox((tx, 4.66, 1.0), (0.3, 0.2, 0.2), M["red"], 0.03); mb.box(tx - 0.11, 4.6, 1.098, tx + 0.11, 4.63, 1.102, M["black"]); mb.box(tx - 0.11, 4.69, 1.098, tx + 0.11, 4.72, 1.102, M["black"])
    mb.box(tx - 0.09, 4.605, 1.0, tx + 0.09, 4.625, 1.17, M["wood_lt"]); mb.box(tx - 0.09, 4.695, 1.0, tx + 0.09, 4.715, 1.15, M["wood_lt"]); mb.box(tx + 0.15, 4.64, 0.98, tx + 0.17, 4.68, 1.02, M["black"])
    mb.sphere((-0.98, 4.7, 1.02), 0.12, M["turq"], 12, 8, (1, 1, 1.0)); mb.cyl((-0.98, 4.7, 1.12), (-0.98, 4.7, 1.16), 0.05, M["black"], 8); mb.cyl((-0.88, 4.7, 1.04), (-0.76, 4.7, 1.12), 0.02, M["turq"], 6)
    for k, c in enumerate(("yellow", "green", "pink", "orange")): jar(mb, -0.72 + k * 0.0, 4.8, 0.9, M, c) if k == 0 else jar(mb, 0.62 + (k - 1) * 0.1 - 0.1, 4.86, 0.9, M, c, r=0.04, h=0.1 + 0.03 * k)
    mb.rbox((1.3, 4.72, 0.97), (0.2, 0.34, 0.14), M["wood_lt"], 0.05); plant(mb, -1.2, 4.82, 0.9, M, 0.7, "leaf2", "blue")
    for k in range(5): mb.cyl((-0.66 + k * 0.035, 4.62, 0.93), (-0.66 + k * 0.035, 4.64, 1.13), 0.09, M["porc"], 14)
    mb.box(-0.72, 4.52, 0.9, -0.48, 4.74, 0.93, M["steel"])
    # the left wall: a yellow sideboard, three shelves of jars, plates and cookbooks, hanging mugs
    cabinet(mb, -2.4, -1.96, 1.2, 3.7, 0.1, 0.9, M, "yellow", 1, face=-1); mb.box(-2.4, 1.2, 0, -1.96, 3.7, 0.1, M["black"]); mb.box(-2.4, 1.16, 0.9, -1.92, 3.74, 0.94, M["wood"])
    for i in range(4): mb.box(-1.962, 1.24 + i * 0.62, 0.14, -1.95, 1.8 + i * 0.62, 0.86, M["yellow"]); mb.sphere((-1.94, 1.74 + i * 0.62, 0.52), 0.018, M["gold"], 8, 5)
    mb.rbox((-2.16, 1.6, 1.06), (0.2, 0.36, 0.22), M["turq"], 0.03); mb.cyl((-2.05, 1.52, 1.06), (-2.04, 1.52, 1.06), 0.07, M["black"], 12); mb.cyl((-2.16, 1.74, 1.17), (-2.16, 1.9, 1.5), 0.005, M["steel"], 4)
    plant(mb, -2.16, 2.4, 0.94, M, 0.9); mb.cyl((-2.16, 3.2, 0.94), (-2.16, 3.2, 1.0), 0.1, M["wood_lt"], 14, r1=0.17)
    for k, c in enumerate(("red", "yellow", "orange", "green", "red")): mb.sphere((-2.16 + 0.07 * math.cos(k * 1.3), 3.2 + 0.07 * math.sin(k * 1.3), 1.04 + 0.02 * (k % 2)), 0.055, M[c], 10, 6)
    for j, z in enumerate((1.35, 1.75, 2.15)):
        mb.box(-2.4, 0.9, z - 0.03, -2.12, 4.1, z, M["wood"])
        for y in (1.0, 2.5, 4.0): mb.box(-2.4, y - 0.02, z - 0.16, -2.36, y + 0.02, z - 0.03, M["wood_dk"])
        y = 1.0
        while y < 4.0:
            r = rs.rand()
            if r < 0.4: jar(mb, -2.25, y + 0.06, z, M, ("red", "yellow", "green", "orange", "purple", "pink", "turq")[rs.randint(7)], ("gold", "white", "red")[rs.randint(3)], 0.05, 0.1 + 0.08 * rs.rand()); y += 0.15
            elif r < 0.6:
                for _ in range(rs.randint(3, 6)): w = rs.uniform(0.025, 0.05); B.box((-2.38, y), (0, 1), (1, 0), 0, w, 0, 0.2, z, z + rs.uniform(0.18, 0.27), PAL[rs.randint(len(PAL))], back=True); y += w + 0.002
                y += 0.03
            elif r < 0.8: mb.cyl((-2.3, y + 0.1, z + 0.11), (-2.28, y + 0.1, z + 0.11), 0.105, M[("porc", "blue", "yellow")[rs.randint(3)]], 16); mb.cyl((-2.28, y + 0.1, z + 0.11), (-2.275, y + 0.1, z + 0.11), 0.07, M[("red", "turq", "orange")[rs.randint(3)]], 14); y += 0.24
            else: mug(mb, -2.24, y + 0.07, z, M, ("red", "blue", "yellow", "green", "pink")[rs.randint(5)]); y += 0.2
    # the right wall: a blue door, a rail of pans, a calendar, drawings, a broom, the cat's bowl and bed
    mb.box(X - 0.03, 2.7, 0, X, 3.6, 2.06, M["blue"]); mb.box(X - 0.05, 2.64, 0, X, 2.7, 2.12, M["white"]); mb.box(X - 0.05, 3.6, 0, X, 3.66, 2.12, M["white"]); mb.box(X - 0.05, 2.64, 2.06, X, 3.66, 2.12, M["white"])
    for z0, z1 in ((0.2, 0.95), (1.1, 1.9)): mb.box(X - 0.04, 2.82, z0, X - 0.03, 3.48, z1, M["turq"])
    mb.sphere((X - 0.07, 2.8, 1.02), 0.03, M["gold"], 8, 5)
    mb.cyl((X - 0.05, 0.5, 1.95), (X - 0.05, 2.3, 1.95), 0.012, M["steel"], 6)
    for k, (c, r) in enumerate((("red", 0.15), ("black", 0.12), ("blue", 0.17), ("steel", 0.1), ("orange", 0.14))): y = 0.72 + k * 0.36; mb.cyl((X - 0.06, y, 1.95), (X - 0.06, y, 1.7 - r), 0.01, M["black"], 5); mb.cyl((X - 0.08, y, 1.62 - r), (X - 0.03, y, 1.62 - r), r, M[c], 16)
    for k, (y, z, m) in enumerate(((1.0, 1.0, "cal"), (1.55, 0.95, "poster2"), (4.0, 1.35, "poster1"), (4.0, 1.85, "poster3"))): mb.face([(X - 0.004, y + 0.36, z), (X - 0.004, y, z), (X - 0.004, y, z + 0.42), (X - 0.004, y + 0.36, z + 0.42)], M[m], uvs=[(0, 0), (1, 0), (1, 1), (0, 1)])
    mb.cyl((2.28, 4.1, 0.0), (2.34, 4.2, 1.5), 0.016, M["wood_lt"], 6); mb.box(2.14, 4.02, 0.0, 2.36, 4.2, 0.24, M["yellow"])
    mb.cyl((1.95, 2.2, 0), (1.95, 2.2, 0.06), 0.11, M["red"], 14, r1=0.09); mb.cyl((1.95, 2.2, 0.05), (1.95, 2.2, 0.062), 0.08, M["wood"], 12)
    mb.cyl((1.9, 0.9, 0), (1.9, 0.9, 0.1), 0.32, M["purple"], 16, r1=0.34); mb.cyl((1.9, 0.9, 0.1), (1.9, 0.9, 0.12), 0.27, M["pink"], 16)
    # clock on the back wall, the pendant lamp, the table with the breakfast, chairs
    mb.cyl((1.9, D - 0.03, 2.42), (1.9, D, 2.42), 0.17, M["red"], 20); mb.cyl((1.9, D - 0.04, 2.42), (1.9, D - 0.03, 2.42), 0.145, M["white"], 20)
    mb.box(1.893, D - 0.045, 2.42, 1.907, D - 0.04, 2.53, M["black"]); mb.box(1.9, D - 0.045, 2.413, 1.98, D - 0.04, 2.427, M["black"])
    pendant(mb, -0.1, 1.9, 2.18, H, M, "red")
    table(mb, -0.75, 0.75, 1.45, 2.25, 0.76, M); breakfast(mb, M, 0.0, 0.76, 1.45)
    chair(mb, -1.15, 1.85, M, "blue", math.pi / 2); chair(mb, -0.35, 2.75, M, "green", 0)
    mb.done(C); B.done("kitchen_books", C, M["books"])
    Lc = bk.collection("kitchenlights")
    for x in (-1.1, 1.1): light(Lc, "kit_a", "AREA", (x, 2.3, H - 0.2), 92, (1.0, 0.96, 0.88), 1.4, 1.0, look=(x, 2.3, 0))
    light(Lc, "kit_w", "AREA", (0, D - 0.3, 1.8), 65, (0.8, 0.9, 1.0), 2.2, 1.2, look=(0, 0, 1.0))
    light(Lc, "kit_f", "AREA", (0.4, -1.8, 2.1), 75, (1.0, 0.95, 0.85), 2.0, 1.2, look=(0, 3, 0.9))

# ================================================================= the physicist's study
def build_study(M, rs):
    C = bk.collection("study"); mb = MB("study"); B = Col(); OX = SXO; x0, x1, y1, H = OX - 2.5, OX + 2.5, 6.0, 3.0
    mb.box(x0 - 0.2, -3.2, -0.1, x1 + 0.2, y1 + 0.2, 0.0, M["wood"], top=M["wfloor"]); mb.box(x0 - 0.2, -3.2, H, x1 + 0.2, y1 + 0.2, H + 0.15, M["ceil"])
    mb.box(x0 - 0.2, -3.2, 0, x0, y1 + 0.2, H, M["wall_g"]); mb.box(x1, -3.2, 0, x1 + 0.2, y1 + 0.2, H, M["wall_g"]); mb.box(x0, y1, 0, x1, y1 + 0.2, H, M["wall_p"]); mb.box(x0, -3.2, 0, x1, -3.0, H, M["cream"])
    mb.box(x0, y1 - 0.02, 0, x1, y1, 0.9, M["wood_dk"]); mb.box(x0, y1 - 0.04, 0.9, x1, y1, 0.96, M["wood"])
    bx0, bx1 = OX - 1.75, OX + 0.35; mb.face([(bx0, y1 - 0.03, 1.1), (bx1, y1 - 0.03, 1.1), (bx1, y1 - 0.03, 2.5), (bx0, y1 - 0.03, 2.5)], M["sums"], uvs=[(0, 0), (1, 0), (1, 1), (0, 1)])
    for a, b, c2, d2 in ((bx0 - 0.07, 1.03, bx1 + 0.07, 1.1), (bx0 - 0.07, 2.5, bx1 + 0.07, 2.57), (bx0 - 0.07, 1.1, bx0, 2.5), (bx1, 1.1, bx1 + 0.07, 2.5)): mb.box(a, y1 - 0.06, b, c2, y1, d2, M["wood_lt"])
    mb.box(bx0, y1 - 0.12, 1.0, bx1, y1 - 0.02, 1.03, M["wood_lt"]); [mb.box(bx0 + 0.3 + k * 0.2, y1 - 0.1, 1.03, bx0 + 0.4 + k * 0.2, y1 - 0.07, 1.05, M[c]) for k, c in enumerate(("white", "yellow", "pink"))]
    window(mb, OX + 0.95, OX + 2.1, 1.15, 2.45, y1 - 0.006, M, "london", "gingb")
    # the desk: piles of toast, a toaster, a teapot and cup, a globe, a lamp, a golden toast trophy
    dx0, dx1, dy0, dy1 = OX - 1.05, OX + 1.05, 3.3, 4.0
    mb.box(dx0, dy0, 0.72, dx1, dy1, 0.76, M["wood_lt"]); mb.box(dx0 + 0.05, dy0 + 0.03, 0.0, dx0 + 0.5, dy1 - 0.03, 0.72, M["wood"]); mb.box(dx1 - 0.5, dy0 + 0.03, 0.0, dx1 - 0.05, dy1 - 0.03, 0.72, M["wood"]); mb.box(dx0 + 0.5, dy0 + 0.03, 0.1, dx1 - 0.5, dy0 + 0.06, 0.72, M["wood"])
    for k in range(3): mb.box(dx0 + 0.1, dy0 + 0.02, 0.12 + k * 0.2, dx0 + 0.45, dy0 + 0.03, 0.28 + k * 0.2, M["wood_dk"]); mb.sphere((dx0 + 0.275, dy0 + 0.015, 0.2 + k * 0.2), 0.015, M["gold"], 6, 4)
    for (px, py, n) in ((OX - 0.8, 3.62, 5), (OX - 0.42, 3.8, 3), (OX + 0.84, 3.58, 6)):
        for k in range(n): toast_mesh(mb, M, (px + rs.uniform(-0.012, 0.012), py + rs.uniform(-0.012, 0.012), 0.76 + 0.02 + k * 0.053), rs.uniform(-0.25, 0.25), flip=(k != n - 1))
    tx = OX + 0.42; mb.rbox((tx, 3.7, 0.86), (0.3, 0.2, 0.2), M["turq"], 0.03); mb.box(tx - 0.09, 3.645, 0.86, tx + 0.09, 3.665, 1.03, M["wood_lt"]); mb.box(tx - 0.09, 3.735, 0.86, tx + 0.09, 3.755, 1.01, M["wood_lt"])
    mb.sphere((OX - 0.08, 3.5, 0.84), 0.085, M["blue"], 12, 8); mb.cyl((OX - 0.08, 3.5, 0.92), (OX - 0.08, 3.5, 0.95), 0.03, M["gold"], 8); mb.cyl((OX + 0.0, 3.5, 0.85), (OX + 0.08, 3.5, 0.91), 0.014, M["blue"], 6); mug(mb, OX + 0.14, 3.44, 0.76, M, "white", 0.04, 0.07)
    gx, gy = OX - 0.28, 3.86; mb.cyl((gx, gy, 0.76), (gx, gy, 0.78), 0.07, M["wood_dk"], 10); mb.cyl((gx, gy, 0.78), (gx, gy, 0.86), 0.01, M["gold"], 6); mb.sphere((gx, gy, 0.97), 0.12, M["blue"], 14, 9)
    for k in range(5): mb.sphere((gx + 0.085 * math.cos(k * 1.4), gy - 0.07, 0.97 + 0.07 * math.sin(k * 2.2)), 0.05, M["green"], 6, 4)
    lx, ly = OX + 0.7, 3.86; mb.cyl((lx, ly, 0.76), (lx, ly, 0.78), 0.09, M["black"], 10); mb.cyl((lx, ly, 0.78), (lx - 0.1, ly, 1.12), 0.012, M["black"], 6); mb.cyl((lx - 0.1, ly, 1.14), (lx - 0.2, ly - 0.06, 1.06), 0.04, M["red"], 10, r1=0.1); mb.sphere((lx - 0.19, ly - 0.055, 1.07), 0.045, M["lamp"], 8, 5)
    for k in range(4): mb.face([(OX + 0.1 + k * 0.03, 3.36 + k * 0.02, 0.761 + k * 0.001), (OX + 0.32 + k * 0.03, 3.38 + k * 0.02, 0.761 + k * 0.001), (OX + 0.3 + k * 0.03, 3.66 + k * 0.02, 0.761 + k * 0.001), (OX + 0.08 + k * 0.03, 3.64 + k * 0.02, 0.761 + k * 0.001)], M["paper"])
    # shelves of books on the side walls, an armchair, a rug, a floor globe, piles
    L.shelf(mb, B, (x0, 1.4), (0, 1), 4.4, M2, rs, rows=6, top=2.4, wood="wood"); L.shelf(mb, B, (x1, 5.6), (0, -1), 4.2, M2, rs, rows=6, top=2.4, wood="wood")
    mb.box(OX - 1.6, 0.6, 0.001, OX + 1.6, 2.9, 0.012, M["red"]); mb.box(OX - 1.45, 0.75, 0.012, OX + 1.45, 2.75, 0.016, M["yellow"]); mb.box(OX - 1.3, 0.9, 0.016, OX + 1.3, 2.6, 0.02, M["red"])
    for (x, y) in ((x0 + 0.55, 1.0), (x1 - 0.55, 1.1), (OX + 1.6, 4.9)): L.pile(B, x, y, 0.0, rs)
    plant(mb, OX - 2.1, 5.55, 0, M, 1.6, "leaf", "yellow"); plant(mb, OX + 2.2, 5.6, 0, M, 1.2, "leaf2", "blue")
    for k in range(3): x = OX + 0.5 + k * 0.0; mb.face([(OX + 0.48, y1 - 0.004, 2.55 - 0.0), (OX + 0.86, y1 - 0.004, 2.55), (OX + 0.86, y1 - 0.004, 2.95), (OX + 0.48, y1 - 0.004, 2.95)], M["poster5"], uvs=[(0, 0), (1, 0), (1, 1), (0, 1)]) if k == 0 else None
    for x in (OX - 1.2, OX + 1.2): pendant(mb, x, 2.5, 2.55, H, M, "yellow" if x < OX else "turq")
    mb.done(C); B.done("study_books", C, M["books"])
    Lc = bk.collection("studylights")
    for x in (OX - 1.2, OX + 1.2): light(Lc, "st_a", "AREA", (x, 2.6, H - 0.2), 140, (1.0, 0.97, 0.9), 1.4, 1.0, look=(x, 2.6, 0))
    light(Lc, "st_w", "AREA", (OX + 1.2, y1 - 0.3, 1.8), 80, (0.75, 0.88, 1.0), 2.0, 1.3, look=(OX, 0, 1.2))
    light(Lc, "st_f", "AREA", (OX, -1.5, 2.2), 120, (1.0, 0.95, 0.85), 2.0, 1.2, look=(OX, 4, 1.0))

# ================================================================= the classroom
def build_class(M, rs):
    C = bk.collection("class"); mb = MB("class"); B = Col(); OX = CXO; x0, x1, y1, H = OX - 3.0, OX + 3.0, 7.5, 3.0
    mb.box(x0 - 0.2, -3.2, -0.1, x1 + 0.2, y1 + 0.2, 0.0, M["cream"], top=M["cfloor"]); mb.box(x0 - 0.2, -3.2, H, x1 + 0.2, y1 + 0.2, H + 0.15, M["ceil"])
    mb.box(x0 - 0.2, -3.2, 0, x0, y1 + 0.2, H, M["wall_b"]); mb.box(x1, -3.2, 0, x1 + 0.2, y1 + 0.2, H, M["wall_b"]); mb.box(x0, y1, 0, x1, y1 + 0.2, H, M["wall_b"]); mb.box(x0, -3.2, 0, x1, -3.0, H, M["wall_b"])
    mb.box(x0, y1 - 0.02, 0, x1, y1, 0.85, M["yellow"]); mb.box(x0, -3.0, 0, x0 + 0.02, y1, 0.85, M["yellow"]); mb.box(x1 - 0.02, -3.0, 0, x1, y1, 0.85, M["yellow"])
    bx0, bx1 = OX - 1.9, OX + 1.9; mb.face([(bx0, y1 - 0.03, 1.0), (bx1, y1 - 0.03, 1.0), (bx1, y1 - 0.03, 2.3), (bx0, y1 - 0.03, 2.3)], M["tally"], uvs=[(0, 0), (1, 0), (1, 1), (0, 1)])
    for a, b, c2, d2 in ((bx0 - 0.07, 0.93, bx1 + 0.07, 1.0), (bx0 - 0.07, 2.3, bx1 + 0.07, 2.37), (bx0 - 0.07, 1.0, bx0, 2.3), (bx1, 1.0, bx1 + 0.07, 2.3)): mb.box(a, y1 - 0.06, b, c2, y1, d2, M["wood_lt"])
    mb.face([(OX - 2.4, y1 - 0.004, 2.5), (OX + 2.4, y1 - 0.004, 2.5), (OX + 2.4, y1 - 0.004, 2.9), (OX - 2.4, y1 - 0.004, 2.9)], M["abc"], uvs=[(0, 0), (1, 0), (1, 1), (0, 1)])
    for k in range(4):
        for s in (-1, 1): x = OX + s * (2.25 + (k % 2) * 0.42) - 0.18; z = 1.05 + (k // 2) * 0.62; mb.face([(x, y1 - 0.004, z), (x + 0.36, y1 - 0.004, z), (x + 0.36, y1 - 0.004, z + 0.46), (x, y1 - 0.004, z + 0.46)], M[f"poster{(k * 2 + (s > 0)) % 8}"], uvs=[(0, 0), (1, 0), (1, 1), (0, 1)])
    # windows on the left wall, cubbies with backpacks on the right wall
    for k in range(3):
        y = 1.2 + k * 2.1; mb.face([(x0 + 0.006, y + 1.5, 1.1), (x0 + 0.006, y, 1.1), (x0 + 0.006, y, 2.4), (x0 + 0.006, y + 1.5, 2.4)], M["view"], uvs=[(0, 0), (1, 0), (1, 1), (0, 1)])
        for a, b, c2, d2 in ((y - 0.06, 1.04, y + 1.56, 1.1), (y - 0.06, 2.4, y + 1.56, 2.46), (y - 0.06, 1.1, y, 2.4), (y + 1.5, 1.1, y + 1.56, 2.4), (y + 0.73, 1.1, y + 0.77, 2.4)): mb.box(x0, a, b, x0 + 0.05, c2, d2, M["white"])
    for k in range(6):
        y = 1.0 + k * 0.62; mb.box(x1 - 0.4, y, 0.0, x1 - 0.02, y + 0.58, 1.3, M[("red", "yellow", "green", "blue", "orange", "purple")[k]])
        mb.box(x1 - 0.41, y + 0.04, 0.7, x1 - 0.4, y + 0.54, 1.26, M["black"]); mb.rbox((x1 - 0.3, y + 0.29, 0.92), (0.2, 0.34, 0.4), M[("blue", "pink", "orange", "red", "turq", "yellow")[k]], 0.06)
        mb.sphere((x1 - 0.42, y + 0.29, 0.4), 0.02, M["gold"], 6, 4)
    for k in range(5): mb.cyl((x1 - 0.2 - 0.02 * (k % 2), 1.3 + k * 0.7, 1.3), (x1 - 0.2 - 0.02 * (k % 2), 1.3 + k * 0.7, 1.42 + 0.05 * (k % 3)), 0.07, M[("pot", "blue", "yellow", "red", "turq")[k]], 10)
    # small desks along both sides, the teacher's desk, a globe, the long bench of the experiment
    for s in (-1, 1):
        for k in range(3):
            x = OX + s * 2.1; y = 4.6 + k * 0.95; c = ("green", "orange", "pink", "turq", "red", "blue")[k + (3 if s > 0 else 0)]
            mb.box(x - 0.36, y - 0.24, 0.5, x + 0.36, y + 0.24, 0.54, M["wood_lt"])
            for a in (-0.32, 0.32):
                for b in (-0.2, 0.2): mb.cyl((x + a, y + b, 0), (x + a, y + b, 0.5), 0.016, M[c], 6)
            mb.rbox((x, y - 0.5, 0.3), (0.3, 0.3, 0.03), M[c], 0.01); mb.box(x - 0.15, y - 0.66, 0.3, x + 0.15, y - 0.63, 0.62, M[c])
            for a in (-0.13, 0.13):
                for b in (-0.63, -0.37): mb.cyl((x + a, y + b, 0), (x + a, y + b, 0.3), 0.014, M["steel"], 6)
            B.box((x - 0.12, y - 0.1), (1, 0), (0, 1), 0, 0.2, 0, 0.26, 0.54, 0.565, PAL[(k * 3 + (s > 0) * 5) % 12], back=True)
    mb.box(OX - 0.9, 6.5, 0.0, OX + 0.9, 7.1, 0.74, M["wood"]); mb.box(OX - 0.95, 6.46, 0.74, OX + 0.95, 7.14, 0.78, M["wood_lt"])
    mb.sphere((OX + 0.6, 6.8, 0.99), 0.14, M["blue"], 14, 9); mb.cyl((OX + 0.6, 6.8, 0.78), (OX + 0.6, 6.8, 0.86), 0.06, M["wood_dk"], 8)
    for k in range(5): mb.sphere((OX + 0.6 + 0.1 * math.cos(k * 1.4), 6.72, 0.99 + 0.08 * math.sin(k * 2.2)), 0.06, M["green"], 6, 4)
    mb.sphere((OX - 0.55, 6.72, 0.83), 0.055, M["red"], 10, 6); L.pile(B, OX - 0.1, 6.8, 0.78, rs, 5)
    table(mb, OX - 1.55, OX + 1.55, 3.5, 3.9, 0.6, M, "gingb", "wood_lt", 0.05)
    for k in range(3): plate(mb, OX - 0.62 + k * 0.62, 3.74, 0.6, M, 0.19, "porc", ("red", "yellow", "green")[k])
    # toast all over the floor in front of the bench: about two in three butter side down
    for k in range(34):
        x = OX + rs.uniform(-1.9, 1.9); y = rs.uniform(0.9, 2.95)
        toast_mesh(mb, M, (x, y, (0.032 if k % 3 else 0.021) + 0.0005 * k), rs.uniform(0, 6.28), flip=(k % 3 != 0))
    for x in (OX - 1.5, OX + 1.5): pendant(mb, x, 3.0, 2.6, H, M, "orange" if x < OX else "green")
    mb.done(C); B.done("class_books", C, M["books"])
    Lc = bk.collection("classlights")
    for x in (OX - 1.5, OX + 1.5): light(Lc, "cl_a", "AREA", (x, 3.2, H - 0.2), 115, (1.0, 0.97, 0.9), 1.6, 1.2, look=(x, 3.2, 0))
    light(Lc, "cl_w", "AREA", (x0 + 0.4, 3.5, 1.8), 110, (0.8, 0.9, 1.0), 2.6, 1.3, look=(OX + 3, 3.5, 1.0))
    light(Lc, "cl_f", "AREA", (OX, -1.5, 2.2), 100, (1.0, 0.95, 0.85), 2.2, 1.2, look=(OX, 4, 0.9))

# ================================================================= the garden with the 3 m table
def build_garden(M, rs):
    C = bk.collection("garden"); mb = MB("garden"); OX = GXO
    mb.box(OX - 60, -40, -0.2, OX + 60, 60, 0.0, M["lawn"])
    # the house front at y 6.5: orange bricks, a blue door, windows with flower boxes, a tiled roof
    hy = 6.5; mb.box(OX - 5.5, hy, 0, OX + 5.5, hy + 5, 5.6, M["brick"]); mb.box(OX - 5.9, hy - 0.5, 5.6, OX + 5.9, hy + 5.4, 5.85, M["roof"])
    for k in range(12): mb.box(OX - 5.9, hy - 0.5 + k * 0.45, 5.85 + k * 0.16, OX + 5.9, hy + 5.4 - k * 0.0, 6.01 + k * 0.16, M["roof"])
    mb.box(OX - 5.6, hy - 0.04, 0, OX + 5.6, hy, 0.5, M["stone"])
    mb.box(OX + 2.0, hy - 0.05, 0.0, OX + 3.0, hy, 2.15, M["blue"]); mb.box(OX + 1.9, hy - 0.07, 0, OX + 2.0, hy, 2.25, M["white"]); mb.box(OX + 3.0, hy - 0.07, 0, OX + 3.1, hy, 2.25, M["white"]); mb.box(OX + 1.9, hy - 0.07, 2.15, OX + 3.1, hy, 2.25, M["white"])
    mb.sphere((OX + 2.14, hy - 0.08, 1.05), 0.04, M["gold"], 8, 5); mb.box(OX + 1.8, hy - 0.9, 0, OX + 3.2, hy, 0.12, M["stone"])
    for (wx, wz) in ((-3.4, 1.0), (-0.6, 1.0), (-3.4, 3.4), (-0.6, 3.4), (2.5, 3.4)):
        window(mb, OX + wx - 0.6, OX + wx + 0.6, wz, wz + 1.3, hy - 0.006, M, "view", "ging" if wz < 2 else "gingb")
        mb.box(OX + wx - 0.7, hy - 0.3, wz - 0.3, OX + wx + 0.7, hy - 0.06, wz - 0.1, M["turq"])
        for k in range(7): mb.sphere((OX + wx - 0.6 + k * 0.2, hy - 0.18, wz - 0.04), 0.1, M[("red", "yellow", "pink", "orange", "purple")[k % 5]], 8, 5)
    # fences with hedges, flower beds, trees behind, a far hill
    for s in (-1, 1):
        fx = OX + s * 4.6
        for k in range(46):
            y = -9.0 + k * 0.34; mb.box(fx - 0.02, y, 0, fx + 0.02, y + 0.26, 1.15 + 0.08 * (k % 2), M["white"])
        mb.box(fx - 0.03, -9, 0.35, fx + 0.03, hy, 0.43, M["white"]); mb.box(fx - 0.03, -9, 0.85, fx + 0.03, hy, 0.93, M["white"])
        for k in range(12): mb.sphere((fx + s * 0.7, -8 + k * 1.3, 0.75), 0.95, M["leaf" if k % 2 else "leaf2"], 10, 6, (0.8, 1, 1.1))
        mb.box(fx - s * 0.1, -6, 0, fx - s * 0.75, hy - 0.1, 0.06, M["soil"])
        for k in range(26): x = fx - s * rs.uniform(0.2, 0.68); y = rs.uniform(-5.8, hy - 0.3); mb.cyl((x, y, 0.05), (x, y, 0.3), 0.012, M["green"], 5); mb.sphere((x, y, 0.34), 0.09, M[("red", "yellow", "pink", "orange", "purple", "white")[k % 6]], 8, 5)
        for k in range(4): tree(mb, fx + s * rs.uniform(2.2, 4.5), -6 + k * 4.2 + rs.uniform(-1, 1), M, rs, h=rs.uniform(4.2, 5.6), r=1.3)
    for k in range(9): a = k / 8; mb.sphere((OX - 50 + a * 100, -60 - 10 * math.sin(a * 9), -6), 26, M["hill"], 18, 9, (1.3, 1, 0.75))
    for k in range(7): tree(mb, OX - 14 + k * 4.6 + rs.uniform(-1, 1), -14 + rs.uniform(-2, 2), M, rs, h=rs.uniform(4.5, 6.5), r=1.5)
    mb.box(OX - 4.6, -9.05, 0, OX + 4.6, -9.0, 1.2, M["white"])
    # the 3 m table (top z 3.0) with its cloth and breakfast, the ruler, the tower Paco stands on (floor z 2.24), a ladder
    table(mb, OX - 0.75, OX + 0.75, 2.6, 3.4, 3.0, M, "ging", "wood_lt", 0.09); breakfast(mb, M, OX, 3.0, 2.6)
    mb.face([(OX - 1.3, 2.612, 0), (OX - 1.02, 2.612, 0), (OX - 1.02, 2.612, 3.3), (OX - 1.3, 2.612, 3.3)], M["ruler"], uvs=[(0, 0), (1, 0), (1, 1.0742), (0, 1.0742)])
    mb.box(OX - 1.32, 2.62, 0, OX - 1.0, 2.68, 3.32, M["wood"])
    px0, px1, py0, py1 = OX - 0.8, OX + 0.8, 3.52, 4.5
    mb.box(px0, py0, 2.18, px1, py1, 2.24, M["wood_lt"])
    for x in (px0 + 0.05, px1 - 0.05):
        for y in (py0 + 0.05, py1 - 0.05): mb.box(x - 0.05, y - 0.05, 0, x + 0.05, y + 0.05, 3.3, M["wood"])
    for z in (0.7, 1.5): mb.box(px0, py1 - 0.08, z, px1, py1 - 0.02, z + 0.08, M["wood"]); mb.box(px0, py0 + 0.02, z, px1, py0 + 0.08, z + 0.08, M["wood"])
    for s in (px0 + 0.02, px1 - 0.02): mb.box(s - 0.03, py0, 3.22, s + 0.03, py1, 3.3, M["wood"])
    for k in range(3): mb.cyl((px0, py0 + 0.1, 0.1 + k * 0.7), (px0, py1 - 0.1, 0.75 + k * 0.7), 0.025, M["wood_dk"], 6); mb.cyl((px1, py1 - 0.1, 0.1 + k * 0.7), (px1, py0 + 0.1, 0.75 + k * 0.7), 0.025, M["wood_dk"], 6)
    lx = px0 - 0.25                                                                                                 # the ladder (left side)
    for y in (3.7, 4.2): mb.cyl((lx - 0.6, y, 0), (lx, y, 2.6), 0.03, M["red"], 8)
    for k in range(9): t = (k + 0.5) / 10; mb.cyl((lx - 0.6 * (1 - t), 3.7, 2.6 * t), (lx - 0.6 * (1 - t), 4.2, 2.6 * t), 0.02, M["red"], 6)
    # garden things: a washing line, a watering can, a wheelbarrow, pots, a gnome, a ball
    for x in (OX - 3.9, OX - 2.0): mb.cyl((x, 5.2, 0), (x, 5.2, 2.0), 0.03, M["white"], 8)
    mb.cyl((OX - 3.9, 5.2, 1.95), (OX - 2.0, 5.2, 1.95), 0.006, M["black"], 4)
    for k, c in enumerate(("red", "yellow", "blue", "pink", "turq")): x = OX - 3.75 + k * 0.36; mb.box(x, 5.19, 1.95 - 0.5 - 0.1 * (k % 2), x + 0.3, 5.21, 1.95, M[c])
    wx, wy = OX + 3.3, 1.2; mb.cyl((wx, wy, 0), (wx, wy, 0.32), 0.15, M["turq"], 12); mb.cyl((wx + 0.14, wy, 0.2), (wx + 0.42, wy, 0.4), 0.025, M["turq"], 6); mb.cyl((wx - 0.14, wy, 0.3), (wx - 0.26, wy, 0.16), 0.016, M["turq"], 6)
    bx, by = OX - 3.2, 1.0; mb.box(bx - 0.4, by - 0.28, 0.3, bx + 0.4, by + 0.28, 0.6, M["red"]); mb.cyl((bx + 0.55, by - 0.05, 0.2), (bx + 0.55, by + 0.05, 0.2), 0.2, M["black"], 14); mb.cyl((bx - 0.4, by - 0.25, 0.55), (bx - 1.0, by - 0.25, 0.7), 0.02, M["wood_lt"], 6); mb.cyl((bx - 0.4, by + 0.25, 0.55), (bx - 1.0, by + 0.25, 0.7), 0.02, M["wood_lt"], 6)
    for k in range(6): mb.sphere((bx - 0.25 + (k % 3) * 0.25, by - 0.1 + (k // 3) * 0.2, 0.66), 0.14, M[("orange", "leaf2", "yellow")[k % 3]], 8, 5)
    for (x, y, s, lf) in ((OX - 2.3, 5.9, 1.6, "leaf"), (OX + 1.3, 5.9, 1.4, "leaf2"), (OX + 3.7, 5.8, 1.8, "leaf"), (OX - 4.0, 3.0, 1.2, "leaf2")): plant(mb, x, y, 0, M, s, lf, ("blue", "yellow", "pot", "red")[int(s * 5) % 4])
    gx, gy = OX + 2.6, 0.3; mb.cyl((gx, gy, 0), (gx, gy, 0.3), 0.12, M["blue"], 10, r1=0.09); mb.sphere((gx, gy, 0.38), 0.1, M["pink"], 10, 6); mb.cyl((gx, gy, 0.44), (gx, gy, 0.72), 0.1, M["red"], 10, r1=0.005); mb.sphere((gx, gy - 0.07, 0.31), 0.07, M["white"], 8, 5)
    for k in range(160):
        x = OX + rs.uniform(-4.2, 4.2); y = rs.uniform(-7, 6.0)
        if abs(x - OX) < 1.2 and 2.3 < y < 4.7: continue
        mb.sphere((x, y, 0.03), 0.045, M[("white", "yellow", "pink", "white")[k % 4]], 6, 4, (1, 1, 0.5))
    for k in range(40): x = OX + rs.uniform(-4.3, 4.3); y = rs.uniform(-8, 6.0); mb.sphere((x, y, -0.02), rs.uniform(0.25, 0.6), M["leaf2"], 8, 4, (1, 1, 0.12))
    for k in range(7): mb.cyl((OX + 2.5 + 0.25 * math.sin(k * 1.7), 5.4 - k * 0.8, 0.0), (OX + 2.5 + 0.25 * math.sin(k * 1.7), 5.4 - k * 0.8, 0.025), 0.3, M["stone"], 9)
    mb.sphere((OX - 2.6, -0.2, 0.17), 0.17, M["yellow"], 14, 8); mb.sphere((OX + 3.8, 3.4, 0.14), 0.14, M["red"], 12, 8)
    for k in range(5): mb.cyl((OX + 0.2 + k * 0.62, hy - 1.5 - k * 0.0 - 0.1 * (k % 2), 0.0), (OX + 0.2 + k * 0.62, hy - 1.5 - 0.1 * (k % 2), 0.02), 0.22, M["stone"], 10) if k < 0 else None
    mb.done(C)
    Lc = bk.collection("gardenlights"); light(Lc, "gd_f", "AREA", (OX + 1.0, -5.0, 3.0), 500, (1.0, 0.96, 0.88), 4.0, 3.0, look=(OX, 3, 1.6))

# ================================================================= build
def build():
    global M2
    sc = bk.reset(); bk.setup_render(sc, samples=6)
    rs = np.random.RandomState(11); random.seed(11)
    M = mats(); M2 = {**M}; CI.light(sc); print("mats", round(time.time() - T0, 1))
    sun = bpy.data.objects.get("sun"); sun.data.energy = 4.2; sun.data.color = (1.0, 0.95, 0.84)
    build_kitchen(M, rs); print("kitchen", round(time.time() - T0, 1))
    build_study(M, rs); print("study", round(time.time() - T0, 1))
    build_class(M, rs); print("class", round(time.time() - T0, 1))
    build_garden(M, rs); print("garden", round(time.time() - T0, 1))
    T = bk.collection("toasts")
    for k in range(5):
        mt = MB(f"mv_toast{k}"); toast_mesh(mt, M); ob = mt.done(T); ob.location = (0, 0, -5); ob.hide_render = True
    sc.frame_set(1); bpy.context.preferences.filepaths.save_version = 0
    bpy.ops.wm.save_as_mainfile(filepath="/home/user/tosta/sets/tosta.blend", compress=True)
    print("SAVED", round(time.time() - T0, 1), "s")

if __name__ == "__main__":
    build()
