# The clubhouse bar of a small English non-league club (2017): loud red patterned carpet, teal walls over amber wood
# panelling, polished wooden counter with brass foot rail, hand pumps, a lit pie warmer full of pies, back bar with
# mirror, bottles, crisps and a till, a wall-mounted flat-screen TV showing a match, bunting, amber-and-brown scarves,
# framed team photos, pennants, a dartboard, fruit machines, banquettes and pub tables at the sides.
# (Transformed from the Spanish bar of the cochinillo reel.)  No characters, no logos, no text.
# Z-up metres; room x -4.5..4.5, y -4..3, z 0..3.1. The counter runs along x at y 0.9..1.5; back wall at y = 3.
import bpy, bmesh, math, random, os, sys
import numpy as np
from mathutils import Vector
sys.path.insert(0, "/home/user/empa")
import bk, kit
from bk import hexc
from kit import light, glass_mat, tplane
bk.TEX = "/home/user/empa/tex/bar"; os.makedirs(bk.TEX, exist_ok=True)      # this set's own texture folder (other sets build in parallel)

X0, X1, Y0, Y1, H = -4.5, 4.5, -4.0, 3.0, 3.1
CX0, CX1, CY0, CY1, CH = -3.4, 3.05, 0.9, 1.5, 1.08      # counter carcass; the top surface is CT
CT = CH + 0.045
TV_C = (1.0, 2.9, 2.25); TV_W = 1.3; TV_H = TV_W * 9 / 16; TV_TILT = math.radians(8)      # screen centre, size, forward tilt
PIE_X, PIE_W, PIE_H, PIE_Y0, PIE_Y1 = -1.0, 0.6, 0.5, 1.0, 1.38                           # pie warmer on the counter
PUMPS = (0.25, 0.5, 0.75, 1.0)                                                           # hand-pump handles (x)
PEND_X = (-2.5, -1.4, -0.3, 0.8, 1.9); PEND_Y = 1.2; PEND_Z = 2.45                        # pendant lamps: lowest point
AMB, BRN, RED, GRN, BLU, YEL, ORG, PNK, TEAL, PUR = "#f7a70f", "#5b2a0d", "#e2241f", "#17a84b", "#1450e0", "#fbd21a", "#f5701a", "#ee4c96", "#0c9c8c", "#7a2fd0"

# ---------------------------------------------------------------- textures (every name starts with emp_)
def fresh_tex():
    """bk.save_png caches by file name: drop this set's own textures (tex/bar only) so that every build regenerates them"""
    for f in os.listdir(bk.TEX):
        if f.startswith("emp_") and f.endswith(".png"): os.remove(os.path.join(bk.TEX, f))

def pil_png(im, name):
    return bk.save_png(np.asarray(im.convert("RGB"), dtype=np.float32) / 255.0, name)

def wood_png(name, c0, c1, N=1024, seed=2):
    y, x = np.mgrid[0:N, 0:N] / N
    n = bk.fbm(N, N, 5, seed=seed, base=3)
    rings = np.sin((y * 14 + n * 1.1 + 0.1 * np.sin(x * 6)) * 2 * np.pi * 4) * 0.5 + 0.5
    fine = bk.fbm(N, N, 3, seed=seed + 1, base=64)
    t = np.clip(rings ** 1.6 * 0.3 + fine * 0.42 + 0.1, 0, 1)[..., None]
    return bk.save_png(np.clip(np.array(c0) * (1 - t) + np.array(c1) * t, 0, 1), name)

def panel_png(name, c0, c1, boards=8, seed=4):
    """varnished tongue-and-groove boards (vertical), each with its own tone"""
    N = 1024; y, x = np.mgrid[0:N, 0:N] / N
    n = bk.fbm(N, N, 5, seed=seed, base=3); rs = np.random.RandomState(seed)
    bi = np.floor(x * boards).astype(int); fx = x * boards - bi
    off = rs.rand(boards)[bi]; tone = (0.86 + 0.28 * rs.rand(boards))[bi]
    rings = np.sin(((x + off * 3) * 20 + n * 2.6 + 0.25 * np.sin(y * 5 + off * 9)) * 2 * np.pi * 3) * 0.5 + 0.5
    fine = bk.fbm(N, N, 3, seed=seed + 1, base=64)
    t = np.clip(rings ** 1.6 * 0.42 + fine * 0.3 + 0.06, 0, 1)[..., None]
    col = (np.array(c0) * (1 - t) + np.array(c1) * t) * tone[..., None]
    e = np.minimum(fx, 1 - fx); col = np.where((e < 0.03)[..., None], col * 0.4, col); col = np.where(((e >= 0.03) & (e < 0.06))[..., None], col * 1.12, col)
    return bk.save_png(np.clip(col, 0, 1), name)

def carpet_png():
    """the loud pub carpet: red ground, gold lattice, navy diamonds with gold flowers, green rosettes"""
    N = 1024; n = 4; y, x = np.mgrid[0:N, 0:N]; c = N // n
    u, v = (x % c) / c - 0.5, (y % c) / c - 0.5
    red = np.array([0.80, 0.05, 0.08]); red2 = np.array([0.60, 0.02, 0.10]); gold = np.array([1.0, 0.74, 0.10]); navy = np.array([0.05, 0.10, 0.46]); grn = np.array([0.03, 0.56, 0.34])
    d = np.abs(u) + np.abs(v); r = np.hypot(u, v); ang = np.arctan2(v, u)
    col = np.ones((N, N, 3)) * red
    col = np.where((np.sin(u * 2 * np.pi * 4) * np.sin(v * 2 * np.pi * 4) > 0.5)[..., None], red2, col)
    col = np.where((np.abs(d - 0.5) < 0.026)[..., None], gold, col)
    col = np.where((d < 0.30)[..., None], navy, col)
    col = np.where((np.abs(d - 0.30) < 0.022)[..., None], gold, col)
    col = np.where((r < 0.17 * np.abs(np.cos(2 * ang)) ** 0.7)[..., None], gold, col)
    col = np.where((r < 0.04)[..., None], red, col)
    rc = np.hypot(0.5 - np.abs(u), 0.5 - np.abs(v))
    col = np.where((rc < 0.095)[..., None], grn, col); col = np.where((rc < 0.045)[..., None], gold, col)
    rs = np.random.RandomState(3); pile = rs.rand(N, N, 1); low = bk.fbm(N, N, 5, seed=11, base=3)[..., None]
    col = col * (0.90 + 0.14 * pile) * (0.93 + 0.12 * low)
    return bk.save_png(np.clip(col, 0, 1), "emp_carpet")

def stripes(name, cols, n=8, horiz=False):
    return kit.stripes_png(name, cols, n=n, horiz=horiz)

def tv_png():
    """the match on the telly: a pitch seen from the high sideline camera, red and amber players, crowd, a score bug (no text)"""
    from PIL import Image, ImageDraw
    W, Hh = 1280, 720
    cp = np.array([52.5, -42.0, 30.0]); tg = np.array([50.0, 27.0, 0.0])
    f = tg - cp; f /= np.linalg.norm(f); r = np.cross(f, [0, 0, 1.0]); r /= np.linalg.norm(r); up = np.cross(r, f)
    th = math.tan(math.radians(46) / 2); tv = th * Hh / W
    j, i = np.meshgrid(np.arange(W), np.arange(Hh)); sx = ((j + 0.5) / W * 2 - 1) * th; sy = (1 - (i + 0.5) / Hh * 2) * tv
    d = f[None, None, :] + sx[..., None] * r + sy[..., None] * up
    t = -cp[2] / np.minimum(d[..., 2], -1e-4)
    px = cp[0] + d[..., 0] * t; py = cp[1] + d[..., 1] * t
    g1 = np.array([0.10, 0.52, 0.14]); g2 = np.array([0.18, 0.66, 0.20])
    st = (np.floor(px / 5.25) % 2)[..., None]; col = g1 * (1 - st) + g2 * st
    lw = 0.11 + 0.0034 * t
    seg = lambda a: np.abs(a) < lw
    inx = (px > -lw) & (px < 105 + lw); iny = (py > -lw) & (py < 68 + lw)
    line = ((seg(py) | seg(py - 68)) & inx) | ((seg(px) | seg(px - 105) | seg(px - 52.5)) & iny)
    line |= seg(np.hypot(px - 52.5, py - 34) - 9.15) | (np.hypot(px - 52.5, py - 34) < 0.3 + lw)
    for gx, sg in ((0, 1), (105, -1)):
        q = (px - gx) * sg
        for dp, wd in ((16.5, 20.16), (5.5, 9.16)):
            line |= (seg(q - dp) & (np.abs(py - 34) < wd + lw)) | (seg(np.abs(py - 34) - wd) & (q > 0) & (q < dp))
        line |= (np.hypot(q - 11, py - 34) < 0.25 + lw) | (seg(np.hypot(q - 11, py - 34) - 9.15) & (q > 16.5))
    col = np.where(line[..., None], np.array([0.97, 0.98, 0.95]), col)
    off = (px < -3.5) | (px > 108.5) | (py < -3.5) | (py > 71.5); col = np.where(off[..., None], np.array([0.07, 0.36, 0.12]), col)
    brd = (py > 73.0) & (py <= 76.5); bc = np.array([[0.90, 0.10, 0.10], [0.98, 0.72, 0.08], [0.10, 0.30, 0.85], [0.95, 0.95, 0.95], [0.10, 0.62, 0.30]])[(np.floor((px + 40) / 9.0) % 5).astype(int)]
    col = np.where(brd[..., None], bc, col)
    rs = np.random.RandomState(6); sp = np.kron(rs.rand(Hh // 4, W // 4), np.ones((4, 4))); sk = np.kron(rs.randint(0, 5, (Hh // 4, W // 4)), np.ones((4, 4))).astype(int)
    cc = np.array([[0.96, 0.66, 0.06], [0.80, 0.10, 0.10], [0.92, 0.92, 0.90], [0.86, 0.64, 0.50], [0.36, 0.18, 0.06]])[sk]
    crowd = np.where((sp > 0.45)[..., None], cc, np.array([0.06, 0.08, 0.20])) * (0.55 + 0.45 * np.clip((i / Hh) / 0.2, 0, 1))[..., None]
    col = np.where((py > 76.5)[..., None], crowd, col)
    im = Image.fromarray((np.clip(col, 0, 1) * 255).astype(np.uint8)); dr = ImageDraw.Draw(im)
    def proj(X, Y, Z=0.0):
        vv = np.array([X, Y, Z]) - cp; zc = vv @ f
        return ((vv @ r) / zc / th + 1) / 2 * W, (1 - (vv @ up) / zc / tv) / 2 * Hh, 1.0 / zc / tv * Hh / 2
    men = [(38, 30, 0), (44, 12, 0), (47, 50, 0), (56, 36, 0), (62, 20, 0), (66, 46, 0), (30, 40, 0), (74, 33, 0),
           (41, 26, 1), (50, 41, 1), (58, 14, 1), (60, 30, 1), (69, 38, 1), (35, 18, 1), (53, 56, 1), (79, 30, 1), (22, 34, 2), (88, 34, 3)]
    kits = [((226, 30, 28), (250, 250, 245)), ((250, 170, 12), (92, 44, 14)), ((40, 200, 90), (20, 20, 24)), ((60, 120, 240), (20, 20, 24))]
    for (X, Y, k) in sorted(men, key=lambda m: -m[1]):
        x0, y0, s = proj(X, Y); h = 1.9 * s; w = h * 0.42
        dr.ellipse([x0 - w * 0.2, y0 - h * 0.1, x0 + w * 1.5, y0 + h * 0.12], fill=(12, 70, 22))
        dr.rectangle([x0 - w * 0.36, y0 - h * 0.42, x0 + w * 0.36, y0], fill=kits[k][1])
        dr.rounded_rectangle([x0 - w / 2, y0 - h * 0.84, x0 + w / 2, y0 - h * 0.38], radius=w * 0.3, fill=kits[k][0])
        dr.ellipse([x0 - w * 0.3, y0 - h * 1.06, x0 + w * 0.3, y0 - h * 0.8], fill=(236, 190, 150))
    x0, y0, s = proj(57.3, 34.5); dr.ellipse([x0 - 5, y0 - 9, x0 + 5, y0 + 1], fill=(255, 255, 255))
    dr.rounded_rectangle([44, 34, 330, 86], radius=10, fill=(14, 20, 60))
    dr.rectangle([56, 44, 122, 76], fill=(226, 30, 28)); dr.rectangle([128, 44, 158, 76], fill=(245, 245, 240)); dr.rectangle([166, 44, 196, 76], fill=(245, 245, 240)); dr.rectangle([202, 44, 268, 76], fill=(250, 170, 12))
    dr.rounded_rectangle([280, 46, 320, 74], radius=6, fill=(30, 190, 90))
    return pil_png(im, "emp_tvmatch")

def evening_png():
    """behind the windows: dark-blue evening sky, the ground's floodlights glowing, a stand and a few lit houses"""
    from PIL import Image, ImageDraw, ImageFilter, ImageChops
    W, Hh = 2048, 768; im = Image.new("RGB", (W, Hh)); d = ImageDraw.Draw(im); rs = random.Random(9)
    for y in range(Hh):
        k = y / Hh; d.line([(0, y), (W, y)], fill=(int(8 + 40 * k ** 2), int(16 + 62 * k ** 2), int(70 + 110 * k)))
    d.rectangle([0, Hh - 150, W, Hh], fill=(10, 30, 26))
    d.polygon([(500, Hh - 150), (500, Hh - 330), (1250, Hh - 370), (1250, Hh - 150)], fill=(16, 22, 46)); d.polygon([(470, Hh - 330), (1280, Hh - 372), (1280, Hh - 392), (470, Hh - 350)], fill=(120, 60, 12))
    for k in range(60): d.rectangle([520 + (k % 20) * 36, Hh - 300 + (k // 20) * 42, 544 + (k % 20) * 36, Hh - 276 + (k // 20) * 42], fill=rs.choice([(245, 160, 20), (90, 44, 14), (200, 40, 30), (40, 60, 120)]))
    x = 1320
    while x < W:
        w = rs.randint(150, 260); h = rs.randint(190, 300); d.rectangle([x, Hh - h, x + w, Hh], fill=(20, 24, 44)); d.polygon([(x - 8, Hh - h), (x + w / 2, Hh - h - 70), (x + w + 8, Hh - h)], fill=(34, 24, 40))
        for wx in range(x + 24, x + w - 40, 62):
            if rs.random() < 0.6: d.rectangle([wx, Hh - h + 50, wx + 32, Hh - h + 96], fill=(255, 196, 96))
        x += w + 10
    glow = Image.new("RGB", (W, Hh), (0, 0, 0)); g = ImageDraw.Draw(glow)
    for cx in (250, 880, 1450, 1900): g.ellipse([cx - 150, 60, cx + 150, 330], fill=(190, 200, 255))
    im = ImageChops.add(im, glow.filter(ImageFilter.GaussianBlur(80))); d = ImageDraw.Draw(im)
    for cx in (250, 880, 1450, 1900):
        d.rectangle([cx - 6, 200, cx + 6, Hh - 120], fill=(14, 16, 26)); d.rectangle([cx - 62, 150, cx + 62, 232], fill=(30, 34, 50))
        for a in range(4):
            for b in range(2): d.ellipse([cx - 56 + a * 30, 158 + b * 36, cx - 32 + a * 30, 188 + b * 36], fill=(255, 252, 235))
    return pil_png(im, "emp_evening")

def fruit_png(k):
    """fruit machine front: lit top glass, three reels with fruit-coloured blobs, button row, lower glass (no text)"""
    from PIL import Image, ImageDraw
    rs = random.Random(2 + k); W, Hh = 512, 1280
    body = [(120, 20, 170), (20, 60, 200)][k % 2]; im = Image.new("RGB", (W, Hh), body); d = ImageDraw.Draw(im)
    lamp = [(255, 60, 60), (255, 220, 40), (60, 230, 110), (70, 160, 255), (255, 130, 30), (255, 80, 200)]
    d.rounded_rectangle([18, 18, W - 18, 400], radius=24, fill=(255, 205, 30)); d.rounded_rectangle([38, 38, W - 38, 380], radius=16, fill=[(40, 10, 90), (10, 20, 90)][k % 2])
    for a in range(7):
        for b in range(5):
            x, y = 76 + a * 60, 76 + b * 66; c = lamp[(a + b * 2 + k) % 6] if rs.random() < 0.8 else (60, 50, 90); d.ellipse([x - 20, y - 20, x + 20, y + 20], fill=c)
    d.rounded_rectangle([40, 440, W - 40, 700], radius=14, fill=(250, 250, 240))
    for a, c in enumerate([(226, 30, 40), (250, 200, 20), (60, 180, 70)]):
        x = 110 + a * 146; d.rectangle([x - 62, 452, x + 62, 688], outline=(30, 30, 40), width=6)
        d.ellipse([x - 40, 530, x + 40, 610], fill=c); d.ellipse([x - 30, 462, x + 30, 512], fill=lamp[(a + 3) % 6]); d.ellipse([x - 30, 628, x + 30, 678], fill=lamp[(a + 1) % 6])
    d.line([(46, 570), (W - 46, 570)], fill=(226, 30, 40), width=5)
    for a in range(5): x = 76 + a * 90; d.ellipse([x - 32, 746, x + 32, 810], fill=lamp[(a + k) % 6], outline=(20, 20, 30), width=5)
    d.rounded_rectangle([50, 860, W - 50, 1230], radius=18, fill=[(250, 150, 20), (230, 40, 60)][k % 2])
    for a in range(12):
        x, y = 108 + (a % 4) * 100, 920 + (a // 4) * 100; d.ellipse([x - 30, y - 30, x + 30, y + 30], fill=lamp[(a * 5 + k) % 6]); d.ellipse([x - 12, y - 12, x + 12, y + 12], fill=(255, 250, 220))
    return pil_png(im, f"emp_fruit{k}")

def dart_png():
    """dartboard (no numbers) on the red baize of its cabinet"""
    N = 768; y, x = np.mgrid[0:N, 0:N] / N - 0.5; y = -y; r = np.hypot(x, y); a = (np.degrees(np.arctan2(y, x)) + 9) % 360; k = (a // 18).astype(int) % 2
    blk = np.array([0.04, 0.04, 0.05]); crm = np.array([0.93, 0.86, 0.66]); rd = np.array([0.86, 0.08, 0.08]); gr = np.array([0.05, 0.56, 0.22])
    col = np.ones((N, N, 3)) * np.array([0.62, 0.05, 0.08])
    col = np.where((r < 0.385)[..., None], blk, col)
    seg = np.where(k[..., None] == 0, blk, crm); ring = np.where(k[..., None] == 0, rd, gr)
    col = np.where((r < 0.29)[..., None], seg, col)
    col = np.where((((r > 0.268) & (r < 0.29)) | ((r > 0.163) & (r < 0.185)))[..., None], ring, col)
    col = np.where((r < 0.034)[..., None], gr, col); col = np.where((r < 0.016)[..., None], rd, col)
    wire = (np.abs(r - 0.29) < 0.002) | (np.abs(r - 0.268) < 0.0015) | (np.abs(r - 0.185) < 0.0015) | (np.abs(r - 0.163) < 0.0015) | (np.abs(r - 0.034) < 0.0015)
    col = np.where(wire[..., None], np.array([0.8, 0.8, 0.78]), col)
    return bk.save_png(np.clip(col, 0, 1), "emp_dart")

def photo_png(k):
    """framed pictures: team line-ups in amber, a cup, the ground at sunset, a pitch, a ball in the net (no words, no crests)"""
    from PIL import Image, ImageDraw
    rs = random.Random(30 + k); land = k % 2 == 0; W, Hh = (480, 340) if land else (340, 440); im = Image.new("RGB", (W, Hh)); d = ImageDraw.Draw(im); t = k % 6
    if t in (0, 3):     # team photo: two rows, amber shirts, brown shorts, keeper in green
        sky = [(60, 150, 235), (240, 150, 40)][t == 3]; d.rectangle([0, 0, W, Hh], fill=sky); d.rectangle([0, int(Hh * 0.28), W, int(Hh * 0.5)], fill=[(14, 110, 100), (150, 40, 30)][t == 3])
        d.rectangle([0, int(Hh * 0.5), W, Hh], fill=(40, 160, 60)); n = 6 if land else 4
        for row in range(2):
            for a in range(n):
                x = W * (a + 0.5 + 0.25 * row) / (n + 0.5); y = Hh * (0.42 + 0.2 * row); s = W / (n + 0.5) * 0.4
                shirt = (245, 165, 15) if not (row == 0 and a == n // 2) else (30, 170, 80)
                d.rectangle([x - s * 0.7, y + s * 1.9, x + s * 0.7, y + s * 2.9], fill=(92, 44, 14)); d.rounded_rectangle([x - s * 0.8, y + s * 0.5, x + s * 0.8, y + s * 2.1], radius=s * 0.3, fill=shirt)
                d.ellipse([x - s * 0.5, y - s * 0.5, x + s * 0.5, y + s * 0.5], fill=rs.choice([(240, 200, 165), (200, 150, 110), (120, 80, 50)]))
    elif t == 1:        # a cup with amber and brown ribbons
        d.rectangle([0, 0, W, Hh], fill=(20, 60, 190)); cx = W / 2
        d.polygon([(cx - 80, 90), (cx + 80, 90), (cx + 50, 250), (cx - 50, 250)], fill=(250, 200, 50)); d.rectangle([cx - 14, 250, cx + 14, 320], fill=(250, 200, 50)); d.rectangle([cx - 70, 320, cx + 70, 350], fill=(110, 60, 20))
        d.line([(cx - 76, 100), (cx - 130, 230)], fill=(245, 165, 15), width=14); d.line([(cx + 76, 100), (cx + 130, 230)], fill=(110, 50, 14), width=14)
        d.ellipse([cx - 80, 76, cx + 80, 106], fill=(255, 226, 110))
    elif t == 2:        # the ground at sunset
        for y in range(Hh): kk = y / Hh; d.line([(0, y), (W, y)], fill=(int(250 - 40 * kk), int(110 + 90 * kk), int(40 + 60 * kk)))
        d.ellipse([W * 0.6, Hh * 0.2, W * 0.6 + 80, Hh * 0.2 + 80], fill=(255, 240, 150)); d.rectangle([0, Hh * 0.72, W, Hh], fill=(30, 140, 60))
        d.polygon([(30, Hh * 0.72), (30, Hh * 0.5), (W * 0.55, Hh * 0.44), (W * 0.55, Hh * 0.72)], fill=(60, 26, 60))
        for x in (W * 0.1, W * 0.86): d.rectangle([x - 4, Hh * 0.16, x + 4, Hh * 0.72], fill=(40, 20, 40)); d.rectangle([x - 26, Hh * 0.1, x + 26, Hh * 0.2], fill=(255, 250, 220))
    elif t == 4:        # a pitch from above
        d.rectangle([0, 0, W, Hh], fill=(34, 150, 60))
        for a in range(0, 8, 2): d.rectangle([W * a / 8, 0, W * (a + 1) / 8, Hh], fill=(46, 172, 70))
        d.rectangle([24, 24, W - 24, Hh - 24], outline=(250, 250, 245), width=5); d.line([(W / 2, 24), (W / 2, Hh - 24)], fill=(250, 250, 245), width=5); d.ellipse([W / 2 - 56, Hh / 2 - 56, W / 2 + 56, Hh / 2 + 56], outline=(250, 250, 245), width=5)
        for x in (24, W - 24 - 70): d.rectangle([x, Hh / 2 - 90, x + 70, Hh / 2 + 90], outline=(250, 250, 245), width=5)
    else:               # a ball in the net
        d.rectangle([0, 0, W, Hh], fill=(226, 36, 40))
        for a in range(-Hh, W, 34): d.line([(a, 0), (a + Hh, Hh)], fill=(250, 240, 230), width=3); d.line([(a + Hh, 0), (a, Hh)], fill=(250, 240, 230), width=3)
        cx, cy = W / 2, Hh / 2; d.ellipse([cx - 90, cy - 90, cx + 90, cy + 90], fill=(250, 250, 245), outline=(20, 20, 24), width=5)
        for a in range(5): aa = a * 1.2566 - 1.57; d.regular_polygon((cx + 56 * math.cos(aa), cy + 56 * math.sin(aa), 22), 5, rotation=a * 72, fill=(24, 24, 30))
        d.regular_polygon((cx, cy, 26), 5, fill=(24, 24, 30))
    return pil_png(im, f"emp_photo{k}")

def till_png():
    from PIL import Image, ImageDraw
    im = Image.new("RGB", (256, 192), (16, 30, 70)); d = ImageDraw.Draw(im); cs = [(230, 50, 50), (250, 190, 30), (50, 190, 90), (60, 140, 250), (250, 120, 30), (220, 70, 180)]
    for a in range(5):
        for b in range(4): d.rounded_rectangle([14 + a * 48, 14 + b * 44, 54 + a * 48, 50 + b * 44], radius=6, fill=cs[(a * 2 + b) % 6])
    return pil_png(im, "emp_till")

# ---------------------------------------------------------------- pieces
_M = {}
def M(name, *a, **k):
    if name not in _M: _M[name] = bk.pbr(name, *a, **k)
    return _M[name]

def screen_mat(name, path, s):
    """a lit display: black glass that emits the picture"""
    m, nt, out = bk._nodes(name)
    bs = nt.nodes.new("ShaderNodeBsdfPrincipled"); tx = nt.nodes.new("ShaderNodeTexImage"); tx.image = bpy.data.images.load(path, check_existing=True)
    bs.inputs["Base Color"].default_value = (0.004, 0.004, 0.005, 1); bs.inputs["Roughness"].default_value = 0.22
    bk._link(nt, tx.outputs["Color"], bs.inputs["Emission Color"]); bs.inputs["Emission Strength"].default_value = s
    bk._link(nt, bs.outputs["BSDF"], out.inputs["Surface"]); return m

def smooth(o):
    for p in o.data.polygons: p.use_smooth = True
    return o

def cone(C, name, loc, r1, r2, depth, mat, verts=24, cap=True):
    bpy.ops.mesh.primitive_cone_add(vertices=verts, radius1=r1, radius2=r2, depth=depth, location=loc, end_fill_type="NGON" if cap else "NOTHING")
    o = bpy.context.object; o.name = name; o.data.materials.append(mat); smooth(o); bk.move(o, C); return o

def ball(C, name, loc, r, mat, scale=(1, 1, 1), seg=16, rings=10):
    bpy.ops.mesh.primitive_uv_sphere_add(segments=seg, ring_count=rings, radius=r, location=loc)
    o = bpy.context.object; o.name = name; o.scale = scale; o.data.materials.append(mat); smooth(o); bk.move(o, C); return o

def torus(C, name, loc, R, r, mat, rot=(0, 0, 0), seg=24):
    bpy.ops.mesh.primitive_torus_add(major_radius=R, minor_radius=r, major_segments=seg, minor_segments=6, location=loc, rotation=rot)
    o = bpy.context.object; o.name = name; o.data.materials.append(mat); smooth(o); bk.move(o, C); return o

def bottle(C, x, y, z, h, r, mat, lab=None, cap=None):
    obs = [bk.cyl("btl", (x, y, z), (x, y, z + h * 0.62), r, mat, 12), bk.cyl("btln", (x, y, z + h * 0.62), (x, y, z + h * 0.78), r * 0.72, mat, 12),
           bk.cyl("btlk", (x, y, z + h * 0.78), (x, y, z + h), r * 0.36, mat, 10)]
    for o in obs: bk.move(o, C)
    if lab: bk.move(bk.cyl("lbl", (x, y, z + h * 0.18), (x, y, z + h * 0.5), r * 1.04, lab, 12, cap=False), C)
    if cap: bk.move(bk.cyl("cap", (x, y, z + h), (x, y, z + h + 0.012), r * 0.4, cap, 10), C)

def pint(C, x, y, z, m_glass, beer=None, head=None, full=0.86):
    cone(C, "pintglass", (x, y, z + 0.075), 0.031, 0.043, 0.15, m_glass, 16, cap=False)
    if beer:
        hb = 0.15 * full; cone(C, "pintbeer", (x, y, z + 0.004 + hb / 2), 0.029, 0.029 + 0.012 * full, hb, beer, 16)
        if head: bk.move(bk.cyl("pinthead", (x, y, z + 0.004 + hb), (x, y, z + 0.018 + hb), 0.029 + 0.012 * full, head, 16), C)

def pie(C, x, y, z, m_crust, m_lid, r=0.058):
    cone(C, "piecase", (x, y, z + 0.019), r * 0.84, r, 0.038, m_crust, 20)
    ball(C, "pielid", (x, y, z + 0.036), r * 0.95, m_lid, (1, 1, 0.34), 20, 8)
    torus(C, "pierim", (x, y, z + 0.038), r * 0.97, 0.008, m_crust, seg=20)

def packet(C, loc, rot, mat, m_seam, m_pic, w=0.15, h=0.19):
    """a crisp packet standing on its bottom seam at loc, front towards -y: pillow body, crimped seams, a plain oval on the front"""
    obs = [bk.box("pk", -w / 2, -0.02, 0.012, w / 2, 0.02, h - 0.012, mat, bevel=0.018), bk.box("pks", -w / 2, -0.004, 0, w / 2, 0.004, 0.016, m_seam), bk.box("pks", -w / 2, -0.004, h - 0.016, w / 2, 0.004, h, m_seam)]
    d = bk.cyl("pkpic", (0, -0.0205, h * 0.5), (0, -0.0225, h * 0.5), w * 0.3, m_pic, 20); d.scale = (1, 1, 1.25); obs.append(d)
    bpy.ops.object.select_all(action="DESELECT")
    for o in obs: o.select_set(True)
    bpy.context.view_layer.objects.active = obs[0]; bpy.ops.object.transform_apply(location=True, rotation=True, scale=True)
    o = bk.join(obs, "crisps"); o.location = loc; o.rotation_euler = rot; bk.move(o, C); return o

def stool(C, x, y, m_wood, m_seat, m_brass):
    bk.move(bk.cyl("stseat", (x, y, 0.72), (x, y, 0.79), 0.175, m_seat, 24), C); bk.move(bk.cyl("stunder", (x, y, 0.69), (x, y, 0.72), 0.18, m_wood, 24), C)
    for sx in (-1, 1):
        for sy in (-1, 1): bk.move(bk.cyl("stleg", (x + sx * 0.1, y + sy * 0.1, 0.7), (x + sx * 0.16, y + sy * 0.16, 0), 0.02, m_wood, 8), C)
    torus(C, "string", (x, y, 0.28), 0.2, 0.011, m_brass)

def table(C, x, y, m_top, m_iron, m_brass):
    bk.move(bk.cyl("ttop", (x, y, 0.72), (x, y, 0.755), 0.36, m_top, 32), C); bk.move(bk.cyl("trim", (x, y, 0.705), (x, y, 0.72), 0.367, m_brass, 32), C)
    bk.move(bk.cyl("tpole", (x, y, 0.03), (x, y, 0.71), 0.04, m_iron, 12), C); bk.move(bk.cyl("tbase", (x, y, 0), (x, y, 0.035), 0.24, m_iron, 24), C)

def chair(C, x, y, yaw, m_wood, m_seat):
    obs = [bk.box("chseat", -0.2, -0.2, 0.43, 0.2, 0.2, 0.49, m_seat, bevel=0.015)]
    for (lx, ly) in [(-0.17, -0.17), (0.17, -0.17)]: obs.append(bk.cyl("chleg", (lx, ly, 0), (lx, ly, 0.43), 0.018, m_wood, 8))
    for (lx, ly) in [(-0.17, 0.17), (0.17, 0.17)]: obs.append(bk.cyl("chleg", (lx, ly, 0), (lx, ly + 0.03, 0.92), 0.018, m_wood, 8))
    obs.append(bk.box("chback", -0.18, 0.17, 0.64, 0.18, 0.205, 0.9, m_seat, bevel=0.012))
    o = bk.join(obs, "chair"); o.location = (x, y, 0); o.rotation_euler = (0, 0, yaw); bk.move(o, C)

def strip_mesh(C, name, quads, mat):
    """quads: list of (4 points, 4 uvs)"""
    bm = bmesh.new(); uv = bm.loops.layers.uv.new()
    for (pts, uvs) in quads:
        f = bm.faces.new([bm.verts.new(p) for p in pts])
        for l, c in zip(f.loops, uvs): l[uv].uv = c
    o = bk.obj_from_bm(name, bm, mat); bk.move(o, C); return o

def scarf(C, org, U, Nn, s0, s1, z, mat, w=0.2, sag=0.07, tails=(0.3, 0.3)):
    """a bar scarf pinned at both ends on a wall. org + s*U is the wall line, Nn the wall normal (into the room)"""
    org, U, Nn = Vector(org), Vector(U), Vector(Nn); L = s1 - s0; n = 14; reps = L / 0.72
    P = lambda s, zz, off=0.012: tuple(org + U * s + Nn * off + Vector((0, 0, zz)))
    pts = [(s0 + L * k / n, z - sag * 4 * (k / n) * (1 - k / n)) for k in range(n + 1)]; q = []
    for k in range(n):
        (sa, za), (sb, zb) = pts[k], pts[k + 1]
        q.append(([P(sa, za - w / 2), P(sb, zb - w / 2), P(sb, zb + w / 2), P(sa, za + w / 2)], [(k / n * reps, 0), ((k + 1) / n * reps, 0), ((k + 1) / n * reps, 1), (k / n * reps, 1)]))
    for (s, tl, sg) in ((s0, tails[0], 1), (s1, tails[1], -1)):
        if tl > 0:
            a, b = s + sg * 0.01 - w / 2, s + sg * 0.01 + w / 2; zt, zb = z + w / 2 + 0.02, z - w / 2 - tl
            q.append(([P(a, zb, 0.02), P(b, zb, 0.02), P(b, zt, 0.02), P(a, zt, 0.02)], [(0, 0), (0, 1), ((zt - zb) / 0.72, 1), ((zt - zb) / 0.72, 0)]))
            for j in range(8):      # fringe
                fa = a + (j + 0.2) * w / 8; q.append(([P(fa, zb - 0.06, 0.02), P(fa + w / 13, zb - 0.06, 0.02), P(fa + w / 13, zb, 0.02), P(fa, zb, 0.02)], [(0.02, 0.1), (0.02, 0.2), (0.03, 0.2), (0.03, 0.1)]))
    return strip_mesh(C, "scarf", q, mat)

def bunting(C, p0, p1, sag, n, mats, w=0.2, h=0.27, m_cord=None):
    """a string of triangular flags between two points, hanging in the vertical plane of the string"""
    p0, p1 = Vector(p0), Vector(p1); bm = bmesh.new()
    pt = lambda t: p0 + (p1 - p0) * t + Vector((0, 0, -sag * 4 * t * (1 - t)))
    for k in range(n):
        a, b = pt((k + 0.07) / n), pt((k + 0.93) / n); tip = (a + b) / 2 + Vector((0, 0, -h))
        f = bm.faces.new([bm.verts.new(a), bm.verts.new(b), bm.verts.new(tip)]); f.material_index = k % len(mats)
    m = 40
    for k in range(m):
        a, b = pt(k / m), pt((k + 1) / m); f = bm.faces.new([bm.verts.new(a + Vector((0, 0, -0.006))), bm.verts.new(b + Vector((0, 0, -0.006))), bm.verts.new(b + Vector((0, 0, 0.006))), bm.verts.new(a + Vector((0, 0, 0.006)))]); f.material_index = len(mats)
    o = bk.obj_from_bm("bunting", bm); bk.move(o, C)
    for mm in mats: o.data.materials.append(mm)
    o.data.materials.append(m_cord or mats[0]); return o

def pennant(C, org, U, Nn, s, z, mat, mat2, w=0.2, h=0.4):
    org, U, Nn = Vector(org), Vector(U), Vector(Nn)
    P = lambda ss, zz, off=0.012: org + U * ss + Nn * off + Vector((0, 0, zz))
    bm = bmesh.new()
    f = bm.faces.new([bm.verts.new(P(s - w / 2, z)), bm.verts.new(P(s + w / 2, z)), bm.verts.new(P(s, z - h))]); f.material_index = 0
    k = 0.22; f = bm.faces.new([bm.verts.new(P(s - w / 2, z, 0.014)), bm.verts.new(P(s + w / 2, z, 0.014)), bm.verts.new(P(s + w / 2 * (1 - k), z - h * k, 0.014)), bm.verts.new(P(s - w / 2 * (1 - k), z - h * k, 0.014))]); f.material_index = 1
    o = bk.obj_from_bm("pennant", bm); o.data.materials.append(mat); o.data.materials.append(mat2); bk.move(o, C)

def build(sc):
    random.seed(11); fresh_tex()
    C = bk.collection("bar")
    B = lambda *a, **k: bk.move(bk.box(*a, **k), C)
    CY = lambda *a, **k: bk.move(bk.cyl(*a, **k), C)
    m_floor = bk.imgmat("carpet", carpet_png(), rough=0.95, bump=0.06, spec=0.15)
    m_teal = M("wallteal", "#079a86", rough=0.7, noise=0.10, nscale=1.6, bump=0.05, bscale=90, base2="#068a7c")
    m_panel = bk.imgmat("dadopanel", panel_png("emp_panel", (0.96, 0.56, 0.12), (0.66, 0.30, 0.05)), rough=0.3, bump=0.04, spec=0.6)
    m_ceil = M("barceil", "#f6dc9c", rough=0.9, noise=0.08, nscale=2, bump=0.08, bscale=60)
    m_wood = bk.imgmat("barwood", wood_png("emp_woodamber", (0.86, 0.42, 0.06), (0.60, 0.25, 0.03)), rough=0.3, bump=0.02, spec=0.6)
    m_woodR = bk.imgmat("barwoodR", wood_png("emp_woodred", (0.62, 0.20, 0.07), (0.44, 0.12, 0.04), seed=5), rough=0.16, bump=0.01, spec=0.7)
    m_woodD = bk.imgmat("barwoodD", wood_png("emp_wooddark", (0.40, 0.17, 0.06), (0.22, 0.08, 0.03), seed=9), rough=0.34, spec=0.6)
    m_brass = M("barbrass", "#d9a53a", rough=0.2, metal=1.0, noise=0.1)
    m_chrome = M("chrome", "#c8ccd0", rough=0.12, metal=1.0, noise=0.05)
    m_steel = M("inox", "#b0b4b8", rough=0.3, metal=1.0, noise=0.12, bump=0.02)
    m_iron = M("castiron", "#1b1b1e", rough=0.5, metal=0.7, noise=0.2)
    m_black = M("blackp", "#141416", rough=0.35, coat=0.3)
    m_white = M("whitep", "#f2efe6", rough=0.5, noise=0.05)
    m_mirror = M("mirror", "#e6d2b0", rough=0.07, metal=1.0, noise=0.0, bump=0.0)
    m_glass = glass_mat("barglass"); m_glassW = glass_mat("warmerglass", "#fff0dc", 0.045)
    vel = lambda n, c: M(n, c, rough=0.85, noise=0.18, nscale=30, bump=0.25, bscale=200)
    m_velG = vel("velvetgreen", "#0d9a52"); m_velR = vel("velvetred", "#c8161e"); m_velA = vel("velvetamber", "#f0980c")
    solid = lambda c, **k: M("col" + c, c, **{**dict(rough=0.45, noise=0.06, bump=0.0), **k})
    T = 0.14
    # ------------- shell
    tplane("floor", X1 - X0, Y1 - Y0, (0, (Y0 + Y1) / 2, 0), (0, 0, 0), m_floor, C, reps=((X1 - X0) / 1.6, (Y1 - Y0) / 1.6))
    tplane("ceiling", X1 - X0, Y1 - Y0, (0, (Y0 + Y1) / 2, H), (math.pi, 0, 0), m_ceil, C)
    for x in (-3.6, -1.8, 0.0, 1.8, 3.6): B("beam", x - 0.07, Y0, H - 0.14, x + 0.07, Y1, H, m_wood)
    def wall(name, a, b): B(name, *a, *b, m_teal)
    wall("wb", (X0, Y1, 0), (X1, Y1 + T, H)); wall("wl", (X0 - T, Y0, 0), (X0, Y1, H)); wall("wr", (X1, Y0, 0), (X1 + T, Y1, H))
    # front wall (behind the cameras): door (x -4.0..-3.0) and two windows (x -2.2..0.2 and 1.0..3.6, z 0.95..2.35)
    fw = [(-4.0, -3.0, 0.0, 2.2), (-2.2, 0.2, 0.95, 2.35), (1.0, 3.6, 0.95, 2.35)]
    xs = [X0, -4.0, -3.0, -2.2, 0.2, 1.0, 3.6, X1]
    for i in range(0, len(xs), 2): wall(f"wf{i}", (xs[i], Y0 - T, 0), (xs[i + 1], Y0, H))
    for wi, (a, b, z0, z1) in enumerate(fw):
        if z0 > 0: wall("wfs", (a, Y0 - T, 0), (b, Y0, z0))
        wall("wfh", (a, Y0 - T, z1), (b, Y0, H))
        for (p, q) in [((a - 0.06, Y0 - 0.05, z0 - (0.06 if z0 else 0)), (a, Y0 + 0.03, z1 + 0.06)), ((b, Y0 - 0.05, z0 - (0.06 if z0 else 0)), (b + 0.06, Y0 + 0.03, z1 + 0.06)),
                       ((a, Y0 - 0.05, z1), (b, Y0 + 0.03, z1 + 0.06)), (((a + b) / 2 - 0.025, Y0 - 0.04, z0), ((a + b) / 2 + 0.025, Y0 + 0.01, z1))]:
            B("wframe", *p, *q, m_woodD)
        if z0 > 0:
            B("wsill", a - 0.08, Y0 - 0.02, z0 - 0.05, b + 0.08, Y0 + 0.14, z0, m_woodR, bevel=0.008)
            for sx in (a + 0.02, b - 0.36): B("curtain", sx, Y0 + 0.04, z0 - 0.25, sx + 0.34, Y0 + 0.1, z1 + 0.12, m_velA, bevel=0.02)
            B("pelmet", a - 0.1, Y0 + 0.02, z1 + 0.06, b + 0.1, Y0 + 0.16, z1 + 0.3, m_velR, bevel=0.01)
        tplane("wglass", b - a, z1 - z0, ((a + b) / 2, Y0 - 0.04, (z0 + z1) / 2), (math.pi / 2, 0, 0), m_glass, C)
    tplane("outside", 26, 9.75, (0, Y0 - 7.0, 3.6), (math.pi / 2, 0, 0), bk.imgmat("eveningglow", evening_png(), emis_s=1.2, rough=1.0), C)
    bk.move(bk.plane("pavement", 30, 8, (0, Y0 - 4, -0.02), mat=M("pavement", "#20303a", rough=0.5, noise=0.3)), C)
    light(C, "floodlight", "SPOT", (-1.0, Y0 - 3.0, 4.2), 2200, (0.75, 0.84, 1.0), 0.25, spot=(100, 0.6), look=(-0.6, Y0 + 2.0, 0.6))
    # amber wood panelling (1.15 m) with a rail and a skirting on every wall, teal paint above, amber picture rail
    D = 1.15
    def dado(p0, p1): kit.wallplane(C, "dado", p0, p1, 0, D, m_panel, 1 / 1.2)
    dado((X0, Y1 - 0.006), (X1, Y1 - 0.006)); dado((X0 + 0.006, Y0), (X0 + 0.006, Y1)); dado((X1 - 0.006, Y1), (X1 - 0.006, Y0))
    for (a, b) in [(X0, -4.06), (-2.94, -2.26), (0.26, 0.94), (3.66, X1)]: dado((b, Y0 + 0.006), (a, Y0 + 0.006))
    for (a, b, z0, z1) in fw[1:]: kit.wallplane(C, "dado", (b, Y0 + 0.006), (a, Y0 + 0.006), 0, 0.9, m_panel, 1 / 1.2)
    for (z0, z1, dp, mt) in ((D, D + 0.07, 0.05, m_woodD), (0, 0.12, 0.03, m_woodD), (2.6, 2.66, 0.035, m_wood)):
        B("rail", X0, Y1 - dp, z0, X1, Y1, z1, mt); B("rail", X0, Y0, z0, X0 + dp, Y1, z1, mt); B("rail", X1 - dp, Y0, z0, X1, Y1, z1, mt)
    # ------------- the counter: x -3.4..3.05, y 0.9..1.5, top surface at CT (1.125)
    B("counter", CX0, CY0 + 0.05, 0.1, CX1, CY1, CH, m_woodD)
    B("plinth", CX0, CY0 + 0.1, 0, CX1, CY1, 0.1, m_black)
    B("ctop", CX0 - 0.06, CY0 - 0.06, CH, CX1 + 0.06, CY1 + 0.04, CT, m_woodR, bevel=0.012)
    CY("ctoprail", (CX0 - 0.06, CY0 - 0.068, CH + 0.022), (CX1 + 0.06, CY0 - 0.068, CH + 0.022), 0.014, m_brass, 10)
    npan = 9; pw = (CX1 - CX0 - 0.1) / npan
    for k in range(npan):       # raised front panels in amber oak, a club-colour band under the top
        x = CX0 + 0.05 + k * pw
        B("panel", x + 0.03, CY0 + 0.02, 0.18, x + pw - 0.03, CY0 + 0.06, CH - 0.2, m_woodR, bevel=0.012)
        B("panelin", x + 0.09, CY0 + 0.004, 0.25, x + pw - 0.09, CY0 + 0.03, CH - 0.27, m_wood, bevel=0.012)
    m_band = bk.imgmat("clubband", stripes("emp_band", [AMB, BRN], 2), rough=0.5)
    tplane("clubband", CX1 - CX0, 0.12, ((CX0 + CX1) / 2, CY0 + 0.044, CH - 0.1), (math.pi / 2, 0, 0), m_band, C, reps=((CX1 - CX0) / 0.36, 1))
    for xe in (CX0 - 0.03, CX1): B("endpanel", xe, CY0 + 0.05, 0.1, xe + 0.03, CY1, CH, m_woodR)
    CY("footrail", (CX0 + 0.1, CY0 - 0.11, 0.2), (CX1 - 0.05, CY0 - 0.11, 0.2), 0.022, m_brass, 12)
    for x in np.arange(CX0 + 0.3, CX1, 1.07):
        CY("railarm", (x, CY0 - 0.11, 0.2), (x, CY0 + 0.05, 0.2), 0.012, m_brass, 8); CY("railleg", (x, CY0 - 0.11, 0), (x, CY0 - 0.11, 0.2), 0.012, m_brass, 8)
    for xg in (CX0 + 0.02, CX1 + 0.0): B("bargate", xg, CY1, 0.12, xg + 0.05, 2.44, 1.0, m_wood, bevel=0.008)       # low gates at both ends
    for x in (-3.1, -2.55, 2.5, 2.98): stool(C, x, 0.42, m_woodD, m_velG if x < 0 else m_velA, m_brass)
    # ------------- back bar (y 2.45..3.0): cabinet, mirror strip, two shelves of bottles, cornice with lights
    BY = 2.45; BX0, BX1 = -3.3, 3.0
    B("backcab", BX0, BY, 0, BX1, Y1, 0.9, m_woodD)
    for x in np.arange(BX0 + 0.05, BX1 - 0.4, 0.78):
        B("cabdoor", x, BY - 0.02, 0.1, x + 0.72, BY, 0.84, m_wood, bevel=0.008); CY("handle", (x + 0.64, BY - 0.04, 0.4), (x + 0.64, BY - 0.04, 0.62), 0.01, m_brass, 8)
    B("backtop", BX0 - 0.02, BY - 0.04, 0.9, BX1 + 0.02, Y1, 0.95, m_woodR, bevel=0.008)
    tplane("mirror", BX1 - BX0 - 0.1, 0.8, ((BX0 + BX1) / 2, Y1 - 0.02, 1.37), (math.pi / 2, 0, 0), m_mirror, C)
    for x in (BX0, -1.72, -0.12, 1.86, BX1 - 0.07): B("pilaster", x, Y1 - 0.09, 0.95, x + 0.07, Y1, 1.78, m_woodR, bevel=0.006)
    B("cornice", BX0 - 0.04, 2.62, 1.77, BX1 + 0.04, Y1, 1.83, m_woodR, bevel=0.01)
    B("corniceband", BX0 - 0.04, 2.612, 1.775, BX1 + 0.04, 2.62, 1.825, m_brass)
    cols = ["#0c9a3c", "#d8700a", "#1846d8", "#d0142a", "#bfe8e0", "#f2c200", "#f06a10", "#ee3a8e", "#12aaa4", "#7a2fd0"]
    bm_ = [M(f"btl{i}", c, rough=0.07, noise=0.05, spec=0.9, coat=0.7, bump=0.0, emis=c, emis_s=0.06) for i, c in enumerate(cols)]
    lm_ = [M(f"lab{i}", c, rough=0.6, noise=0.05, bump=0.0) for i, c in enumerate(["#f6efd6", "#e2241f", "#fbd21a", "#16307a", "#f4f1ea", "#17a84b", "#111114", "#f5701a"])]
    cap_ = M("capgold", "#d9b03c", rough=0.3, metal=1.0)
    crisp = [M(f"crisp{i}", c, rough=0.28, noise=0.1, nscale=20, coat=0.5, bump=0.25, bscale=50) for i, c in enumerate([RED, BLU, GRN, YEL, PUR, ORG, PNK, TEAL])]
    m_seam = M("crispseam", "#e8e8ee", rough=0.25, metal=0.8, noise=0.1); m_pkpic = M("crisppic", "#ffe27a", rough=0.5, noise=0.2, nscale=30, base2="#f0b83a")
    for si, z in enumerate((1.18, 1.47)):
        B("shelf", BX0 + 0.07, Y1 - 0.25, z - 0.025, BX1 - 0.07, Y1 - 0.02, z, m_woodR)
        B("shelfedge", BX0 + 0.07, Y1 - 0.256, z - 0.025, BX1 - 0.07, Y1 - 0.25, z, m_brass)
        x = BX0 + 0.16
        while x < BX1 - 0.14:
            if any(abs(x - p) < 0.1 for p in (-1.685, -0.085, 1.895)): x += 0.1; continue
            if si == 1 and -3.05 < x < -1.9:      # a row of crisp packets on the upper shelf
                k = random.randrange(len(crisp)); packet(C, (x + 0.075, Y1 - 0.13, z), (random.uniform(-0.2, -0.1), 0, random.uniform(-0.15, 0.15)), crisp[k], m_seam, m_pkpic)
                x += 0.165; continue
            if si == 0 and 2.0 < x < 2.75:       # tumblers and wine glasses
                CY("sglass", (x + 0.035, Y1 - 0.13, z), (x + 0.035, Y1 - 0.13, z + 0.11), 0.034, m_glass, 12, cap=False); CY("sglass", (x + 0.035, Y1 - 0.2, z), (x + 0.035, Y1 - 0.2, z + 0.11), 0.034, m_glass, 12, cap=False); x += 0.085; continue
            r = random.uniform(0.034, 0.044); h = random.uniform(0.21, 0.265); k = random.randrange(len(bm_))
            bottle(C, x + r, Y1 - 0.14 + random.uniform(-0.03, 0.03), z, h, r, bm_[k], random.choice(lm_), cap_ if random.random() < 0.6 else None)
            x += r * 2 + random.uniform(0.012, 0.045)
    for x in np.arange(BX0 + 0.35, BX1, 0.56): light(C, "undercornice", "SPOT", (x, 2.68, 1.76), 8, (1.0, 0.86, 0.64), 0.03, spot=(120, 0.7), look=(x, Y1 - 0.1, 1.1))
    for xs_ in (-0.085, 1.895):      # clip strips of crisp packets hanging in front of two pilasters
        B("clipstrip", xs_ - 0.012, 2.725, 1.0, xs_ + 0.012, 2.735, 1.76, m_brass)
        for j in range(5):
            packet(C, (xs_ + 0.01 * (j % 2), 2.705, 1.6 - j * 0.15), (0.12, random.uniform(-0.1, 0.1), 0), crisp[(j * 3 + int(xs_ > 0) * 4) % 8], m_seam, m_pkpic, w=0.14, h=0.17)
    # on the back counter: till with a touch screen, card of nuts, lemons, ice bucket, glasses, spirit bottles, boxes of crisps
    B("till", 2.1, 2.62, 0.95, 2.5, 2.92, 1.0, m_black, bevel=0.01); B("tillarm", 2.27, 2.8, 1.0, 2.33, 2.84, 1.16, m_black)
    ts = bk.box("tillscreen", -0.17, -0.012, -0.13, 0.17, 0.012, 0.13, m_black, bevel=0.006); ts.location = (2.3, 2.78, 1.24); ts.rotation_euler = (-0.3, 0, 0); bk.move(ts, C)
    tsp = tplane("tillglass", 0.3, 0.22, (2.3, 2.78 - 0.0135 * math.cos(0.3), 1.24 - 0.0135 * math.sin(0.3)), (math.pi / 2 - 0.3, 0, 0), screen_mat("tillglow", till_png(), 1.6), C)
    for k in range(24):
        x, y = -2.9 + (k % 8) * 0.085, 2.62 + (k // 8) * 0.085; CY("glass", (x, y, 0.95), (x, y, 1.09), 0.034, m_glass, 12, cap=False)
    for k, (x, c) in enumerate([(-1.5, 0), (-1.38, 5), (-1.27, 3), (-1.15, 7), (-1.02, 2), (0.2, 6), (0.32, 8), (0.45, 1), (1.4, 9), (1.52, 4), (1.64, 0)]): bottle(C, x, 2.72 + 0.04 * (k % 2), 0.95, 0.3, 0.04, bm_[c], lm_[k % len(lm_)], cap_)
    cone(C, "icebucket", (-0.6, 2.72, 1.05), 0.085, 0.11, 0.2, m_chrome, 24)
    cone(C, "lemonbowl", (0.9, 2.7, 0.99), 0.07, 0.12, 0.08, solid(TEAL, coat=0.5), 24)
    for k in range(7): a = k * 0.9; ball(C, "lemon", (0.9 + 0.06 * math.cos(a) * (k > 0), 2.7 + 0.06 * math.sin(a) * (k > 0), 1.05 + 0.03 * (k == 0)), 0.034, solid(YEL if k % 3 else "#8fd61e", coat=0.4), (1.2, 1, 1), 10, 6)
    for k, x in enumerate((-2.1, -1.85)):
        B("crispbox", x, 2.58, 0.95, x + 0.22, 2.9, 1.13, M("cardboard", "#c98a3c", rough=0.8, noise=0.2))
        for j in range(4): packet(C, (x + 0.11, 2.62 + j * 0.07, 1.02), (-0.25, 0, 0.1 * (j % 2)), crisp[(k * 3 + j) % 8], m_seam, m_pkpic)
    # ------------- on the counter
    # hand pumps (x 0.25..1.0): brass clamp, coloured handle, a round pump clip facing the customers (plain colours)
    for k, x in enumerate(PUMPS):
        hc = [BRN, "#111114", RED, GRN][k]; cc = [AMB, RED, BLU, GRN][k]
        B("pumpclamp", x - 0.04, 1.3, CT, x + 0.04, 1.5, CT + 0.035, m_brass, bevel=0.006)
        CY("pumppillar", (x, 1.4, CT + 0.03), (x, 1.4, CT + 0.15), 0.024, m_brass, 14)
        CY("pumphandle", (x, 1.4, CT + 0.13), (x, 1.37, CT + 0.44), 0.02, M(f"pumph{k}", hc, rough=0.25, coat=0.6, noise=0.1), 14)
        CY("pumpferrule", (x, 1.4, CT + 0.13), (x, 1.397, CT + 0.17), 0.024, m_brass, 14); ball(C, "pumpknob", (x, 1.368, CT + 0.455), 0.027, m_brass)
        CY("pumpclip", (x, 1.345, CT + 0.25), (x, 1.335, CT + 0.25), 0.058, solid(cc, coat=0.5), 28); CY("pumpclipin", (x, 1.336, CT + 0.25), (x, 1.331, CT + 0.25), 0.036, solid([BRN, YEL, "#f4f1ea", YEL][k], coat=0.5), 24)
        CY("pumpspout", (x, 1.44, CT + 0.1), (x, 1.5, CT + 0.2), 0.009, m_chrome, 8)
    B("driptray", PUMPS[0] - 0.12, 1.02, CT, PUMPS[-1] + 0.12, 1.26, CT + 0.014, m_steel, bevel=0.004)
    # chrome T-bar font with three lit badges (x 1.55..1.95)
    fx = 1.75
    CY("fontcol", (fx, 1.36, CT), (fx, 1.36, CT + 0.36), 0.04, m_chrome, 20); CY("fontbar", (fx - 0.22, 1.36, CT + 0.37), (fx + 0.22, 1.36, CT + 0.37), 0.04, m_chrome, 20)
    for k, dx in enumerate((-0.15, 0.0, 0.15)):
        CY("fontbadge", (fx + dx, 1.315, CT + 0.37), (fx + dx, 1.305, CT + 0.37), 0.05, bk.emit(f"badgeglow{k}", [RED, "#19c85a", "#2a6cff"][k], 2.2), 24)
        CY("fonttap", (fx + dx, 1.36, CT + 0.41), (fx + dx, 1.4, CT + 0.52), 0.012, m_black, 8); CY("fontspout", (fx + dx, 1.4, CT + 0.34), (fx + dx, 1.44, CT + 0.24), 0.01, m_chrome, 8)
    B("driptray2", fx - 0.26, 1.02, CT, fx + 0.26, 1.24, CT + 0.014, m_steel, bevel=0.004)
    # the pie warmer: x -1.3..-0.7, y 1.0..1.38, z CT..CT+0.5; red enamel base and top, glass front and sides, warm lamp
    px0, px1, pz0, pz1 = PIE_X - PIE_W / 2, PIE_X + PIE_W / 2, CT, CT + PIE_H
    m_enam = M("warmerred", "#c20f12", rough=0.25, coat=0.6, noise=0.05, bump=0.0)
    B("warmerbase", px0, PIE_Y0, pz0, px1, PIE_Y1, pz0 + 0.06, m_enam, bevel=0.008); B("warmertop", px0, PIE_Y0, pz1 - 0.07, px1, PIE_Y1, pz1, m_enam, bevel=0.008)
    B("warmertrim", px0 - 0.004, PIE_Y0 - 0.004, pz1 - 0.078, px1 + 0.004, PIE_Y1 + 0.004, pz1 - 0.066, m_brass); B("warmertrim", px0 - 0.004, PIE_Y0 - 0.004, pz0 + 0.056, px1 + 0.004, PIE_Y1 + 0.004, pz0 + 0.068, m_brass)
    for (x, y) in [(px0, PIE_Y0), (px1 - 0.016, PIE_Y0), (px0, PIE_Y1 - 0.016), (px1 - 0.016, PIE_Y1 - 0.016)]: B("warmerpost", x, y, pz0 + 0.06, x + 0.016, y + 0.016, pz1 - 0.07, m_chrome)
    B("warmerback", px0 + 0.01, PIE_Y1 - 0.012, pz0 + 0.06, px1 - 0.01, PIE_Y1 - 0.004, pz1 - 0.07, M("warmerinner", "#c84806", rough=0.4, noise=0.1, emis="#ff5200", emis_s=0.22))
    B("warmerfloor", px0 + 0.01, PIE_Y0 + 0.01, pz0 + 0.06, px1 - 0.01, PIE_Y1 - 0.01, pz0 + 0.064, m_steel)
    for (a, b) in [((px0 + 0.016, PIE_Y0 + 0.004, pz0 + 0.06), (px1 - 0.016, PIE_Y0 + 0.008, pz1 - 0.07)), ((px0 + 0.004, PIE_Y0 + 0.016, pz0 + 0.06), (px0 + 0.008, PIE_Y1 - 0.016, pz1 - 0.07)), ((px1 - 0.008, PIE_Y0 + 0.016, pz0 + 0.06), (px1 - 0.004, PIE_Y1 - 0.016, pz1 - 0.07))]:
        B("warmerglass", *a, *b, m_glassW)
    B("warmerlamp", px0 + 0.05, PIE_Y0 + 0.1, pz1 - 0.082, px1 - 0.05, PIE_Y1 - 0.1, pz1 - 0.07, bk.emit("warmerglow", "#ff8a18", 7.0))
    m_crust = M("piecrust", "#c9801c", rough=0.55, noise=0.35, nscale=26, bump=0.3, bscale=90, base2="#9a5410")
    m_lid = M("pielid", "#e09a1e", rough=0.4, noise=0.4, nscale=18, bump=0.25, bscale=70, base2="#b06412", coat=0.35)
    for ti, (zt, xs_) in enumerate([(pz0 + 0.064, (-0.2, -0.066, 0.068, 0.2)), (pz0 + 0.196, (-0.19, -0.05, 0.1, 0.21)), (pz0 + 0.318, (-0.2, -0.07, 0.06))]):
        if ti:
            B("warmershelf", px0 + 0.012, PIE_Y0 + 0.012, zt - 0.006, px1 - 0.012, PIE_Y1 - 0.012, zt - 0.002, m_glassW)
            CY("warmerbar", (px0 + 0.012, PIE_Y0 + 0.014, zt - 0.004), (px1 - 0.012, PIE_Y0 + 0.014, zt - 0.004), 0.005, m_chrome, 6)
        for dx in xs_:
            pie(C, PIE_X + dx, PIE_Y0 + 0.1, zt, m_crust, m_lid)
            if not (ti == 2 and dx > 0): pie(C, PIE_X + dx + 0.03, PIE_Y0 + 0.25, zt, m_crust, m_lid)
    light(C, "pieheat", "POINT", (PIE_X, 1.19, pz1 - 0.11), 1.6, (1.0, 0.56, 0.16), 0.05)
    light(C, "pieheat2", "POINT", (PIE_X, 1.1, pz0 + 0.16), 0.6, (1.0, 0.6, 0.2), 0.04)
    # sauces next to the warmer, paper plates, napkins
    for k, (x, c) in enumerate([(-0.58, RED), (-0.5, "#6a2c0e"), (-0.42, YEL)]):
        CY("sauce", (x, 1.3, CT), (x, 1.3, CT + 0.14), 0.027, solid(c, coat=0.4), 12); cone(C, "saucecap", (x, 1.3, CT + 0.165), 0.02, 0.006, 0.05, solid("#f4f1ea" if k != 1 else "#f0c020"), 10)
    for k in range(8): CY("plate", (-1.52, 1.24, CT + k * 0.004), (-1.52, 1.24, CT + 0.003 + k * 0.004), 0.1, m_white, 20)
    B("napkins", -1.62, 1.0, CT, -1.46, 1.1, CT + 0.05, solid(RED, rough=0.9), bevel=0.004)
    # bar towels, beer mats, pints, a bowl of crisps, a collection tin, a brass bell
    for (x, c1, c2) in [(-0.22, GRN, YEL), (1.32, RED, "#f4f1ea"), (-2.25, BLU, YEL)]:
        B("bartowel", x - 0.22, 0.98, CT, x + 0.22, 1.22, CT + 0.008, M("towel" + c1, c1, rough=0.95, noise=0.1, bump=0.4, bscale=220), bevel=0.003)
        for yy in (0.995, 1.185): B("towelband", x - 0.22, yy, CT + 0.001, x + 0.22, yy + 0.02, CT + 0.0095, solid(c2, rough=0.9))
    for k, (x, y, c) in enumerate([(-1.85, 1.0, RED), (-1.72, 1.12, YEL), (-0.72, 0.95, BLU), (0.02, 0.92, RED), (1.42, 0.94, GRN), (2.2, 1.0, AMB), (2.34, 1.12, BLU), (-2.75, 1.05, GRN), (-2.62, 0.96, ORG), (1.18, 0.93, YEL), (2.75, 1.1, RED)]):
        b = bk.box("beermat", -0.047, -0.047, 0, 0.047, 0.047, 0.003, solid(c, rough=0.7)); b.location = (x, y, CT + (0.0095 if (abs(x + 0.22) < 0.27 or abs(x - 1.32) < 0.27 or abs(x + 2.25) < 0.27) else 0)); b.rotation_euler = (0, 0, k * 0.7); bk.move(b, C)
    m_beer = M("beer", "#a84c00", rough=0.12, noise=0.1, bump=0.0, coat=0.5, emis="#c85400", emis_s=0.1); m_pintg = glass_mat("pintglass", "#f4fbff", 0.05); m_stout = M("stout", "#2a0e06", rough=0.1, bump=0.0, coat=0.5); m_head = M("beerhead", "#fbf3dc", rough=0.8, noise=0.05)
    for (x, y, bt, fl) in [(-0.3, 1.1, m_beer, 0.86), (-0.1, 1.06, m_beer, 0.5), (1.3, 1.12, m_stout, 0.86), (-2.2, 1.08, m_beer, 0.86), (-1.85, 1.0, m_beer, 0.3), (2.2, 1.0, m_beer, 0.86), (0.36, 1.14, m_beer, 0.86), (2.75, 1.1, None, 0)]:
        pint(C, x, y, CT + 0.0125, m_pintg, bt, m_head if bt else None, fl)
    cone(C, "crispbowl", (-0.27, 1.33, CT + 0.035), 0.075, 0.125, 0.07, solid(BLU, coat=0.6), 28)
    m_cr = M("crisp", "#f6c63a", rough=0.6, noise=0.3, nscale=40, base2="#e09a1e")
    for k in range(34):
        a = k * 2.4; r = 0.1 * math.sqrt((k + 0.5) / 34); o = ball(C, "crisp", (-0.27 + r * math.cos(a), 1.33 + r * math.sin(a), CT + 0.07 + 0.022 * (1 - r / 0.1) + random.uniform(0, 0.012)), 0.026, m_cr, (1, 0.8, 0.16), 8, 5)
        o.rotation_euler = (random.uniform(-0.6, 0.6), random.uniform(-0.6, 0.6), random.uniform(0, 3))
    CY("tin", (2.45, 1.3, CT), (2.45, 1.3, CT + 0.14), 0.045, solid(YEL, coat=0.5), 20); CY("tinlid", (2.45, 1.3, CT + 0.14), (2.45, 1.3, CT + 0.15), 0.047, m_chrome, 20)
    CY("bellarm", (-3.2, Y1 - 0.02, 1.72), (-3.2, 2.7, 1.72), 0.008, m_brass, 8); cone(C, "bell", (-3.2, 2.72, 1.64), 0.07, 0.02, 0.11, m_brass, 20)
    # ------------- the flat-screen TV on the back wall (centre TV_C, 1.3 x 0.73 m screen, tilted 8 degrees down)
    tv = bk.box("tv", -TV_W / 2 - 0.022, -0.025, -TV_H / 2 - 0.022, TV_W / 2 + 0.022, 0.025, TV_H / 2 + 0.022, m_black, bevel=0.008); tv.location = TV_C; tv.rotation_euler = (TV_TILT, 0, 0); bk.move(tv, C)
    nrm = Vector((0, -math.cos(TV_TILT), -math.sin(TV_TILT)))
    tplane("tvscreen", TV_W, TV_H, tuple(Vector(TV_C) + nrm * 0.0265), (math.pi / 2 + TV_TILT, 0, 0), screen_mat("tvglow", tv_png(), 2.4), C)
    B("tvbracket", TV_C[0] - 0.2, TV_C[1] + 0.02, TV_C[2] - 0.15, TV_C[0] + 0.2, Y1, TV_C[2] + 0.15, m_iron)
    CY("tvled", tuple(Vector(TV_C) + nrm * 0.027 + Vector((TV_W / 2 - 0.05, 0, -TV_H / 2 - 0.011))), tuple(Vector(TV_C) + nrm * 0.03 + Vector((TV_W / 2 - 0.05, 0, -TV_H / 2 - 0.011))), 0.004, bk.emit("ledglow", "#ff3020", 6), 8)
    light(C, "tvlight", "AREA", tuple(Vector(TV_C) + nrm * 0.12), 12, (0.6, 1.0, 0.62), 1.1, size_y=0.6, look=tuple(Vector(TV_C) + nrm * 2))
    # ------------- back wall above the back bar: framed photos, scarves, pennants, trophies, clock
    m_scarf = bk.imgmat("scarfclub", stripes("emp_scarf", [AMB, BRN], 8), rough=0.95, bump=0.1)
    m_scarf2 = bk.imgmat("scarfclub2", stripes("emp_scarf2", [AMB, AMB, BRN, "#f4f1ea", BRN], 10), rough=0.95, bump=0.1)
    OB, UB, NB = (0, Y1, 0), (1, 0, 0), (0, -1, 0); OL, UL, NL = (X0, 0, 0), (0, 1, 0), (1, 0, 0); OR_, UR, NR = (X1, 0, 0), (0, 1, 0), (-1, 0, 0)
    scarf(C, OB, UB, NB, -3.0, -0.75, 2.9, m_scarf, sag=0.09); scarf(C, OB, UB, NB, 0.2, 1.8, 2.93, m_scarf2, sag=0.05, tails=(0.22, 0.22)); scarf(C, OB, UB, NB, -4.42, -3.5, 2.5, m_scarf2, sag=0.06)
    scarf(C, OL, UL, NL, 1.2, 2.85, 2.4, m_scarf, sag=0.08); scarf(C, OL, UL, NL, -2.6, -0.9, 2.45, m_scarf2, sag=0.08); scarf(C, OR_, UR, NR, 1.15, 2.2, 2.75, m_scarf, sag=0.06); scarf(C, OR_, UR, NR, -3.3, -1.7, 2.45, m_scarf, sag=0.08)
    scarf(C, (0, Y0, 0), UB, (0, 1, 0), -2.1, 0.1, 2.85, m_scarf, sag=0.08); scarf(C, (0, Y0, 0), UB, (0, 1, 0), 1.2, 3.4, 2.85, m_scarf2, sag=0.08)
    fm = [m_brass, m_woodD, solid(RED, coat=0.4), m_brass, m_woodR, solid(BLU, coat=0.4)]; k = 0
    for (wk, c, z, w, h) in [("B", -2.72, 2.26, 0.66, 0.47), ("B", -1.95, 2.3, 0.44, 0.57), ("B", -1.2, 2.26, 0.66, 0.47), ("B", -0.42, 2.3, 0.44, 0.57), ("B", 2.3, 2.22, 0.6, 0.43), ("B", 2.42, 2.78, 0.4, 0.3),
                             ("B", -4.05, 2.55, 0.0, 0.0), ("R", 0.1, 2.0, 0.66, 0.47), ("R", -2.5, 1.9, 0.44, 0.57), ("R", 2.65, 2.0, 0.44, 0.57), ("L", 0.3, 1.95, 0.66, 0.47), ("L", -1.75, 1.85, 0.44, 0.57), ("L", -3.2, 1.9, 0.66, 0.47), ("F", 0.6, 1.9, 0.44, 0.57)]:
        k += 1
        if w == 0: continue
        pm = bk.imgmat(f"photo{k}", photo_png(k - 1), rough=0.35); f = fm[k % len(fm)]; e = 0.035
        if wk == "B": tplane("pic", w, h, (c, Y1 - 0.024, z), (math.pi / 2, 0, 0), pm, C); B("picframe", c - w / 2 - e, Y1 - 0.022, z - h / 2 - e, c + w / 2 + e, Y1, z + h / 2 + e, f, bevel=0.006)
        if wk == "R": tplane("pic", w, h, (X1 - 0.024, c, z), (math.pi / 2, 0, -math.pi / 2), pm, C); B("picframe", X1 - 0.022, c - w / 2 - e, z - h / 2 - e, X1, c + w / 2 + e, z + h / 2 + e, f, bevel=0.006)
        if wk == "L": tplane("pic", w, h, (X0 + 0.024, c, z), (math.pi / 2, 0, math.pi / 2), pm, C); B("picframe", X0, c - w / 2 - e, z - h / 2 - e, X0 + 0.022, c + w / 2 + e, z + h / 2 + e, f, bevel=0.006)
        if wk == "F": tplane("pic", w, h, (c, Y0 + 0.024, z), (math.pi / 2, 0, math.pi), pm, C); B("picframe", c - w / 2 - e, Y0, z - h / 2 - e, c + w / 2 + e, Y0 + 0.022, z + h / 2 + e, f, bevel=0.006)
    pc = [(RED, YEL), (AMB, BRN), (BLU, "#f4f1ea"), (GRN, YEL), (BRN, AMB), (PUR, YEL), (ORG, "#f4f1ea")]
    for k in range(4): pennant(C, OB, UB, NB, 2.88 + (k % 2) * 0.26 + 0.0, 2.52 - (k // 2) * 0.5 + 0.0, solid(pc[k + 2][0], rough=0.8), solid(pc[k + 2][1], rough=0.8), w=0.2, h=0.4)
    for k in range(6): pennant(C, OR_, UR, NR, 1.35 + k * 0.28, 2.42, solid(pc[k][0], rough=0.8), solid(pc[k][1], rough=0.8), w=0.2, h=0.4)
    for k in range(6): pennant(C, OL, UL, NL, 1.15 + k * 0.28, 1.95, solid(pc[(k + 3) % 7][0], rough=0.8), solid(pc[(k + 3) % 7][1], rough=0.8), w=0.2, h=0.4)
    gold = M("trophy", "#e0b03c", rough=0.18, metal=1.0, noise=0.08); silver = M("trophyS", "#d0d4d8", rough=0.18, metal=1.0, noise=0.08)
    for i, x in enumerate((-3.12, -2.33, -1.57, -0.8, -0.05, 1.9, 2.72)):
        mt = gold if i % 2 == 0 else silver; hh = 0.13 + 0.03 * (i % 3)
        B("trbase", x - 0.05, 2.74, 1.83, x + 0.05, 2.84, 1.865, m_black); CY("trstem", (x, 2.79, 1.865), (x, 2.79, 1.865 + hh * 0.45), 0.012, mt, 10)
        cone(C, "trcup", (x, 2.79, 1.865 + hh * 0.72), 0.026, 0.058, hh * 0.55, mt, 20)
    CY("clock", (-3.9, Y1 - 0.04, 2.72), (-3.9, Y1, 2.72), 0.17, m_white, 32); torus(C, "clockrim", (-3.9, Y1 - 0.04, 2.72), 0.17, 0.016, m_brass, (math.pi / 2, 0, 0), 32)
    for (a, L) in ((0.6, 0.11), (-1.9, 0.08)): CY("hand", (-3.9, Y1 - 0.05, 2.72), (-3.9 + L * math.sin(a), Y1 - 0.05, 2.72 + L * math.cos(a)), 0.006, m_black, 5)
    # ------------- dartboard in its cabinet on the back wall, left of the bar (centre x -3.95, z 1.73)
    dx_, dz_ = -3.93, 1.73
    B("dartcab", dx_ - 0.36, Y1 - 0.07, dz_ - 0.36, dx_ + 0.36, Y1, dz_ + 0.36, m_woodD, bevel=0.006)
    tplane("dartboard", 0.62, 0.62, (dx_, Y1 - 0.074, dz_), (math.pi / 2, 0, 0), bk.imgmat("dartboard", dart_png(), rough=0.8), C)
    for sg in (-1, 1):
        d_ = bk.box("dartdoor", -0.17, -0.012, -0.36, 0.17, 0.012, 0.36, m_wood, bevel=0.004); d_.location = (dx_ + sg * 0.47, Y1 - 0.14, dz_); d_.rotation_euler = (0, 0, -sg * 0.75); bk.move(d_, C)
    light(C, "dartspot", "SPOT", (dx_, 1.9, 3.0), 60, (1.0, 0.92, 0.8), 0.05, spot=(40, 0.5), look=(dx_, Y1, dz_))
    # ------------- fruit machines: one in the back-right corner facing the room, one on the right wall facing -x
    fx0, fy0 = 3.45, 2.36
    B("fruitbody", fx0, fy0, 0, fx0 + 0.72, Y1 - 0.02, 1.86, solid(PUR, coat=0.4), bevel=0.02)
    tplane("fruitface", 0.64, 1.6, (fx0 + 0.36, fy0 - 0.004, 1.0), (math.pi / 2, 0, 0), screen_mat("fruitglow0", fruit_png(0), 1.9), C)
    B("fruitshelf", fx0, fy0 - 0.1, 0.86, fx0 + 0.72, fy0, 0.93, m_black, bevel=0.01)
    for k in range(4): CY("fruitbtn", (fx0 + 0.15 + k * 0.14, fy0 - 0.05, 0.93), (fx0 + 0.15 + k * 0.14, fy0 - 0.05, 0.95), 0.035, bk.emit(f"btnglow{k}", [RED, YEL, "#19c85a", "#2a6cff"][k], 3.0), 16)
    B("fruittop", fx0 - 0.02, fy0 - 0.03, 1.86, fx0 + 0.74, Y1 - 0.02, 1.96, bk.emit("fruittopglow", "#ffcf30", 2.6), bevel=0.01)
    light(C, "fruitlight", "POINT", (fx0 + 0.36, fy0 - 0.5, 1.3), 12, (1.0, 0.5, 0.9), 0.2)
    gy0 = -1.25
    B("fruitbody2", X1 - 0.62, gy0, 0, X1 - 0.02, gy0 + 0.7, 1.86, solid(BLU, coat=0.4), bevel=0.02)
    tplane("fruitface2", 0.62, 1.6, (X1 - 0.624, gy0 + 0.35, 1.0), (math.pi / 2, 0, -math.pi / 2), screen_mat("fruitglow1", fruit_png(1), 1.9), C)
    B("fruittop2", X1 - 0.65, gy0 - 0.02, 1.86, X1 - 0.02, gy0 + 0.72, 1.96, bk.emit("fruittopglow2", "#ff4a8a", 2.6), bevel=0.01)
    light(C, "fruitlight2", "POINT", (X1 - 1.1, gy0 + 0.35, 1.3), 12, (0.5, 0.7, 1.0), 0.2)
    # ------------- sides of the room (|x| > 2.3): banquettes, pub tables, chairs, a noticeboard, coat hooks
    for (xa, xb, ya, yb) in [(X0, X0 + 0.5, -3.7, -0.2), (X1 - 0.5, X1, -3.7, -1.5)]:
        B("benchbase", xa, ya, 0, xb, yb, 0.3, m_woodD); B("benchseat", xa, ya, 0.3, xb, yb, 0.47, m_velG, bevel=0.03)
        xw = xa if xa < 0 else xb - 0.13; B("benchback", xw, ya, 0.47, xw + 0.13, yb, 1.12, m_velG, bevel=0.03)
        for y in np.arange(ya + 0.35, yb, 0.5):
            for z in (0.68, 0.92): ball(C, "button", (xw + (0.13 if xa < 0 else 0), y, z), 0.016, m_brass, seg=8, rings=5)
    for (x, y, sd) in [(-3.5, -3.0, 1), (-3.5, -1.2, 1), (3.5, -2.7, -1)]:
        table(C, x, y, m_wood, m_iron, m_brass)
        chair(C, x + sd * 0.72, y + 0.1, -sd * math.pi / 2 + 0.2 * sd, m_woodD, m_velR)
        pint(C, x + 0.1, y - 0.12, 0.755, m_pintg, m_beer, m_head, 0.6); pint(C, x - 0.15, y + 0.1, 0.755, m_pintg, m_beer, m_head, 0.86)
        b = bk.box("beermat", -0.047, -0.047, 0, 0.047, 0.047, 0.003, solid(RED if y < -2 else BLU, rough=0.7)); b.location = (x + 0.05, y + 0.2, 0.755); b.rotation_euler = (0, 0, 0.5); bk.move(b, C)
        cone(C, "nutbowl", (x - 0.02, y - 0.2, 0.775), 0.04, 0.07, 0.04, solid(YEL, coat=0.5), 20)
    B("cork", X1 - 0.03, 0.75, 1.35, X1, 1.6, 2.0, M("cork", "#d08a40", rough=0.9, noise=0.3, nscale=40), bevel=0.004); B("corkframe", X1 - 0.02, 0.71, 1.31, X1, 1.64, 2.04, m_woodD)
    for k in range(7): B("note", X1 - 0.036, 0.8 + (k % 4) * 0.2, 1.42 + (k // 4) * 0.28 + (k % 2) * 0.04, X1 - 0.03, 0.95 + (k % 4) * 0.2, 1.62 + (k // 4) * 0.28 + (k % 2) * 0.04, solid([YEL, PNK, "#f4f1ea", "#8fd0ff", ORG, "#b8f08a", YEL][k], rough=0.7))
    for kx in range(5): CY("hook", (X0 + 0.01, 0.4 + kx * 0.18, 1.6), (X0 + 0.07, 0.4 + kx * 0.18, 1.63), 0.008, m_brass, 6)
    B("doorleaf", -3.98, Y0 - 0.03, 0.02, -3.02, Y0 + 0.02, 2.2, solid("#b81818", coat=0.4), bevel=0.01); CY("doorhandle", (-3.15, Y0 + 0.06, 0.95), (-3.15, Y0 + 0.06, 1.3), 0.014, m_brass, 8)
    # ------------- ceiling: bunting, pendants over the counter, downlights
    bcol = [M("bunt" + c, c, rough=0.8, noise=0.05, bump=0.0) for c in ("#c4100e", "#e0aa00", "#0a8a34", "#0c38c0", "#e05a06", "#d82a78", "#e08a00", "#078a7c")]; m_cord = solid("#f4f1ea", rough=0.8)
    for (y, sag, n, ph) in [(-2.9, 0.34, 34, 0), (-1.9, 0.30, 34, 3), (-0.9, 0.34, 34, 5), (0.1, 0.30, 34, 2), (0.62, 0.22, 34, 6)]:
        bunting(C, (X0, y, 3.02), (X1, y, 3.02), sag, n, bcol[ph:] + bcol[:ph], m_cord=m_cord)
    bunting(C, (X0, -3.9, 3.0), (-0.2, 0.3, 3.04), 0.25, 26, bcol[4:] + bcol[:4], m_cord=m_cord); bunting(C, (X1, -3.9, 3.0), (0.2, 0.3, 3.04), 0.25, 26, bcol[1:] + bcol[:1], m_cord=m_cord)
    bunting(C, (X0 + 0.04, 2.3, 2.98), (X0 + 0.04, -3.8, 2.98), 0.2, 24, bcol, w=0.2, h=0.25, m_cord=m_cord); bunting(C, (X1 - 0.04, 2.3, 2.98), (X1 - 0.04, -3.8, 2.98), 0.2, 24, bcol[2:] + bcol[:2], m_cord=m_cord)
    m_shade = M("shadeamber", "#c24a00", rough=0.25, coat=0.6, noise=0.05, bump=0.0); m_bulb = bk.emit("bulbglow", "#ffdca0", 16.0)
    for x in PEND_X:
        CY("pcord", (x, PEND_Y, PEND_Z + 0.2), (x, PEND_Y, H), 0.006, m_black, 5)
        cone(C, "pshade", (x, PEND_Y, PEND_Z + 0.11), 0.19, 0.05, 0.18, m_shade, 28); torus(C, "pring", (x, PEND_Y, PEND_Z + 0.02), 0.19, 0.008, m_brass, seg=28)
        ball(C, "pbulb", (x, PEND_Y, PEND_Z + 0.045), 0.045, m_bulb, seg=12, rings=8)
        light(C, "pendant", "SPOT", (x, PEND_Y, PEND_Z + 0.0), 90, (1.0, 0.80, 0.55), 0.05, spot=(130, 0.5), look=(x, PEND_Y, 0))
    m_down = bk.emit("downglow", "#fff0d0", 10.0)
    for x in (-2.7, -0.9, 0.9, 2.7):
        for y in (-3.2, -1.7, -0.3, 2.2): CY("downlight", (x, y, H - 0.012), (x, y, H), 0.09, m_down, 20); torus(C, "downring", (x, y, H - 0.012), 0.095, 0.012, m_brass, seg=20)
    for (x, y, e) in [(-2.7, -2.6, 45), (2.7, -2.6, 45), (-2.7, -0.6, 45), (2.7, -0.6, 45), (0, -1.6, 60), (0, -3.2, 35)]:
        light(C, "ceil", "AREA", (x, y, H - 0.05), e, (1.0, 0.93, 0.80), 1.2)
    light(C, "frontfill", "AREA", (0, -3.85, 2.3), 95, (1.0, 0.94, 0.84), 3.2, size_y=1.3, look=(0, 1.0, 1.2))
    light(C, "barfill", "AREA", (0, 0.75, 2.98), 85, (1.0, 0.90, 0.74), 4.0, size_y=0.5, look=(0, 2.4, 1.3))
    for x in (-3.4, -2.0, -0.6, 0.9, 2.3, 3.6): light(C, "wallwash", "SPOT", (x, 2.0, 3.04), 22, (1.0, 0.92, 0.78), 0.06, spot=(95, 0.7), look=(x, Y1, 2.2))
    for sg in (-1, 1): light(C, "sidewash", "AREA", (sg * 3.5, -1.0, 3.0), 50, (1.0, 0.93, 0.8), 4.5, size_y=0.3, look=(sg * 4.5, -1.0, 1.4))
    for ob in C.objects:      # lamps never show as white rectangles: neither to the camera nor (the big fills) in the mirror
        if ob.type == "LIGHT" and ob.data.type == "AREA":
            ob.visible_camera = False
            if ob.name.startswith(("frontfill", "barfill", "sidewash", "tvlight")): ob.visible_glossy = False
    for mm in bpy.data.materials:
        if "glow" in mm.name:
            try: mm.cycles.emission_sampling = "NONE"
            except Exception: pass
    w = bpy.data.worlds.new("barworld"); sc.world = w
    try: w.use_nodes = True
    except Exception: pass
    bg = w.node_tree.nodes.get("Background")
    if bg: bg.inputs[0].default_value = (0.012, 0.02, 0.06, 1)

if __name__ == "__main__":
    sc = bk.reset(); build(sc); bk.setup_render(sc)
    os.makedirs("/home/user/empa/sets", exist_ok=True)
    bpy.ops.wm.save_as_mainfile(filepath="/home/user/empa/sets/bar.blend")
    print("COUNTER x", CX0 - 0.06, CX1 + 0.06, "y", CY0 - 0.06, CY1 + 0.04, "top", CT)
    print("TV", TV_C, TV_W, TV_H, "PIE", PIE_X, PIE_W, PIE_H, PIE_Y0, PIE_Y1, "PUMPS", PUMPS, "PENDANTS", PEND_X, PEND_Y, PEND_Z)
    print("SAVED")
