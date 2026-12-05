# Procedural textures (numpy -> PNG in tex/bahia, all <= 2048 px) for the bay / match-race set (bahia.py):
# sea foam, non-slip deck, teak, sail panel layouts (tri-radial seams, battens, colour panels), sail digits,
# bow number decals, town facades (wall mask in alpha, tinted per house by object colour), signal-flag strip.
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

def voronoi(N, nx, ny, seed, jit=0.85):
    rs = np.random.RandomState(seed); off = rs.rand(ny, nx, 2) * jit + (1 - jit) / 2
    y, x = np.mgrid[0:N, 0:N].astype(np.float32); x = x / N * nx; y = y / N * ny
    ix = np.floor(x).astype(int); iy = np.floor(y).astype(int)
    F1 = np.full((N, N), 9.0, np.float32); F2 = np.full((N, N), 9.0, np.float32)
    for dy in (-1, 0, 1):
        for dx in (-1, 0, 1):
            cy = iy + dy; cx = ix + dx; o = off[cy % ny, cx % nx]
            d = np.hypot(x - (cx + o[..., 0]), y - (cy + o[..., 1]))
            lt = d < F1; F2 = np.where(lt, F1, np.minimum(F2, d)); F1 = np.where(lt, d, F1)
    return F1, F2

# ---------------------------------------------------------------- foam: lacy bubbles, alpha = foam cover
def foam_png():
    if have("ba_foam"): return T("ba_foam")
    N = 1024
    F1, F2 = voronoi(N, 22, 22, 3, 0.95); e = F2 - F1                    # cell walls = foam lace
    lace = np.clip(1 - e / 0.16, 0, 1) ** 1.6
    G1, G2 = voronoi(N, 60, 60, 4, 0.95); small = np.clip(1 - (G2 - G1) / 0.22, 0, 1) ** 2
    big = tnoise(N, 1.7, 5); fine = tnoise(N, 0.8, 6, lo=30)
    a = np.clip((big - 0.40) * 3.0, 0, 1) * (0.55 * lace + 0.45 * small) + np.clip((big - 0.62) * 4, 0, 1)
    a = np.clip(a * (0.75 + 0.5 * fine), 0, 1)
    col = grey3(0.93 + 0.07 * fine) * np.array([0.97, 0.99, 1.0])
    return save(np.dstack([col, a]), "ba_foam")

# ---------------------------------------------------------------- non-slip deck (diamond pattern) + height
def nonskid_png():
    if have("ba_nonskid", "ba_nonskid_h"): return T("ba_nonskid"), T("ba_nonskid_h")
    N = 512; y, x = np.mgrid[0:N, 0:N] / N * 40                              # tile 0.4 m: 1 cm diamonds
    d = np.abs((x + y) % 1 - 0.5) + np.abs((x - y) % 1 - 0.5); bump = np.clip(1 - d / 0.55, 0, 1)
    dirt = tnoise(N, 1.8, 7); fine = tnoise(N, 0.6, 8, lo=40)
    v = 0.86 + 0.06 * bump + 0.05 * (fine - 0.5) - 0.035 * sstep(0.6, 0.85, dirt)
    col = grey3(v) * np.array([1.0, 0.975, 0.93])
    return save(col, "ba_nonskid"), save(grey3(0.3 + 0.6 * bump + 0.1 * fine), "ba_nonskid_h")

# ---------------------------------------------------------------- teak planks with black caulking (tile 1 m, planks along u)
def teak_png():
    if have("ba_teak"): return T("ba_teak")
    N = 512; y, x = np.mgrid[0:N, 0:N] / N; pl = 12; row = np.floor(y * pl).astype(int); fy = y * pl - row
    tone = np.random.RandomState(9).rand(pl)[row]
    grain = tnoise(N, 1.2, 10, M=N); g2 = np.sin((x * 60 + 3 * grain) * 2 * np.pi) * 0.5 + 0.5
    c = np.stack([0.62 + 0.12 * tone, 0.42 + 0.08 * tone, 0.24 + 0.05 * tone], -1) * (0.85 + 0.15 * g2[..., None])
    seam = (fy < 0.07)[..., None]
    return save(np.where(seam, np.array([0.06, 0.05, 0.04]), c), "ba_teak")

# ---------------------------------------------------------------- sails
def _draw_digit(txt, W, H, mirror=False):
    from PIL import Image, ImageDraw, ImageFont
    im = Image.new("L", (W, H), 0); d = ImageDraw.Draw(im); f = ImageFont.truetype(FONT, int(H * 0.95))
    bb = d.textbbox((0, 0), txt, font=f); d.text(((W - (bb[2] - bb[0])) / 2 - bb[0], (H - (bb[3] - bb[1])) / 2 - bb[1]), txt, fill=255, font=f)
    a = np.asarray(im, np.float32) / 255
    return a[:, ::-1] if mirror else a

def digit_png(txt):
    """sail number: black digit, alpha only (UV clipped in the shader)"""
    n = f"ba_digit{txt}"
    if have(n): return T(n)
    a = _draw_digit(txt, 256, 320)
    return save(np.dstack([grey3(np.zeros_like(a)), a]), n)

SCHEMES = {   # base cloth, panel A, panel B, accent, seam tint
    "Y": dict(A="#ffc400", B="#ff6a00", C="#ffe14a", tape="#3a3a3a"),
    "B": dict(A="#0a3fd8", B="#00c2c7", C="#4aa8ff", tape="#2a2a3a"),
}

def sail_png(kind, scheme, geo):
    """planform texture: geo = dict(W, H, leech(z)->chord, head_u, clew=(y,z)); pixel <-> metres u = -y / W, v = z / H"""
    name = f"ba_sail_{kind}_{scheme}"
    if have(name, name + "_h"): return T(name), T(name + "_h")
    W, H = geo["W"], geo["H"]; NX, NY = 1024, 2048
    v, u = np.mgrid[NY - 1:-1:-1, 0:NX] + 0.5; u = u / NX; v = v / NY
    ym = u * W; zm = v * H                                       # metres aft of luff, metres up the luff
    S = SCHEMES[scheme]; rs = np.random.RandomState(11 if kind == "main" else 12)
    chord = geo["chord"](zm)
    inside = ym <= chord + 0.02
    col = np.ones((NY, NX, 3)) * srgb("#f6f4ee"); h = np.full((NY, NX), 0.5)
    fine = tnoise(NX, 0.7, 13, lo=30, M=NY)
    tack = np.array([0.0, 0.0]); clew = np.array(geo["clew"]); head = np.array([geo["headY"], H])
    # colour panels (design differs per sail and boat)
    if kind == "main":
        low = zm < (2.6 + 0.35 * ym) ; band = np.abs(zm - (5.6 - 0.9 * ym)) < 0.75
        top = zm > H - 1.3
        A = low; B = band; C = top
        stripe = np.abs(zm - (5.6 - 0.9 * ym) - 0.95) < 0.10
    else:
        low = zm < (1.3 + 0.9 * (ym / 2.4)) + 0.0; band = np.abs(zm - 4.2 + 0.6 * ym) < 0.45
        A = band; B = low; C = (zm > H - 1.0)
        stripe = np.abs(zm - 4.2 + 0.6 * ym - 0.6) < 0.08
    col[A] = srgb(S["A"]); col[B] = srgb(S["B"]); col[C] = srgb(S["C"]); col[stripe] = srgb("#1c1c1c")
    # tri-radial seams: radial lines from the three corners + arcs, each corner owns its region
    P = np.stack([ym, zm], -1)
    dh = np.linalg.norm(P - head, axis=-1); dc = np.linalg.norm(P - clew, axis=-1); dt = np.linalg.norm(P - tack, axis=-1)
    region = np.argmin(np.stack([dh * 0.62, dc, dt * 1.25], -1), -1)
    seam = np.zeros((NY, NX))
    for k, (c, n, rstep) in enumerate(((head, 9, 1.1), (clew, 7, 0.9), (tack, 5, 0.9))):
        m = region == k; d = P - c; ang = np.arctan2(d[..., 1], d[..., 0]); r = np.hypot(d[..., 0], d[..., 1])
        a_ = ang * n / math.pi; lines = np.abs((a_ % 1.0) - 0.5) > 0.5 - 0.012 / np.maximum(r, 0.3) * n
        arcs = np.abs((r / rstep) % 1.0 - 0.5) > 0.5 - 0.018 / rstep
        seam = np.maximum(seam, m * (lines | arcs))
    border = (np.abs(region[:, 1:] - region[:, :-1]) > 0)
    seam[:, 1:] = np.maximum(seam[:, 1:], border)
    col = col * (1 - 0.16 * seam[..., None]); h += 0.25 * seam
    # battens (main: 4 + top full batten; jib: 3 short leech battens) with pockets
    bats = [1.75, 3.5, 5.25, 7.0, 8.05] if kind == "main" else [2.6, 4.6, 6.6]
    for i, zb in enumerate(bats):
        c0 = geo["chord"](np.array(zb)); L = c0 if (kind == "main" and i >= 3) else (min(1.4, c0 * 0.6) if kind == "main" else 0.5)
        zz = zb - 0.06 * (ym - (c0 - L))                           # slight droop
        on = (np.abs(zm - zz) < 0.035) & (ym > c0 - L) & (ym < c0)
        pocket = (np.abs(zm - zz) < 0.065) & (ym > c0 - L - 0.05) & (ym < c0)
        col[pocket] = col[pocket] * 0.88 + 0.12 * srgb("#ffffff"); col[on] = col[on] * 0.55 + 0.45 * srgb("#9a9a9a"); h[pocket] += 0.2; h[on] += 0.45
    # edge tapes and corner patches
    dl = np.abs(chord - ym)                                         # leech
    tape = (dl < 0.05) | (zm < 0.05) | (ym < 0.045)
    col[tape] = srgb(S["tape"]); h[tape] += 0.2
    for c, rr in ((head, 0.55), (clew, 0.5), (tack, 0.45)):
        dd = np.linalg.norm(P - c, axis=-1); p = dd < rr
        col[p] = col[p] * 0.9 + 0.1 * srgb("#c8c8c8"); h[p] += 0.15
        ring = np.abs(dd - rr * 0.6) < 0.015; col[ring] *= 0.8
    # tell-tales near the luff (red / green)
    for zt in np.arange(1.5, H - 0.5, 1.6):
        for yt, cc in ((0.45, "#e01818"), (0.48, "#10a030")):
            m = (np.abs(zm - zt) < 0.03) & (np.abs(ym - yt - (0 if cc == "#e01818" else 0.05)) < 0.12)
            col[m] = srgb(cc)
    col = col * (0.95 + 0.07 * fine[..., None])
    col[~inside] = srgb("#f0f0f0")
    return save(col, name), save(grey3(np.clip(h, 0, 1)), name + "_h")

# ---------------------------------------------------------------- bow race number decal (white rounded plate + black digit)
def bownum_png(txt):
    n = f"ba_bownum{txt}"
    if have(n): return T(n)
    W, H = 512, 384
    from PIL import Image, ImageDraw
    im = Image.new("L", (W, H), 0); d = ImageDraw.Draw(im); d.rounded_rectangle((6, 6, W - 6, H - 6), radius=60, fill=255)
    plate = np.asarray(im, np.float32) / 255
    dg = _draw_digit(txt, W, int(H * 0.82)); pad = (H - dg.shape[0]) // 2
    dig = np.zeros((H, W)); dig[pad:pad + dg.shape[0]] = dg
    col = grey3(1 - dig) * 0.96
    return save(np.dstack([col, plate]), n)

# ---------------------------------------------------------------- town facade: 12 m x 12 m (4 bays x 4 floors), alpha = wall mask
def facade_png(variant=0):
    n = f"ba_facade{variant}"
    if have(n): return T(n)
    N = 1024; ppm = N / 12.0; rs = np.random.RandomState(20 + variant)
    v, u = np.mgrid[N - 1:-1:-1, 0:N] + 0.5; xm = u / ppm; zm = v / ppm
    fine = tnoise(N, 0.7, 21 + variant, lo=40); big = tnoise(N, 2.0, 22 + variant)
    col = grey3(0.90 + 0.06 * (fine - 0.5) + 0.10 * (big - 0.5)); mask = np.ones((N, N))
    # dirt streaks under windows and at the foot
    streak = tnoise(N, 1.0, 23 + variant, lo=6); streak = np.mean([np.roll(streak, k, 0) for k in range(0, 60, 6)], 0)
    shutters = ["#1d7a3a", "#1a56b8", "#0f8f8a", "#7a3e1c", "#2a9a50", "#2f6fd0", "#b83a20", "#f0eee6"]
    for fl in range(4):
        for b in range(4):
            x0 = b * 3.0; z0 = fl * 3.0; cx = x0 + 1.5
            sc = srgb(shutters[rs.randint(len(shutters))])
            def rect(xa, xb, za, zb, c, m=0.0):
                k = (xm >= xa) & (xm < xb) & (zm >= za) & (zm < zb); col[k] = c; mask[k] = m; return k
            if fl == 0:
                kind = rs.choice(["door", "shop", "win", "garage"])
                if kind == "door":
                    rect(cx - 0.62, cx + 0.62, 0, 2.45, srgb("#e9e4d8") * 0.9)              # stone surround
                    rect(cx - 0.5, cx + 0.5, 0, 2.3, sc * 0.85)
                    rect(cx - 0.46, cx + 0.46, 2.05, 2.28, srgb("#203040"))              # fanlight
                    rect(cx - 0.02, cx + 0.02, 0, 2.0, sc * 0.6)
                elif kind == "shop":
                    rect(cx - 1.3, cx + 1.3, 0, 2.4, srgb("#1c2430"))
                    for k_ in range(5): rect(cx - 1.3 + k_ * 0.65, cx - 1.27 + k_ * 0.65, 0, 2.4, srgb("#cfcfcf"))
                    aw = srgb(["#d8262a", "#1d58d0", "#16884a", "#f2b01a"][rs.randint(4)])
                    k = (xm >= cx - 1.45) & (xm < cx + 1.45) & (zm >= 2.45) & (zm < 2.95); col[k] = np.where((((xm[k] - cx) * 3) % 1 < 0.5)[..., None], aw, srgb("#f6f2e8")); mask[k] = 0
                elif kind == "garage":
                    rect(cx - 1.1, cx + 1.1, 0, 2.3, srgb("#8a8f96"));
                    for k_ in range(12): rect(cx - 1.1, cx + 1.1, k_ * 0.19, k_ * 0.19 + 0.03, srgb("#5a5f66"))
                else:
                    rect(cx - 0.55, cx + 0.55, 0.9, 2.2, srgb("#2a2420")); rect(cx - 0.5, cx + 0.5, 0.95, 2.15, sc)
                    for k_ in range(6): rect(cx - 0.5, cx + 0.5, 0.95 + k_ * 0.2, 0.97 + k_ * 0.2, sc * 0.7)
                continue
            # upper floors: window 1.0 x 1.45 with open shutters (or closed), sill, sometimes a balcony
            wz0 = z0 + 0.9; wz1 = z0 + 2.35
            closed = rs.rand() < 0.3; balc = rs.rand() < 0.4
            rect(cx - 0.6, cx + 0.6, wz0 - 0.1, wz0, srgb("#efe9dc"))                     # sill
            if balc: rect(cx - 0.55, cx + 0.55, z0 + 0.12, wz1, srgb("#2a3038"))
            else: rect(cx - 0.5, cx + 0.5, wz0, wz1, srgb("#26303a"))
            g = (xm >= cx - 0.5) & (xm < cx + 0.5) & (zm >= wz0) & (zm < wz1)
            col[g] = col[g] * (1 + 0.6 * np.clip((zm[g] - wz0) / 1.45, 0, 1)[..., None] * np.array([0.6, 0.9, 1.4]))   # sky reflection
            rect(cx - 0.02, cx + 0.02, wz0, wz1, srgb("#e8e8e0")); rect(cx - 0.5, cx + 0.5, wz0 + 0.95, wz0 + 0.99, srgb("#e8e8e0"))
            if closed: rect(cx - 0.5, cx + 0.5, (z0 + 0.12) if balc else wz0, wz1, sc)
            else:
                rect(cx - 1.02, cx - 0.52, wz0, wz1, sc); rect(cx + 0.52, cx + 1.02, wz0, wz1, sc)
            for side in ((cx - 1.02, cx - 0.52), (cx + 0.52, cx + 1.02)) if not closed else ((cx - 0.5, cx + 0.5),):
                for k_ in range(9):
                    zz = ((z0 + 0.12) if (closed and balc) else wz0) + k_ * 0.17
                    rect(side[0], side[1], zz, zz + 0.03, sc * 0.65)
            if balc:                                                                          # slab + railing + pots
                rect(cx - 0.85, cx + 0.85, z0 + 0.0, z0 + 0.12, srgb("#e6e0d4"))
                for k_ in range(13): rect(cx - 0.82 + k_ * 0.135, cx - 0.80 + k_ * 0.135, z0 + 0.12, z0 + 1.1, srgb("#15181c"))
                rect(cx - 0.85, cx + 0.85, z0 + 1.06, z0 + 1.12, srgb("#15181c"))
                for k_ in range(rs.randint(1, 4)):
                    px = cx - 0.7 + rs.rand() * 1.4; fc = srgb(["#e8102a", "#ff3d8a", "#ff8a1a", "#e0127a"][rs.randint(4)])
                    d = np.hypot((xm - px) / 0.16, (zm - (z0 + 0.32)) / 0.2); k = d < 1; col[k] = np.where((fine[k] > 0.5)[..., None], fc, srgb("#2f8a2a")); mask[k] = 0
            # dirt streak below the sill
            k = (xm > cx - 0.5) & (xm < cx + 0.5) & (zm < wz0 - 0.1) & (zm > wz0 - 1.2) & (mask > 0.5)
            col[k] *= (1 - 0.06 * streak[k] * np.clip((zm[k] - (wz0 - 1.2)) / 1.1, 0, 1))[..., None]
    # floor bands (cornice lines) and base
    for fl in range(1, 4):
        k = np.abs(zm - fl * 3.0 + 0.05) < 0.05; col[k & (mask > 0.5)] *= 0.93
    k = zm < 0.45; col[k & (mask > 0.5)] = col[k & (mask > 0.5)] * 0.86
    return save(np.dstack([col, mask]), n)

# ---------------------------------------------------------------- signal flags strip (8 code flags), alpha = flag shapes
def flags_png():
    if have("ba_flags"): return T("ba_flags")
    W, H = 1024, 128; y, x = np.mgrid[0:H, 0:W] + 0.5; col = np.ones((H, W, 3)); a = np.zeros((H, W))
    R, Y, B, K, Wt = srgb("#e0161a"), srgb("#ffd200"), srgb("#1240c8"), srgb("#111111"), srgb("#f6f6f2")
    for i in range(8):
        x0 = i * 128; lx = (x - x0) / 128; ly = y / 128; m = (lx >= 0.04) & (lx < 0.96)
        k = i % 8
        if k == 0: c = np.where((lx < 0.5)[..., None], Wt, B)                                  # A-ish
        elif k == 1: c = np.where((np.abs(ly - 0.5) < 0.2)[..., None], R, Y)                  # yellow-red-yellow
        elif k == 2: c = np.where(((lx + ly) % 0.5 < 0.25)[..., None], Y, K)                  # diagonal stripes
        elif k == 3: c = np.where(((np.abs(lx - 0.5) < 0.12) | (np.abs(ly - 0.5) < 0.12))[..., None], Wt, R)  # cross
        elif k == 4: c = np.where((ly < 0.5)[..., None], B, R)
        elif k == 5: c = np.where((np.hypot(lx - 0.5, ly - 0.5) < 0.25)[..., None], K, Y)
        elif k == 6: c = np.where((((lx * 4).astype(int) + (ly * 4).astype(int)) % 2 == 0)[..., None], B, Wt)
        else: c = np.where((np.abs(lx - 0.5) < 0.17)[..., None], Wt, np.where((lx < 0.5)[..., None], R, B))
        if i in (2, 5): m = m & (np.abs(ly - 0.5) < 0.48 * (1 - lx))                            # pennants
        col[m] = c[m]; a[m] = 1
    return save(np.dstack([col, a]), "ba_flags")
