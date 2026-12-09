# "El fenómeno Mariko Aoki" (Tokyo, 1985): one blend with three places (Z up, metres, floor z 0).
#  - the street: the bookshop's front at y = 0 facing -y (door x -0.55..0.55), neighbours, lanterns, a red postbox, a vending
#    machine, a cherry tree, hills and a pagoda far behind;
#  - the bookshop: x -2.3..2.3, y 0..12, z 0..3.2: shelves full of coloured books on both side walls and the back wall, the
#    counter by the door (front right), red paper lanterns down the aisle, the WC at the end of the aisle (door x -0.45..0.45
#    at y 12, a small tiled room behind); "wc_door" (closed door, hidden by default) and "neon" (the big WC sign on the
#    front, hidden by default) are toggled per frame;
#  - the magazine office: x 27.5..32.5, y 0..6 (open towards -y): the editor's desk, typewriter, piles of magazines.
# Cameras look mostly towards +Y, so the props face -Y.
# Run: /home/user/bvenv/bin/python libro.py  ->  sets/libro.blend
import bpy, math, random, os, sys, time, shutil
import numpy as np
from mathutils import Vector
sys.path.insert(0, "/home/user/libro")
import bk
from bk import hexc
import ci as CI
CI.SUN = Vector((0.34, -0.70, 0.62)).normalized()
CI.HAZE = (0.78, 0.84, 0.96, 1)
from circuito_parts import MB, V
from PIL import Image, ImageDraw, ImageFont
T0 = time.time()
bk.TEX = "/home/user/libro/tex/libro"; shutil.rmtree(bk.TEX, ignore_errors=True); os.makedirs(bk.TEX, exist_ok=True)
Ph = CI.Ph; newmat = CI.newmat; attr = CI.attr; principled = CI.principled; nn = CI.nn
JP = "/usr/share/fonts/opentype/ipafont-gothic/ipag.ttf"; LAT = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"
SX, SD, SH = 2.3, 12.0, 3.2          # the shop: half width, depth, height
OX = 100.0                           # the office: centre x
PAL = ["#e3262a", "#1f63e6", "#ffcf1a", "#17a84b", "#f5701a", "#ee4c96", "#0c9c8c", "#7a2fd0", "#fff7e0", "#ff8fb0", "#3fd0ff", "#a8e04a", "#c0442a", "#24346a", "#f2dca0", "#d81e5a"]
LAB = ["#fffdf0", "#ffe27a", "#1c1c24", "#ffffff", "#f6c0d0"]

# ================================================================= textures and materials
def tex(name, w, h, fn):
    im = Image.new("RGB", (w, h), "#ffffff"); fn(ImageDraw.Draw(im), im); p = f"{bk.TEX}/{name}.png"; im.save(p); return p
def imat(name, path, rough=0.6, emis=0.0, repeat=False):
    m, nt, out = newmat(name); uv = nn(nt, "ShaderNodeUVMap"); tx = CI.img(nt, path, uv.outputs[0], interp="Cubic", ext="REPEAT" if repeat else "EXTEND")
    b = principled(nt, tx.outputs["Color"], rough)
    if emis: nt.links.new(tx.outputs["Color"], b.inputs["Emission Color"]); b.inputs["Emission Strength"].default_value = emis
    nt.links.new(b.outputs[0], out.inputs["Surface"]); return m
def tint_mat(name, rough=0.55, coat=0.15):
    m, nt, out = newmat(name); c = attr(nt, "tint", "Color", inst=False); b = principled(nt, c, rough, Coat_Weight=coat)
    nt.links.new(b.outputs[0], out.inputs["Surface"]); return m
def font(p, s): return ImageFont.truetype(p, s)
def ctext(d, xy, s, f, fill, stroke=0, sfill="#000000"):
    d.text(xy, s, font=f, fill=fill, anchor="mm", stroke_width=stroke, stroke_fill=sfill)

def planks_png(name, c0, c1, n=7, seed=3):
    N = 1024; y, x = np.mgrid[0:N, 0:N] / N; rs = np.random.RandomState(seed)
    bi = np.floor(x * n).astype(int); fx = x * n - bi; tone = (0.82 + 0.3 * rs.rand(n))[bi]; off = rs.rand(n)[bi]
    g = bk.fbm(N, N, 5, seed=seed, base=3); grain = np.sin(((x * 30 + off * 7) + g * 2.2) * 2 * np.pi * 2) * 0.5 + 0.5
    t = np.clip(grain * 0.5 + bk.fbm(N, N, 3, seed=seed + 1, base=48) * 0.3, 0, 1)[..., None]
    col = (np.array(c0) * (1 - t) + np.array(c1) * t) * tone[..., None]
    e = np.minimum(fx, 1 - fx); col = np.where((e < 0.035)[..., None], col * 0.35, col)
    j = np.abs(((y + off) % 1.0) - 0.5) < 0.004; col = np.where(j[..., None], col * 0.4, col)
    p = f"{bk.TEX}/{name}.png"; Image.fromarray(np.clip(col * 255, 0, 255).astype(np.uint8)).save(p); return p
def checker_png(name, a, b, n=4):
    N = 512; y, x = np.mgrid[0:N, 0:N] / N; k = ((np.floor(x * n) + np.floor(y * n)) % 2)[..., None]
    col = np.array(hexc(a)[:3]) ** (1 / 2.2) * k + np.array(hexc(b)[:3]) ** (1 / 2.2) * (1 - k)
    e = np.minimum((x * n) % 1, (y * n) % 1); col = np.where((e < 0.02)[..., None], col * 0.75, col)
    p = f"{bk.TEX}/{name}.png"; Image.fromarray(np.clip(col * 255, 0, 255).astype(np.uint8)).save(p); return p

def mats():
    M = {}
    M["floor"] = imat("lb_floor", planks_png("lb_planks", (0.80, 0.50, 0.24), (0.52, 0.28, 0.12)), 0.38, repeat=True)
    M["ofloor"] = imat("lb_ofloor", checker_png("lb_check", "#1f9a7a", "#f6ecd0"), 0.35, repeat=True)
    M["wood"] = Ph("lb_wood", "#8a4a22", rough=0.5, noise=0.35, nscale=5, bump=0.2, bscale=24, coat=0.25)
    M["wood_dk"] = Ph("lb_wooddk", "#4a2614", rough=0.5, noise=0.35, nscale=5, bump=0.2, bscale=24, coat=0.25)
    M["wood_lt"] = Ph("lb_woodlt", "#d8a05a", rough=0.5, noise=0.3, nscale=5, bump=0.15, bscale=24, coat=0.2)
    M["plaster"] = Ph("lb_plaster", "#f6ecd2", rough=0.9, noise=0.08, nscale=3, bump=0.1, bscale=60)
    M["plaster_y"] = Ph("lb_plastery", "#ffd24a", rough=0.9, noise=0.08, nscale=3, bump=0.1, bscale=60)
    M["plaster_t"] = Ph("lb_plastert", "#18a0a0", rough=0.85, noise=0.1, nscale=3, bump=0.1, bscale=60)
    M["plaster_p"] = Ph("lb_plasterp", "#f08aa8", rough=0.9, noise=0.08, nscale=3, bump=0.1, bscale=60)
    M["plaster_b"] = Ph("lb_plasterb", "#5a8ae8", rough=0.9, noise=0.08, nscale=3, bump=0.1, bscale=60)
    M["ceil"] = Ph("lb_ceil", "#f2e4c4", rough=0.9, noise=0.06, bump=0.05)
    M["kawara"] = Ph("lb_kawara", "#2a3a5c", rough=0.35, noise=0.2, nscale=8, bump=0.15, bscale=30, coat=0.3)
    M["asphalt"] = Ph("lb_asphalt", "#5a6072", rough=0.9, noise=0.25, nscale=20, bump=0.3, bscale=120)
    M["pave"] = Ph("lb_pave", "#c8b8a0", rough=0.85, noise=0.3, nscale=6, bump=0.25, bscale=40)
    M["verm"] = Ph("lb_verm", "#e0341a", rough=0.4, noise=0.12, nscale=6, bump=0.1, bscale=30, coat=0.35)
    M["white"] = Ph("lb_white", "#fbfaf4", rough=0.5, noise=0.03, bump=0.0)
    M["red"] = Ph("lb_red", "#e2201c", rough=0.35, noise=0.05, bump=0.0, coat=0.4)
    M["blue"] = Ph("lb_blue", "#1750e0", rough=0.35, noise=0.05, bump=0.0, coat=0.4)
    M["indigo"] = Ph("lb_indigo", "#1e2c7a", rough=0.85, noise=0.12, nscale=30, bump=0.1, bscale=200)
    M["green"] = Ph("lb_green", "#1fa84e", rough=0.6, noise=0.2, nscale=6, bump=0.2, bscale=20)
    M["leaf"] = Ph("lb_leaf", "#2f9a3e", rough=0.7, noise=0.4, nscale=8, bump=0.4, bscale=14)
    M["pink"] = Ph("lb_pink", "#ff9ec4", rough=0.8, noise=0.3, nscale=8, bump=0.4, bscale=14)
    M["hill"] = Ph("lb_hill", "#3f9a4a", rough=0.9, noise=0.4, nscale=0.4, bump=0.3, bscale=1.5)
    M["black"] = Ph("lb_black", "#18181e", rough=0.4, noise=0.05, bump=0.0)
    M["steel"] = Ph("lb_steel", "#c8ccd4", rough=0.25, metal=1.0, noise=0.05, bump=0.0)
    M["gold"] = Ph("lb_gold", "#f0b830", rough=0.25, metal=1.0, noise=0.05, bump=0.0)
    M["tile"] = Ph("lb_tile", "#48d8d0", rough=0.15, noise=0.1, nscale=40, bump=0.05, coat=0.5)
    M["porc"] = Ph("lb_porc", "#ffffff", rough=0.1, noise=0.02, bump=0.0, coat=0.6)
    M["pot"] = Ph("lb_pot", "#c05a30", rough=0.7, noise=0.2, bump=0.1)
    M["paper"] = Ph("lb_paper", "#fffdf2", rough=0.8, noise=0.05, bump=0.0)
    M["sack"] = Ph("lb_sack", "#c8a468", rough=0.95, noise=0.3, nscale=30, bump=0.4, bscale=90)
    M["teal"] = Ph("lb_teal", "#0e8a86", rough=0.6, noise=0.1, bump=0.05)
    M["cream"] = Ph("lb_cream", "#f8eccc", rough=0.7, noise=0.06, bump=0.03)
    M["lantern"] = bk.emit("lb_lantern", "#ff3a1c", 2.2)
    M["lantern_w"] = bk.emit("lb_lanternw", "#ffe6b0", 2.6)
    M["lamp"] = bk.emit("lb_lamp", "#fff0c8", 6.0)
    M["sky"] = bk.emit("lb_sky", "#8ac8ff", 2.4)
    M["can"] = bk.emit("lb_can", "#f2fbff", 2.0)
    M["books"] = tint_mat("lb_books")
    M["shoji"] = imat("lb_shoji", tex("lb_shoji", 256, 256, lambda d, im: (d.rectangle([0, 0, 256, 256], "#fff4d8"), [d.line([(k * 64, 0), (k * 64, 256)], "#5a3420", 8) for k in range(5)], [d.line([(0, k * 64), (256, k * 64)], "#5a3420", 8) for k in range(5)])), 0.8, emis=0.5)
    def hon(d, im): d.rectangle([0, 0, 256, 640], "#1e2c7a"); d.rectangle([10, 10, 246, 630], outline="#ffcf1a", width=8); ctext(d, (128, 190), "本", font(JP, 210), "#ffffff"); ctext(d, (128, 440), "屋", font(JP, 210), "#ffffff")
    M["sign_hon"] = imat("lb_signhon", tex("lb_signhon", 256, 640, hon), 0.6, emis=0.25)
    def noren(d, im): d.rectangle([0, 0, 256, 256], "#1e2c7a"); d.ellipse([38, 38, 218, 218], fill="#ffffff"); ctext(d, (128, 128), "本", font(JP, 150), "#1e2c7a")
    M["noren"] = imat("lb_noren", tex("lb_noren", 256, 256, noren), 0.85)
    def wc(d, im): d.rectangle([0, 0, 512, 256], "#ffffff"); d.rectangle([8, 8, 504, 248], outline="#1750e0", width=14); ctext(d, (256, 128), "WC", font(LAT, 190), "#1750e0")
    M["wc"] = imat("lb_wc", tex("lb_wc", 512, 256, wc), 0.5, emis=1.6)
    def ocu(d, im): d.rectangle([0, 0, 512, 160], "#e2201c"); ctext(d, (256, 80), "OCUPADO", font(LAT, 84), "#ffffff")
    M["ocupado"] = imat("lb_ocu", tex("lb_ocu", 512, 160, ocu), 0.5, emis=0.8)
    def neon(d, im):
        d.rectangle([0, 0, 1024, 512], "#14102a"); d.rounded_rectangle([18, 18, 1006, 494], 60, outline="#ff3ad0", width=22)
        ctext(d, (360, 256), "WC", font(LAT, 330), "#3ff0ff"); d.polygon([(700, 200), (840, 200), (840, 130), (960, 256), (840, 382), (840, 312), (700, 312)], fill="#ffe21a")
    M["neon"] = imat("lb_neon", tex("lb_neon", 1024, 512, neon), 0.5, emis=3.0)
    def poster(k):
        def f(d, im):
            cs = [PAL[(k * 3 + j) % len(PAL)] for j in range(4)]; d.rectangle([0, 0, 256, 360], cs[0]); d.rectangle([14, 14, 242, 346], outline="#ffffff", width=8)
            if k % 3 == 0: d.polygon([(60, 250), (128, 220), (196, 250), (196, 120), (128, 150), (60, 120)], fill=cs[1]); d.line([(128, 150), (128, 250)], "#ffffff", 6)
            elif k % 3 == 1: d.ellipse([58, 80, 198, 220], fill=cs[1]); d.rectangle([90, 240, 166, 300], cs[2])
            else: [d.rectangle([40 + j * 46, 110 + (j % 2) * 30, 76 + j * 46, 290], cs[1 + j % 3]) for j in range(4)]
        return f
    for k in range(6): M[f"poster{k}"] = imat(f"lb_poster{k}", tex(f"lb_poster{k}", 256, 360, poster(k)), 0.6, emis=0.1)
    def vend(d, im):
        d.rectangle([0, 0, 256, 480], "#f4fbff")
        for r in range(3):
            for c in range(6): d.rounded_rectangle([14 + c * 39, 20 + r * 100, 44 + c * 39, 96 + r * 100], 8, fill=PAL[(r * 5 + c * 3) % 12])
            d.rectangle([8, 100 + r * 100, 248, 110 + r * 100], "#1750e0")
        d.rectangle([20, 350, 236, 460], "#24346a"); d.rectangle([150, 370, 220, 400], "#ffcf1a")
    M["vend"] = imat("lb_vend", tex("lb_vend", 256, 480, vend), 0.3, emis=1.2)
    def awn(d, im): [d.rectangle([k * 64, 0, k * 64 + 64, 64], "#e2201c" if k % 2 else "#ffffff") for k in range(8)]
    M["awning"] = imat("lb_awn", tex("lb_awn", 512, 64, awn), 0.8)
    def city(d, im):
        for y in range(256): d.line([(0, y), (512, y)], (int(120 + y * 0.3), int(190 + y * 0.2), 255))
        rs = random.Random(4)
        for k in range(16): x = k * 34 - 10; h = rs.randint(50, 170); c = PAL[rs.randint(0, 11)]; d.rectangle([x, 256 - h, x + 30, 256], c); [d.rectangle([x + 5 + (j % 3) * 8, 256 - h + 8 + (j // 3) * 14, x + 10 + (j % 3) * 8, 256 - h + 16 + (j // 3) * 14], "#fff7c0") for j in range(min(18, (h // 14 - 1) * 3))]
    M["city"] = imat("lb_city", tex("lb_city", 512, 256, city), 0.6, emis=1.3)
    return M

# ================================================================= coloured boxes (books) gathered in one mesh
class Col:
    def __init__(s): s.co = []; s.q = []; s.c = []
    def quad(s, pts, col):
        n = len(s.co); s.co += [tuple(p) for p in pts]; s.q.append((n, n + 1, n + 2, n + 3)); s.c += [col] * 4
    def box(s, o, a, n, s0, s1, t0, t1, z0, z1, col, back=False):
        """a box in a run's frame: along a (s), towards n (t), up (z); o = origin (x, y)"""
        P = lambda ss, tt, zz: (o[0] + a[0] * ss + n[0] * tt, o[1] + a[1] * ss + n[1] * tt, zz)
        s.quad([P(s0, t1, z0), P(s1, t1, z0), P(s1, t1, z1), P(s0, t1, z1)], col)
        s.quad([P(s0, t0, z1), P(s1, t0, z1), P(s1, t1, z1), P(s0, t1, z1)], col)
        s.quad([P(s0, t0, z0), P(s0, t1, z0), P(s0, t1, z1), P(s0, t0, z1)], col); s.quad([P(s1, t1, z0), P(s1, t0, z0), P(s1, t0, z1), P(s1, t1, z1)], col)
        if back: s.quad([P(s1, t0, z0), P(s0, t0, z0), P(s0, t0, z1), P(s1, t0, z1)], col); s.quad([P(s0, t0, z0), P(s1, t0, z0), P(s1, t1, z0), P(s0, t1, z0)], col)
    def done(s, name, C, mat):
        co = np.asarray(s.co, np.float32); f = np.asarray(s.q, np.int32); me = bpy.data.meshes.new(name)
        me.vertices.add(len(co)); me.vertices.foreach_set("co", co.ravel()); me.loops.add(f.size); me.loops.foreach_set("vertex_index", f.ravel())
        me.polygons.add(len(f)); me.polygons.foreach_set("loop_start", (np.arange(len(f)) * 4).astype(np.int32)); me.polygons.foreach_set("loop_total", np.full(len(f), 4, np.int32))
        me.update(calc_edges=True)
        a = me.attributes.new("tint", "FLOAT_COLOR", "POINT"); a.data.foreach_set("color", np.asarray([hexc(c) for c in s.c], np.float32).ravel())
        me.materials.append(mat); ob = bpy.data.objects.new(name, me); C.objects.link(ob); return ob

def book_row(B, o, a, L, z, hmax, rs, depth=0.30):
    """a row of books standing on a shelf board: spines towards n = a x z"""
    n = (a[1], -a[0]); s = 0.012
    while s < L - 0.03:
        r = rs.rand()
        if r < 0.05: s += rs.uniform(0.04, 0.16); continue                       # a gap
        if r < 0.11 and s < L - 0.3:                                           # a flat pile
            w = rs.uniform(0.2, 0.26); zz = z
            for _ in range(rs.randint(2, 6)): t = rs.uniform(0.028, 0.05); B.box(o, a, n, s, s + w, 0.05, depth - rs.uniform(0.01, 0.04), zz, zz + t, PAL[rs.randint(len(PAL))]); zz += t
            s += w + 0.012; continue
        w = rs.uniform(0.02, 0.048); h = hmax * rs.uniform(0.62, 0.96); tf = depth - rs.uniform(0.012, 0.06); col = PAL[rs.randint(len(PAL))]
        B.box(o, a, n, s, s + w, 0.05, tf, z, z + h, col)
        P = lambda ss, tt, zz: (o[0] + a[0] * ss + n[0] * tt, o[1] + a[1] * ss + n[1] * tt, zz)
        k = rs.rand()
        if k < 0.6: z0, z1 = z + h * rs.uniform(0.5, 0.6), z + h * rs.uniform(0.7, 0.82); B.quad([P(s + w * 0.14, tf + 0.0012, z0), P(s + w * 0.86, tf + 0.0012, z0), P(s + w * 0.86, tf + 0.0012, z1), P(s + w * 0.14, tf + 0.0012, z1)], LAB[rs.randint(len(LAB))])
        if k > 0.3: z0 = z + h * 0.08; B.quad([P(s, tf + 0.0012, z0), P(s + w, tf + 0.0012, z0), P(s + w, tf + 0.0012, z0 + 0.018), P(s, tf + 0.0012, z0 + 0.018)], LAB[rs.randint(len(LAB))])
        s += w + 0.0015

def obox(mb, o, a, s0, s1, t0, t1, z0, z1, mat):
    n = (a[1], -a[0]); p = (o[0] + a[0] * s0 + n[0] * t0, o[1] + a[1] * s0 + n[1] * t0); q = (o[0] + a[0] * s1 + n[0] * t1, o[1] + a[1] * s1 + n[1] * t1)
    mb.box(p[0], p[1], z0, q[0], q[1], z1, mat)

def shelf(mb, B, o, a, L, M, rs, rows=7, top=2.66, depth=0.30, wood="wood_dk"):
    """a wall of shelves: back panel, uprights every ~1.15 m, boards, books"""
    obox(mb, o, a, 0, L, 0.0, 0.03, 0.0, top + 0.06, M[wood]); nb = max(1, round(L / 1.15)); bw = L / nb; z0 = 0.10; dz = (top - z0) / rows
    obox(mb, o, a, 0, L, 0.0, depth + 0.02, 0.0, z0, M[wood]); obox(mb, o, a, -0.02, L + 0.02, 0.0, depth + 0.04, top, top + 0.06, M[wood])
    for i in range(nb + 1): obox(mb, o, a, i * bw - 0.02, i * bw + 0.02, 0.0, depth + 0.01, 0.0, top, M[wood])
    for r in range(rows):
        z = z0 + r * dz
        if r: obox(mb, o, a, 0, L, 0.0, depth, z - 0.025, z, M[wood])
        for i in range(nb):
            oo = (o[0] + a[0] * (i * bw + 0.02), o[1] + a[1] * (i * bw + 0.02)); book_row(B, oo, a, bw - 0.04, z, dz - 0.06, rs, depth)

def pile(B, x, y, z, rs, n=None, w=0.22, d=0.3):
    for _ in range(n or rs.randint(4, 11)):
        t = rs.uniform(0.03, 0.055); jx, jy = rs.uniform(-0.025, 0.025), rs.uniform(-0.025, 0.025)
        B.box((x + jx - w / 2, y + jy - d / 2), (1, 0), (0, 1), 0, w, 0, d, z, z + t, PAL[rs.randint(len(PAL))], back=True); z += t
    return z

def lantern(mb, x, y, z, M, r=0.2, mat="lantern", cord=0.3):
    mb.sphere((x, y, z), r, M[mat], 14, 8, (1, 1, 1.18)); mb.cyl((x, y, z + r * 1.1), (x, y, z + r * 1.26), r * 0.5, M["black"], 10); mb.cyl((x, y, z - r * 1.26), (x, y, z - r * 1.1), r * 0.5, M["black"], 10)
    mb.cyl((x, y, z + r * 1.26), (x, y, z + r * 1.26 + cord), 0.008, M["black"], 5); mb.cyl((x, y, z - r * 1.6), (x, y, z - r * 1.26), 0.012, M["gold"], 5)

def light(C, name, kind, loc, energy, color=(1, 1, 1), size=0.1, size_y=None, look=None, cam=False):
    ld = bpy.data.lights.new(name, kind); ld.energy = energy; ld.color = color
    if kind == "AREA":
        ld.size = size
        if size_y: ld.shape = "RECTANGLE"; ld.size_y = size_y
    else: ld.shadow_soft_size = size
    ob = bpy.data.objects.new(name, ld); C.objects.link(ob); ob.location = loc
    if look: ob.rotation_mode = "QUATERNION"; ob.rotation_quaternion = (Vector(look) - Vector(loc)).to_track_quat("-Z", "Y")
    ob.visible_camera = cam; return ob

def tiled_roof(mb, x0, x1, ya, za, yb, zb, M, step=0.24, th=0.08):
    """a pitched tile roof between the high edge (ya, za) and the low edge (yb, zb): a slab and round ridges down the slope"""
    for s in (0, 1):
        pts = [(x0, ya, za - s * th), (x1, ya, za - s * th), (x1, yb, zb - s * th), (x0, yb, zb - s * th)]; mb.face(pts if s == 0 else pts[::-1], M["kawara"])
    for x in np.arange(x0 + step / 2, x1, step): mb.cyl((x, ya, za + 0.02), (x, yb, zb + 0.02), 0.045, M["kawara"], 6)
    mb.cyl((x0, yb, zb), (x1, yb, zb), 0.06, M["kawara"], 8); mb.cyl((x0, ya, za + 0.03), (x1, ya, za + 0.03), 0.09, M["kawara"], 8)

def tree(mb, x, y, M, rs, h=3.4, leaf="pink", n=16, r=0.75):
    mb.cyl((x, y, 0), (x + 0.15, y, h * 0.55), 0.16, M["wood_dk"], 8, r1=0.1)
    for k in range(4): a = k * 1.6 + 0.4; mb.cyl((x + 0.15, y, h * 0.5), (x + 0.15 + 0.9 * math.cos(a), y + 0.7 * math.sin(a), h * 0.85), 0.07, M["wood_dk"], 6, r1=0.03)
    for k in range(n):
        a = rs.uniform(0, 6.28); d = rs.uniform(0, 1.2); mb.sphere((x + 0.15 + d * math.cos(a), y + d * 0.8 * math.sin(a), h * rs.uniform(0.78, 1.12)), r * rs.uniform(0.6, 1.0), M[leaf], 9, 6)

# ================================================================= the bookshop
def build_shop(M, rs):
    C = bk.collection("shop"); mb = MB("shop"); B = Col()
    mb.box(-SX - 0.2, 0.0, -0.1, SX + 0.2, SD + 1.9, 0.0, M["wood"], top=M["floor"])                      # floor
    mb.box(-SX - 0.2, -0.02, SH, SX + 0.2, SD + 1.9, SH + 0.15, M["ceil"])                                # ceiling
    for y in np.arange(0.9, SD, 1.5): mb.box(-SX, y - 0.07, SH - 0.2, SX, y + 0.07, SH, M["wood_dk"])    # beams
    mb.box(-SX - 0.2, 0.0, 0.0, -SX, SD + 1.9, SH, M["plaster"]); mb.box(SX, 0.0, 0.0, SX + 0.2, SD + 1.9, SH, M["plaster"])   # side walls
    # back wall with the WC doorway (x -0.45..0.45, z 0..2.05) and the small tiled room behind
    mb.box(-SX, SD, 0.0, -0.45, SD + 0.14, SH, M["plaster"]); mb.box(0.45, SD, 0.0, SX, SD + 0.14, SH, M["plaster"]); mb.box(-0.45, SD, 2.05, 0.45, SD + 0.14, SH, M["plaster"])
    for s in (-1, 1): mb.box(s * 0.45 - 0.05, SD - 0.03, 0.0, s * 0.45 + 0.05, SD + 0.16, 2.1, M["wood_lt"])
    mb.box(-0.5, SD - 0.03, 2.05, 0.5, SD + 0.16, 2.15, M["wood_lt"])
    mb.box(-0.9, SD + 0.14, 0.0, -0.75, SD + 1.9, SH, M["tile"]); mb.box(0.75, SD + 0.14, 0.0, 0.9, SD + 1.9, SH, M["tile"]); mb.box(-0.9, SD + 1.75, 0.0, 0.9, SD + 1.9, SH, M["tile"])
    mb.box(-0.75, SD + 0.14, 0.0, 0.75, SD + 1.75, 0.012, M["white"])
    # the toilet: bowl, lid up, cistern, paper roll
    ty = SD + 1.25; mb.cyl((0, ty, 0), (0, ty, 0.38), 0.19, M["porc"], 14, r1=0.23); mb.cyl((0, ty, 0.38), (0, ty, 0.42), 0.24, M["porc"], 14)
    mb.box(-0.22, ty + 0.2, 0.42, 0.22, ty + 0.25, 0.86, M["porc"]); mb.box(-0.24, ty + 0.26, 0.3, 0.24, ty + 0.48, 0.95, M["porc"]); mb.cyl((0.1, ty + 0.37, 0.95), (0.1, ty + 0.37, 0.99), 0.03, M["steel"], 8)
    mb.cyl((0.62, SD + 0.9, 0.75), (0.74, SD + 0.9, 0.75), 0.06, M["paper"], 10)
    # the WC sign over the door
    mb.box(-0.42, SD - 0.07, 2.28, 0.42, SD - 0.01, 2.72, M["wood_dk"])
    mb.face([(-0.38, SD - 0.072, 2.31), (0.38, SD - 0.072, 2.31), (0.38, SD - 0.072, 2.69), (-0.38, SD - 0.072, 2.69)], M["wc"], uvs=[(0, 0), (1, 0), (1, 1), (0, 1)])
    # shelves: left wall, right wall (behind the counter zone a short one), back wall on both sides of the WC
    shelf(mb, B, (-SX, 0.5), (0, 1), SD - 0.5, M, rs)
    shelf(mb, B, (SX, SD), (0, -1), SD - 3.1, M, rs)
    shelf(mb, B, (-SX + 0.32, SD), (1, 0), SX - 0.32 - 0.6, M, rs); shelf(mb, B, (0.6, SD), (1, 0), SX - 0.32 - 0.6, M, rs)
    shelf(mb, B, (SX, 2.6), (0, -1), 1.9, M, rs, rows=3, top=2.66 - 4 * 0.366, wood="wood")          # low shelf behind the counter... books on top:
    # front wall (y = 0): door x -0.55..0.55 (z 0..2.25), windows on both sides (z 0.95..2.3)
    for x0, x1 in ((-SX, -2.05), (-0.8, -0.55), (0.55, 0.8), (2.05, SX)): mb.box(x0, -0.12, 0.0, x1, 0.0, SH, M["verm"])
    for x0, x1 in ((-2.05, -0.8), (0.8, 2.05)):
        mb.box(x0, -0.12, 0.0, x1, 0.0, 0.95, M["wood"]); mb.box(x0, -0.12, 2.3, x1, 0.0, SH, M["verm"])
        for k in range(1, 3): xm = x0 + (x1 - x0) * k / 3; mb.box(xm - 0.015, -0.09, 0.95, xm + 0.015, -0.03, 2.3, M["verm"])
        mb.box(x0, -0.09, 1.62, x1, -0.03, 1.65, M["verm"]); mb.box(x0 - 0.02, -0.16, 0.92, x1 + 0.02, 0.04, 0.97, M["wood_lt"])
    mb.box(-0.55, -0.12, 2.25, 0.55, 0.0, SH, M["verm"])
    # the counter (front right): x 1.05..2.0, y 0.9..2.5
    mb.box(1.05, 0.9, 0.0, 2.0, 2.5, 0.98, M["wood"]); mb.box(1.0, 0.85, 0.98, 2.0, 2.55, 1.03, M["wood_lt"])
    for k in range(4): mb.box(1.045, 1.0 + k * 0.38, 0.1, 1.05, 1.3 + k * 0.38, 0.9, M["wood_dk"])
    # till, lucky cat, lamp, piles
    mb.box(1.3, 1.9, 1.03, 1.72, 2.3, 1.2, M["gold"]); mb.box(1.34, 2.12, 1.2, 1.68, 2.28, 1.38, M["gold"]); mb.box(1.36, 1.93, 1.2, 1.66, 2.1, 1.215, M["black"])
    cx, cy, cz = 1.32, 1.12, 1.03
    mb.sphere((cx, cy, cz + 0.1), 0.1, M["white"], 12, 8, (1, 1, 1.05)); mb.sphere((cx, cy, cz + 0.25), 0.085, M["white"], 12, 8)
    for s in (-1, 1): mb.cyl((cx + s * 0.05, cy, cz + 0.31), (cx + s * 0.06, cy, cz + 0.37), 0.03, M["white"], 6, r1=0.002)
    mb.cyl((cx, cy, cz + 0.175), (cx, cy, cz + 0.195), 0.075, M["red"], 12); mb.sphere((cx, cy - 0.075, cz + 0.17), 0.022, M["gold"], 8, 5)
    mb.cyl((cx - 0.09, cy - 0.02, cz + 0.2), (cx - 0.11, cy - 0.04, cz + 0.36), 0.03, M["white"], 8); mb.sphere((cx - 0.11, cy - 0.04, cz + 0.37), 0.036, M["white"], 8, 5)
    mb.cyl((1.75, 1.2, 1.03), (1.75, 1.2, 1.3), 0.012, M["gold"], 6); mb.cyl((1.75, 1.2, 1.3), (1.75, 1.2, 1.42), 0.11, M["green"], 12, r1=0.05); mb.sphere((1.75, 1.2, 1.3), 0.04, M["lamp"], 8, 5)
    pile(B, 1.6, 1.55, 1.03, rs, 5); pile(B, 1.25, 1.55, 1.03, rs, 3)
    for k in range(9): pile(B, 1.2 + (k % 3) * 0.3, 2.62 + (k // 3) * 0.0, 2.66 - 4 * 0.366 + 0.06, rs, 2 + k % 3) if k < 3 else None
    # floor piles along the shelves, a step stool, a rolling ladder, a plant, a "new books" table by the left window
    for y in (1.6, 3.3, 3.62, 5.9, 8.2, 8.5, 10.6): pile(B, -SX + 0.5 + 0.05 * math.sin(y * 7), y, 0.0, rs)
    for y in (4.2, 6.6, 6.92, 9.4, 11.2): pile(B, SX - 0.5 - 0.05 * math.sin(y * 5), y, 0.0, rs)
    mb.box(-1.95, 0.25, 0.0, -0.95, 0.95, 0.62, M["wood_lt"]); mb.box(-2.0, 0.2, 0.62, -0.9, 1.0, 0.67, M["wood"])
    for i in range(4):
        for j in range(2): pile(B, -1.82 + i * 0.26, 0.42 + j * 0.34, 0.67, rs, 2 + (i + j) % 3, 0.2, 0.28)
    ly = 7.4; lx = SX - 0.34                                                                              # ladder leaning on the right shelves
    for s in (-1, 1): mb.cyl((lx - 0.55, ly + s * 0.2, 0.0), (lx, ly + s * 0.2, 2.6), 0.022, M["wood_lt"], 6)
    for k in range(1, 9): t = k / 9; mb.cyl((lx - 0.55 * (1 - t), ly - 0.2, 2.6 * t), (lx - 0.55 * (1 - t), ly + 0.2, 2.6 * t), 0.016, M["wood_lt"], 6)
    mb.cyl((-1.75, 11.45, 0), (-1.75, 11.45, 0.32), 0.14, M["pot"], 10, r1=0.18)
    for k in range(7): mb.sphere((-1.75 + 0.14 * math.cos(k * 0.9), 11.45 + 0.14 * math.sin(k * 0.9), 0.5 + 0.09 * (k % 3)), 0.14, M["leaf"], 8, 5)
    # lanterns down the aisle, alternating red and cream; posters high on the walls over the shelves
    for k, y in enumerate((1.7, 3.6, 5.5, 7.4, 9.3, 11.0)): lantern(mb, -0.75 if k % 2 else 0.75, y, 2.62, M, 0.19, "lantern" if k % 2 == 0 else "lantern_w", 0.3)
    for k in range(6):
        y = 1.3 + k * 1.9; s = -1 if k % 2 else 1; x = s * (SX - 0.004)
        mb.face([(x, y - s * 0.19, 2.76), (x, y + s * 0.19, 2.76), (x, y + s * 0.19, 3.16), (x, y - s * 0.19, 3.16)], M[f"poster{k}"], uvs=[(0, 0), (1, 0), (1, 1), (0, 1)])
    mb.done(C); B.done("shop_books", C, M["books"])
    # lights: warm panels under the ceiling, a cool one in the WC
    L = bk.collection("shoplights")
    for y in (1.6, 4.4, 7.2, 10.0): light(L, "shop_a", "AREA", (0, y, SH - 0.22), 190, (1.0, 0.92, 0.78), 1.5, 1.1, look=(0, y, 0))
    for s in (-1, 1):
        for y in (2.5, 6.0, 9.5): light(L, "shop_w", "AREA", (s * 0.4, y, 2.2), 55, (1.0, 0.95, 0.86), 0.8, 1.6, look=(s * SX, y, 1.3))
    light(L, "wc_a", "AREA", (0, SD + 0.9, SH - 0.3), 60, (0.85, 1.0, 1.0), 0.8, 0.8, look=(0, SD + 0.9, 0))
    # the closed WC door (toggled): a wooden door with an "OCUPADO" plate
    D = bk.collection("wcdoor"); md = MB("wc_door"); md.box(-0.45, SD - 0.01, 0.0, 0.45, SD + 0.05, 2.05, M["wood_lt"])
    for z0, z1 in ((0.15, 0.95), (1.1, 1.9)): md.box(-0.33, SD - 0.02, z0, 0.33, SD - 0.008, z1, M["wood"])
    md.face([(-0.26, SD - 0.022, 1.42), (0.26, SD - 0.022, 1.42), (0.26, SD - 0.022, 1.58), (-0.26, SD - 0.022, 1.58)], M["ocupado"], uvs=[(0, 0), (1, 0), (1, 1), (0, 1)])
    md.sphere((0.36, SD - 0.05, 1.0), 0.035, M["gold"], 8, 5); o = md.done(D); o.hide_render = True

# ================================================================= the street
def house(mb, x0, x1, M, rs, wall, h1=3.1, h2=5.7, shop=None, depth=7.0):
    """a two-storey row house: front at y = 0"""
    mb.box(x0, 0.0, 0.0, x1, depth, h2, M[wall])
    w = x1 - x0; cx = (x0 + x1) / 2
    for k in range(int(w // 1.5) + 1): x = x0 + 0.1 + k * (w - 0.2) / max(1, int(w // 1.5)); mb.box(x - 0.06, -0.05, 0.0, x + 0.06, 0.0, h2, M["wood_dk"])
    mb.box(x0, -0.06, h1 - 0.1, x1, 0.0, h1 + 0.1, M["wood_dk"])
    # upper windows with shoji
    for k in range(max(1, int(w // 2.2))):
        xa = x0 + 0.5 + k * 2.2; xb = min(xa + 1.5, x1 - 0.4)
        mb.face([(xa, -0.03, h1 + 0.75), (xb, -0.03, h1 + 0.75), (xb, -0.03, h1 + 1.95), (xa, -0.03, h1 + 1.95)], M["shoji"], uvs=[(0, 0), (1.5, 0), (1.5, 1), (0, 1)])
        mb.box(xa - 0.06, -0.09, h1 + 0.66, xb + 0.06, 0.0, h1 + 0.75, M["wood_dk"]); mb.box(xa - 0.06, -0.09, h1 + 1.95, xb + 0.06, 0.0, h1 + 2.03, M["wood_dk"])
        for j in range(5): mb.box(xa + j * (xb - xa) / 4 - 0.02, -0.16, h1 + 0.5, xa + j * (xb - xa) / 4 + 0.02, -0.12, h1 + 1.05, M["wood_dk"])
        mb.box(xa - 0.06, -0.17, h1 + 1.02, xb + 0.06, -0.11, h1 + 1.07, M["wood_dk"])
    tiled_roof(mb, x0 - 0.15, x1 + 0.15, 0.25, h1 + 0.52, -1.15, h1 + 0.02, M)                     # the eave over the ground floor
    tiled_roof(mb, x0 - 0.2, x1 + 0.2, 3.2, h2 + 1.0, -0.7, h2 - 0.05, M)                            # the main roof
    if shop == "awning":
        mb.face([(x0 + 0.4, -0.05, 2.75), (x1 - 0.4, -0.05, 2.75), (x1 - 0.4, -1.25, 2.25), (x0 + 0.4, -1.25, 2.25)], M["awning"], uvs=[(0, 1), (w, 1), (w, 0), (0, 0)])
        mb.box(x0 + 0.6, -0.04, 0.0, x1 - 0.6, 0.0, 2.2, M["wood_lt"])
        for k in range(4): xa = x0 + 0.7 + k * (w - 1.4) / 4; mb.face([(xa + 0.05, -0.045, 0.3), (xa + (w - 1.4) / 4 - 0.05, -0.045, 0.3), (xa + (w - 1.4) / 4 - 0.05, -0.045, 2.1), (xa + 0.05, -0.045, 2.1)], M["shoji"], uvs=[(0, 0), (1, 0), (1, 2), (0, 2)])
    elif shop == "plain":
        mb.box(cx - 0.7, -0.04, 0.0, cx + 0.7, 0.0, 2.15, M["wood"]); mb.face([(cx - 0.6, -0.045, 0.2), (cx + 0.6, -0.045, 0.2), (cx + 0.6, -0.045, 2.05), (cx - 0.6, -0.045, 2.05)], M["shoji"], uvs=[(0, 0), (1, 0), (1, 2), (0, 2)])

def build_street(M, rs):
    C = bk.collection("street"); mb = MB("street"); B = Col()
    mb.box(-60, -40, -0.2, 60, -1.6, 0.0, M["asphalt"]); mb.box(-60, -1.6, -0.2, 60, 0.0, 0.03, M["pave"])
    mb.box(-60, -1.72, 0.0, 60, -1.6, 0.035, M["white"]); mb.box(-60, -6.6, 0.0, 60, -6.45, 0.004, M["white"])
    for x in np.arange(-58, 60, 1.2): mb.box(x, -1.6, 0.03, x + 0.02, 0.0, 0.032, M["asphalt"])
    # the bookshop's own front above the shop: upper floor, eave, roof, signs, noren, lanterns
    mb.box(-SX - 0.2, 0.0, SH + 0.15, SX + 0.2, 6.0, 5.75, M["plaster"])
    for x in (-SX - 0.2, -0.9, 0.9, SX + 0.14): mb.box(x, -0.05, SH, x + 0.06, 0.0, 5.75, M["verm"])
    for xa, xb in ((-1.9, -0.95), (0.95, 1.9)):
        mb.face([(xa, -0.03, 3.95), (xb, -0.03, 3.95), (xb, -0.03, 5.15), (xa, -0.03, 5.15)], M["shoji"], uvs=[(0, 0), (1, 0), (1, 1), (0, 1)])
        mb.box(xa - 0.06, -0.09, 3.87, xb + 0.06, 0.0, 3.95, M["wood_dk"]); mb.box(xa - 0.06, -0.09, 5.15, xb + 0.06, 0.0, 5.23, M["wood_dk"])
    tiled_roof(mb, -SX - 0.35, SX + 0.35, 0.2, 3.72, -1.2, 3.18, M); tiled_roof(mb, -SX - 0.4, SX + 0.4, 3.2, 6.75, -0.7, 5.7, M)
    mb.box(-0.6, -0.2, 2.42, 0.6, -0.13, 3.02, M["gold"])                                               # the board over the door
    mb.face([(-0.2, -0.204, 2.46), (0.2, -0.204, 2.46), (0.2, -0.204, 2.98), (-0.2, -0.204, 2.98)], M["noren"], uvs=[(0, 0), (1, 0), (1, 1), (0, 1)])
    for k in range(3):                                                                                     # the noren: three short cloth strips
        xa = -0.54 + k * 0.365; mb.face([(xa, -0.14, 1.93), (xa + 0.35, -0.14, 1.93), (xa + 0.35, -0.14, 2.28), (xa, -0.14, 2.28)], M["noren"], uvs=[(0, 0), (1, 0), (1, 1), (0, 1)])
    mb.cyl((-0.6, -0.14, 2.29), (0.6, -0.14, 2.29), 0.014, M["wood_lt"], 6)
    mb.box(SX - 0.02, -0.5, 1.15, SX + 0.04, -0.14, 2.75, M["wood_dk"])                                    # the vertical sign at the right corner, facing the street
    mb.face([(SX - 0.3, -0.52, 1.2), (SX + 0.3, -0.52, 1.2), (SX + 0.3, -0.52, 2.7), (SX - 0.3, -0.52, 2.7)], M["sign_hon"], uvs=[(0, 0), (1, 0), (1, 1), (0, 1)])
    mb.box(SX - 0.32, -0.515, 1.17, SX + 0.32, -0.47, 2.73, M["wood_dk"])
    for x in (-1.9, -1.15, 1.15, 1.9): lantern(mb, x, -0.75, 2.72, M, 0.15, "lantern", 0.18)
    # the bargain cart under the left window, pots by the door
    mb.box(-2.0, -0.78, 0.5, -0.85, -0.16, 0.56, M["wood_lt"]); mb.box(-2.0, -0.78, 0.56, -0.85, -0.74, 0.74, M["wood_lt"]); mb.box(-2.0, -0.2, 0.56, -0.85, -0.16, 0.74, M["wood_lt"])
    for x in (-1.92, -0.93):
        for y in (-0.72, -0.22): mb.box(x - 0.03, y - 0.03, 0.0, x + 0.03, y + 0.03, 0.5, M["wood_lt"])
    for j in range(2): book_row(B, (-1.97, -0.2 - j * 0.27), (1, 0), 1.09, 0.56, 0.24, rs, 0.25)
    for x in (-0.78, 0.78):
        mb.cyl((x, -0.38, 0.03), (x, -0.38, 0.34), 0.13, M["pot"], 10, r1=0.17)
        for k in range(6): mb.sphere((x + 0.1 * math.cos(k * 1.05), -0.38 + 0.1 * math.sin(k * 1.05), 0.5 + 0.08 * (k % 3)), 0.13, M["leaf"], 8, 5)
    # the red postbox (x 1.75), the vending machine (x 3.9), the cherry tree (x -3.5), utility poles and wires
    px, py = 1.75, -0.95; mb.cyl((px, py, 0.03), (px, py, 0.16), 0.26, M["black"], 14); mb.cyl((px, py, 0.16), (px, py, 1.22), 0.22, M["red"], 16); mb.cyl((px, py, 1.22), (px, py, 1.3), 0.25, M["red"], 16, r1=0.2)
    mb.sphere((px, py, 1.3), 0.2, M["red"], 14, 6, (1, 1, 0.45)); mb.box(px - 0.12, py - 0.225, 0.98, px + 0.12, py - 0.2, 1.03, M["black"]); mb.box(px - 0.1, py - 0.225, 0.62, px + 0.1, py - 0.215, 0.86, M["white"])
    vx = 3.9; mb.box(vx - 0.5, -0.75, 0.03, vx + 0.5, -0.08, 1.9, M["blue"]); mb.face([(vx - 0.44, -0.752, 0.2), (vx + 0.44, -0.752, 0.2), (vx + 0.44, -0.752, 1.82), (vx - 0.44, -0.752, 1.82)], M["vend"], uvs=[(0, 0), (1, 0), (1, 1), (0, 1)])
    tree(mb, -3.5, -0.9, M, rs); tree(mb, 9.5, -0.9, M, rs, 3.8); tree(mb, -12.0, -0.95, M, rs, 3.2)
    for x in (-6.3, 6.6, 19.0, -19.0):
        mb.cyl((x, -1.35, 0), (x, -1.35, 8.2), 0.11, M["wood_dk"], 8, r1=0.08); mb.box(x - 0.9, -1.4, 7.4, x + 0.9, -1.3, 7.5, M["wood_dk"]); mb.box(x - 0.6, -1.4, 6.8, x + 0.6, -1.3, 6.88, M["wood_dk"])
    for dx, z in ((-0.8, 7.52), (0.0, 7.52), (0.8, 7.52), (-0.5, 6.9), (0.5, 6.9)): mb.cyl((-40, -1.35 + 0.0, z), (40, -1.35, z), 0.012, M["black"], 4)
    # neighbours: a row of houses on both sides
    cols = ["plaster_y", "plaster_t", "plaster_p", "plaster", "plaster_b", "plaster_y", "plaster_t", "plaster_p"]
    x = SX + 0.25
    for k in range(7): w = [5.6, 4.8, 6.4, 5.0, 6.0, 5.2, 6.0][k]; house(mb, x, x + w, M, rs, cols[k], shop=["plain", "awning", "plain", "awning", "plain", "plain", "awning"][k]); x += w + 0.06
    x = -SX - 0.25
    for k in range(7): w = [5.8, 5.2, 6.0, 4.8, 6.2, 5.4, 6.0][k]; house(mb, x - w, x, M, rs, cols[(k + 4) % 8], shop=["awning", "plain", "awning", "plain", "plain", "awning", "plain"][k]); x -= w + 0.06
    for x in (-5.4, 6.2, 12.0, -9.5): lantern(mb, x, -0.9, 2.5, M, 0.17, "lantern_w" if x > 0 else "lantern", 0.2)
    # the other side of the street (seen through the door and the windows): simple coloured houses facing +y
    x = -44.0; k = 0
    while x < 44:
        w = [5.5, 4.6, 6.2, 5.0][k % 4]; h = [5.6, 6.4, 5.2, 6.0][k % 4]; wall = cols[(k * 3 + 1) % 8]
        mb.box(x, -17.0, 0.0, x + w, -9.0, h, M[wall]); mb.box(x - 0.2, -17.2, h, x + w + 0.2, -8.4, h + 0.25, M["kawara"]); mb.box(x - 0.15, -9.0, 2.8, x + w + 0.15, -8.2, 2.95, M["kawara"])
        for j in range(2): xa = x + 0.6 + j * (w - 2.6); mb.face([(xa + 1.4, -8.97, 3.6), (xa, -8.97, 3.6), (xa, -8.97, 4.8), (xa + 1.4, -8.97, 4.8)], M["shoji"], uvs=[(0, 0), (1.4, 0), (1.4, 1), (0, 1)])
        mb.face([(x + w - 0.7, -8.97, 0.2), (x + 0.7, -8.97, 0.2), (x + 0.7, -8.97, 2.3), (x + w - 0.7, -8.97, 2.3)], M["shoji"], uvs=[(0, 0), (w - 1.4, 0), (w - 1.4, 2), (0, 2)])
        mb.box(x, -9.03, 0.0, x + 0.12, -8.97, h, M["wood_dk"]); x += w + 0.06; k += 1
    mb.box(-60, -9.0, -0.2, 60, -7.6, 0.03, M["pave"])
    for xx in (-4.0, 7.5, 13.0): tree(mb, xx, -8.2, M, rs, 3.3, "leaf")
    # far behind: wooded hills and a red pagoda
    for k in range(22): a = rs.uniform(-70, 70); mb.sphere((a, rs.uniform(45, 95), rs.uniform(-6, 2)), rs.uniform(12, 22), M["hill"], 12, 7, (1.5, 1, 0.75))
    gx, gy = -8.0, 34.0
    for k in range(5):
        z = 7.0 + k * 3.0; w = 3.4 - k * 0.45; mb.box(gx - w / 2, gy - w / 2, z, gx + w / 2, gy + w / 2, z + 2.2, M["red"]); mb.box(gx - w * 0.9, gy - w * 0.9, z + 2.2, gx + w * 0.9, gy + w * 0.9, z + 2.5, M["kawara"])
    mb.cyl((gx, gy, 22.0), (gx, gy, 26.0), 0.12, M["gold"], 6); mb.box(gx - 1.7, gy - 1.7, 0, gx + 1.7, gy + 1.7, 7.0, M["plaster"])
    mb.done(C); B.done("street_books", C, M["books"])
    L = bk.collection("streetlights"); light(L, "front_a", "AREA", (0, -2.2, 2.0), 220, (1.0, 0.93, 0.8), 3.0, 1.4, look=(0, 0, 1.4))
    # the big neon WC sign on the bookshop's front (toggled)
    N = bk.collection("neonc"); mn = MB("neon"); mn.box(-1.5, -0.42, 3.75, 1.5, -0.3, 5.3, M["black"])
    mn.face([(-1.44, -0.424, 3.8), (1.44, -0.424, 3.8), (1.44, -0.424, 5.25), (-1.44, -0.424, 5.25)], M["neon"], uvs=[(0, 0), (1, 0), (1, 1), (0, 1)])
    for x in (-1.2, 1.2): mn.cyl((x, -0.3, 4.5), (x, 0.0, 4.5), 0.03, M["steel"], 6)
    o = mn.done(N); o.hide_render = True

# ================================================================= the magazine office
def build_office(M, rs):
    C = bk.collection("office"); mb = MB("office"); B = Col(); x0, x1, y1, H = OX - 2.5, OX + 2.5, 6.0, 3.0
    mb.box(x0 - 0.2, -3.0, -0.1, x1 + 0.2, y1, 0.0, M["wood"], top=M["ofloor"]); mb.box(x0 - 0.2, -3.0, H, x1 + 0.2, y1 + 0.2, H + 0.15, M["ceil"])
    for xa, xb in ((x0 - 0.2, x0), (x1, x1 + 0.2)): mb.box(xa, -3.0, 0.0, xb, y1 + 0.2, 1.0, M["teal"]); mb.box(xa, -3.0, 1.0, xb, y1 + 0.2, H, M["cream"])
    mb.box(x0, -3.2, -0.1, x1, -3.0, H, M["cream"])                                                       # the wall behind the camera
    # back wall with a big window on the city
    mb.box(x0, y1, 0.0, x1, y1 + 0.2, 1.0, M["teal"]); mb.box(x0, y1, 2.55, x1, y1 + 0.2, H, M["cream"])
    mb.box(x0, y1, 1.0, OX - 1.5, y1 + 0.2, 2.55, M["cream"]); mb.box(OX + 1.5, y1, 1.0, x1, y1 + 0.2, 2.55, M["cream"])
    mb.face([(OX - 1.5, y1 + 0.18, 1.0), (OX + 1.5, y1 + 0.18, 1.0), (OX + 1.5, y1 + 0.18, 2.55), (OX - 1.5, y1 + 0.18, 2.55)], M["city"], uvs=[(0, 0), (1, 0), (1, 1), (0, 1)])
    mb.box(OX - 1.56, y1 - 0.04, 0.94, OX + 1.56, y1 + 0.02, 1.0, M["white"]); mb.box(OX - 1.56, y1 - 0.04, 2.55, OX + 1.56, y1 + 0.02, 2.61, M["white"])
    for x in (OX - 1.53, OX - 0.5, OX + 0.5, OX + 1.53): mb.box(x - 0.03, y1 - 0.04, 1.0, x + 0.03, y1 + 0.02, 2.55, M["white"])
    for k in range(7): mb.box(OX - 1.5, y1 - 0.03, 2.5 - k * 0.08, OX + 1.5, y1 - 0.01, 2.53 - k * 0.08, M["cream"])   # blinds, half up
    # the desk (top z 0.76) with a typewriter, a lamp, piles of magazines, a mug; the editor sits behind it (y 4.3)
    dx0, dx1, dy0, dy1 = OX - 1.0, OX + 1.0, 3.3, 4.0
    mb.box(dx0, dy0, 0.72, dx1, dy1, 0.76, M["wood_lt"]); mb.box(dx0 + 0.05, dy0 + 0.03, 0.0, dx0 + 0.5, dy1 - 0.03, 0.72, M["wood"]); mb.box(dx1 - 0.5, dy0 + 0.03, 0.0, dx1 - 0.05, dy1 - 0.03, 0.72, M["wood"])
    mb.box(dx0 + 0.5, dy0 + 0.03, 0.1, dx1 - 0.5, dy0 + 0.06, 0.72, M["wood"])
    for k in range(3): mb.box(dx0 + 0.1, dy0 + 0.02, 0.12 + k * 0.2, dx0 + 0.45, dy0 + 0.03, 0.28 + k * 0.2, M["wood_dk"]); mb.sphere((dx0 + 0.275, dy0 + 0.015, 0.2 + k * 0.2), 0.015, M["gold"], 6, 4)
    tx, ty = OX + 0.42, 3.66                                                                              # typewriter
    mb.box(tx - 0.2, ty - 0.17, 0.76, tx + 0.2, ty + 0.17, 0.84, M["teal"]); mb.box(tx - 0.19, ty + 0.03, 0.84, tx + 0.19, ty + 0.17, 0.93, M["teal"]); mb.cyl((tx - 0.24, ty + 0.12, 0.95), (tx + 0.24, ty + 0.12, 0.95), 0.03, M["black"], 10)
    mb.face([(tx - 0.12, ty + 0.13, 0.95), (tx + 0.12, ty + 0.13, 0.95), (tx + 0.12, ty + 0.2, 1.22), (tx - 0.12, ty + 0.2, 1.22)], M["paper"])
    for r in range(3):
        for c in range(9): mb.cyl((tx - 0.16 + c * 0.04, ty - 0.13 + r * 0.045, 0.84), (tx - 0.16 + c * 0.04, ty - 0.13 + r * 0.045, 0.855 + r * 0.008), 0.013, M["cream"], 6)
    lx, ly = OX - 0.78, 3.82
    mb.cyl((lx, ly, 0.76), (lx, ly, 0.78), 0.09, M["black"], 10); mb.cyl((lx, ly, 0.78), (lx + 0.12, ly, 1.12), 0.012, M["black"], 6); mb.cyl((lx + 0.12, ly, 1.12), (lx + 0.3, ly - 0.08, 1.22), 0.012, M["black"], 6)
    mb.cyl((lx + 0.3, ly - 0.08, 1.24), (lx + 0.36, ly - 0.12, 1.14), 0.04, M["red"], 10, r1=0.1); mb.sphere((lx + 0.35, ly - 0.115, 1.15), 0.045, M["lamp"], 8, 5)
    pile(B, OX - 0.45, 3.6, 0.76, rs, 7, 0.22, 0.3); pile(B, OX - 0.15, 3.72, 0.76, rs, 4, 0.22, 0.3); pile(B, OX + 0.82, 3.55, 0.76, rs, 5, 0.2, 0.28)
    mb.cyl((OX + 0.05, 3.48, 0.76), (OX + 0.05, 3.48, 0.86), 0.04, M["red"], 10)
    # chair back behind the desk, filing cabinets, shelves of magazines on the side walls, floor piles, a mail sack, a plant, a clock
    mb.box(OX - 0.26, 4.52, 0.45, OX + 0.26, 4.58, 1.25, M["green"]); mb.cyl((OX, 4.5, 0.0), (OX, 4.5, 0.45), 0.03, M["steel"], 6)
    for k in range(2):
        cx0 = x1 - 0.62; cy = 4.6 + k * 0.62; mb.box(cx0, cy, 0.0, x1 - 0.02, cy + 0.58, 1.32, M["steel"])
        for j in range(3): mb.box(cx0 - 0.012, cy + 0.04, 0.08 + j * 0.42, cx0, cy + 0.54, 0.44 + j * 0.42, M["teal"]); mb.box(cx0 - 0.03, cy + 0.22, 0.3 + j * 0.42, cx0 - 0.012, cy + 0.36, 0.33 + j * 0.42, M["black"])
    pile(B, x1 - 0.32, 4.9, 1.32, rs, 6); pile(B, x1 - 0.32, 5.5, 1.32, rs, 3)
    shelf(mb, B, (x0, 2.2), (0, 1), 3.6, M, rs, rows=6, top=2.3, wood="wood")
    shelf(mb, B, (x1, 4.4), (0, -1), 2.6, M, rs, rows=6, top=2.3, wood="wood")
    for (x, y) in ((x0 + 0.55, 1.7), (x0 + 0.5, 5.6), (x1 - 0.5, 1.5), (OX - 1.45, 4.7), (OX + 1.5, 3.3)): pile(B, x, y, 0.0, rs)
    sx_, sy_ = OX - 1.55, 3.3; mb.sphere((sx_, sy_, 0.34), 0.34, M["sack"], 12, 8, (1, 1, 1.05)); mb.cyl((sx_, sy_, 0.66), (sx_, sy_, 0.8), 0.13, M["sack"], 10, r1=0.17)
    mb.cyl((x1 - 0.45, 0.9, 0), (x1 - 0.45, 0.9, 0.36), 0.15, M["pot"], 10, r1=0.2)
    for k in range(9): mb.sphere((x1 - 0.45 + 0.18 * math.cos(k * 0.8), 0.9 + 0.18 * math.sin(k * 0.8), 0.6 + 0.16 * (k % 4)), 0.16, M["leaf"], 8, 5)
    mb.cyl((OX - 2.0, y1 - 0.03, 2.2), (OX - 2.0, y1 - 0.0, 2.2), 0.2, M["white"], 20); mb.cyl((OX - 2.0, y1 - 0.045, 2.2), (OX - 2.0, y1 - 0.03, 2.2), 0.22, M["red"], 20)
    for k in range(4):                                                                                    # covers pinned on the back wall
        x = OX + 1.72 + (k % 2) * 0.34; z = 1.35 + (k // 2) * 0.55; mb.face([(x - 0.14, y1 - 0.004, z), (x + 0.14, y1 - 0.004, z), (x + 0.14, y1 - 0.004, z + 0.42), (x - 0.14, y1 - 0.004, z + 0.42)], M[f"poster{k + 1}"], uvs=[(0, 0), (1, 0), (1, 1), (0, 1)])
    for x in (OX - 1.2, OX + 1.2): mb.box(x - 0.6, 2.4, H - 0.08, x + 0.6, 2.55, H - 0.02, M["lamp"])
    mb.done(C); B.done("office_books", C, M["books"])
    L = bk.collection("officelights")
    for x in (OX - 1.2, OX + 1.2): light(L, "off_a", "AREA", (x, 2.6, H - 0.2), 170, (1.0, 0.97, 0.9), 1.4, 1.0, look=(x, 2.6, 0))
    light(L, "off_w", "AREA", (OX, y1 - 0.3, 1.8), 90, (0.75, 0.88, 1.0), 2.6, 1.3, look=(OX, 0, 1.2))
    light(L, "off_f", "AREA", (OX, -1.5, 2.2), 110, (1.0, 0.95, 0.85), 2.0, 1.2, look=(OX, 4, 1.0))

# ================================================================= build
def build():
    sc = bk.reset(); bk.setup_render(sc, samples=6)
    rs = np.random.RandomState(7); random.seed(7)
    M = mats(); CI.light(sc); print("mats", round(time.time() - T0, 1))
    sun = bpy.data.objects.get("sun"); sun.data.energy = 4.2; sun.data.color = (1.0, 0.95, 0.84)
    build_shop(M, rs); print("shop", round(time.time() - T0, 1))
    build_street(M, rs); print("street", round(time.time() - T0, 1))
    build_office(M, rs); print("office", round(time.time() - T0, 1))
    sc.frame_set(1); bpy.context.preferences.filepaths.save_version = 0
    bpy.ops.wm.save_as_mainfile(filepath="/home/user/libro/sets/libro.blend", compress=True)
    print("SAVED", round(time.time() - T0, 1), "s")

if __name__ == "__main__":
    build()
