# Procedural textures (numpy -> PNG in tex/circuito, all <= 2048 px) for the F1 circuit set (circuito.py):
# asphalt grain, gravel trap, sponsor-free advertising atlas (abstract graphics), DRS boards, car numbers,
# timing pylon, abstract fan flags, town facades (copied from /home/user/regata/bahia_tex.py).
import math, os
import numpy as np
import bk

FONT = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"
def T(n): return f"{bk.TEX}/{n}.png"
def have(*ns): return all(os.path.exists(T(n)) for n in ns)
def sstep(a, b, x): t = np.clip((x - a) / (b - a), 0, 1); return t * t * (3 - 2 * t)
def save(arr, name): return bk.save_png(np.clip(arr, 0, 1), name)
def grey3(a): return np.repeat(np.clip(a, 0, 1)[..., None], 3, -1)
def srgb(h): h = h.lstrip("#"); return np.array([int(h[i:i + 2], 16) / 255 for i in (0, 2, 4)])

def tnoise(N, beta=1.6, seed=0, lo=1.0, M=None):
    """seamless fractal noise 0..1 (mean 0.5), spectrum 1/f^beta (N wide x M high)"""
    M = M or N
    w = np.random.default_rng(seed).standard_normal((M, N)); f = np.hypot(np.fft.fftfreq(N)[None, :] * N, np.fft.fftfreq(M)[:, None] * M); f[0, 0] = 1
    a = np.fft.ifft2(np.fft.fft2(w) / f ** beta * (f >= lo)).real; a = (a - a.mean()) / (a.std() + 1e-9); return np.clip(0.5 + a / 6, 0, 1)

def voronoi(N, nx, ny, seed, jit=0.85, ret_id=False):
    rs = np.random.RandomState(seed); off = rs.rand(ny, nx, 2) * jit + (1 - jit) / 2
    y, x = np.mgrid[0:N, 0:N].astype(np.float32); x = x / N * nx; y = y / N * ny
    ix = np.floor(x).astype(int); iy = np.floor(y).astype(int)
    F1 = np.full((N, N), 9.0, np.float32); F2 = np.full((N, N), 9.0, np.float32); ID = np.zeros((N, N), np.int64)
    for dy in (-1, 0, 1):
        for dx in (-1, 0, 1):
            cy = iy + dy; cx = ix + dx; o = off[cy % ny, cx % nx]
            d = np.hypot(x - (cx + o[..., 0]), y - (cy + o[..., 1]))
            lt = d < F1; F2 = np.where(lt, F1, np.minimum(F2, d)); F1 = np.where(lt, d, F1); ID = np.where(lt, (cy % ny) * nx + (cx % nx), ID)
    return (F1, F2, ID) if ret_id else (F1, F2)

# ---------------------------------------------------------------- asphalt: grey-level aggregate (tile 2.5 m), single channel
def asphalt_png():
    if have("ci_asphalt"): return T("ci_asphalt")
    N = 1024
    F1, F2, ID = voronoi(N, 150, 150, 31, 0.95, True)                     # ~1.7 cm stones
    rs = np.random.RandomState(32); tone = rs.rand(150 * 150)[ID]
    stone = np.clip(1 - F1 / 0.62, 0, 1) ** 0.6
    G1, G2, ID2 = voronoi(N, 420, 420, 33, 0.95, True); tone2 = np.random.RandomState(34).rand(420 * 420)[ID2]
    fine = tnoise(N, 0.5, 35, lo=60); big = tnoise(N, 1.6, 36)
    v = 0.34 + 0.16 * (tone - 0.5) * stone + 0.10 * (tone2 - 0.5) + 0.06 * (fine - 0.5) + 0.05 * (big - 0.5)
    v = v - 0.10 * (1 - stone) * (F2 - F1 < 0.12)                         # binder gaps between stones
    spark = (tone2 > 0.985) * 0.25                                         # odd light quartz grains
    return save(np.clip(v + spark, 0, 1), "ci_asphalt")

# ---------------------------------------------------------------- gravel trap: rounded pebbles (tile 1.6 m)
def gravel_png():
    if have("ci_gravel"): return T("ci_gravel")
    N = 1024
    F1, F2, ID = voronoi(N, 64, 64, 41, 0.9, True)
    pal = np.array([srgb(c) for c in ("#d9c7a3", "#c9b18a", "#e6dcc8", "#b59a74", "#a8a29a", "#d2b48c", "#efe6d2", "#8f857a", "#c8a77c")])
    rs = np.random.RandomState(42); cid = rs.randint(len(pal), size=64 * 64); bri = 0.85 + 0.3 * rs.rand(64 * 64)
    col = pal[cid[ID]] * bri[ID][..., None]
    e = F2 - F1; dome = np.clip(e / 0.35, 0, 1) ** 0.5
    fine = tnoise(N, 0.6, 43, lo=40)
    col = col * (0.55 + 0.45 * dome)[..., None] * (0.92 + 0.16 * fine)[..., None]
    gap = e < 0.06; col[gap] = col[gap] * 0.35
    # second layer of small grit in the gaps
    G1, G2 = voronoi(N, 180, 180, 44, 0.95); grit = np.clip(1 - G1 / 0.5, 0, 1)
    col = np.where((e < 0.12)[..., None], col * 0.6 + 0.25 * grit[..., None] * srgb("#cbb89a"), col)
    return save(col, "ci_gravel")

# ---------------------------------------------------------------- abstract advertising atlas: 8 boards of 8:1 (2048 x 256 each)
def _font(px):
    from PIL import ImageFont
    return ImageFont.truetype(FONT, int(px))

def ads_png():
    if have("ci_ads"): return T("ci_ads")
    from PIL import Image, ImageDraw
    W, H = 2048, 256; im = Image.new("RGB", (W, H * 8), (0, 0, 0)); d = ImageDraw.Draw(im)
    def row(k): return k * H
    # 0: diagonal stripes magenta / yellow / cyan
    y0 = row(0); cols = [(255, 30, 140), (255, 210, 0), (0, 200, 230)]
    for i in range(-10, 60):
        x = i * 64; d.polygon([(x, y0 + H), (x + 64, y0 + H), (x + 64 + H, y0), (x + H, y0)], fill=cols[i % 3])
    # 1: chevrons lime on deep blue
    y0 = row(1); d.rectangle((0, y0, W, y0 + H), fill=(20, 40, 160))
    for i in range(0, W, 128):
        d.polygon([(i, y0 + 30), (i + 60, y0 + 30), (i + 120, y0 + 128), (i + 60, y0 + 226), (i, y0 + 226), (i + 60, y0 + 128)], fill=(150, 255, 40))
    # 2: big dots (orange / white) on red
    y0 = row(2); d.rectangle((0, y0, W, y0 + H), fill=(230, 30, 40))
    for i in range(0, W, 160):
        c = (255, 160, 0) if (i // 160) % 2 == 0 else (255, 255, 255); r = 70 if (i // 160) % 2 == 0 else 45
        d.ellipse((i + 80 - r, y0 + 128 - r, i + 80 + r, y0 + 128 + r), fill=c)
    # 3: wave bands teal / purple / pink
    y0 = row(3); xs = np.arange(W)
    for band, c in enumerate([(0, 170, 160), (130, 40, 200), (255, 90, 170), (255, 230, 60)]):
        top = y0 + band * 64 + 24 * np.sin(xs / 90.0 + band)
        for x in range(0, W, 4): d.rectangle((x, int(top[x]), x + 4, y0 + H), fill=c)
    # 4: invented word VAMOS on yellow with black/blue blocks
    y0 = row(4); d.rectangle((0, y0, W, y0 + H), fill=(255, 215, 0))
    for i in range(0, W, 1024):
        d.rectangle((i, y0, i + 90, y0 + H), fill=(15, 15, 20)); d.rectangle((i + 90, y0, i + 120, y0 + H), fill=(0, 120, 255))
        f = _font(170); d.text((i + 160, y0 + 22), "VAMOS", font=f, fill=(15, 15, 20))
        for k in range(4): d.polygon([(i + 820 + k * 50, y0 + 40), (i + 850 + k * 50, y0 + 40), (i + 890 + k * 50, y0 + 128), (i + 850 + k * 50, y0 + 216), (i + 820 + k * 50, y0 + 216), (i + 860 + k * 50, y0 + 128)], fill=(255, 40, 120))
    # 5: checker blocks green / white with orange triangles
    y0 = row(5)
    for i in range(0, W, 128):
        for j in range(2):
            c = (0, 180, 80) if (i // 128 + j) % 2 == 0 else (245, 245, 240); d.rectangle((i, y0 + j * 128, i + 128, y0 + j * 128 + 128), fill=c)
        if (i // 128) % 3 == 0: d.polygon([(i + 20, y0 + 230), (i + 108, y0 + 230), (i + 64, y0 + 30)], fill=(255, 110, 0))
    # 6: invented word RAPIDO, white on electric blue with speed lines
    y0 = row(6); d.rectangle((0, y0, W, y0 + H), fill=(0, 90, 255))
    for k in range(9): d.rectangle((0, y0 + 20 + k * 26, W, y0 + 26 + k * 26), fill=(40, 140, 255))
    for i in range(0, W, 1024):
        f = _font(150); d.text((i + 90, y0 + 40), "RAPIDO", font=f, fill=(255, 255, 255)); d.rectangle((i + 900, y0, i + 960, y0 + H), fill=(255, 40, 120)); d.rectangle((i + 20, y0, i + 50, y0 + H), fill=(255, 220, 0))
    # 7: rainbow stripes (vertical) with circles
    y0 = row(7); rb = [(255, 40, 40), (255, 140, 0), (255, 220, 0), (60, 200, 60), (0, 160, 255), (120, 60, 220), (255, 60, 170)]
    for i in range(0, W, 64): d.rectangle((i, y0, i + 64, y0 + H), fill=rb[(i // 64) % 7])
    for i in range(0, W, 448): d.ellipse((i + 100, y0 + 38, i + 280, y0 + 218), fill=(255, 255, 255)); d.ellipse((i + 140, y0 + 78, i + 240, y0 + 178), fill=(20, 20, 30))
    return save(np.asarray(im, np.float32) / 255, "ci_ads")

# ---------------------------------------------------------------- DRS boards
def drs_board_png():
    if have("ci_drs_det"): return T("ci_drs_det")
    from PIL import Image, ImageDraw
    W, H = 1024, 512; im = Image.new("RGB", (W, H), (150, 230, 0)); d = ImageDraw.Draw(im)
    d.rectangle((26, 26, W - 26, H - 26), fill=(10, 30, 130))
    f = _font(300); bb = d.textbbox((0, 0), "DRS", font=f); d.text(((W - bb[2] + bb[0]) / 2 - bb[0], 40 - bb[1] + 10), "DRS", font=f, fill=(255, 255, 255))
    f2 = _font(110); bb = d.textbbox((0, 0), "DETECCIÓN", font=f2); d.text(((W - bb[2] + bb[0]) / 2 - bb[0], 360 - bb[1]), "DETECCIÓN", font=f2, fill=(255, 225, 0))
    return save(np.asarray(im, np.float32) / 255, "ci_drs_det")

def drs_zone_png():
    if have("ci_drs_zone"): return T("ci_drs_zone")
    from PIL import Image, ImageDraw
    W, H = 512, 512; im = Image.new("RGB", (W, H), (255, 255, 255)); d = ImageDraw.Draw(im)
    d.rectangle((18, 18, W - 18, H - 18), fill=(0, 150, 70))
    f = _font(200); bb = d.textbbox((0, 0), "DRS", font=f); d.text(((W - bb[2] + bb[0]) / 2 - bb[0], 90 - bb[1]), "DRS", font=f, fill=(255, 255, 255))
    f2 = _font(80); bb = d.textbbox((0, 0), "ZONA", font=f2); d.text(((W - bb[2] + bb[0]) / 2 - bb[0], 340 - bb[1]), "ZONA", font=f2, fill=(255, 235, 0))
    return save(np.asarray(im, np.float32) / 255, "ci_drs_zone")

# ---------------------------------------------------------------- car numbers (RGBA, colour baked: fill + outline)
def number_png(txt, fill, outline):
    n = f"ci_num{txt}"
    if have(n): return T(n)
    from PIL import Image, ImageDraw, ImageFilter
    W, H = 384, 384; f = _font(330)
    m = Image.new("L", (W, H), 0); d = ImageDraw.Draw(m); bb = d.textbbox((0, 0), txt, font=f)
    d.text(((W - (bb[2] - bb[0])) / 2 - bb[0], (H - (bb[3] - bb[1])) / 2 - bb[1]), txt, font=f, fill=255)
    core = np.asarray(m, np.float32) / 255; ol = np.asarray(m.filter(ImageFilter.MaxFilter(17)), np.float32) / 255
    col = np.where((core > 0.5)[..., None], srgb(fill), srgb(outline))
    return save(np.dstack([col, ol]), n)

# ---------------------------------------------------------------- timing pylon (512 x 2048): header + 12 positions
def pylon_png():
    if have("ci_pylon"): return T("ci_pylon")
    from PIL import Image, ImageDraw
    W, H = 512, 2048; im = Image.new("RGB", (W, H), (12, 12, 18)); d = ImageDraw.Draw(im)
    d.rectangle((0, 0, W, 200), fill=(230, 20, 60)); f = _font(120); bb = d.textbbox((0, 0), "VUELTA", font=_font(90))
    d.text(((W - bb[2] + bb[0]) / 2 - bb[0], 50), "VUELTA", font=_font(90), fill=(255, 255, 255))
    nums = ["8", "5", "12", "31", "77", "4", "23", "16", "44", "9", "2", "61"]
    bars = [(255, 215, 0), (150, 40, 220), (0, 170, 255), (255, 120, 0), (0, 200, 110), (255, 60, 150), (240, 240, 240), (200, 30, 30), (0, 120, 120), (120, 200, 0), (90, 90, 255), (255, 170, 200)]
    for i in range(12):
        y = 220 + i * 150; d.rectangle((10, y, W - 10, y + 136), fill=(28, 28, 40))
        d.text((24, y + 12), str(i + 1), font=f, fill=(255, 225, 40) if i < 3 else (255, 255, 255))
        d.rectangle((190, y + 14, 214, y + 122), fill=bars[i])
        d.text((240, y + 12), nums[i], font=f, fill=(255, 255, 255))
    return save(np.asarray(im, np.float32) / 255, "ci_pylon")

# ---------------------------------------------------------------- abstract fan flags: 4 x 4 grid of 256 x 128 (2:1)
def flags_png():
    if have("ci_flags"): return T("ci_flags")
    from PIL import Image, ImageDraw
    W, H = 1024, 512; im = Image.new("RGB", (W, H), (255, 255, 255)); d = ImageDraw.Draw(im)
    P = [(255, 215, 0), (130, 40, 210), (0, 160, 255), (255, 40, 120), (150, 230, 0), (255, 120, 0), (0, 190, 150), (230, 20, 30), (20, 30, 140), (255, 255, 255), (15, 15, 15)]
    rs = np.random.RandomState(51)
    for k in range(16):
        x0, y0 = (k % 4) * 256, (k // 4) * 128; a, b, c = [P[i] for i in rs.choice(len(P), 3, replace=False)]
        d.rectangle((x0, y0, x0 + 256, y0 + 128), fill=a); t = k % 6
        if t == 0: d.rectangle((x0, y0 + 43, x0 + 256, y0 + 85), fill=b)
        elif t == 1: d.polygon([(x0, y0), (x0 + 120, y0 + 64), (x0, y0 + 128)], fill=b); d.rectangle((x0 + 150, y0, x0 + 256, y0 + 128), fill=c)
        elif t == 2:
            for i in range(0, 256, 48): d.polygon([(x0 + i, y0 + 128), (x0 + i + 24, y0 + 128), (x0 + i + 88, y0), (x0 + i + 64, y0)], fill=b)
        elif t == 3: d.ellipse((x0 + 88, y0 + 24, x0 + 168, y0 + 104), fill=b); d.rectangle((x0, y0 + 112, x0 + 256, y0 + 128), fill=c)
        elif t == 4:
            for i in range(4): d.rectangle((x0 + i * 64, y0, x0 + i * 64 + 32, y0 + 128), fill=b if i % 2 else c)
        else: d.polygon([(x0, y0), (x0 + 256, y0), (x0 + 128, y0 + 128)], fill=b); d.ellipse((x0 + 108, y0 + 20, x0 + 148, y0 + 60), fill=c)
    return save(np.asarray(im, np.float32) / 255, "ci_flags")

# ---------------------------------------------------------------- town facade: 12 m x 12 m (4 bays x 4 floors), alpha = wall mask (from bahia_tex)
def facade_png(variant=0):
    n = f"ci_facade{variant}"
    if have(n): return T(n)
    N = 1024; ppm = N / 12.0; rs = np.random.RandomState(20 + variant)
    v, u = np.mgrid[N - 1:-1:-1, 0:N] + 0.5; xm = u / ppm; zm = v / ppm
    fine = tnoise(N, 0.7, 21 + variant, lo=40); big = tnoise(N, 2.0, 22 + variant)
    col = grey3(0.90 + 0.06 * (fine - 0.5) + 0.10 * (big - 0.5)); mask = np.ones((N, N))
    shutters = ["#1d7a3a", "#1a56b8", "#0f8f8a", "#7a3e1c", "#2a9a50", "#2f6fd0", "#b83a20", "#f0eee6"]
    for fl in range(4):
        for b in range(4):
            x0 = b * 3.0; z0 = fl * 3.0; cx = x0 + 1.5
            sc = srgb(shutters[rs.randint(len(shutters))])
            def rect(xa, xb, za, zb, c, m=0.0):
                k = (xm >= xa) & (xm < xb) & (zm >= za) & (zm < zb); col[k] = c; mask[k] = m; return k
            if fl == 0:
                kind = rs.choice(["door", "shop", "win"])
                if kind == "door":
                    rect(cx - 0.62, cx + 0.62, 0, 2.45, srgb("#e9e4d8") * 0.9); rect(cx - 0.5, cx + 0.5, 0, 2.3, sc * 0.85)
                    rect(cx - 0.46, cx + 0.46, 2.05, 2.28, srgb("#203040"))
                elif kind == "shop":
                    rect(cx - 1.3, cx + 1.3, 0, 2.4, srgb("#1c2430"))
                    aw = srgb(["#d8262a", "#1d58d0", "#16884a", "#f2b01a"][rs.randint(4)])
                    k = (xm >= cx - 1.45) & (xm < cx + 1.45) & (zm >= 2.45) & (zm < 2.95); col[k] = np.where((((xm[k] - cx) * 3) % 1 < 0.5)[..., None], aw, srgb("#f6f2e8")); mask[k] = 0
                else:
                    rect(cx - 0.55, cx + 0.55, 0.9, 2.2, srgb("#2a2420")); rect(cx - 0.5, cx + 0.5, 0.95, 2.15, sc)
                continue
            wz0 = z0 + 0.9; wz1 = z0 + 2.35; closed = rs.rand() < 0.3; balc = rs.rand() < 0.4
            rect(cx - 0.6, cx + 0.6, wz0 - 0.1, wz0, srgb("#efe9dc"))
            if balc: rect(cx - 0.55, cx + 0.55, z0 + 0.12, wz1, srgb("#2a3038"))
            else: rect(cx - 0.5, cx + 0.5, wz0, wz1, srgb("#26303a"))
            if closed: rect(cx - 0.5, cx + 0.5, (z0 + 0.12) if balc else wz0, wz1, sc)
            else: rect(cx - 1.02, cx - 0.52, wz0, wz1, sc); rect(cx + 0.52, cx + 1.02, wz0, wz1, sc)
            if balc:
                rect(cx - 0.85, cx + 0.85, z0 + 0.0, z0 + 0.12, srgb("#e6e0d4"))
                for k_ in range(13): rect(cx - 0.82 + k_ * 0.135, cx - 0.80 + k_ * 0.135, z0 + 0.12, z0 + 1.1, srgb("#15181c"))
    k = zm < 0.45; col[k & (mask > 0.5)] = col[k & (mask > 0.5)] * 0.86
    return save(np.dstack([col, mask]), n)
