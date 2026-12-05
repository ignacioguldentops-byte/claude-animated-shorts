# Geometry builders for the bay set (bahia.py): mesh builder MB (boxes, cylinders, spheres, lofts, tubes in one bmesh),
# lofted hulls, cambered sails, the racing keelboat rig, motor boats, the umpire RIB, buoys, small spectator craft,
# houses, trees and rocks. Units metres, Z up; boats are built in their local frame (+Y bow, +X starboard, waterline z = 0).
import bpy, bmesh, math, random
import numpy as np
from mathutils import Vector, Matrix
import bk

V = Vector

class MB:
    """boxes, cylinders, spheres, lofts and loose faces gathered in one mesh; UVs are a box projection in metres"""
    def __init__(s, name, M=None): s.name = name; s.bm = bmesh.new(); s.uv = s.bm.loops.layers.uv.new(); s.mats = []; s.M = M
    def _mi(s, mat):
        if mat not in s.mats: s.mats.append(mat)
        return s.mats.index(mat)
    def T(s, p): return s.M @ V(p) if s.M else V(p)
    def face(s, pts, mat, uvs=None, smooth=False):
        pts = [V(p) for p in pts]; vs = [s.bm.verts.new(s.T(p)) for p in pts]
        try: f = s.bm.faces.new(vs)
        except ValueError: return None
        f.material_index = s._mi(mat); f.smooth = smooth
        if uvs is None:
            n = (pts[1] - pts[0]).cross(pts[2] - pts[0]); ax = max(range(3), key=lambda i: abs(n[i])) if n.length > 1e-12 else 2
            uvs = [((p.x, p.y) if ax == 2 else (p.x, p.z) if ax == 1 else (p.y, p.z)) for p in pts]
        for l, u in zip(f.loops, uvs): l[s.uv].uv = u
        return f
    def box(s, x0, y0, z0, x1, y1, z1, mat, top=None, bottom=True):
        x0, x1 = min(x0, x1), max(x0, x1); y0, y1 = min(y0, y1), max(y0, y1); z0, z1 = min(z0, z1), max(z0, z1)
        s.face([(x0, y0, z0), (x1, y0, z0), (x1, y0, z1), (x0, y0, z1)], mat); s.face([(x1, y1, z0), (x0, y1, z0), (x0, y1, z1), (x1, y1, z1)], mat)
        s.face([(x1, y0, z0), (x1, y1, z0), (x1, y1, z1), (x1, y0, z1)], mat); s.face([(x0, y1, z0), (x0, y0, z0), (x0, y0, z1), (x0, y1, z1)], mat)
        s.face([(x0, y0, z1), (x1, y0, z1), (x1, y1, z1), (x0, y1, z1)], top or mat)
        if bottom: s.face([(x0, y1, z0), (x1, y1, z0), (x1, y0, z0), (x0, y0, z0)], mat)
    def rbox(s, c, size, mat, r=0.03, seg=2):
        """rounded box: a box with chamfered edges (centre c, full size)"""
        x, y, z = c; a, b, h = size[0] / 2, size[1] / 2, size[2] / 2; r = min(r, a * 0.9, b * 0.9, h * 0.9)
        bm2 = bmesh.new(); bmesh.ops.create_cube(bm2, size=1.0)
        for v in bm2.verts: v.co = V((v.co.x * 2 * a, v.co.y * 2 * b, v.co.z * 2 * h))
        bmesh.ops.bevel(bm2, geom=list(bm2.edges), offset=r, segments=seg, affect="EDGES", profile=0.5)
        s._merge(bm2, mat, V(c), smooth=True)
    def _merge(s, bm2, mat, off=V((0, 0, 0)), smooth=False):
        mi = s._mi(mat); vm = {}
        for v in bm2.verts: vm[v] = s.bm.verts.new(s.T(v.co + off))
        for f in bm2.faces:
            try: nf = s.bm.faces.new([vm[v] for v in f.verts])
            except ValueError: continue
            nf.material_index = mi; nf.smooth = smooth
            for l in nf.loops: q = l.vert.co; l[s.uv].uv = (q.x + q.z * 0.5, q.y + q.z * 0.5)
        bm2.free()
    def cyl(s, p0, p1, r, mat, n=12, r1=None, cap=True):
        p0, p1 = V(p0), V(p1); d = (p1 - p0)
        if d.length < 1e-6: return
        d.normalize(); r1 = r if r1 is None else r1
        a = d.cross(V((0, 0, 1)) if abs(d.z) < 0.9 else V((1, 0, 0))).normalized(); b = d.cross(a)
        ring = lambda p, rr: [p + rr * (math.cos(2 * math.pi * i / n) * a + math.sin(2 * math.pi * i / n) * b) for i in range(n)]
        A, B = ring(p0, r), ring(p1, r1)
        va = [s.bm.verts.new(s.T(p)) for p in A]; vb = [s.bm.verts.new(s.T(p)) for p in B]; mi = s._mi(mat); L = (p1 - p0).length
        for i in range(n):
            f = s.bm.faces.new([va[i], va[(i + 1) % n], vb[(i + 1) % n], vb[i]]); f.material_index = mi; f.smooth = True
            for l, u in zip(f.loops, [(i / n, 0), ((i + 1) / n, 0), ((i + 1) / n, L), (i / n, L)]): l[s.uv].uv = u
        if cap:
            if r > 1e-5: s.face(A[::-1], mat)
            if r1 > 1e-5: s.face(B, mat)
    def sphere(s, c, r, mat, seg=14, rings=8, sc=(1, 1, 1)):
        c = V(c); mi = s._mi(mat); grid = []
        for j in range(rings + 1):
            th = math.pi * j / rings
            grid.append([s.bm.verts.new(s.T(c + V((r * sc[0] * math.sin(th) * math.cos(2 * math.pi * i / seg), r * sc[1] * math.sin(th) * math.sin(2 * math.pi * i / seg), r * sc[2] * math.cos(th))))) for i in range(seg)] if 0 < j < rings
                        else [s.bm.verts.new(s.T(c + V((0, 0, r * sc[2] * math.cos(th)))))])
        for j in range(rings):
            for i in range(seg):
                a, b = grid[j], grid[j + 1]; i2 = (i + 1) % seg
                vs = [a[0], b[i], b[i2]] if j == 0 else [a[i], b[0], a[i2]] if j == rings - 1 else [a[i], b[i], b[i2], a[i2]]
                f = s.bm.faces.new(vs); f.material_index = mi; f.smooth = True
                for l in f.loops: q = l.vert.co; l[s.uv].uv = (math.atan2(q.y - c.y, q.x - c.x) * r, q.z)
    def tube(s, pts, r, mat, n=6, closed=False):
        """a swept circle along a polyline (one smooth tube, rotation-minimising frames)"""
        P = [V(p) for p in pts]
        if closed: P = P + [P[0]]
        T_ = [(P[min(i + 1, len(P) - 1)] - P[max(i - 1, 0)]).normalized() for i in range(len(P))]
        a = T_[0].cross(V((0, 0, 1)) if abs(T_[0].z) < 0.9 else V((1, 0, 0))).normalized(); rings = []; mi = s._mi(mat)
        rr = r if callable(r) else (lambda t: r)
        for i, (p, t) in enumerate(zip(P, T_)):
            a = (a - t * a.dot(t)).normalized(); b = t.cross(a); q = rr(i / max(1, len(P) - 1))
            rings.append([s.bm.verts.new(s.T(p + q * (math.cos(2 * math.pi * k / n) * a + math.sin(2 * math.pi * k / n) * b))) for k in range(n)])
        acc = 0.0
        for i in range(len(rings) - 1):
            L = (P[i + 1] - P[i]).length
            for k in range(n):
                f = s.bm.faces.new([rings[i][k], rings[i][(k + 1) % n], rings[i + 1][(k + 1) % n], rings[i + 1][k]]); f.material_index = mi; f.smooth = True
                for l, u in zip(f.loops, [(k / n, acc), ((k + 1) / n, acc), ((k + 1) / n, acc + L), (k / n, acc + L)]): l[s.uv].uv = u
            acc += L
    def grid(s, G, mat, uvs=None, smooth=True, flip=False):
        """quads over a 2-D array of points G[i][j] (Vector); uvs same shape (u, v) or metres along rows"""
        ni, nj = len(G), len(G[0]); VV = [[s.bm.verts.new(s.T(G[i][j])) for j in range(nj)] for i in range(ni)]; mi = s._mi(mat)
        for i in range(ni - 1):
            for j in range(nj - 1):
                q = [VV[i][j], VV[i + 1][j], VV[i + 1][j + 1], VV[i][j + 1]]
                if flip: q = q[::-1]
                try: f = s.bm.faces.new(q)
                except ValueError: continue
                f.material_index = mi; f.smooth = smooth
                for l in f.loops:
                    ii, jj = next((a, b) for a in (i, i + 1) for b in (j, j + 1) if VV[a][b] is l.vert)
                    l[s.uv].uv = uvs[ii][jj] if uvs is not None else (G[ii][jj].y, G[ii][jj].z)
        return VV
    def mesh(s):
        me = bpy.data.meshes.new(s.name); s.bm.normal_update(); s.bm.to_mesh(me); s.bm.free()
        for m in s.mats: me.materials.append(m)
        return me
    def done(s, C, parent=None):
        ob = bpy.data.objects.new(s.name, s.mesh()); C.objects.link(ob)
        if parent: ob.parent = parent
        return ob

def crom(pts, x):
    """Catmull-Rom through (x, y) control points, evaluated at x (scalar)"""
    xs = [p[0] for p in pts]; ys = [p[1] for p in pts]
    if x <= xs[0]: return ys[0]
    if x >= xs[-1]: return ys[-1]
    k = max(i for i in range(len(xs) - 1) if xs[i] <= x); t = (x - xs[k]) / (xs[k + 1] - xs[k])
    y0 = ys[max(k - 1, 0)]; y1 = ys[k]; y2 = ys[k + 1]; y3 = ys[min(k + 2, len(ys) - 1)]
    return 0.5 * ((2 * y1) + (-y0 + y2) * t + (2 * y0 - 5 * y1 + 4 * y2 - y3) * t * t + (-y0 + 3 * y1 - 3 * y2 + y3) * t ** 3)

class Hull:
    """lofted hull from control curves (y -> value): half-beam at the sheer b, sheer height zd, keel line zk, section fullness n"""
    def __init__(s, B, ZD, ZK, NN, y0, y1, flare=0.0):
        s.B, s.ZD, s.ZK, s.NN, s.y0, s.y1, s.flare = B, ZD, ZK, NN, y0, y1, flare
    def b(s, y): return max(0.0, crom(s.B, y))
    def zd(s, y): return crom(s.ZD, y)
    def zk(s, y): return crom(s.ZK, y)
    def sec(s, y, th):
        """point of the starboard half-section at parameter th (0 keel .. pi/2 sheer)"""
        n = crom(s.NN, y); b = s.b(y); zd = s.zd(y); zk = s.zk(y); c, sn = math.cos(th), math.sin(th)
        x = b * (sn ** (2 / n)) ; z = zd - (zd - zk) * (c ** (2 / n))
        x *= 1 - s.flare * (1 - (z - zk) / max(zd - zk, 1e-3))          # flare: narrower low down
        return V((x, y, z))
    def half_width_at(s, y, z):
        """half breadth of the hull at height z (for fittings, waterline foam)"""
        best = 0.0
        for k in range(41):
            p = s.sec(y, math.pi / 2 * k / 40)
            if p.z <= z: best = p.x
        return best
    def shell(s, mb, mat, ns=60, nt=18, ys=None):
        ys = ys or [s.y0 + (s.y1 - s.y0) * (1 - math.cos(math.pi * i / ns)) / 2 for i in range(ns + 1)]
        ths = [math.pi / 2 * (j / nt) for j in range(nt + 1)]
        G = []; UV = []
        for y in ys:
            row = [s.sec(y, t) for t in ths]; full = [V((-p.x, p.y, p.z)) for p in row[::-1]] + row[1:]
            G.append(full); UV.append([(p.y, p.z if p.x >= 0 else p.z) for p in full])
        mb.grid(G, mat, UV, flip=False)
        return ys

# ================================================================= sails
def camber(sv):
    """chordwise camber profile, max 1 at ~38 % of the chord"""
    return (sv * (1 - sv) * (1 + 0.9 * (1 - sv))) / 0.3315

def sail_mesh(mb, mat, L, E, uvf, depth, twist, side, ns=22, nt=34, flutter=0.0, foot_round=0.0):
    """a cambered sail between a luff curve L(t) and a leech/foot curve E(t), camber along local x (side +1 starboard,
    -1 port, 0 flat + flutter); twist(t) rotates each section about the luff (local Z through x = y = 0)"""
    G = []; UV = []
    for i in range(nt + 1):
        t = i / nt; l = L(t); e = E(t); ch = (e - l); clen = ch.length
        row = []; urow = []; a = side * twist(t) if side else 0.0; ca, sa = math.cos(a), math.sin(a)
        for j in range(ns + 1):
            sv = j / ns; p = l + ch * sv
            urow.append(uvf(p))
            off = depth(t) * clen * camber(sv) * (side if side else 0.0)
            if not side:
                off = flutter * clen * math.sin(math.pi * sv) * (math.sin(2 * math.pi * (2.2 * sv + 1.7 * t)) * 0.7 + 0.3 * math.sin(2 * math.pi * (5.1 * sv - 3.3 * t)))
            p = p + V((off, 0, 0))
            if foot_round and t < 0.08: p.z -= foot_round * camber(sv) * (1 - t / 0.08)
            # twist about the luff axis (z axis of the local frame)
            row.append(V((p.x * ca - p.y * sa, p.x * sa + p.y * ca, p.z)))
        G.append(row); UV.append(urow)
    mb.grid(G, mat, UV, smooth=True)

MAIN_H = 8.6         # gooseneck z 2.7 -> head 11.3
def main_chord(z):
    z = np.asarray(z, dtype=float); t = np.clip(z / MAIN_H, 0, 1)
    return 3.55 + (0.80 - 3.55) * t + 0.50 * np.sin(np.pi * t) ** 0.8 * (1 - 0.3 * t)
MAIN_W = 3.8
JIB_TACK_Z = 0.15; JIB_HEAD_Z = 8.9; JIB_CLEW = (2.354, 1.337)          # local jib frame: metres aft of the luff, up the luff
JIB_W, JIB_H = 2.5, 9.0
def jib_chord(z):
    z = np.asarray(z, dtype=float); cy, cz = JIB_CLEW
    leech = cy * (JIB_HEAD_Z - z) / (JIB_HEAD_Z - cz) + 0.12 * np.sin(np.pi * np.clip((z - cz) / (JIB_HEAD_Z - cz), 0, 1))
    foot = cy * (z - JIB_TACK_Z) / (cz - JIB_TACK_Z)
    return np.where(z < cz, foot, leech)

def build_main(mb, mat, side):
    """main in the boom pivot frame: luff on the mast's aft face (y = -0.08), foot along the boom (-y), head at z = 8.6"""
    L = lambda t: V((0, -0.08, 0.03 + t * (MAIN_H - 0.03)))
    E = lambda t: V((0, -0.08 - float(main_chord(0.03 + t * (MAIN_H - 0.03))), 0.03 + t * (MAIN_H - 0.03)))
    uvf = lambda p: ((-p.y - 0.08) / MAIN_W, p.z / MAIN_H)
    depth = lambda t: 0.085 + 0.045 * math.sin(math.pi * min(1, t * 1.3)) - 0.02 * t
    twist = lambda t: math.radians(16) * t ** 1.4
    sail_mesh(mb, mat, L, E, uvf, depth, twist, side, flutter=0.035)

def build_jib(mb, mat, side):
    """jib in the jib pivot frame: luff along local Z (forestay), clew at local (0, -2.354, 1.337)"""
    cy, cz = JIB_CLEW
    L = lambda t: V((0, 0, JIB_TACK_Z + t * (JIB_HEAD_Z - JIB_TACK_Z)))
    def E(t):
        z = cz + t * (JIB_HEAD_Z - cz); return V((0, -float(jib_chord(z)), z))
    uvf = lambda p: (-p.y / JIB_W, p.z / JIB_H)
    depth = lambda t: 0.10 + 0.03 * math.sin(math.pi * t) - 0.03 * t
    twist = lambda t: math.radians(12) * t ** 1.2
    sail_mesh(mb, mat, L, E, uvf, depth, twist, side, ns=18, nt=30, flutter=0.05)

# ================================================================= the racing keelboat (8 m)
KB = Hull(B=[(-4.0, 1.04), (-3.0, 1.16), (-1.5, 1.245), (-0.3, 1.25), (1.0, 1.19), (2.2, 1.0), (3.1, 0.66), (3.7, 0.30), (4.0, 0.04)],
          ZD=[(-4.0, 0.73), (-2.0, 0.74), (0.0, 0.76), (2.0, 0.80), (4.0, 0.88)],
          ZK=[(-4.0, -0.05), (-3.0, -0.17), (-1.5, -0.28), (0.0, -0.32), (1.5, -0.30), (2.6, -0.22), (3.4, -0.12), (3.95, -0.03), (4.0, 0.0)],
          NN=[(-4.0, 4.2), (-1.0, 3.6), (1.5, 2.8), (3.0, 2.3), (4.0, 2.0)], y0=-4.0, y1=4.0, flare=0.06)
CW = lambda y: 0.75 - 0.30 * max(0.0, (y + 0.6) / 2.5)            # coachroof half width (y -0.6 .. 1.9)
ROOF_Z = 0.98

def deck_z(y, x):
    b = max(KB.b(y), 1e-3); return KB.zd(y) + 0.035 * (1 - min(1, (x / b) ** 2))

def keelboat_static(name, M, C, parent):
    """everything that does not move: hull, deck, cockpit, coachroof, fittings, mast, standing rigging, keel, rudder, tiller"""
    mb = MB(name)
    ys = KB.shell(mb, M["hull"], ns=64, nt=20)
    # ---- transom (open above the cockpit floor)
    sec = [KB.sec(-4.0, math.pi / 2 * k / 20) for k in range(21)]
    pts = [V((-p.x, -4.0, p.z)) for p in sec[::-1]] + sec[1:]
    poly = [(p.x, p.z) for p in pts]; bt = KB.b(-4.0); zt = KB.zd(-4.0)
    poly = poly + [(0.85, zt), (0.85, 0.35), (-0.85, 0.35), (-0.85, zt)]
    mb.face([(x, -4.0, z) for (x, z) in poly][::-1], M["hull"])
    # ---- decks: side decks along the cockpit / coachroof, full foredeck forward of y = 1.9
    def deckstrip(ya, yb, xin, n=16, m=5):
        G = []; UV = []
        for i in range(n + 1):
            y = ya + (yb - ya) * i / n; b = KB.b(y); xi = min(xin(y), b - 0.02)
            row = [V((xi + (b - xi) * j / m, y, deck_z(y, xi + (b - xi) * j / m))) for j in range(m + 1)]
            G.append(row); UV.append([(p.x, p.y) for p in row])
        mb.grid(G, M["deck"], UV, flip=True)
        G2 = [[V((-p.x, p.y, p.z)) for p in r] for r in G]; mb.grid(G2, M["deck"], [[(p.x, p.y) for p in r] for r in G2])
    deckstrip(-4.0, -0.6, lambda y: 0.85, 20)
    deckstrip(-0.6, 1.9, lambda y: CW(y) + 0.05, 14)
    G = []
    for i in range(17):
        y = 1.9 + (4.0 - 1.9) * i / 16; b = KB.b(y)
        G.append([V((-b + 2 * b * j / 12, y, deck_z(y, -b + 2 * b * j / 12))) for j in range(13)])
    mb.grid(G, M["deck"], [[(p.x, p.y) for p in r] for r in G], flip=True)
    # ---- cockpit: floor, sides (coamings), forward bulkhead
    mb.face([(-0.85, -4.0, 0.35), (0.85, -4.0, 0.35), (0.85, -0.6, 0.35), (-0.85, -0.6, 0.35)], M["deck"])
    for sx in (-1, 1):
        for i in range(10):
            ya = -4.0 + 3.4 * i / 10; yb = -4.0 + 3.4 * (i + 1) / 10
            q = [(sx * 0.85, ya, 0.35), (sx * 0.85, yb, 0.35), (sx * 0.85, yb, deck_z(yb, 0.85)), (sx * 0.85, ya, deck_z(ya, 0.85))]
            mb.face(q if sx < 0 else q[::-1], M["gel"])
        # cockpit side seat lip / coaming cap (teak strip)
        mb.box(sx * 0.83, -3.95, 0.0, sx * 0.93, -0.7, 0.0, M["teak"]) if False else None
        mb.cyl((sx * 0.86, -3.98, deck_z(-3.98, 0.86) + 0.015), (sx * 0.86, -0.62, deck_z(-0.62, 0.86) + 0.015), 0.022, M["teak"], 8)
    mb.face([(-0.85, -0.6, 0.35), (0.85, -0.6, 0.35), (0.85, -0.6, deck_z(-0.6, 0.85)), (-0.85, -0.6, deck_z(-0.6, 0.85))], M["gel"])
    # ---- coachroof: sloped sides, crowned top, aft face with companionway, windows
    nseg = 14; rz = lambda y: ROOF_Z + 0.03 * math.sin(math.pi * (y + 0.6) / 2.5)
    for sx in (-1, 1):
        for i in range(nseg):
            ya = -0.6 + 2.5 * i / nseg; yb = -0.6 + 2.5 * (i + 1) / nseg
            q = [(sx * (CW(ya) + 0.05), ya, deck_z(ya, CW(ya) + 0.05)), (sx * (CW(yb) + 0.05), yb, deck_z(yb, CW(yb) + 0.05)), (sx * CW(yb), yb, rz(yb)), (sx * CW(ya), ya, rz(ya))]
            mb.face(q if sx > 0 else q[::-1], M["gel"])
        for (ya, yb) in ((-0.35, 0.35), (0.6, 1.3)):                                    # dark tinted windows
            za0 = lambda y: deck_z(y, CW(y) + 0.05) + 0.06
            q = [(sx * (CW(ya) + 0.033), ya, za0(ya) + 0.01), (sx * (CW(yb) + 0.033), yb, za0(yb) + 0.01), (sx * (CW(yb) + 0.012), yb, rz(yb) - 0.05), (sx * (CW(ya) + 0.012), ya, rz(ya) - 0.05)]
            q = [(x + sx * 0.008, y, z) for (x, y, z) in q]
            mb.face(q if sx > 0 else q[::-1], M["window"])
    G = []
    for i in range(nseg + 1):
        y = -0.6 + 2.5 * i / nseg; w = CW(y)
        G.append([V((-w + 2 * w * j / 8, y, rz(y) + 0.03 * (1 - ((-w + 2 * w * j / 8) / w) ** 2))) for j in range(9)])
    mb.grid(G, M["deck"], [[(p.x, p.y) for p in r] for r in G], flip=True)
    yb = 1.9; w = CW(yb)
    mb.face([(w + 0.05, yb, deck_z(yb, w + 0.05)), (-w - 0.05, yb, deck_z(yb, w + 0.05)), (-w, yb, rz(yb)), (w, yb, rz(yb))], M["gel"])
    w = CW(-0.6)
    mb.face([(-w, -0.6, deck_z(-0.6, 0.85)), (w, -0.6, deck_z(-0.6, 0.85)), (w, -0.6, rz(-0.6)), (-w, -0.6, rz(-0.6))], M["gel"])
    mb.box(-0.30, -0.602, 0.42, 0.30, -0.585, 0.95, M["smoked"])                         # washboard (smoked acrylic)
    mb.box(-0.34, -0.62, 0.40, 0.34, -0.60, 0.44, M["alu"])
    mb.box(-0.36, -0.62, ROOF_Z + 0.02, 0.36, 0.30, ROOF_Z + 0.07, M["smoked"])          # sliding hatch
    for sx in (-1, 1): mb.box(sx * 0.36, -0.62, ROOF_Z + 0.0, sx * 0.40, 0.32, ROOF_Z + 0.06, M["gel"])
    mb.box(-0.25, 1.35, ROOF_Z + 0.02, 0.25, 1.75, ROOF_Z + 0.07, M["smoked"])            # forehatch
    # ---- toe rails, stanchions, lifelines, pulpit
    edge = lambda y, sx, dz=0.0, inset=0.0: V((sx * (KB.b(y) - inset), y, KB.zd(y) + dz))
    yy = [-3.98 + 7.9 * i / 60 for i in range(61)]
    for sx in (-1, 1):
        mb.tube([edge(y, sx, 0.02, 0.025) for y in yy], 0.018, M["alu_dark"], 6)
        st = [-3.3, -2.25, -1.2, -0.15, 0.9, 1.95, 2.9]
        tops = []; mids = []
        for y in st:
            b0 = edge(y, sx, 0.0, 0.07); t0 = b0 + V((sx * 0.04, 0, 0.62)); tops.append(t0); mids.append(b0 + V((sx * 0.02, 0, 0.32)))
            mb.cyl(b0, t0, 0.014, M["steel"], 8); mb.cyl(b0, b0 + V((0, 0, 0.012)), 0.035, M["steel"], 8)
        pul = [V((sx * 0.30, 3.75, KB.zd(3.75) + 0.62)), V((sx * 0.02, 3.92, KB.zd(3.92) + 0.62))]
        mb.cyl(edge(3.55, sx, 0.0, 0.05), V((sx * 0.30, 3.62, KB.zd(3.62) + 0.62)), 0.015, M["steel"], 8)
        mb.cyl(V((sx * 0.05, 3.9, KB.zd(3.9))), V((sx * 0.05, 3.9, KB.zd(3.9) + 0.62)), 0.015, M["steel"], 8)
        lt = tops + [V((sx * 0.30, 3.62, KB.zd(3.62) + 0.62)), V((0.0, 3.9, KB.zd(3.9) + 0.62))]
        mb.tube(lt[-3:], 0.016, M["steel"], 8)
        for a, b in zip(tops[:-1] + [tops[-1]], tops[1:] + [lt[-2]]): mb.cyl(a, b, 0.004, M["wire"], 5, cap=False)
        for a, b in zip(mids[:-1], mids[1:]): mb.cyl(a, b, 0.004, M["wire"], 5, cap=False)
        mb.cyl(tops[0], V((sx * 0.92, -3.99, KB.zd(-3.99) + 0.03)), 0.004, M["wire"], 5, cap=False)   # tail to the transom corner
        # chainplates, winches, cleats, jammers, jib lead track
        for y in (0.65, 0.95): mb.box(sx * (KB.b(y) - 0.09), y - 0.03, KB.zd(y), sx * (KB.b(y) - 0.07), y + 0.03, KB.zd(y) + 0.06, M["steel"])
        winch(mb, M, V((sx * 1.02, -1.55, deck_z(-1.55, 1.02))), 0.075, 0.17)
        winch(mb, M, V((sx * 0.55, -0.45, ROOF_Z + 0.03)), 0.055, 0.13)
        cleat(mb, M, V((sx * 1.0, -3.7, deck_z(-3.7, 1.0))), 0.0)
        cleat(mb, M, V((sx * 0.85, 3.2, deck_z(3.2, 0.85) - 0.01)), 0.3 * sx)
        mb.box(sx * 0.58, 0.02, ROOF_Z + 0.03, sx * 0.64, 0.6, ROOF_Z + 0.045, M["alu_dark"])          # jib lead track
        mb.cyl(V((sx * 0.61, 0.15, ROOF_Z + 0.06)), V((sx * 0.61, 0.15, ROOF_Z + 0.11)), 0.035, M["black"], 10)
        for k in range(3):                                                                             # jammers on the roof
            x = sx * (0.18 + 0.1 * k); mb.rbox((x, -0.35, ROOF_Z + 0.07), (0.06, 0.14, 0.06), M["black"], 0.012)
    # ---- halyards / control lines from the mast foot aft to the jammers, tails coiled (colour!)
    cols = ["rope_r", "rope_b", "rope_y", "rope_g", "rope_o", "rope_w"]
    for k in range(6):
        sx = -1 if k < 3 else 1; x = sx * (0.18 + 0.1 * (k % 3)); c = M[cols[k]]
        mb.tube([V((sx * 0.06, 0.82, ROOF_Z + 0.08)), V((x * 0.7, 0.4, ROOF_Z + 0.07)), V((x, -0.25, ROOF_Z + 0.075)), V((x, -0.45, ROOF_Z + 0.072))], 0.006, c, 6)
    for k, (x, y) in enumerate(((-0.45, 0.2), (0.45, 0.25), (-0.3, 1.1))):
        coil(mb, V((x, y, ROOF_Z + 0.06)), 0.13, 5, M[cols[k * 2 % 6]], 0.007)
    for sx in (-1, 1): coil(mb, V((sx * 1.0, -2.3, deck_z(-2.3, 1.0) + 0.01)), 0.15, 5, M["rope_b" if sx < 0 else "rope_r"], 0.008)
    # ---- traveller across the cockpit floor (low: < 0.1 m) and mainsheet block
    mb.box(-0.84, -2.34, 0.35, 0.84, -2.26, 0.38, M["alu_dark"]); mb.rbox((0, -2.3, 0.40), (0.12, 0.10, 0.05), M["black"], 0.015)
    mb.sphere((0, -2.3, 0.46), 0.035, M["black"], 10, 6)
    # ---- cockpit floor detail (all < 0.08 m): hiking straps, bailers, sheet bags; instruments on the bulkhead
    for sx in (-1, 1):
        x = sx * 0.5; mb.tube([V((x, -3.45, 0.355)), V((x, -3.3, 0.40)), V((x, -2.6, 0.41)), V((x, -1.9, 0.40)), V((x, -1.2, 0.41)), V((x, -1.05, 0.355))], 0.012, M["rope_b"], 5)
        for y in (-3.45, -1.05): mb.box(x - 0.04, y - 0.04, 0.35, x + 0.04, y + 0.04, 0.37, M["steel"])
        mb.cyl((sx * 0.3, -3.85, 0.35), (sx * 0.3, -3.85, 0.358), 0.05, M["black"], 12)
        mb.rbox((sx * 0.78, -1.3, 0.55), (0.06, 0.45, 0.25), M["canvas"], 0.03)                              # sheet bags on the coaming wall
    for k, x in enumerate((-0.42, 0.42)):
        mb.box(x - 0.13, -0.615, 0.70, x + 0.13, -0.60, 0.88, M["black"]); mb.box(x - 0.11, -0.618, 0.72, x + 0.11, -0.615, 0.86, M["screen"])
    mb.cyl((0, -0.6, 0.82), (0, -0.66, 0.82), 0.07, M["black"], 16); mb.sphere((0, -0.64, 0.82), 0.055, M["screen"], 12, 6)   # compass
    for sx, c in ((-1, "red"), (1, "green")): mb.rbox((sx * 0.12, 3.86, KB.zd(3.86) + 0.55), (0.06, 0.05, 0.05), M[c] if c in M else M["red"], 0.01)
    # ---- rudder stock, tiller + extension (near the transom), bow fitting, sprit stub
    mb.cyl((0, -3.75, 0.35), (0, -3.75, 0.55), 0.04, M["alu_dark"], 10)
    mb.tube([V((0, -3.75, 0.53)), V((0, -3.3, 0.56)), V((0, -2.85, 0.6)), V((0, -2.6, 0.62))], 0.025, M["teak"], 8)
    mb.tube([V((0, -2.62, 0.62)), V((0.05, -2.75, 0.55)), V((0.18, -3.05, 0.45)), V((0.32, -3.3, 0.38))], 0.011, M["black"], 6)
    mb.sphere((0.32, -3.32, 0.38), 0.025, M["black"], 8, 6)
    mb.rbox((0, 3.88, KB.zd(3.88) + 0.03), (0.08, 0.16, 0.06), M["steel"], 0.015)
    # ---- keel fin + bulb, rudder blade (under water)
    mb.rbox((0, 0.15, -0.95), (0.08, 0.7, 1.3), M["black"], 0.03); mb.sphere((0, 0.05, -1.62), 0.2, M["black"], 12, 6, sc=(0.9, 4.0, 0.9))
    mb.rbox((0, -3.72, -0.5), (0.04, 0.32, 0.9), M["white"], 0.015)
    # ---- mast, spreaders, standing rigging
    mz0 = ROOF_Z + 0.05; top = 11.5
    mb.cyl((0, 0.9, mz0 - 0.03), (0, 0.9, mz0 + 0.05), 0.11, M["alu_dark"], 14)                        # mast collar
    mb.cyl((0, 0.9, mz0), (0, 0.9, 6.5), 0.07, M["mast"], 16, r1=0.068); mb.cyl((0, 0.9, 6.5), (0, 0.9, top), 0.068, M["mast"], 16, r1=0.045)
    mb.cyl((0, 0.9, top), (0, 0.9, top + 0.06), 0.05, M["alu_dark"], 10)
    mb.cyl((0, 0.9, top + 0.06), (0, 0.9, top + 0.75), 0.006, M["black"], 5)                           # wind instrument
    mb.cyl((0, 0.9, top + 0.75), (0.0, 0.55, top + 0.82), 0.004, M["black"], 5); mb.sphere((0, 0.53, top + 0.82), 0.03, M["red"], 8, 5)
    mb.cyl((0, 0.9, 2.62), (0, 0.9, 2.78), 0.08, M["alu_dark"], 10)                                     # gooseneck fitting
    for sx in (-1, 1):
        tip = V((sx * 0.78, 0.72, 6.45)); mb.cyl((0, 0.9, 6.5), tip, 0.022, M["mast"], 8, r1=0.012)
        cap = V((0, 0.9, 10.0)); ch = V((sx * (KB.b(0.65) - 0.08), 0.65, KB.zd(0.65) + 0.05)); low = V((sx * (KB.b(0.95) - 0.08), 0.95, KB.zd(0.95) + 0.05))
        mb.cyl(cap, tip, 0.0045, M["wire"], 5, cap=False); mb.cyl(tip, ch, 0.0045, M["wire"], 5, cap=False)
        mb.cyl(V((0, 0.9, 6.3)), low, 0.0045, M["wire"], 5, cap=False)
    mb.cyl((0, 3.9, 0.8), (0, 0.9, 10.0), 0.005, M["wire"], 5, cap=False)                               # forestay
    j = V((0, -2.5, 4.0)); mb.cyl((0, 0.85, top - 0.05), j, 0.005, M["wire"], 5, cap=False)              # split backstay
    mb.sphere(j, 0.02, M["steel"], 6, 4)
    for sx in (-1, 1): mb.cyl(j, (sx * 0.9, -3.98, KB.zd(-3.98) + 0.02), 0.004, M["wire"], 5, cap=False)
    ob = mb.done(C, parent); return ob

def winch(mb, M, p, r, h):
    mb.cyl(p, p + V((0, 0, h * 0.25)), r * 1.25, M["black"], 16)
    mb.cyl(p + V((0, 0, h * 0.25)), p + V((0, 0, h * 0.85)), r, M["chrome"], 16, r1=r * 0.82)
    mb.cyl(p + V((0, 0, h * 0.85)), p + V((0, 0, h)), r * 0.9, M["black"], 16, r1=r * 0.6)
    for k in range(3): mb.tube([p + V((r * 0.9 * math.cos(a), r * 0.9 * math.sin(a), h * (0.4 + 0.05 * k))) for a in np.linspace(k, k + 5.5, 12)], 0.006, M["rope_r"], 5)

def cleat(mb, M, p, yaw):
    c, s_ = math.cos(yaw), math.sin(yaw); R = lambda x, y, z: p + V((x * c - y * s_, x * s_ + y * c, z))
    mb.cyl(R(0, -0.05, 0), R(0, -0.05, 0.035), 0.012, M["alu"], 8); mb.cyl(R(0, 0.05, 0), R(0, 0.05, 0.035), 0.012, M["alu"], 8)
    mb.cyl(R(0, -0.09, 0.04), R(0, 0.09, 0.04), 0.013, M["alu"], 8)

def coil(mb, c, r, n, mat, rr):
    for k in range(n):
        rk = r * (1 - 0.06 * k); mb.tube([c + V((rk * math.cos(a), rk * math.sin(a) * 0.8, rr * 1.6 * k + 0.004 * math.sin(3 * a))) for a in np.linspace(0, 2 * math.pi, 18)], rr, mat, 5)

def boom_mesh(name, M, C, parent):
    mb = MB(name)
    pts = [V((0, -0.06 - 3.6 * i / 12, -0.07)) for i in range(13)]
    mb.tube(pts, lambda t: 0.055 if t < 0.85 else 0.055 - 0.12 * (t - 0.85), M["mast"], 12)
    mb.rbox((0, -3.64, -0.07), (0.07, 0.09, 0.1), M["alu_dark"], 0.02)
    mb.rbox((0, -3.15, -0.15), (0.05, 0.06, 0.07), M["black"], 0.015)                                  # mainsheet block
    mb.sphere((0, -3.15, -0.2), 0.03, M["black"], 8, 5)
    mb.cyl((0, -1.0, -0.12), (0, -0.12, -1.65), 0.012, M["black"], 8)                                    # vang (ends on the pivot axis)
    mb.cyl((0, -0.98, -0.12), (0, -0.98, -0.06), 0.03, M["alu_dark"], 8)
    mb.tube([V((0, -0.2, -0.04)), V((0, -1.5, -0.02)), V((0, -3.4, -0.02))], 0.006, M["rope_o"], 5)  # outhaul
    ob = mb.done(C, parent); return ob

def rope_obj(name, length, r, mat, C, parent, loc):
    """a straight rope along local +Y of the given length (stretched by a STRETCH_TO constraint)"""
    mb = MB(name); mb.cyl((0, 0, 0), (0, length, 0), r, mat, 6, cap=False)
    ob = mb.done(C, parent); ob.location = loc; return ob

# ================================================================= motor boats, RIB, small craft
def motor_hull(L, B, fb, draft, bowrise=0.4, transom=0.82, ns=2.4):
    hb = B / 2; y0, y1 = -L / 2, L / 2
    return Hull(B=[(y0, hb * transom), (y0 + 0.25 * L, hb * 0.98), (y0 + 0.5 * L, hb), (y0 + 0.72 * L, hb * 0.86), (y0 + 0.88 * L, hb * 0.55), (y1, 0.04)],
                ZD=[(y0, fb), (y0 + 0.5 * L, fb + 0.05), (y0 + 0.8 * L, fb + bowrise * 0.6), (y1, fb + bowrise)],
                ZK=[(y0, -draft * 0.5), (y0 + 0.4 * L, -draft), (y0 + 0.8 * L, -draft * 0.6), (y0 + 0.95 * L, 0.1), (y1, fb * 0.45)],
                NN=[(y0, ns * 1.2), (y0 + 0.5 * L, ns), (y1, 1.7)], y0=y0, y1=y1, flare=0.12)

def flat_deck(mb, H, mat, ya, yb, n=20, dz=0.0, inset=0.0):
    G = []
    for i in range(n + 1):
        y = ya + (yb - ya) * i / n; b = max(H.b(y) - inset, 0.01)
        G.append([V((-b + 2 * b * j / 8, y, H.zd(y) + dz)) for j in range(9)])
    mb.grid(G, mat, [[(p.x, p.y) for p in r] for r in G], flip=True)

def transom(mb, H, mat, nt=16):
    y = H.y0; sec = [H.sec(y, math.pi / 2 * k / nt) for k in range(nt + 1)]
    pts = [V((-p.x, y, p.z)) for p in sec[::-1]] + sec[1:]
    mb.face(pts[::-1], mat)

def rail(mb, pts, h, mat, every=4, r=0.014):
    tops = [p + V((0, 0, h)) for p in pts]; mb.tube(tops, r, mat, 6)
    for k, p in enumerate(pts):
        if k % every == 0 or k == len(pts) - 1: mb.cyl(p, tops[k], r * 0.8, mat, 6)

def edge_pts(H, sx, ya, yb, n, inset=0.06, dz=0.0):
    return [V((sx * (H.b(y) - inset), y, H.zd(y) + dz)) for y in np.linspace(ya, yb, n)]

def committee_boat(name, M, C, parent):
    """12 m motor yacht: navy topsides, white superstructure, flybridge, rails, flag mast dressed with signal flags"""
    H = motor_hull(12.0, 3.9, 1.35, 0.75, bowrise=0.55, transom=0.9); mb = MB(name)
    H.shell(mb, M["navy"], ns=60, nt=18); transom(mb, H, M["navy"])
    flat_deck(mb, H, M["deck"], -6.0, 6.0, 40)
    mb.box(-1.6, -5.9, H.zd(-5.0) + 0.0, 1.6, -3.3, H.zd(-5.0) + 0.02, M["teakdeck"])
    mb.box(-1.8, -6.75, 0.15, 1.8, -6.0, 0.25, M["teakdeck"])                                       # swim platform
    for sx in (-1, 1): mb.box(sx * 1.55, -6.0, 0.2, sx * 1.7, -6.7, 0.25, M["white"])
    for k in range(4): mb.cyl((0.9, -6.1 - 0.12 * k, 0.25 - 0.12 * k), (0.9, -6.1 - 0.12 * k, 0.25 - 0.12 * k), 0.01, M["steel"])
    # superstructure: saloon (y -3.2..2.2), dark windows band, flybridge on top
    mb.rbox((0, -0.5, 2.25), (3.1, 5.6, 1.6), M["white"], 0.12)
    for sx in (-1, 1): mb.box(sx * 1.56, -2.9, 2.0, sx * 1.57, 1.8, 2.75, M["window"])
    mb.box(-1.3, 2.21, 2.0, 1.3, 2.25, 2.8, M["window"]); mb.box(-1.3, -3.31, 1.8, 1.3, -3.28, 2.85, M["window"])
    mb.rbox((0, 2.4, 1.9), (2.6, 0.8, 1.0), M["white"], 0.1)                                          # windscreen base
    mb.rbox((0, -1.2, 3.12), (3.0, 4.2, 0.14), M["white"], 0.05)                                     # flybridge deck
    mb.rbox((0, 0.1, 3.55), (1.1, 0.6, 0.75), M["white"], 0.08); mb.box(-0.5, 0.42, 3.6, 0.5, 0.44, 3.9, M["smoked"])
    mb.cyl((0.2, 0.0, 3.75), (0.2, -0.15, 3.9), 0.17, M["black"], 16, cap=True)                    # wheel
    for sx in (-1, 1): mb.rbox((sx * 0.6, -1.6, 3.4), (0.7, 1.6, 0.45), M["cushion"], 0.1)
    fl = [V((sx * 1.45, y, 3.2)) for sx in (1,) for y in np.linspace(-3.2, 0.8, 9)]
    for sx in (-1, 1): rail(mb, [V((sx * 1.45, y, 3.19)) for y in np.linspace(-3.2, 0.9, 9)], 0.75, M["steel"], 2)
    rail(mb, [V((x, -3.25, 3.19)) for x in np.linspace(-1.45, 1.45, 5)], 0.75, M["steel"], 2)
    # bimini over the flybridge (navy canvas) on steel bows
    for y in (-2.9, -0.6):
        mb.tube([V((1.45 * math.cos(a), y, 4.0 + 0.35 * math.sin(a))) for a in np.linspace(0, math.pi, 10)], 0.018, M["steel"], 6)
    G = [[V((1.45 * math.cos(a), y, 4.02 + 0.35 * math.sin(a))) for a in np.linspace(0, math.pi, 10)] for y in np.linspace(-3.0, -0.5, 5)]
    mb.grid(G, M["canvas"], [[(p.x, p.y) for p in r] for r in G])
    # deck rails all round, fenders, cleats, anchor + chain
    for sx in (-1, 1):
        rail(mb, edge_pts(H, sx, -5.9, 5.6, 22, 0.08), 0.7, M["steel"], 3)
        for y in (-3.5, -1.0, 1.5):
            p = V((sx * (H.b(y) + 0.12), y, H.zd(y) - 0.55)); mb.sphere(p, 0.15, M["fender"], 12, 8, sc=(1, 1, 2.6))
            mb.cyl(p + V((0, 0, 0.4)), V((sx * (H.b(y) - 0.08), y, H.zd(y) + 0.7)), 0.006, M["rope_w"], 5)
    mb.tube([V((sx * 0.08, 5.6 + 0.3 * i, H.zd(5.6) + 0.05)) for sx in (1,) for i in range(3)], 0.02, M["steel"], 6)
    mb.cyl((0, 6.1, H.zd(6.0) + 0.02), (0, 9.5, -1.5), 0.02, M["chain"], 6)
    mb.rbox((0, 6.05, H.zd(6.0) - 0.2), (0.25, 0.15, 0.3), M["steel"], 0.04)
    # mast on the flybridge with radar dome, antennas, yards
    mt = V((0, -0.7, 3.2)); top = V((0, -0.7, 8.4))
    mb.cyl(mt, top, 0.06, M["white"], 12, r1=0.04)
    mb.cyl((-1.1, -0.7, 6.6), (1.1, -0.7, 6.6), 0.03, M["white"], 8)
    mb.cyl((0, -0.7, 5.2), (0, -0.7, 5.45), 0.32, M["white"], 16); mb.sphere((0, -0.7, 5.45), 0.32, M["white"], 16, 8, sc=(1, 1, 0.35))
    mb.cyl((0.35, -0.7, 4.0), (0.35, -0.7, 6.5), 0.012, M["black"], 5)
    # dressed with code flags (alpha strip) from the bow to the masthead
    for (a, b) in ((V((0, 6.0, H.zd(6.0) + 0.1)), top),):   # bow line only: the aft deck (race officer) stays clear
        mb.cyl(a, b, 0.004, M["wire"], 5, cap=False); d = (b - a); L = d.length; n = int(L / 0.55)
        for k in range(n):
            p = a + d * ((k + 0.5) / n); q = p + d.normalized() * 0.5; hang = V((0, 0, -0.38))
            u0 = (k % 8) / 8; mb.face([p, q, q + hang, p + hang], M["flags"], uvs=[(u0 + 0.005, 1), (u0 + 0.12, 1), (u0 + 0.12, 0), (u0 + 0.005, 0)])
    # committee flags on the yard: orange square flag + blue/white
    for sx, mat in ((1, M["flag_orange"]), (-1, M["flag_blue"])):
        p = V((sx * 1.05, -0.7, 6.6)); mb.face([p, p + V((0, -0.75, 0)), p + V((0, -0.75, -0.5)), p + V((0, 0, -0.5))], mat, uvs=[(0, 1), (1, 1), (1, 0), (0, 0)])
    # boarding ladder, life ring, horn
    mb.sphere((1.58, -3.7, 2.2), 0.3, M["lifering"], 16, 8, sc=(0.25, 1, 1))
    mb.cyl((-0.4, 1.0, 4.0), (-0.4, 1.4, 4.1), 0.06, M["chrome"], 10, r1=0.1)
    ob = mb.done(C, parent); return ob

def finish_boat(name, M, C, parent):
    H = motor_hull(8.0, 2.8, 1.0, 0.5, bowrise=0.4); mb = MB(name)
    H.shell(mb, M["whitehull"], ns=48, nt=16); transom(mb, H, M["whitehull"])
    flat_deck(mb, H, M["deck"], -4.0, 4.0, 30)
    mb.box(-1.0, -3.9, H.zd(-3.0) + 0.0, 1.0, -1.4, H.zd(-3.0) + 0.02, M["teakdeck"])
    for sx in (-1, 1): mb.tube(edge_pts(H, sx, -3.9, 3.8, 24, -0.005, -0.25), 0.035, M["stripe_blue"], 8)
    mb.rbox((0, 0.2, 1.55), (2.0, 2.4, 1.1), M["white"], 0.1); mb.rbox((0, 0.2, 2.15), (2.2, 2.7, 0.1), M["white"], 0.04)
    for sx in (-1, 1): mb.box(sx * 1.0, -0.6, 1.4, sx * 1.01, 1.1, 1.85, M["window"])
    mb.box(-0.85, 1.41, 1.3, 0.85, 1.43, 1.9, M["window"])
    for sx in (-1, 1): rail(mb, edge_pts(H, sx, -3.8, 3.5, 16, 0.07), 0.6, M["steel"], 3)
    for y in (-2.0, 0.5):
        for sx in (-1, 1): mb.sphere((sx * (H.b(y) + 0.1), y, 0.5), 0.12, M["fender_blue"], 10, 6, sc=(1, 1, 2.5))
    mb.rbox((0.4, -2.2, 1.25), (0.8, 0.6, 0.5), M["cushion"], 0.08)
    p0 = V((-0.6, -1.6, 1.05)); p1 = V((-0.6, -1.6, 4.6)); mb.cyl(p0, p1, 0.03, M["steel"], 8)
    mb.sphere(p1, 0.04, M["chrome"], 8, 5)
    mb.cyl((-0.6, -0.6, 2.2), (-0.6, -0.6, 3.8), 0.01, M["black"], 5)
    ob = mb.done(C, parent)
    # the blue finish flag: a cloth with folds, its own object (static)
    fb = MB(name + "_flag"); G = []; UV = []
    for i in range(9):
        z = 4.55 - 0.8 * i / 8; row = []; urow = []
        for j in range(13):
            u = j / 12; row.append(V((-0.6 + 0.04 * math.sin(u * 7 + z * 2) * u, -1.6 - 1.1 * u, z - 0.05 * u * u))); urow.append((u, i / 8))
        G.append(row); UV.append(urow)
    fb.grid(G, M["flag_blueF"], UV); fl = fb.done(C, parent)
    return ob

def rib(name, M, C, parent):
    """5.5 m umpire RIB: orange GRP hull, grey tubes, centre console with windscreen, outboard, flag pole.
    clear: |x| < 0.7, y -1.5 .. -0.45 above the deck (z 0.45) for the two umpire cards"""
    H = Hull(B=[(-2.6, 0.78), (-1.0, 0.85), (0.6, 0.82), (1.8, 0.6), (2.6, 0.12), (2.75, 0.0)],
             ZD=[(-2.6, 0.45), (0.0, 0.47), (2.0, 0.6), (2.75, 0.75)],
             ZK=[(-2.6, -0.22), (0.0, -0.3), (1.8, -0.15), (2.6, 0.25), (2.75, 0.5)],
             NN=[(-2.6, 1.6), (0.0, 1.4), (2.75, 1.2)], y0=-2.6, y1=2.75, flare=0.0)
    mb = MB(name); H.shell(mb, M["rib_hull"], ns=40, nt=14); transom(mb, H, M["rib_hull"])
    flat_deck(mb, H, M["rib_deck"], -2.6, 2.6, 24, dz=0.0, inset=0.0)
    # tubes: U around the bow, ends as cones past the transom
    path = []
    for y in np.linspace(-3.05, 2.2, 22): path.append(V((H.b(min(max(y, -2.6), 2.6)) + 0.12, y, 0.66 + 0.06 * max(0, y - 1.0))))
    arc = [V((0.95 * math.cos(a) * 0.9, 2.2 + 0.75 * math.sin(a), 0.74)) for a in np.linspace(0, math.pi, 13)[1:-1]]
    full = path + arc + [V((-p.x, p.y, p.z)) for p in path[::-1]]
    rr = lambda t: 0.25 * min(1, 0.25 + 4 * min(t, 1 - t)) if min(t, 1 - t) < 0.19 else 0.25
    mb.tube(full, rr, M["tube"], 14)
    mb.tube([p + V((0, 0, 0.0)) for p in full[2:-2]], lambda t: 0.012, M["rope_w"], 5)                   # grab line
    for k in range(4, len(full) - 4, 4): mb.sphere(full[k] + V((0.0, 0, 0.24)), 0.03, M["black"], 6, 4)
    mb.tube([p + V((0, 0, -0.18)) for p in full], 0.03, M["tube_dark"], 6)                               # rubbing strake
    # console (y -0.3 .. 0.5), windscreen, wheel, throttle; jockey seat forward
    mb.rbox((0, 0.12, 0.92), (0.8, 0.75, 0.95), M["white"], 0.08)
    mb.box(-0.38, -0.27, 0.95, 0.38, -0.25, 1.25, M["black"])                                              # dash
    G = [[V((x, -0.18 + 0.25 * t, 1.38 + 0.4 * t)) for x in np.linspace(-0.42, 0.42, 6)] for t in np.linspace(0, 1, 4)]
    mb.grid(G, M["screen"], [[(p.x, p.z) for p in r] for r in G])
    mb.tube([V((x, -0.18 + 0.25 * 1.02, 1.38 + 0.41)) for x in np.linspace(-0.42, 0.42, 6)], 0.012, M["steel"], 6)
    mb.cyl((0.12, -0.3, 1.15), (0.12, -0.42, 1.22), 0.16, M["black"], 16)
    mb.rbox((-0.25, -0.33, 1.2), (0.08, 0.1, 0.12), M["chrome"], 0.02)
    mb.rbox((0, 1.05, 0.75), (0.55, 0.6, 0.55), M["cushion"], 0.08); mb.rbox((0, 1.3, 1.15), (0.5, 0.15, 0.3), M["cushion"], 0.06)
    # flag pole at the aft port corner of the console (outside the umpires' spots), umpire flags
    p0 = V((-0.45, 0.5, 0.48)); p1 = V((-0.45, 0.5, 2.6)); mb.cyl(p0, p1, 0.02, M["steel"], 8)
    mb.face([p1, p1 + V((0, -0.6, 0)), p1 + V((0, -0.6, -0.42)), p1 + V((0, 0, -0.42))], M["flag_y"], uvs=[(0, 1), (1, 1), (1, 0), (0, 0)])
    mb.cyl((0.45, 0.5, 1.4), (0.45, 0.5, 2.3), 0.008, M["black"], 5)
    # outboard engine on the transom
    mb.rbox((0, -2.82, 1.05), (0.45, 0.65, 0.55), M["engine"], 0.12); mb.rbox((0, -2.8, 0.7), (0.3, 0.45, 0.2), M["engine"], 0.06)
    mb.rbox((0, -2.85, 0.15), (0.14, 0.3, 0.9), M["engine2"], 0.04); mb.rbox((0, -2.8, 1.3), (0.4, 0.55, 0.06), M["engine_band"], 0.02)
    mb.rbox((0, -2.62, 0.55), (0.3, 0.1, 0.18), M["alu_dark"], 0.03)
    # deck hardware: cleats, nav light, anchor locker
    for sx in (-1, 1): cleat(mb, M, V((sx * 0.55, -2.4, 0.46)), 0.0)
    mb.rbox((0, 2.2, 0.63), (0.3, 0.3, 0.05), M["white"], 0.02)
    ob = mb.done(C, parent); return ob

def inflatable_buoy(name, M, C, mat, h=1.6, r=0.6, loc=(0, 0, 0)):
    mb = MB(name)
    G = []; UV = []
    prof = [(0.0, -0.3), (r * 0.9, -0.28), (r, -0.1)] + [(r * (1 - 0.06 * (z / h) ** 2), z) for z in np.linspace(0.05, h - 0.18, 8)] + [(r * 0.85, h - 0.06), (r * 0.5, h), (0.0, h + 0.02)]
    for i in range(33):
        a = 2 * math.pi * i / 32; G.append([V((q[0] * math.cos(a), q[0] * math.sin(a), q[1])) for q in prof]); UV.append([(i / 32 * 4, q[1]) for q in prof])
    mb.grid(G, mat, UV, flip=True)
    for z in (0.18, h * 0.55):
        mb.tube([V(((r + 0.01) * math.cos(a), (r + 0.01) * math.sin(a), z)) for a in np.linspace(0, 2 * math.pi, 33)], 0.035, M["band_reflect"], 6)
    for k in range(4):
        a = k * math.pi / 2; c = V((r * 0.75 * math.cos(a), r * 0.75 * math.sin(a), h - 0.02))
        mb.tube([c + V((0.12 * math.cos(t) * -math.sin(a), 0.12 * math.cos(t) * math.cos(a), 0.12 * math.sin(t))) for t in np.linspace(0, math.pi, 7)], 0.018, M["black"], 5)
    mb.tube([V((r * math.cos(a), r * math.sin(a), -0.05)) for a in np.linspace(0, 2 * math.pi, 33)], 0.05, M["black"], 6)
    ob = mb.done(C); ob.location = loc; return ob

def sailboat_small(name, M, C, hullmat, cover, L=9.0, B=3.0, mast=12.0):
    """a cruising yacht at anchor: hull, deck, cabin, mast, boom with sail cover, rails"""
    H = Hull(B=[(-L / 2, B * 0.42), (-L * 0.2, B * 0.5), (L * 0.1, B * 0.48), (L * 0.32, B * 0.32), (L / 2, 0.03)],
             ZD=[(-L / 2, 0.8), (0, 0.85), (L / 2, 1.05)], ZK=[(-L / 2, -0.1), (0, -0.45), (L * 0.4, -0.2), (L / 2, 0.1)],
             NN=[(-L / 2, 3.2), (0, 2.6), (L / 2, 1.9)], y0=-L / 2, y1=L / 2, flare=0.05)
    mb = MB(name); H.shell(mb, hullmat, ns=40, nt=14); transom(mb, H, hullmat); flat_deck(mb, H, M["deck"], -L / 2, L / 2, 24)
    mb.rbox((0, 0.2, 1.05), (B * 0.55, L * 0.38, 0.45), M["white"], 0.12)
    for sx in (-1, 1): mb.box(sx * B * 0.276, -0.4, 1.0, sx * B * 0.277, 0.9, 1.15, M["window"])
    m0 = V((0, L * 0.12, 1.25)); mb.cyl(m0, m0 + V((0, 0, mast)), 0.07, M["alu"], 10, r1=0.05)
    mb.cyl(m0 + V((0, -0.1, 1.0)), m0 + V((0, -L * 0.42, 1.0)), 0.06, M["alu"], 8)
    mb.cyl(m0 + V((0, -0.2, 1.12)), m0 + V((0, -L * 0.38, 1.1)), 0.17, cover, 10, r1=0.1)
    mb.cyl(V((0, L / 2 - 0.1, 1.1)), m0 + V((0, 0, mast * 0.95)), 0.03, M["furled"], 8, r1=0.015)
    mb.cyl(m0 + V((0, 0, mast)), V((0, -L / 2 + 0.1, 0.9)), 0.005, M["wire"], 4, cap=False)
    for sx in (-1, 1):
        mb.cyl(m0 + V((0, 0, mast * 0.95)), V((sx * B * 0.45, L * 0.1, 0.9)), 0.005, M["wire"], 4, cap=False)
        rail(mb, edge_pts(H, sx, -L / 2 + 0.3, L / 2 - 0.6, 10, 0.07), 0.6, M["steel"], 3, 0.012)
    mb.rbox((0, -L / 2 + 1.2, 1.9), (B * 0.6, 1.4, 0.06), M["canvas"], 0.03)
    ob = mb.done(C); return ob

def fishing_boat(name, M, C):
    """Mediterranean llaut: red hull, white gunwale, wheelhouse, nets and floats on deck"""
    H = Hull(B=[(-3.6, 0.9), (-2.0, 1.25), (0.5, 1.3), (2.4, 0.9), (3.6, 0.05)],
             ZD=[(-3.6, 1.15), (0.0, 0.95), (3.6, 1.45)], ZK=[(-3.6, -0.2), (0.0, -0.55), (3.0, -0.4), (3.6, 0.3)],
             NN=[(-3.6, 2.4), (0, 2.2), (3.6, 1.8)], y0=-3.6, y1=3.6, flare=0.15)
    mb = MB(name); H.shell(mb, M["red_hull"], ns=40, nt=14); transom(mb, H, M["red_hull"])
    flat_deck(mb, H, M["wood"], -3.6, 3.6, 24, dz=-0.15)
    for sx in (-1, 1): mb.tube(edge_pts(H, sx, -3.55, 3.55, 24, 0.0, 0.02), 0.05, M["white"], 6)
    mb.rbox((0, -1.6, 1.75), (1.4, 1.3, 1.5), M["white"], 0.06); mb.rbox((0, -1.6, 2.55), (1.6, 1.5, 0.1), M["blue_trim"], 0.03)
    for sx in (-1, 1): mb.box(sx * 0.71, -2.0, 1.85, sx * 0.72, -1.2, 2.3, M["window"])
    mb.box(-0.55, -0.94, 1.85, 0.55, -0.93, 2.3, M["window"])
    mb.cyl((0, 0.3, 0.9), (0, 0.3, 5.0), 0.06, M["wood"], 8); mb.cyl((0, 0.3, 4.2), (0, -2.5, 3.0), 0.03, M["wood"], 6)
    mb.rbox((0.3, 1.4, 1.05), (1.0, 1.1, 0.35), M["net"], 0.15)
    for k in range(9): mb.sphere((-0.4 + 0.12 * k, 1.2 + 0.08 * (k % 3), 1.25), 0.07, M["float_o"], 8, 5)
    for k in range(3): mb.rbox((-0.6 + 0.4 * k, -3.0, 1.2), (0.35, 0.5, 0.3), M["crate"], 0.02)
    mb.cyl((0, -1.6, 2.6), (0, -1.6, 3.4), 0.02, M["steel"], 5); mb.sphere((0, -1.6, 3.4), 0.08, M["white"], 8, 5)
    ob = mb.done(C); return ob

def dinghy(name, M, C, mat, L=3.6):
    H = Hull(B=[(-L / 2, 0.62), (0, 0.75), (L * 0.32, 0.55), (L / 2, 0.05)], ZD=[(-L / 2, 0.55), (0, 0.55), (L / 2, 0.75)],
             ZK=[(-L / 2, -0.12), (0, -0.2), (L / 2, 0.3)], NN=[(-L / 2, 2.0), (L / 2, 1.5)], y0=-L / 2, y1=L / 2)
    mb = MB(name); H.shell(mb, mat, ns=24, nt=10); transom(mb, H, mat); flat_deck(mb, H, M["dinghy_in"], -L / 2, L / 2, 12, dz=-0.25)
    for sx in (-1, 1): mb.tube(edge_pts(H, sx, -L / 2 + 0.02, L / 2 - 0.05, 14, 0.0, 0.0), 0.035, M["wood"], 6)
    for y in (-0.5, 0.4): mb.box(-H.b(y) + 0.05, y - 0.13, 0.38, H.b(y) - 0.05, y + 0.13, 0.42, M["wood"])
    mb.rbox((0, -L / 2 - 0.12, 0.85), (0.3, 0.42, 0.42), M["engine"], 0.08); mb.rbox((0, -L / 2 - 0.12, 0.2), (0.1, 0.18, 0.8), M["engine2"], 0.03)
    ob = mb.done(C); return ob

def pedalo(name, M, C):
    mb = MB(name)
    for sx in (-1, 1):
        mb.rbox((sx * 0.6, 0, 0.12), (0.5, 3.6, 0.42), M["white"], 0.2)
        mb.rbox((sx * 0.6, 1.8, 0.2), (0.4, 0.5, 0.32), M["white"], 0.18)
    mb.rbox((0, -0.2, 0.42), (1.6, 2.2, 0.1), M["ped_blue"], 0.04)
    for sx in (-1, 1): mb.rbox((sx * 0.35, -0.6, 0.6), (0.55, 0.5, 0.25), M["ped_yel"], 0.08); mb.rbox((sx * 0.35, -0.9, 0.85), (0.55, 0.12, 0.5), M["ped_yel"], 0.05)
    G = [[V((x, -1.2 + 2.6 * t, 1.9 - 1.5 * t + 0.25 * math.sin(math.pi * t))) for x in np.linspace(-0.3, 0.3, 4)] for t in np.linspace(0, 1, 10)]
    mb.grid(G, M["ped_slide"], [[(p.x, p.y) for p in r] for r in G], flip=True)
    for sx in (-1, 1): mb.tube([V((sx * 0.32, -1.2 + 2.6 * t, 2.0 - 1.5 * t + 0.25 * math.sin(math.pi * t))) for t in np.linspace(0, 1, 10)], 0.03, M["ped_slide"], 6)
    mb.cyl((-0.25, -1.3, 0.45), (-0.25, -1.3, 1.9), 0.03, M["steel"], 6); mb.cyl((0.25, -1.3, 0.45), (0.25, -1.3, 1.9), 0.03, M["steel"], 6)
    for k in range(4): mb.cyl((-0.25, -1.3, 0.75 + 0.3 * k), (0.25, -1.3, 0.75 + 0.3 * k), 0.02, M["steel"], 5)
    ob = mb.done(C); return ob

def speedboat(name, M, C, hullmat, stripe):
    H = motor_hull(6.0, 2.3, 0.85, 0.4, bowrise=0.35); mb = MB(name)
    H.shell(mb, hullmat, ns=36, nt=14); transom(mb, H, hullmat); flat_deck(mb, H, M["white"], -3.0, 3.0, 24)
    for sx in (-1, 1): mb.tube(edge_pts(H, sx, -2.9, 2.8, 18, -0.01, -0.22), 0.05, stripe, 6)
    mb.rbox((0, -0.6, 0.9), (1.9, 2.6, 0.25), M["cushion"], 0.1)
    G = [[V((x, 0.7 + 0.3 * t, 1.0 + 0.4 * t)) for x in np.linspace(-0.85, 0.85, 6)] for t in np.linspace(0, 1, 3)]
    mb.grid(G, M["screen"], [[(p.x, p.z) for p in r] for r in G])
    mb.rbox((0, -3.15, 0.85), (0.5, 0.6, 0.6), M["engine"], 0.1)
    ob = mb.done(C); return ob

def float_buoy(mb, M, p, mat, flag=None, rs=random):
    mb.sphere(p + V((0, 0, 0.08)), 0.22, mat, 12, 7, sc=(1, 1, 0.8))
    if flag:
        top = p + V((0, 0, 1.5)); mb.cyl(p + V((0, 0, 0.2)), top, 0.015, M["black"], 5)
        mb.face([top, top + V((0.35, 0.05, 0)), top + V((0.35, 0.05, -0.25)), top + V((0, 0, -0.25))], flag, uvs=[(0, 1), (1, 1), (1, 0), (0, 0)])

# ================================================================= coast: houses, trees, rocks
def house_proto(name, W, D, floors, roof, M, C, rs):
    """a house body (facade UVs in 12 m tiles, ground floor at v 0), hip or flat roof; front facade at y = 0 facing -y,
    footprint x 0..W, y 0..D; foundation down to z = -6"""
    mb = MB(name); Hh = 3.0 * floors
    def wall(p0, p1, u0):
        L = (V(p1) - V(p0)).length; uvs = [(u0, -0.5), (u0 + L / 12, -0.5), (u0 + L / 12, Hh / 12), (u0, Hh / 12)]
        mb.face([V(p0) + V((0, 0, -6)), V(p1) + V((0, 0, -6)), V(p1) + V((0, 0, Hh)), V(p0) + V((0, 0, Hh))], M["facade"], uvs=uvs)
        return u0 + L / 12
    u = rs.choice([0, 0.25, 0.5, 0.75])
    u = wall((0, 0, 0), (W, 0, 0), u); u = wall((W, 0, 0), (W, D, 0), u); u = wall((W, D, 0), (0, D, 0), u); wall((0, D, 0), (0, 0, 0), u)
    ov = 0.35
    if roof == "hip":
        rh = min(W, D) / 2 * math.tan(math.radians(24)); a, b = (W, D)
        c0 = V((-ov, -ov, Hh)); c1 = V((W + ov, -ov, Hh)); c2 = V((W + ov, D + ov, Hh)); c3 = V((-ov, D + ov, Hh))
        if W >= D: r0 = V((D / 2, D / 2, Hh + rh)); r1 = V((W - D / 2, D / 2, Hh + rh))
        else: r0 = V((W / 2, W / 2, Hh + rh)); r1 = V((W / 2, D - W / 2, Hh + rh))
        if W >= D:
            mb.face([c0, c1, r1, r0], M["roof"]); mb.face([c2, c3, r0, r1], M["roof"]); mb.face([c1, c2, r1], M["roof"]); mb.face([c3, c0, r0], M["roof"])
        else:
            mb.face([c0, c1, r0], M["roof"]); mb.face([c2, c3, r1], M["roof"]); mb.face([c1, c2, r1, r0], M["roof"]); mb.face([c3, c0, r0, r1], M["roof"])
        mb.face([c3 + V((0, 0, -0.12)), c2 + V((0, 0, -0.12)), c1 + V((0, 0, -0.12)), c0 + V((0, 0, -0.12))], M["eave"])
        for (p, q) in ((c0, c1), (c1, c2), (c2, c3), (c3, c0)): mb.cyl(p + V((0, 0, -0.06)), q + V((0, 0, -0.06)), 0.07, M["roof"], 6)
        if rs.rand() < 0.5:
            cx, cy = rs.uniform(1, W - 1), rs.uniform(1, D - 1); mb.box(cx - 0.3, cy - 0.3, Hh, cx + 0.3, cy + 0.3, Hh + rh + 0.8, M["plaster_w"]); mb.box(cx - 0.4, cy - 0.4, Hh + rh + 0.8, cx + 0.4, cy + 0.4, Hh + rh + 0.9, M["roof"])
    else:
        mb.face([(0, 0, Hh), (W, 0, Hh), (W, D, Hh), (0, D, Hh)], M["terrace"])
        for (p, q) in (((0, 0), (W, 0)), ((W, 0), (W, D)), ((W, D), (0, D)), ((0, D), (0, 0))):
            mb.box(min(p[0], q[0]) - 0.1, min(p[1], q[1]) - 0.1, Hh, max(p[0], q[0]) + 0.1, max(p[1], q[1]) + 0.1, Hh + 0.9, M["plaster_w"])
        if rs.rand() < 0.7: mb.cyl((W * 0.7, D * 0.6, Hh), (W * 0.7, D * 0.6, Hh + 1.3), 0.5, M["tank"], 10)
        if rs.rand() < 0.6:                                                                                  # pergola / awning
            mb.box(0.6, 0.6, Hh + 2.2, W * 0.5, D * 0.5, Hh + 2.3, M[rs.choice(["awn_r", "awn_g", "awn_y", "awn_b"])])
            for (x, y) in ((0.7, 0.7), (W * 0.5 - 0.1, 0.7)): mb.cyl((x, y, Hh), (x, y, Hh + 2.2), 0.05, M["plaster_w"], 5)
        if rs.rand() < 0.5:                                                                                  # laundry line
            for k in range(5): mb.box(1 + k * 0.5, D - 1.2, Hh + 0.8, 1.35 + k * 0.5, D - 1.18, Hh + 1.5, M[rs.choice(["awn_r", "awn_y", "awn_b", "plaster_w"])])
    return mb.mesh()

def pine_proto(name, M, rs, h=12.0, R=5.0):
    """umbrella (stone) pine: forked bare trunk, a flat wide crown made of lumpy blobs"""
    mb = MB(name)
    base = V((0, 0, -0.5)); fork = V((rs.uniform(-0.6, 0.6), rs.uniform(-0.6, 0.6), h * 0.55)); mb.cyl(base, fork, 0.32, M["pinebark"], 7, r1=0.22)
    tops = []
    for k in range(3):
        a = k * 2.1 + rs.uniform(-0.3, 0.3); t = fork + V((math.cos(a) * R * 0.45, math.sin(a) * R * 0.45, h * 0.3)); mb.cyl(fork, t, 0.18, M["pinebark"], 6, r1=0.1); tops.append(t)
    for k in range(14):
        a = rs.uniform(0, 2 * math.pi); r = R * math.sqrt(rs.uniform(0, 1)) * 0.75
        c = V((math.cos(a) * r, math.sin(a) * r, h * 0.86 + rs.uniform(-0.5, 0.6) - 0.06 * r * r))
        mb.sphere(c, rs.uniform(1.6, 2.4), M["pineleaf"][k % len(M["pineleaf"])], 10, 6, sc=(1.0, 1.0, 0.42))
    return mb.mesh()

def cypress_proto(name, M, rs, h=11.0):
    mb = MB(name); mb.cyl((0, 0, -0.5), (0, 0, 1.0), 0.18, M["pinebark"], 6)
    for k in range(5):
        z = 0.6 + k * h * 0.17; r = 0.95 * (1 - k / 6.0) + 0.15
        mb.sphere((rs.uniform(-0.1, 0.1), rs.uniform(-0.1, 0.1), z + h * 0.12), r, M["cypress"], 9, 7, sc=(1, 1, 2.0))
    mb.cyl((0, 0, 0.6), (0, 0, h), 0.85, M["cypress"], 9, r1=0.05)
    return mb.mesh()

def shrub_proto(name, M, rs, R=1.2, mat=None):
    mb = MB(name)
    for k in range(4):
        c = V((rs.uniform(-R, R) * 0.5, rs.uniform(-R, R) * 0.5, R * 0.3)); mb.sphere(c, R * rs.uniform(0.55, 0.8), mat, 8, 5, sc=(1, 1, 0.7))
    return mb.mesh()

def palm_proto(name, M, rs, h=8.0):
    mb = MB(name); pts = [V((0.6 * math.sin(t * 1.2), 0, t * h)) for t in np.linspace(0, 1, 8)]; mb.tube(pts, lambda t: 0.25 - 0.08 * t, M["palmbark"], 8)
    top = pts[-1]
    for k in range(11):
        a = k * 2 * math.pi / 11 + rs.uniform(-0.2, 0.2); d = V((math.cos(a), math.sin(a), 0)); L = rs.uniform(2.4, 3.2)
        G = []; UV = []
        for i in range(7):
            t = i / 6; c = top + d * (L * t) + V((0, 0, 0.9 * t - 1.9 * t * t)); side = d.cross(V((0, 0, 1))) * (0.45 * math.sin(math.pi * min(1, t * 1.15)))
            G.append([c - side + V((0, 0, -0.15 * math.sin(math.pi * t))), c, c + side + V((0, 0, -0.15 * math.sin(math.pi * t)))]); UV.append([(0, t), (0.5, t), (1, t)])
        mb.grid(G, M["palmleaf"], UV)
    return mb.mesh()

def rock_proto(name, M, rs, r=1.5):
    bm = bmesh.new(); bmesh.ops.create_icosphere(bm, subdivisions=2, radius=r)
    ph = [rs.uniform(0, 6) for _ in range(6)]
    for v in bm.verts:
        n = v.co.normalized(); d = 1 + 0.22 * math.sin(n.x * 3 + ph[0]) * math.sin(n.y * 2.5 + ph[1]) + 0.12 * math.sin(n.z * 5 + ph[2]) + 0.08 * math.sin(n.x * 7 + n.y * 6 + ph[3])
        v.co = V((n.x * r * d * 1.2, n.y * r * d, n.z * r * d * 0.7))
    me = bpy.data.meshes.new(name); bm.to_mesh(me); bm.free(); me.materials.append(M["rock"])
    for p in me.polygons: p.use_smooth = False
    return me

def harbour_boat_proto(name, M, rs, kind):
    """small moored boats seen from 300-600 m: llaut, small motor boat, sailing yacht (with mast)"""
    if kind == "llaut":
        mb = MB(name); H = Hull(B=[(-3, 0.85), (0, 1.1), (2.2, 0.8), (3, 0.05)], ZD=[(-3, 0.95), (0, 0.8), (3, 1.25)], ZK=[(-3, -0.2), (0, -0.4), (3, 0.3)], NN=[(-3, 2.4), (3, 1.8)], y0=-3, y1=3, flare=0.15)
        H.shell(mb, M["hb_hull"], ns=16, nt=8); transom(mb, H, M["hb_hull"]); flat_deck(mb, H, M["wood"], -3, 3, 8, dz=-0.1)
        mb.rbox((0, -1.2, 1.4), (1.1, 1.0, 1.1), M["white"], 0.05); mb.cyl((0, 0.5, 0.8), (0, 0.5, 3.8), 0.05, M["wood"], 6)
    elif kind == "motor":
        mb = MB(name); H = motor_hull(5.5, 2.1, 0.8, 0.35); H.shell(mb, M["hb_hull"], ns=16, nt=8); transom(mb, H, M["hb_hull"]); flat_deck(mb, H, M["white"], -2.75, 2.75, 8)
        mb.rbox((0, 0.2, 1.1), (1.4, 1.2, 0.6), M["hb_top"], 0.1); mb.box(-0.6, 0.79, 1.0, 0.6, 0.81, 1.3, M["window"])
    else:
        mb = MB(name); H = Hull(B=[(-4, 1.2), (0, 1.5), (2.5, 1.0), (4, 0.03)], ZD=[(-4, 0.8), (4, 1.0)], ZK=[(-4, -0.1), (0, -0.4), (4, 0.1)], NN=[(-4, 3), (4, 1.9)], y0=-4, y1=4)
        H.shell(mb, M["hb_hull"], ns=16, nt=8); transom(mb, H, M["hb_hull"]); flat_deck(mb, H, M["deck"], -4, 4, 8)
        mb.rbox((0, 0.3, 1.0), (1.6, 3.0, 0.4), M["white"], 0.1); mb.cyl((0, 1.0, 1.0), (0, 1.0, 12.0), 0.07, M["alu"], 6, r1=0.04)
        mb.cyl((0, 0.9, 2.0), (0, -3.0, 2.0), 0.14, M["hb_top"], 8, r1=0.08)
        mb.cyl((0, 1.0, 12.0), (0, -3.9, 0.9), 0.01, M["wire"], 4, cap=False); mb.cyl((0, 1.0, 11.0), (0, 3.9, 1.0), 0.01, M["wire"], 4, cap=False)
    return mb.mesh()

def umbrella_proto(name, M, mat):
    mb = MB(name); mb.cyl((0, 0, 0), (0, 0, 2.2), 0.03, M["white"], 5)
    G = [[V((1.1 * t * math.cos(a), 1.1 * t * math.sin(a), 2.3 - 0.35 * t * t)) for a in np.linspace(0, 2 * math.pi, 17)] for t in np.linspace(0, 1, 4)]
    UV = [[(j / 16 * 8, i / 3) for j in range(17)] for i in range(4)]
    mb.grid(G, mat, UV); return mb.mesh()
