# A Chicago neighbourhood tavern, 1945: red-and-cream checkered floor, emerald walls with a mustard frieze over dark
# mahogany wainscot, pressed-tin ceiling, polished counter with brass foot rail, brass beer taps, back bar with mirror,
# shelves of colourful bottles and a brass cash register, a big wooden cathedral radio with a glowing dial on the
# cornice, baseball and goat pictures, crossed bats, felt pennants, neon tube shapes, red/blue/yellow bunting, a blank
# hanging sign board over the counter, a street window and a door on the right wall, kegs, and a goat corner
# (straw bales, tin bucket, rope on a hook).  (Transformed from /home/user/empa/bar.py.)
# No characters, no logos, no text, no numbers.
# Z-up metres; room x -4.5..4.5, y -4..3, z 0..3.1. The counter runs along x at y 0.9..1.5; back wall at y = 3.
import bpy, bmesh, math, random, os, sys
import numpy as np
from mathutils import Vector
sys.path.insert(0, "/home/user/cabra")
import bk, kit
from bk import hexc
from kit import light, glass_mat, tplane
bk.TEX = "/home/user/cabra/tex/taberna"; os.makedirs(bk.TEX, exist_ok=True)      # this set's own texture folder (other sets build in parallel)

X0, X1, Y0, Y1, H = -4.5, 4.5, -4.0, 3.0, 3.1
CX0, CX1, CY0, CY1, CH = -3.4, 3.05, 0.9, 1.5, 1.08      # counter carcass; the top surface is CT
CT = CH + 0.045
RADIO_X, RADIO_Z0, RADIO_W, RADIO_HS, RADIO_HA = 1.0, 1.83, 0.58, 0.28, 0.38      # cathedral radio on the cornice: centre x, base z, width, side height, arch height
RADIO_Y0, RADIO_Y1 = 2.66, 2.96
SIGN_C = (-1.6, 0.9, 2.15); SIGN_W, SIGN_H = 0.9, 0.65                              # blank hanging sign board (outer size, frame included), faces -y
TAPS = (0.38, 0.56, 0.74, 0.92); TAP_Y = 1.36                                        # beer tap handles (x)
REG_X = -0.75                                                                        # brass cash register on the back bar (centre x)
PEND_X = (-2.7, -0.6, 0.4, 1.6, 2.6); PEND_Y = 1.2; PEND_Z = 2.45                    # pendant lamps: lowest point
DOOR = (-0.6, 0.4, 0.0, 2.2); WIN = (0.95, 2.35, 0.95, 2.4)                          # right wall (x = 4.5): y0, y1, z0, z1
STOOLS = (-3.1, -2.55, 2.5, 2.98); STOOL_Y = 0.42
GOAT = (3.2, -1.2)                                                                   # the goat corner: this spot stays free
RED, BLU, YEL, GRN, ORG, PNK, TEAL, PUR, CRM, MUS = "#e2241f", "#1450e0", "#fbd21a", "#17a84b", "#f5701a", "#ee4c96", "#0c9c8c", "#7a2fd0", "#f7e7c0", "#f2b61c"

# ---------------------------------------------------------------- textures (every name starts with cab_)
def fresh_tex():
    """bk.save_png caches by file name: drop this set's own textures (tex/taberna only) so that every build regenerates them"""
    for f in os.listdir(bk.TEX):
        if f.startswith("cab_") and f.endswith(".png"): os.remove(os.path.join(bk.TEX, f))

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

def floor_png():
    """red-and-cream checkered tiles (4 x 4 tiles per repeat), each tile with its own tone, thin warm joints"""
    N = 1024; n = 4; y, x = np.mgrid[0:N, 0:N]; c = N // n
    ix, iy = x // c, y // c; u, v = (x % c) / c - 0.5, (y % c) / c - 0.5
    red = np.array([0.82, 0.05, 0.06]); crm = np.array([1.0, 0.90, 0.62])
    col = np.where(((ix + iy) % 2 == 0)[..., None], red, crm)
    rs = np.random.RandomState(3); tone = (0.93 + 0.10 * rs.rand(n, n))[iy, ix][..., None]
    marb = bk.fbm(N, N, 5, seed=11, base=6)[..., None]
    col = col * tone * (0.94 + 0.10 * marb)
    r = np.maximum(np.abs(u), np.abs(v)); col = col * (1 - 0.10 * np.clip((r - 0.44) / 0.05, 0, 1))[..., None]
    col = np.where((r > 0.488)[..., None], np.array([0.50, 0.22, 0.10]), col)
    return bk.save_png(np.clip(col, 0, 1), "cab_floor")

def tin_png():
    """pressed-tin ceiling squares painted cream"""
    N = 512; y, x = np.mgrid[0:N, 0:N] / N; u, v = (x * 2) % 1 - 0.5, (y * 2) % 1 - 0.5
    r = np.hypot(u, v); d = np.maximum(np.abs(u), np.abs(v))
    h = 0.5 + 0.25 * np.cos(r * 2 * np.pi * 4) * (r < 0.36) + 0.3 * (d > 0.44) - 0.25 * ((d > 0.40) & (d <= 0.44))
    col = np.array([1.0, 0.90, 0.62]) * (0.80 + 0.22 * h)[..., None]
    return bk.save_png(np.clip(col, 0, 1), "cab_tin")

def gingham_png():
    N = 256; y, x = np.mgrid[0:N, 0:N]; k = ((x * 8 // N) % 2) + ((y * 8 // N) % 2)
    col = np.array([[1.0, 0.95, 0.84], [0.94, 0.40, 0.36], [0.84, 0.06, 0.08]])[k]
    return bk.save_png(col, "cab_gingham")

def dial_png():
    """the radio's lit dial: pale yellow centre to deep amber rim, tick marks on the upper arc (no numbers)"""
    N = 256; y, x = np.mgrid[0:N, 0:N] / (N - 1) * 2 - 1; y = -y; r = np.hypot(x, y); a = np.degrees(np.arctan2(y, x))
    t = np.clip(r, 0, 1)[..., None] ** 1.6; col = np.array([1.0, 0.84, 0.34]) * (1 - t) + np.array([0.96, 0.38, 0.03]) * t
    dark = np.array([0.42, 0.10, 0.02])
    tick = (r > 0.62) & (r < 0.86) & (a > 24) & (a < 156) & (np.abs(((a - 30) % 15) - 7.5) > 6.3)
    col = np.where((tick | (np.abs(r - 0.58) < 0.012) & (a > 20) & (a < 160))[..., None], dark, col)
    return bk.save_png(np.clip(col, 0, 1), "cab_dial")

def straw_png():
    from PIL import Image, ImageDraw
    rs = random.Random(5); N = 1024; im = Image.new("RGB", (N, N), (228, 150, 8)); d = ImageDraw.Draw(im)
    pal = [(255, 212, 50), (250, 188, 24), (255, 232, 100), (228, 148, 12), (242, 170, 20), (255, 220, 70), (204, 122, 8)]
    for k in range(9000):
        x, y = rs.uniform(-60, N), rs.uniform(0, N); L = rs.uniform(40, 200); a = rs.gauss(0, 0.16)
        d.line([(x, y), (x + L * math.cos(a), y + L * math.sin(a))], fill=rs.choice(pal), width=rs.choice([2, 3, 3, 4]))
    return pil_png(im, "cab_straw")

def street_png():
    """behind the window and the door glass: a sunny 1945 street - blue sky, brick shop fronts with striped awnings, a lamp, a car (no words)"""
    from PIL import Image, ImageDraw
    W, Hh = 2048, 1024; PX = 128; im = Image.new("RGB", (W, Hh)); d = ImageDraw.Draw(im); rs = random.Random(9)
    Z = lambda z: Hh - (z + 0.6) * PX
    for y in range(Hh):
        k = y / Hh; d.line([(0, y), (W, y)], fill=(int(70 + 150 * k), int(160 + 80 * k), 255))
    for (cx, cy, s) in [(300, 150, 90), (900, 90, 70), (1500, 190, 100), (1900, 80, 60)]:
        for (dx, dy, r) in [(0, 0, 1.0), (-0.9, 0.2, 0.7), (0.9, 0.25, 0.75), (0.2, -0.4, 0.7)]: d.ellipse([cx + dx * s - r * s, cy + dy * s - r * s * 0.6, cx + dx * s + r * s, cy + dy * s + r * s * 0.6], fill=(255, 252, 240))
    cols = [(196, 60, 38), (238, 180, 50), (40, 150, 140), (246, 224, 168), (214, 96, 70), (80, 130, 210), (226, 130, 40)]
    aw = [((220, 30, 30), (250, 245, 230)), ((30, 140, 70), (250, 245, 230)), ((240, 180, 30), (200, 40, 30)), ((40, 90, 200), (250, 245, 230))]
    x = -40; k = 0
    while x < W:
        w = rs.randint(250, 400); h = rs.choice([3.3, 3.3, 4.7, 3.5, 5.6]); c = cols[k % len(cols)]; top = Z(h)
        d.rectangle([x, top, x + w, Z(0)], fill=c); d.rectangle([x - 6, top - 14, x + w + 6, top + 10], fill=tuple(int(v * 0.7) for v in c))
        d.rectangle([x + 26, Z(2.3), x + w - 110, Z(0.5)], fill=(150, 214, 235)); d.rectangle([x + 26, Z(0.5), x + w - 110, Z(0)], fill=tuple(int(v * 0.6) for v in c))
        d.rectangle([x + w - 92, Z(2.1), x + w - 26, Z(0)], fill=tuple(int(v * 0.5) for v in c)); d.rectangle([x + w - 82, Z(1.95), x + w - 36, Z(1.1)], fill=(170, 224, 240))
        a0, a1 = aw[k % len(aw)]; n = 8
        for j in range(n): d.polygon([(x + 10 + j * (w - 20) / n, Z(3.0)), (x + 10 + (j + 1) * (w - 20) / n, Z(3.0)), (x - 6 + (j + 1) * (w + 12) / n, Z(2.35)), (x - 6 + j * (w + 12) / n, Z(2.35))], fill=a0 if j % 2 == 0 else a1)
        z = 3.5
        while z + 1.3 < h:
            for wx in range(x + 34, x + w - 70, 96): d.rectangle([wx - 6, Z(z + 1.16), wx + 58, Z(z - 0.06)], fill=(250, 240, 214)); d.rectangle([wx, Z(z + 1.1), wx + 52, Z(z)], fill=(110, 180, 226)); d.line([(wx + 26, Z(z + 1.1)), (wx + 26, Z(z))], fill=(250, 240, 214), width=4)
            z += 1.7
        x += w + rs.choice([0, 0, 60]); k += 1
    d.rectangle([0, Z(0), W, Hh], fill=(236, 206, 150)); d.rectangle([0, Z(-0.12), W, Z(-0.2)], fill=(190, 150, 96))
    for lx in (520, 1560):
        d.rectangle([lx - 7, Z(3.3), lx + 7, Z(0)], fill=(20, 110, 70)); d.ellipse([lx - 30, Z(3.8), lx + 30, Z(3.3)], fill=(255, 244, 190)); d.rectangle([lx - 20, Z(0.25), lx + 20, Z(0)], fill=(20, 110, 70))
    for (cx, c) in ((1060, (30, 70, 200)), (260, (214, 40, 36))):      # rounded sedans
        d.rounded_rectangle([cx - 270, Z(1.0), cx + 270, Z(0.25)], radius=60, fill=c); d.rounded_rectangle([cx - 150, Z(1.62), cx + 120, Z(0.8)], radius=70, fill=c)
        d.rounded_rectangle([cx - 120, Z(1.5), cx - 20, Z(1.02)], radius=24, fill=(170, 224, 240)); d.rounded_rectangle([cx, Z(1.5), cx + 96, Z(1.02)], radius=24, fill=(170, 224, 240))
        for wx in (cx - 170, cx + 170): d.ellipse([wx - 50, Z(0.78), wx + 50, Z(0.0)], fill=(24, 22, 26)); d.ellipse([wx - 24, Z(0.59), wx + 24, Z(0.19)], fill=(250, 240, 214))
    return pil_png(im, "cab_street")

def _goat(d, cx, cy, s, fill, flip=1):
    """a goat in profile, head to the right (flip=-1: to the left); fits x -0.78..0.88, y -0.92..0.84 (times s)"""
    P = lambda pts: [(cx + flip * a * s, cy + b * s) for a, b in pts]
    (a0, b0), (a1, b1) = P([(-0.62, -0.12), (0.34, 0.36)]); d.ellipse([min(a0, a1), b0, max(a0, a1), b1], fill=fill)
    d.polygon(P([(0.10, 0.02), (0.36, -0.46), (0.60, -0.34), (0.36, 0.22)]), fill=fill)
    d.polygon(P([(0.34, -0.56), (0.58, -0.56), (0.86, -0.26), (0.82, -0.16), (0.56, -0.20), (0.38, -0.30)]), fill=fill)
    wd = max(3, int(s * 0.075))
    d.line(P([(0.48, -0.54), (0.42, -0.76), (0.26, -0.90), (0.06, -0.88)]), fill=fill, width=wd, joint="curve")
    d.line(P([(0.40, -0.54), (0.30, -0.70), (0.14, -0.78), (-0.02, -0.72)]), fill=fill, width=wd, joint="curve")
    d.polygon(P([(0.40, -0.52), (0.16, -0.46), (0.36, -0.36)]), fill=fill)
    d.polygon(P([(0.64, -0.20), (0.76, -0.17), (0.68, 0.08)]), fill=fill)
    for x0 in (-0.52, -0.36, 0.08, 0.22): d.polygon(P([(x0, 0.2), (x0 + 0.11, 0.2), (x0 + 0.085, 0.84), (x0 + 0.015, 0.84)]), fill=fill)
    d.polygon(P([(-0.58, -0.02), (-0.78, -0.2), (-0.70, -0.25), (-0.5, -0.08)]), fill=fill)

def _goathead(d, cx, cy, s, fill, bg):
    P = lambda pts, m=1: [(cx + m * a * s, cy + b * s) for a, b in pts]
    wd = max(3, int(s * 0.11))
    for m in (-1, 1):
        d.line(P([(0.18, -0.34), (0.30, -0.68), (0.54, -0.90), (0.80, -0.86)], m), fill=fill, width=wd, joint="curve")
        d.polygon(P([(0.26, -0.22), (0.80, -0.36), (0.74, -0.12), (0.30, -0.02)], m), fill=fill)
    d.polygon(P([(-0.30, -0.38), (0.30, -0.38), (0.34, -0.05), (0.17, 0.5), (-0.17, 0.5), (-0.34, -0.05)]), fill=fill)
    d.polygon(P([(-0.1, 0.48), (0.1, 0.48), (0, 0.94)]), fill=fill)
    for m in (-1, 1): ex, ey = cx + m * 0.16 * s, cy - 0.08 * s; d.ellipse([ex - 0.05 * s, ey - 0.035 * s, ex + 0.05 * s, ey + 0.035 * s], fill=bg); nx, ny = cx + m * 0.06 * s, cy + 0.38 * s; d.ellipse([nx - 0.025 * s, ny - 0.03 * s, nx + 0.025 * s, ny + 0.03 * s], fill=bg)

def _ball(d, cx, cy, r):
    d.ellipse([cx - r, cy - r, cx + r, cy + r], fill=(252, 248, 236), outline=(60, 30, 20), width=max(2, int(r * 0.06)))
    w = max(2, int(r * 0.09))
    d.arc([cx - 1.55 * r, cy - 0.95 * r, cx - 0.42 * r, cy + 0.95 * r], -62, 62, fill=(214, 30, 30), width=w); d.arc([cx + 0.42 * r, cy - 0.95 * r, cx + 1.55 * r, cy + 0.95 * r], 118, 242, fill=(214, 30, 30), width=w)

def _bat(d, p0, p1, fill, grip):
    """p0 knob, p1 barrel end"""
    p0, p1 = np.array(p0, float), np.array(p1, float); L = np.linalg.norm(p1 - p0); u = (p1 - p0) / L; n = np.array([-u[1], u[0]])
    prof = [(0.0, 0.034), (0.025, 0.034), (0.03, 0.017), (0.42, 0.021), (0.74, 0.046), (0.96, 0.048), (1.0, 0.03)]
    d.polygon([tuple(p0 + u * t * L + n * w * L) for t, w in prof] + [tuple(p0 + u * t * L - n * w * L) for t, w in prof[::-1]], fill=fill)
    d.polygon([tuple(p0 + u * t * L + n * w * L) for t, w in prof[2:3] + [(0.2, 0.019)]] + [tuple(p0 + u * t * L - n * w * L) for t, w in [(0.2, 0.019)] + prof[2:3]], fill=grip)

def _pennant(d, x, y, L, w, c0, c1, c2):
    """felt pennant pointing right from its hoist at x"""
    d.polygon([(x, y - w / 2), (x + L, y), (x, y + w / 2)], fill=c0)
    k = 0.2; d.polygon([(x, y - w / 2), (x + L * k, y - w / 2 * (1 - k)), (x + L * k, y + w / 2 * (1 - k)), (x, y + w / 2)], fill=c1)
    r = w * 0.17; cx = x + L * 0.42; d.ellipse([cx - r, y - r, cx + r, y + r], fill=c2)

def photo_png(k):
    """framed pictures: baseball motifs (diamond, bats and ball, pennants, cap) and goats (no words, no crests, no faces)"""
    from PIL import Image, ImageDraw
    t = k % 9; land = t in (0, 2, 3, 5, 6, 8); W, Hh = (480, 340) if land else (340, 440); im = Image.new("RGB", (W, Hh)); d = ImageDraw.Draw(im)
    if t == 0:        # the diamond from above
        d.rectangle([0, 0, W, Hh], fill=(34, 160, 64))
        for a in range(0, 10, 2): d.rectangle([W * a / 10, 0, W * (a + 1) / 10, Hh], fill=(48, 182, 74))
        hm, fb, sb, tb = (W / 2, Hh * 0.9), (W * 0.76, Hh * 0.5), (W / 2, Hh * 0.12), (W * 0.24, Hh * 0.5)
        d.polygon([hm, (W * 0.99, Hh * 0.22), (W * 0.99, 0), (W * 0.01, 0), (W * 0.01, Hh * 0.22)], fill=(40, 172, 70))
        d.polygon([hm, fb, sb, tb], fill=(226, 150, 70)); d.polygon([(W / 2, Hh * 0.74), (W * 0.66, Hh * 0.5), (W / 2, Hh * 0.26), (W * 0.34, Hh * 0.5)], fill=(40, 172, 70))
        d.line([hm, (W * 1.0, Hh * 0.2)], fill=(252, 250, 240), width=5); d.line([hm, (0, Hh * 0.2)], fill=(252, 250, 240), width=5)
        d.ellipse([W / 2 - 22, Hh * 0.5 - 22, W / 2 + 22, Hh * 0.5 + 22], fill=(226, 150, 70))
        for (x, y) in (fb, sb, tb): d.regular_polygon((x, y, 13), 4, rotation=0, fill=(252, 250, 240))
        d.regular_polygon((hm[0], hm[1] - 6, 12), 5, rotation=180, fill=(252, 250, 240))
    elif t == 1:      # a goat on mustard, red sun
        d.rectangle([0, 0, W, Hh], fill=(246, 190, 36)); d.ellipse([W / 2 - 130, 60, W / 2 + 130, 320], fill=(226, 44, 34)); d.rectangle([0, Hh - 70, W, Hh], fill=(30, 140, 80))
        _goat(d, W / 2 - 6, Hh - 196, 150, (60, 26, 12))
    elif t == 2:      # crossed bats and a ball on blue
        d.rectangle([0, 0, W, Hh], fill=(22, 76, 214)); d.ellipse([W / 2 - 150, Hh / 2 - 150, W / 2 + 150, Hh / 2 + 150], fill=(36, 100, 236))
        _bat(d, (W * 0.2, Hh * 0.88), (W * 0.8, Hh * 0.12), (240, 190, 110), (150, 60, 30)); _bat(d, (W * 0.8, Hh * 0.88), (W * 0.2, Hh * 0.12), (250, 206, 130), (150, 60, 30))
        _ball(d, W / 2, Hh * 0.74, 44)
    elif t == 3:      # a red pennant on cream
        d.rectangle([0, 0, W, Hh], fill=(252, 232, 180)); d.rectangle([40, 30, 52, Hh - 30], fill=(120, 60, 24))
        _pennant(d, 52, Hh * 0.42, 380, 190, (226, 36, 30), (250, 200, 30), (250, 246, 232)); _ball(d, W * 0.76, Hh * 0.8, 34)
    elif t == 4:      # a goat's head on red
        d.rectangle([0, 0, W, Hh], fill=(214, 30, 30)); d.ellipse([W / 2 - 140, Hh / 2 - 150, W / 2 + 140, Hh / 2 + 130], fill=(250, 200, 30))
        _goathead(d, W / 2, Hh / 2 - 6, 150, (252, 240, 214), (60, 26, 12))
    elif t == 5:      # a ball on a sunburst
        d.rectangle([0, 0, W, Hh], fill=(250, 200, 30))
        for a in range(0, 24, 2): a0, a1 = a * math.pi / 12, (a + 1) * math.pi / 12; d.polygon([(W / 2, Hh / 2), (W / 2 + 600 * math.cos(a0), Hh / 2 + 600 * math.sin(a0)), (W / 2 + 600 * math.cos(a1), Hh / 2 + 600 * math.sin(a1))], fill=(240, 90, 24))
        _ball(d, W / 2, Hh / 2, 96)
    elif t == 6:      # a goat on a hill
        for y in range(Hh): kk = y / Hh; d.line([(0, y), (W, y)], fill=(int(60 + 120 * kk), int(150 + 80 * kk), 250))
        d.ellipse([W * 0.68, 30, W * 0.68 + 90, 120], fill=(255, 226, 70)); d.ellipse([-120, Hh * 0.62, W + 120, Hh * 1.9], fill=(40, 170, 70)); d.ellipse([W * 0.5, Hh * 0.78, W * 1.4, Hh * 1.6], fill=(28, 140, 60))
        _goat(d, W * 0.42, Hh * 0.47, 112, (252, 244, 226))
    elif t == 7:      # three pennants on navy
        d.rectangle([0, 0, W, Hh], fill=(20, 40, 140))
        for j, (c0, c1) in enumerate([((226, 36, 30), (250, 200, 30)), ((250, 200, 30), (226, 36, 30)), ((30, 170, 84), (250, 246, 232))]): _pennant(d, 40, 86 + j * 134, 270, 104, c0, c1, (250, 246, 232))
    else:             # a cap and a ball on teal
        d.rectangle([0, 0, W, Hh], fill=(14, 160, 150)); d.rectangle([0, Hh * 0.78, W, Hh], fill=(240, 190, 40))
        d.pieslice([W * 0.2, Hh * 0.2, W * 0.66, Hh * 1.2], 180, 360, fill=(226, 36, 30)); d.polygon([(W * 0.6, Hh * 0.7), (W * 0.9, Hh * 0.7), (W * 0.86, Hh * 0.62), (W * 0.62, Hh * 0.56)], fill=(20, 60, 190))
        d.ellipse([W * 0.43 - 12, Hh * 0.2 - 12, W * 0.43 + 12, Hh * 0.2 + 12], fill=(20, 60, 190)); d.line([(W * 0.43, Hh * 0.2), (W * 0.43, Hh * 0.7)], fill=(250, 246, 232), width=5)
        _ball(d, W * 0.8, Hh * 0.34, 40)
    return pil_png(im, f"cab_photo{k}")

# ---------------------------------------------------------------- pieces
_M = {}
def M(name, *a, **k):
    if name not in _M: _M[name] = bk.pbr(name, *a, **k)
    return _M[name]

def glow_img(name, path, s):
    """a lit face that shows its picture whatever the room light: emission only"""
    m, nt, out = bk._nodes(name); tx = nt.nodes.new("ShaderNodeTexImage"); tx.image = bpy.data.images.load(path, check_existing=True)
    em = nt.nodes.new("ShaderNodeEmission"); bk._link(nt, tx.outputs["Color"], em.inputs["Color"]); em.inputs["Strength"].default_value = s
    bk._link(nt, em.outputs[0], out.inputs["Surface"]); return m

def smooth(o):
    for p in o.data.polygons: p.use_smooth = True
    return o

def cone(C, name, loc, r1, r2, depth, mat, verts=24, cap=True):
    bpy.ops.mesh.primitive_cone_add(vertices=verts, radius1=r1, radius2=r2, depth=depth, location=loc, end_fill_type="NGON" if cap else "NOTHING")
    o = bpy.context.object; o.name = name; o.data.materials.append(mat); smooth(o)
    if C: bk.move(o, C)
    return o

def ball(C, name, loc, r, mat, scale=(1, 1, 1), seg=16, rings=10):
    bpy.ops.mesh.primitive_uv_sphere_add(segments=seg, ring_count=rings, radius=r, location=loc)
    o = bpy.context.object; o.name = name; o.scale = scale; o.data.materials.append(mat); smooth(o)
    if C: bk.move(o, C)
    return o

def torus(C, name, loc, R, r, mat, rot=(0, 0, 0), seg=24):
    bpy.ops.mesh.primitive_torus_add(major_radius=R, minor_radius=r, major_segments=seg, minor_segments=6, location=loc, rotation=rot)
    o = bpy.context.object; o.name = name; o.data.materials.append(mat); smooth(o)
    if C: bk.move(o, C)
    return o

def group(C, obs, name, loc=(0, 0, 0), rot=(0, 0, 0)):
    """join parts built around the world origin into one object (modifiers applied), then place it"""
    bpy.ops.object.select_all(action="DESELECT")
    for o in obs: o.select_set(True)
    bpy.context.view_layer.objects.active = obs[0]
    bpy.ops.object.convert(target="MESH"); bpy.ops.object.transform_apply(location=True, rotation=True, scale=True)
    o = bk.join(obs, name); o.rotation_mode = "XYZ"; o.location = loc; o.rotation_euler = rot; bk.move(o, C); return o

def arc(cx, cz, r, a0, a1, n=12):
    return [(cx + r * math.cos(math.radians(a0 + (a1 - a0) * k / n)), cz + r * math.sin(math.radians(a0 + (a1 - a0) * k / n))) for k in range(n + 1)]

def tube(C, name, pts, r, mat, closed=False, verts=8):
    """a bent tube through 3D points: cylinders with a ball at every joint, one object"""
    P = [Vector(p) for p in pts]
    if closed: P.append(P[0])
    obs = [bk.cyl(name, a, b, r, mat, verts, cap=False) for a, b in zip(P, P[1:]) if (b - a).length > 1e-5]
    obs += [ball(None, name, p, r, mat, seg=verts, rings=5) for p in (P[:-1] if closed else P)]
    return group(C, obs, name)

def bottle(C, x, y, z, h, r, mat, lab=None, cap=None):
    obs = [bk.cyl("btl", (x, y, z), (x, y, z + h * 0.62), r, mat, 12), bk.cyl("btln", (x, y, z + h * 0.62), (x, y, z + h * 0.78), r * 0.72, mat, 12),
           bk.cyl("btlk", (x, y, z + h * 0.78), (x, y, z + h), r * 0.36, mat, 10)]
    for o in obs: bk.move(o, C)
    if lab: bk.move(bk.cyl("lbl", (x, y, z + h * 0.18), (x, y, z + h * 0.5), r * 1.04, lab, 12, cap=False), C)
    if cap: bk.move(bk.cyl("cap", (x, y, z + h), (x, y, z + h + 0.012), r * 0.4, cap, 10), C)

def mug(C, x, y, z, m_glass, beer=None, head=None, full=0.86):
    """a glass beer mug with a handle (towards +x)"""
    bk.move(bk.cyl("mugglass", (x, y, z), (x, y, z + 0.14), 0.043, m_glass, 16, cap=False), C); bk.move(bk.cyl("mugfoot", (x, y, z), (x, y, z + 0.012), 0.043, m_glass, 16), C)
    torus(C, "mughandle", (x + 0.05, y, z + 0.072), 0.036, 0.008, m_glass, (math.pi / 2, 0, 0), 16)
    if beer:
        hb = 0.125 * full; bk.move(bk.cyl("mugbeer", (x, y, z + 0.013), (x, y, z + 0.013 + hb), 0.039, beer, 16), C)
        if head: bk.move(bk.cyl("mughead", (x, y, z + 0.013 + hb), (x, y, z + 0.03 + hb), 0.04, head, 16), C)

def stool(C, x, y, m_seat, m_metal):
    """soda-fountain stool: brass pedestal, foot ring, round red padded seat"""
    obs = [bk.cyl("st", (0, 0, 0), (0, 0, 0.03), 0.2, m_metal, 28), cone(None, "st", (0, 0, 0.06), 0.19, 0.045, 0.06, m_metal, 28), bk.cyl("st", (0, 0, 0.03), (0, 0, 0.71), 0.032, m_metal, 14),
           torus(None, "st", (0, 0, 0.3), 0.17, 0.012, m_metal), bk.cyl("st", (0, 0, 0.7), (0, 0, 0.725), 0.165, m_metal, 28)]
    for a in (0.5, 2.6, 4.7): obs.append(bk.cyl("st", (0, 0, 0.3), (0.17 * math.cos(a), 0.17 * math.sin(a), 0.3), 0.009, m_metal, 6))
    group(C, obs, "stool", (x, y, 0))
    bk.move(bk.cyl("stseat", (x, y, 0.725), (x, y, 0.795), 0.18, m_seat, 28), C); ball(C, "stpad", (x, y, 0.795), 0.176, m_seat, (1, 1, 0.2), 28, 8)
    bk.move(bk.cyl("stband", (x, y, 0.73), (x, y, 0.752), 0.184, m_metal, 28, cap=False), C)

def table(C, x, y, m_top, m_iron, m_brass):
    bk.move(bk.cyl("ttop", (x, y, 0.72), (x, y, 0.755), 0.36, m_top, 32), C); bk.move(bk.cyl("trim", (x, y, 0.705), (x, y, 0.72), 0.367, m_brass, 32), C)
    bk.move(bk.cyl("tpole", (x, y, 0.03), (x, y, 0.71), 0.04, m_iron, 12), C); bk.move(bk.cyl("tbase", (x, y, 0), (x, y, 0.035), 0.24, m_iron, 24), C)

def chair(C, x, y, yaw, m_wood, m_seat):
    obs = [bk.box("chseat", -0.2, -0.2, 0.43, 0.2, 0.2, 0.49, m_seat, bevel=0.015)]
    for (lx, ly) in [(-0.17, -0.17), (0.17, -0.17)]: obs.append(bk.cyl("chleg", (lx, ly, 0), (lx, ly, 0.43), 0.018, m_wood, 8))
    for (lx, ly) in [(-0.17, 0.17), (0.17, 0.17)]: obs.append(bk.cyl("chleg", (lx, ly, 0), (lx, ly + 0.03, 0.92), 0.018, m_wood, 8))
    obs.append(bk.box("chback", -0.18, 0.17, 0.64, 0.18, 0.205, 0.9, m_seat, bevel=0.012))
    group(C, obs, "chair", (x, y, 0), (0, 0, yaw))

def strip_mesh(C, name, quads, mat):
    """quads: list of (4 points, 4 uvs)"""
    bm = bmesh.new(); uv = bm.loops.layers.uv.new()
    for (pts, uvs) in quads:
        f = bm.faces.new([bm.verts.new(p) for p in pts])
        for l, c in zip(f.loops, uvs): l[uv].uv = c
    o = bk.obj_from_bm(name, bm, mat); bk.move(o, C); return o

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

def felt(C, org, U, Nn, s, z, L, w, mat, mat2, mat3):
    """a felt ball-park pennant pinned flat on a wall: hoist at s, pointing along U (L may be negative), a band at the hoist and a dot"""
    org, U, Nn = Vector(org), Vector(U), Vector(Nn)
    P = lambda ss, zz, off=0.012: org + U * ss + Nn * off + Vector((0, 0, zz))
    bm = bmesh.new(); k = 0.2
    f = bm.faces.new([bm.verts.new(P(s, z - w / 2)), bm.verts.new(P(s + L, z)), bm.verts.new(P(s, z + w / 2))]); f.material_index = 0
    f = bm.faces.new([bm.verts.new(P(s, z - w / 2, 0.014)), bm.verts.new(P(s + L * k, z - w / 2 * (1 - k), 0.014)), bm.verts.new(P(s + L * k, z + w / 2 * (1 - k), 0.014)), bm.verts.new(P(s, z + w / 2, 0.014))]); f.material_index = 1
    r = w * 0.17; c = s + L * 0.42
    f = bm.faces.new([bm.verts.new(P(c + r * math.cos(a * math.pi / 8), z + r * math.sin(a * math.pi / 8), 0.014)) for a in range(16)]); f.material_index = 2
    o = bk.obj_from_bm("felt", bm); bk.move(o, C)
    for mm in (mat, mat2, mat3): o.data.materials.append(mm)

def disc(C, name, c, r, mat, n=40):
    """a disc in the XZ plane (facing -y) with the whole texture mapped on it"""
    bm = bmesh.new(); uv = bm.loops.layers.uv.new(); an = [2 * math.pi * k / n for k in range(n)]
    f = bm.faces.new([bm.verts.new((c[0] + r * math.cos(a), c[1], c[2] + r * math.sin(a))) for a in an])
    for l, a in zip(f.loops, an): l[uv].uv = (0.5 + 0.5 * math.cos(a), 0.5 + 0.5 * math.sin(a))
    o = bk.obj_from_bm(name, bm, mat); bk.move(o, C); return o

def arch_profile(w, hs, ha, n=14):
    """pointed (gothic) arch: straight sides up to hs, two arcs meeting at hs + ha; points (x, z) counter-clockwise from the bottom left"""
    c = (ha * ha - w * w / 4) / w; r = w / 2 + c; a1 = math.acos(c / r)
    pts = [(-w / 2, 0.0), (w / 2, 0.0)]
    pts += [(-c + r * math.cos(a1 * k / n), hs + r * math.sin(a1 * k / n)) for k in range(n + 1)]
    pts += [(c + r * math.cos(math.pi - a1 + a1 * k / n), hs + r * math.sin(math.pi - a1 + a1 * k / n)) for k in range(1, n + 1)]
    return pts

def prism(C, name, prof, y0, y1, mat, mat_front=None, x=0.0, z=0.0):
    """extrude an (x, z) outline from y0 (front, facing -y) to y1; the front face may take its own material"""
    bm = bmesh.new(); n = len(prof)
    fr = [bm.verts.new((x + a, y0, z + b)) for a, b in prof]; bkv = [bm.verts.new((x + a, y1, z + b)) for a, b in prof]
    f0 = bm.faces.new(fr); bm.faces.new(bkv[::-1])
    for i in range(n): bm.faces.new([fr[i], bkv[i], bkv[(i + 1) % n], fr[(i + 1) % n]])
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:])
    if mat_front: f0.material_index = 1
    o = bk.obj_from_bm(name, bm, mat)
    if mat_front: o.data.materials.append(mat_front)
    if C: bk.move(o, C)
    return o

def build(sc):
    random.seed(11); fresh_tex()
    C = bk.collection("taberna")
    B = lambda *a, **k: bk.move(bk.box(*a, **k), C)
    CY = lambda *a, **k: bk.move(bk.cyl(*a, **k), C)
    m_floor = bk.imgmat("checkfloor", floor_png(), rough=0.32, bump=0.02, spec=0.5)
    m_wall = M("wallemerald", "#0aa25a", rough=0.7, noise=0.10, nscale=1.6, bump=0.05, bscale=90, base2="#08924e")
    m_frieze = M("wallmustard", "#f4b414", rough=0.7, noise=0.10, nscale=1.6, bump=0.05, bscale=90, base2="#e8a40c")
    m_panel = bk.imgmat("dadopanel", panel_png("cab_panel", (0.62, 0.22, 0.07), (0.38, 0.12, 0.04)), rough=0.3, bump=0.04, spec=0.6)
    m_ceil = bk.imgmat("tinceil", tin_png(), rough=0.6, bump=0.25, spec=0.4)
    m_wood = bk.imgmat("barwood", wood_png("cab_woodamber", (0.86, 0.42, 0.06), (0.60, 0.25, 0.03)), rough=0.3, bump=0.02, spec=0.6)
    m_woodR = bk.imgmat("barwoodR", wood_png("cab_woodred", (0.66, 0.20, 0.07), (0.46, 0.12, 0.04), seed=5), rough=0.16, bump=0.01, spec=0.7)
    m_woodD = bk.imgmat("barwoodD", wood_png("cab_wooddark", (0.46, 0.18, 0.06), (0.26, 0.09, 0.03), seed=9), rough=0.34, spec=0.6)
    m_frame = bk.imgmat("framewood", wood_png("cab_woodframe", (0.66, 0.20, 0.07), (0.46, 0.12, 0.04), seed=6), rough=0.6, bump=0.01, spec=0.2)
    m_walnut = M("walnut", "#b05a1c", rough=0.28, noise=0.5, nscale=5, bump=0.03, bscale=60, coat=0.5, base2="#7a3a10")
    m_walnutD = M("walnutdark", "#6a2c0c", rough=0.3, noise=0.3, nscale=6, bump=0.03, coat=0.5, base2="#4a1c08")
    m_brass = M("barbrass", "#f0b83a", rough=0.2, metal=1.0, noise=0.1, emis="#f0a020", emis_s=0.12)
    m_brassR = M("regbrass", "#e6aa30", rough=0.24, metal=1.0, noise=0.2, nscale=30, bump=0.12, bscale=90)
    m_chrome = M("chrome", "#e0d8c8", rough=0.12, metal=1.0, noise=0.05)
    m_tin = M("tinplate", "#d6dde2", rough=0.24, metal=1.0, noise=0.15, nscale=14, bump=0.04, bscale=30)
    m_iron = M("castiron", "#2a1a14", rough=0.5, metal=0.7, noise=0.2)
    m_black = M("blackp", "#1a1210", rough=0.35, coat=0.3)
    m_white = M("whitep", "#f6efd8", rough=0.5, noise=0.05)
    m_cream = M("creampaint", CRM, rough=0.6, noise=0.04, nscale=3, bump=0.02)
    m_mirror = M("mirror", "#e6d2b0", rough=0.07, metal=1.0, noise=0.0, bump=0.0)
    m_glass = glass_mat("barglass")
    vel = lambda n, c: M(n, c, rough=0.85, noise=0.18, nscale=30, bump=0.25, bscale=200)
    m_velR = vel("velvetred", "#c8161e"); m_velM = vel("velvetmustard", "#f0a80c")
    m_leather = M("redleather", "#d2141a", rough=0.32, noise=0.12, nscale=12, bump=0.08, bscale=70, coat=0.4, base2="#b00e16")
    solid = lambda c, **k: M("col" + c, c, **{**dict(rough=0.45, noise=0.06, bump=0.0), **k})
    def neon(c, s=2.0):
        if "neon" + c not in _M: _M["neon" + c] = bk.emit("neonglow" + c, c, s)
        return _M["neon" + c]
    T = 0.14
    OB, UB, NB = (0, Y1, 0), (1, 0, 0), (0, -1, 0); OL, UL, NL = (X0, 0, 0), (0, 1, 0), (1, 0, 0); OR_, UR, NR = (X1, 0, 0), (0, 1, 0), (-1, 0, 0)
    # ------------- shell
    tplane("floor", X1 - X0, Y1 - Y0, (0, (Y0 + Y1) / 2, 0), (0, 0, 0), m_floor, C, reps=((X1 - X0) / 1.2, (Y1 - Y0) / 1.2))
    tplane("ceiling", X1 - X0, Y1 - Y0, (0, (Y0 + Y1) / 2, H), (math.pi, 0, 0), m_ceil, C, reps=((X1 - X0) / 1.2, (Y1 - Y0) / 1.2))
    for x in (-3.6, -1.8, 0.0, 1.8, 3.6): B("beam", x - 0.07, Y0, H - 0.14, x + 0.07, Y1, H, m_woodR)
    def wall(name, a, b): B(name, *a, *b, m_wall)
    wall("wb", (X0, Y1, 0), (X1, Y1 + T, H)); wall("wl", (X0 - T, Y0, 0), (X0, Y1, H)); wall("wf", (X0 - T, Y0 - T, 0), (X1 + T, Y0, H))
    # right wall (x = 4.5): the street door (y -0.6..0.4, z 0..2.2) and the street window (y 0.95..2.35, z 0.95..2.4)
    (d0, d1, _, dz1), (w0, w1, wz0, wz1) = DOOR, WIN
    for i, (a, b) in enumerate([(Y0, d0), (d1, w0), (w1, Y1)]): wall(f"wr{i}", (X1, a, 0), (X1 + T, b, H))
    wall("wrdh", (X1, d0, dz1), (X1 + T, d1, H)); wall("wrws", (X1, w0, 0), (X1 + T, w1, wz0)); wall("wrwh", (X1, w0, wz1), (X1 + T, w1, H))
    # dark mahogany wainscot (1.15 m) with a rail and a skirting, emerald paint above, picture rail, mustard frieze
    D = 1.15; FZ = 2.72
    def dado(p0, p1, z1=D): kit.wallplane(C, "dado", p0, p1, 0, z1, m_panel, 1 / 1.2)
    dado((X0, Y1 - 0.006), (X1, Y1 - 0.006)); dado((X0 + 0.006, Y0), (X0 + 0.006, Y1)); dado((X1, Y0 + 0.006), (X0, Y0 + 0.006))
    dado((X1 - 0.006, Y1), (X1 - 0.006, w1 + 0.06)); dado((X1 - 0.006, w0 - 0.06), (X1 - 0.006, d1 + 0.07)); dado((X1 - 0.006, d0 - 0.07), (X1 - 0.006, Y0)); dado((X1 - 0.006, w1 + 0.06), (X1 - 0.006, w0 - 0.06), wz0 - 0.05)
    for (p0, p1) in [((X0, Y1 - 0.004), (X1, Y1 - 0.004)), ((X0 + 0.004, Y0), (X0 + 0.004, Y1)), ((X1 - 0.004, Y1), (X1 - 0.004, Y0)), ((X1, Y0 + 0.004), (X0, Y0 + 0.004))]:
        kit.wallplane(C, "frieze", p0, p1, FZ, H, m_frieze)
    for (z0, z1, dp, mt) in ((D, D + 0.07, 0.05, m_woodD), (0, 0.12, 0.03, m_woodD), (FZ - 0.06, FZ, 0.035, m_woodR)):
        B("rail", X0, Y1 - dp, z0, X1, Y1, z1, mt); B("rail", X0, Y0, z0, X0 + dp, Y1, z1, mt); B("rail", X0, Y0, z0, X1, Y0 + dp, z1, mt)
        segs = [(Y0, Y1)] if z0 > 2 else ([(Y0, d0 - 0.07), (d1 + 0.07, w0 - 0.06), (w1 + 0.06, Y1)] if z0 > 1 else [(Y0, d0 - 0.07), (d1 + 0.07, Y1)])
        for (a, b) in segs: B("rail", X1 - dp, a, z0, X1, b, z1, mt)
    # the street behind the right wall: a sunny backdrop, pavement, daylight through the window and the door glass
    out = tplane("outside", 16, 8, (X1 + 5.0, 0.6, 3.4), (math.pi / 2, 0, -math.pi / 2), bk.imgmat("streetglow", street_png(), emis_s=1.25, rough=1.0), C); out.visible_shadow = False
    bk.move(bk.plane("pavement", 8, 18, (X1 + 4, 0.6, -0.02), mat=M("pavement", "#e8c890", rough=0.8, noise=0.2)), C)
    # window: mahogany frame, a mullion and a transom bar, sill, a red gingham cafe curtain on a brass rod, a geranium
    for (p, q) in [((w0 - 0.06, wz0 - 0.04), (w0 + 0.012, wz1 + 0.06)), ((w1 - 0.012, wz0 - 0.04), (w1 + 0.06, wz1 + 0.06)), ((w0 + 0.012, wz1 - 0.012), (w1 - 0.012, wz1 + 0.06)), ((w0 + 0.012, wz0 - 0.04), (w1 - 0.012, wz0 + 0.012))]:
        B("wframe", X1 - 0.03, p[0], p[1], X1 + T + 0.01, q[0], q[1], m_frame, bevel=0.006)
    wm = (w0 + w1) / 2; B("wmullion", X1 + 0.0, wm - 0.022, wz0, X1 + 0.05, wm + 0.022, wz1, m_frame); B("wtransom", X1 + 0.0, w0, 1.93, X1 + 0.05, w1, 1.97, m_frame)
    B("wsill", X1 - 0.19, w0 - 0.1, wz0 - 0.05, X1 - 0.0, w1 + 0.1, wz0, m_woodR, bevel=0.008)
    tplane("wglass", w1 - w0, wz1 - wz0, (X1 + 0.055, wm, (wz0 + wz1) / 2), (math.pi / 2, 0, -math.pi / 2), m_glass, C)
    CY("currod", (X1 - 0.05, w0 - 0.04, 1.64), (X1 - 0.05, w1 + 0.04, 1.64), 0.009, m_brass, 8)
    for yy in (w0 - 0.04, w1 + 0.04): ball(C, "currodend", (X1 - 0.05, yy, 1.64), 0.018, m_brass, seg=10, rings=6)
    m_ging = bk.imgmat("gingham", gingham_png(), rough=0.9, bump=0.05); q = []; n = 56
    for k in range(n):
        ya, yb = w0 + (w1 - w0) * k / n, w0 + (w1 - w0) * (k + 1) / n; xa, xb = X1 - 0.05 + 0.014 * math.sin(k * 0.9), X1 - 0.05 + 0.014 * math.sin((k + 1) * 0.9)
        q.append(([(xa, ya, wz0 + 0.03), (xb, yb, wz0 + 0.03), (xb, yb, 1.645), (xa, ya, 1.645)], [(k / n * 9, 0), ((k + 1) / n * 9, 0), ((k + 1) / n * 9, 4), (k / n * 9, 4)]))
    strip_mesh(C, "curtain", q, m_ging)
    cone(C, "flowerpot", (X1 - 0.13, 1.22, wz0 + 0.045), 0.032, 0.045, 0.09, solid("#d85a20", rough=0.7), 16); ball(C, "geranium", (X1 - 0.13, 1.22, wz0 + 0.13), 0.055, M("leaves", "#18a040", rough=0.6, noise=0.4, nscale=40, base2="#0c7a2c"), (1, 1, 0.8), 12, 8)
    for k in range(7): a = k * 0.9; ball(C, "bloom", (X1 - 0.13 + 0.04 * math.cos(a), 1.22 + 0.04 * math.sin(a), wz0 + 0.165 + 0.012 * (k % 3)), 0.02, solid(RED if k % 2 else PNK, rough=0.6), seg=8, rings=5)
    # door: red painted leaf with a glazed top (cross bars), brass handle, push plate and kick plate, a brass bell on a spring
    for (p, q) in [((d0 - 0.07, 0), (d0 + 0.008, dz1 + 0.07)), ((d1 - 0.008, 0), (d1 + 0.07, dz1 + 0.07)), ((d0 + 0.008, dz1 - 0.008), (d1 - 0.008, dz1 + 0.07))]: B("dframe", X1 - 0.03, p[0], p[1], X1 + T + 0.01, q[0], q[1], m_frame, bevel=0.006)
    m_door = M("doorred", "#d01818", rough=0.5, noise=0.06, coat=0.15, bump=0.0)
    for (p, q) in [((d0 + 0.01, 0.02), (d0 + 0.15, dz1 - 0.01)), ((d1 - 0.15, 0.02), (d1 - 0.01, dz1 - 0.01)), ((d0 + 0.15, 0.02), (d1 - 0.15, 1.05)), ((d0 + 0.15, dz1 - 0.16), (d1 - 0.15, dz1 - 0.01))]:
        B("doorleaf", X1 + 0.0, p[0], p[1], X1 + 0.045, q[0], q[1], m_door, bevel=0.005)
    B("doorpanel", X1 - 0.008, d0 + 0.22, 0.3, X1 + 0.01, d1 - 0.22, 0.95, M("doorred2", "#b01010", rough=0.5, coat=0.15, noise=0.06, bump=0.0), bevel=0.01)
    dm = (d0 + d1) / 2; B("doorbar", X1 + 0.008, dm - 0.015, 1.05, X1 + 0.04, dm + 0.015, dz1 - 0.16, m_door); B("doorbar", X1 + 0.008, d0 + 0.15, 1.53, X1 + 0.04, d1 - 0.15, 1.56, m_door)
    tplane("doorglass", d1 - d0 - 0.3, dz1 - 1.21, (X1 + 0.024, dm, (1.05 + dz1 - 0.16) / 2), (math.pi / 2, 0, -math.pi / 2), m_glass, C)
    B("threshold", X1 - 0.02, d0, 0, X1 + T, d1, 0.02, m_brass, bevel=0.004)
    B("kickplate", X1 - 0.004, d0 + 0.05, 0.05, X1 + 0.0, d1 - 0.05, 0.24, m_brass); B("pushplate", X1 - 0.004, d0 + 0.04, 1.0, X1 + 0.0, d0 + 0.13, 1.3, m_brass)
    CY("doorhandle", (X1 - 0.05, d0 + 0.085, 1.02), (X1 - 0.05, d0 + 0.085, 1.28), 0.012, m_brass, 8)
    for zz in (1.04, 1.26): CY("doorhandlearm", (X1 - 0.05, d0 + 0.085, zz), (X1, d0 + 0.085, zz), 0.008, m_brass, 6)
    CY("bellarm", (X1 - 0.0, dm + 0.2, dz1 + 0.2), (X1 - 0.16, dm + 0.2, dz1 + 0.16), 0.006, m_brass, 6); cone(C, "doorbell", (X1 - 0.16, dm + 0.2, dz1 + 0.11), 0.05, 0.015, 0.08, m_brass, 16)
    # ------------- the counter: x -3.4..3.05, y 0.9..1.5, top surface at CT (1.125)
    B("counter", CX0, CY0 + 0.05, 0.1, CX1, CY1, CH, m_woodD)
    B("plinth", CX0, CY0 + 0.1, 0, CX1, CY1, 0.1, m_black)
    B("ctop", CX0 - 0.06, CY0 - 0.06, CH, CX1 + 0.06, CY1 + 0.04, CT, m_woodR, bevel=0.012)
    CY("ctoprail", (CX0 - 0.06, CY0 - 0.068, CH + 0.022), (CX1 + 0.06, CY0 - 0.068, CH + 0.022), 0.014, m_brass, 10)
    npan = 9; pw = (CX1 - CX0 - 0.1) / npan
    for k in range(npan):       # raised front panels, a padded red band with brass studs under the top
        x = CX0 + 0.05 + k * pw
        B("panel", x + 0.03, CY0 + 0.02, 0.18, x + pw - 0.03, CY0 + 0.06, CH - 0.2, m_woodR, bevel=0.012)
        B("panelin", x + 0.09, CY0 + 0.004, 0.25, x + pw - 0.09, CY0 + 0.03, CH - 0.27, m_wood, bevel=0.012)
    B("padband", CX0, CY0 + 0.02, CH - 0.165, CX1, CY0 + 0.06, CH - 0.035, m_leather, bevel=0.014)
    for x in np.arange(CX0 + 0.12, CX1, 0.2): ball(C, "stud", (x, CY0 + 0.02, CH - 0.1), 0.012, m_brass, seg=8, rings=5)
    for xe in (CX0 - 0.03, CX1): B("endpanel", xe, CY0 + 0.05, 0.1, xe + 0.03, CY1, CH, m_woodR)
    CY("footrail", (CX0 + 0.1, CY0 - 0.11, 0.2), (CX1 - 0.05, CY0 - 0.11, 0.2), 0.022, m_brass, 12)
    for x in np.arange(CX0 + 0.3, CX1, 1.07):
        CY("railarm", (x, CY0 - 0.11, 0.2), (x, CY0 + 0.05, 0.2), 0.012, m_brass, 8); CY("railleg", (x, CY0 - 0.11, 0), (x, CY0 - 0.11, 0.2), 0.012, m_brass, 8)
    for xg in (CX0 + 0.02, CX1 + 0.0): B("bargate", xg, CY1, 0.12, xg + 0.05, 2.44, 1.0, m_wood, bevel=0.008)       # low gates at both ends
    for x in STOOLS: stool(C, x, STOOL_Y, m_leather, m_brass)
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
    lm_ = [M(f"lab{i}", c, rough=0.6, noise=0.05, bump=0.0) for i, c in enumerate(["#f6efd6", "#e2241f", "#fbd21a", "#16307a", "#f4f1ea", "#17a84b", "#f5701a", "#f7e7c0"])]
    cap_ = M("capgold", "#d9b03c", rough=0.3, metal=1.0)
    for si, z in enumerate((1.18, 1.47)):
        B("shelf", BX0 + 0.07, Y1 - 0.25, z - 0.025, BX1 - 0.07, Y1 - 0.02, z, m_woodR)
        B("shelfedge", BX0 + 0.07, Y1 - 0.256, z - 0.025, BX1 - 0.07, Y1 - 0.25, z, m_brass)
        x = BX0 + 0.16
        while x < BX1 - 0.14:
            if any(abs(x - p) < 0.1 for p in (-1.685, -0.085, 1.895)): x += 0.1; continue
            if si == 0 and 2.0 < x < 2.75:       # tumblers
                CY("sglass", (x + 0.035, Y1 - 0.13, z), (x + 0.035, Y1 - 0.13, z + 0.11), 0.034, m_glass, 12, cap=False); CY("sglass", (x + 0.035, Y1 - 0.2, z), (x + 0.035, Y1 - 0.2, z + 0.11), 0.034, m_glass, 12, cap=False); x += 0.085; continue
            r = random.uniform(0.034, 0.044); h = random.uniform(0.21, 0.265); k = random.randrange(len(bm_))
            bottle(C, x + r, Y1 - 0.14 + random.uniform(-0.03, 0.03), z, h, r, bm_[k], random.choice(lm_), cap_ if random.random() < 0.6 else None)
            x += r * 2 + random.uniform(0.012, 0.045)
    for x in np.arange(BX0 + 0.35, BX1, 0.56): light(C, "undercornice", "SPOT", (x, 2.68, 1.76), 8, (1.0, 0.86, 0.64), 0.03, spot=(120, 0.7), look=(x, Y1 - 0.1, 1.1))
    # on the back counter: the brass cash register, rows of glasses, spirit bottles, a bowl of lemons, a seltzer siphon
    rg = [bk.box("rg", -0.23, 0.0, 0, 0.23, 0.30, 0.09, m_woodD, bevel=0.006), bk.box("rg", -0.2, -0.008, 0.015, 0.2, 0.004, 0.075, m_woodR, bevel=0.004), bk.cyl("rg", (-0.05, -0.02, 0.045), (0.05, -0.02, 0.045), 0.008, m_brass, 8),
          bk.box("rg", -0.21, 0.03, 0.09, 0.21, 0.30, 0.27, m_brassR, bevel=0.02), bk.box("rg", -0.21, 0.14, 0.25, 0.21, 0.30, 0.42, m_brassR, bevel=0.015),
          bk.box("rg", -0.165, 0.132, 0.305, 0.165, 0.142, 0.395, M("regwindow", "#8a0c10", rough=0.2, coat=0.6, noise=0.05, bump=0.0), bevel=0.004),
          bk.cyl("rg", (0, 0.16, 0.42), (0, 0.28, 0.42), 0.095, m_brassR, 28), ball(None, "rg", (0, 0.22, 0.525), 0.02, m_brass),
          bk.cyl("rg", (0.21, 0.2, 0.19), (0.262, 0.2, 0.19), 0.022, m_brass, 14), bk.cyl("rg", (0.255, 0.2, 0.19), (0.255, 0.12, 0.13), 0.008, m_brass, 8), bk.cyl("rg", (0.255, 0.12, 0.13), (0.305, 0.12, 0.13), 0.013, m_walnutD, 10)]
    for k in range(3): rg.append(bk.box("rg", -0.125 + k * 0.09, 0.126, 0.32, -0.125 + k * 0.09 + 0.07, 0.134, 0.38, m_white))
    sl = bk.box("rg", -0.2, -0.095, -0.012, 0.2, 0.095, 0.012, m_brassR, bevel=0.004); sl.location = (0, 0.078, 0.228); sl.rotation_euler = (math.radians(47), 0, 0); rg.append(sl)
    nv = Vector((0, -math.sin(math.radians(47)), math.cos(math.radians(47)))); p0, p1 = Vector((0, 0.022, 0.168)), Vector((0, 0.134, 0.288))
    kc = [solid("#f6efd6", rough=0.3), solid(RED, rough=0.3), solid(MUS, rough=0.3), solid("#141012", rough=0.3)]
    for r_ in range(4):
        for c_ in range(8):
            p = p0 + (p1 - p0) * ((r_ + 0.5) / 4) + Vector((-0.158 + c_ * 0.045, 0, 0)) + nv * 0.012; rg.append(bk.cyl("rg", p, p + nv * 0.014, 0.014, kc[(r_ + (c_ // 2)) % 4], 10))
    group(C, rg, "register", (REG_X, 2.43, 0.95))
    for k in range(24):
        x, y = -2.9 + (k % 8) * 0.085, 2.62 + (k // 8) * 0.085; CY("glass", (x, y, 0.95), (x, y, 1.09), 0.034, m_glass, 12, cap=False)
    for k, (x, c) in enumerate([(-1.5, 0), (-1.38, 5), (-1.27, 3), (-1.15, 7), (0.2, 6), (0.32, 8), (0.45, 1), (1.4, 9), (1.52, 4), (1.64, 0)]): bottle(C, x, 2.72 + 0.04 * (k % 2), 0.95, 0.3, 0.04, bm_[c], lm_[k % len(lm_)], cap_)
    cone(C, "lemonbowl", (0.9, 2.7, 0.99), 0.07, 0.12, 0.08, solid(TEAL, coat=0.5), 24)
    for k in range(7): a = k * 0.9; ball(C, "lemon", (0.9 + 0.06 * math.cos(a) * (k > 0), 2.7 + 0.06 * math.sin(a) * (k > 0), 1.05 + 0.03 * (k == 0)), 0.034, solid(YEL if k % 3 else "#8fd61e", coat=0.4), (1.2, 1, 1), 10, 6)
    for (x, c) in ((2.3, "#1a6ae0"), (-2.0, "#12b060")):      # seltzer siphons: coloured glass, chrome head and lever
        mg = M("siphon" + c, c, rough=0.07, noise=0.05, spec=0.9, coat=0.7, bump=0.0, emis=c, emis_s=0.08)
        CY("siphon", (x, 2.66, 0.95), (x, 2.66, 1.17), 0.05, mg, 16); cone(C, "siphonneck", (x, 2.66, 1.2), 0.05, 0.02, 0.06, mg, 16); CY("siphonhead", (x, 2.66, 1.23), (x, 2.66, 1.29), 0.024, m_chrome, 12)
        CY("siphonspout", (x, 2.66, 1.27), (x - 0.07, 2.66, 1.24), 0.008, m_chrome, 8); CY("siphonlever", (x, 2.66, 1.29), (x + 0.07, 2.66, 1.31), 0.007, m_chrome, 8)
    # ------------- on the counter
    # beer taps (x 0.3..1.0): a brass column and cross bar, four faucets with coloured handles
    tx = (TAPS[0] + TAPS[-1]) / 2
    CY("tapflange", (tx, TAP_Y, CT), (tx, TAP_Y, CT + 0.02), 0.075, m_brass, 24); CY("tapcolumn", (tx, TAP_Y, CT), (tx, TAP_Y, CT + 0.3), 0.038, m_brass, 20); torus(C, "tapcollar", (tx, TAP_Y, CT + 0.14), 0.04, 0.012, m_brass, seg=20)
    CY("tapbar", (TAPS[0] - 0.08, TAP_Y, CT + 0.31), (TAPS[-1] + 0.08, TAP_Y, CT + 0.31), 0.032, m_brass, 20)
    for xx in (TAPS[0] - 0.08, TAPS[-1] + 0.08): ball(C, "tapbarend", (xx, TAP_Y, CT + 0.31), 0.04, m_brass, seg=20, rings=10)
    for k, x in enumerate(TAPS):
        hc = ["#d01010", "#f0b400", "#0c9a3c", "#0c3ed0"][k]; mh = M(f"taph{k}", hc, rough=0.4, coat=0.25, noise=0.06, bump=0.0)
        CY("tapbody", (x, TAP_Y - 0.01, CT + 0.31), (x, TAP_Y + 0.075, CT + 0.31), 0.017, m_brass, 12); CY("tapspout", (x, TAP_Y + 0.065, CT + 0.315), (x, TAP_Y + 0.085, CT + 0.2), 0.011, m_brass, 10)
        CY("tapferrule", (x, TAP_Y + 0.035, CT + 0.33), (x, TAP_Y + 0.03, CT + 0.375), 0.014, m_brass, 12)
        h = cone(C, "taphandle", (0, 0, 0), 0.013, 0.024, 0.17, mh, 16); h.location = (x, TAP_Y + 0.02, CT + 0.455); h.rotation_euler = (0.11, 0, 0)
        ball(C, "tapknob", (x, TAP_Y + 0.011, CT + 0.545), 0.026, mh, seg=14, rings=8)
    B("driptray", TAPS[0] - 0.12, TAP_Y + 0.02, CT, TAPS[-1] + 0.12, 1.52, CT + 0.014, m_brass, bevel=0.004)
    # a stand of pretzels, a jar of pickled eggs, a bowl of peanuts, a gumball machine
    px, py = -1.45, 1.38; m_prz = M("pretzel", "#c8741a", rough=0.4, noise=0.4, nscale=30, bump=0.2, bscale=90, base2="#9a4a0c", coat=0.3)
    CY("przbase", (px, py, CT), (px, py, CT + 0.02), 0.09, m_woodR, 24); CY("przpeg", (px, py, CT + 0.02), (px, py, CT + 0.3), 0.012, m_wood, 10); ball(C, "przknob", (px, py, CT + 0.3), 0.02, m_wood, seg=10, rings=6)
    for k in range(6): torus(C, "pretzel", (px + 0.022 * math.cos(k * 2.1), py + 0.022 * math.sin(k * 2.1), CT + 0.034 + k * 0.03), 0.052, 0.013, m_prz, (0.12 * math.cos(k * 1.7), 0.12 * math.sin(k * 1.7), k * 0.8), 20)
    jx, jy = -2.3, 1.28
    CY("jar", (jx, jy, CT), (jx, jy, CT + 0.21), 0.085, glass_mat("jarglass", "#f4fbff", 0.07), 24, cap=False); CY("jarbrine", (jx, jy, CT + 0.004), (jx, jy, CT + 0.19), 0.08, M("brine", "#c8e040", rough=0.1, noise=0.05, bump=0.0, coat=0.5, emis="#c8e040", emis_s=0.08), 24)
    CY("jarlid", (jx, jy, CT + 0.21), (jx, jy, CT + 0.235), 0.088, solid(RED, coat=0.5), 24); ball(C, "jarknob", (jx, jy, CT + 0.245), 0.018, solid(RED, coat=0.5), seg=10, rings=6)
    for k in range(9): a = k * 2.4; ball(C, "egg", (jx + 0.055 * math.cos(a), jy + 0.055 * math.sin(a), CT + 0.03 + (k % 4) * 0.046), 0.026, m_white, (1, 1, 1.3), 10, 6)
    cone(C, "nutbowl", (-0.27, 1.33, CT + 0.035), 0.075, 0.125, 0.07, solid(BLU, coat=0.6), 28)
    m_nut = M("peanut", "#e8b05a", rough=0.6, noise=0.3, nscale=40, base2="#c8842e")
    for k in range(34):
        a = k * 2.4; r = 0.1 * math.sqrt((k + 0.5) / 34); o = ball(C, "peanut", (-0.27 + r * math.cos(a), 1.33 + r * math.sin(a), CT + 0.07 + 0.022 * (1 - r / 0.1) + random.uniform(0, 0.012)), 0.02, m_nut, (1, 0.55, 0.5), 8, 5)
        o.rotation_euler = (random.uniform(-0.6, 0.6), random.uniform(-0.6, 0.6), random.uniform(0, 3))
    gx, gy = 2.72, 1.25; m_gum = M("gumred", "#d81414", rough=0.22, coat=0.7, noise=0.05, bump=0.0)
    cone(C, "gumbase", (gx, gy, CT + 0.07), 0.1, 0.07, 0.14, m_gum, 24); CY("gumchute", (gx, gy - 0.085, CT + 0.03), (gx, gy - 0.105, CT + 0.03), 0.028, m_chrome, 12)
    ball(C, "gumglobe", (gx, gy, CT + 0.25), 0.115, glass_mat("gumglass", "#f4fbff", 0.08), seg=24, rings=14); CY("gumcap", (gx, gy, CT + 0.355), (gx, gy, CT + 0.385), 0.05, m_gum, 20); ball(C, "gumknob", (gx, gy, CT + 0.39), 0.016, m_chrome, seg=10, rings=6)
    gm = [solid(c, rough=0.25, coat=0.5) for c in (RED, YEL, GRN, BLU, ORG, PNK, PUR)]; rs = random.Random(4); gb = []
    while len(gb) < 90:
        p = Vector((rs.uniform(-0.1, 0.1), rs.uniform(-0.1, 0.1), rs.uniform(-0.1, 0.035)))
        if p.length < 0.095: gb.append(ball(None, "gum", (p.x, p.y, p.z), 0.016, gm[len(gb) % 7], seg=8, rings=5))
    group(C, gb, "gumballs", (gx, gy, CT + 0.25))
    # bar towels, coasters, mugs of beer, a brass bell
    for (x, c1, c2) in [(-0.22, GRN, YEL), (1.42, RED, "#f4f1ea"), (-1.6, BLU, YEL)]:
        B("bartowel", x - 0.22, 0.98, CT, x + 0.22, 1.22, CT + 0.008, M("towel" + c1, c1, rough=0.95, noise=0.1, bump=0.4, bscale=220), bevel=0.003)
        for yy in (0.995, 1.185): B("towelband", x - 0.22, yy, CT + 0.001, x + 0.22, yy + 0.02, CT + 0.0095, solid(c2, rough=0.9))
    on_towel = lambda x, y: any(abs(x - t) < 0.17 for t in (-0.22, 1.42, -1.6)) and 1.03 < y < 1.17
    m_beer = M("beer", "#d07000", rough=0.12, noise=0.1, bump=0.0, coat=0.5, emis="#e07800", emis_s=0.14); m_mugg = glass_mat("mugglass", "#f4fbff", 0.06); m_head = M("beerhead", "#fbf3dc", rough=0.8, noise=0.05)
    # coasters (x, y, colour, mug: None, 0 = empty, else how full)
    for k, (x, y, c, fl) in enumerate([(-1.95, 1.0, RED, 0.86), (-1.68, 1.1, YEL, None), (-0.72, 0.95, BLU, None), (0.1, 0.94, RED, 0), (1.42, 1.1, GRN, 0.86), (2.2, 1.0, MUS, 0.86), (2.34, 1.12, BLU, None), (-2.75, 1.05, GRN, 0.4),
                                       (-2.62, 0.96, ORG, None), (1.1, 0.95, YEL, None), (2.95, 1.0, RED, None), (-0.3, 1.1, YEL, 0.86), (-0.12, 1.08, RED, 0.5)]):
        z = CT + (0.0095 if on_towel(x, y) else 0)
        bk.move(bk.cyl("coaster", (x, y, z), (x, y, z + 0.003), 0.05, solid(c, rough=0.7), 20), C)
        if fl is not None: mug(C, x, y, z + 0.003, m_mugg, m_beer if fl else None, m_head if fl else None, fl)
    CY("bellarm", (-3.2, Y1 - 0.02, 1.72), (-3.2, 2.7, 1.72), 0.008, m_brass, 8); cone(C, "bell", (-3.2, 2.72, 1.64), 0.07, 0.02, 0.11, m_brass, 20)
    # ------------- the cathedral radio on the cornice (centre x 1.0, z 1.83..2.49): walnut case, cloth grille, glowing dial
    rx, rz = RADIO_X, RADIO_Z0 + 0.03; yf = RADIO_Y0
    B("radiobase", rx - RADIO_W / 2 - 0.025, yf - 0.02, RADIO_Z0, rx + RADIO_W / 2 + 0.025, RADIO_Y1 + 0.01, rz, m_walnutD, bevel=0.008)
    prof = arch_profile(RADIO_W, RADIO_HS, RADIO_HA)
    prism(C, "radio", prof, yf, RADIO_Y1, m_walnut, x=rx, z=rz)
    tube(C, "radiorim", [(rx + a, yf, rz + b) for a, b in prof[1:] + prof[:1]], 0.014, m_walnutD)
    gp = arch_profile(0.36, 0.06, 0.24, 12); gz = rz + 0.3
    prism(C, "radiogrille", gp, yf - 0.004, yf + 0.004, M("grillecloth", "#ffd24a", rough=0.9, noise=0.5, nscale=160, bump=0.4, bscale=260, base2="#eaa820"), x=rx, z=gz)
    tube(C, "radiogrillerim", [(rx + a, yf - 0.006, gz + b) for a, b in gp], 0.011, m_walnutD, closed=True)
    for dx, hh in ((-0.09, 0.2), (0.0, 0.29), (0.09, 0.2)): B("radiofret", rx + dx - 0.011, yf - 0.012, gz, rx + dx + 0.011, yf - 0.002, gz + hh, m_walnutD, bevel=0.003)
    dz = rz + 0.165
    disc(C, "radiodial", (rx, yf - 0.004, dz), 0.088, glow_img("dialglow", dial_png(), 1.15)); CY("radiodialback", (rx, yf - 0.003, dz), (rx, yf + 0.004, dz), 0.088, m_walnutD, 32)
    torus(C, "radiobezel", (rx, yf - 0.006, dz), 0.088, 0.011, m_brass, (math.pi / 2, 0, 0), 32)
    CY("radiohub", (rx, yf - 0.012, dz), (rx, yf, dz), 0.012, m_brass, 12); CY("radioneedle", (rx, yf - 0.008, dz), (rx + 0.04, yf - 0.008, dz + 0.058), 0.004, solid("#7a0c08"), 6)
    for dx, r_ in ((-0.19, 0.03), (0.19, 0.03), (0.0, 0.024)):
        kz = rz + (0.1 if dx else 0.045); CY("radioknob", (rx + dx, yf - 0.03, kz), (rx + dx, yf, kz), r_, M("bakelite", "#5a1c0a", rough=0.25, coat=0.6, noise=0.1), 16); CY("radioknobcap", (rx + dx, yf - 0.034, kz), (rx + dx, yf - 0.03, kz), r_ * 0.6, m_brass, 12)
    light(C, "radiodiallight", "POINT", (rx, yf - 0.09, dz), 7.0, (1.0, 0.5, 0.1), 0.05)
    light(C, "radiospot", "SPOT", (rx, 1.75, 3.0), 22, (1.0, 0.93, 0.8), 0.06, spot=(38, 0.6), look=(rx, yf, RADIO_Z0 + 0.33))
    # ------------- the hanging sign board, blank: cream panel in a red frame on two chains, facing -y
    sx, sy, sz = SIGN_C; fw_ = 0.065; m_sign = M("signred", "#c80c12", rough=0.55, noise=0.06, bump=0.0, spec=0.3)
    B("signpanel", sx - SIGN_W / 2 + 0.03, sy - 0.012, sz - SIGN_H / 2 + 0.03, sx + SIGN_W / 2 - 0.03, sy + 0.012, sz + SIGN_H / 2 - 0.03, m_cream)
    for (a, b) in [((-SIGN_W / 2, -SIGN_H / 2), (SIGN_W / 2, -SIGN_H / 2 + fw_)), ((-SIGN_W / 2, SIGN_H / 2 - fw_), (SIGN_W / 2, SIGN_H / 2)), ((-SIGN_W / 2, -SIGN_H / 2 + fw_), (-SIGN_W / 2 + fw_, SIGN_H / 2 - fw_)), ((SIGN_W / 2 - fw_, -SIGN_H / 2 + fw_), (SIGN_W / 2, SIGN_H / 2 - fw_))]:
        B("signframe", sx + a[0], sy - 0.03, sz + a[1], sx + b[0], sy + 0.03, sz + b[1], m_sign, bevel=0.008)
    B("signbar", sx - SIGN_W / 2 - 0.05, sy - 0.04, H - 0.06, sx + SIGN_W / 2 + 0.05, sy + 0.04, H, m_woodR, bevel=0.006)
    ch = []
    for dx in (-0.33, 0.33):
        zt, zb = H - 0.06, sz + SIGN_H / 2; n = int(round((zt - zb) / 0.027))
        for k in range(n): ch.append(torus(None, "chain", (sx + dx, sy, zb + (k + 0.5) * (zt - zb) / n), 0.017, 0.0045, m_brass, (math.pi / 2, 0, (k % 2) * math.pi / 2), 10))
    group(C, ch, "signchain")
    light(C, "signspot", "SPOT", (sx + 0.1, -0.9, 3.0), 18, (1.0, 0.95, 0.85), 0.08, spot=(42, 0.6), look=(sx, sy, sz))
    # ------------- back wall above the back bar: pictures, crossed bats, neon tubes, cups and steins on the cornice, clock
    def neon_on(wall_, c0, z0, pts, col, closed=False, r=0.014):
        P = {"B": lambda u, v: (c0 + u, Y1 - 0.05, z0 + v), "R": lambda u, v: (X1 - 0.05, c0 - u, z0 + v), "L": lambda u, v: (X0 + 0.05, c0 + u, z0 + v), "W": lambda u, v: (X1 - 0.075, c0 - u, z0 + v)}[wall_]
        return tube(C, "neon", [P(u, v) for u, v in pts], r, neon(col), closed=closed)
    def standoff(wall_, c0, z0, pts):
        for (u, v) in pts:
            if wall_ == "B": CY("neonpost", (c0 + u, Y1 - 0.05, z0 + v), (c0 + u, Y1, z0 + v), 0.006, m_brass, 6)
            if wall_ == "R": CY("neonpost", (X1 - 0.05, c0 - u, z0 + v), (X1, c0 - u, z0 + v), 0.006, m_brass, 6)
            if wall_ == "L": CY("neonpost", (X0 + 0.05, c0 + u, z0 + v), (X0, c0 + u, z0 + v), 0.006, m_brass, 6)
    # a mug of beer: amber body and handle, cream foam
    nx, nz = -0.5, 2.26
    neon_on("B", nx, nz, [(-0.14, 0.16), (-0.14, -0.2), (0.14, -0.2), (0.14, 0.16)], "#ffa800"); neon_on("B", nx, nz, arc(0.14, -0.03, 0.1, -90, 90, 10), "#ffa800")
    neon_on("B", nx, nz, arc(-0.1, 0.19, 0.055, 180, 0, 8) + arc(0.0, 0.2, 0.06, 150, 30, 6) + arc(0.1, 0.19, 0.055, 180, 0, 8), "#fff0c0")
    standoff("B", nx, nz, [(-0.14, -0.2), (0.14, -0.2), (-0.155, 0.19), (0.155, 0.19)]); light(C, "neonlight", "POINT", (nx, Y1 - 0.25, nz), 4, (1.0, 0.62, 0.1), 0.1)
    # a red star
    sx_, sz_ = 0.22, 2.3; star = [(0.2 * (1 if k % 2 == 0 else 0.42) * math.sin(k * math.pi / 5), 0.2 * (1 if k % 2 == 0 else 0.42) * math.cos(k * math.pi / 5)) for k in range(10)]
    neon_on("B", sx_, sz_, star, "#ff1e14", closed=True); standoff("B", sx_, sz_, star[::2]); light(C, "neonlight", "POINT", (sx_, Y1 - 0.25, sz_), 4, (1.0, 0.15, 0.1), 0.1)
    # a green diamond with yellow bases, over the kegs
    dx_, dz_ = 3.78, 2.2; dia = [(0, -0.24), (0.24, 0), (0, 0.24), (-0.24, 0)]
    neon_on("B", dx_, dz_, dia, "#1ee85a", closed=True); standoff("B", dx_, dz_, dia); light(C, "neonlight", "POINT", (dx_, Y1 - 0.25, dz_), 4, (0.2, 1.0, 0.3), 0.1)
    for (u, v) in dia: neon_on("B", dx_, dz_, arc(u * 0.62, v * 0.62, 0.028, 0, 324, 9), "#ffd21e", closed=True, r=0.009)
    # a pink arrow on the left wall pointing to the bar, a blue ring behind its tail
    ay, az = -0.75, 2.3; arw = [(-0.32, -0.05), (0.08, -0.05), (0.08, -0.15), (0.32, 0.0), (0.08, 0.15), (0.08, 0.05), (-0.32, 0.05)]
    neon_on("L", ay, az, arw, "#ff3aa0", closed=True); standoff("L", ay, az, arw[::2]); light(C, "neonlight", "POINT", (X0 + 0.25, ay, az), 4, (1.0, 0.2, 0.6), 0.1)
    # a green bottle with yellow bubbles hanging in the window
    by_, bz_ = 1.72, 2.18; btl = [(-0.075, -0.2), (0.075, -0.2), (0.075, 0.0), (0.028, 0.09), (0.028, 0.17), (-0.028, 0.17), (-0.028, 0.09), (-0.075, 0.0)]
    neon_on("W", by_, bz_, btl, "#1ee85a", closed=True, r=0.01)
    for (u, v) in ((0.16, -0.08), (0.2, 0.03), (0.15, 0.12)): neon_on("W", by_, bz_, arc(u, v, 0.03, 0, 324, 9), "#ffd21e", closed=True, r=0.008)
    for u in (-0.02, 0.02): CY("neonwire", (X1 - 0.075, by_ - u, bz_ + 0.17), (X1 - 0.02, by_ - u, wz1), 0.003, m_brass, 5)
    # pictures: (wall, centre along the wall, centre z, width, height, picture type)
    fm = [m_brass, m_woodD, solid(RED, coat=0.4), m_brass, m_woodR, solid(BLU, coat=0.4), solid(MUS, coat=0.4)]
    pics = [("B", -3.93, 1.72, 0.44, 0.57, 4), ("B", -2.85, 2.24, 0.66, 0.47, 0), ("B", -2.08, 2.26, 0.44, 0.57, 7), ("B", -1.24, 2.26, 0.44, 0.57, 1), ("B", 2.62, 2.26, 0.44, 0.57, 4),
            ("R", -1.98, 2.0, 0.66, 0.47, 6), ("R", -3.05, 1.95, 0.44, 0.57, 1), ("R", 0.675, 1.9, 0.3, 0.39, 7), ("R", 2.68, 1.9, 0.3, 0.39, 4),
            ("L", 0.3, 2.1, 0.66, 0.47, 5), ("L", -1.9, 1.9, 0.44, 0.57, 4), ("L", -3.15, 1.95, 0.66, 0.47, 2), ("L", 2.3, 2.2, 0.66, 0.47, 8),
            ("F", 0.6, 1.9, 0.44, 0.57, 1), ("F", -1.6, 1.95, 0.66, 0.47, 3), ("F", 2.6, 1.95, 0.66, 0.47, 0), ("F", -3.4, 1.9, 0.44, 0.57, 7)]
    pm_ = {}
    for k, (wk, c, z, w, h, t) in enumerate(pics):
        if w == 0: continue
        if t not in pm_: pm_[t] = bk.imgmat(f"photo{t}", photo_png(t), rough=0.35)
        pm = pm_[t]; f = fm[k % len(fm)]; e = 0.035
        if wk == "B": tplane("pic", w, h, (c, Y1 - 0.024, z), (math.pi / 2, 0, 0), pm, C); B("picframe", c - w / 2 - e, Y1 - 0.022, z - h / 2 - e, c + w / 2 + e, Y1, z + h / 2 + e, f, bevel=0.006)
        if wk == "R": tplane("pic", w, h, (X1 - 0.024, c, z), (math.pi / 2, 0, -math.pi / 2), pm, C); B("picframe", X1 - 0.022, c - w / 2 - e, z - h / 2 - e, X1, c + w / 2 + e, z + h / 2 + e, f, bevel=0.006)
        if wk == "L": tplane("pic", w, h, (X0 + 0.024, c, z), (math.pi / 2, 0, math.pi / 2), pm, C); B("picframe", X0, c - w / 2 - e, z - h / 2 - e, X0 + 0.022, c + w / 2 + e, z + h / 2 + e, f, bevel=0.006)
        if wk == "F": tplane("pic", w, h, (c, Y0 + 0.024, z), (math.pi / 2, 0, math.pi), pm, C); B("picframe", c - w / 2 - e, Y0, z - h / 2 - e, c + w / 2 + e, Y0 + 0.022, z + h / 2 + e, f, bevel=0.006)
    # crossed bats and a ball on the back wall, right of the radio
    m_ash = M("ashwood", "#f0c078", rough=0.3, noise=0.3, nscale=8, bump=0.02, coat=0.4, base2="#d89a4a"); m_grip = solid("#b01818", rough=0.6)
    for sg in (-1, 1):
        bt = [bk.cyl("bat", (0, 0, -0.4), (0, 0, -0.38), 0.024, m_ash, 14), bk.cyl("bat", (0, 0, -0.38), (0, 0, -0.14), 0.0135, m_grip, 12), cone(None, "bat", (0, 0, -0.02), 0.013, 0.017, 0.24, m_ash, 14),
              cone(None, "bat", (0, 0, 0.2), 0.017, 0.032, 0.2, m_ash, 14), bk.cyl("bat", (0, 0, 0.3), (0, 0, 0.41), 0.032, m_ash, 14), ball(None, "bat", (0, 0, 0.41), 0.032, m_ash, (1, 1, 0.5), 14, 8)]
        group(C, bt, "bat", (1.95, Y1 - 0.04 - 0.035 * (sg > 0), 2.27), (0, sg * 0.82, 0))
    m_bb = M("baseball", "#fbf6e6", rough=0.6, noise=0.04, bump=0.0); m_seam = solid("#d8181c", rough=0.6)
    def baseball(x, y, z, r=0.037):
        ball(C, "baseball", (x, y, z), r, m_bb, seg=16, rings=10)
        for sg in (-1, 1): torus(C, "ballseam", (x + sg * r * 0.62, y, z), r * 0.8, r * 0.035, m_seam, (0, math.pi / 2 + sg * 0.35, 0), 20)
    baseball(1.95, Y1 - 0.045, 1.985); CY("ballpeg", (1.95, Y1, 1.985), (1.95, Y1 - 0.03, 1.985), 0.008, m_brass, 6)
    # felt pennants pinned on the walls, small hanging pennants
    fc = [(RED, YEL, CRM), (BLU, CRM, RED), (YEL, RED, BLU), (GRN, YEL, CRM), (ORG, BLU, CRM), (PUR, YEL, CRM)]
    fl_ = lambda c: M("felt" + c, c, rough=0.95, noise=0.08, nscale=40, bump=0.1, bscale=200)
    OF, UF, NF = (0, Y0, 0), (1, 0, 0), (0, 1, 0)
    for k, (org, U, Nn, s, z, L) in enumerate([(OB, UB, NB, 3.15, 2.52, 0.62), (OB, UB, NB, 4.4, 1.78, -0.6),
                                             (OL, UL, NL, -3.6, 2.42, 0.62), (OL, UL, NL, -1.5, 2.48, -0.62), (OL, UL, NL, 0.98, 2.25, 0.6), (OR_, UR, NR, -3.75, 2.44, 0.62), (OR_, UR, NR, -1.5, 2.5, -0.62), (OR_, UR, NR, -0.75, 2.45, 0.6),
                                             (OF, UF, NF, -0.9, 2.45, 0.62), (OF, UF, NF, 1.9, 2.42, -0.62)]):
        c = fc[k % len(fc)]; felt(C, org, U, Nn, s, z, L, 0.24, fl_(c[0]), fl_(c[1]), fl_(c[2]))
    # cups, steins and baseballs on the cornice
    gold = M("trophy", "#e0b03c", rough=0.18, metal=1.0, noise=0.08)
    for i, x in enumerate((-3.12, -1.57, 2.75)):
        hh = 0.14 + 0.03 * (i % 3)
        B("trbase", x - 0.05, 2.74, 1.83, x + 0.05, 2.84, 1.865, m_walnutD); CY("trstem", (x, 2.79, 1.865), (x, 2.79, 1.865 + hh * 0.45), 0.012, gold, 10)
        cone(C, "trcup", (x, 2.79, 1.865 + hh * 0.72), 0.026, 0.058, hh * 0.55, gold, 20)
    for i, (x, c) in enumerate([(-2.75, BLU), (-2.4, CRM), (-0.9, GRN), (-0.2, BLU), (0.15, RED), (0.42, CRM), (1.55, MUS), (2.35, GRN)]):      # ceramic steins with lids
        ms = solid(c, rough=0.25, coat=0.6)
        CY("stein", (x, 2.8, 1.83), (x, 2.8, 1.98), 0.05, ms, 18); torus(C, "steinhandle", (x + 0.055, 2.8, 1.905), 0.04, 0.009, ms, (math.pi / 2, 0, 0), 14)
        for zz in (1.845, 1.965): CY("steinband", (x, 2.8, zz), (x, 2.8, zz + 0.012), 0.052, solid(MUS if c != MUS else RED, rough=0.3, coat=0.5), 18)
        cone(C, "steinlid", (x, 2.8, 1.995), 0.05, 0.012, 0.03, m_brass, 18)
    for x in (-2.05, -0.55, 1.82, 3.0 - 0.14):
        cone(C, "ballstand", (x, 2.78, 1.845), 0.035, 0.022, 0.03, m_walnutD, 14); baseball(x, 2.78, 1.895)
    # a brass clock without numbers and a goat picture left of the back bar
    cx_, cz_ = -3.93, 2.42
    CY("clock", (cx_, Y1 - 0.04, cz_), (cx_, Y1, cz_), 0.17, m_white, 32); torus(C, "clockrim", (cx_, Y1 - 0.04, cz_), 0.17, 0.016, m_brass, (math.pi / 2, 0, 0), 32)
    for k in range(12): a = k * math.pi / 6; CY("clocktick", (cx_ + 0.125 * math.sin(a), Y1 - 0.043, cz_ + 0.125 * math.cos(a)), (cx_ + 0.15 * math.sin(a), Y1 - 0.043, cz_ + 0.15 * math.cos(a)), 0.005, m_black, 5)
    for (a, L) in ((0.6, 0.11), (-1.9, 0.08)): CY("hand", (cx_, Y1 - 0.05, cz_), (cx_ + L * math.sin(a), Y1 - 0.05, cz_ + L * math.cos(a)), 0.006, m_black, 5)
    # ------------- the nook right of the bar (x 3.1..4.5, y 1.5..3): two upright kegs, a small keg on top with a brass tap
    m_keg = M("kegwood", "#c87424", rough=0.4, noise=0.5, nscale=4, bump=0.05, bscale=30, base2="#9a4c12", coat=0.2); m_hoop = M("hoopred", "#c81818", rough=0.3, coat=0.4, noise=0.08, bump=0.0)
    def keg(name, r, h, loc, rot=(0, 0, 0)):
        obs = [cone(None, "kg", (0, 0, h * 0.25), r * 0.86, r, h / 2, m_keg, 28), cone(None, "kg", (0, 0, h * 0.75), r, r * 0.86, h / 2, m_keg, 28)]
        for (zz, rr) in ((0.04, 0.88), (0.22, 0.945), (0.78, 0.945), (0.96, 0.88)): obs.append(bk.cyl("kg", (0, 0, h * zz - 0.02), (0, 0, h * zz + 0.02), r * rr + 0.006, m_hoop, 28, cap=False))
        return group(C, obs, name, loc, rot)
    keg("keg", 0.3, 0.8, (3.55, 2.62, 0)); keg("keg", 0.3, 0.8, (4.15, 2.62, 0)); keg("kegsmall", 0.2, 0.5, (3.85, 2.87, 1.005), (math.pi / 2, 0, 0))
    CY("kegtap", (3.85, 2.37, 0.93), (3.85, 2.3, 0.93), 0.014, m_brass, 10); CY("kegtapspout", (3.85, 2.31, 0.93), (3.85, 2.3, 0.88), 0.01, m_brass, 8); CY("kegtaphandle", (3.85, 2.33, 0.93), (3.85, 2.33, 0.99), 0.008, m_brass, 8)
    # left of the back bar: two crates of soda bottles under the goat picture
    for k, (cx0, cy0, cz0) in enumerate([(-4.38, 2.5, 0.0), (-4.33, 2.52, 0.31)]):
        B("crate", cx0, cy0, cz0, cx0 + 0.56, cy0 + 0.4, cz0 + 0.3, m_wood, bevel=0.006)
        for zz in (0.06, 0.2): B("crateslat", cx0 - 0.006, cy0 - 0.006, cz0 + zz, cx0 + 0.566, cy0 + 0.406, cz0 + zz + 0.05, m_woodR)
        if k == 1:
            B("cratevoid", cx0 + 0.02, cy0 + 0.02, cz0 + 0.296, cx0 + 0.54, cy0 + 0.38, cz0 + 0.302, m_walnutD)
            for i in range(4):
                for j in range(3): bottle(C, cx0 + 0.085 + i * 0.13, cy0 + 0.08 + j * 0.12, cz0 + 0.14, 0.26, 0.04, bm_[(i * 3 + j * 5) % len(bm_)], None, cap_)
    # ------------- the goat corner (around x 3.2, y -1.2; that spot itself stays free): straw bales, tin bucket, rope on a hook
    m_straw = bk.imgmat("straw", straw_png(), rough=0.8, bump=0.5, scale=(2, 2), spec=0.3); m_twine = solid("#d8181c", rough=0.8)
    def bale(loc, yaw):
        obs = [bk.box("bl", -0.45, -0.225, 0, 0.45, 0.225, 0.38, m_straw, bevel=0.03)]
        for xx in (-0.22, 0.22):
            for (a, b) in [((xx - 0.008, -0.229, 0.0), (xx + 0.008, -0.225, 0.38)), ((xx - 0.008, 0.225, 0.0), (xx + 0.008, 0.229, 0.38)), ((xx - 0.008, -0.229, 0.38), (xx + 0.008, 0.229, 0.384))]: obs.append(bk.box("bl", *a, *b, m_twine))
        return group(C, obs, "strawbale", loc, (0, 0, yaw))
    bale((4.17, -1.25, 0), math.pi / 2); bale((3.42, -1.95, 0), 0.42)
    m_stalk = [M("stalk0", "#f0c040", rough=0.7, noise=0.2), M("stalk1", "#ffd860", rough=0.7, noise=0.2), M("stalk2", "#d89a20", rough=0.7, noise=0.2)]
    rs = random.Random(7); st = []
    while len(st) < 110:
        x, y = rs.uniform(2.35, 4.4), rs.uniform(-2.45, -0.5)
        if math.hypot(x - 3.5, y + 1.4) > 1.05 or (x > 3.93 and -1.72 < y < -0.78): continue
        a = rs.uniform(0, math.pi); L = rs.uniform(0.07, 0.16); zz = 0.006 + rs.uniform(0, 0.004)
        if x - L < 2.3: continue
        st.append(bk.cyl("stalk", (x - L * math.cos(a), y - L * math.sin(a), zz), (x + L * math.cos(a), y + L * math.sin(a), zz + rs.uniform(0, 0.012)), 0.004, m_stalk[len(st) % 3], 5))
    group(C, st, "loosestraw")
    bx_, by2 = 2.8, -0.6
    cone(C, "bucket", (bx_, by2, 0.14), 0.115, 0.15, 0.28, m_tin, 28, cap=False); CY("bucketbottom", (bx_, by2, 0.0), (bx_, by2, 0.012), 0.116, m_tin, 28)
    torus(C, "bucketrim", (bx_, by2, 0.28), 0.15, 0.008, m_tin, seg=28); CY("bucketband", (bx_, by2, 0.08), (bx_, by2, 0.1), 0.127, m_hoop, 28, cap=False)
    CY("bucketwater", (bx_, by2, 0.2), (bx_, by2, 0.21), 0.138, M("water", "#2a8ae0", rough=0.05, noise=0.05, bump=0.0, coat=0.8, emis="#2a8ae0", emis_s=0.1), 28)
    tube(C, "buckethandle", [(bx_ + 0.15 * math.cos(math.radians(a)), by2 + 0.1 * math.sin(math.radians(a)) * 0.6, 0.27 + 0.11 * math.sin(math.radians(a))) for a in range(0, 181, 15)], 0.005, m_brass, verts=6)
    m_rope = M("rope", "#e0a040", rough=0.8, noise=0.4, nscale=60, bump=0.4, bscale=120, base2="#b87420")
    hy, hz = -1.25, 1.42
    B("hookplate", X1 - 0.02, hy - 0.05, hz - 0.1, X1, hy + 0.05, hz + 0.1, m_brass, bevel=0.004)
    tube(C, "ropehook", [(X1 - 0.02, hy, hz + 0.02), (X1 - 0.17, hy, hz + 0.02), (X1 - 0.21, hy, hz + 0.05), (X1 - 0.215, hy, hz + 0.1)], 0.011, m_brass)
    for k in range(5): torus(C, "ropecoil", (X1 - 0.07 - k * 0.021, hy + 0.012 * math.sin(k * 2.0), hz - 0.123), 0.17, 0.016, m_rope, (0.05 * math.sin(k * 1.3), math.pi / 2, 0), 28)
    tube(C, "ropeend", [(X1 - 0.1, hy + 0.03, hz - 0.29), (X1 - 0.1, hy + 0.05, 0.75), (X1 - 0.12, hy + 0.06, 0.47), (X1 - 0.18, hy + 0.07, 0.397), (X1 - 0.3, hy + 0.1, 0.395), (X1 - 0.42, hy + 0.02, 0.395), (X1 - 0.5, hy - 0.12, 0.395)], 0.014, m_rope)
    # ------------- sides of the room (|x| > 2.3): red leather benches, tavern tables, chairs, coat hooks with a hat
    for (xa, xb, ya, yb) in [(X0, X0 + 0.5, -3.7, -0.2), (X1 - 0.5, X1, -3.7, -2.5)]:
        B("benchbase", xa, ya, 0, xb, yb, 0.3, m_woodD); B("benchseat", xa, ya, 0.3, xb, yb, 0.47, m_leather, bevel=0.03)
        xw = xa if xa < 0 else xb - 0.13; B("benchback", xw, ya, 0.47, xw + 0.13, yb, 1.12, m_leather, bevel=0.03)
        for y in np.arange(ya + 0.35, yb, 0.5):
            for z in (0.68, 0.92): ball(C, "button", (xw + (0.13 if xa < 0 else 0), y, z), 0.016, m_brass, seg=8, rings=5)
    for (x, y, sd) in [(-3.5, -3.0, 1), (-3.5, -1.2, 1), (3.55, -3.1, -1)]:
        table(C, x, y, m_wood, m_iron, m_brass)
        chair(C, x + sd * 0.72, y + 0.1, -sd * math.pi / 2 + 0.2 * sd, m_woodD, m_velM)
        mug(C, x + 0.1, y - 0.12, 0.755, m_mugg, m_beer, m_head, 0.6); mug(C, x - 0.15, y + 0.1, 0.755, m_mugg, m_beer, m_head, 0.86)
        bk.move(bk.cyl("coaster", (x + 0.05, y + 0.22, 0.755), (x + 0.05, y + 0.22, 0.758), 0.05, solid(RED if y < -2 else BLU, rough=0.7), 20), C)
        cone(C, "nutbowl", (x - 0.02, y - 0.2, 0.775), 0.04, 0.07, 0.04, solid(YEL, coat=0.5), 20)
    for kx in range(5): CY("hook", (X0 + 0.01, 0.9 + kx * 0.18, 1.62), (X0 + 0.07, 0.9 + kx * 0.18, 1.65), 0.008, m_brass, 6)
    B("hookboard", X0, 0.8, 1.56, X0 + 0.02, 1.72, 1.68, m_woodR, bevel=0.004)
    m_felt = M("hatfelt", "#8a4a1c", rough=0.9, noise=0.2, nscale=30, bump=0.2, bscale=200)
    ht = [bk.cyl("hat", (0, 0, 0), (0, 0, 0.012), 0.16, m_felt, 28), cone(None, "hat", (0, 0, 0.065), 0.095, 0.08, 0.11, m_felt, 24), ball(None, "hat", (0, 0, 0.12), 0.08, m_felt, (1, 1, 0.3), 24, 8), bk.cyl("hat", (0, 0, 0.012), (0, 0, 0.04), 0.097, solid(RED, rough=0.7), 24, cap=False)]
    group(C, ht, "hat", (X0 + 0.075, 1.26, 1.6), (0, math.radians(72), 0))
    # ------------- ceiling: bunting in red, blue and yellow, red enamel pendants over the counter, flush opal lights
    bcol = [M("bunt" + c, c, rough=0.8, noise=0.05, bump=0.0) for c in ("#d4120e", "#0c3ed0", "#f2bc00")]; m_cord = solid("#f4f1ea", rough=0.8)
    for (y, sag, n, ph) in [(-2.9, 0.34, 34, 0), (-1.9, 0.30, 34, 1), (-0.9, 0.34, 34, 2), (0.1, 0.30, 34, 1), (0.62, 0.22, 34, 0)]:
        bunting(C, (X0, y, 3.02), (X1, y, 3.02), sag, n, bcol[ph:] + bcol[:ph], m_cord=m_cord)
    bunting(C, (X0, -3.9, 3.0), (-0.2, 0.3, 3.04), 0.25, 26, bcol[1:] + bcol[:1], m_cord=m_cord); bunting(C, (X1, -3.9, 3.0), (0.2, 0.3, 3.04), 0.25, 26, bcol[2:] + bcol[:2], m_cord=m_cord)
    bunting(C, (X0 + 0.04, 2.3, 2.98), (X0 + 0.04, -3.8, 2.98), 0.2, 24, bcol, w=0.2, h=0.25, m_cord=m_cord); bunting(C, (X1 - 0.04, 2.3, 2.98), (X1 - 0.04, -3.8, 2.98), 0.2, 24, bcol[2:] + bcol[:2], m_cord=m_cord)
    m_shade = M("shadered", "#d01414", rough=0.25, coat=0.6, noise=0.05, bump=0.0); m_bulb = bk.emit("bulbglow", "#ffdca0", 16.0)
    for x in PEND_X:
        CY("pcord", (x, PEND_Y, PEND_Z + 0.2), (x, PEND_Y, H), 0.006, m_brass, 5)
        cone(C, "pshade", (x, PEND_Y, PEND_Z + 0.11), 0.19, 0.05, 0.18, m_shade, 28); torus(C, "pring", (x, PEND_Y, PEND_Z + 0.02), 0.19, 0.008, m_brass, seg=28)
        ball(C, "pbulb", (x, PEND_Y, PEND_Z + 0.045), 0.045, m_bulb, seg=12, rings=8)
        light(C, "pendant", "SPOT", (x, PEND_Y, PEND_Z + 0.0), 62, (1.0, 0.80, 0.55), 0.05, spot=(130, 0.5), look=(x, PEND_Y, 0))
    m_down = bk.emit("opalglow", "#fff0d0", 8.0)
    for x in (-2.7, -0.9, 0.9, 2.7):
        for y in (-3.2, -1.7, -0.3, 2.2): ball(C, "opal", (x, y, H - 0.044), 0.12, m_down, (1, 1, 0.35), 20, 8); torus(C, "opalring", (x, y, H - 0.016), 0.125, 0.014, m_brass, seg=24)
    for (x, y, e) in [(-2.7, -2.6, 45), (2.7, -2.6, 45), (-2.7, -0.6, 45), (2.7, -0.6, 45), (0, -1.6, 60), (0, -3.2, 35)]:
        light(C, "ceil", "AREA", (x, y, H - 0.05), e, (1.0, 0.93, 0.80), 1.2)
    light(C, "frontfill", "AREA", (0, -3.85, 2.3), 95, (1.0, 0.94, 0.84), 3.2, size_y=1.3, look=(0, 1.0, 1.2))
    light(C, "barfill", "AREA", (0, 0.75, 2.98), 85, (1.0, 0.90, 0.74), 4.0, size_y=0.5, look=(0, 2.4, 1.3))
    for x in (-3.4, -2.0, -0.6, 0.9, 2.3, 3.6): light(C, "wallwash", "SPOT", (x, 2.0, 3.04), 22, (1.0, 0.92, 0.78), 0.06, spot=(95, 0.7), look=(x, Y1, 2.2))
    for sg in (-1, 1): light(C, "sidewash", "AREA", (sg * 3.5, -1.0, 3.0), 50, (1.0, 0.93, 0.8), 4.5, size_y=0.3, look=(sg * 4.5, -1.0, 1.4))
    # daylight from the street: soft panels just outside the window and the door glass
    light(C, "daywindow", "AREA", (X1 + 1.3, wm + 0.25, 2.45), 430, (1.0, 0.95, 0.82), 1.1, size_y=1.1, look=(X1 - 2.6, wm - 0.5, 0.5))
    light(C, "daydoor", "AREA", (X1 + 1.0, dm + 0.1, 2.1), 110, (1.0, 0.95, 0.82), 0.6, size_y=0.8, look=(X1 - 2.2, dm - 0.3, 0.3))
    for ob in C.objects:      # lamps never show as white rectangles: neither to the camera nor (the big fills) in the mirror
        if ob.type == "LIGHT" and ob.data.type == "AREA":
            ob.visible_camera = False
            if ob.name.startswith(("frontfill", "barfill", "sidewash", "day")): ob.visible_glossy = False
    for mm in bpy.data.materials:
        if "glow" in mm.name:
            try: mm.cycles.emission_sampling = "NONE"
            except Exception: pass
    w = bpy.data.worlds.new("tabernaworld"); sc.world = w
    try: w.use_nodes = True
    except Exception: pass
    bg = w.node_tree.nodes.get("Background")
    if bg: bg.inputs[0].default_value = (0.30, 0.42, 0.62, 1)

if __name__ == "__main__":
    sc = bk.reset(); build(sc); bk.setup_render(sc)
    os.makedirs("/home/user/cabra/sets", exist_ok=True)
    bpy.ops.wm.save_as_mainfile(filepath="/home/user/cabra/sets/taberna.blend")
    print("COUNTER x", CX0 - 0.06, CX1 + 0.06, "y", CY0 - 0.06, CY1 + 0.04, "top", CT, "front edge (brass rail) y", round(CY0 - 0.082, 3))
    print("RADIO centre", (RADIO_X, (RADIO_Y0 + RADIO_Y1) / 2, RADIO_Z0 + (RADIO_HS + RADIO_HA + 0.03) / 2), "w", RADIO_W, "h", RADIO_HS + RADIO_HA + 0.03, "front y", RADIO_Y0, "dial z", RADIO_Z0 + 0.195)
    print("SIGN centre", SIGN_C, "w", SIGN_W, "h", SIGN_H, "panel face y", SIGN_C[1] - 0.012, "frame face y", SIGN_C[1] - 0.03, "TAPS x", TAPS, "y", TAP_Y, "top z", CT + 0.57)
    print("REGISTER x", REG_X, "PENDANTS", PEND_X, PEND_Y, PEND_Z, "DOOR", DOOR, "WINDOW", WIN, "STOOLS", STOOLS, STOOL_Y, "GOAT", GOAT)
    print("SAVED")
