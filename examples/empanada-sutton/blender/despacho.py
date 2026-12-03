# The disciplinary hearing room of a football federation (England, 2017), transformed from the old federation office
# (coch/fede.py): emerald striped wallpaper over white wainscot panelling, a gold picture rail, a magenta carpet with a
# diamond pattern, a long hearing table under a bright red cloth, three royal-blue high-backed chairs, a tall window
# with orange curtains (back wall, left), framed pictures, a trophy shelf with three golden cups (back wall, right),
# a sideboard with a globe, a coat stand, a unit of coloured ring binders (right wall), plants, a bench (left wall),
# and on the front wall (y = -4) a yellow panelled door with a clock above it and two striped banners.
# NO characters. Z-up metres; room x -3..3, y -4..2.5, z 0..2.8. Back wall at y = 2.5.
# FREE FLOOR (nothing at all): x -2..2, y -3.8..0.7.
# Staging coordinates: table x -1.5..1.5, y 0.9..1.6, top z 0.76 (red cloth down to z 0.25, wavy, out to y 0.864);
# gavel block (0, 1.10) with the gavel on it ("gavelRoot" empty at the grip end (0.13, 1.33, 0.774)); bell (-0.45, 1.10);
# chairs x -1/0/1, seat y 1.97..2.22 (top z 0.48), back y 2.125..2.21 up to z 1.25 (finials to 1.31); officials' cards at y 1.95.
# The low sun comes in through the window: stripes on the left half of the table and a band on the floor at
# x 0..1.3, y -0.7..-0.2. Lights are invisible to the camera. Textures live in tex/desp/ and are packed into the .blend.
import bpy, bmesh, math, random, os, sys
import numpy as np
from mathutils import Vector, Matrix
sys.path.insert(0, "/home/user/empa")
import bk, kit
from bk import hexc

RED = "#e3201b"; ROYAL = "#1a3fd4"; ORG = "#ff7a12"; YEL = "#ffc20e"; TEAL = "#12b5c9"; GRN = "#12a86b"; PUR = "#a23bd6"; PNK = "#ee4b9a"
X0, X1, Y0, Y1, H = -3.0, 3.0, -4.0, 2.5, 2.8
WX0, WX1, WZ0, WZ1 = -2.6, -1.5, 1.05, 2.45      # window opening in the back wall
DX0, DX1, DZ = -0.7, 0.3, 2.1                    # door in the front wall
TX0, TX1, TY0, TY1, TZ = -1.5, 1.5, 0.9, 1.6, 0.76   # hearing table (top of the cloth at TZ)
CLOTH_Z = 0.25                                   # the red cloth hangs down to here
CHAIRS = (-0.74, 0.0, 0.74)   # close together: three officials must fit a vertical frame
FREE = (-2.0, 2.0, -3.8, 0.7)
# this set keeps its textures in its own folder (the shared tex/emp_* files are rewritten by the other sets) and packs them into the .blend
TP = "desp/emp_"; os.makedirs(bk.TEX + "/desp", exist_ok=True)

# ---------------------------------------------------------------- textures (every name is new: bk.save_png caches by name)
def wood_png(name, c0, c1, N=1024, seed=2):
    y, x = np.mgrid[0:N, 0:N] / N
    n = bk.fbm(N, N, 5, seed=seed, base=3)
    rings = np.sin((y * 9 + n * 2.5 + 0.15 * np.sin(x * 6)) * 2 * np.pi * 4) * 0.5 + 0.5
    fine = bk.fbm(N, N, 3, seed=seed + 1, base=64)
    t = np.clip(rings ** 1.6 * 0.7 + fine * 0.3, 0, 1)[..., None]
    col = np.array(c0) * (1 - t) + np.array(c1) * t
    return bk.save_png(np.clip(col, 0, 1), name)

def carpet_png():
    """magenta carpet, gold diamond lattice with a violet and pink lozenge in every cell (1 tile = 1.2 m)"""
    N = 1024; y, x = np.mgrid[0:N, 0:N] / N
    pile = bk.fbm(N, N, 3, seed=5, base=128)[..., None]; cloud = bk.fbm(N, N, 4, seed=6, base=4)[..., None]
    col = np.ones((N, N, 3)) * np.array([0.72, 0.09, 0.56])
    u = ((x + y) * 2) % 1.0; v = ((x - y) * 2) % 1.0
    du = np.minimum(u, 1 - u); dv = np.minimum(v, 1 - v)
    d = np.abs(u - 0.5) + np.abs(v - 0.5)
    col = np.where((d < 0.2)[..., None], np.array([0.50, 0.10, 0.66]), col)
    col = np.where((d < 0.08)[..., None], np.array([1.0, 0.42, 0.66]), col)
    col = np.where(((du < 0.022) | (dv < 0.022))[..., None], np.array([1.0, 0.72, 0.12]), col)
    col = col * (0.84 + 0.24 * pile) * (0.94 + 0.12 * cloud)
    return bk.save_png(np.clip(col, 0, 1), TP + "carpet2")

def wallpaper_png():
    """emerald wallpaper: two-tone vertical stripes with a thin light pinstripe (1 tile = 1 m)"""
    N = 1024; y, x = np.mgrid[0:N, 0:N] / N
    f = (x * 8) % 1.0; s = ((x * 8).astype(int) % 2)[..., None]
    col = np.where(s == 1, np.array([0.02, 0.56, 0.33]), np.array([0.015, 0.47, 0.27]))
    col = np.where((np.abs(f - 0.5) > 0.46)[..., None], np.array([0.22, 0.74, 0.42]), col)
    col = col * (0.93 + 0.12 * bk.fbm(N, N, 4, seed=12, base=6)[..., None])
    return bk.save_png(np.clip(col, 0, 1), TP + "wallpaper2")

def pic_png(k):
    """generic framed pictures, saturated: no words, no crests, no likenesses"""
    N = 512; y, x = np.mgrid[0:N, 0:N] / N; rs = np.random.RandomState(70 + k)
    def put(col, mask, c): return np.where(mask[..., None], np.array(c), col)
    if k == 0:      # a pitch at sunset
        t = np.clip(y / 0.6, 0, 1)[..., None]
        col = np.array([1.0, 0.55, 0.12]) * (1 - t) + np.array([0.93, 0.20, 0.50]) * t
        col = put(col, np.hypot(x - 0.5, y - 0.42) < 0.14, (1.0, 0.92, 0.35))
        col = put(col, y > 0.58, (0.16, 0.62, 0.26)); col = put(col, (y > 0.58) & ((x * 10).astype(int) % 2 == 0), (0.20, 0.70, 0.30))
        col = put(col, (y > 0.58) & ((np.abs(x - 0.5) < 0.006) | (np.abs(np.hypot((x - 0.5), (y - 0.86) * 2.2) - 0.2) < 0.008) | (np.abs(y - 0.62) < 0.006)), (0.97, 0.97, 0.92))
        for cx in (0.12, 0.88):
            col = put(col, (np.abs(x - cx) < 0.012) & (y > 0.2) & (y < 0.6), (0.20, 0.10, 0.30)); col = put(col, (np.abs(x - cx) < 0.07) & (np.abs(y - 0.18) < 0.04), (1.0, 0.97, 0.7))
    elif k == 1:    # a golden cup on crimson rays
        a = np.arctan2(y - 0.55, x - 0.5); ray = (np.floor(a / (2 * np.pi) * 16) % 2 == 0)
        col = np.where(ray[..., None], np.array([0.92, 0.10, 0.16]), np.array([0.70, 0.05, 0.22])) * np.ones((N, N, 3))
        cup = ((np.abs(x - 0.5) < 0.19 * (1 - (y - 0.26) * 1.25)) & (y > 0.26) & (y < 0.6)) | ((np.abs(x - 0.5) < 0.03) & (y >= 0.6) & (y < 0.74)) | ((np.abs(x - 0.5) < 0.14) & (y >= 0.74) & (y < 0.81))
        hd = (np.abs(np.hypot(np.abs(x - 0.5) - 0.2, y - 0.36) - 0.08) < 0.018) & (np.abs(x - 0.5) > 0.17)
        col = put(col, cup | hd, (1.0, 0.80, 0.18)); col = put(col, (np.abs(x - 0.44) < 0.015) & (y > 0.3) & (y < 0.5), (1.0, 0.95, 0.6))
    elif k == 2:    # a ball on teal with a yellow diagonal
        col = np.ones((N, N, 3)) * np.array([0.05, 0.62, 0.70]); col = put(col, np.abs(x + y - 1.0) < 0.12, (1.0, 0.78, 0.10)); col = put(col, np.abs(x + y - 1.36) < 0.03, (0.95, 0.30, 0.55))
        r = np.hypot(x - 0.5, y - 0.5); col = put(col, r < 0.26, (0.97, 0.97, 0.94)); col = put(col, r < 0.07, (0.12, 0.10, 0.22))
        for i in range(5):
            an = i * 2 * np.pi / 5 - np.pi / 2; col = put(col, (np.hypot(x - 0.5 - 0.22 * np.cos(an), y - 0.5 - 0.22 * np.sin(an)) < 0.065) & (r < 0.26), (0.12, 0.10, 0.22))
        col = put(col, np.abs(r - 0.26) < 0.008, (0.12, 0.10, 0.22))
    elif k == 3:    # a team line-up of dots in yellow and orange shirts on violet
        col = np.ones((N, N, 3)) * np.array([0.45, 0.16, 0.74]); col = put(col, y > 0.82, (0.16, 0.62, 0.26))
        for r_ in range(2):
            for i in range(5):
                cx, cy = 0.18 + i * 0.16, 0.30 + r_ * 0.27; dd = np.hypot(x - cx, y - cy)
                col = put(col, (np.abs(x - cx) < 0.06) & (y > cy + 0.05) & (y < cy + 0.22), (1.0, 0.50, 0.08) if r_ else (1.0, 0.80, 0.12))
                col = put(col, dd < 0.052, (0.96, 0.80, 0.62))
    else:           # quartered colours with a white ring
        col = np.where((x < 0.5)[..., None], np.where((y < 0.5)[..., None], np.array([1.0, 0.78, 0.10]), np.array([0.07, 0.62, 0.70])), np.where((y < 0.5)[..., None], np.array([0.93, 0.26, 0.56]), np.array([0.12, 0.25, 0.80])))
        r = np.hypot(x - 0.5, y - 0.5); col = put(col, np.abs(r - 0.27) < 0.035, (0.97, 0.97, 0.94)); col = put(col, r < 0.09, (0.90, 0.13, 0.11))
    col = col * (0.94 + 0.08 * rs.rand(N, N, 1))
    return bk.save_png(np.clip(col, 0, 1), TP + f"pic{k}")

# ---------------------------------------------------------------- helpers
def L(C, name, kind, loc, energy, color=(1, 1, 1), size=0.1, **kw):
    ob = kit.light(C, name, kind, loc, energy, color, size, **kw); ob.visible_camera = False; return ob

def sphere(C, name, loc, r, mat, seg=20, ring=12, scale=None):
    bpy.ops.mesh.primitive_uv_sphere_add(segments=seg, ring_count=ring, radius=r, location=loc); o = bpy.context.object; o.name = name
    if scale: o.scale = scale
    o.data.materials.append(mat); bpy.ops.object.shade_smooth(); bk.move(o, C); return o

def cone(C, name, loc, r1, r2, depth, mat, verts=28, cap=True, rot=(0, 0, 0)):
    bpy.ops.mesh.primitive_cone_add(vertices=verts, radius1=r1, radius2=r2, depth=depth, location=loc, rotation=rot, end_fill_type="NGON" if cap else "NOTHING")
    o = bpy.context.object; o.name = name; o.data.materials.append(mat)
    for p in o.data.polygons: p.use_smooth = len(p.vertices) == 4
    bk.move(o, C); return o

def torus(C, name, loc, R, r, mat, rot=(0, 0, 0), seg=28):
    bpy.ops.mesh.primitive_torus_add(major_radius=R, minor_radius=r, major_segments=seg, minor_segments=8, location=loc, rotation=rot)
    o = bpy.context.object; o.name = name; o.data.materials.append(mat); bpy.ops.object.shade_smooth(); bk.move(o, C); return o

def B(C, name, a, b, mat, bevel=0.0):
    o = bk.box(name, a[0], a[1], a[2], b[0], b[1], b[2], mat, bevel=bevel); bk.move(o, C); return o

def CY(C, name, p0, p1, r, mat, verts=16):
    o = bk.cyl(name, p0, p1, r, mat, verts); bk.move(o, C); return o

def drape(C, name, path, zt, zb, mat, amp=0.015, wl=0.14, off=0.0, closed=False, nz=6, amp_top=0.0, zref=None):
    """a hanging cloth along a path (x, y): folds grow from amp_top at zref[0] to amp at zref[1]; outward = right of travel"""
    P = [Vector(p) for p in path]
    if closed: P.append(P[0])
    pts = []
    for i in range(len(P) - 1):
        a, b = P[i], P[i + 1]; Ls = (b - a).length; n = max(2, int(Ls / 0.012)); t = (b - a) / Ls; nr = Vector((t.y, -t.x))
        for k in range(n):
            s = k / n * Ls; env = min(1.0, s / 0.08, (Ls - s) / 0.08) if closed else 1.0
            pts.append((a + t * s, nr, math.sin(2 * math.pi * s / wl + i * 1.7) * env))
        if not closed and i == len(P) - 2: pts.append((b, nr, 0.0))
    zr = zref or (zt, zb); bm = bmesh.new(); rows = []
    for j in range(nz + 1):
        z = zt + (zb - zt) * j / nz; f = (zr[0] - z) / (zr[0] - zr[1]); A = amp_top + (amp - amp_top) * f
        rows.append([bm.verts.new((p.x + nr.x * (off + A * w), p.y + nr.y * (off + A * w), z)) for (p, nr, w) in pts])
    m = len(pts)
    for j in range(nz):
        for k in range(m if closed else m - 1):
            k2 = (k + 1) % m; bm.faces.new((rows[j][k], rows[j][k2], rows[j + 1][k2], rows[j + 1][k]))
    ob = bk.obj_from_bm(name, bm, mat, smooth=True); bk.move(ob, C); return ob

def framed(C, wall, a, z, w, h, pic, m_frame, m_mat, fw=0.045):
    """a framed picture hung on a wall: a = coordinate along the wall, z = centre height, (w, h) = picture size"""
    T1, T2, T3 = 0.03, 0.036, 0.04
    if wall in ("back", "front"):
        s = -1 if wall == "back" else 1; y = Y1 if wall == "back" else Y0
        B(C, "pframe", (a - w / 2 - fw - 0.03, min(y, y + s * T1), z - h / 2 - fw - 0.03), (a + w / 2 + fw + 0.03, max(y, y + s * T1), z + h / 2 + fw + 0.03), m_frame, bevel=0.008)
        B(C, "pmat", (a - w / 2 - 0.03, min(y, y + s * T2), z - h / 2 - 0.03), (a + w / 2 + 0.03, max(y, y + s * T2), z + h / 2 + 0.03), m_mat)
        kit.tplane("pic", w, h, (a, y + s * T3, z), (math.pi / 2, 0, 0 if wall == "back" else math.pi), pic, C)
    else:
        s = 1 if wall == "left" else -1; x = X0 if wall == "left" else X1
        B(C, "pframe", (min(x, x + s * T1), a - w / 2 - fw - 0.03, z - h / 2 - fw - 0.03), (max(x, x + s * T1), a + w / 2 + fw + 0.03, z + h / 2 + fw + 0.03), m_frame, bevel=0.008)
        B(C, "pmat", (min(x, x + s * T2), a - w / 2 - 0.03, z - h / 2 - 0.03), (max(x, x + s * T2), a + w / 2 + 0.03, z + h / 2 + 0.03), m_mat)
        kit.tplane("pic", w, h, (x + s * T3, a, z), (math.pi / 2, 0, math.pi / 2 if wall == "left" else -math.pi / 2), pic, C)

def wainscot(C, name, axis, fixed, sgn, a0, a1, m_white, top=1.0):
    """white panelling on a wall running along `axis` at the coordinate `fixed`; the room is on the `sgn` side"""
    def bx(nm, p, q, d0, d1, z0, z1, bevel=0.0):
        lo, hi = sorted((fixed + sgn * d0, fixed + sgn * d1))
        return bk.box(nm, p, lo, z0, q, hi, z1, m_white, bevel=bevel) if axis == "x" else bk.box(nm, lo, p, z0, hi, q, z1, m_white, bevel=bevel)
    bk.move(bx(name + "slab", a0, a1, 0, 0.02, 0, top - 0.04), C); bk.move(bx(name + "skirt", a0, a1, 0, 0.045, 0, 0.13, bevel=0.006), C)
    bk.move(bx(name + "cap", a0, a1, 0, 0.06, top - 0.05, top, bevel=0.008), C)
    n = max(1, round((a1 - a0) / 0.62)); w = (a1 - a0) / n; ps = []
    for i in range(n): ps.append(bx("panel", a0 + i * w + 0.07, a0 + (i + 1) * w - 0.07, 0.015, 0.036, 0.23, top - 0.13, bevel=0.012))
    bk.move(bk.join(ps, name + "panels") if len(ps) > 1 else ps[0], C)

def plant(C, x, y, m_pot, m_leaf, m_leaf2, rs, n=30, top=1.55, pot_r=0.2, pot_h=0.42, spread=0.3):
    cone(C, "pot", (x, y, pot_h / 2), pot_r * 0.72, pot_r, pot_h, m_pot, 28); torus(C, "potrim", (x, y, pot_h), pot_r, 0.022, m_pot)
    CY(C, "soil", (x, y, pot_h - 0.03), (x, y, pot_h - 0.01), pot_r * 0.95, bk.pbr("emp_soil", "#3a2416", rough=0.9, noise=0.3, bump=0.4))
    for mi, mt in enumerate((m_leaf, m_leaf2)):
        parts = []
        for k in range(n // 2):
            a = rs.uniform(0, 2 * math.pi); h = rs.uniform(pot_h + 0.2, top); r = rs.uniform(0.08, spread) * (0.5 + 0.5 * (h - pot_h) / (top - pot_h))
            bpy.ops.mesh.primitive_uv_sphere_add(segments=12, ring_count=6, radius=1, location=(x + r * math.cos(a), y + r * math.sin(a), h))
            lf = bpy.context.object; lf.scale = (0.17, 0.075, 0.012); lf.rotation_euler = (rs.uniform(-0.5, 0.5), rs.uniform(-0.7, 0.3), a); parts.append(lf)
            parts.append(bk.cyl("stem", (x, y, pot_h - 0.02), (x + r * math.cos(a) * 0.75, y + r * math.sin(a) * 0.75, h - 0.01), 0.007, mt, 5))
        lv = bk.join(parts, "plant"); lv.data.materials.clear(); lv.data.materials.append(mt)
        for p in lv.data.polygons: p.use_smooth = True
        bk.move(lv, C)

def cup(C, x, y, z, s, m_gold, m_base):
    """a generic golden cup with two handles on a wooden plinth; returns the height of its top"""
    B(C, "cupbase", (x - 0.06 * s, y - 0.06 * s, z), (x + 0.06 * s, y + 0.06 * s, z + 0.05 * s), m_base, bevel=0.004)
    cone(C, "cupfoot", (x, y, z + 0.07 * s), 0.045 * s, 0.012 * s, 0.04 * s, m_gold, 24)
    CY(C, "cupstem", (x, y, z + 0.09 * s), (x, y, z + 0.16 * s), 0.012 * s, m_gold, 12)
    sphere(C, "cupknot", (x, y, z + 0.12 * s), 0.02 * s, m_gold, 12, 8)
    cone(C, "cupbowl", (x, y, z + 0.225 * s), 0.03 * s, 0.078 * s, 0.15 * s, m_gold, 28)
    torus(C, "cuplip", (x, y, z + 0.3 * s), 0.078 * s, 0.006 * s, m_gold)
    for sg in (-1, 1): torus(C, "cuphandle", (x + sg * 0.078 * s, y, z + 0.235 * s), 0.04 * s, 0.007 * s, m_gold, rot=(math.pi / 2, 0, 0), seg=20)
    return z + 0.306 * s

def banner(C, x, y, cols, name, m_brass, m_gold, horiz=False, face=1):
    """a plain striped banner (invented colours) hanging from a crossbar on a floor pole against a wall"""
    CY(C, "banpole", (x, y - face * 0.035, 0), (x, y - face * 0.035, 2.22), 0.014, m_brass, 10); CY(C, "banbase", (x, y - face * 0.035, 0), (x, y - face * 0.035, 0.03), 0.055, m_brass, 20)
    sphere(C, "banfinial", (x, y - face * 0.035, 2.245), 0.03, m_gold, 12, 8)
    CY(C, "banbar", (x - 0.27, y - face * 0.015, 2.14), (x + 0.27, y - face * 0.015, 2.14), 0.011, m_brass, 10)
    for sg in (-1, 1): sphere(C, "banknob", (x + sg * 0.275, y - face * 0.015, 2.14), 0.02, m_gold, 10, 6)
    w, h, zt = 0.48, 1.12, 2.13; bm = bmesh.new(); uv = bm.loops.layers.uv.new()
    V = [(-w / 2, zt), (w / 2, zt), (w / 2, zt - h + 0.2), (0, zt - h), (-w / 2, zt - h + 0.2)]
    vs = [bm.verts.new((x + face * -vx, y, vz)) for vx, vz in V]; f = bm.faces.new(vs)
    for l, (vx, vz) in zip(f.loops, V): l[uv].uv = ((vx + w / 2) / w, (vz - (zt - h)) / h)
    mat = bk.imgmat(name, kit.stripes_png(TP + name, cols, n=len(cols), horiz=horiz), rough=0.85, closest=True)
    ob = bk.obj_from_bm(name, bm, mat); bk.move(ob, C)
    CY(C, "bantassel", (x, y, zt - h - 0.07), (x, y, zt - h + 0.01), 0.012, m_gold, 8)

# ---------------------------------------------------------------- the room
def build(sc):
    rs = random.Random(7)
    C = bk.collection("despacho")
    m_carpet = bk.imgmat("emp_carpet", carpet_png(), rough=0.95, bump=0.25)
    m_wall = bk.imgmat("emp_wall", wallpaper_png(), rough=0.78)
    m_white = bk.pbr("emp_white", "#f7f1df", rough=0.38, noise=0.03, bump=0.03, coat=0.25)
    m_ceil = bk.pbr("emp_ceil", "#fff0c4", rough=0.9, noise=0.04, bump=0.1, bscale=120)
    m_oak = bk.imgmat("emp_oak", wood_png(TP + "wood_oak", (0.86, 0.52, 0.18), (0.60, 0.31, 0.09), seed=4), rough=0.36, bump=0.02, scale=(1.5, 1.5), spec=0.6)
    m_mah = bk.imgmat("emp_mah", wood_png(TP + "wood_mah", (0.62, 0.22, 0.10), (0.36, 0.10, 0.05), seed=9), rough=0.3, bump=0.02, scale=(2, 2), spec=0.6)
    m_gold = bk.pbr("emp_gold", "#f2b632", rough=0.2, metal=1.0, noise=0.06, bump=0.0)
    m_brass = bk.pbr("emp_brass", "#d9a441", rough=0.26, metal=1.0, noise=0.08, bump=0.0)
    m_goldp = bk.pbr("emp_goldpaint", "#f0b429", rough=0.3, metal=0.75, noise=0.08, bump=0.03)
    m_red = bk.pbr("emp_redcloth", RED, rough=0.88, noise=0.1, nscale=5, bump=0.25, bscale=260)
    m_blue = bk.pbr("emp_bluevelvet", ROYAL, rough=0.85, noise=0.14, nscale=7, bump=0.25, bscale=220)
    m_org = bk.pbr("emp_curtain", ORG, rough=0.9, noise=0.12, nscale=5, bump=0.3, bscale=200)
    m_orgD = bk.pbr("emp_pelmet", "#f0520f", rough=0.9, noise=0.1, bump=0.3, bscale=200)
    m_yel = bk.pbr("emp_doorpaint", "#f7a800", rough=0.5, noise=0.05, bump=0.02, coat=0.15)
    m_yelD = bk.pbr("emp_doorpanel", "#ee9400", rough=0.5, noise=0.05, bump=0.02, coat=0.15)
    m_paper = bk.pbr("emp_paper", "#fbf8ee", rough=0.7, noise=0.02, bump=0.0)
    m_dark = bk.pbr("emp_dark", "#22202a", rough=0.4)
    m_glass = kit.glass_mat("emp_glass", "#e6f4f6", 0.05)
    m_water = bk.pbr("emp_water", "#8fdcfa", rough=0.06, spec=0.9, coat=0.7, noise=0.05, bump=0.0)
    m_leaf = bk.pbr("emp_leaf", "#1f9a3a", rough=0.45, noise=0.3, base2="#45c14f", bump=0.05); m_leaf2 = bk.pbr("emp_leaf2", "#0f7a3a", rough=0.45, noise=0.3, base2="#2faa48", bump=0.05)
    _cm = {}
    def cm(col, rough=0.5, coat=0.2):
        key = (col, rough, coat)
        if key not in _cm: _cm[key] = bk.pbr(f"emp_c{col}_{rough}_{coat}", col, rough=rough, noise=0.08, bump=0.03, coat=coat)
        return _cm[key]

    # ------------- shell: carpet, ceiling with beams, wallpaper, wainscot, picture rail, cornice
    fl = bk.plane("floor", X1 - X0, Y1 - Y0, (0, (Y0 + Y1) / 2, 0), mat=m_carpet); bk.move(fl, C); kit.uvscale(fl, 1 / 1.2, 1 / 1.2)
    ce = bk.plane("ceiling", X1 - X0, Y1 - Y0, (0, (Y0 + Y1) / 2, H), (math.pi, 0, 0), m_ceil); bk.move(ce, C)
    for (p0, p1) in [((X0, Y1), (WX0, Y1)), ((WX1, Y1), (X1, Y1)), ((X1, Y1), (X1, Y0)), ((X1, Y0), (X0, Y0)), ((X0, Y0), (X0, Y1))]: kit.wallplane(C, "wall", p0, p1, 0, H, m_wall, 1)
    kit.wallplane(C, "wallwb", (WX0, Y1), (WX1, Y1), 0, WZ0, m_wall, 1); kit.wallplane(C, "wallwt", (WX0, Y1), (WX1, Y1), WZ1, H, m_wall, 1)
    BEAMS = (-2.65, -1.35, -0.05, 1.25)
    for y in BEAMS: B(C, "beam", (X0, y - 0.09, H - 0.15), (X1, y + 0.09, H), m_mah, bevel=0.01)
    for (a, b) in [((X0, Y1 - 0.07, H - 0.12), (X1, Y1, H)), ((X0, Y0, H - 0.12), (X1, Y0 + 0.07, H)), ((X0, Y0 + 0.07, H - 0.12), (X0 + 0.07, Y1 - 0.07, H)), ((X1 - 0.07, Y0 + 0.07, H - 0.12), (X1, Y1 - 0.07, H))]: B(C, "cornice", a, b, m_white, bevel=0.015)
    RZ = 2.22   # gold picture rail (interrupted by the window dressing on the back wall)
    for (a, b) in [((-1.1, Y1 - 0.03, RZ), (X1, Y1, RZ + 0.045)), ((X0, Y0, RZ), (X1, Y0 + 0.03, RZ + 0.045)), ((X0, Y0 + 0.03, RZ), (X0 + 0.03, Y1 - 0.03, RZ + 0.045)), ((X1 - 0.03, Y0 + 0.03, RZ), (X1, Y1 - 0.03, RZ + 0.045))]: B(C, "picrail", a, b, m_goldp, bevel=0.006)
    wainscot(C, "wnB", "x", Y1, -1, X0, X1, m_white); wainscot(C, "wnL", "y", X0, 1, Y0 + 0.06, Y1 - 0.06, m_white); wainscot(C, "wnR", "y", X1, -1, Y0 + 0.06, Y1 - 0.06, m_white)
    wainscot(C, "wnF1", "x", Y0, 1, X0, DX0 - 0.09, m_white); wainscot(C, "wnF2", "x", Y0, 1, DX1 + 0.09, X1, m_white)

    # ------------- window (back wall, left): reveal, sash frame, glass, sill, orange curtains under a pelmet
    Tw = 0.08
    for (a, b) in [((WX0 - 0.12, Y1 + 0.003, WZ0 - 0.12), (WX1 + 0.12, Y1 + Tw, WZ0)), ((WX0 - 0.12, Y1 + 0.003, WZ1), (WX1 + 0.12, Y1 + Tw, WZ1 + 0.12)), ((WX0 - 0.12, Y1 + 0.003, WZ0), (WX0, Y1 + Tw, WZ1)), ((WX1, Y1 + 0.003, WZ0), (WX1 + 0.12, Y1 + Tw, WZ1))]: B(C, "reveal", a, b, m_white)
    wc = (WX0 + WX1) / 2; fy0, fy1 = Y1 + 0.05, Y1 + 0.1
    xa, xb = WX0 + 0.055, WX1 - 0.055
    for (a, b) in [((WX0, fy0, WZ0), (xa, fy1, WZ1)), ((xb, fy0, WZ0), (WX1, fy1, WZ1)), ((xa, fy0, WZ0), (xb, fy1, WZ0 + 0.055)), ((xa, fy0, WZ1 - 0.055), (xb, fy1, WZ1)),
                   ((xa, fy0 + 0.004, WZ0 + 0.68), (xb, fy1 + 0.004, WZ0 + 0.73)), ((wc - 0.016, fy0 + 0.008, WZ0 + 0.055), (wc + 0.016, fy1 - 0.008, WZ1 - 0.055)),
                   ((xa, fy0 + 0.012, WZ0 + 0.35), (xb, fy1 - 0.012, WZ0 + 0.375)), ((xa, fy0 + 0.012, WZ0 + 1.05), (xb, fy1 - 0.012, WZ0 + 1.075))]: B(C, "sash", a, b, m_white)
    gl = kit.tplane("glass", WX1 - WX0, WZ1 - WZ0, (wc, Y1 + 0.075, (WZ0 + WZ1) / 2), (math.pi / 2, 0, 0), m_glass, C); gl.visible_shadow = False
    B(C, "sill", (WX0 - 0.04, Y1 - 0.15, WZ0 - 0.05), (WX1 + 0.04, Y1 + 0.03, WZ0), m_white, bevel=0.012)
    for (xa, xb) in [(X0 + 0.04, WX0 - 0.06), (WX1 + 0.06, -1.12)]:
        drape(C, "curtain", [(xa, Y1 - 0.1), (xb, Y1 - 0.1)], 2.5, 0.04, m_org, amp=0.04, wl=0.105, amp_top=0.028)
        drape(C, "curtaintrim", [(xa, Y1 - 0.1), (xb, Y1 - 0.1)], 0.42, 0.3, m_goldp, amp=0.04, wl=0.105, amp_top=0.028, off=0.004, zref=(2.5, 0.04), nz=1)
    B(C, "pelmet", (X0 + 0.01, Y1 - 0.19, 2.44), (-1.1, Y1, 2.67), m_orgD, bevel=0.012)
    B(C, "pelmettrim", (X0 + 0.01, Y1 - 0.195, 2.44), (-1.095, Y1, 2.475), m_goldp, bevel=0.004)
    # outside: sky backdrop, a brick terrace across the street, tree crowns (the room is on an upper floor)
    m_brick = bk.pbr("emp_brick", "#d2552e", rough=0.85, noise=0.3, nscale=2, bump=0.3, bscale=30, emis="#d2552e", emis_s=0.7); m_bwin = bk.pbr("emp_bwin", "#f6ecd0", rough=0.3, noise=0.05, bump=0.0, emis="#f6ecd0", emis_s=0.8)
    B(C, "ground", (-40, 3.5, -4.2), (40, 40, -4.0), bk.pbr("emp_street", "#6f8f5a", rough=0.9, noise=0.3, nscale=0.5))
    m_roof = bk.pbr("emp_roof", "#3f5fa8", rough=0.7, noise=0.2, nscale=3, bump=0.2, emis="#3f5fa8", emis_s=0.4)
    for i, (xa, hh) in enumerate([(-16, 2.3), (-8, 3.4), (0, 1.9)]):
        B(C, "bldg", (xa, 17, -4), (xa + 7.8, 24, hh), m_brick); B(C, "roof", (xa - 0.2, 16.8, hh), (xa + 8.0, 24, hh + 0.45), m_roof); bw = []
        for wz in np.arange(hh - 2.0, -3.5, -2.3):
            for wx in np.arange(xa + 0.8, xa + 7.0, 1.6): bw.append(bk.box("bwin", wx, 16.93, wz, wx + 0.9, 17.0, wz + 1.5, m_bwin))
        bk.move(bk.join(bw, "bwins"), C)
    tr = random.Random(5); m_leafo = bk.pbr("emp_leafout", "#2fa043", rough=0.6, noise=0.3, base2="#58c860", bump=0.05, emis="#2fa043", emis_s=0.5); m_trunk = bk.pbr("emp_trunk", "#6a4326", rough=0.8, noise=0.3)
    for (tx, ty) in [(-6.5, 10.5), (-3.0, 12.0), (0.8, 10.0)]:
        CY(C, "trunk", (tx, ty, -4), (tx, ty, 0.2), 0.16, m_trunk)
        for k in range(5): sphere(C, "crown", (tx + tr.uniform(-0.9, 0.9), ty + tr.uniform(-0.6, 0.6), tr.uniform(-2.2, -0.4)), tr.uniform(0.9, 1.4), m_leafo, 12, 8)
    sk = kit.tplane("skyplane", 90, 40, (0, 34, 14), (math.pi / 2, 0, 0), bk.emit("emp_sky", "#8fc8ff", 1.6), C)
    sk.visible_shadow = False   # the backdrop must not stop the sun
    try: sk.data.materials[0].cycles.emission_sampling = "NONE"
    except Exception: pass

    # ------------- the front wall (y = -4): a yellow panelled door, a clock above it, two banners, pictures
    dc = (DX0 + DX1) / 2
    for (a, b) in [((DX0 - 0.09, Y0, 0), (DX0, Y0 + 0.05, DZ)), ((DX1, Y0, 0), (DX1 + 0.09, Y0 + 0.05, DZ)), ((DX0 - 0.09, Y0, DZ), (DX1 + 0.09, Y0 + 0.05, DZ + 0.09)), ((DX0 - 0.13, Y0, DZ + 0.09), (DX1 + 0.13, Y0 + 0.075, DZ + 0.125))]: B(C, "architrave", a, b, m_white, bevel=0.008)
    B(C, "door", (DX0, Y0, 0), (DX1, Y0 + 0.035, DZ), m_yel, bevel=0.004)
    for (xa, xb) in [(DX0 + 0.1, dc - 0.05), (dc + 0.05, DX1 - 0.1)]:
        for (za, zb) in [(0.22, 0.9), (1.08, 1.95)]: B(C, "doorpanel", (xa, Y0 + 0.03, za), (xb, Y0 + 0.05, zb), m_yelD, bevel=0.014)
    B(C, "kickplate", (DX0 + 0.05, Y0 + 0.03, 0.02), (DX1 - 0.05, Y0 + 0.041, 0.16), m_brass)
    B(C, "knobplate", (DX1 - 0.085, Y0 + 0.03, 0.9), (DX1 - 0.035, Y0 + 0.042, 1.12), m_brass, bevel=0.004)
    CY(C, "knobneck", (DX1 - 0.06, Y0 + 0.04, 1.02), (DX1 - 0.06, Y0 + 0.09, 1.02), 0.012, m_brass, 10); sphere(C, "knob", (DX1 - 0.06, Y0 + 0.1, 1.02), 0.032, m_brass, 16, 10)
    for z in (0.3, 1.8): CY(C, "hinge", (DX0 + 0.008, Y0 + 0.04, z - 0.05), (DX0 + 0.008, Y0 + 0.04, z + 0.05), 0.01, m_brass, 8)
    CK = (dc, Y0, 2.47)
    CY(C, "clockrim", (CK[0], Y0, CK[2]), (CK[0], Y0 + 0.05, CK[2]), 0.185, m_gold, 40)
    CY(C, "clockface", (CK[0], Y0 + 0.04, CK[2]), (CK[0], Y0 + 0.054, CK[2]), 0.158, bk.pbr("emp_clockface", "#fff6dc", rough=0.4, noise=0.02, bump=0.0), 40)
    for k in range(12):
        a = k * math.pi / 6; r0, r1 = (0.112 if k % 3 == 0 else 0.126), 0.146
        CY(C, "clocktick", (CK[0] + r0 * math.sin(a), Y0 + 0.055, CK[2] + r0 * math.cos(a)), (CK[0] + r1 * math.sin(a), Y0 + 0.055, CK[2] + r1 * math.cos(a)), 0.006 if k % 3 == 0 else 0.004, m_dark, 6)
    for (ang, ln, r_) in [(-1.05, 0.085, 0.008), (0.62, 0.125, 0.0055)]: CY(C, "clockhand", (CK[0], Y0 + 0.058, CK[2]), (CK[0] + ln * math.sin(ang), Y0 + 0.058, CK[2] + ln * math.cos(ang)), r_, m_dark, 6)
    CY(C, "clockhub", (CK[0], Y0 + 0.052, CK[2]), (CK[0], Y0 + 0.068, CK[2]), 0.014, m_brass, 12)
    banner(C, -1.2, Y0 + 0.13, ["#0aa3b8", "#f7b500", "#0aa3b8"], "banner1b", m_brass, m_gold)
    banner(C, 0.8, Y0 + 0.13, ["#8e2cc4", "#f26a00", "#ee3f8e", "#f26a00", "#8e2cc4"], "banner2b", m_brass, m_gold, horiz=True)
    pics = [bk.imgmat(f"emp_pic{k}", pic_png(k), rough=0.3) for k in range(5)] + [bk.imgmat(f"emp_kpic{k}", kit.picture_png(k), rough=0.3) for k in range(2)]
    framed(C, "front", -1.95, 1.68, 0.5, 0.66, pics[2], m_gold, m_paper); framed(C, "front", 1.6, 1.68, 0.5, 0.66, pics[3], m_gold, m_paper)
    framed(C, "front", 2.45, 1.68, 0.5, 0.66, pics[6], m_mah, m_paper)

    # ------------- the back wall: three pictures behind the panel, the trophy shelf, a sideboard with a globe
    framed(C, "back", 0.0, 1.76, 0.78, 0.54, pics[0], m_gold, m_paper)
    framed(C, "back", -0.82, 1.74, 0.4, 0.56, pics[1], m_gold, m_paper); framed(C, "back", 0.82, 1.74, 0.4, 0.56, pics[4], m_gold, m_paper)
    SX0, SX1, SZ = 1.2, 2.2, 1.42
    B(C, "trophyshelf", (SX0, Y1 - 0.26, SZ - 0.04), (SX1, Y1, SZ), m_oak, bevel=0.006)
    for x in (SX0 + 0.1, SX1 - 0.1):
        B(C, "bracket", (x - 0.015, Y1 - 0.2, SZ - 0.06), (x + 0.015, Y1, SZ - 0.04), m_brass); B(C, "bracket", (x - 0.015, Y1 - 0.03, SZ - 0.24), (x + 0.015, Y1, SZ - 0.04), m_brass)
        CY(C, "bracketstay", (x, Y1 - 0.19, SZ - 0.05), (x, Y1 - 0.02, SZ - 0.23), 0.008, m_brass, 8)
    cup_tops = [cup(C, x, Y1 - 0.13, SZ, s, m_gold, m_mah) for (x, s) in [(1.37, 1.0), (1.70, 1.32), (2.03, 1.0)]]
    L(C, "trophyspot", "SPOT", (1.7, 1.55, 2.5), 40, (1.0, 0.92, 0.75), size=0.05, spot=(48, 0.5), look=(1.7, Y1 - 0.1, SZ + 0.15))
    BX0, BX1, BY0, BZ = 1.52, 2.34, 2.08, 0.82
    B(C, "sideboard", (BX0, BY0 + 0.01, 0.1), (BX1, Y1 - 0.045, BZ - 0.03), m_mah, bevel=0.006); B(C, "sideboardtop", (BX0 - 0.02, BY0 - 0.01, BZ - 0.03), (BX1 + 0.02, Y1 - 0.045, BZ), m_oak, bevel=0.008)
    for x in (BX0 + 0.04, BX1 - 0.04): B(C, "sbleg", (x - 0.025, BY0 + 0.03, 0), (x + 0.025, BY0 + 0.08, 0.1), m_mah)
    for (xa, xb) in [(BX0 + 0.04, (BX0 + BX1) / 2 - 0.01), ((BX0 + BX1) / 2 + 0.01, BX1 - 0.04)]: B(C, "sbdoor", (xa, BY0, 0.16), (xb, BY0 + 0.02, BZ - 0.09), m_oak, bevel=0.01)
    for sg in (-1, 1): sphere(C, "sbknob", ((BX0 + BX1) / 2 + sg * 0.05, BY0 - 0.012, 0.5), 0.016, m_brass, 10, 6)
    gx, gy = 2.08, 2.27
    CY(C, "globebase", (gx, gy, BZ), (gx, gy, BZ + 0.02), 0.075, m_brass, 20); CY(C, "globestem", (gx, gy, BZ + 0.02), (gx, gy, BZ + 0.08), 0.01, m_brass, 8)
    sphere(C, "globe", (gx, gy, BZ + 0.2), 0.125, bk.pbr("emp_globe", "#1668e3", rough=0.3, noise=0.0, nscale=3.2, base2="#35c04a", coat=0.5, bump=0.0), 28, 16)
    torus(C, "globearc", (gx, gy, BZ + 0.2), 0.14, 0.006, m_brass, rot=(math.pi / 2, 0, 0.5))
    for k, (col, w) in enumerate([(RED, 0.26), (YEL, 0.24), (TEAL, 0.25), (PUR, 0.21)]):
        b = bk.box("sbbook", -w / 2, -0.085, 0, w / 2, 0.085, 0.04, cm(col), bevel=0.004); b.location = (1.74, 2.27, BZ + 0.02 + k * 0.041); b.rotation_euler = (0, 0, rs.uniform(-0.2, 0.2)); bk.move(b, C)

    # ------------- the hearing table: wooden frame, red cloth with a gold hem, and the things on it
    B(C, "tabletop", (TX0 + 0.01, TY0 + 0.01, 0.66), (TX1 - 0.01, TY1 - 0.01, TZ - 0.012), m_mah)
    for x in (TX0 + 0.12, 0.0, TX1 - 0.12):
        for y in (TY0 + 0.1, TY1 - 0.1):
            B(C, "tableleg", (x - 0.045, y - 0.045, 0.03), (x + 0.045, y + 0.045, 0.66), m_mah, bevel=0.008); B(C, "tablefoot", (x - 0.052, y - 0.052, 0), (x + 0.052, y + 0.052, 0.05), m_brass, bevel=0.006)
        B(C, "tablerail", (x - 0.025, TY0 + 0.1, 0.12), (x + 0.025, TY1 - 0.1, 0.17), m_mah)
    B(C, "tablestretcher", (TX0 + 0.12, (TY0 + TY1) / 2 - 0.025, 0.12), (TX1 - 0.12, (TY0 + TY1) / 2 + 0.025, 0.17), m_mah)
    e = 0.012
    B(C, "clothtop", (TX0 - e, TY0 - e, TZ - 0.012), (TX1 + e, TY1 + e, TZ), m_red, bevel=0.006)
    loop = [(TX0 - e, TY0 - e), (TX1 + e, TY0 - e), (TX1 + e, TY1 + e), (TX0 - e, TY1 + e)]
    drape(C, "clothskirt", loop, TZ - 0.006, CLOTH_Z, m_red, amp=0.024, wl=0.17, closed=True, amp_top=0.004)
    drape(C, "clothhem", loop, CLOTH_Z + 0.075, CLOTH_Z + 0.03, m_goldp, amp=0.024, wl=0.17, closed=True, off=0.003, zref=(TZ - 0.006, CLOTH_Z), nz=1, amp_top=0.004)
    # gavel on its block (head, handle and bands are parented to "gavelRoot", an empty at the grip end of the handle), brass bell
    GV = (0.0, 1.10); GE = (0.13, 1.33, TZ + 0.014)
    CY(C, "gavelBlock", (GV[0], GV[1], TZ), (GV[0], GV[1], TZ + 0.025), 0.078, m_mah, 28)
    root = bpy.data.objects.new("gavelRoot", None); C.objects.link(root); root.location = GE
    gp = [bk.cyl("gavelHead", (GV[0] - 0.06, GV[1], TZ + 0.056), (GV[0] + 0.06, GV[1], TZ + 0.056), 0.031, m_oak, 20), bk.cyl("gavelHandle", (GV[0], GV[1], TZ + 0.056), GE, 0.011, m_oak, 10)]
    for sg in (-1, 1): gp.append(bk.cyl("gavelBand", (GV[0] + sg * 0.03, GV[1], TZ + 0.056), (GV[0] + sg * 0.042, GV[1], TZ + 0.056), 0.033, m_brass, 20))
    for o in gp:
        bk.move(o, C); o.parent = root; o.matrix_parent_inverse = Matrix.Translation(GE).inverted()
    BL = (-0.45, 1.10)
    CY(C, "bellBase", (BL[0], BL[1], TZ), (BL[0], BL[1], TZ + 0.012), 0.068, m_dark, 24)
    sphere(C, "bell", (BL[0], BL[1], TZ + 0.012), 0.058, m_brass, 24, 14, scale=(1, 1, 0.85)); CY(C, "bellButton", (BL[0], BL[1], TZ + 0.055), (BL[0], BL[1], TZ + 0.078), 0.008, m_brass, 10)
    sphere(C, "bellKnob", (BL[0], BL[1], TZ + 0.08), 0.011, m_brass, 10, 6)
    # water jug and glasses, papers, coloured folders, pens, blank brass name plates, a desk lamp at the right end
    JG = (-1.36, 1.40)
    CY(C, "tray", (JG[0], JG[1] - 0.03, TZ), (JG[0], JG[1] - 0.03, TZ + 0.008), 0.11, m_brass, 28)
    CY(C, "jug", (JG[0], JG[1], TZ + 0.008), (JG[0], JG[1], TZ + 0.2), 0.052, m_water, 24); torus(C, "jugrim", (JG[0], JG[1], TZ + 0.2), 0.052, 0.006, m_water)
    torus(C, "jughandle", (JG[0] - 0.062, JG[1], TZ + 0.12), 0.04, 0.007, m_water, rot=(math.pi / 2, 0, 0), seg=20)
    for cx in CHAIRS:
        CY(C, "glass", (cx - 0.3, 1.18, TZ), (cx - 0.3, 1.18, TZ + 0.1), 0.03, m_water, 16)
        for i in range(6):
            p = bk.box("paper", -0.105, -0.148, 0, 0.105, 0.148, 0.0022, m_paper); p.location = (cx - 0.07 + rs.uniform(-0.02, 0.02), 1.38 + rs.uniform(-0.015, 0.015), TZ + 0.0015 + i * 0.0024); p.rotation_euler = (0, 0, rs.uniform(-0.12, 0.12)); bk.move(p, C)
        for i, col in enumerate(([TEAL, YEL], [PUR, GRN, ORG], [PNK, ROYAL])[CHAIRS.index(cx)]):
            p = bk.box("folder", -0.115, -0.155, 0, 0.115, 0.155, 0.011, cm(col, 0.55, 0.1), bevel=0.003); p.location = (cx + 0.34, 1.39, TZ + 0.006 + i * 0.012); p.rotation_euler = (0, 0, 0.12 * i - 0.1); bk.move(p, C)
        CY(C, "pen", (cx - 0.13, 1.31, TZ + 0.022), (cx - 0.02, 1.4, TZ + 0.022), 0.006, cm([ROYAL, RED, GRN][int(cx) + 1], 0.3, 0.5), 8)
        npl = bk.box("nameplate", -0.11, -0.006, -0.03, 0.11, 0.006, 0.03, m_brass, bevel=0.002); npl.location = (cx + 0.36, 0.985, TZ + 0.036); npl.rotation_euler = (-0.35, 0, 0); bk.move(npl, C)
        B(C, "nameplatefoot", (cx + 0.25, 0.975, TZ), (cx + 0.47, 1.01, TZ + 0.008), m_mah)
    LP = (1.37, 1.06)
    CY(C, "lampbase", (LP[0], LP[1], TZ), (LP[0], LP[1], TZ + 0.02), 0.07, m_brass, 24); CY(C, "lampstem", (LP[0], LP[1], TZ + 0.02), (LP[0], LP[1], TZ + 0.27), 0.009, m_brass, 10)
    cone(C, "lampshade", (LP[0], LP[1], TZ + 0.31), 0.105, 0.045, 0.11, bk.pbr("emp_lampshade", "#ffb21a", rough=0.5, noise=0.05, bump=0.0, emis="#ff9a1a", emis_s=1.6), 28, cap=False)
    sphere(C, "lampbulb", (LP[0], LP[1], TZ + 0.29), 0.025, bk.emit("emp_bulb", "#ffe2a8", 14.0), 10, 6)
    L(C, "desklamp", "POINT", (LP[0], LP[1], TZ + 0.22), 9, (1.0, 0.85, 0.6), size=0.03)

    # ------------- three high-backed royal-blue chairs (seat front at y 1.97, behind the officials' plane y = 1.95)
    for cx in CHAIRS:
        B(C, "chairseat", (cx - 0.27, 1.97, 0.39), (cx + 0.27, 2.22, 0.48), m_blue, bevel=0.03)
        B(C, "chairback", (cx - 0.26, 2.135, 0.5), (cx + 0.26, 2.2, 1.21), m_blue, bevel=0.03)
        B(C, "chairrail", (cx - 0.3, 2.125, 1.19), (cx + 0.3, 2.21, 1.25), m_mah, bevel=0.012); B(C, "chairframe", (cx - 0.27, 1.98, 0.33), (cx + 0.27, 2.21, 0.4), m_mah)
        for sg in (-1, 1):
            B(C, "chairpost", (cx + sg * 0.285 - 0.025, 2.14, 0), (cx + sg * 0.285 + 0.025, 2.2, 1.2), m_mah, bevel=0.006); B(C, "chairleg", (cx + sg * 0.25 - 0.025, 1.985, 0), (cx + sg * 0.25 + 0.025, 2.035, 0.34), m_mah, bevel=0.006)
            sphere(C, "chairfinial", (cx + sg * 0.285, 2.17, 1.275), 0.032, m_gold, 12, 8)
        for i in range(3):
            for j in range(3): sphere(C, "chairstud", (cx - 0.15 + i * 0.15, 2.134, 0.68 + j * 0.2), 0.013, m_gold, 8, 5)

    # ------------- right wall: unit of coloured ring binders, a coat stand in the back corner, pictures, a plant
    UY0, UY1, UXf, UH = 0.45, 1.85, X1 - 0.38, 2.05
    for (a, b) in [((X1 - 0.03, UY0, 0), (X1, UY1, UH)), ((UXf, UY0, 0), (X1, UY0 + 0.03, UH)), ((UXf, UY1 - 0.03, 0), (X1, UY1, UH)), ((UXf - 0.01, UY0 - 0.01, UH - 0.04), (X1, UY1 + 0.01, UH)), ((UXf, UY0, 0), (X1, UY1, 0.09))]: B(C, "unit", a, b, m_oak, bevel=0.004)
    bcols = [RED, ROYAL, YEL, GRN, ORG, PUR, TEAL, PNK]; bind = {}; extra = []
    for k in range(5):
        z = 0.09 + k * 0.385
        if k: B(C, "unitshelf", (UXf + 0.01, UY0 + 0.03, z - 0.025), (X1 - 0.03, UY1 - 0.03, z), m_oak)
        y = UY0 + 0.045
        while y < UY1 - 0.11:
            w = rs.uniform(0.055, 0.08); hh = rs.uniform(0.3, 0.325); col = rs.choice(bcols)
            if rs.random() < 0.1: y += rs.uniform(0.05, 0.1); continue
            bind.setdefault(col, []).append(bk.box("binder", UXf + 0.035, y, z, X1 - 0.05, y + w, z + hh, cm(col, 0.45, 0.25)))
            extra.append(bk.box("blabel", UXf + 0.032, y + 0.01, z + 0.15, UXf + 0.036, y + w - 0.01, z + 0.25, m_paper))
            extra.append(bk.cyl("bring", (UXf + 0.031, y + w / 2, z + 0.06), (UXf + 0.036, y + w / 2, z + 0.06), 0.012, m_brass, 10))
            y += w + 0.004
    for col, obs in bind.items(): bk.move(bk.join(obs, "binders" + col) if len(obs) > 1 else obs[0], C)
    bpy.ops.object.select_all(action="DESELECT")
    for o in extra: o.select_set(True)
    bpy.context.view_layer.objects.active = extra[0]; bpy.ops.object.transform_apply(location=True, rotation=True, scale=True); bpy.ops.object.join(); extra[0].name = "binderlabels"; bk.move(extra[0], C)
    for (y, col) in [(0.75, TEAL), (1.02, RED)]: B(C, "boxfile", (UXf + 0.04, y, UH), (X1 - 0.04, y + 0.24, UH + 0.11), cm(col, 0.6, 0.1), bevel=0.006)
    sphere(C, "unitball", (X1 - 0.2, 1.55, UH + 0.11), 0.11, bk.pbr("emp_ball", "#f6f3ea", rough=0.35, noise=0.0, nscale=9, base2="#f0462a", coat=0.3, bump=0.0), 24, 14)
    KX, KY = 2.68, 2.18   # coat stand with a coat, a striped scarf and a hat
    CY(C, "coatpole", (KX, KY, 0), (KX, KY, 1.86), 0.022, m_mah, 12); CY(C, "coatbase", (KX, KY, 0), (KX, KY, 0.035), 0.18, m_mah, 28)
    for k in range(6):
        a = k * math.pi / 3 + 0.3; CY(C, "coathook", (KX, KY, 1.66), (KX + 0.13 * math.cos(a), KY + 0.13 * math.sin(a), 1.76), 0.009, m_brass, 8)
    B(C, "coat", (KX - 0.2, KY - 0.2, 0.72), (KX + 0.2, KY - 0.08, 1.7), bk.pbr("emp_coat", TEAL, rough=0.8, noise=0.12, bump=0.3, bscale=180), bevel=0.05)
    B(C, "coatcollar", (KX - 0.09, KY - 0.215, 1.5), (KX + 0.09, KY - 0.19, 1.7), bk.pbr("emp_coatcollar", "#0a8394", rough=0.8, noise=0.1, bump=0.3, bscale=180), bevel=0.01)
    m_scarf = bk.imgmat("emp_scarf", kit.stripes_png(TP + "scarf", [RED, "#fbf5e6"], n=10, horiz=True), rough=0.9, closest=True)
    kit.tplane("scarf", 0.14, 0.95, (KX - 0.215, KY + 0.02, 1.25), (math.pi / 2, 0, math.pi / 2), m_scarf, C)
    m_hat = bk.pbr("emp_hat", PUR, rough=0.7, noise=0.1, bump=0.2, bscale=200)
    CY(C, "hatbrim", (KX, KY, 1.86), (KX, KY, 1.872), 0.14, m_hat, 28); sphere(C, "hatcrown", (KX, KY, 1.87), 0.095, m_hat, 20, 12, scale=(1, 1, 0.95)); CY(C, "hatband", (KX, KY, 1.872), (KX, KY, 1.9), 0.097, cm(YEL, 0.6, 0.0), 28)
    framed(C, "right", -0.75, 1.68, 0.5, 0.66, pics[1], m_gold, m_paper); framed(C, "right", -2.2, 1.68, 0.84, 0.56, pics[5], m_gold, m_paper)
    plant(C, 2.55, -0.1, bk.pbr("emp_pot2", YEL, rough=0.25, noise=0.06, coat=0.6, bump=0.0), m_leaf, m_leaf2, rs, n=26, top=1.35, pot_r=0.18, pot_h=0.38, spread=0.24)

    # ------------- left wall: a bench with cushions, pictures, the big plant by the window
    B(C, "benchseat", (X0 + 0.03, -3.3, 0.41), (X0 + 0.45, -1.7, 0.46), m_oak, bevel=0.008); B(C, "benchback", (X0 + 0.03, -3.3, 0.6), (X0 + 0.07, -1.7, 0.92), m_oak, bevel=0.008)
    for y in (-3.24, -2.5, -1.76):
        B(C, "benchleg", (X0 + 0.38, y - 0.025, 0), (X0 + 0.43, y + 0.025, 0.41), m_mah); B(C, "benchpost", (X0 + 0.03, y - 0.025, 0), (X0 + 0.08, y + 0.025, 0.92), m_mah)
    for (y, col) in [(-3.0, TEAL), (-2.5, YEL), (-2.0, PNK)]: B(C, "cushion", (X0 + 0.08, y - 0.23, 0.46), (X0 + 0.44, y + 0.23, 0.55), bk.pbr("emp_cush" + col, col, rough=0.9, noise=0.12, bump=0.3, bscale=200), bevel=0.035)
    framed(C, "left", -2.5, 1.7, 0.84, 0.56, pics[0], m_gold, m_paper); framed(C, "left", -0.75, 1.68, 0.5, 0.66, pics[3], m_gold, m_paper); framed(C, "left", 0.25, 1.68, 0.5, 0.66, pics[2], m_gold, m_paper)
    plant(C, -2.46, 1.32, bk.pbr("emp_pot1", TEAL, rough=0.25, noise=0.06, coat=0.6, bump=0.0), m_leaf, m_leaf2, rs, n=34, top=1.6, pot_r=0.21, pot_h=0.44, spread=0.3)

    # ------------- wall lamps (brass arm, warm globe) on the side walls
    m_globe = bk.emit("emp_sconce", "#ffd9a0", 6.0)
    def sconce(p, d):
        B(C, "sconceplate", (p[0] - 0.04, p[1] - 0.04, p[2] - 0.1), (p[0] + 0.04, p[1] + 0.04, p[2] + 0.06), m_brass, bevel=0.01)
        q = (p[0] + d[0] * 0.14, p[1] + d[1] * 0.14, p[2]); CY(C, "sconcearm", p, q, 0.01, m_brass, 8); CY(C, "sconcecup", (q[0], q[1], q[2] - 0.01), (q[0], q[1], q[2] + 0.04), 0.03, m_brass, 12)
        sphere(C, "sconceglobe", (q[0], q[1], q[2] + 0.1), 0.07, m_globe, 14, 10)
        L(C, "sconcelight", "POINT", (q[0] + d[0] * 0.12, q[1] + d[1] * 0.12, q[2] + 0.12), 7, (1.0, 0.86, 0.62), size=0.07)
    for y in (-1.55, 1.05): sconce((X0 + 0.02, y, 1.82), (1, 0))
    for y in (-1.4, 0.05): sconce((X1 - 0.02, y, 1.82), (-1, 0))

    # ------------- lights: sun through the window, sky light, two pendants over the table, downlights, soft fills
    sun = bpy.data.lights.new("sun", "SUN"); sun.energy = 9.0; sun.angle = math.radians(1.2); sun.color = (1.0, 0.94, 0.82)
    so = bpy.data.objects.new("sun", sun); C.objects.link(so); so.rotation_euler = (math.radians(62), 0, math.radians(222))
    L(C, "skylight", "AREA", (wc, Y1 - 0.02, (WZ0 + WZ1) / 2), 90, (0.86, 0.94, 1.0), size=WX1 - WX0 - 0.1, size_y=WZ1 - WZ0 - 0.1, look=(-0.6, -1.0, 0.7))
    m_enamel = bk.pbr("emp_pendant", TEAL, rough=0.25, noise=0.05, bump=0.0, coat=0.6); m_bulb = bk.emit("emp_pbulb", "#ffe6b8", 16.0)
    for x in (-0.8, 0.8):
        CY(C, "pendantrod", (x, 1.25, 2.4), (x, 1.25, H - 0.15), 0.008, m_brass, 8); CY(C, "pendantrose", (x, 1.25, H - 0.17), (x, 1.25, H - 0.15), 0.05, m_brass, 16)
        cone(C, "pendantshade", (x, 1.25, 2.335), 0.2, 0.045, 0.17, m_enamel, 32, cap=False); sphere(C, "pendantbulb", (x, 1.25, 2.29), 0.045, m_bulb, 12, 8)
        L(C, "pendant", "POINT", (x, 1.25, 2.2), 11, (1.0, 0.88, 0.68), size=0.08)
    m_dl = bk.emit("emp_dglow", "#fff0d8", 6.0)
    for (x, y, e_) in [(-1.4, -0.7, 21), (1.4, -0.7, 21), (-1.4, -2.0, 18), (1.4, -2.0, 18), (0.0, -3.0, 10), (-0.2, 2.0, 14), (2.2, 1.9, 17), (-2.3, -3.0, 7), (2.3, -3.0, 7)]:
        CY(C, "dlring", (x, y, H - 0.016), (x, y, H), 0.115, m_brass, 24); CY(C, "dlight", (x, y, H - 0.02), (x, y, H - 0.004), 0.09, m_dl, 24)
        L(C, "dl", "AREA", (x, y, H - 0.03), e_, (1.0, 0.93, 0.80), size=0.3)
    L(C, "fill", "AREA", (0.7, -3.5, 2.2), 34, (1.0, 0.97, 0.92), size=2.6, look=(0, 1.2, 1.0))
    L(C, "fillL", "AREA", (-2.2, -3.0, 1.5), 11, (0.95, 0.97, 1.0), size=1.8, look=(0.3, 1.6, 1.1))
    L(C, "fillBack", "AREA", (0.3, 1.9, 2.55), 14, (1.0, 0.95, 0.88), size=2.0, look=(-0.1, -2.6, 0.9))   # for the reverse shot
    w = bpy.data.worlds.new("emp_world"); sc.world = w
    try: w.use_nodes = True
    except Exception: pass
    bg = w.node_tree.nodes.get("Background"); bg.inputs[0].default_value = (0.30, 0.55, 1.0, 1); bg.inputs[1].default_value = 0.6
    try: w.cycles.sampling_method = "NONE"
    except Exception: pass
    return C

def check(C):
    """nothing may stand on the free floor; list what is near the officials' plane (y = 1.95) and could meet a card"""
    dg = bpy.context.evaluated_depsgraph_get(); bad = {}; near = {}
    for ob in C.all_objects:
        if ob.type != "MESH" or ob.name in ("floor", "ceiling") or ob.name.startswith("wall"): continue
        ev = ob.evaluated_get(dg); me = ev.to_mesh(); M = ev.matrix_world
        for v in me.vertices:
            p = M @ v.co
            if FREE[0] + 1e-4 < p.x < FREE[1] - 1e-4 and FREE[2] + 1e-4 < p.y < FREE[3] - 1e-4 and p.z < 2.3: bad[ob.name] = tuple(round(c, 3) for c in p)
            if -1.45 < p.x < 1.45 and 1.7 < p.y < 2.1 and p.z < 1.8:
                n = near.setdefault(ob.name, [9, -9, 9, -9]); n[0] = min(n[0], p.y); n[1] = max(n[1], p.y); n[2] = min(n[2], p.z); n[3] = max(n[3], p.z)
        ev.to_mesh_clear()
    print("FREE FLOOR VIOLATIONS:", bad if bad else "none")
    print("NEAR y 1.7..2.1 (x -1.45..1.45, z < 1.8) [ymin, ymax, zmin, zmax]:", {k: [round(c, 3) for c in v] for k, v in near.items()})

if __name__ == "__main__":
    sc = bk.reset(); C = build(sc); bk.setup_render(sc); check(C)
    os.makedirs("/home/user/empa/sets", exist_ok=True)
    bpy.ops.file.pack_all()
    bpy.ops.wm.save_as_mainfile(filepath="/home/user/empa/sets/despacho.blend")
    print("SAVED", len(C.all_objects), "objects")
