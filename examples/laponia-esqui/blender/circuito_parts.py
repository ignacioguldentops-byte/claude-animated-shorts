# Geometry builders for the F1 circuit set (circuito.py). MB mesh builder, houses, trees and rocks copied from
# /home/user/regata/bahia_parts.py (the bay set); F1-specific trackside props are added at the end.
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

# ================================================================= F1 circuit props
def spectator_proto(name, M, kind, rs):
    """simple 3D fan, facing +Y, origin at the seat (seated) or between the feet (standing).  Material slots read instancer
    attributes: shirt 'tint', skin 'skin', hair 'hair', trousers 'pants', cap / scarf 'tint2'; flag 'uvo' (atlas cell)."""
    mb = MB(name); sh, sk, hr, pa, t2 = M["shirt"], M["skin"], M["hair"], M["pants"], M["tint2"]
    seated = kind in ("sit", "sit_up", "sit_one", "sit_cap")
    if seated:
        hip = V((0, 0, 0.0)); mb.rbox((0, 0.18, 0.06), (0.34, 0.42, 0.14), pa, 0.05)             # thighs
        for sx in (-1, 1): mb.cyl((sx * 0.09, 0.36, 0.02), (sx * 0.09, 0.40, -0.40), 0.06, pa, 6)  # shins
    else:
        hip = V((0, 0, 0.88))
        for sx in (-1, 1): mb.cyl((sx * 0.09, 0.0, 0.0), (sx * 0.09, 0.0, 0.88), 0.07, pa, 6, r1=0.08)
    z0 = hip.z
    mb.rbox((0, 0, z0 + 0.30), (0.40, 0.24, 0.58), sh, 0.08)                                       # torso
    mb.cyl((0, 0, z0 + 0.58), (0, 0, z0 + 0.66), 0.05, sk, 6)                                       # neck
    mb.sphere((0, 0.01, z0 + 0.76), 0.115, sk, 12, 8, sc=(0.92, 1.0, 1.08))                         # head
    if kind == "sit_cap": mb.sphere((0, 0.0, z0 + 0.80), 0.12, t2, 12, 6, sc=(1.0, 1.0, 0.75)); mb.box(-0.08, 0.08, z0 + 0.80, 0.08, 0.2, z0 + 0.815, t2)
    else: mb.sphere((0, -0.015, z0 + 0.79), 0.118, hr, 12, 6, sc=(0.95, 1.0, 0.85))
    sho = [V((sx * 0.22, 0, z0 + 0.52)) for sx in (-1, 1)]
    def arm(s, hand, elbow=None):
        e = elbow or (s + hand) / 2; mb.cyl(s, e, 0.055, sh, 6); mb.cyl(e, hand, 0.045, sk, 6); mb.sphere(hand, 0.05, sk, 6, 4)
    if kind in ("sit", "sit_cap"):
        for s in sho: arm(s, V((s.x * 0.8, 0.30, z0 + 0.12)), V((s.x * 1.05, 0.08, z0 + 0.25)))
    elif kind == "sit_one":
        arm(sho[0], V((-0.18, 0.30, z0 + 0.12)), V((-0.24, 0.08, z0 + 0.25))); arm(sho[1], V((0.32, 0.10, z0 + 1.20)), V((0.34, 0.05, z0 + 0.86)))
    elif kind == "sit_up":
        for s in sho: arm(s, V((s.x * 1.6, 0.12, z0 + 1.22)), V((s.x * 1.5, 0.05, z0 + 0.88)))
    elif kind == "stand_up":
        for s in sho: arm(s, V((s.x * 1.7, 0.10, z0 + 1.25)), V((s.x * 1.6, 0.05, z0 + 0.90)))
    elif kind == "stand_flag":
        arm(sho[0], V((-0.18, 0.12, z0 + 0.15)), V((-0.26, 0.0, z0 + 0.3)))
        hand = V((0.36, 0.12, z0 + 1.05)); arm(sho[1], hand, V((0.34, 0.06, z0 + 0.80)))
        top = hand + V((0.04, 0, 0.75)); mb.cyl(hand + V((0, 0, -0.15)), top, 0.012, M["pole"], 5)
        # waving flag: 0.9 x 0.45, uv in one 1/4 x 1/4 atlas cell (offset per instance by 'uvo')
        G = []; UV = []
        for i in range(5):
            t = i / 4; G.append([top + V((t * 0.9, 0.06 * math.sin(t * 5.0), -0.45 * k - 0.04 * t)) for k in (1, 0)]); UV.append([(t * 0.25, 0.0), (t * 0.25, 0.25)])
        mb.grid(G, M["flag"], UV)
    else:   # stand
        for s in sho: arm(s, V((s.x * 0.9, 0.10, z0 + 0.0)), V((s.x * 1.1, 0.0, z0 + 0.25)))
    return mb.mesh()

def tyre_stack_proto(name, M, n=5):
    mb = MB(name)
    for k in range(n):
        z = 0.03 + k * 0.255; prof = [(0, 0.20), (0.0, 0.27), (0.02, 0.30), (0.10, 0.31), (0.23, 0.30), (0.25, 0.27), (0.25, 0.20)]
        G = [[V((0.30 * 0 + r * math.cos(a), r * math.sin(a), z + h)) for (h, r) in prof] for a in np.linspace(0, 2 * math.pi, 15)]
        mb.grid(G, M["tyre"], [[(i / 14 * 6, j / 6) for j in range(len(prof))] for i in range(15)])
    mb.cyl((0, 0, 0), (0, 0, n * 0.255 + 0.03), 0.02, M["steel"], 4)
    return mb.mesh()

def cone_proto(name, M):
    mb = MB(name); mb.box(-0.17, -0.17, 0, 0.17, 0.17, 0.03, M["cone"])
    mb.cyl((0, 0, 0.03), (0, 0, 0.5), 0.13, M["cone"], 12, r1=0.025)
    mb.cyl((0, 0, 0.22), (0, 0, 0.30), 0.093, M["white"], 12, r1=0.078); return mb.mesh()

def marshal_post(name, M, C):
    """orange cabin on a raised platform with railings, stairs, flag rack, extinguishers, cones; front (track) = -Y"""
    mb = MB(name); o, w, st, k = M["orange"], M["white"], M["steel"], M["black"]
    for x in (-1.3, 1.3):
        for y in (-1.3, 1.3): mb.cyl((x, y, 0), (x, y, 1.2), 0.06, st, 6)
    mb.box(-1.5, -1.5, 1.2, 1.5, 1.5, 1.32, M["grating"])
    mb.box(-1.1, -0.2, 1.32, 1.1, 1.3, 3.5, o); mb.box(-1.25, -0.45, 3.5, 1.25, 1.45, 3.65, w)
    mb.box(-0.9, -0.21, 2.2, 0.9, -0.19, 3.2, M["glass"])
    mb.box(-0.6, 1.31, 1.32, 0.2, 1.33, 3.1, w)
    for (a, b) in (((-1.5, -1.5), (1.5, -1.5)), ((-1.5, -1.5), (-1.5, 1.5)), ((1.5, -1.5), (1.5, 1.5))):
        mb.cyl((a[0], a[1], 2.3), (b[0], b[1], 2.3), 0.03, o, 6); mb.cyl((a[0], a[1], 1.8), (b[0], b[1], 1.8), 0.025, o, 6)
    for x in (-1.5, 0.0, 1.5): mb.cyl((x, -1.5, 1.32), (x, -1.5, 2.3), 0.03, o, 6)
    for i in range(6): mb.box(1.5, -1.0 + i * 0.4, 1.2 - i * 0.2, 2.3, -0.7 + i * 0.4, 1.25 - i * 0.2, st)               # stairs
    for i, c in enumerate(["flag_y", "flag_b", "flag_r", "flag_g", "white", "flag_k"]):                                   # flag rack
        x = -1.0 + i * 0.25; mb.cyl((x, -1.45, 1.32), (x, -1.45, 2.4), 0.012, k, 4); mb.face([(x, -1.47, 2.4), (x + 0.22, -1.47, 2.4), (x + 0.22, -1.47, 2.08), (x, -1.47, 2.08)], M[c])
    for x in (-0.9, -0.6): mb.cyl((x, -1.75, 0), (x, -1.75, 0.6), 0.09, M["red"], 10); mb.cyl((x, -1.75, 0.6), (x, -1.75, 0.7), 0.03, k, 6)
    mb.box(-0.4, -0.35, 3.65, 0.4, 0.35, 3.75, o); mb.cyl((0, 0, 3.75), (0, 0, 5.2), 0.03, st, 6)
    mb.sphere((0, 0, 5.25), 0.1, M["light_g"], 8, 5)
    return mb.done(C)

def lattice_tower(name, M, C, h=24.0, wdt=2.2, cols="#e8e8e8"):
    """steel lattice mast with a TV camera platform and a floodlight / speaker head"""
    mb = MB(name); st = M["lattice"]; hw = wdt / 2
    corners = [(-hw, -hw), (hw, -hw), (hw, hw), (-hw, hw)]
    for (x, y) in corners: mb.cyl((x, y, 0), (x * 0.55, y * 0.55, h), 0.07, st, 6)
    nseg = int(h / 2.0)
    for i in range(nseg):
        z0, z1 = i * h / nseg, (i + 1) * h / nseg; f0, f1 = 1 - 0.45 * z0 / h, 1 - 0.45 * z1 / h
        for a, b in zip(corners, corners[1:] + corners[:1]):
            mb.cyl((a[0] * f0, a[1] * f0, z0), (b[0] * f1, b[1] * f1, z1), 0.03, st, 4); mb.cyl((a[0] * f1, a[1] * f1, z1), (b[0] * f1, b[1] * f1, z1), 0.03, st, 4)
    zp = h * 0.55; mb.box(-hw - 0.8, -hw - 0.8, zp, hw + 0.8, hw + 0.8, zp + 0.12, M["grating"])
    for (x, y) in [(-hw - 0.8, -hw - 0.8), (hw + 0.8, -hw - 0.8), (hw + 0.8, hw + 0.8), (-hw - 0.8, hw + 0.8)]: mb.cyl((x, y, zp), (x, y, zp + 1.1), 0.03, M["orange"], 5)
    mb.rbox((0, -hw - 0.2, zp + 1.0), (0.4, 0.8, 0.45), M["black"], 0.05); mb.cyl((0, -hw - 0.6, zp + 1.0), (0, -hw - 1.1, zp + 1.0), 0.12, M["black"], 10)
    mb.box(-0.4, -0.2, zp + 0.12, 0.4, 0.2, zp + 0.7, M["black"])
    mb.box(-hw * 0.6 - 0.6, -0.4, h, hw * 0.6 + 0.6, 0.4, h + 0.2, st)
    for i in range(3):
        for j in range(2): mb.rbox((-0.8 + i * 0.8, -0.35, h + 0.6 + j * 0.65), (0.6, 0.3, 0.55), M["lamp"], 0.05)
    return mb.done(C)
