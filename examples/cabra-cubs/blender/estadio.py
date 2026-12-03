# A 1945 American ballpark on a sunny afternoon, in three zones far apart (one .blend, cameras always look towards +y):
#   A "puerta" (origin):       the street outside. Red-brick facade along x at y = 3 (8.6 m high, 40 m wide), arched gateway
#                              at x = 0 (2.2 m wide, apex 2.9 m) with a green turnstile at y 3.25 and the dark-warm concourse
#                              behind, ticket booth (x -3.52..-2.12), marquee sign with bulbs (z 3.33..4.0), pennants, posters,
#                              lamps (x +-4.7, y 0.2), popcorn cart (3.0, 1.8). Pavement x -2..2, y -3.9..2.2 is free.
#   B "grada"  (0, 60, 0):     box seats seen from the field. Front row of green folding seats at y = 61 (x = 0.55 i, seat top
#                              z 0.45, backs to 0.9), six more rows (+0.8 m, +0.4 m each) with fans (row 2 empty for |x| < 1.2),
#                              brick back wall with bunting, pennants and flags at y = 67.2; warning track y 59.6..60.6, grass.
#   C "campo"  (0, -60, 0):    the field from behind home plate (0, -60, 0): clay diamond with 27 m base paths, mound, chalk,
#                              ivy-covered brick wall at y = -14 (the field is shortened: the gate stands right behind it),
#                              bleachers with fans, manual scoreboard (blank squares), flags, painted sky with clouds.
# Z-up metres, ground z = 0. Sun from behind-left of the cameras, exposure 0. Textures only in tex/estadio (cab_*.png).
# Crowd: objects "fan*" in collection "crowd", materials "card:fN_0.png" (cards/crowd/fN_0.png calm, fN_1.png cheering).
# Run: /home/user/bvenv/bin/python estadio.py  ->  sets/estadio.blend     Look tests: ./estadio_looks.sh
import bpy, bmesh, math, random, glob, os, sys
import numpy as np
from mathutils import Vector, Matrix
sys.path.insert(0, "/home/user/cabra")
import bk, kit
from bk import hexc
bk.TEX = "/home/user/cabra/tex/estadio"; os.makedirs(bk.TEX, exist_ok=True)

RED, BLUE, YEL, GRN, CREAM = "#e2332b", "#1450e0", "#f7c81e", "#1f8f3f", "#f6e2b0"
SUN = Vector((-0.50, -0.55, 0.67)).normalized()     # direction towards the sun
FY, FT, FH, FW = 3.0, 0.5, 8.6, 20.0                 # facade: front plane, thickness, height, half width
AW, AJ = 1.1, 1.8                                    # arch: half width, jamb height (apex AJ + AW = 2.9)
BY = 61.0; ROWD, ROWH, NROW, BF0 = 0.8, 0.4, 7, 0.04  # grada: front row y, row depth/rise, rows, front floor z
BWALL = BY - 0.4 + NROW * ROWD + 0.6                 # grada back wall y (67.2)
HY, WY = -60.0, -14.0                                # campo: home plate y, outfield wall y
BASE = 27.0 / math.sqrt(2)                           # 19.09: first base (BASE, HY + BASE), second (0, HY + 2 BASE)
CN, CD, CH, CZ0 = 10, 0.7, 0.5, 3.75                 # bleachers: rows, depth, rise, first floor z
CS0 = WY + 0.45                                      # bleachers front edge y

def T(n): return f"{bk.TEX}/{n}.png"
def sstep(a, b, x): t = np.clip((x - a) / (b - a), 0, 1); return t * t * (3 - 2 * t)
def tnoise(N, beta=1.6, seed=0, lo=1.0):
    """fractal noise 0..1 (mean 0.5, sd 1/6) that tiles seamlessly: spectrum 1/f^beta, nothing longer than N/lo pixels"""
    w = np.random.default_rng(seed).standard_normal((N, N)); f = np.hypot(np.fft.fftfreq(N)[None, :] * N, np.fft.fftfreq(N)[:, None] * N); f[0, 0] = 1
    a = np.fft.ifft2(np.fft.fft2(w) / f ** beta * (f >= lo)).real; a = (a - a.mean()) / (a.std() + 1e-9); return np.clip(0.5 + a / 6, 0, 1)

# ================================================================= crowd cards
def crowd_cards():
    """the fan cards of the empanada reel with their amber/brown clothes repainted royal blue, red or white (hats and hair kept)"""
    from PIL import Image
    D = "/home/user/cabra/cards/crowd"; os.makedirs(D, exist_ok=True)
    main = [(0.07, 0.30, 0.88), (0.89, 0.17, 0.14), (0.97, 0.97, 0.95)]
    sec = [(0.97, 0.97, 0.95), (0.97, 0.97, 0.95), (0.07, 0.30, 0.88), (0.97, 0.97, 0.95), (0.07, 0.30, 0.88), (0.89, 0.17, 0.14)]
    for fp in sorted(glob.glob("/home/user/empa/cards/crowd/f*_*.png")):
        out = f"{D}/{os.path.basename(fp)}"
        if os.path.exists(out): continue
        n = int(os.path.basename(fp)[1:].split("_")[0]); cm = np.array(main[n % 3]); cs = np.array(sec[n % 6])
        a = np.asarray(Image.open(fp).convert("RGBA")).astype(np.float32) / 255
        r, g, b, al = a[..., 0], a[..., 1], a[..., 2], a[..., 3]; mx = a[..., :3].max(-1)
        amber = (r > 0.55) & (g > 0.36 * r) & (g < 0.86 * r) & (b < 0.62 * g) & (al > 0.3)
        brown = (r > 0.16) & (r < 0.6) & (r > g * 1.25) & (g >= b * 0.95) & (r > b * 1.7) & (al > 0.3)
        face = (r > 0.9) & (g > 0.9) & (b > 0.88) & (al > 0.9)          # the head: everything above the chin near it stays
        H, W = r.shape; yy, xx = np.mgrid[0:H, 0:W]
        if face.any():
            rows = np.where(face.sum(1) > 6)[0]; cols = np.where(face.sum(0) > 6)[0]
            # in the cheering pose the white of the eyes etc. is the same blob; the face is the topmost big white blob
            y1 = rows[0]
            while y1 + 1 in rows: y1 += 1
            x0, x1 = cols[0], cols[-1]; wd = x1 - x0
            head = (yy <= y1 + 1) & (xx > x0 - 0.2 * wd) & (xx < x1 + 0.2 * wd)
        else: head = np.zeros_like(face)
        v = (mx / 0.9)[..., None]
        a[..., :3] = np.where((amber & ~head)[..., None], cm * (np.clip(0.86 + 0.16 * v, 0, 1.0) if n % 3 == 2 else np.clip(0.55 + 0.5 * v, 0, 1.05)), a[..., :3])
        a[..., :3] = np.where((brown & ~head)[..., None], cs * np.clip(0.72 + 0.7 * v, 0, 1.0), a[..., :3])
        Image.fromarray((np.clip(a, 0, 1) * 255).astype(np.uint8)).save(out)
    return sorted(glob.glob(f"{D}/f*_0.png"))

# ================================================================= textures (all cab_*.png in tex/estadio)
def brick_png():
    pc, ph = T("cab_brick"), T("cab_brick_h")
    if os.path.exists(pc) and os.path.exists(ph): return pc, ph
    from PIL import Image, ImageFilter
    N = 2048; cols, rows = 8, 24; bw = N // cols; mo = 10; rs = np.random.RandomState(4)
    col = np.zeros((N, N, 3)) + np.array([0.86, 0.74, 0.56]); h = np.zeros((N, N)) + 0.2
    pal = np.array([(0.76, 0.20, 0.12), (0.83, 0.27, 0.14), (0.69, 0.16, 0.10), (0.88, 0.36, 0.18), (0.60, 0.13, 0.10)])
    for r in range(rows):
        y0 = round(r * N / rows); y1 = round((r + 1) * N / rows); off = (r % 2) * bw // 2
        cc = pal[rs.choice(5, cols, p=[0.34, 0.26, 0.2, 0.1, 0.1])] * (0.9 + 0.2 * rs.rand(cols, 1)); hh = 0.7 + 0.25 * rs.rand(cols)
        for c in range(-1, cols + 1):
            x0 = c * bw + off; xa, xb = max(0, x0 + mo // 2), min(N, x0 + bw - mo // 2)
            if xb <= xa: continue
            col[y0 + mo // 2:y1 - mo // 2, xa:xb] = cc[c % cols]; h[y0 + mo // 2:y1 - mo // 2, xa:xb] = hh[c % cols]
    f = tnoise(N, 1.7, 2); sp = rs.rand(N, N); f2 = tnoise(N, 0.9, 3, lo=40)
    col = col * (0.86 + 0.28 * f[..., None]) * (0.93 + 0.14 * sp[..., None]) * (0.92 + 0.16 * f2[..., None])
    h = np.asarray(Image.fromarray((np.clip(h * (0.8 + 0.4 * f2), 0, 1) * 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(1.6))) / 255.0
    bk.save_png(np.clip(col, 0, 1), "cab_brick"); bk.save_png(np.dstack([h, h, h]), "cab_brick_h"); return pc, ph

def paving_png():
    """warm flagstones in running bond: tile = 2.4 m (rows of 0.4 m, stones of 0.6 m)"""
    pc, ph = T("cab_paving"), T("cab_paving_h")
    if os.path.exists(pc) and os.path.exists(ph): return pc, ph
    from PIL import Image, ImageFilter
    N = 2048; cols, rows = 4, 6; bw = N // cols; mo = 12; rs = np.random.RandomState(14)
    col = np.zeros((N, N, 3)) + np.array([0.46, 0.27, 0.17]); h = np.zeros((N, N)) + 0.15
    pal = np.array([(0.80, 0.60, 0.38), (0.76, 0.47, 0.30), (0.84, 0.62, 0.32), (0.78, 0.53, 0.40), (0.70, 0.44, 0.26)])
    for r in range(rows):
        y0 = round(r * N / rows); y1 = round((r + 1) * N / rows); off = (r % 2) * bw // 2 + (r % 3) * 37
        cc = pal[rs.choice(5, cols)] * (0.92 + 0.16 * rs.rand(cols, 1)); hh = 0.7 + 0.25 * rs.rand(cols)
        for c in range(-2, cols + 1):
            x0 = c * bw + off; xa, xb = max(0, x0 + mo // 2), min(N, x0 + bw - mo // 2)
            if xb <= xa: continue
            col[y0 + mo // 2:y1 - mo // 2, xa:xb] = cc[c % cols]; h[y0 + mo // 2:y1 - mo // 2, xa:xb] = hh[c % cols]
    f = tnoise(N, 1.7, 22); sp = rs.rand(N, N); f2 = tnoise(N, 0.9, 23, lo=50)
    col = col * (0.89 + 0.22 * f[..., None]) * (0.94 + 0.12 * sp[..., None]) * (0.9 + 0.2 * f2[..., None])
    h = np.asarray(Image.fromarray((np.clip(h * (0.8 + 0.4 * f2), 0, 1) * 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(2.2))) / 255.0
    bk.save_png(np.clip(col, 0, 1), "cab_paving"); bk.save_png(np.dstack([h, h, h]), "cab_paving_h"); return pc, ph

def grass_png():
    """mown in a chequer of two greens (tile = 16 m, squares of 4 m)"""
    N = 1024; y, x = np.mgrid[0:N, 0:N] / N
    band = ((np.floor(x * 4) + np.floor(y * 4)) % 2)[..., None]
    ex = np.minimum(np.abs(((x * 4) % 1) - 0.5), np.abs(((y * 4) % 1) - 0.5)) * 2
    f = tnoise(N, 1.3, 3, lo=4)[..., None]
    g1 = np.array([0.31, 0.71, 0.10]); g2 = np.array([0.20, 0.57, 0.08])
    col = (g1 * (1 - band) + g2 * band) * (0.94 + 0.12 * f) * (0.97 + 0.03 * ex[..., None])
    return bk.save_png(np.clip(col, 0, 1), "cab_grass")

def grassdetail_png():
    """turf close-up (tile = 3 m): short blade streaks in several directions + clumps; mean 0.5 (x2 in the shader)"""
    if os.path.exists(T("cab_grassdetail")): return T("cab_grassdetail")
    N = 2048; rs = np.random.RandomState(8); acc = np.zeros((N, N), np.float32); rows = np.arange(N)
    for (deg, ln) in [(80, 13), (100, 13), (62, 9), (118, 9), (90, 17)]:
        w = rs.rand(N, N).astype(np.float32); sh = np.round(rows * math.tan(math.radians(deg - 90))).astype(int)
        a = np.stack([np.roll(w[i], sh[i]) for i in range(N)])
        a = sum(np.roll(a, k, axis=0) for k in range(-(ln // 2), ln // 2 + 1)) / ln
        a = np.stack([np.roll(a[i], -sh[i]) for i in range(N)])
        acc += (a - a.mean()) / (a.std() + 1e-6)
    acc /= 5 ** 0.5
    clump = tnoise(N, 1.5, 13, lo=6); clump = (clump - clump.mean()) / clump.std()
    v = np.clip(0.5 + 0.10 * acc + 0.03 * clump, 0, 1)
    return bk.save_png(np.clip(np.dstack([v * 1.02, v, v * 0.9]), 0, 1), "cab_grassdetail")

def dirt_png():
    """infield clay (tile = 2 m): orange-brown, fine grain, a few pebbles"""
    pc, ph = T("cab_dirt"), T("cab_dirt_h")
    if os.path.exists(pc) and os.path.exists(ph): return pc, ph
    N = 2048; rs = np.random.RandomState(31)
    f = tnoise(N, 1.8, 33); f2 = tnoise(N, 0.8, 34, lo=40); sp = rs.rand(N, N)
    v = 0.84 + 0.22 * f + 0.26 * (f2 - 0.5) + 0.14 * (sp - 0.5)
    col = np.array([0.80, 0.42, 0.20]) * v[..., None]
    from PIL import Image, ImageFilter
    pb = np.asarray(Image.fromarray(((rs.rand(N, N) > 0.9992) * 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(1.6))) / 255.0 * 9
    col = col * (1 + 0.5 * np.clip(pb, 0, 1)[..., None] * np.where(tnoise(N, 0.5, 35, lo=60) > 0.5, 1, -0.7)[..., None])
    h = np.clip(0.5 + 1.2 * (f2 - 0.5) + 0.3 * (sp - 0.5) + 0.4 * np.clip(pb, 0, 1), 0, 1)
    bk.save_png(np.clip(col, 0, 1), "cab_dirt"); bk.save_png(np.dstack([h, h, h]), "cab_dirt_h"); return pc, ph

GX0, GX1, GY0, GY1 = -55.0, 55.0, -80.0, WY + 0.2     # the campo ground plane
def fieldmask_png():
    """white = clay: home circle, base paths, infield skin, mound, warning track (covers the campo ground plane)"""
    if os.path.exists(T("cab_fieldmask")): return T("cab_fieldmask")
    from PIL import Image, ImageFilter
    W = 4096; H = int(W * (GY1 - GY0) / (GX1 - GX0))
    x, y = np.meshgrid(GX0 + (np.arange(W) + 0.5) / W * (GX1 - GX0), GY1 - (np.arange(H) + 0.5) / H * (GY1 - GY0)); hy = y - HY
    dm = np.abs(x) + np.abs(hy - BASE)
    d = (x ** 2 + hy ** 2 < 4.0 ** 2) | (x ** 2 + (hy - 18.0) ** 2 < 2.74 ** 2)
    d |= (dm > BASE - 1.3) & (dm < BASE + 1.3) & (hy < BASE + 0.5)
    d |= (np.abs(x) + (hy - BASE) > BASE - 1.3) & (x ** 2 + (hy - 18.44) ** 2 < 22.5 ** 2) & (hy > np.abs(x) - 1.6)
    d |= (y > WY - 1.6)
    im = Image.fromarray((d * 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(2.0)); im.save(T("cab_fieldmask")); return T("cab_fieldmask")

LEAF = [(0, -1), (0.42, -0.55), (1.0, -0.62), (0.72, -0.05), (0.92, 0.45), (0.36, 0.38), (0, 1.0), (-0.36, 0.38), (-0.92, 0.45), (-0.72, -0.05), (-1.0, -0.62), (-0.42, -0.55)]
def _leaves(N, M, n, seed, keep, r0=34, r1=58):
    """n ivy leaves painted dark to light on an N x M tile that wraps in x (and in y if M == N): colour RGBA + height"""
    from PIL import Image, ImageDraw
    rs = random.Random(seed); im = Image.new("RGBA", (N, M), (0, 0, 0, 0)); hm = Image.new("L", (N, M), 0); d = ImageDraw.Draw(im); dh = ImageDraw.Draw(hm)
    C0, C1, C2 = np.array([0.03, 0.26, 0.05]), np.array([0.10, 0.50, 0.08]), np.array([0.34, 0.74, 0.12])
    for i in range(n):
        t = i / n; cx, cy = rs.uniform(0, N), rs.uniform(0, M)
        if not keep(cx, cy, rs): continue
        r = rs.uniform(r0, r1); an = rs.gauss(0, 0.55); ca, sa = math.cos(an), math.sin(an)
        tt = min(1, max(0, t + rs.uniform(-0.18, 0.18))); c = (C0 + (C1 - C0) * tt * 2) if tt < 0.5 else (C1 + (C2 - C1) * (tt - 0.5) * 2)
        if rs.random() < 0.06: c = np.array([0.62, 0.78, 0.14])
        c = c * rs.uniform(0.88, 1.12); fill = tuple(int(255 * min(1, v)) for v in c) + (255,); edge = tuple(int(255 * min(1, v * 0.55)) for v in c) + (255,)
        vein = tuple(int(255 * min(1, v * 1.35 + 0.05)) for v in c) + (255,)
        for ox in (-N, 0, N):
            for oy in ((-M, 0, M) if M == N else (0,)):
                if cx + ox < -r or cx + ox > N + r or cy + oy < -r or cy + oy > M + r: continue
                P = [(cx + ox + r * (px * ca - py * sa), cy + oy + r * (px * sa + py * ca)) for (px, py) in LEAF]
                d.polygon(P, fill=fill, outline=edge); d.line([P[0], P[6]], fill=vein, width=2); d.line([P[2], ((P[0][0] + P[6][0]) / 2, (P[0][1] + P[6][1]) / 2), P[10]], fill=vein, width=1)
                dh.polygon(P, fill=int(40 + 190 * t + rs.uniform(-12, 12)))
    return im, hm

def ivy_png():
    """lush ivy (tile = 3 m, wraps both ways) + height"""
    pc, ph = T("cab_ivy"), T("cab_ivy_h")
    if os.path.exists(pc) and os.path.exists(ph): return pc, ph
    from PIL import ImageFilter
    N = 2048
    im, hm = _leaves(N, N, 5600, 12, lambda cx, cy, rs: True)
    a = np.asarray(im).astype(np.float32) / 255; f = tnoise(N, 1.6, 7)[..., None]; a[..., :3] *= (0.86 + 0.28 * f)
    bk.save_png(np.clip(a, 0, 1), "cab_ivy"); hm.filter(ImageFilter.GaussianBlur(1.5)).convert("RGB").save(ph); return pc, ph

def ivyfringe_png():
    """the ragged edge of the ivy (3 m x 0.75 m): dense at the bottom of the image, thinning out upwards"""
    pc = T("cab_ivyfringe")
    if os.path.exists(pc): return pc
    N, M = 2048, 512
    im, hm = _leaves(N, M, 900, 5, lambda cx, cy, rs: rs.random() < (cy / M) ** 1.6 * 1.25 and cy > 60)
    im.save(pc); return pc

def sky_png():
    """the sky the cameras see: azimuth -60..60 deg around +y (u), elevation 0..60 deg (v); blue gradient + cumulus"""
    if os.path.exists(T("cab_sky")): return T("cab_sky")
    W, H = 4096, 2048; v = (np.arange(H)[::-1] + 0.5) / H
    stops = [(0.0, (0.52, 0.78, 1.0)), (0.15, (0.30, 0.61, 0.99)), (0.5, (0.12, 0.44, 0.94)), (1.0, (0.07, 0.33, 0.87))]
    grad = np.stack([np.interp(v, [s[0] for s in stops], [s[1][k] for s in stops]) for k in range(3)], -1)
    img = np.repeat(grad[:, None, :], W, 1); A, E = np.meshgrid((np.arange(W) + 0.5) / W * 120 - 60, v * 60)
    n1 = bk.fbm(H, W, 5, seed=41, base=10); n2 = bk.fbm(H, W, 4, seed=42, base=80); rs = np.random.RandomState(9)
    clouds = [(-10.5, 13.0, 9, 3.4), (9.8, 17.0, 7.5, 2.8), (2.5, 21.6, 10, 3.0), (-5, 27, 9, 3.2), (-36, 12, 12, 4), (33, 10, 13, 4), (-48, 23, 10, 3.2), (46, 25, 12, 4),
              (25, 34, 12, 4), (-27, 31, 11, 4), (6, 47, 16, 6), (-19, 40, 14, 5), (-21, 19.5, 6, 2.2), (20.5, 22.5, 6.5, 2.4), (38, 44, 14, 5), (-44, 50, 14, 5)]
    for (ca, ce, cw, ch) in clouds:
        d = np.zeros((H, W)) - 1
        for i in range(18):
            px = rs.uniform(-0.5, 0.5); r = ch * rs.uniform(0.5, 1.0) * (1 - 0.55 * (2 * px) ** 2); cx = ca + px * cw * 0.85; cy = ce + r * 0.85
            d = np.maximum(d, 1 - np.hypot(A - cx, E - cy) / r)
        d = d + 0.38 * (n1 - 0.5) + 0.2 * (n2 - 0.5)
        a = sstep(0.0, 0.2, d) * sstep(ce - 0.15 * ch, ce + 0.3 * ch, E)
        s = np.clip(0.75 * np.clip((E - ce) / (ch * 1.25), 0, 1) + 0.35 * np.clip(d, 0, 1) + 0.25 * (n1 - 0.5), 0, 1)[..., None]
        ccol = np.array([0.74, 0.84, 0.98]) * (1 - s) + np.array([1.0, 1.0, 1.0]) * s
        img = img * (1 - a[..., None]) + ccol * a[..., None]
    return bk.save_png(np.clip(img, 0, 1), "cab_sky")

def bunting_png():
    """a half-round pleated fan of red, white and blue cloth (hangs from its straight top edge)"""
    if os.path.exists(T("cab_bunting")): return T("cab_bunting")
    W, H = 1024, 512; y, x = np.mgrid[0:H, 0:W]; dx = (x - W / 2) / (W / 2); dy = y / H; r = np.hypot(dx, dy); an = np.arctan2(dy, dx)
    col = np.where((r < 0.36)[..., None], np.array([0.09, 0.30, 0.88]), np.where((r < 0.68)[..., None], np.array([0.98, 0.97, 0.93]), np.array([0.89, 0.16, 0.14])))
    pl = 0.80 + 0.20 * np.cos(an * 26); col = col * pl[..., None]
    a = (r < 0.985).astype(float)
    return bk.save_png(np.dstack([np.clip(col, 0, 1), a]), "cab_bunting")

def stripes_png(name, cols, n):
    N = 256; x = np.mgrid[0:N, 0:N][1]; k = (x * n // N) % len(cols)
    return bk.save_png(np.array(cols)[k] * (0.94 + 0.08 * bk.fbm(N, N, 3, seed=7, base=16)[..., None]), "cab_" + name)

def poster_png(k):
    """posters with shapes only: a ball over a sunburst, crossed bats on a diamond, a pennant with stars, the diamond from above"""
    p = T(f"cab_poster{k}")
    if os.path.exists(p): return p
    from PIL import Image, ImageDraw
    W, H = 600, 840; S = 3; R, Bl, Y, Wh, G, Cr, Br = (226, 51, 43), (20, 80, 224), (247, 200, 30), (250, 247, 236), (47, 160, 80), (248, 230, 180), (150, 86, 40)
    bg, bd = [(Bl, Y), (Cr, R), (R, Wh), (Y, Bl), (G, Cr), (Wh, Bl)][k % 6]
    im = Image.new("RGB", (W * S, H * S), bg); d = ImageDraw.Draw(im); cx, cy = W * S // 2, int(H * S * 0.44)
    def star(x, y, r, col):
        d.polygon([(x + (r if i % 2 == 0 else r * 0.42) * math.sin(i * math.pi / 5), y - (r if i % 2 == 0 else r * 0.42) * math.cos(i * math.pi / 5)) for i in range(10)], fill=col)
    if k % 6 == 0:      # ball over a sunburst
        for i in range(16):
            a0, a1 = i * math.pi / 8, (i + 0.5) * math.pi / 8
            d.polygon([(cx, cy), (cx + 2600 * math.cos(a0), cy + 2600 * math.sin(a0)), (cx + 2600 * math.cos(a1), cy + 2600 * math.sin(a1))], fill=Y)
        d.ellipse([cx - 520, cy - 520, cx + 520, cy + 520], fill=Wh, outline=(40, 30, 60), width=14)
        for sg in (-1, 1):
            d.arc([cx + sg * 300 - 420, cy - 420, cx + sg * 300 + 420, cy + 420], 110 if sg > 0 else -70, 250 if sg > 0 else 70, fill=R, width=20)
    elif k % 6 == 1:    # crossed bats on a diamond
        d.polygon([(cx, cy - 640), (cx + 640, cy), (cx, cy + 640), (cx - 640, cy)], fill=R)
        for sg in (-1, 1):
            b = Image.new("RGBA", (W * S, H * S), (0, 0, 0, 0)); db = ImageDraw.Draw(b)
            db.rounded_rectangle([cx - 46, cy - 620, cx + 46, cy + 300], 46, fill=Br + (255,)); db.rounded_rectangle([cx - 24, cy + 200, cx + 24, cy + 600], 20, fill=Br + (255,)); db.ellipse([cx - 44, cy + 580, cx + 44, cy + 650], fill=Br + (255,))
            b = b.rotate(sg * 38, center=(cx, cy), resample=Image.BICUBIC); im.paste(b, (0, 0), b)
        d = ImageDraw.Draw(im); d.ellipse([cx - 130, cy + 380, cx + 130, cy + 640], fill=Wh, outline=(40, 30, 60), width=10)
    elif k % 6 == 2:    # pennant with stars
        d.polygon([(200, cy - 430), (W * S - 180, cy), (200, cy + 430)], fill=Bl); d.rectangle([150, cy - 520, 210, cy + 900], fill=Y)
        for i in range(3): star(480 + i * 330, cy, 120 - i * 26, Wh)
    elif k % 6 == 3:    # the diamond from above
        d.pieslice([cx - 900, cy - 700, cx + 900, cy + 1100], 225, 315, fill=G); d.polygon([(cx, cy + 620), (cx + 400, cy + 220), (cx, cy - 180), (cx - 400, cy + 220)], fill=(214, 120, 60))
        d.polygon([(cx, cy + 500), (cx + 280, cy + 220), (cx, cy - 60), (cx - 280, cy + 220)], fill=G); d.ellipse([cx - 60, cy + 160, cx + 60, cy + 280], fill=(214, 120, 60))
        for (px, py) in [(cx, cy + 600), (cx + 380, cy + 220), (cx, cy - 160), (cx - 380, cy + 220)]: d.rectangle([px - 36, py - 36, px + 36, py + 36], fill=Wh)
    elif k % 6 == 4:    # a cap
        d.pieslice([cx - 520, cy - 480, cx + 520, cy + 560], 180, 360, fill=Bl); d.ellipse([cx - 700, cy - 40, cx + 180, cy + 190], fill=R); d.ellipse([cx - 60, cy - 540, cx + 60, cy - 420], fill=R)
        for i in range(3): star(cx - 420 + i * 420, cy + 700, 110, Y)
    else:               # stripes and a big star
        for i in range(7): d.rectangle([0, i * H * S // 7, W * S, i * H * S // 7 + H * S // 14], fill=R)
        d.ellipse([cx - 560, cy - 560, cx + 560, cy + 560], fill=Bl); star(cx, cy, 460, Wh)
    for i in range(5): d.rectangle([260 + i * 270, H * S - 420, 440 + i * 270, H * S - 360], fill=bd)     # a row of plain blocks (no letters)
    d.rectangle([0, 0, W * S - 1, H * S - 1], outline=bd, width=70); d.rectangle([92, 92, W * S - 93, H * S - 93], outline=Wh if bd != Wh else R, width=12)
    im.resize((W, H), Image.LANCZOS).save(p); return p

# ================================================================= materials
def texmat(name, col, bump=None, tile=1.0, rough=0.8, bstr=0.5, bdist=0.012, alpha=False, vary=0.0, vscale=0.3, spec=0.3, emis=0.0):
    """principled from a colour image (+ optional height image), UVs in metres / tile, optional large-scale brightness variation"""
    m, nt, out = bk._nodes(name)
    bs = nt.nodes.new("ShaderNodeBsdfPrincipled"); bs.inputs["Roughness"].default_value = rough; bs.inputs["Specular IOR Level"].default_value = spec
    uv = nt.nodes.new("ShaderNodeUVMap"); mp = nt.nodes.new("ShaderNodeMapping"); mp.inputs["Scale"].default_value = (1 / tile, 1 / tile, 1); bk._link(nt, uv.outputs["UV"], mp.inputs["Vector"])
    tx = nt.nodes.new("ShaderNodeTexImage"); tx.image = bpy.data.images.load(col, check_existing=True); bk._link(nt, mp.outputs["Vector"], tx.inputs["Vector"]); c = tx.outputs["Color"]
    if vary:
        tc = nt.nodes.new("ShaderNodeTexCoord"); n1 = nt.nodes.new("ShaderNodeTexNoise"); n1.inputs["Scale"].default_value = vscale; n1.inputs["Detail"].default_value = 3
        bk._link(nt, tc.outputs["Object"], n1.inputs["Vector"]); mr = nt.nodes.new("ShaderNodeMapRange"); mr.inputs["From Min"].default_value = 0.3; mr.inputs["From Max"].default_value = 0.7
        mr.inputs["To Min"].default_value = 1 - vary; mr.inputs["To Max"].default_value = 1 + vary; bk._link(nt, n1.outputs["Fac"], mr.inputs["Value"])
        sc_ = nt.nodes.new("ShaderNodeVectorMath"); sc_.operation = "SCALE"; bk._link(nt, c, sc_.inputs[0]); bk._link(nt, mr.outputs["Result"], sc_.inputs["Scale"]); c = sc_.outputs["Vector"]
    bk._link(nt, c, bs.inputs["Base Color"])
    if alpha: bk._link(nt, tx.outputs["Alpha"], bs.inputs["Alpha"])
    if emis: bk._link(nt, c, bs.inputs["Emission Color"]); bs.inputs["Emission Strength"].default_value = emis
    if bump:
        tb = nt.nodes.new("ShaderNodeTexImage"); tb.image = bpy.data.images.load(bump, check_existing=True); tb.image.colorspace_settings.name = "Non-Color"; bk._link(nt, mp.outputs["Vector"], tb.inputs["Vector"])
        bp = nt.nodes.new("ShaderNodeBump"); bp.inputs["Strength"].default_value = bstr; bp.inputs["Distance"].default_value = bdist
        bk._link(nt, tb.outputs["Color"], bp.inputs["Height"]); bk._link(nt, bp.outputs["Normal"], bs.inputs["Normal"])
    bk._link(nt, bs.outputs["BSDF"], out.inputs["Surface"]); return m

def ground_mat(name, mask=None):
    """mown grass (object-space tiles: chequer 16 m x turf detail 3 m); with a mask (UV 0..1) the clay of the infield replaces it"""
    m, nt, out = bk._nodes(name); N = nt.nodes.new
    bs = N("ShaderNodeBsdfPrincipled"); bs.inputs["Specular IOR Level"].default_value = 0.25
    tc = N("ShaderNodeTexCoord")
    def img(path, tile, nc=False):
        mp = N("ShaderNodeMapping"); mp.inputs["Scale"].default_value = (1 / tile, 1 / tile, 1); bk._link(nt, tc.outputs["Object"], mp.inputs["Vector"])
        tx = N("ShaderNodeTexImage"); tx.image = bpy.data.images.load(path, check_existing=True); bk._link(nt, mp.outputs["Vector"], tx.inputs["Vector"])
        if nc: tx.image.colorspace_settings.name = "Non-Color"
        return tx
    tg = img(grass_png(), 16.0); td = img(grassdetail_png(), 3.0)
    mx = N("ShaderNodeMix"); mx.data_type = "RGBA"; mx.blend_type = "MULTIPLY"; mx.inputs["Factor"].default_value = 1.0
    bk._link(nt, tg.outputs["Color"], mx.inputs[6]); bk._link(nt, td.outputs["Color"], mx.inputs[7])
    sc_ = N("ShaderNodeVectorMath"); sc_.operation = "SCALE"; sc_.inputs["Scale"].default_value = 2.0; bk._link(nt, mx.outputs[2], sc_.inputs[0])
    col = sc_.outputs["Vector"]; hgt = td.outputs["Color"]; bs.inputs["Roughness"].default_value = 0.7
    if mask:
        pc, ph = dirt_png(); dc = img(pc, 2.0); dh = img(ph, 2.0, True)
        tm = N("ShaderNodeTexImage"); tm.image = bpy.data.images.load(mask, check_existing=True); tm.image.colorspace_settings.name = "Non-Color"; tm.interpolation = "Cubic"; tm.extension = "EXTEND"
        nz = N("ShaderNodeTexNoise"); nz.inputs["Scale"].default_value = 9.0; nz.inputs["Detail"].default_value = 4; bk._link(nt, tc.outputs["Object"], nz.inputs["Vector"])
        ad = N("ShaderNodeMath"); ad.operation = "MULTIPLY_ADD"; ad.inputs[1].default_value = 0.22; bk._link(nt, nz.outputs["Fac"], ad.inputs[0]); bk._link(nt, tm.outputs["Color"], ad.inputs[2])
        mr = N("ShaderNodeMapRange"); mr.inputs["From Min"].default_value = 0.59; mr.inputs["From Max"].default_value = 0.63; bk._link(nt, ad.outputs[0], mr.inputs["Value"])
        m2 = N("ShaderNodeMix"); m2.data_type = "RGBA"; bk._link(nt, mr.outputs["Result"], m2.inputs["Factor"]); bk._link(nt, col, m2.inputs[6]); bk._link(nt, dc.outputs["Color"], m2.inputs[7]); col = m2.outputs[2]
        m3 = N("ShaderNodeMix"); m3.data_type = "RGBA"; bk._link(nt, mr.outputs["Result"], m3.inputs["Factor"]); bk._link(nt, hgt, m3.inputs[6]); bk._link(nt, dh.outputs["Color"], m3.inputs[7]); hgt = m3.outputs[2]
    bk._link(nt, col, bs.inputs["Base Color"])
    bp = N("ShaderNodeBump"); bp.inputs["Strength"].default_value = 0.8; bp.inputs["Distance"].default_value = 0.03
    bk._link(nt, hgt, bp.inputs["Height"]); bk._link(nt, bp.outputs["Normal"], bs.inputs["Normal"])
    bk._link(nt, bs.outputs["BSDF"], out.inputs["Surface"]); return m

# ================================================================= geometry: many primitives in one mesh (no bpy.ops)
class MB:
    """boxes, cylinders, spheres and loose faces gathered in one mesh; UVs are a box projection in metres"""
    def __init__(s, name): s.name = name; s.bm = bmesh.new(); s.uv = s.bm.loops.layers.uv.new(); s.mats = []; s.M = None
    def _mi(s, mat):
        if mat not in s.mats: s.mats.append(mat)
        return s.mats.index(mat)
    def face(s, pts, mat, uvs=None, smooth=False):
        pts = [Vector(p) for p in pts]; vs = [s.bm.verts.new(s.M @ p if s.M else p) for p in pts]
        f = s.bm.faces.new(vs); f.material_index = s._mi(mat); f.smooth = smooth
        if uvs is None:
            n = (pts[1] - pts[0]).cross(pts[2] - pts[0]); ax = max(range(3), key=lambda i: abs(n[i]))
            uvs = [((p.x, p.y) if ax == 2 else (p.x, p.z) if ax == 1 else (p.y, p.z)) for p in pts]
        for l, u in zip(f.loops, uvs): l[s.uv].uv = u
        return f
    def box(s, x0, y0, z0, x1, y1, z1, mat, top=None):
        x0, x1 = min(x0, x1), max(x0, x1); y0, y1 = min(y0, y1), max(y0, y1); z0, z1 = min(z0, z1), max(z0, z1)
        s.face([(x0, y0, z0), (x1, y0, z0), (x1, y0, z1), (x0, y0, z1)], mat); s.face([(x1, y1, z0), (x0, y1, z0), (x0, y1, z1), (x1, y1, z1)], mat)
        s.face([(x1, y0, z0), (x1, y1, z0), (x1, y1, z1), (x1, y0, z1)], mat); s.face([(x0, y1, z0), (x0, y0, z0), (x0, y0, z1), (x0, y1, z1)], mat)
        s.face([(x0, y0, z1), (x1, y0, z1), (x1, y1, z1), (x0, y1, z1)], top or mat); s.face([(x0, y1, z0), (x1, y1, z0), (x1, y0, z0), (x0, y0, z0)], mat)
    def cyl(s, p0, p1, r, mat, n=12, r1=None, cap=True):
        p0, p1 = Vector(p0), Vector(p1); d = (p1 - p0).normalized(); r1 = r if r1 is None else r1
        a = d.cross(Vector((0, 0, 1)) if abs(d.z) < 0.9 else Vector((1, 0, 0))).normalized(); b = d.cross(a)
        ring = lambda p, rr: [p + rr * (math.cos(2 * math.pi * i / n) * a + math.sin(2 * math.pi * i / n) * b) for i in range(n)]
        A, B = ring(p0, r), ring(p1, r1); T_ = lambda p: s.M @ p if s.M else p
        va = [s.bm.verts.new(T_(p)) for p in A]; vb = [s.bm.verts.new(T_(p)) for p in B]; mi = s._mi(mat)
        for i in range(n):
            f = s.bm.faces.new([va[i], va[(i + 1) % n], vb[(i + 1) % n], vb[i]]); f.material_index = mi; f.smooth = True
            for l, u in zip(f.loops, [(i / n, 0), ((i + 1) / n, 0), ((i + 1) / n, 1), (i / n, 1)]): l[s.uv].uv = u
        if cap:
            if r > 1e-5: s.face(A[::-1], mat)
            if r1 > 1e-5: s.face(B, mat)
    def sphere(s, c, r, mat, seg=14, rings=8, sc=(1, 1, 1)):
        c = Vector(c); mi = s._mi(mat); T_ = lambda p: s.M @ p if s.M else p; grid = []
        for j in range(rings + 1):
            th = math.pi * j / rings
            grid.append([s.bm.verts.new(T_(c + Vector((r * sc[0] * math.sin(th) * math.cos(2 * math.pi * i / seg), r * sc[1] * math.sin(th) * math.sin(2 * math.pi * i / seg), r * sc[2] * math.cos(th))))) for i in range(seg)] if 0 < j < rings
                        else [s.bm.verts.new(T_(c + Vector((0, 0, r * sc[2] * math.cos(th)))))])
        for j in range(rings):
            for i in range(seg):
                a, b = grid[j], grid[j + 1]; i2 = (i + 1) % seg
                vs = [a[0], b[i], b[i2]] if j == 0 else [a[i], b[0], a[i2]] if j == rings - 1 else [a[i], b[i], b[i2], a[i2]]
                f = s.bm.faces.new(vs); f.material_index = mi; f.smooth = True
    def mesh(s):
        me = bpy.data.meshes.new(s.name); s.bm.normal_update(); s.bm.to_mesh(me); s.bm.free()
        for m in s.mats: me.materials.append(m)
        return me
    def done(s, C):
        ob = bpy.data.objects.new(s.name, s.mesh()); C.objects.link(ob); return ob

def pennants(mb, p0, p1, sag, n, mats, m_str, w=0.2, h=0.28, rs=random):
    """a string from p0 to p1 hanging 'sag' in the middle, with n triangular pennants"""
    p0, p1 = Vector(p0), Vector(p1); P = lambda t: p0.lerp(p1, t) - Vector((0, 0, sag * 4 * t * (1 - t)))
    side = (p1 - p0).cross(Vector((0, 0, 1))).normalized(); m = 2 * n
    for i in range(m): mb.cyl(P(i / m), P((i + 1) / m), 0.006, m_str, 5, cap=False)
    L = (p1 - p0).length; hw = min(0.5 / n * 0.8, w / 2 / L)
    for i in range(n):
        tm = (i + 0.5) / n; a, b = P(tm - hw), P(tm + hw); tip = (a + b) / 2 + Vector((0, 0, -h)) + side * rs.uniform(-0.07, 0.07)
        mb.face([a, b, tip], mats[i % len(mats)], uvs=[(0, 1), (1, 1), (0.5, 0)])

def flagpole(mb, x, y, z0, z1, m_pole, m_flag, fw=1.5, fh=0.8, tri=True, r=0.04, m_ball=None, rs=random):
    """a pole with a flag flying towards +x (slightly towards the camera), fixed just under the top"""
    mb.cyl((x, y, z0), (x, y, z1), r, m_pole, 8); mb.sphere((x, y, z1 + r * 1.6), r * 2.0, m_ball or m_pole, 8, 6)
    n = 6; dz = rs.uniform(-0.1, 0.1) * fh; pts = []
    for i in range(n + 1):
        t = i / n; wv = 0.06 * fw * math.sin(t * 7.0 + rs.uniform(0, 1.0)); px = x + r + fw * t; py = y - 0.02 - 0.18 * fw * t + wv
        hh = fh * (1 - t) if tri else fh; zc = z1 - 0.1 - fh / 2 + dz * t - 0.12 * fw * t * t
        pts.append(((px, py, zc + hh / 2), (px, py, zc - hh / 2)))
    for i in range(n):
        (a, b), (c, d) = pts[i], pts[i + 1]
        if tri and i == n - 1: mb.face([b, c, a], m_flag, uvs=[(0, 0), (1, 0.5), (0, 1)], smooth=True)
        else: mb.face([b, d, c, a], m_flag, uvs=[(i / n, 0), ((i + 1) / n, 0), ((i + 1) / n, 1), (i / n, 1)], smooth=True)

def bunting(mb, x, y, ztop, r, m):
    mb.face([(x - r, y, ztop - r), (x + r, y, ztop - r), (x + r, y, ztop), (x - r, y, ztop)], m, uvs=[(0, 0), (1, 0), (1, 1), (0, 1)])

def fans(crowd, cmesh, cmats, xs, y, z, s=0.92, occ=0.93, rs=random):
    for i, x in enumerate(xs):
        if rs.random() > occ: continue
        ob = bpy.data.objects.new("fan", cmesh); crowd.objects.link(ob)
        ob.location = (x + rs.uniform(-0.05, 0.05), y + (0.035 if i % 2 else -0.035) + rs.uniform(-0.02, 0.02), z)
        ob.rotation_euler = (0, 0, rs.uniform(-0.15, 0.15)); k = s * rs.uniform(0.94, 1.05); ob.scale = (k, k, k)
        ob.material_slots[0].link = "OBJECT"; ob.material_slots[0].material = rs.choice(cmats)

# ================================================================= shared materials
def mats():
    M = {}
    pc, ph = brick_png(); M["brick"] = texmat("cab_brickm", pc, ph, tile=1.8, rough=0.85, bstr=0.7, vary=0.10)
    pc, ph = paving_png(); M["paving"] = texmat("cab_pavingm", pc, ph, tile=2.4, rough=0.75, bstr=0.6, vary=0.06, vscale=0.5)
    pc, ph = dirt_png(); M["dirt"] = texmat("cab_dirtm", pc, ph, tile=2.0, rough=0.9, bstr=0.6, bdist=0.03)
    M["track"] = texmat("cab_trackm", T("cab_dirt"), T("cab_dirt_h"), tile=1.6, rough=0.9, bstr=0.7, bdist=0.03, vary=0.06)
    M["grass"] = ground_mat("cab_grassm")
    M["stone"] = bk.pbr("cab_stone", "#f3dca6", rough=0.7, noise=0.14, nscale=5, bump=0.25, bscale=50)
    M["stone2"] = bk.pbr("cab_stone2", "#e9c98a", rough=0.7, noise=0.14, nscale=5, bump=0.25, bscale=50)
    M["iron"] = bk.pbr("cab_iron", "#157a3a", rough=0.38, noise=0.18, nscale=8, bump=0.12, coat=0.3)
    M["irond"] = bk.pbr("cab_irond", "#0e5a2c", rough=0.4, noise=0.18, nscale=8, bump=0.12, coat=0.3)
    M["wood_g"] = bk.pbr("cab_woodgreen", "#1f9a44", rough=0.45, noise=0.10, nscale=2.2, bump=0.08, bscale=90, coat=0.25)
    M["red"] = bk.pbr("cab_red", "#d8261f", rough=0.38, noise=0.12, coat=0.4); M["blue"] = bk.pbr("cab_blue", "#1648d8", rough=0.38, noise=0.12, coat=0.4)
    M["yel"] = bk.pbr("cab_yel", "#f7c81e", rough=0.38, noise=0.10, coat=0.4); M["cream"] = bk.pbr("cab_cream", "#fbeecb", rough=0.5, noise=0.06)
    M["white"] = bk.pbr("cab_white", "#f6f4ec", rough=0.5, noise=0.05); M["brass"] = bk.pbr("cab_brass", "#e0a93a", rough=0.28, metal=1.0, noise=0.1)
    M["step"] = bk.pbr("cab_step", "#dba24e", rough=0.8, noise=0.16, nscale=3.0, bump=0.2, bscale=40, base2="#c98a3c")
    M["umber"] = bk.pbr("cab_umber", "#7a4322", rough=0.85, noise=0.25, nscale=2.0, bump=0.2)
    M["string"] = bk.pbr("cab_string", "#f1e6c8", rough=0.8, noise=0.0, bump=0.0)
    M["cloth"] = [bk.pbr(f"cab_cloth{i}", c, rough=0.8, noise=0.06, bump=0.1, bscale=200) for i, c in enumerate([RED, BLUE, YEL])]
    M["bulb"] = bk.emit("cab_bulbglow", "#ffe2a0", 5.0); M["globe"] = bk.emit("cab_globeglow", "#fff0c8", 1.6)
    M["bunting"] = texmat("cab_buntingm", bunting_png(), rough=0.85, alpha=True)
    M["posters"] = [texmat(f"cab_posterm{k}", poster_png(k), rough=0.6) for k in range(6)]
    return M

# ================================================================= zone A: the street and the gate
def lamp(mb, x, y, M, h=3.3):
    mb.cyl((x, y, 0), (x, y, 0.08), 0.2, M["iron"], 12); mb.cyl((x, y, 0.08), (x, y, 0.6), 0.14, M["iron"], 12, r1=0.07); mb.cyl((x, y, 0.6), (x, y, h), 0.055, M["iron"], 10, r1=0.045)
    for z in (0.62, 1.1, h - 0.02): mb.cyl((x, y, z), (x, y, z + 0.05), 0.085, M["irond"], 10)
    mb.cyl((x - 0.32, y, h - 0.35), (x + 0.32, y, h - 0.35), 0.022, M["iron"], 8)
    mb.cyl((x, y, h + 0.03), (x, y, h + 0.12), 0.11, M["iron"], 10, r1=0.15); mb.sphere((x, y, h + 0.34), 0.25, M["globe"], 18, 12)
    mb.cyl((x, y, h + 0.56), (x, y, h + 0.72), 0.07, M["iron"], 8, r1=0.0)

def zone_a(M, L):
    C = bk.collection("puerta"); rs = random.Random(3)
    # ---- ground: pavement (runs on under the arch into the concourse), kerb, street
    g = MB("pavement"); g.face([(-FW - 4, -5.0, 0), (FW + 4, -5.0, 0), (FW + 4, 9.6, 0), (-FW - 4, 9.6, 0)], M["paving"])
    m_kerb = bk.pbr("cab_kerb", "#e8c890", rough=0.7, noise=0.15, nscale=4, bump=0.3, bscale=30)
    g.box(-FW - 4, -5.16, -0.14, FW + 4, -5.0, 0.0, m_kerb)
    m_road = bk.pbr("cab_road", "#8a4a36", rough=0.85, noise=0.3, nscale=5, bump=0.5, bscale=120, base2="#6e3a2c")
    g.face([(-FW - 4, -6.5, -0.14), (FW + 4, -6.5, -0.14), (FW + 4, -5.16, -0.14), (-FW - 4, -5.16, -0.14)], m_road); g.done(C)
    # ---- facade: brick wall with the arch cut out
    w = MB("facade"); br = M["brick"]
    w.face([(-FW, FY, 0), (-AW, FY, 0), (-AW, FY, FH), (-FW, FY, FH)], br); w.face([(AW, FY, 0), (FW, FY, 0), (FW, FY, FH), (AW, FY, FH)], br)
    n = 24
    for i in range(n):
        x0, x1 = -AW + 2 * AW * i / n, -AW + 2 * AW * (i + 1) / n; zc = lambda x: AJ + math.sqrt(max(0, AW * AW - x * x))
        w.face([(x0, FY, zc(x0)), (x1, FY, zc(x1)), (x1, FY, FH), (x0, FY, FH)], br)
    for sx in (-1, 1): w.face([(sx * FW, FY, 0), (sx * FW, FY + 6.6, 0), (sx * FW, FY + 6.6, FH), (sx * FW, FY, FH)], br)
    # stone arch: voussoirs, keystone, quoined jambs, reveals
    nv = 15; YS = FY - 0.05
    for i in range(nv):
        a0, a1 = math.pi * i / nv, math.pi * (i + 1) / nv; key = i == nv // 2; R2 = AW + (0.40 if key else 0.30); yf = FY - (0.10 if key else 0.05); m = M["stone"] if (i % 2 == 0 or key) else M["stone2"]
        pi0, pi1 = (AW * math.cos(a0), AJ + AW * math.sin(a0)), (AW * math.cos(a1), AJ + AW * math.sin(a1)); po0, po1 = (R2 * math.cos(a0), AJ + R2 * math.sin(a0)), (R2 * math.cos(a1), AJ + R2 * math.sin(a1))
        w.face([(pi0[0], yf, pi0[1]), (po0[0], yf, po0[1]), (po1[0], yf, po1[1]), (pi1[0], yf, pi1[1])], m)
        w.face([(po0[0], yf, po0[1]), (po0[0], FY, po0[1]), (po1[0], FY, po1[1]), (po1[0], yf, po1[1])], m)
        w.face([(pi0[0], yf, pi0[1]), (pi1[0], yf, pi1[1]), (pi1[0], FY + FT, pi1[1]), (pi0[0], FY + FT, pi0[1])], M["stone2"] if i % 2 else M["stone"])
        for (pi, po) in ((pi0, po0), (pi1, po1)): w.face([(pi[0], yf, pi[1]), (po[0], yf, po[1]), (po[0], FY, po[1]), (pi[0], FY, pi[1])], m)
    for sx in (-1, 1):
        w.face([(sx * AW, FY, 0), (sx * AW, FY + FT, 0), (sx * AW, FY + FT, AJ), (sx * AW, FY, AJ)], M["stone"])
        for k in range(6):
            z0 = k * AJ / 6; wd = 0.36 if k % 2 == 0 else 0.26
            w.box(sx * AW, YS - (0.01 if k % 2 == 0 else 0), z0, sx * (AW + wd), FY, z0 + AJ / 6 - 0.012, M["stone"] if k % 2 == 0 else M["stone2"])
    # plinth, pilasters, string course, cornice, parapet
    PIL_X = [sx * (3.9 + 4.4 * k) for sx in (-1, 1) for k in range(4)]
    for sx in (-1, 1): w.box(sx * (AW + 0.36), FY - 0.07, 0, sx * FW, FY, 0.5, M["stone"]); w.box(sx * (AW + 0.36), FY - 0.09, 0.5, sx * FW, FY, 0.56, M["stone2"])
    for x in PIL_X: w.box(x - 0.24, FY - 0.14, 0, x + 0.24, FY, 0.62, M["stone"]); w.box(x - 0.2, FY - 0.11, 0.62, x + 0.2, FY, 7.9, br); w.box(x - 0.26, FY - 0.16, 7.9, x + 0.26, FY, 8.2, M["stone"])
    w.box(-FW, FY - 0.08, 4.62, FW, FY, 4.8, M["stone"]); w.box(-FW, FY - 0.22, 8.2, FW, FY + FT, 8.42, M["stone"]); w.box(-FW, FY - 0.14, 8.42, FW, FY + FT, 8.6, M["stone2"])
    # upper-floor arched windows (green frames, deep blue glass), flags on the roof
    m_glass = bk.pbr("cab_glassblue", "#1b3f8a", rough=0.12, noise=0.2, nscale=1.5, bump=0.0, spec=0.8, coat=0.5)
    wx = [sx * (1.1 + 2.2 * k) for sx in (-1, 1) for k in range(9)]
    for x in wx:
        if any(abs(x - px) < 0.75 for px in PIL_X): continue
        w.box(x - 0.52, FY - 0.045, 5.3, x + 0.52, FY, 7.0, M["wood_g"]); w.box(x - 0.44, FY - 0.055, 5.38, x + 0.44, FY, 6.92, m_glass)
        w.box(x - 0.025, FY - 0.07, 5.38, x + 0.025, FY, 6.92, M["wood_g"]); w.box(x - 0.44, FY - 0.07, 6.2, x + 0.44, FY, 6.25, M["wood_g"])
        w.box(x - 0.62, FY - 0.13, 5.18, x + 0.62, FY, 5.3, M["stone"]); w.box(x - 0.6, FY - 0.09, 7.0, x + 0.6, FY, 7.16, M["stone2"])
        bunting(w, x, FY - 0.14, 5.2, 0.42, M["bunting"])
    for i, x in enumerate(range(-18, 19, 4)): flagpole(w, x, FY + 0.25, FH, FH + 2.3, M["white"], M["cloth"][i % 3], 1.2, 0.65, rs=rs)
    w.done(C)
    # ---- the concourse behind the arch: dark-warm underside of the stands
    c = MB("concourse"); um = M["umber"]; m_beam = M["irond"]
    c.face([(-6, 9.5, 0), (6, 9.5, 0), (6, 9.5, 5.6), (-6, 9.5, 5.6)], br)
    for sx in (-1, 1): c.face([(sx * 6, FY, 0), (sx * 6, 9.5, 0), (sx * 6, 9.5, 5.6), (sx * 6, FY, 5.6)], br)
    c.face([(-6, FY, 5.4), (6, FY, 5.4), (6, 9.5, 2.9), (-6, 9.5, 2.9)], um)
    sl = lambda y: 5.4 - (y - FY) * 2.5 / 6.5
    for k in range(9):    # the stepped underside of the seating + raking beams and columns
        y = 3.9 + k * 0.62; c.box(-6, y, sl(y) - 0.16, 6, y + 0.3, sl(y) + 0.1, um)
    for x in (-4.4, -2.2, 2.2, 4.4):
        c.M = Matrix.Translation((x, FY + 0.6, sl(FY + 0.6) - 0.34)) @ Matrix.Rotation(math.atan2(-2.5, 6.5), 4, "X"); c.box(-0.09, 0, -0.14, 0.09, 6.2, 0.14, m_beam); c.M = None
        c.box(x - 0.1, 6.3, 0, x + 0.1, 6.5, sl(6.4) - 0.3, m_beam); c.box(x - 0.16, 6.24, 0, x + 0.16, 6.56, 0.3, M["stone2"])
    c.box(-6, 9.3, 0, 6, 9.5, 1.1, M["wood_g"]); c.box(-6, 9.26, 1.1, 6, 9.5, 1.18, M["stone"])            # dado on the back wall
    for i, x in enumerate((-1.75, 0.2, 1.9)): c.face([(x - 0.36, 9.25, 1.5), (x + 0.36, 9.25, 1.5), (x + 0.36, 9.25, 2.5), (x - 0.36, 9.25, 2.5)], M["posters"][(i * 2 + 1) % 6], uvs=[(0, 0), (1, 0), (1, 1), (0, 1)])
    for i in range(7): c.box(2.4 + i * 0.5, 7.9, 0, 2.9 + i * 0.5 if i < 6 else 6, 9.3, 0.18 * (i + 1), M["step"])                        # a stair up to the seats, back right
    for x in (-3.4, -2.9, -3.15):                                                                              # barrels, back left
        c.cyl((x, 8.6 if x != -3.15 else 8.1, 0), (x, 8.6 if x != -3.15 else 8.1, 0.8), 0.27, M["red"] if x != -3.15 else M["blue"], 14)
    for sx in (-1, 1):   # the iron gates, folded back inside
        for k in range(9): c.cyl((sx * 1.2, FY + FT + 0.08 + k * 0.13, 0.05), (sx * 1.2, FY + FT + 0.08 + k * 0.13, 2.3), 0.014, M["iron"], 6)
        for z in (0.12, 1.2, 2.2): c.box(sx * 1.2 - 0.015, FY + FT + 0.04, z, sx * 1.2 + 0.015, FY + FT + 1.2, z + 0.04, M["iron"])
    for (x, y) in ((-1.6, 5.4), (1.9, 7.2)):
        c.cyl((x, y, sl(y) - 0.2), (x, y, 3.05), 0.008, m_beam, 5); c.cyl((x, y, 3.05), (x, y, 2.98), 0.02, M["brass"], 8, r1=0.13); c.sphere((x, y, 2.92), 0.06, M["bulb"], 10, 6)
        o = kit.light(L, f"conc{x}", "POINT", (x, y, 2.8), 100, (1.0, 0.72, 0.42), 0.12)
    c.done(C)
    # ---- turnstile (the rotor is its own object, origin on the axis, so the staging may spin it)
    t = MB("turnstile"); TY = 3.25; ir, br_ = M["iron"], M["brass"]
    t.cyl((0, TY, 0), (0, TY, 0.04), 0.3, M["irond"], 20); t.cyl((0, TY, 0.04), (0, TY, 0.16), 0.22, ir, 18, r1=0.17); t.cyl((0, TY, 0.16), (0, TY, 0.84), 0.17, ir, 18, r1=0.14)
    for z in (0.16, 0.5, 0.8): t.cyl((0, TY, z), (0, TY, z + 0.035), 0.185 - 0.03 * z, br_, 18)
    t.cyl((0, TY, 0.84), (0, TY, 0.88), 0.19, M["irond"], 18)
    for sx in (-1, 1):   # guard rails by the jambs
        for y in (FY - 0.02, FY + FT): t.cyl((sx * 0.98, y, 0), (sx * 0.98, y, 1.02), 0.028, ir, 8); t.sphere((sx * 0.98, y, 1.05), 0.045, br_, 8, 6)
        for z in (0.45, 0.95): t.cyl((sx * 0.98, FY - 0.02, z), (sx * 0.98, FY + FT, z), 0.02, ir, 8)
    t.done(C)
    r = MB("turnstileRotor"); r.cyl((0, 0, 0), (0, 0, 0.14), 0.13, ir, 16); r.sphere((0, 0, 0.14), 0.13, ir, 16, 8, sc=(1, 1, 0.55)); r.sphere((0, 0, 0.225), 0.035, br_, 8, 6)
    for k in range(4):
        a = math.pi / 4 + k * math.pi / 2; e = Vector((0.66 * math.cos(a), 0.66 * math.sin(a), 0.07)); r.cyl((0, 0, 0.07), e, 0.024, br_, 10); r.sphere(e, 0.04, br_, 8, 6)
    ro = r.done(C); ro.location = (0, TY, 0.88); ro.rotation_euler = (0, 0, 0.12)
    # ---- marquee sign above the arch: red frame, blank cream panel, bulbs
    s = MB("marquee"); SX, SZ0, SZ1, SYF = 2.0, 3.33, 4.0, FY - 0.28
    s.box(-SX, SYF, SZ0, SX, FY, SZ1, M["red"]); s.box(-SX + 0.2, SYF - 0.012, SZ0 + 0.15, SX - 0.2, SYF, SZ1 - 0.15, M["cream"])
    for (a, b) in (((-SX + 0.17, SZ0 + 0.12), (SX - 0.17, SZ0 + 0.15)), ((-SX + 0.17, SZ1 - 0.15), (SX - 0.17, SZ1 - 0.12)), ((-SX + 0.17, SZ0 + 0.15), (-SX + 0.2, SZ1 - 0.15)), ((SX - 0.2, SZ0 + 0.15), (SX - 0.17, SZ1 - 0.15))):
        s.box(a[0], SYF - 0.02, a[1], b[0], SYF, b[1], M["yel"])
    nb = 21
    for i in range(nb):
        x = -SX + 0.085 + (2 * SX - 0.17) * i / (nb - 1)
        for z in (SZ0 + 0.065, SZ1 - 0.065): s.sphere((x, SYF - 0.012, z), 0.038, M["bulb"], 10, 6)
    for k in range(1, 3):
        z = SZ0 + 0.065 + (SZ1 - SZ0 - 0.13) * k / 3
        for sx in (-1, 1): s.sphere((sx * (SX - 0.085), SYF - 0.012, z), 0.038, M["bulb"], 10, 6)
    for i in range(12):   # a red crest on top with a yellow ball
        a0, a1 = math.pi * i / 12, math.pi * (i + 1) / 12
        s.face([(0.9 * math.cos(a0), SYF + 0.06, SZ1 + 0.36 * math.sin(a0)), (0.9 * math.cos(a1), SYF + 0.06, SZ1 + 0.36 * math.sin(a1)), (0, SYF + 0.06, SZ1)], M["red"])
    s.sphere((0, SYF + 0.1, SZ1 + 0.46), 0.13, M["yel"], 14, 8)
    for sx in (-1, 1):    # iron brackets and stays
        s.box(sx * 1.6 - 0.03, SYF + 0.02, SZ0 - 0.2, sx * 1.6 + 0.03, FY, SZ0, M["irond"]); s.cyl((sx * 1.75, SYF + 0.03, SZ1), (sx * 1.75, FY, SZ1 + 0.3), 0.012, M["irond"], 6)
    s.done(C)
    # ---- wall lanterns, posters in frames, pennant strings, lamps, bench, crates, hydrant
    d = MB("street")
    for sx in (-1, 1):
        x = sx * 1.62; d.box(x - 0.02, FY - 0.2, 2.5, x + 0.02, FY, 2.54, M["irond"]); d.cyl((x, FY - 0.2, 2.3), (x, FY - 0.2, 2.52), 0.012, M["irond"], 6)
        d.cyl((x, FY - 0.2, 2.02), (x, FY - 0.2, 2.3), 0.075, M["globe"], 10, r1=0.095); d.cyl((x, FY - 0.2, 2.3), (x, FY - 0.2, 2.38), 0.12, M["irond"], 10, r1=0.02); d.cyl((x, FY - 0.2, 1.98), (x, FY - 0.2, 2.02), 0.05, M["irond"], 10, r1=0.08)
    PO = [(2.22, 0.62, 0.93, 1.5, 0), (4.72, 0.66, 0.98, 1.7, 1), (5.52, 0.66, 0.98, 1.7, 2), (-4.72, 0.66, 0.98, 1.7, 3), (-5.52, 0.66, 0.98, 1.7, 4), (6.6, 0.8, 1.15, 1.7, 5), (-6.6, 0.8, 1.15, 1.7, 0), (9.6, 0.8, 1.15, 1.7, 3), (-9.6, 0.8, 1.15, 1.7, 1)]
    for (x, pw, phh, zc, k) in PO:
        fm = [M["wood_g"], M["blue"], M["red"]][k % 3]
        d.box(x - pw / 2 - 0.05, FY - 0.035, zc - phh / 2 - 0.05, x + pw / 2 + 0.05, FY, zc + phh / 2 + 0.05, fm)
        d.face([(x - pw / 2, FY - 0.04, zc - phh / 2), (x + pw / 2, FY - 0.04, zc - phh / 2), (x + pw / 2, FY - 0.04, zc + phh / 2), (x - pw / 2, FY - 0.04, zc + phh / 2)], M["posters"][k], uvs=[(0, 0), (1, 0), (1, 1), (0, 1)])
    LX = 4.7
    for sx in (-1, 1):
        lamp(d, sx * LX, 0.2, M)
        d.cyl((sx * 5.95, FY - 0.1, 3.34), (sx * 5.95, FY, 3.34), 0.012, M["irond"], 6)
        pennants(d, (sx * 1.6, FY - 0.1, 3.2), (sx * 5.95, FY - 0.08, 3.34), 0.38, 15, M["cloth"], M["string"], rs=rs)
        pennants(d, (sx * 5.95, FY - 0.08, 3.34), (sx * 12.6, FY - 0.07, 3.34), 0.5, 22, M["cloth"], M["string"], rs=rs)
        pennants(d, (sx * 2.0, FY - 0.3, 4.0), (sx * LX, 0.2, 3.0), 0.3, 13, M["cloth"][::-1], M["string"], rs=rs)
        pennants(d, (sx * LX, 0.2, 3.0), (sx * (LX + 0.4), -4.5, 3.3), 0.45, 17, M["cloth"], M["string"], rs=rs)
        d.cyl((sx * (LX + 0.4), -4.5, 0), (sx * (LX + 0.4), -4.5, 3.4), 0.04, M["white"], 8); d.sphere((sx * (LX + 0.4), -4.5, 3.46), 0.07, M["yel"], 8, 6)
    # bench (right), crates and barrels (left), fire hydrant
    for i in range(4): d.box(4.25, 2.42 + i * 0.105, 0.42, 5.95, 2.51 + i * 0.105, 0.455, M["wood_g"])
    for i in range(3): d.box(4.25, 2.86, 0.52 + i * 0.13, 5.95, 2.89, 0.63 + i * 0.13, M["wood_g"])
    for x in (4.3, 5.1, 5.9): d.box(x - 0.025, 2.42, 0, x + 0.025, 2.47, 0.42, M["irond"]); d.box(x - 0.025, 2.84, 0, x + 0.025, 2.9, 0.92, M["irond"]); d.box(x - 0.025, 2.42, 0.38, x + 0.025, 2.9, 0.42, M["irond"])
    m_crate = [bk.pbr(f"cab_crate{i}", c_, rough=0.6, noise=0.2, nscale=10, bump=0.3, bscale=60) for i, c_ in enumerate(["#e9a72c", "#2a5fd0", "#d8452a"])]
    for (x0, y0, z0, sz, k) in [(-5.3, 2.3, 0, 0.6, 0), (-4.62, 2.36, 0, 0.5, 1), (-5.2, 2.36, 0.6, 0.46, 2)]:
        d.box(x0, y0, z0, x0 + sz, y0 + sz, z0 + sz, m_crate[k])
        for zz in (0.06, sz - 0.12): d.box(x0 - 0.012, y0 - 0.012, z0 + zz, x0 + sz + 0.012, y0 + sz, z0 + zz + 0.06, M["stone2"])
    d.cyl((-6.2, 2.55, 0), (-6.2, 2.55, 0.85), 0.3, M["red"], 16); d.cyl((-6.2, 2.55, 0.2), (-6.2, 2.55, 0.26), 0.31, M["brass"], 16); d.cyl((-6.2, 2.55, 0.6), (-6.2, 2.55, 0.66), 0.31, M["brass"], 16)
    hx, hy_ = -3.6, -4.55
    d.cyl((hx, hy_, 0), (hx, hy_, 0.06), 0.16, M["red"], 12); d.cyl((hx, hy_, 0.06), (hx, hy_, 0.55), 0.11, M["red"], 12); d.sphere((hx, hy_, 0.55), 0.115, M["red"], 12, 8); d.cyl((hx, hy_, 0.64), (hx, hy_, 0.72), 0.035, M["yel"], 6)
    d.cyl((hx - 0.17, hy_, 0.4), (hx + 0.17, hy_, 0.4), 0.05, M["red"], 10); d.cyl((hx, hy_ - 0.16, 0.36), (hx, hy_, 0.36), 0.06, M["yel"], 10)
    d.done(C)
    booth(C, M); cart(C, M)

def booth(C, M):
    """ticket booth against the facade: x -3.52..-2.12, y 2.15..3.0; window to the street with brass bars and a striped awning"""
    X0, X1, Y0, Z1 = -3.52, -2.12, 2.15, 2.5; xc = (X0 + X1) / 2
    m_body = bk.pbr("cab_booth", "#f7cf5a", rough=0.5, noise=0.12, nscale=6, bump=0.15, bscale=60, coat=0.2)
    m_in = bk.pbr("cab_boothin", "#8a4a22", rough=0.8, noise=0.2)
    b = MB("booth"); WX0, WX1, WZ0, WZ1 = xc - 0.33, xc + 0.33, 1.14, 1.82
    # front wall around the window, sides, plinth, corner posts
    b.box(X0, Y0, 0.0, X1, Y0 + 0.06, WZ0, m_body); b.box(X0, Y0, WZ1, X1, Y0 + 0.06, Z1, m_body); b.box(X0, Y0, WZ0, WX0, Y0 + 0.06, WZ1, m_body); b.box(WX1, Y0, WZ0, X1, Y0 + 0.06, WZ1, m_body)
    b.box(X0, Y0 + 0.06, 0, X0 + 0.06, FY, Z1, m_body); b.box(X1 - 0.06, Y0 + 0.06, 0, X1, FY, Z1, m_body)
    b.box(X0 - 0.03, Y0 - 0.03, 0, X1 + 0.03, FY, 0.55, M["blue"]); b.box(X0 - 0.04, Y0 - 0.04, 0.55, X1 + 0.04, FY, 0.61, M["yel"])
    for x in (X0, X1): b.box(x - 0.045, Y0 - 0.045, 0.61, x + 0.045, Y0 + 0.045, Z1, M["blue"])
    for z in (0.75, 0.93):                                              # panel mouldings under the window
        b.box(X0 + 0.16, Y0 - 0.015, z, X1 - 0.16, Y0, z + 0.03, M["blue"])
    # the inside: warm dark box, counter, a roll of red tickets, a yellow lamp
    b.box(X0 + 0.06, FY - 0.02, 0.6, X1 - 0.06, FY, Z1, m_in); b.box(X0 + 0.06, Y0 + 0.06, 1.0, X1 - 0.06, FY, WZ0, M["umber"])
    b.cyl((xc + 0.12, Y0 + 0.3, WZ0 + 0.06), (xc + 0.12, Y0 + 0.36, WZ0 + 0.06), 0.06, M["red"], 14); b.box(xc - 0.3, Y0 + 0.2, WZ0, xc - 0.1, Y0 + 0.36, WZ0 + 0.07, M["blue"])
    # window frame, sill, brass bars
    e = 0.005     # the frame laps into the opening: its inner faces must not be coplanar with the wall's
    for (a, c_) in (((WX0 - 0.05, WZ0 - 0.05), (WX1 + 0.05, WZ0 + e)), ((WX0 - 0.05, WZ1 - e), (WX1 + 0.05, WZ1 + 0.05)), ((WX0 - 0.05, WZ0 + e), (WX0 + e, WZ1 - e)), ((WX1 - e, WZ0 + e), (WX1 + 0.05, WZ1 - e))):
        b.box(a[0], Y0 - 0.025, a[1], c_[0], Y0 + 0.06, c_[1], M["blue"])
    b.box(WX0 - 0.1, Y0 - 0.16, WZ0 - 0.09, WX1 + 0.1, Y0 + 0.02, WZ0 - 0.05, M["red"])
    for i in range(5): x = WX0 + 0.11 + i * 0.11; b.cyl((x, Y0 + 0.02, WZ0 + 0.18), (x, Y0 + 0.02, WZ1), 0.009, M["brass"], 6)
    b.box(WX0, Y0 + 0.012, WZ0 + 0.17, WX1, Y0 + 0.03, WZ0 + 0.19, M["brass"])
    # roof: red hipped cap with a yellow ball
    b.box(X0 - 0.1, Y0 - 0.1, Z1, X1 + 0.1, FY, Z1 + 0.08, M["red"])
    ap = (xc, (Y0 + FY) / 2 + 0.1, Z1 + 0.5); cs = [(X0 - 0.1, Y0 - 0.1, Z1 + 0.08), (X1 + 0.1, Y0 - 0.1, Z1 + 0.08), (X1 + 0.1, FY, Z1 + 0.08), (X0 - 0.1, FY, Z1 + 0.08)]
    for i in range(3): b.face([cs[i], cs[i + 1], ap], M["red"])
    b.sphere((ap[0], ap[1], ap[2] + 0.07), 0.09, M["yel"], 12, 8)
    # striped awning over the window
    m_aw = texmat("cab_awningm", stripes_png("stripe_rw", [(0.86, 0.14, 0.12), (0.98, 0.96, 0.9)], 8), rough=0.8)
    a0, a1 = (Y0 - 0.02, 2.3), (Y0 - 0.62, 2.0); ax0, ax1 = X0 + 0.05, X1 - 0.05; U = 1.0
    b.face([(ax0, a1[0], a1[1]), (ax1, a1[0], a1[1]), (ax1, a0[0], a0[1]), (ax0, a0[0], a0[1])], m_aw, uvs=[(0, 0), (U, 0), (U, 1), (0, 1)])
    b.face([(ax0, a1[0], a1[1] - 0.14), (ax1, a1[0], a1[1] - 0.14), (ax1, a1[0], a1[1]), (ax0, a1[0], a1[1])], m_aw, uvs=[(0.0625, 0), (U + 0.0625, 0), (U + 0.0625, 1), (0.0625, 1)])
    for x in (ax0, ax1):
        b.face([(x, a1[0], a1[1]), (x, a0[0], a0[1]), (x, a0[0], a1[1])], M["red"]); b.cyl((x, a1[0], a1[1]), (x, Y0, 1.95), 0.01, M["irond"], 6)
    # a blank cream notice board on the side that faces the gate
    b.box(X1, Y0 + 0.2, 1.1, X1 + 0.03, FY - 0.15, 1.9, M["blue"]); b.box(X1 + 0.03, Y0 + 0.25, 1.15, X1 + 0.036, FY - 0.2, 1.85, M["cream"])
    b.done(C)
    o = kit.light(bk.collection("lights"), "boothlamp", "POINT", (xc, Y0 + 0.45, 2.1), 40, (1.0, 0.8, 0.5), 0.08)

def cart(C, M):
    """popcorn cart at (3.0, 1.8): red body on two big wheels (axle along y), glass case full of popcorn, blue/yellow umbrella"""
    cx, cy = 3.0, 1.8
    body = bk.box("cartbody", cx - 0.52, cy - 0.3, 0.52, cx + 0.52, cy + 0.3, 0.98, M["red"], bevel=0.025); bk.move(body, C)
    b = MB("cart")
    b.box(cx - 0.55, cy - 0.33, 0.97, cx + 0.55, cy + 0.33, 1.01, M["yel"]); b.box(cx - 0.53, cy - 0.31, 0.5, cx + 0.53, cy + 0.31, 0.53, M["yel"])
    for z in (0.66, 0.84): b.box(cx - 0.4, cy - 0.312, z, cx + 0.4, cy - 0.3, z + 0.025, M["yel"])
    # glass case
    m_gl = kit.glass_mat("cab_cartglass", "#eaf6ff", 0.10)
    G0, G1 = cx - 0.5, cx + 0.2
    for (x, y) in ((G0, cy - 0.28), (G1, cy - 0.28), (G0, cy + 0.28), (G1, cy + 0.28)): b.box(x - 0.018, y - 0.018, 1.01, x + 0.018, y + 0.018, 1.56, M["brass"])
    b.box(G0 - 0.03, cy - 0.31, 1.56, G1 + 0.03, cy + 0.31, 1.61, M["red"]); b.box(G0 - 0.05, cy - 0.33, 1.61, G1 + 0.05, cy + 0.33, 1.63, M["yel"])
    for (p, q) in (((G0, cy - 0.28), (G1, cy - 0.28)), ((G0, cy + 0.28), (G1, cy + 0.28)), ((G0, cy - 0.28), (G0, cy + 0.28)), ((G1, cy - 0.28), (G1, cy + 0.28))):
        b.face([(p[0], p[1], 1.01), (q[0], q[1], 1.01), (q[0], q[1], 1.56), (p[0], p[1], 1.56)], m_gl)
    m_pop = bk.pbr("cab_popcorn", "#ffd23c", rough=0.7, noise=0.5, nscale=45, bump=1.0, bscale=70, base2="#fff0a8", emis="#ffcc30", emis_s=0.35)
    rs = random.Random(5)
    for i in range(46):
        px = rs.uniform(G0 + 0.07, G1 - 0.07); py = rs.uniform(cy - 0.2, cy + 0.2); hgt = 0.22 * (1 - ((px - (G0 + G1) / 2) / 0.4) ** 2) * (1 - ((py - cy) / 0.3) ** 2)
        b.sphere((px, py, 1.03 + rs.uniform(0, max(0.02, hgt))), rs.uniform(0.05, 0.075), m_pop, 8, 6)
    # striped boxes on the counter, handle, leg
    m_bx = texmat("cab_popboxm", stripes_png("stripe_rw", [(0.86, 0.14, 0.12), (0.98, 0.96, 0.9)], 8), tile=0.16, rough=0.7)
    for (x, y, h_) in ((cx + 0.3, cy - 0.16, 0.2), (cx + 0.42, cy - 0.02, 0.2), (cx + 0.3, cy + 0.14, 0.17)):
        b.box(x - 0.05, y - 0.05, 1.01, x + 0.05, y + 0.05, 1.01 + h_, m_bx)
        for k in range(5): b.sphere((x + rs.uniform(-0.03, 0.03), y + rs.uniform(-0.03, 0.03), 1.02 + h_), 0.028, m_pop, 6, 4)
    for sy in (-1, 1): b.cyl((cx + 0.5, cy + sy * 0.24, 0.9), (cx + 0.86, cy + sy * 0.24, 1.02), 0.016, M["brass"], 8)
    b.cyl((cx + 0.86, cy - 0.26, 1.02), (cx + 0.86, cy + 0.26, 1.02), 0.022, M["blue"], 10)
    b.cyl((cx + 0.44, cy, 0), (cx + 0.44, cy, 0.52), 0.025, M["irond"], 8); b.cyl((cx + 0.44, cy, 0), (cx + 0.44, cy, 0.03), 0.06, M["irond"], 8)
    # wheels
    WR = 0.38; wx = cx - 0.12
    for sy in (-1, 1):
        wy = cy + sy * 0.37; N_ = 24
        for i in range(N_):
            a0, a1 = 2 * math.pi * i / N_, 2 * math.pi * (i + 1) / N_
            b.cyl((wx + WR * math.cos(a0), wy, WR + WR * math.sin(a0)), (wx + WR * math.cos(a1), wy, WR + WR * math.sin(a1)), 0.028, M["yel"], 8, cap=False)
        for i in range(8): a = 2 * math.pi * i / 8 + 0.2; b.cyl((wx, wy, WR), (wx + WR * math.cos(a), wy, WR + WR * math.sin(a)), 0.013, M["blue"], 6)
        b.cyl((wx, wy - 0.035, WR), (wx, wy + 0.035, WR), 0.06, M["brass"], 12)
    b.cyl((wx, cy - 0.37, WR), (wx, cy + 0.37, WR), 0.02, M["irond"], 8); b.box(wx - 0.04, cy - 0.28, WR, wx + 0.04, cy + 0.28, 0.53, M["irond"])
    # umbrella
    ux, uy = cx + 0.05, cy + 0.02; UR, UZ0, UZ1 = 0.88, 2.08, 2.5; ns = 12
    b.cyl((ux, uy, 1.63), (ux, uy, UZ1 + 0.06), 0.02, M["white"], 8); b.sphere((ux, uy, UZ1 + 0.09), 0.045, M["red"], 8, 6)
    for i in range(ns):
        a0, a1 = 2 * math.pi * i / ns, 2 * math.pi * (i + 1) / ns; m = M["blue"] if i % 2 else M["yel"]; m2 = M["yel"] if i % 2 else M["blue"]
        p0 = (ux + UR * math.cos(a0), uy + UR * math.sin(a0), UZ0); p1 = (ux + UR * math.cos(a1), uy + UR * math.sin(a1), UZ0)
        b.face([p0, p1, (ux, uy, UZ1)], m); b.face([(p0[0], p0[1], UZ0 - 0.11), (p1[0], p1[1], UZ0 - 0.11), p1, p0], m2)
    b.done(C)

# ================================================================= zone B: box seats seen from the field
def seat_mesh(M, end=False):
    mb = MB("seatend" if end else "seat"); wd, ir = M["wood_g"], M["irond"]
    if not end:
        for i in range(4): mb.box(-0.259, -0.2 + i * 0.1, 0.375, 0.259, -0.2 + i * 0.1 + 0.088, 0.41, wd)
        for i in range(3): mb.box(-0.259, 0.2 + i * 0.022, 0.47 + i * 0.135, 0.259, 0.225 + i * 0.022, 0.59 + i * 0.135, wd)
    for (x0, x1) in ([(0.2595, 0.2905)] if end else [(-0.2905, -0.2595)]):
        mb.box(x0, 0.19, 0, x1, 0.25, 0.6, ir); mb.box(x0, 0.215, 0.6, x1, 0.275, 0.86, ir); mb.box(x0, -0.2, 0, x1, -0.15, 0.56, ir)
        mb.box(x0 - 0.012, -0.22, 0.56, x1 + 0.012, 0.25, 0.59, wd); mb.box(x0, -0.2, 0.33, x1, 0.25, 0.37, ir)
    return mb.mesh()

def zone_b(M, crowd, cmesh, cmats):
    C = bk.collection("grada"); rs = random.Random(21); XW = 23.0
    g = bk.plane("gradagrass", 2 * XW + 14, 16.0, (0, BY - 0.4 - 8.0, 0), mat=M["grass"]); bk.move(g, C)
    s = MB("grada")
    s.box(-XW - 7, BY - 1.4, 0, XW + 7, BY - 0.4, 0.008, M["track"])                                   # warning track y 59.6..60.6
    m_kerb = bk.pbr("cab_kerbb", "#f6e2b0", rough=0.6, noise=0.1, nscale=4, bump=0.2)
    s.box(-XW, BY - 0.46, 0, XW, BY - 0.38, 0.15, m_kerb); s.box(-XW, BY - 0.465, 0.15, XW, BY - 0.375, 0.2, M["red"])
    for k in range(NROW):
        y0 = BY - 0.4 + k * ROWD + (0.02 if k == 0 else 0); s.box(-XW, y0, 0, XW, BY - 0.4 + (k + 1) * ROWD + (0.6 if k == NROW - 1 else 0), BF0 + k * ROWH, M["step"])
    # seats: three blocks of 21 with aisles between
    seat, send = seat_mesh(M), seat_mesh(M, True)
    blocks = [[0.55 * i for i in range(-10, 11)], [6.9 + 0.55 * i for i in range(21)], [-6.9 - 0.55 * i for i in range(21)]]
    for k in range(NROW):
        y = BY + k * ROWD; z = BF0 + k * ROWH
        for xs in blocks:
            for x in xs: o = bpy.data.objects.new("seat", seat); C.objects.link(o); o.location = (x, y, z)
            o = bpy.data.objects.new("seatend", send); C.objects.link(o); o.location = (max(xs), y, z)
            if k >= 1: fans(crowd, cmesh, cmats, [x for x in xs if not (k == 1 and abs(x) < 1.2)], y - 0.3, z, 0.92, 0.94, rs)
        for ax in (-6.2, 6.2):    # aisle half-steps with a yellow nosing
            if k < NROW - 1: s.box(ax - 0.42, y, 0, ax + 0.42, y + 0.4, z + 0.2, M["step"]); s.box(ax - 0.42, y - 0.01, z + 0.16, ax + 0.42, y + 0.03, z + 0.204, M["yel"])
            s.box(ax - 0.42, y - 0.41, z - 0.04, ax + 0.42, y - 0.37, z + 0.004, M["yel"])
    # back wall: brick with a stone cap, bunting, poles with flags and pennant strings
    ZT = BF0 + (NROW - 1) * ROWH; WT = 4.75
    s.face([(-XW - 1, BWALL, ZT - 0.5), (XW + 1, BWALL, ZT - 0.5), (XW + 1, BWALL, WT), (-XW - 1, BWALL, WT)], M["brick"])
    s.box(-XW - 1, BWALL - 0.06, WT, XW + 1, BWALL + 0.4, WT + 0.12, M["stone"]); s.box(-XW - 1, BWALL - 0.035, ZT, XW + 1, BWALL, ZT + 0.3, M["stone2"])
    px = [-24.2 + 4.4 * i for i in range(12)]
    for i, x in enumerate(px):
        flagpole(s, x, BWALL - 0.1, ZT, 6.5, M["white"], M["cloth"][i % 3], 0.9, 0.5, r=0.03, m_ball=M["yel"], rs=rs)
        if i: pennants(s, (px[i - 1], BWALL - 0.12, 5.3), (x, BWALL - 0.12, 5.3), 0.2, 12, M["cloth"], M["string"], w=0.24, h=0.27, rs=rs)
        for dx in (1.1, 3.3): bunting(s, x + dx, BWALL - 0.045, 4.68, 0.52, M["bunting"])
    s.done(C)

# ================================================================= zone C: the field from behind home plate
def zone_c(M, crowd, cmesh, cmats):
    C = bk.collection("campo"); F = bk.collection("campofar"); rs = random.Random(33)
    m_field = ground_mat("cab_fieldm", fieldmask_png())
    g = bk.plane("field", GX1 - GX0, GY1 - GY0, ((GX0 + GX1) / 2, (GY0 + GY1) / 2, 0), mat=m_field); bk.move(g, C)
    m_chalk = bk.pbr("cab_chalk", "#fbfaf2", rough=0.9, noise=0.06, nscale=60, bump=0.4, bscale=300)
    f = MB("diamond"); Z = 0.004
    zl = [0.004]
    def line(p0, p1, w=0.09):     # every line a hair higher than the one before: where they cross they must not be coplanar
        zl[0] += 0.0006; p0, p1 = Vector((p0[0], p0[1], zl[0])), Vector((p1[0], p1[1], zl[0])); s_ = (p1 - p0).cross(Vector((0, 0, 1))).normalized() * w / 2
        f.face([p0 - s_, p0 + s_, p1 + s_, p1 - s_], m_chalk)
    for sx in (-1, 1):
        line((sx * 0.2, HY + 0.2), (sx * (WY - HY - 0.02), WY - 0.02))                                              # foul lines to the wall
        bx0, bx1 = sx * 0.37, sx * 1.59                                                                           # batter's boxes
        for (a, b) in (((bx0, HY - 0.9), (bx1, HY - 0.9)), ((bx0, HY + 0.9), (bx1, HY + 0.9)), ((bx0, HY - 0.945), (bx0, HY + 0.945)), ((bx1, HY - 0.945), (bx1, HY + 0.945))): line(a, b, 0.08)
        line((sx * 0.65, HY - 0.9), (sx * 0.65, HY - 3.3), 0.08)                                                   # catcher's box
        f.cyl((sx * (WY - HY - 0.4), WY - 0.3, 0), (sx * (WY - HY - 0.4), WY - 0.3, 11), 0.07, M["yel"], 10)       # foul poles
    line((-0.69, HY - 3.3), (0.69, HY - 3.3), 0.08)
    f.face([(0, HY - 0.216, 0.02), (0.216, HY, 0.02), (0.216, HY + 0.216, 0.02), (-0.216, HY + 0.216, 0.02), (-0.216, HY, 0.02)], M["white"])   # home plate
    f.face([(0, HY - 0.24, 0.016), (0.24, HY - 0.01, 0.016), (0.24, HY + 0.24, 0.016), (-0.24, HY + 0.24, 0.016), (-0.24, HY - 0.01, 0.016)], bk.pbr("cab_plateedge", "#2a1a2e", rough=0.6))
    # mound: a low dome of clay with the rubber
    my = HY + 18.0; R = 2.74; nr, ns = 10, 40; prof = lambda r: 0.26 * math.cos(math.pi / 2 * r / R) ** 2
    for j in range(nr):
        r0, r1 = R * j / nr, R * (j + 1) / nr
        for i in range(ns):
            a0, a1 = 2 * math.pi * i / ns, 2 * math.pi * (i + 1) / ns
            P_ = lambda r, a: (r * math.cos(a), my + r * math.sin(a), 0.002 + prof(r))
            pts = [P_(r0, a0), P_(r1, a0), P_(r1, a1), P_(r0, a1)] if j else [P_(0, 0), P_(r1, a0), P_(r1, a1)]
            f.face(pts, M["dirt"], uvs=[(p[0], p[1]) for p in pts], smooth=True)
    f.box(-0.305, HY + 18.44 - 0.075, 0.24, 0.305, HY + 18.44 + 0.075, 0.275, M["white"])
    f.done(C)
    for (x, y) in ((BASE, HY + BASE), (0, HY + 2 * BASE), (-BASE, HY + BASE)):
        b = bk.box("base", -0.19, -0.19, 0.0, 0.19, 0.19, 0.085, M["white"], bevel=0.03); b.location = (x, y, 0); b.rotation_euler = (0, 0, math.pi / 4); bk.move(b, C)
    # ---- outfield wall: brick with a stone cap, covered in ivy
    XW = 54.0; w = MB("wall")
    w.face([(-XW, WY, 0), (XW, WY, 0), (XW, WY, 3.5), (-XW, WY, 3.5)], M["brick"]); w.box(-XW, WY - 0.07, 3.5, XW, WY + 0.45, 3.62, M["stone"])
    for sx in (-1, 1): w.face([(sx * XW, WY, 0), (sx * XW, GY0, 0), (sx * XW, GY0, 3.5), (sx * XW, WY, 3.5)], M["brick"])
    w.done(C)
    pc, ph = ivy_png(); m_ivy = texmat("cab_ivym", pc, ph, tile=3.0, rough=0.55, bstr=1.0, bdist=0.05, alpha=True, vary=0.2, vscale=0.8, spec=0.35)
    m_fr = texmat("cab_ivyfringem", ivyfringe_png(), rough=0.55, alpha=True, spec=0.35)
    iv = MB("ivy"); dx = 0.25; nx = int(2 * XW / dx); nz = 14
    bump = bk.fbm(nz, nx + 1, 5, seed=17, base=4); bump2 = bk.fbm(nz, nx + 1, 3, seed=18, base=40); edge = bk.fbm(4, nx + 1, 4, seed=19, base=30)[1]
    ztop = lambda x: 2.62 + 0.42 * max(-1.0, min(1.0, (edge[max(0, min(nx, int(round((x + XW) / dx))))] - 0.5) * 5))     # the ivy ends in a wavy line: brick shows above it
    yv = lambda i, j: WY - 0.035 - (0.02 + 0.30 * bump[j, i] * (0.4 + bump2[j, i])) * (0.35 + 0.65 * math.sin(math.pi * j / (nz - 1)))
    vs = [[iv.bm.verts.new((-XW + i * dx, yv(i, j), 0.14 + (ztop(-XW + i * dx) - 0.14) * j / (nz - 1))) for i in range(nx + 1)] for j in range(nz)]; mi = iv._mi(m_ivy)
    for j in range(nz - 1):
        for i in range(nx):
            fc = iv.bm.faces.new([vs[j][i], vs[j][i + 1], vs[j + 1][i + 1], vs[j + 1][i]]); fc.material_index = mi; fc.smooth = True
            for l in fc.loops: l[iv.uv].uv = (l.vert.co.x, l.vert.co.z)
    seg = 1.0
    for k in range(int(2 * XW / seg)):     # ragged fringes: creeping up the brick and trailing to the ground
        x0 = -XW + k * seg; x1 = x0 + seg; u0, u1 = x0 / 3.0, x1 / 3.0; z0, z1 = ztop(x0) - 0.2, ztop(x1) - 0.2
        iv.face([(x0, WY - 0.1, z0), (x1, WY - 0.1, z1), (x1, WY - 0.04, z1 + 0.66), (x0, WY - 0.04, z0 + 0.66)], m_fr, uvs=[(u0, 0), (u1, 0), (u1, 1), (u0, 1)])
        iv.face([(x0, WY - 0.05, 0.0), (x1, WY - 0.05, 0.0), (x1, WY - 0.08, 0.5), (x0, WY - 0.08, 0.5)], m_fr, uvs=[(u0 + 0.4, 1), (u1 + 0.4, 1), (u1 + 0.4, 0), (u0 + 0.4, 0)])
    iv.done(C)
    # ---- bleachers behind the wall: board front, steps full of fans, back fence, flags
    b = MB("bleachers"); XB = 52.0; m_bd = M["wood_g"]; m_bdd = bk.pbr("cab_boarddark", "#0f6a34", rough=0.5, noise=0.2, nscale=3, bump=0.2, bscale=30)
    b.box(-XB, CS0 - 0.05, 3.62, XB, CS0, 4.3, m_bd); b.box(-XB, CS0 - 0.07, 4.3, XB, CS0 + 0.02, 4.36, M["cream"])
    for i, x in enumerate(np.arange(-XB + 1.5, XB, 3.0)): bunting(b, x, CS0 - 0.075, 4.3, 0.56, M["bunting"])
    for k in range(CN):
        y0 = CS0 + k * CD; z = CZ0 + k * CH; b.box(-XB, y0, z - CH - 0.3, XB, y0 + CD, z, M["step"])
        xs = [x for x in np.arange(-34.0, 34.01, 0.6) if not (k >= CN - 1 and abs(x) < 9.3)]
        fans(crowd, cmesh, cmats, xs, y0 + 0.3, z, 1.0, 0.95, rs)
    YB = CS0 + CN * CD; ZTOP = CZ0 + (CN - 1) * CH; ZB = ZTOP + 2.1
    for i in range(int(2 * XB / 0.5)):     # back fence of vertical boards in two greens
        x0 = -XB + i * 0.5; b.box(x0, YB, ZTOP - 1.0, x0 + 0.48, YB + 0.06, ZB + (0.06 if i % 2 else 0), m_bd if i % 2 else m_bdd)
    b.box(-XB, YB - 0.03, ZB - 0.25, XB, YB, ZB - 0.13, M["cream"])
    for i, x in enumerate(np.arange(-49.0, 49.1, 7.0)):
        if abs(x) < 9.5: continue
        flagpole(b, x, YB - 0.1, ZTOP, ZB + 3.6, M["white"], M["cloth"][i % 3], 2.0, 1.1, r=0.06, m_ball=M["yel"], rs=rs)
    for i in range(1, 8):
        for sx in (-1, 1): pennants(b, (sx * (9.0 + (i - 1) * 7.0 - (0 if i > 1 else 0.6)), YB - 0.06, ZB + 0.9), (sx * (9.0 + i * 7.0), YB - 0.06, ZB + 0.9), 0.5, 14, M["cloth"], M["string"], w=0.4, h=0.55, rs=rs)
    # ---- the manual scoreboard in centre field: dark green, rows of blank white/yellow squares, a clock without numbers
    SX, SZ0, SZ1, SYF = 8.2, ZTOP + 1.05, ZTOP + 8.4, YB - 0.55
    m_sb = bk.pbr("cab_scoreboard", "#0d5a30", rough=0.55, noise=0.2, nscale=1.2, bump=0.15, bscale=25, base2="#0a4a28")
    m_sbt = bk.pbr("cab_scoretrim", "#1f9a4c", rough=0.5, noise=0.12); m_hole = bk.pbr("cab_scorehole", "#06301c", rough=0.7, noise=0.1)
    m_sq = [bk.pbr("cab_slotwhite", "#fbf8ea", rough=0.6, noise=0.06), bk.pbr("cab_slotyel", "#f9cf2a", rough=0.6, noise=0.06)]
    b.box(-SX, SYF, SZ0, SX, YB, SZ1, m_sb)
    for x in (-7.2, -2.4, 2.4, 7.2): b.box(x - 0.2, SYF + 0.05, ZTOP, x + 0.2, YB, SZ0, m_sbt)
    b.box(-SX, SYF + 0.02, ZTOP + 0.2, SX, YB, SZ0, m_hole)
    for (z0, z1) in ((SZ0, SZ0 + 0.22), (SZ1 - 0.22, SZ1)): b.box(-SX - 0.1, SYF - 0.06, z0, SX + 0.1, YB, z1, m_sbt)
    for sx in (-1, 1): b.box(sx * SX - 0.11, SYF - 0.06, SZ0, sx * SX + 0.11, YB, SZ1, m_sbt)
    b.box(-SX - 0.3, SYF - 0.2, SZ1, SX + 0.3, YB + 0.1, SZ1 + 0.22, M["cream"])
    rz = [SZ0 + 1.75, SZ0 + 3.05, SZ0 + 4.35]
    for ri, zc in enumerate(rz):
        b.box(-7.7, SYF - 0.03, zc - 0.42, -5.0, SYF, zc + 0.42, M["cream"])                                # blank name board
        b.box(-SX + 0.2, SYF - 0.015, zc - 0.66, SX - 0.2, SYF, zc - 0.62, m_sbt)
        for i in range(12):
            x0 = -4.55 + i * 0.98 + (0.42 if i >= 9 else 0)
            if rs.random() < 0.2: b.box(x0, SYF - 0.02, zc - 0.4, x0 + 0.8, SYF, zc + 0.4, m_hole); continue
            b.box(x0 - 0.03, SYF - 0.02, zc - 0.43, x0 + 0.83, SYF, zc + 0.43, m_hole); b.box(x0, SYF - 0.05, zc - 0.4, x0 + 0.8, SYF, zc + 0.4, m_sq[1] if (i >= 9 or rs.random() < 0.3) else m_sq[0])
    zc = SZ0 + 0.68                                                                                           # a row of coloured lamps
    for gi, (x0, n_, m_) in enumerate(((-6.8, 3, M["yel"]), (-1.6, 2, M["red"]), (3.4, 2, M["blue"]))):
        b.box(x0 - 0.5, SYF - 0.02, zc - 0.34, x0 + n_ * 0.9 - 0.1, SYF, zc + 0.34, m_hole)
        for i in range(n_): b.cyl((x0 + 0.1 + i * 0.9, SYF - 0.06, zc), (x0 + 0.1 + i * 0.9, SYF, zc), 0.26, m_ if i < n_ - 1 else M["cream"], 20)
    zt = SZ0 + 6.05                                                                                           # top band: blank boards and the clock
    for sx in (-1, 1): b.box(sx * 1.7, SYF - 0.03, zt - 0.62, sx * 7.6, SYF, zt + 0.62, M["cream"]); b.box(sx * 1.9, SYF - 0.045, zt - 0.42, sx * 7.4, SYF, zt + 0.42, m_sq[1] if sx < 0 else M["red"])
    b.cyl((0, SYF - 0.05, zt), (0, SYF, zt), 0.95, m_sbt, 32); b.cyl((0, SYF - 0.08, zt), (0, SYF, zt), 0.82, M["cream"], 32)
    for i in range(12):
        a = i * math.pi / 6; b.M = Matrix.Translation((0, SYF - 0.085, zt)) @ Matrix.Rotation(a, 4, "Y"); b.box(-0.03, -0.01, 0.6, 0.03, 0.01, 0.76, m_hole); b.M = None
    for (a, ln, wd_) in ((-0.9, 0.62, 0.035), (1.9, 0.42, 0.05)):
        b.M = Matrix.Translation((0, SYF - 0.1, zt)) @ Matrix.Rotation(a, 4, "Y"); b.box(-wd_, -0.01, -0.08, wd_, 0.01, ln, m_hole); b.M = None
    b.cyl((0, SYF - 0.12, zt), (0, SYF, zt), 0.07, M["red"], 12)
    for i, x in enumerate((-6.6, 0.0, 6.6)): flagpole(b, x, YB - 0.3, SZ1 + 0.2, SZ1 + 4.2, M["white"], M["cloth"][(i + 1) % 3], 2.5, 1.35, tri=(i != 1), r=0.07, m_ball=M["yel"], rs=rs)
    b.done(F)

# ================================================================= light and sky
def daylight(sc):
    L = bk.collection("lights")
    ld = bpy.data.lights.new("sun", "SUN"); ld.energy = 4.0; ld.color = (1.0, 0.95, 0.86); ld.angle = math.radians(2.2)
    ob = bpy.data.objects.new("sun", ld); L.objects.link(ob); ob.rotation_mode = "QUATERNION"; ob.rotation_quaternion = (-SUN).to_track_quat("-Z", "Y")
    w = bpy.data.worlds.new("day"); sc.world = w
    try: w.use_nodes = True
    except Exception: pass
    nt = w.node_tree; nt.nodes.clear(); N = nt.nodes.new; out = N("ShaderNodeOutputWorld")
    tc = N("ShaderNodeTexCoord"); sp = N("ShaderNodeSeparateXYZ"); nt.links.new(tc.outputs["Generated"], sp.inputs[0])
    az = N("ShaderNodeMath"); az.operation = "ARCTAN2"; nt.links.new(sp.outputs[0], az.inputs[0]); nt.links.new(sp.outputs[1], az.inputs[1])
    cb = N("ShaderNodeCombineXYZ"); nt.links.new(sp.outputs[0], cb.inputs[0]); nt.links.new(sp.outputs[1], cb.inputs[1]); ln = N("ShaderNodeVectorMath"); ln.operation = "LENGTH"; nt.links.new(cb.outputs[0], ln.inputs[0])
    el = N("ShaderNodeMath"); el.operation = "ARCTAN2"; nt.links.new(sp.outputs[2], el.inputs[0]); nt.links.new(ln.outputs["Value"], el.inputs[1])
    u = N("ShaderNodeMath"); u.operation = "MULTIPLY_ADD"; u.inputs[1].default_value = 1 / math.radians(120); u.inputs[2].default_value = 0.5; nt.links.new(az.outputs[0], u.inputs[0])
    v = N("ShaderNodeMath"); v.operation = "MULTIPLY"; v.inputs[1].default_value = 1 / math.radians(60); nt.links.new(el.outputs[0], v.inputs[0])
    uvc = N("ShaderNodeCombineXYZ"); nt.links.new(u.outputs[0], uvc.inputs[0]); nt.links.new(v.outputs[0], uvc.inputs[1])
    tx = N("ShaderNodeTexImage"); tx.image = bpy.data.images.load(sky_png(), check_existing=True); tx.extension = "EXTEND"; tx.interpolation = "Cubic"; nt.links.new(uvc.outputs[0], tx.inputs["Vector"])
    bgc = N("ShaderNodeBackground"); nt.links.new(tx.outputs["Color"], bgc.inputs["Color"]); bgc.inputs["Strength"].default_value = 1.0
    bgl = N("ShaderNodeBackground"); bgl.inputs["Color"].default_value = (0.60, 0.78, 1.0, 1); bgl.inputs["Strength"].default_value = 1.0
    lp = N("ShaderNodeLightPath"); mx = N("ShaderNodeMixShader"); nt.links.new(lp.outputs["Is Camera Ray"], mx.inputs[0]); nt.links.new(bgl.outputs[0], mx.inputs[1]); nt.links.new(bgc.outputs[0], mx.inputs[2])
    nt.links.new(mx.outputs[0], out.inputs["Surface"])
    return L

def build(sc):
    L = daylight(sc); M = mats()
    files = crowd_cards(); cmesh = bk.card_mesh("crowdcard"); cmats = [bk.card_mat(fp, emit_k=0.35, lit_k=0.7) for fp in files]; cmesh.materials.append(cmats[0])
    crowd = bk.collection("crowd")
    zone_a(M, L); zone_b(M, crowd, cmesh, cmats); zone_c(M, crowd, cmesh, cmats)
    # the bleachers, the scoreboard and their fans stand right behind zone A: they must not shade it nor block its sky light
    for o in list(bpy.data.collections["campofar"].objects) + [o for o in crowd.objects if o.location.y < 0]:
        o.visible_shadow = False; o.visible_diffuse = False; o.visible_glossy = False
    for mm in bpy.data.materials:
        if "glow" in mm.name:
            try: mm.cycles.emission_sampling = "NONE"
            except Exception: pass

if __name__ == "__main__":
    sc = bk.reset(); build(sc); bk.setup_render(sc)
    os.makedirs("/home/user/cabra/sets", exist_ok=True)
    bpy.ops.wm.save_as_mainfile(filepath="/home/user/cabra/sets/estadio.blend")
    print("objects", len(bpy.data.objects), "fans", len([o for o in bpy.data.objects if o.name.startswith("fan")]), "SAVED")
