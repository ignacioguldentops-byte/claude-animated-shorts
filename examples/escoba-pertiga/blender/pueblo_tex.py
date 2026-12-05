# Procedural textures (numpy -> PNG, all tileable, <= 2048 px) and material builders for the village set (pueblo.py).
# Every PNG goes to tex/pueblo (bk.TEX). Colour images are multiplied by a tint in the shader, so one plaster image makes
# white, ochre, pink and yellow houses, and one painted-wood image makes blue, green, red and ochre doors.
import bpy, math, os, random
import numpy as np
import bk
from bk import hexc

def T(n): return f"{bk.TEX}/{n}.png"
def have(*ns): return all(os.path.exists(T(n)) for n in ns)
def sstep(a, b, x): t = np.clip((x - a) / (b - a), 0, 1); return t * t * (3 - 2 * t)

def tnoise(N, beta=1.6, seed=0, lo=1.0, M=None):
    """seamless fractal noise 0..1 (mean 0.5, sd 1/6), spectrum 1/f^beta (rectangular N x M allowed)"""
    M = M or N
    w = np.random.default_rng(seed).standard_normal((M, N)); f = np.hypot(np.fft.fftfreq(N)[None, :] * N, np.fft.fftfreq(M)[:, None] * M); f[0, 0] = 1
    a = np.fft.ifft2(np.fft.fft2(w) / f ** beta * (f >= lo)).real; a = (a - a.mean()) / (a.std() + 1e-9); return np.clip(0.5 + a / 6, 0, 1)

def voronoi(N, nx, ny, seed, jit=0.85, M=None, rowshift=0.0):
    """tileable jittered-grid Voronoi on an N x M image with nx x ny cells: F1, F2 (in cell units) and cell id"""
    M = M or N; rs = np.random.RandomState(seed)
    off = rs.rand(ny, nx, 2) * jit + (1 - jit) / 2
    y, x = np.mgrid[0:M, 0:N].astype(np.float32); x = x / N * nx; y = y / M * ny
    iy = np.floor(y).astype(int)
    x = x + rowshift * (iy % 2)
    ix = np.floor(x).astype(int)
    F1 = np.full((M, N), 9.0, np.float32); F2 = np.full((M, N), 9.0, np.float32); ID = np.zeros((M, N), int)
    for dy in (-1, 0, 1):
        for dx in (-1, 0, 1):
            cy = iy + dy; cx = ix + dx; o = off[cy % ny, cx % nx]
            sh = rowshift * (cy % 2) - rowshift * (iy % 2)
            px = cx + o[..., 0] - sh * 0; py = cy + o[..., 1]
            d = np.hypot(x - px, y - py)
            lt = d < F1; F2 = np.where(lt, F1, np.minimum(F2, d)); ID = np.where(lt, (cy % ny) * nx + (cx % nx), ID); F1 = np.where(lt, d, F1)
    return F1, F2, ID

def wblur(a, n, axis):
    """box blur of length n along an axis, wrapping around (keeps the tile seamless)"""
    pad = np.concatenate([a, np.take(a, range(n), axis=axis)], axis=axis); c = np.cumsum(pad, axis=axis)
    L = a.shape[axis]; return (np.take(c, range(n, n + L), axis=axis) - np.take(c, range(0, L), axis=axis)) / n

def save(arr, name): return bk.save_png(np.clip(arr, 0, 1), name)
def grey3(a): return np.repeat(np.clip(a, 0, 1)[..., None], 3, -1)

# ---------------------------------------------------------------- plaster (lime wash): colour (near white) + height
def plaster_png():
    if have("pu_plaster", "pu_plaster_h"): return T("pu_plaster"), T("pu_plaster_h")
    N = 2048; rs = np.random.RandomState(4)
    L = tnoise(N, 2.2, 1); Md = tnoise(N, 1.4, 2); F = tnoise(N, 0.5, 3, lo=40)
    v = 0.90 + 0.10 * (L - 0.5) * 2.2 + 0.05 * (Md - 0.5) * 2 + 0.035 * (F - 0.5) * 2
    h = 0.5 + 0.25 * (Md - 0.5) * 2 + 0.25 * (F - 0.5) * 2
    # streaky brush marks of the lime wash (horizontal)
    S = wblur(tnoise(N, 1.0, 5, lo=4), 40, 1)
    S = (S - S.mean()) / (S.std() + 1e-6); v += 0.012 * S; h += 0.06 * S
    # newer patches (slightly whiter, raised, with a thin dark rim)
    P = tnoise(N, 2.4, 6); pm = sstep(0.69, 0.70, P); rim = np.clip(1 - np.abs(P - 0.695) / 0.004, 0, 1)
    v = v * (1 - 0.06 * pm) + 0.06 * pm * 1.0 - 0.10 * rim; h += 0.18 * pm - 0.1 * rim
    # stains (warm grey / yellowish), soft
    St = sstep(0.55, 0.85, tnoise(N, 2.0, 7)); St2 = sstep(0.6, 0.9, tnoise(N, 1.8, 8))
    # cracks: thin wandering lines where a mid-frequency noise crosses 0.5, kept only in some areas
    C1 = tnoise(N, 2.3, 10); C2 = tnoise(N, 2.2, 11)
    crack = np.clip(1 - np.abs(C1 - 0.5) / 0.0016, 0, 1) * sstep(0.66, 0.70, C2)
    v = v * (1 - 0.55 * crack); h -= 0.35 * crack
    col = grey3(v) * np.array([1.0, 0.985, 0.955])
    col = col * (1 - 0.10 * St[..., None] * np.array([0.6, 0.8, 1.2])) * (1 - 0.08 * St2[..., None] * np.array([1.0, 1.0, 1.0]))
    return save(col, "pu_plaster"), save(grey3(h), "pu_plaster_h")

# ---------------------------------------------------------------- the garden wall: rubble stones, plaster mostly fallen off
def tapia_png():
    if have("pu_tapia", "pu_tapia_h"): return T("pu_tapia"), T("pu_tapia_h")
    N = 2048                                     # tile 4 m x 4 m (wall is 1.5 m high: v 0..0.375)
    F1, F2, ID = voronoi(N, 18, 26, 21, jit=0.75)  # stones ~22 x 15 cm
    e = F2 - F1; stone = np.clip(e / 0.22, 0, 1) ** 0.6; mort = e < 0.07
    r = np.random.RandomState(22).rand(18 * 26, 4)[ID]
    pal = np.array([[0.78, 0.62, 0.42], [0.66, 0.56, 0.46], [0.82, 0.70, 0.52], [0.58, 0.44, 0.32], [0.72, 0.66, 0.58], [0.86, 0.60, 0.38]])
    sc = pal[(r[..., 0] * len(pal)).astype(int)] * (0.85 + 0.25 * r[..., 1:2])
    fine = tnoise(N, 0.6, 23, lo=60); sc = sc * (0.88 + 0.24 * fine[..., None]) * (0.75 + 0.25 * stone[..., None])
    mcol = np.array([0.70, 0.66, 0.58]) * (0.85 + 0.3 * fine[..., None])
    col = np.where(mort[..., None], mcol, sc); h = np.where(mort, 0.12 + 0.1 * fine, 0.25 + 0.4 * stone + 0.08 * fine)
    # lime plaster over most of it, worn away in big irregular holes
    P = tnoise(N, 1.9, 24); P2 = tnoise(N, 1.0, 25, lo=20)
    pv = P + 0.06 * (P2 - 0.5); pm = sstep(0.475, 0.48, pv)
    edge = np.clip(1 - np.abs(pv - 0.4775) / 0.012, 0, 1)
    L = tnoise(N, 2.0, 26); st = tnoise(N, 1.0, 27, lo=3)
    streak = wblur(st, 90, 0); streak = (streak - streak.mean()) / (streak.std() + 1e-6)
    pw = (0.93 + 0.08 * (L - 0.5) * 2 + 0.03 * (fine - 0.5) * 2 - 0.035 * np.clip(streak, -2, 2))
    pcol = grey3(pw) * np.array([1.0, 0.97, 0.90]) - (edge * 0.18)[..., None]
    col = col * (1 - pm[..., None]) + pcol * pm[..., None]
    h = h * (1 - pm) + (0.78 + 0.08 * (fine - 0.5)) * pm
    # cracks in the plaster
    C1 = tnoise(N, 1.7, 28); crack = np.clip(1 - np.abs(C1 - 0.5) / 0.004, 0, 1) * sstep(0.58, 0.64, tnoise(N, 2.0, 29)) * pm
    col = col * (1 - 0.6 * crack[..., None]); h -= 0.3 * crack
    # moss / green-black stains, more where there is no plaster
    G = tnoise(N, 1.8, 30); vv = np.mgrid[0:N, 0:N][0] / N; base = sstep(0.86, 1.0, vv)          # image bottom = wall foot
    gm = np.clip(sstep(0.62, 0.75, G) * (1 - 0.6 * pm) + base * (0.5 + 0.5 * tnoise(N, 1.2, 31)), 0, 1)
    col = col * (1 - 0.35 * gm[..., None]) + gm[..., None] * 0.35 * np.array([0.30, 0.36, 0.14])
    return save(col, "pu_tapia"), save(grey3(h), "pu_tapia_h")

# ---------------------------------------------------------------- cobbles (river stones in earth) + gutter slabs
def cobble_png():
    if have("pu_cobble", "pu_cobble_h"): return T("pu_cobble"), T("pu_cobble_h")
    N = 2048                                     # tile 2 m: ~11 x 9 cm stones
    F1, F2, ID = voronoi(N, 18, 22, 31, jit=0.9)
    e = F2 - F1; r = np.random.RandomState(32).rand(18 * 22, 4)[ID]
    rr = 0.64 + 0.12 * r[..., 3]
    d0 = np.minimum(e / 0.8, (rr - F1) / 0.30); gap = d0 < 0.11
    dome = np.sqrt(np.clip((d0 - 0.11) / 0.6, 0, 1))
    pal = np.array([[0.62, 0.58, 0.52], [0.72, 0.58, 0.42], [0.52, 0.50, 0.50], [0.66, 0.44, 0.32], [0.80, 0.74, 0.62],
                    [0.50, 0.50, 0.53], [0.60, 0.52, 0.36], [0.76, 0.66, 0.52]])
    sc = pal[(r[..., 0] * len(pal)).astype(int)] * (0.82 + 0.3 * r[..., 1:2])
    fine = tnoise(N, 0.5, 33, lo=80); mid = tnoise(N, 1.3, 34)
    sc = sc * (0.86 + 0.28 * fine[..., None]) * (0.80 + 0.30 * dome[..., None]) * (0.9 + 0.2 * mid[..., None])
    sc = sc + 0.08 * sstep(0.7, 1.0, dome)[..., None]                       # polished tops
    moss = sstep(0.68, 0.78, tnoise(N, 1.2, 35)) * 0.8
    gcol = np.array([0.20, 0.15, 0.10]) * (0.8 + 0.4 * fine[..., None]); gcol = gcol * (1 - moss[..., None]) + moss[..., None] * np.array([0.20, 0.24, 0.09])
    col = np.where(gap[..., None], gcol, sc)
    dirt = tnoise(N, 2.0, 36); col = col * (0.82 + 0.3 * dirt[..., None])
    h = np.where(gap, 0.08 * fine, 0.25 + 0.7 * dome * (0.85 + 0.15 * r[..., 2]))
    return save(col, "pu_cobble"), save(grey3(h), "pu_cobble_h")

def slabs_png():
    """rectangular cut stone blocks in courses (ashlar / slabs): colour + height, tile 2 m"""
    if have("pu_slabs", "pu_slabs_h"): return T("pu_slabs"), T("pu_slabs_h")
    N = 1024; rows = 6; y, x = np.mgrid[0:N, 0:N] / N; rs = np.random.RandomState(41)
    ri = np.floor(y * rows).astype(int); fy = y * rows - ri
    col = np.zeros((N, N, 3)); h = np.zeros((N, N)); fine = tnoise(N, 0.6, 42, lo=40); L = tnoise(N, 1.8, 43)
    for r in range(rows):
        cuts = [0.0]
        while cuts[-1] < 1.0: cuts.append(cuts[-1] + rs.uniform(0.18, 0.34))
        cuts[-1] = 1.0 + cuts[0]; off = rs.uniform(0, 1)
        m = ri == r; xx = (x + off) % 1.0
        k = np.searchsorted(np.array(cuts), xx, side="right") - 1
        lo = np.array(cuts)[k]; hi = np.array(cuts)[np.minimum(k + 1, len(cuts) - 1)]
        fx = (xx - lo) / np.maximum(hi - lo, 1e-3)
        ed = np.minimum(np.minimum(fx * (hi - lo), (1 - fx) * (hi - lo)) * 6, np.minimum(fy, 1 - fy))
        tone = np.random.RandomState(100 + r).rand(64)[k % 64]
        c = np.stack([0.80 + 0.12 * tone, 0.72 + 0.10 * tone, 0.58 + 0.08 * tone], -1)
        bev = np.clip(ed / 0.06, 0, 1) ** 0.5
        col[m] = (c * (0.7 + 0.3 * bev[..., None]))[m]; h[m] = (0.2 + 0.6 * bev)[m]
    col = col * (0.86 + 0.26 * fine[..., None]) * (0.85 + 0.3 * L[..., None])
    st = sstep(0.62, 0.8, tnoise(N, 1.6, 44)); col = col * (1 - 0.3 * st[..., None])
    return save(col, "pu_slabs"), save(grey3(h + 0.1 * fine), "pu_slabs_h")

def stone_png():
    """fine sandstone / granite surface (tinted in the shader): colour + height, tile 1 m"""
    if have("pu_stone", "pu_stone_h"): return T("pu_stone"), T("pu_stone_h")
    N = 1024; rs = np.random.RandomState(51); L = tnoise(N, 2.0, 52); Md = tnoise(N, 1.2, 53); g = rs.rand(N, N)
    v = 0.86 + 0.12 * (L - 0.5) * 2 + 0.06 * (Md - 0.5) * 2
    col = grey3(v); col = np.where((g > 0.985)[..., None], col * 0.55, col); col = np.where((g < 0.02)[..., None], col * 1.12, col)
    lich = sstep(0.78, 0.80, tnoise(N, 1.2, 54, lo=4)) * 0.7; col = col * (1 - lich[..., None]) + lich[..., None] * np.array([0.92, 0.86, 0.55])
    dark = sstep(0.6, 0.8, tnoise(N, 1.8, 55)); col = col * (1 - 0.35 * dark[..., None])
    return save(col, "pu_stone"), save(grey3(0.5 + 0.3 * (Md - 0.5) + 0.2 * (g - 0.5)), "pu_stone_h")

# ---------------------------------------------------------------- painted wood (planks along v): wood colour + mask (R paint, G height, B paint shade)
def wood_png():
    if have("pu_wood", "pu_woodmask"): return T("pu_wood"), T("pu_woodmask")
    N = 1024; y, x = np.mgrid[0:N, 0:N] / N; planks = 8               # tile 1 m: 12.5 cm planks, grain along v
    pi = np.floor(x * planks).astype(int); fx = x * planks - pi; ptone = np.random.RandomState(61).rand(planks)[pi]
    n = tnoise(N, 1.4, 62); fine = tnoise(N, 0.6, 63, lo=30)
    rings = np.sin((fx * 3.0 + ptone * 5 + n * 2.5 + 0.2 * np.sin(y * 2 * np.pi * 2)) * 2 * np.pi * 3) * 0.5 + 0.5
    t = np.clip(rings ** 1.5 * 0.5 + fine * 0.35, 0, 1)[..., None]
    wcol = (np.array([0.58, 0.50, 0.40]) * (1 - t) + np.array([0.34, 0.27, 0.20]) * t) * (0.85 + 0.3 * ptone[..., None])
    groove = np.clip(1 - np.minimum(fx, 1 - fx) / 0.03, 0, 1)
    W = tnoise(N, 1.7, 64); W2 = tnoise(N, 0.9, 65, lo=10)
    wear = W + 0.05 * (W2 - 0.5) + 0.12 * groove + 0.12 * sstep(0.85, 1.0, 1 - y)   # more wear at the bottom
    paint = 1 - sstep(0.79, 0.795, wear)
    shade = 0.82 + 0.18 * (tnoise(N, 1.0, 66, lo=4) - 0.5) * 2 + 0.06 * (fine - 0.5)
    stre = wblur(tnoise(N, 0.8, 67, lo=6), 50, 0); stre = (stre - stre.mean()) / (stre.std() + 1e-6)
    shade = shade + 0.03 * stre - 0.25 * groove
    h = 0.6 - 0.45 * groove + 0.08 * paint + 0.06 * fine
    mask = np.stack([paint, np.clip(h, 0, 1), np.clip(shade, 0, 1)], -1)
    return save(wcol * (1 - 0.5 * groove[..., None]), "pu_wood"), save(mask, "pu_woodmask")

# ---------------------------------------------------------------- ground
def earth_png():
    if have("pu_earth", "pu_earth_h"): return T("pu_earth"), T("pu_earth_h")
    N = 1024; rs = np.random.RandomState(71)
    F1, F2, ID = voronoi(N, 60, 60, 72, jit=0.95); clod = np.clip((F2 - F1) / 0.5, 0, 1) ** 0.7
    L = tnoise(N, 2.0, 73); fine = tnoise(N, 0.5, 74, lo=60); r = np.random.RandomState(75).rand(3600)[ID]
    col = np.array([0.46, 0.30, 0.18]) * (0.75 + 0.35 * clod[..., None]) * (0.85 + 0.3 * L[..., None]) * (0.85 + 0.3 * fine[..., None])
    col = col * (0.9 + 0.2 * r[..., None])
    peb = voronoi(N, 30, 30, 76, jit=0.9); pm = (peb[0] < 0.16) & (np.random.RandomState(77).rand(900)[peb[2]] > 0.6)
    col = np.where(pm[..., None], np.array([0.72, 0.66, 0.56]) * (0.8 + 0.3 * fine[..., None]), col)
    # bits of straw
    g = rs.rand(N, N) > 0.9993; from PIL import Image, ImageFilter
    st = np.array(Image.fromarray((g * 255).astype(np.uint8)).filter(ImageFilter.MaxFilter(3))) > 0
    col = np.where(st[..., None], np.array([0.85, 0.72, 0.42]), col)
    h = 0.35 + 0.4 * clod * (0.7 + 0.3 * r) + 0.3 * pm * (0.16 - peb[0]) / 0.16 + 0.05 * fine
    return save(col, "pu_earth"), save(grey3(h), "pu_earth_h")

def tiles_png():
    """terracotta floor tiles (barro), 30 cm, worn: tile 1.2 m"""
    if have("pu_barro", "pu_barro_h"): return T("pu_barro"), T("pu_barro_h")
    N = 1024; n = 4; y, x = np.mgrid[0:N, 0:N]; c = N // n; ix, iy = x // c, y // c; u, v = (x % c) / c - 0.5, (y % c) / c - 0.5
    rs = np.random.RandomState(81); tv = rs.rand(n, n, 3)[iy % n, ix % n]
    pal = np.array([[0.80, 0.40, 0.22], [0.70, 0.32, 0.18], [0.86, 0.50, 0.30], [0.62, 0.30, 0.20], [0.82, 0.44, 0.26]])
    base = pal[(tv[..., 2] * 5).astype(int)] * (0.85 + 0.25 * tv[..., 0:1])
    L = tnoise(N, 1.9, 82); fine = tnoise(N, 0.6, 83, lo=40)
    col = base * (0.85 + 0.25 * L[..., None]) * (0.9 + 0.2 * fine[..., None])
    r = np.maximum(np.abs(u), np.abs(v)); bev = np.clip((0.485 - r) / 0.03, 0, 1)
    grout = r > 0.485; col = np.where(grout[..., None], np.array([0.62, 0.56, 0.46]) * (0.8 + 0.3 * fine[..., None]), col * (0.82 + 0.18 * bev[..., None]))
    wear = sstep(0.62, 0.75, tnoise(N, 1.5, 84)); col = col * (1 + 0.15 * wear[..., None])
    stain = sstep(0.6, 0.8, tnoise(N, 2.0, 85)); col = col * (1 - 0.25 * stain[..., None])
    spk = np.random.RandomState(86).rand(N, N) > 0.995; col = np.where(spk[..., None], col * 0.6, col)
    h = np.where(grout, 0.1, 0.5 + 0.3 * bev + 0.1 * fine)
    return save(col, "pu_barro"), save(grey3(h), "pu_barro_h")

def azulejo_png():
    """glazed Andalusian tiles, 15 cm, blue / yellow / green star pattern (tile image = 2 x 2 tiles = 0.3 m)"""
    if have("pu_azulejo"): return T("pu_azulejo")
    N = 512; y, x = np.mgrid[0:N, 0:N] / N; u = (x * 2) % 1 - 0.5; v = (y * 2) % 1 - 0.5
    col = np.ones((N, N, 3)) * np.array([0.96, 0.93, 0.84])
    r = np.hypot(u, v); a = np.arctan2(v, u)
    star = r < 0.30 * (0.72 + 0.28 * np.cos(a * 8))
    col = np.where(star[..., None], np.array([0.08, 0.25, 0.75]), col)
    col = np.where((r < 0.10)[..., None], np.array([0.98, 0.76, 0.10]), col)
    cu = np.minimum(np.abs(np.abs(u) - 0.5), 1) ; cv = np.abs(np.abs(v) - 0.5)
    corner = np.hypot(np.abs(u) - 0.5, np.abs(v) - 0.5) < 0.17
    col = np.where(corner[..., None], np.array([0.10, 0.55, 0.30]), col)
    ring = np.abs(np.hypot(np.abs(u) - 0.5, np.abs(v) - 0.5) - 0.22) < 0.018
    col = np.where(ring[..., None], np.array([0.92, 0.45, 0.10]), col)
    edge = np.maximum(np.abs(u), np.abs(v)) > 0.485; col = np.where(edge[..., None], np.array([0.85, 0.82, 0.74]), col)
    col = col * (0.94 + 0.08 * tnoise(N, 1.0, 91, lo=4)[..., None])
    return save(col, "pu_azulejo")

def fields_png():
    """the countryside around: patchwork of wheat, green crops, ploughed earth and olive groves (tile 400 m)"""
    if have("pu_fields"): return T("pu_fields")
    N = 2048; F1, F2, ID = voronoi(N, 14, 14, 101, jit=0.9); rs = np.random.RandomState(102)
    kind = rs.randint(0, 5, 196)[ID]; ang = rs.uniform(0, np.pi, 196)[ID]
    y, x = np.mgrid[0:N, 0:N] / N * 400.0
    stripes = 0.5 + 0.5 * np.sin((x * np.cos(ang) + y * np.sin(ang)) * 2 * np.pi / 2.4)
    pal = np.array([[0.88, 0.66, 0.26], [0.36, 0.56, 0.16], [0.56, 0.36, 0.20], [0.72, 0.58, 0.30], [0.46, 0.58, 0.20]])
    col = pal[kind] * (0.85 + 0.15 * stripes[..., None]) * (0.85 + 0.3 * tnoise(N, 1.6, 103)[..., None])
    olive = (kind == 3) | (kind == 4)
    o = voronoi(N, 300, 300, 104, jit=0.5); tree = (o[0] < 0.22) & olive
    col = np.where(tree[..., None], np.array([0.20, 0.30, 0.12]), col)
    hedge = (F2 - F1) < 0.025; col = np.where(hedge[..., None], np.array([0.30, 0.38, 0.16]), col)
    return save(col, "pu_fields")

# ---------------------------------------------------------------- small textures
def picado_png():
    """papel picado flag (white, tinted in the shader): cut-out diamonds, flowers and scalloped bottom edge"""
    if have("pu_picado"): return T("pu_picado")
    W, H = 256, 320; y, x = np.mgrid[0:H, 0:W]; u = x / W; v = y / H
    a = np.ones((H, W))
    cx, cy = 0.5, 0.5; r = np.hypot((u - cx) * 1.0, (v - cy) * 1.25); an = np.arctan2(v - cy, u - cx)
    a[(r < 0.17 * (0.7 + 0.3 * np.cos(an * 6))) & (r > 0.05)] = 0
    for (px, py) in ((0.2, 0.22), (0.8, 0.22), (0.2, 0.78), (0.8, 0.78)):
        a[(np.abs(u - px) + np.abs(v - py) * 0.8) < 0.07] = 0
    for k in range(6):
        px = (k + 0.5) / 6; a[np.hypot(u - px, (v - 0.07) * 1.2) < 0.025] = 0
    a[(v > 0.92) & (np.abs(((u * 8) % 1) - 0.5) * 0.25 + 0.92 < v)] = 0
    a[:6, :] = 1
    shade = 0.92 + 0.08 * tnoise(256, 1.0, 111, lo=3, M=320)
    return save(np.dstack([grey3(shade), a]), "pu_picado")

def ghost_png():
    """the broom's ghost: grime (alpha) on the lime wash with a clean broom-shaped hole. Decal 0.72 m x 1.6 m,
    hook at u 0.5, v 0.94 (z 1.5 when the decal spans z 0..1.6). Broom hangs from the hook: handle down to z 0.62,
    fan of bristles z 0.62 -> 0.12, 0.30 m wide at the bottom."""
    if have("pu_ghost"): return T("pu_ghost")
    W, H = 900, 2000; y, x = np.mgrid[0:H, 0:W]; X = (x + 0.5) / W * 0.72 - 0.36; Z = (1 - (y + 0.5) / H) * 1.6
    hole = np.zeros((H, W))
    hole = np.maximum(hole, ((np.abs(X) < 0.0175) & (Z > 0.60) & (Z < 1.47)).astype(float))        # handle
    ring = np.abs(np.hypot(X, (Z - 1.47) * 1.0) - 0.022) < 0.007; hole = np.maximum(hole, ring.astype(float))
    t = np.clip((0.66 - Z) / 0.54, 0, 1); half = 0.035 + 0.12 * t ** 0.75                            # bristle fan
    rsb = np.random.RandomState(5); tips = rsb.uniform(0.0, 0.05, 160); col_ = np.clip(((X + 0.2) / 0.4 * 160).astype(int), 0, 159)
    fan = (Z < 0.66) & (Z > 0.11 + tips[col_] + 0.01 * np.sin(X * 140)) & (np.abs(X) < half + 0.006 * np.sin(Z * 300)); hole = np.maximum(hole, fan.astype(float))
    bind = (Z > 0.6) & (Z < 0.7) & (np.abs(X) < 0.05); hole = np.maximum(hole, bind.astype(float))
    for zb in (0.52, 0.44):                                                                           # stitched bands across the fan
        hw = 0.035 + 0.12 * np.clip((0.66 - zb) / 0.54, 0, 1) ** 0.75
        hole = np.where((np.abs(Z - zb) < 0.007) & (np.abs(X) < hw), 0.55, hole)
    from PIL import Image, ImageFilter
    hole = np.array(Image.fromarray((hole * 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(3))) / 255.0
    halo = np.array(Image.fromarray((hole * 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(28))) / 255.0
    n = tnoise(1024, 1.6, 121)[:, :]; n = np.array(Image.fromarray((n * 255).astype(np.uint8)).resize((W, H))) / 255.0
    f = tnoise(1024, 0.7, 122, lo=30); f = np.array(Image.fromarray((f * 255).astype(np.uint8)).resize((W, H))) / 255.0
    # grime fades out towards the edges of the decal (irregular border)
    ex = np.minimum(X + 0.36, 0.36 - X) / 0.36; ez = np.minimum(Z / 0.25, (1.6 - Z) / 0.35)
    border = np.clip(np.minimum(ex * 2.2, ez) + 0.5 * (n - 0.5), 0, 1); border = sstep(0.05, 0.75, border)
    vs = tnoise(1024, 1.0, 123, lo=6); vs = np.array(Image.fromarray((vs * 255).astype(np.uint8)).resize((W // 6, H // 60))) / 255.0
    vs = np.array(Image.fromarray((vs * 255).astype(np.uint8)).resize((W, H), Image.BICUBIC)) / 255.0
    grime = (0.58 + 0.26 * (n - 0.5) * 2 + 0.10 * (f - 0.5) * 2 + 0.16 * (vs - 0.5) * 2) * border
    grime = grime * (1 + 0.25 * halo)                         # a slightly darker outline hugging the silhouette
    alpha = np.clip(grime * (1 - hole), 0, 1)
    col = np.stack([0.42 + 0.06 * f, 0.36 + 0.05 * f, 0.26 + 0.04 * f], -1) * (0.85 + 0.2 * n[..., None])
    return save(np.dstack([col, alpha]), "pu_ghost")

def wicker_png():
    if have("pu_enea"): return T("pu_enea")
    N = 512; nx, ny = 10, 26; y, x = np.mgrid[0:N, 0:N]
    xs = x / (N / nx); ys = y / (N / ny); ci = np.floor(xs); ri = np.floor(ys); fx = xs - ci - 0.5; fy = ys - ri - 0.5
    over = ((ci + ri) % 2 == 0)
    h = np.clip(np.cos(np.pi * fy) ** 0.7 * (0.62 + 0.38 * np.cos(2 * np.pi * fx) * np.where(over, 1, -1)), 0, 1)
    n = tnoise(N, 1.0, 131, lo=6); t = np.clip(h * 0.85 + 0.15 * n, 0, 1)[..., None]
    col = np.array([0.40, 0.28, 0.10]) * (1 - t) + np.array([0.86, 0.70, 0.36]) * t
    return save(col, "pu_enea")

def fabric_png(name, kind, c0, c1, n=8):
    if have(name): return T(name)
    N = 256; y, x = np.mgrid[0:N, 0:N] / N
    if kind == "stripes": m = ((x * n) % 1 < 0.5)
    elif kind == "check": m = (((x * n) % 1 < 0.5) ^ ((y * n) % 1 < 0.5))
    else: m = (np.hypot((x * n) % 1 - 0.5, (y * n) % 1 - 0.5) < 0.22)
    col = np.where(m[..., None], np.array(hexc(c1)[:3]) ** (1 / 2.2), np.array(hexc(c0)[:3]) ** (1 / 2.2))
    weave = 0.93 + 0.07 * np.sin(x * N * np.pi) * np.sin(y * N * np.pi)
    return save(col * weave[..., None], name)

def curtain_png():
    """lace / crochet curtain seen through the glass"""
    if have("pu_lace"): return T("pu_lace")
    N = 256; y, x = np.mgrid[0:N, 0:N] / N; u = (x * 4) % 1 - 0.5; v = (y * 4) % 1 - 0.5
    r = np.hypot(u, v); m = (np.abs(r - 0.3) < 0.05) | (r < 0.08) | (np.abs(np.abs(u) - np.abs(v)) < 0.03)
    col = np.where(m[..., None], np.array([0.95, 0.93, 0.86]), np.array([0.62, 0.56, 0.48]))
    fold = 0.75 + 0.25 * np.sin(x * 2 * np.pi * 3) ** 2
    return save(col * fold[..., None], "pu_lace")

# ================================================================= material builders
def _uvmap(nt, tile):
    N = nt.nodes.new
    uv = N("ShaderNodeUVMap"); mp = N("ShaderNodeMapping"); tx_ = tile if isinstance(tile, (tuple, list)) else (tile, tile)
    mp.inputs["Scale"].default_value = (1 / tx_[0], 1 / tx_[1], 1); nt.links.new(uv.outputs["UV"], mp.inputs["Vector"]); return mp.outputs["Vector"]

def _img(nt, path, vec, nc=False):
    tx = nt.nodes.new("ShaderNodeTexImage"); tx.image = bpy.data.images.load(path, check_existing=True)
    if nc: tx.image.colorspace_settings.name = "Non-Color"
    nt.links.new(vec, tx.inputs["Vector"]); return tx

def _grime(nt, col, amount, height, gcol=(0.42, 0.34, 0.24)):
    """darken a colour towards the ground (world z): splashes of dirt and damp at the foot of walls"""
    N = nt.nodes.new
    geo = N("ShaderNodeNewGeometry"); sp = N("ShaderNodeSeparateXYZ"); nt.links.new(geo.outputs["Position"], sp.inputs[0])
    nz = N("ShaderNodeTexNoise"); nz.inputs["Scale"].default_value = 2.5; nz.inputs["Detail"].default_value = 3; nt.links.new(geo.outputs["Position"], nz.inputs["Vector"])
    ad = N("ShaderNodeMath"); ad.operation = "MULTIPLY_ADD"; ad.inputs[1].default_value = height * 0.7; nt.links.new(nz.outputs["Fac"], ad.inputs[0]); nt.links.new(sp.outputs["Z"], ad.inputs[2])
    mr = N("ShaderNodeMapRange"); mr.inputs["From Min"].default_value = height * 0.25; mr.inputs["From Max"].default_value = height
    mr.inputs["To Min"].default_value = amount; mr.inputs["To Max"].default_value = 0.0; nt.links.new(ad.outputs[0], mr.inputs["Value"])
    mx = N("ShaderNodeMix"); mx.data_type = "RGBA"; mx.blend_type = "MULTIPLY"; nt.links.new(mr.outputs["Result"], mx.inputs["Factor"])
    nt.links.new(col, mx.inputs[6]); mx.inputs[7].default_value = gcol + (1,); return mx.outputs[2]

def _tint(nt, col, tint):
    mx = nt.nodes.new("ShaderNodeMix"); mx.data_type = "RGBA"; mx.blend_type = "MULTIPLY"; mx.inputs["Factor"].default_value = 1.0
    nt.links.new(col, mx.inputs[6]); mx.inputs[7].default_value = (hexc(tint) if isinstance(tint, str) else tuple(tint) + (1,)); return mx.outputs[2]

def _vary(nt, col, amt, scale):
    N = nt.nodes.new; tc = N("ShaderNodeTexCoord"); nz = N("ShaderNodeTexNoise"); nz.inputs["Scale"].default_value = scale; nz.inputs["Detail"].default_value = 3
    nt.links.new(tc.outputs["Object"], nz.inputs["Vector"])
    mr = N("ShaderNodeMapRange"); mr.inputs["From Min"].default_value = 0.3; mr.inputs["From Max"].default_value = 0.7; mr.inputs["To Min"].default_value = 1 - amt; mr.inputs["To Max"].default_value = 1 + amt
    nt.links.new(nz.outputs["Fac"], mr.inputs["Value"]); vm = N("ShaderNodeVectorMath"); vm.operation = "SCALE"; nt.links.new(col, vm.inputs[0]); nt.links.new(mr.outputs["Result"], vm.inputs["Scale"])
    return vm.outputs["Vector"]

def imat(name, col, h=None, tile=1.0, tint=None, rough=0.8, bstr=0.4, bdist=0.01, grime=0.0, grime_h=0.9, spec=0.4, vary=0.0, vscale=0.4, alpha=False, coat=0.0):
    """image material on the mesh UVs (metres / tile), optional tint, height bump, grime towards the ground, large-scale variation"""
    m, nt, out = bk._nodes(name); N = nt.nodes.new
    bs = N("ShaderNodeBsdfPrincipled"); bs.inputs["Roughness"].default_value = rough; bs.inputs["Specular IOR Level"].default_value = spec
    if coat: bs.inputs["Coat Weight"].default_value = coat
    vec = _uvmap(nt, tile); tx = _img(nt, col, vec); c = tx.outputs["Color"]
    if tint: c = _tint(nt, c, tint)
    if vary: c = _vary(nt, c, vary, vscale)
    if grime: c = _grime(nt, c, grime, grime_h)
    nt.links.new(c, bs.inputs["Base Color"])
    if alpha: nt.links.new(tx.outputs["Alpha"], bs.inputs["Alpha"])
    if h:
        th = _img(nt, h, vec, nc=True); bp = N("ShaderNodeBump"); bp.inputs["Strength"].default_value = bstr; bp.inputs["Distance"].default_value = bdist
        nt.links.new(th.outputs["Color"], bp.inputs["Height"]); nt.links.new(bp.outputs["Normal"], bs.inputs["Normal"])
    nt.links.new(bs.outputs["BSDF"], out.inputs["Surface"]); return m

def paintwood(name, paint, tile=1.0, rough=0.5, coat=0.0, grime=0.25):
    """painted planks with chipped paint showing the wood (texture pair from wood_png)"""
    pc, pm = wood_png(); m, nt, out = bk._nodes(name); N = nt.nodes.new
    bs = N("ShaderNodeBsdfPrincipled"); bs.inputs["Specular IOR Level"].default_value = 0.4
    if coat: bs.inputs["Coat Weight"].default_value = coat
    vec = _uvmap(nt, tile); tw = _img(nt, pc, vec); tm = _img(nt, pm, vec, nc=True)
    sp = N("ShaderNodeSeparateColor"); nt.links.new(tm.outputs["Color"], sp.inputs[0])
    pcol = N("ShaderNodeMix"); pcol.data_type = "RGBA"; pcol.blend_type = "MULTIPLY"; pcol.inputs["Factor"].default_value = 1.0
    pcol.inputs[6].default_value = hexc(paint) if isinstance(paint, str) else paint; nt.links.new(sp.outputs[2], pcol.inputs[7])
    cm = N("ShaderNodeMix"); cm.data_type = "RGBA"; nt.links.new(sp.outputs[0], cm.inputs["Factor"]); nt.links.new(tw.outputs["Color"], cm.inputs[6]); nt.links.new(pcol.outputs[2], cm.inputs[7])
    c = cm.outputs[2]
    if grime: c = _grime(nt, c, grime, 0.5)
    nt.links.new(c, bs.inputs["Base Color"])
    rr = N("ShaderNodeMapRange"); rr.inputs["To Min"].default_value = 0.8; rr.inputs["To Max"].default_value = rough; nt.links.new(sp.outputs[0], rr.inputs["Value"]); nt.links.new(rr.outputs["Result"], bs.inputs["Roughness"])
    bp = N("ShaderNodeBump"); bp.inputs["Strength"].default_value = 0.5; bp.inputs["Distance"].default_value = 0.006
    nt.links.new(sp.outputs[1], bp.inputs["Height"]); nt.links.new(bp.outputs["Normal"], bs.inputs["Normal"])
    nt.links.new(bs.outputs["BSDF"], out.inputs["Surface"]); return m

def terracotta(name, base="#c8582a", lichen=0.35):
    """roof tile clay: colour noise, dark soot streaks and yellow-orange lichen spots (procedural, object space)"""
    m, nt, out = bk._nodes(name); N = nt.nodes.new
    bs = N("ShaderNodeBsdfPrincipled"); bs.inputs["Roughness"].default_value = 0.78; bs.inputs["Specular IOR Level"].default_value = 0.35
    tc = N("ShaderNodeTexCoord"); geo = N("ShaderNodeNewGeometry")
    n1 = N("ShaderNodeTexNoise"); n1.inputs["Scale"].default_value = 3.0; n1.inputs["Detail"].default_value = 3; nt.links.new(geo.outputs["Position"], n1.inputs["Vector"])
    c1 = hexc(base); c2 = tuple(v * 0.62 for v in c1[:3]) + (1,)
    mr = N("ShaderNodeMapRange"); mr.inputs["From Min"].default_value = 0.3; mr.inputs["From Max"].default_value = 0.7; nt.links.new(n1.outputs["Fac"], mr.inputs["Value"])
    mx = N("ShaderNodeMix"); mx.data_type = "RGBA"; nt.links.new(mr.outputs["Result"], mx.inputs["Factor"]); mx.inputs[6].default_value = c1; mx.inputs[7].default_value = c2
    vo = N("ShaderNodeTexVoronoi"); vo.inputs["Scale"].default_value = 28.0; vo.inputs["Randomness"].default_value = 1.0; nt.links.new(geo.outputs["Position"], vo.inputs["Vector"])
    n2 = N("ShaderNodeTexNoise"); n2.inputs["Scale"].default_value = 1.2; n2.inputs["Detail"].default_value = 3; nt.links.new(geo.outputs["Position"], n2.inputs["Vector"])
    a1 = N("ShaderNodeMath"); a1.operation = "SUBTRACT"; nt.links.new(n2.outputs["Fac"], a1.inputs[0]); a1.inputs[1].default_value = 0.62 - lichen * 0.3
    a2 = N("ShaderNodeMath"); a2.operation = "MULTIPLY"; a2.inputs[1].default_value = 6.0; a2.use_clamp = True; nt.links.new(a1.outputs[0], a2.inputs[0])
    lt = N("ShaderNodeMath"); lt.operation = "LESS_THAN"; lt.inputs[1].default_value = 0.13; nt.links.new(vo.outputs["Distance"], lt.inputs[0])
    lm = N("ShaderNodeMath"); lm.operation = "MULTIPLY"; nt.links.new(lt.outputs[0], lm.inputs[0]); nt.links.new(a2.outputs[0], lm.inputs[1])
    mx2 = N("ShaderNodeMix"); mx2.data_type = "RGBA"; nt.links.new(lm.outputs[0], mx2.inputs["Factor"]); nt.links.new(mx.outputs[2], mx2.inputs[6]); mx2.inputs[7].default_value = hexc("#e3b33c")
    n3 = N("ShaderNodeTexNoise"); n3.inputs["Scale"].default_value = 6.0; n3.inputs["Detail"].default_value = 2
    sc = N("ShaderNodeVectorMath"); sc.operation = "MULTIPLY"; sc.inputs[1].default_value = (1.0, 1.0, 0.15); nt.links.new(geo.outputs["Position"], sc.inputs[0]); nt.links.new(sc.outputs[0], n3.inputs["Vector"])
    d3 = N("ShaderNodeMapRange"); d3.inputs["From Min"].default_value = 0.55; d3.inputs["From Max"].default_value = 0.75; d3.inputs["To Min"].default_value = 1.0; d3.inputs["To Max"].default_value = 0.55
    nt.links.new(n3.outputs["Fac"], d3.inputs["Value"])
    vm = N("ShaderNodeVectorMath"); vm.operation = "SCALE"; nt.links.new(mx2.outputs[2], vm.inputs[0]); nt.links.new(d3.outputs["Result"], vm.inputs["Scale"])
    nt.links.new(vm.outputs["Vector"], bs.inputs["Base Color"])
    n4 = N("ShaderNodeTexNoise"); n4.inputs["Scale"].default_value = 60.0; n4.inputs["Detail"].default_value = 1; nt.links.new(geo.outputs["Position"], n4.inputs["Vector"])
    bp = N("ShaderNodeBump"); bp.inputs["Strength"].default_value = 0.25; bp.inputs["Distance"].default_value = 0.004; nt.links.new(n4.outputs["Fac"], bp.inputs["Height"]); nt.links.new(bp.outputs["Normal"], bs.inputs["Normal"])
    nt.links.new(bs.outputs["BSDF"], out.inputs["Surface"]); return m

def glass(name, col="#cfe4f0", a=0.25):
    """window glass without reflection rays: transparency plus a Fresnel-weighted pale sky sheen (cheap, lets the sun in)"""
    m, nt, out = bk._nodes(name); N = nt.nodes.new
    em = N("ShaderNodeEmission"); em.inputs["Color"].default_value = hexc(col); em.inputs["Strength"].default_value = 0.9
    tr = N("ShaderNodeBsdfTransparent"); tr.inputs["Color"].default_value = (0.80, 0.84, 0.86, 1)
    fr = N("ShaderNodeLayerWeight"); fr.inputs["Blend"].default_value = 0.4
    ad = N("ShaderNodeMath"); ad.operation = "MULTIPLY_ADD"; ad.inputs[1].default_value = 0.7; ad.inputs[2].default_value = a * 0.6; ad.use_clamp = True; nt.links.new(fr.outputs["Fresnel"], ad.inputs[0])
    mx = N("ShaderNodeMixShader"); nt.links.new(ad.outputs[0], mx.inputs[0]); nt.links.new(tr.outputs[0], mx.inputs[1]); nt.links.new(em.outputs[0], mx.inputs[2])
    nt.links.new(mx.outputs[0], out.inputs["Surface"])
    try: m.cycles.emission_sampling = "NONE"
    except Exception: pass
    return m

def picado_mat(name, colr):
    m = imat(name, picado_png(), tile=1.0, tint=colr, rough=0.7, alpha=True, spec=0.2)
    nt = m.node_tree
    for n in nt.nodes:
        if n.type == "BSDF_PRINCIPLED":
            try: n.inputs["Transmission Weight"].default_value = 0.0
            except Exception: pass
    return m

def wire_png():
    """hexagonal chicken wire (alpha), tile 0.25 m"""
    if have("pu_wire"): return T("pu_wire")
    N = 512; y, x = np.mgrid[0:N, 0:N] / N * 6; r3 = math.sqrt(3)
    q = np.zeros((N, N)); 
    for (ox, oy) in ((0, 0), (0.5, r3 / 2)):
        u = (x - ox) % 1.0 - 0.5; v = ((y * r3 / 2 * 2 / r3) - oy) % r3 - r3 / 2
        d = np.maximum(np.abs(u), (np.abs(u) * 0.5 + np.abs(v) * r3 / 2))
        q = np.maximum(q, 1 - np.abs(d - 0.45) / 0.03)
    a = np.clip(q, 0, 1)
    return save(np.dstack([grey3(0.7 + 0.2 * a), a]), "pu_wire")
