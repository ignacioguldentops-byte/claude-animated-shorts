# Geometry builders for the village set (pueblo.py): roof tiles, houses with openings, doors, windows, rejas, balconies,
# shutters, lanterns, plants (geraniums, bougainvillea, lemon / orange / fig trees, vegetables) and small props.
# Everything is built in one bmesh per object (estadio.MB) in a local frame (s.M), plants as shared meshes (instances).
import bpy, bmesh, math, random
import numpy as np
from mathutils import Vector, Matrix
import bk
from estadio import MB

V = Vector

class PB(MB):
    """MB + UV offset, leaves, curved tiles, tubes, arcs"""
    def __init__(s, name, M=None, uvo=(0.0, 0.0)):
        super().__init__(name); s.M = M; s.uvo = uvo
    def face(s, pts, mat, uvs=None, smooth=False):
        if uvs is None:
            p = [V(q) for q in pts]; n = (p[1] - p[0]).cross(p[2] - p[0])
            ax = max(range(3), key=lambda i: abs(n[i])) if n.length > 1e-12 else 2
            uvs = [((q.x + s.uvo[0], q.y + s.uvo[1]) if ax == 2 else (q.x + s.uvo[0], q.z + s.uvo[1]) if ax == 1 else (q.y + s.uvo[0], q.z + s.uvo[1])) for q in p]
        return MB.face(s, pts, mat, uvs, smooth)
    def T(s, p): return s.M @ V(p) if s.M else V(p)
    def poly(s, pts, mat, smooth=True):
        """a free polygon in world/local space without box UVs (leaves, cloth): planar UV from the first edge"""
        vs = [s.bm.verts.new(s.T(p)) for p in pts]
        try: f = s.bm.faces.new(vs)
        except ValueError: return None
        f.material_index = s._mi(mat); f.smooth = smooth
        p0 = V(pts[0]); e = (V(pts[1]) - p0); e = e.normalized() if e.length > 1e-9 else V((1, 0, 0))
        n = (V(pts[1]) - p0).cross(V(pts[2]) - p0); n = n.normalized() if n.length > 1e-12 else V((0, 0, 1)); b = n.cross(e)
        for l, p in zip(f.loops, pts): q = V(p) - p0; l[s.uv].uv = (q.dot(e), q.dot(b))
        return f
    def leaf(s, c, n, t, L, W, mat, kind="ell", cup=0.25):
        """a leaf polygon centred at its base c, pointing along t, facing n"""
        n = V(n).normalized(); t = (V(t) - n * V(t).dot(n)); t = t.normalized() if t.length > 1e-6 else n.orthogonal().normalized(); b = n.cross(t); c = V(c)
        if kind == "ell": prof = [(0, 0), (0.25, 0.42), (0.6, 0.5), (0.88, 0.28), (1.0, 0), (0.88, -0.28), (0.6, -0.5), (0.25, -0.42)]
        elif kind == "round": prof = [(0, 0)] + [(0.5 + 0.5 * math.cos(a), 0.55 * math.sin(a) * (1 + 0.08 * math.cos(a * 7))) for a in np.linspace(math.pi * 0.85, -math.pi * 0.85, 11)]
        elif kind == "lobed":
            prof = [(0, 0)]
            for a in np.linspace(math.pi * 0.8, -math.pi * 0.8, 21):
                rr = 0.5 * (0.62 + 0.38 * abs(math.cos(a * 2.5)))
                prof.append((0.45 + rr * math.cos(a) * 1.1, rr * math.sin(a) * 1.25))
        elif kind == "bract": prof = [(0, 0), (0.3, 0.45), (0.75, 0.42), (1.0, 0.0), (0.75, -0.42), (0.3, -0.45)]
        elif kind == "lettuce":
            prof = [(0, 0)] + [(0.5 + 0.5 * math.cos(a), 0.6 * math.sin(a) * (1 + 0.12 * math.sin(a * 9))) for a in np.linspace(math.pi * 0.9, -math.pi * 0.9, 13)]
        else: prof = [(0, 0), (0.5, 0.5), (1, 0), (0.5, -0.5)]
        pts = [c + t * (u * L) + b * (v * W) + n * (cup * L * (v * v * 2 + u * u * 0.3) - 0.0) for (u, v) in prof]
        return s.poly(pts, mat)
    def tile(s, p0, p1, X, Nn, r0, r1, mat, up, n=5, end=False, thick=0.014):
        """a curved clay tile: half a cone between axis points p0 and p1, arc above (cobija) or below (canal) the axis"""
        p0, p1, X, Nn = V(p0), V(p1), V(X), V(Nn); sg = 1 if up else -1
        offs = [X * math.cos(math.pi * i / n) + Nn * (sg * math.sin(math.pi * i / n)) for i in range(n + 1)]
        A = [s.bm.verts.new(s.T(p0 + o * r0)) for o in offs]; B = [s.bm.verts.new(s.T(p1 + o * r1)) for o in offs]; mi = s._mi(mat)
        for i in range(n):
            f = s.bm.faces.new([A[i], A[i + 1], B[i + 1], B[i]]); f.material_index = mi; f.smooth = True
            for l, u in zip(f.loops, [(i / n, 0), ((i + 1) / n, 0), ((i + 1) / n, 1), (i / n, 1)]): l[s.uv].uv = u
        if end:
            C_ = [s.bm.verts.new(s.T(p0 + o * (r0 - thick) + (p1 - p0).normalized() * 0.01)) for o in offs]
            for i in range(n):
                f = s.bm.faces.new([A[i], C_[i], C_[i + 1], A[i + 1]]); f.material_index = mi
            for i in range(n):
                f = s.bm.faces.new([C_[i], B[i], B[i + 1], C_[i + 1]]) if False else None
    def tube(s, pts, r, mat, n=6):
        for a, b in zip(pts[:-1], pts[1:]): s.cyl(a, b, r, mat, n, cap=False)
    def arc(s, c, r, a0, a1, rr, mat, ax="y", n=10, tn=5):
        """an iron scroll: arc of a circle of radius r around c in the plane perpendicular to ax (local)"""
        c = V(c); pts = []
        for k in range(n + 1):
            a = a0 + (a1 - a0) * k / n
            if ax == "y": pts.append(c + V((r * math.cos(a), 0, r * math.sin(a))))
            elif ax == "x": pts.append(c + V((0, r * math.cos(a), r * math.sin(a))))
            else: pts.append(c + V((r * math.cos(a), r * math.sin(a), 0)))
        s.tube(pts, rr, mat, tn)
    def ring(s, c, R, rr, mat, ax="y", n=12):
        s.arc(c, R, 0, 2 * math.pi, rr, mat, ax, n)

def place(C, me, mat4, name):
    ob = bpy.data.objects.new(name, me); ob.matrix_world = mat4; C.objects.link(ob); return ob

def TRS(loc, yaw=0.0, sc=1.0, tilt=(0.0, 0.0)):
    return Matrix.Translation(V(loc)) @ Matrix.Rotation(yaw, 4, "Z") @ Matrix.Rotation(tilt[0], 4, "X") @ Matrix.Rotation(tilt[1], 4, "Y") @ Matrix.Scale(sc, 4)

# ================================================================= roofs
def roof_slope(s, M, x0, x1, ye, ze, d, th, Ls, rs, ts=1.0, eave=True):
    """tiles of one slope: eave line along x at (ye, ze), rising towards y*d with angle th for slope length Ls"""
    U = V((0, d * math.cos(th), math.sin(th))); Nn = V((0, -d * math.sin(th), math.cos(th))); X = V((1, 0, 0))
    P = lambda x, sl: V((x, ye, ze)) + U * sl
    pitch, Lt, cw = 0.33 * ts, 0.42 * ts, 0.21 * ts
    rc0, rc1, rb0, rb1 = 0.085 * ts, 0.102 * ts, 0.095 * ts, 0.08 * ts
    # underlay so no light leaks between tiles
    a, b = P(x0, 0.03), P(x1, 0.03); c, e = P(x1, Ls), P(x0, Ls)
    if d > 0: s.face([a, b, c, e], M["underlay"])
    else: s.face([b, a, e, c], M["underlay"])
    nr = int(Ls / pitch) + 1; nc = int((x1 - x0) / cw) + 1
    tm = M["tiles"]
    for k in range(nr):
        s0 = k * pitch; s1 = min(s0 + Lt, Ls + 0.05)
        if s1 - s0 < 0.08 * ts: continue
        for j in range(nc):
            xc = x0 + cw * 0.5 + j * cw + rs.uniform(-0.006, 0.006) * ts
            if xc > x1 - cw * 0.3: continue
            lift = 0.022 * ts; tc = M.get("tiles_c", tm); m = tc[rs.randrange(len(tc))]
            s.tile(P(xc, s0) + Nn * (rc0 + lift), P(xc, s1) + Nn * rc1, X, Nn, rc0, rc1, m, False, 5, end=(k == 0 and eave))
            xb = xc + cw * 0.5
            if xb < x1 - cw * 0.3:
                m = tm[rs.randrange(len(tm))]
                s.tile(P(xb, s0) + Nn * (0.085 * ts + lift + 0.01 * ts), P(xb, s1) + Nn * (0.085 * ts), X, Nn, rb0, rb1, m, True, 5, end=(k == 0 and eave))

def ridge(s, M, x0, x1, y, z, rs, ts=1.0, ax="x"):
    L = 0.42 * ts; p = 0.36 * ts; n = int((x1 - x0) / p) + 1
    for k in range(n):
        a = x0 + k * p; b = min(a + L, x1 + 0.05)
        if ax == "x": s.tile((a, y, z + 0.02 * ts), (b, y, z), (0, 1, 0), (0, 0, 1), 0.115 * ts, 0.10 * ts, M["tiles"][rs.randrange(len(M["tiles"]))], True, 6)
        else: s.tile((y, a, z + 0.02 * ts), (y, b, z), (1, 0, 0), (0, 0, 1), 0.115 * ts, 0.10 * ts, M["tiles"][rs.randrange(len(M["tiles"]))], True, 6)

def gable_roof(s, M, W, D, H, rs, ts=1.0, ov=0.35, th=math.radians(21), back=True, sideov=0.12):
    """local house frame: facade at y=0 (x 0..W), body y 0..D; ridge along x at y=D/2"""
    yr = D / 2; Ls = (yr + ov) / math.cos(th); zr = H + (yr + ov) * math.tan(th)
    roof_slope(s, M, -sideov, W + sideov, -ov, H, 1, th, Ls, rs, ts)
    if back: roof_slope(s, M, -sideov, W + sideov, D + ov, H, -1, th, Ls, rs, ts)
    ridge(s, M, -sideov, W + sideov, yr, zr + 0.075 * ts, rs, ts)
    for x in (0.0, W):                                         # gable triangles
        s.face([(x, 0, H), (x, D, H), (x, yr, zr)] if x == 0 else [(x, D, H), (x, 0, H), (x, yr, zr)], M["wallg"])
    # eave cornice (two corbelled courses) under the front tiles
    s.box(-sideov, -0.13, H - 0.30, W + sideov, 0.0, H - 0.17, M["cornice"]); s.box(-sideov, -0.26, H - 0.17, W + sideov, 0.0, H - 0.04, M["cornice"])
    if back: s.box(-sideov, D, H - 0.17, W + sideov, D + 0.26, H - 0.04, M["cornice"])
    return zr

def chimney(s, M, x, y, z0, z1, rs):
    s.box(x - 0.28, y - 0.28, z0, x + 0.28, y + 0.28, z1, M["wallg"])
    s.box(x - 0.33, y - 0.33, z1, x + 0.33, y + 0.33, z1 + 0.06, M["cornice"])
    for sx in (-1, 1): s.tile((x - 0.3, y + sx * 0.06, z1 + 0.2), (x + 0.3, y + sx * 0.06, z1 + 0.2), (0, sx, 0), (0, 0, 1), 0.12, 0.12, M["tiles"][0], True, 5)
    for dx in (-0.25, 0.22): s.box(x + dx, y - 0.05, z1 + 0.06, x + dx + 0.04, y + 0.05, z1 + 0.22, M["brick"])

# ================================================================= openings
def facade_with_holes(s, x0, x1, z0, z1, holes, mat, y=0.0):
    xs = sorted(set([x0, x1] + [h[0] for h in holes] + [h[1] for h in holes])); zs = sorted(set([z0, z1] + [h[2] for h in holes] + [h[3] for h in holes]))
    for i in range(len(xs) - 1):
        for j in range(len(zs) - 1):
            cx = (xs[i] + xs[i + 1]) / 2; cz = (zs[j] + zs[j + 1]) / 2
            if any(h[0] < cx < h[1] and h[2] < cz < h[3] for h in holes): continue
            s.face([(xs[i], y, zs[j]), (xs[i + 1], y, zs[j]), (xs[i + 1], y, zs[j + 1]), (xs[i], y, zs[j + 1])], mat)

def reveal(s, x0, x1, z0, z1, rd, mat, bottom=True):
    e = 0.004
    s.box(x0, 0, z0, x0 + e, rd, z1, mat); s.box(x1 - e, 0, z0, x1, rd, z1, mat); s.box(x0, 0, z1 - e, x1, rd, z1, mat)
    if bottom: s.box(x0, 0, z0, x1, rd, z0 + e, mat)

def frame_band(s, x0, x1, z0, z1, mat, w=0.12, bottom=False):
    t = 0.012
    s.box(x0 - w, -t, z0, x0, 0, z1 + w, mat); s.box(x1, -t, z0, x1 + w, 0, z1 + w, mat); s.box(x0, -t, z1, x1, 0, z1 + w, mat)
    if bottom: s.box(x0 - w, -t, z0 - w, x1 + w, 0, z0, mat)

def door(s, M, x0, x1, z1, rd, paint, rs, split=False, arch=False):
    """planked door at depth rd in the opening x0..x1, z 0..z1: wooden frame, two leaves, iron studs, knocker, handle"""
    w = x1 - x0; fw = 0.07
    s.box(x0, rd, 0, x0 + fw, rd + 0.09, z1, M["wood"]); s.box(x1 - fw, rd, 0, x1, rd + 0.09, z1, M["wood"]); s.box(x0, rd, z1 - fw, x1, rd + 0.09, z1, M["wood"])
    xm = (x0 + x1) / 2
    for (a, b) in ((x0 + fw, xm - 0.003), (xm + 0.003, x1 - fw)):
        s.box(a, rd + 0.02, 0.02, b, rd + 0.07, z1 - fw, paint)
        for zz in (0.32, 1.0, 1.62):                                     # raised panels / battens
            s.box(a + 0.05, rd + 0.008, zz, b - 0.05, rd + 0.02, zz + 0.42, paint)
        for zz in (0.25, 0.85, 1.48, z1 - 0.2):                          # studs
            for k in range(3):
                xx = a + (b - a) * (k + 0.5) / 3; s.sphere((xx, rd + 0.004, zz), 0.013, M["iron"], 6, 4)
    s.ring((xm + 0.13, rd - 0.015, 1.18), 0.055, 0.008, M["brass"], "y", 12); s.sphere((xm + 0.13, rd + 0.0, 1.235), 0.02, M["brass"], 8, 5)
    s.cyl((xm - 0.09, rd - 0.03, 1.02), (xm - 0.09, rd + 0.02, 1.02), 0.012, M["iron"], 8); s.sphere((xm - 0.09, rd - 0.035, 1.02), 0.022, M["iron"], 8, 5)
    s.box(xm - 0.1, rd + 0.0, 0.98, xm - 0.06, rd + 0.02, 1.08, M["iron"])
    s.box(x0 - 0.12, -0.24, 0, x1 + 0.12, rd, 0.09, M["slab"])                 # threshold step

def window(s, M, x0, x1, z0, z1, rd, frame, rs, shutters=None, curtain=None, sill=True, panes=3):
    """glazed casement at depth rd: painted frame, glazing bars, glass, curtain behind; optional open shutters on the facade"""
    fw = 0.055
    s.box(x0, rd, z0, x0 + fw, rd + 0.07, z1, frame); s.box(x1 - fw, rd, z0, x1, rd + 0.07, z1, frame)
    s.box(x0, rd, z0, x1, rd + 0.07, z0 + fw, frame); s.box(x0, rd, z1 - fw, x1, rd + 0.07, z1, frame)
    xm = (x0 + x1) / 2; s.box(xm - 0.025, rd + 0.005, z0, xm + 0.025, rd + 0.065, z1, frame)
    for k in range(1, panes):
        zz = z0 + (z1 - z0) * k / panes; s.box(x0, rd + 0.02, zz - 0.012, x1, rd + 0.05, zz + 0.012, frame)
    s.face([(x0, rd + 0.035, z0), (x1, rd + 0.035, z0), (x1, rd + 0.035, z1), (x0, rd + 0.035, z1)], M["glass"])
    cm = curtain or M["curtain"][rs.randrange(len(M["curtain"]))]
    s.face([(x0, rd + 0.14, z0), (x1, rd + 0.14, z0), (x1, rd + 0.14, z1), (x0, rd + 0.14, z1)], cm, uvs=[(0, 0), (x1 - x0, 0), (x1 - x0, z1 - z0), (0, z1 - z0)])
    if sill: s.box(x0 - 0.06, -0.07, z0 - 0.05, x1 + 0.06, rd, z0 + 0.0, M["slab"])
    if shutters: shutter_pair(s, M, x0, x1, z0, z1, shutters)

def shutter_pair(s, M, x0, x1, z0, z1, mat, gap=0.07):
    """two louvred shutters opened flat against the facade either side of the opening"""
    sw = (x1 - x0) / 2
    for (a, b) in ((x0 - gap - sw, x0 - gap), (x1 + gap, x1 + gap + sw)):
        y0, y1 = -0.045, -0.006; f = 0.045
        s.box(a, y0, z0, a + f, y1, z1, mat); s.box(b - f, y0, z0, b, y1, z1, mat); s.box(a, y0, z0, b, y1, z0 + f, mat); s.box(a, y0, z1 - f, b, y1, z1, mat)
        zm = (z0 + z1) / 2; s.box(a, y0, zm - 0.02, b, y1, zm + 0.02, mat)
        s.box(a + f, -0.012, z0 + f, b - f, -0.004, z1 - f, M["dark"])
        z = z0 + f + 0.01
        while z < z1 - f - 0.05:
            if abs(z - zm) > 0.04: s.face([(a + f, -0.012, z), (b - f, -0.012, z), (b - f, -0.04, z + 0.05), (a + f, -0.04, z + 0.05)], mat)
            z += 0.045
        for zz in (z0 + 0.12, z1 - 0.12): s.box(a if a < x0 else b - 0.04, -0.05, zz - 0.012, (a + 0.04) if a < x0 else b, -0.044, zz + 0.012, M["iron"])

def reja(s, M, x0, x1, z0, z1, dy=0.22, shelf=True):
    """projecting wrought-iron window grille with a shelf for pots and scrolls on top"""
    I = M["iron"]; r = 0.008; xa, xb = x0 - 0.05, x1 + 0.05; zb, zt = z0 - 0.1, z1 + 0.06
    n = max(4, int((xb - xa) / 0.105))
    for k in range(n + 1):
        x = xa + (xb - xa) * k / n; s.cyl((x, -dy, zb), (x, -dy, zt), r, I, 6)
    for x in (xa, xb):
        for z in (zb, zt): s.cyl((x, 0, z), (x, -dy, z), r * 1.3, I, 6)
        for t in (0.33, 0.66): s.cyl((x, -dy * t, zb), (x, -dy * t, zt), r, I, 6)
    for z in (zb, zt, zb + 0.12, (zb + zt) / 2): s.cyl((xa, -dy, z), (xb, -dy, z), r * 1.4, I, 6)
    for k in range(n):                                                     # rings in the lower band
        x = xa + (xb - xa) * (k + 0.5) / n; s.ring((x, -dy, zb + 0.06), 0.045, 0.006, I, "y", 10)
    if shelf:
        for t in (0.1, 0.5, 0.9): s.cyl((xa, -dy * t, zb), (xb, -dy * t, zb), r, I, 6)
    for k in range(n):                                                     # crest of C scrolls and finials
        x = xa + (xb - xa) * (k + 0.5) / n; s.arc((x, -dy, zt + 0.07), 0.06, -math.pi * 0.5, math.pi * 0.9, 0.006, I, "y", 8)
    for k in range(0, n + 1, 2):
        x = xa + (xb - xa) * k / n; s.cyl((x, -dy, zt), (x, -dy, zt + 0.16), r, I, 6); s.sphere((x, -dy, zt + 0.17), 0.018, I, 6, 4)

def balcony(s, M, x0, x1, zf, slab=None, depth=0.48, rail=1.0):
    I = M["iron"]; xa, xb = x0 - 0.28, x1 + 0.28; m = slab or M["slab"]
    s.box(xa, -depth, zf - 0.1, xb, 0, zf, m); s.box(xa - 0.02, -depth - 0.02, zf - 0.13, xb + 0.02, -depth + 0.06, zf - 0.08, m)
    for x in (xa + 0.12, xb - 0.12):                                       # brackets under the slab
        s.cyl((x, 0, zf - 0.55), (x, -depth + 0.06, zf - 0.13), 0.012, I, 6); s.cyl((x, 0, zf - 0.13), (x, -depth + 0.06, zf - 0.13), 0.012, I, 6)
        s.arc((x, -0.16, zf - 0.28), 0.11, 0, math.pi * 1.5, 0.008, I, "x", 10)
    yr = -depth + 0.05; zt = zf + rail
    for (a, b) in (((xa + 0.03, yr), (xb - 0.03, yr)), ((xa + 0.03, yr), (xa + 0.03, -0.02)), ((xb - 0.03, yr), (xb - 0.03, -0.02))):
        for z in (zf + 0.07, zt): s.cyl((a[0], a[1], z), (b[0], b[1], z), 0.014 if z == zt else 0.009, I, 6)
        L = math.hypot(b[0] - a[0], b[1] - a[1]); n = max(2, int(L / 0.11))
        for k in range(n + 1):
            t = k / n; x = a[0] + (b[0] - a[0]) * t; y = a[1] + (b[1] - a[1]) * t
            s.cyl((x, y, zf), (x, y, zt), 0.0075, I, 6)
        for k in range(n):
            t = (k + 0.5) / n; x = a[0] + (b[0] - a[0]) * t; y = a[1] + (b[1] - a[1]) * t
            s.ring((x, y, zt - 0.16), 0.045, 0.006, I, "y" if abs(b[1] - a[1]) < 1e-6 else "x", 10)
    for (x, y) in ((xa + 0.03, yr), (xb - 0.03, yr)): s.sphere((x, y, zt + 0.03), 0.025, I, 8, 5)
    return (xa + 0.1, xb - 0.1, -depth + 0.15, zf)

def lantern(s, M, x, z, arm=0.55):
    """Andalusian wall lantern on a scrolled iron bracket (local facade frame, wall at y=0)"""
    I = M["iron"]
    s.box(x - 0.07, -0.02, z - 0.2, x + 0.07, 0, z + 0.25, I)
    s.cyl((x, 0, z + 0.18), (x, -arm, z + 0.18), 0.014, I, 6); s.arc((x, -arm * 0.45, z + 0.02), 0.15, 0.1, math.pi * 0.95, 0.009, I, "x", 10)
    s.arc((x, -arm * 0.2, z - 0.02), 0.07, math.pi * 0.2, math.pi * 1.8, 0.007, I, "x", 10)
    ly = -arm; zl = z - 0.25
    s.cyl((x, ly, z + 0.18), (x, ly, zl + 0.5), 0.008, I, 6)
    s.cyl((x, ly, zl + 0.42), (x, ly, zl + 0.52), 0.15, I, 6, r1=0.02)                  # roof cap
    s.cyl((x, ly, zl + 0.36), (x, ly, zl + 0.42), 0.13, I, 6)
    s.cyl((x, ly, zl + 0.08), (x, ly, zl + 0.36), 0.095, M["lampglass"], 6, r1=0.125)    # glass body
    for k in range(6):
        a = 2 * math.pi * k / 6; s.cyl((x + 0.097 * math.cos(a), ly + 0.097 * math.sin(a), zl + 0.08), (x + 0.127 * math.cos(a), ly + 0.127 * math.sin(a), zl + 0.36), 0.006, I, 4)
    s.cyl((x, ly, zl + 0.0), (x, ly, zl + 0.08), 0.06, I, 6, r1=0.1); s.sphere((x, ly, zl - 0.02), 0.025, I, 6, 4)
    s.sphere((x, ly, zl + 0.2), 0.035, M["bulb"], 8, 5)

# ================================================================= plants
def umbel(s, rs, c, mat, R=0.04, n=16):
    """a ball of geranium florets: small round petals facing outwards"""
    c = V(c)
    for k in range(n):
        d = V((rs.gauss(0, 1), rs.gauss(0, 1), abs(rs.gauss(0, 0.8)) + 0.15)).normalized()
        s.leaf(c + d * R * rs.uniform(0.55, 1.0), d, V((rs.uniform(-1, 1), rs.uniform(-1, 1), rs.uniform(-1, 1))), R * 0.6, R * 0.55, mat, "round", 0.1)
    s.sphere(c, R * 0.55, mat, 6, 4)

def geranium(s, rs, M, pot="terra", flower=None, r=0.11, h=0.15, trailing=False, z0=0.0, x0=0.0, y0=0.0):
    pm = M["pots"][pot]; fl = flower or M["flowers"][rs.randrange(len(M["flowers"]))]
    s.cyl((x0, y0, z0), (x0, y0, z0 + h), r * 0.72, pm, 14, r1=r); s.cyl((x0, y0, z0 + h - 0.025), (x0, y0, z0 + h + 0.008), r * 1.08, pm, 14)
    s.cyl((x0, y0, z0 + h - 0.03), (x0, y0, z0 + h - 0.015), r * 0.98, M["soil"], 12)
    nl = 95 if not trailing else 120
    for i in range(nl):
        a = rs.uniform(0, 2 * math.pi)
        if trailing and i > 45:
            rr = r * rs.uniform(0.85, 1.5); z = z0 + h - rs.uniform(-0.02, 0.34) * (rr / r) ** 0.5; n = V((math.cos(a), math.sin(a), rs.uniform(-0.2, 0.6)))
        else:
            rr = rs.uniform(0.0, 1.0) ** 0.7 * (r * 1.75); z = z0 + h + 0.02 + (1 - (rr / (r * 1.85)) ** 2) * rs.uniform(0.05, 0.15); n = V((math.cos(a) * rr * 5, math.sin(a) * rr * 5, 1.0))
        c = V((x0 + rr * math.cos(a), y0 + rr * math.sin(a), z))
        L = rs.uniform(0.045, 0.065)
        s.leaf(c, n + V((rs.uniform(-.4, .4), rs.uniform(-.4, .4), 0)), V((math.cos(a), math.sin(a), rs.uniform(-.3, .3))), L, L * 0.95, M["gleaf"][i % len(M["gleaf"])], "round", 0.2)
    nu = rs.randint(6, 9) if not trailing else rs.randint(8, 11)
    for i in range(nu):
        a = rs.uniform(0, 2 * math.pi); rr = rs.uniform(0.0, 1.0) ** 0.6 * r * (1.4 if not trailing else 1.6)
        if trailing and i > 3: rr = r * rs.uniform(1.0, 1.5); cz = z0 + h - rs.uniform(0.0, 0.25)
        else: cz = z0 + h + rs.uniform(0.17, 0.24) - rr * 0.3
        c = V((x0 + rr * math.cos(a), y0 + rr * math.sin(a), cz))
        s.cyl((x0 + rr * 0.6 * math.cos(a), y0 + rr * 0.6 * math.sin(a), min(cz, z0 + h + 0.06)), c, 0.0025, M["gleaf"][0], 4, cap=False)
        umbel(s, rs, c, fl, rs.uniform(0.035, 0.045))

def bush(s, rs, M, c, R, n, leafmats, kind="ell", L=0.12, W=0.05, fruits=0, fruitmat=None, fr=0.04, shell=0.55, sz=(1, 1, 1), fsc=(1, 1, 1.15)):
    """a leafy crown: n leaves in an ellipsoid shell (radius R scaled by sz), facing outwards; fruits on the surface"""
    c = V(c)
    for i in range(n):
        d = V((rs.gauss(0, 1), rs.gauss(0, 1), rs.gauss(0, 1))).normalized(); rr = R * (shell + (1 - shell) * rs.random() ** 0.5)
        p = c + V((d.x * rr * sz[0], d.y * rr * sz[1], d.z * rr * sz[2]))
        n_ = (d + V((rs.uniform(-.6, .6), rs.uniform(-.6, .6), rs.uniform(-.2, .8)))).normalized()
        t = V((rs.uniform(-1, 1), rs.uniform(-1, 1), rs.uniform(-1, 0.3)))
        s.leaf(p, n_, t, L * rs.uniform(0.75, 1.2), W * rs.uniform(0.8, 1.2), leafmats[i % len(leafmats)], kind, 0.15)
    for i in range(fruits):
        d = V((rs.gauss(0, 1), rs.gauss(0, 1), rs.gauss(0, 0.8) - 0.2)).normalized(); rr = R * rs.uniform(0.86, 1.0)
        p = c + V((d.x * rr * sz[0], d.y * rr * sz[1], d.z * rr * sz[2]))
        s.sphere(p, fr * rs.uniform(0.85, 1.15), fruitmat, 10, 7, fsc)

def tree(s, rs, M, x, y, h=2.0, R=1.1, n=3000, leafmats=None, kind="ell", L=0.13, W=0.055, fruits=0, fruitmat=None, fr=0.045, trunk=None, sz=(1, 1, 0.85)):
    tm = trunk or M["bark"]; base = V((x, y, 0)); top = V((x + rs.uniform(-.1, .1), y + rs.uniform(-.1, .1), h * 0.55))
    s.cyl(base, top, 0.085 * R, tm, 10, r1=0.06 * R); s.cyl(base - V((0, 0, 0.05)), base + V((0, 0, 0.12)), 0.12 * R, tm, 10, r1=0.085 * R)
    cz = V((x, y, h))
    for k in range(6):
        a = 2 * math.pi * k / 6 + rs.uniform(-.3, .3); e = V((math.cos(a) * R * 0.7, math.sin(a) * R * 0.7, rs.uniform(0.0, R * 0.6)))
        s.cyl(top, cz + e, 0.045 * R, tm, 7, r1=0.015)
    bush(s, rs, M, cz + V((0, 0, R * 0.15)), R, n, leafmats or M["leaf"], kind, L, W, fruits, fruitmat, fr, 0.45, sz)

def bougainvillea(s, rs, M, pts, n=2600, wall_y=0.0, thick=0.35):
    """a climbing mass on the wall (local frame, wall plane y=wall_y facing -y): area given by (x, z, radius) blobs"""
    tot = sum(p[2] ** 2 for p in pts)
    for (x, z, r) in pts:
        k = int(n * r * r / tot)
        for i in range(k):
            a = rs.uniform(0, 2 * math.pi); rr = r * math.sqrt(rs.random())
            px, pz = x + rr * math.cos(a), z + rr * math.sin(a) * 0.8
            py = wall_y - rs.uniform(0.02, thick) * (1 - (rr / r) ** 2) - 0.02
            n_ = V((rs.uniform(-.7, .7), -1.0, rs.uniform(-.5, .8))).normalized(); t = V((rs.uniform(-1, 1), rs.uniform(-.5, .5), rs.uniform(-1, 1)))
            if rs.random() < 0.62: s.leaf((px, py, pz), n_, t, rs.uniform(0.04, 0.06), 0.035, M["bract"][i % len(M["bract"])], "bract", 0.35)
            else: s.leaf((px, py, pz), n_, t, rs.uniform(0.06, 0.09), 0.035, M["leaf"][i % len(M["leaf"])], "ell", 0.15)

def lettuce(s, rs, M, x, y, red=False, R=0.15):
    mats = M["lettuce_r"] if red else M["lettuce"]
    for i in range(18):
        a = i * 2.4 + rs.uniform(-.2, .2); inner = i / 17.0
        e = math.radians(18 + 60 * inner + rs.uniform(-8, 8)); ce, se = math.cos(e), math.sin(e)
        t = V((math.cos(a) * ce, math.sin(a) * ce, se)); n = V((-math.cos(a) * se, -math.sin(a) * se, ce))
        s.leaf((x + math.cos(a) * 0.012, y + math.sin(a) * 0.012, 0.03), n, t, R * (1.1 - 0.45 * inner), R * 0.75 * (1.1 - 0.4 * inner), mats[i % len(mats)], "lettuce", 0.3)

def pepper_plant(s, rs, M, x, y, h=0.55):
    s.cyl((x, y, 0), (x, y, h * 0.8), 0.008, M["stem"], 5)
    bush(s, rs, M, (x, y, h * 0.6), h * 0.38, 70, M["leaf"], "ell", 0.07, 0.035, 0, None, 0, 0.3, (1, 1, 1))
    for k in range(5):
        a = rs.uniform(0, 2 * math.pi); r = h * 0.3; p = V((x + r * math.cos(a), y + r * math.sin(a), h * rs.uniform(0.35, 0.65)))
        m = M["pepper"][rs.randrange(len(M["pepper"]))]
        s.cyl(p, p - V((0, 0, 0.09)) + V((math.cos(a), math.sin(a), 0)) * 0.015, 0.022, m, 8, r1=0.006); s.sphere(p, 0.022, m, 8, 5)

def tomato_row(s, rs, M, x, y0, y1, h=1.8):
    """A-frames of canes along y with tomato vines and red / orange / green tomatoes"""
    yy = y0
    while yy <= y1 + 1e-6:
        for sx in (-1, 1):
            s.cyl((x + sx * 0.32, yy, -0.05), (x - sx * 0.06, yy, h), 0.011, M["cane"], 6)
        yy += 0.5
    s.cyl((x, y0 - 0.1, h - 0.12), (x, y1 + 0.1, h - 0.12), 0.012, M["cane"], 6)
    yy = y0
    while yy <= y1 + 1e-6:
        for sx in (-1, 1):
            bx = x + sx * 0.26
            for k in range(26):
                t = rs.random(); p = V((bx - sx * 0.3 * t + rs.uniform(-.1, .1), yy + rs.uniform(-.17, .17), 0.1 + t * (h - 0.35)))
                s.leaf(p, V((sx * rs.uniform(.2, 1), rs.uniform(-.6, .6), rs.uniform(.2, 1))), V((rs.uniform(-1, 1), rs.uniform(-1, 1), rs.uniform(-.5, .5))), rs.uniform(0.07, 0.1), 0.05, M["tleaf"][k % len(M["tleaf"])], "lettuce", 0.15)
            for k in range(5):
                t = rs.uniform(0.15, 0.75); p = V((bx - sx * 0.3 * t + sx * 0.06, yy + rs.uniform(-.12, .12), 0.1 + t * (h - 0.35)))
                s.sphere(p, rs.uniform(0.03, 0.042), M["tomato"][rs.randrange(len(M["tomato"]))], 10, 7, (1, 1, 0.85))
        yy += 0.5

def mound(s, M, x, y0, y1, w=0.5, hgt=0.12, n=12):
    """a raised bed of earth along y"""
    prof = [(-w / 2 - 0.05, -0.01), (-w / 2, 0.03), (-w / 3, hgt * 0.85), (0, hgt), (w / 3, hgt * 0.85), (w / 2, 0.03), (w / 2 + 0.05, -0.01)]
    ys = np.linspace(y0, y1, n)
    for i in range(len(ys) - 1):
        for j in range(len(prof) - 1):
            a, b = prof[j], prof[j + 1]
            s.face([(x + a[0], ys[i], a[1]), (x + b[0], ys[i], b[1]), (x + b[0], ys[i + 1], b[1]), (x + a[0], ys[i + 1], a[1])][::-1], M["soil"], smooth=True)

# ================================================================= props
def rush_chair(s, M, frame, rs):
    """silla de enea at the origin facing -y: painted turned legs, rush seat, three curved back slats"""
    E = M["enea"]; hw = 0.21; zs = 0.43
    for (x, y) in ((-hw, -hw), (hw, -hw)):
        s.cyl((x, y, 0), (x, y, zs + 0.03), 0.019, frame, 8); s.sphere((x, y, zs + 0.05), 0.024, frame, 8, 5)
    for x in (-hw, hw):
        s.cyl((x, hw, 0), (x * 0.95, hw + 0.05, 0.98), 0.02, frame, 8); s.sphere((x * 0.95, hw + 0.05, 1.0), 0.028, frame, 8, 5)
    for z in (0.12, 0.2):
        s.cyl((-hw, -hw, z), (hw, -hw, z), 0.011, frame, 6); s.cyl((-hw, hw, z), (hw, hw, z), 0.011, frame, 6)
        s.cyl((-hw, -hw, z + 0.04), (-hw, hw, z + 0.04), 0.011, frame, 6); s.cyl((hw, -hw, z + 0.04), (hw, hw, z + 0.04), 0.011, frame, 6)
    # rush seat: a slightly domed square with the woven texture
    pts = [(-hw - 0.015, -hw - 0.015, zs), (hw + 0.015, -hw - 0.015, zs), (hw + 0.015, hw + 0.015, zs), (-hw - 0.015, hw + 0.015, zs)]
    c = (0, 0, zs + 0.03)
    for i in range(4):
        a, b = pts[i], pts[(i + 1) % 4]; s.face([a, b, c], E, uvs=[(a[0], a[1]), (b[0], b[1]), (0, 0)])
    s.box(-hw - 0.02, -hw - 0.02, zs - 0.05, hw + 0.02, hw + 0.02, zs, E)
    for k, z in enumerate((0.62, 0.76, 0.9)):
        pts = []
        for i in range(9):
            t = i / 8; x = -hw * 0.95 + 2 * hw * 0.95 * t; y = hw + 0.02 + 0.035 * (z - 0.43) / 0.5 + 0.03 * math.sin(math.pi * t)
            pts.append((x, y, z))
        for a, b in zip(pts[:-1], pts[1:]):
            s.face([a, b, (b[0], b[1], b[2] + 0.06), (a[0], a[1], a[2] + 0.06)], frame)

def hen(s, M, x, y, yaw, col, rs):
    ca, sa = math.cos(yaw), math.sin(yaw); R = lambda u, v, w: (x + u * ca - v * sa, y + u * sa + v * ca, w)
    s.sphere(R(0, 0, 0.2), 0.13, col, 12, 8, (1.25, 0.85, 0.95))
    s.sphere(R(0.15, 0, 0.33), 0.055, col, 10, 6)
    for k in range(3): s.sphere(R(0.15 - 0.02 + k * 0.022, 0, 0.385 + 0.006 * (k == 1)), 0.016, M["tomato"][0], 6, 4)
    s.sphere(R(0.18, 0, 0.3), 0.014, M["tomato"][0], 6, 4)
    s.cyl(R(0.19, 0, 0.33), R(0.235, 0, 0.325), 0.014, M["pepper"][2], 6, r1=0.0)
    for sg in (-1, 1): s.sphere(R(0.175, sg * 0.037, 0.345), 0.007, M["black"], 6, 4)
    for k in range(5):
        a = -0.5 + k * 0.25; s.leaf(R(-0.13, 0, 0.24), (0, 1, 0) if abs(ca) < 0.5 else (-sa, ca, 0), (-ca * 0.6, -sa * 0.6, 0.8 + a * 0.3), 0.13, 0.05, col, "ell", 0.0)
    for sg in (-1, 1): s.cyl(R(0.0, sg * 0.04, 0.1), R(0.02, sg * 0.045, 0.0), 0.008, M["pepper"][2], 5)

def well(s, M, x, y, rs):
    W = M["cornice"]; s.cyl((x, y, 0), (x, y, 0.78), 0.66, M["wellwall"], 24); s.cyl((x, y, 0.78), (x, y, 0.86), 0.7, M["granite"], 24)
    s.cyl((x, y, 0.86), (x, y, -1.4), 0.52, M["dark"], 20, cap=False); s.cyl((x, y, -0.9), (x, y, -0.88), 0.52, M["water"], 20)
    for sx in (-1, 1): s.box(x + sx * 0.66 - 0.06, y - 0.06, 0.86, x + sx * 0.66 + 0.06, y + 0.06, 1.95, M["irong"])
    s.arc((x, y, 1.95), 0.66, 0, math.pi, 0.022, M["irong"], "y", 16, 6)
    s.cyl((x - 0.66, y, 1.9), (x + 0.66, y, 1.9), 0.02, M["irong"], 6)
    s.ring((x, y, 1.8), 0.1, 0.02, M["irong"], "y", 14); s.cyl((x, y - 0.02, 1.8), (x, y + 0.02, 1.8), 0.08, M["wood"], 12)
    s.cyl((x - 0.1, y, 1.8), (x - 0.1, y, 0.95), 0.008, M["cord"], 5); s.cyl((x + 0.1, y, 1.8), (x + 0.32, y + 0.25, 0.98), 0.008, M["cord"], 5)
    bx, by = x + 0.42, y + 0.32
    s.cyl((bx, by, 0.86), (bx, by, 1.12), 0.1, M["zinc"], 14, r1=0.13); s.arc((bx, by, 1.12), 0.12, 0, math.pi, 0.006, M["iron"], "y", 10)
    s.box(x - 0.6, y - 0.1, 0.86, x + 0.05, y + 0.55, 0.9, M["oldwood"])

def wheelbarrow(s, M, x, y, yaw, rs):
    ca, sa = math.cos(yaw), math.sin(yaw); R = lambda u, v, w: (x + u * ca - v * sa, y + u * sa + v * ca, w)
    G = M["barrow"]
    top = [(-0.45, -0.32), (0.4, -0.32), (0.55, 0.0), (0.4, 0.32), (-0.45, 0.32)]; bot = [(-0.3, -0.2), (0.25, -0.2), (0.3, 0.0), (0.25, 0.2), (-0.3, 0.2)]
    zt, zb = 0.62, 0.32
    T_ = [R(u, v, zt) for (u, v) in top]; B_ = [R(u, v, zb) for (u, v) in bot]
    s.face(B_, G)
    for i in range(5):
        j = (i + 1) % 5; s.face([B_[i], B_[j], T_[j], T_[i]], G)
    s.face([R(u * 0.92, v * 0.92, zt - 0.08) for (u, v) in top], M["soil"])
    for k in range(3): lettuce(s, random.Random(k), M, *R(-0.2 + k * 0.2, 0.05 * (k - 1), 0)[:2], red=(k == 1), R=0.12) if False else None
    for k in range(4):
        p = R(-0.25 + k * 0.17, rs.uniform(-0.1, 0.1), zt - 0.06); s.sphere(p, 0.07, M["lettuce"][k % 3], 10, 6, (1, 1, 0.7))
    wx = 0.72; s.cyl(R(wx, -0.04, 0.2), R(wx, 0.04, 0.2), 0.2, M["black"], 18); s.cyl(R(wx, -0.045, 0.2), R(wx, 0.045, 0.2), 0.1, M["barrow"], 12)
    for sg in (-1, 1):
        s.cyl(R(wx, sg * 0.05, 0.2), R(-0.5, sg * 0.28, 0.55), 0.018, M["iron"], 6); s.cyl(R(-0.5, sg * 0.28, 0.55), R(-1.05, sg * 0.3, 0.62), 0.022, M["wood"], 8)
        s.cyl(R(-0.95, sg * 0.3, 0.6), R(-1.1, sg * 0.3, 0.63), 0.028, M["black"], 8)
        s.cyl(R(-0.3, sg * 0.25, 0.45), R(-0.35, sg * 0.25, 0.0), 0.014, M["iron"], 6)

def ladder(s, M, x, y0, ytop, ztop, w=0.42, step=0.28):
    m = M["oldwood"]; L = math.hypot(ytop - y0, ztop); n = int(ztop / step)
    for sx in (-1, 1): s.cyl((x + sx * w / 2, y0, 0), (x + sx * w / 2 * 0.85, ytop, ztop), 0.026, m, 6)
    for k in range(1, n + 1):
        t = k * step / ztop; yy = y0 + (ytop - y0) * t; zz = ztop * t; hw = w / 2 * (1 - 0.15 * t)
        s.cyl((x - hw - 0.02, yy, zz), (x + hw + 0.02, yy, zz), 0.016, m, 6)

def coil(s, M, cx, cy, r, turns, mat, z0=0.012, tail=None):
    pts = []
    for k in range(int(turns * 24) + 1):
        a = k / 24 * 2 * math.pi; rr = r * (1 - 0.06 * k / 24); pts.append(V((cx + rr * math.cos(a), cy + rr * math.sin(a), z0 + 0.012 * (k % 7 == 0))))
    s.tube(pts, 0.012, mat, 6)
    if tail: s.tube([pts[-1]] + [V(p) for p in tail], 0.012, mat, 6)

def watering_can(s, M, x, y, yaw):
    ca, sa = math.cos(yaw), math.sin(yaw); R = lambda u, v, w: (x + u * ca - v * sa, y + u * sa + v * ca, w)
    m = M["cangreen"]; s.cyl(R(0, 0, 0), R(0, 0, 0.26), 0.11, m, 16, r1=0.1); s.cyl(R(0.08, 0, 0.06), R(0.36, 0, 0.32), 0.016, m, 8, r1=0.012)
    s.cyl(R(0.36, 0, 0.32), R(0.39, 0, 0.34), 0.03, m, 8); s.arc(R(-0.02, 0, 0.26), 0.09, 0, math.pi, 0.01, m, "y", 8)

def sunflower(s, M, rs, x, y, h, face=(0.2, -1.0, 0.25)):
    s.cyl((x, y, 0), (x + rs.uniform(-.05, .05), y, h), 0.016, M["stem"], 7)
    for k in range(8):
        z = 0.3 + k * (h - 0.4) / 8; a = rs.uniform(0, 6.28)
        s.leaf((x, y, z), (math.cos(a) * 0.3, math.sin(a) * 0.3, 1), (math.cos(a), math.sin(a), 0.2), 0.22, 0.17, M["leaf"][k % 4], "round", 0.15)
    f = V(face).normalized(); c = V((x, y, h)) + f * 0.03
    s.cyl(c - f * 0.03, c + f * 0.01, 0.12, M["sfdisc"], 16)
    t = f.orthogonal().normalized(); b = f.cross(t)
    for k in range(22):
        a = 2 * math.pi * k / 22; d = t * math.cos(a) + b * math.sin(a)
        s.leaf(c + d * 0.1, f + d * 0.25, d, 0.1, 0.045, M["sfpetal"], "ell", 0.1)

def teepee(s, M, rs, x, y, h=2.1):
    for k in range(4):
        a = k * math.pi / 2 + 0.4; s.cyl((x + 0.45 * math.cos(a), y + 0.45 * math.sin(a), -0.05), (x, y, h), 0.012, M["cane"], 6)
    for i in range(160):
        k = rs.randrange(4); a = k * math.pi / 2 + 0.4; t = rs.uniform(0.05, 0.92)
        p = V((x + 0.45 * math.cos(a) * (1 - t), y + 0.45 * math.sin(a) * (1 - t), -0.05 + (h + 0.05) * t)) + V((rs.uniform(-.06, .06), rs.uniform(-.06, .06), 0))
        s.leaf(p, V((math.cos(a), math.sin(a), rs.uniform(-.3, .5))), V((rs.uniform(-1, 1), rs.uniform(-1, 1), rs.uniform(-.2, 1))), 0.08, 0.07, M["leaf"][i % 4], "round", 0.15)
        if i % 9 == 0: s.sphere(p + V((math.cos(a), math.sin(a), 0)) * 0.03, 0.014, M["flowers"][0], 6, 4)
        if i % 13 == 0: s.cyl(p, p + V((0, 0, -0.16)), 0.007, M["stem"], 5)

def tufts(s, M, rs, pts, n=12, h=0.18):
    """weeds: dense clumps of tapering blades (and a few broad leaves when the material list has them)"""
    for (x, y) in pts:
        hh = h * rs.uniform(0.6, 1.3)
        for k in range(n):
            a = rs.uniform(0, 6.28); L = hh * rs.uniform(0.45, 1.15); lean = rs.uniform(0.15, 0.65)
            b = V((x + rs.uniform(-.04, .04), y + rs.uniform(-.04, .04), -0.01)); mid = b + V((math.cos(a) * lean * L * 0.4, math.sin(a) * lean * L * 0.4, L * 0.55))
            tip = b + V((math.cos(a) * lean * L, math.sin(a) * lean * L, L * 0.85)); side = V((-math.sin(a), math.cos(a), 0)) * rs.uniform(0.006, 0.011)
            m = M["weed"][k % len(M["weed"])]
            s.poly([b - side, b + side, mid + side * 0.7, mid - side * 0.7], m); s.poly([mid - side * 0.7, mid + side * 0.7, tip], m)

def antenna(s, M, x, y, z):
    I = M["zinc"]; s.cyl((x, y, z), (x, y, z + 2.0), 0.02, I, 6)
    for k, zz in enumerate((z + 1.4, z + 1.65, z + 1.9)):
        L = 0.9 - k * 0.2; s.cyl((x - 0.05, y, zz), (x + 0.9, y, zz), 0.012, I, 5)
        for t in np.linspace(0.05, 0.85, 6): s.cyl((x + t, y - L * 0.35, zz), (x + t, y + L * 0.35, zz), 0.005, I, 4)
