# The two rigged F1 cars of the circuit set (generic 2022+ ground-effect shape, no real livery).
# Local frame: +Y forward (nose), +X right, +Z up; origin on the ground under the car's centre (mid-wheelbase).
#   <p>            root EMPTY: location, rotation_euler = (pitch, roll, yaw) XYZ
#   <p>_steerL/R   front steering pivots (hub centres), rotation_euler.z = steer (+ = left); children <p>_wFL / _wFR
#   <p>_wFL/FR/RL/RR wheel spin pivots at the hub centres, rotation_euler.x = angle (forward roll = -distance / R_TYRE)
#   <p>_drs        DRS flap pivot on the flap's trailing edge, rotation_euler.x = a (0 closed, ~0.8 open: leading edge up)
#   <p>_rainlight  object with material <p>_rain (Principled, Emission Strength 0..30)
#   <p>_discs      the four brake discs, material <p>_disc (Principled, Emission Strength for the glow)
#   HEAD           where the 2D driver head card goes (local coordinates)
import bpy, bmesh, math
import numpy as np
from mathutils import Vector, Matrix
import bk
from bk import hexc
from circuito_parts import MB

V = Vector
R_TYRE = 0.36
WB = 3.6; YF = WB / 2; YR = -WB / 2
XF = 0.835; XR = 0.795                 # wheel centre half-track (front / rear)
TW_F = 0.305; TW_R = 0.405             # tyre widths
HEAD = (0.0, 0.03, 0.80)

# ================================================================= shape helpers
def loft(mb, secs, mat, n=28, cap0=True, cap1=True, smooth=True):
    """closed loft along Y: secs = [(y, cx, wb, wt, zb, zt, ex)] (bottom / top half widths, superellipse exponent ex).
    Each ring is a rounded section whose half width goes from wb (bottom) to wt (top)."""
    bm = mb.bm; mi = mb._mi(mat); rings = []
    for (y, cx, wb, wt, zb, zt, ex) in secs:
        zc = (zb + zt) / 2; h = (zt - zb) / 2; ring = []
        for k in range(n):
            t = 2 * math.pi * k / n; c, s = math.cos(t), math.sin(t)
            sx = math.copysign(abs(c) ** (2 / ex), c); sz = math.copysign(abs(s) ** (2 / ex), s)
            f = (sz + 1) / 2; w = wb + (wt - wb) * f
            ring.append(bm.verts.new(mb.T((cx + w * sx, y, zc + h * sz))))
        rings.append(ring)
    for i in range(len(rings) - 1):
        a, b = rings[i], rings[i + 1]
        for k in range(n):
            q = [a[k], a[(k + 1) % n], b[(k + 1) % n], b[k]]
            if secs[i + 1][0] < secs[i][0]: q = q[::-1]
            f = bm.faces.new(q); f.material_index = mi; f.smooth = smooth
            for l in f.loops: p = l.vert.co; l[mb.uv].uv = (p.y, p.z)
    for (ring, cap, first) in ((rings[0], cap0, True), (rings[-1], cap1, False)):
        if not cap: continue
        r = ring if (first == (secs[-1][0] < secs[0][0])) else ring[::-1]
        f = bm.faces.new(r); f.material_index = mi
    return rings

def airfoil(chord, thick, camber=0.05, k=9):
    """closed profile (s along chord 0..1, offset along normal), TE -> upper -> LE -> lower -> TE"""
    ss = [(1 - math.cos(math.pi * i / k)) / 2 for i in range(k + 1)]
    tf = lambda s: 5 * thick * (0.2969 * math.sqrt(s) - 0.126 * s - 0.3516 * s * s + 0.2843 * s ** 3 - 0.1036 * s ** 4)
    cf = lambda s: camber * 4 * s * (1 - s)
    up = [(s, cf(s) + tf(s)) for s in ss[::-1]]; lo = [(s, cf(s) - tf(s)) for s in ss[1:-1]]
    return [(s * chord, o * chord) for s, o in up + lo]

def wing(mb, stations, mat, thick=0.09, camber=-0.06, cap=True):
    """wing element lofted across X: stations [(x, y_le, z_le, chord, angle)]; angle = TE rise (rad) going aft (-Y)"""
    bm = mb.bm; mi = mb._mi(mat); rings = []
    for (x, yl, zl, c, a) in stations:
        d = V((0, -math.cos(a), math.sin(a))); nrm = V((0, math.sin(a), math.cos(a)))
        rings.append([bm.verts.new(mb.T(V((x, yl, zl)) + d * s + nrm * o)) for s, o in airfoil(c, thick, camber)])
    n = len(rings[0])
    for i in range(len(rings) - 1):
        a, b = rings[i], rings[i + 1]; flip = stations[i + 1][0] < stations[i][0]
        for k in range(n):
            q = [a[k], b[k], b[(k + 1) % n], a[(k + 1) % n]]
            if flip: q = q[::-1]
            f = bm.faces.new(q); f.material_index = mi; f.smooth = True
            for l in f.loops: p = l.vert.co; l[mb.uv].uv = (p.x, p.y)
    if cap:
        for r, first in ((rings[0], True), (rings[-1], False)):
            rr = r if (first != (stations[-1][0] < stations[0][0])) else r[::-1]
            f = bm.faces.new(rr); f.material_index = mi

def plate(mb, outline, x, t, mat, axis="X"):
    """flat plate: convex-ish outline [(a, b)] in the YZ plane (axis X) or XY plane (axis Z), thickness t centred on x"""
    bm = mb.bm; mi = mb._mi(mat)
    def P(a, b, o):
        return V((x + o, a, b)) if axis == "X" else V((a, b, x + o))
    A = [bm.verts.new(mb.T(P(a, b, -t / 2))) for a, b in outline]; B = [bm.verts.new(mb.T(P(a, b, t / 2))) for a, b in outline]
    n = len(outline)
    for ring, rev in ((A, True), (B, False)):
        f = bm.faces.new(ring[::-1] if rev else ring); f.material_index = mi
        for l in f.loops: p = l.vert.co; l[mb.uv].uv = (p.y, p.z) if axis == "X" else (p.x, p.y)
    for k in range(n):
        f = bm.faces.new([A[k], A[(k + 1) % n], B[(k + 1) % n], B[k]]); f.material_index = mi
    return A, B

def revolve(mb, prof, mat, n=48, smooth=True, closed=False):
    """surface of revolution about the local X axis: prof = [(x, r)]"""
    bm = mb.bm; mi = mb._mi(mat); rings = []
    for (x, r) in prof:
        rings.append([bm.verts.new(mb.T((x, r * math.cos(2 * math.pi * k / n), r * math.sin(2 * math.pi * k / n)))) for k in range(n)])
    for i in range(len(rings) - 1):
        a, b = rings[i], rings[i + 1]
        for k in range(n):
            f = bm.faces.new([a[k], a[(k + 1) % n], b[(k + 1) % n], b[k]]); f.material_index = mi; f.smooth = smooth
            for l in f.loops: p = l.vert.co; l[mb.uv].uv = (math.atan2(p.z, p.y), p.x)
    return rings

# ================================================================= materials
def _new(name):
    m, nt, out = bk._nodes(name); return m, nt, out

def _math(nt, op, *xs, clamp=False):
    n = nt.nodes.new("ShaderNodeMath"); n.operation = op; n.use_clamp = clamp
    for i, x in enumerate(xs):
        if x is None: continue
        if isinstance(x, (int, float)): n.inputs[i].default_value = x
        else: nt.links.new(x, n.inputs[i])
    return n.outputs[0]

def _mix(nt, f, a, b):
    n = nt.nodes.new("ShaderNodeMix"); n.data_type = "RGBA"
    for sock, x in ((n.inputs["Factor"], f), (n.inputs[6], a), (n.inputs[7], b)):
        if isinstance(x, (int, float)): sock.default_value = x
        elif isinstance(x, tuple): sock.default_value = x
        elif isinstance(x, str): sock.default_value = hexc(x)
        else: nt.links.new(x, sock)
    return n.outputs[2]

def _band(nt, v, a, b, soft=0.004):
    """1 inside [a, b] with soft edges"""
    lo = nt.nodes.new("ShaderNodeMapRange"); lo.inputs["From Min"].default_value = a - soft; lo.inputs["From Max"].default_value = a + soft; nt.links.new(v, lo.inputs["Value"])
    hi = nt.nodes.new("ShaderNodeMapRange"); hi.inputs["From Min"].default_value = b + soft; hi.inputs["From Max"].default_value = b - soft; nt.links.new(v, hi.inputs["Value"])
    return _math(nt, "MULTIPLY", lo.outputs[0], hi.outputs[0])

def paint_mat(name, base, acc1, acc2, numpng):
    """livery in object space: base colour, dark lower body, accent swoosh on the sidepods / cover, accent nose tip and spine,
    race number on the nose top (readable from behind) and on both sides of the shark fin / engine cover"""
    m, nt, out = _new(name)
    tc = nt.nodes.new("ShaderNodeTexCoord"); sp = nt.nodes.new("ShaderNodeSeparateXYZ"); nt.links.new(tc.outputs["Object"], sp.inputs[0])
    x, y, z = sp.outputs[0], sp.outputs[1], sp.outputs[2]
    geo = nt.nodes.new("ShaderNodeNewGeometry"); vn = nt.nodes.new("ShaderNodeVectorTransform"); vn.vector_type = "NORMAL"; vn.convert_from = "WORLD"; vn.convert_to = "OBJECT"
    nt.links.new(geo.outputs["Normal"], vn.inputs[0]); sn = nt.nodes.new("ShaderNodeSeparateXYZ"); nt.links.new(vn.outputs[0], sn.inputs[0])
    ax = _math(nt, "ABSOLUTE", x)
    c = _mix(nt, 0.0, base, base)
    # accent 1: a swoosh rising towards the back along the sidepods and cover (z = 0.42 + 0.10 * (0.6 - y))
    side = _band(nt, _math(nt, "ABSOLUTE", sn.outputs[0]), 0.3, 2.0, 0.08)
    zs = _math(nt, "SUBTRACT", z, _math(nt, "MULTIPLY_ADD", y, -0.10, 0.42))
    c = _mix(nt, _math(nt, "MULTIPLY", side, _math(nt, "MULTIPLY", _band(nt, zs, -0.04, 0.04, 0.006), _band(nt, y, -2.3, 0.8, 0.01))), c, acc1)
    zs2 = _math(nt, "SUBTRACT", z, _math(nt, "MULTIPLY_ADD", y, -0.10, 0.335))
    c = _mix(nt, _math(nt, "MULTIPLY", side, _math(nt, "MULTIPLY", _band(nt, zs2, -0.015, 0.015, 0.005), _band(nt, y, -2.1, 0.75, 0.01))), c, acc2)
    # nose tip + spine accent
    c = _mix(nt, _band(nt, y, 2.32, 3.2, 0.006), c, acc1)
    spine = _math(nt, "MULTIPLY", _band(nt, ax, -1, 0.06, 0.006), _math(nt, "MULTIPLY", _band(nt, y, -2.4, -0.66, 0.01), _band(nt, sn.outputs[2], 0.6, 2.0, 0.05)))
    c = _mix(nt, spine, c, acc2)
    # dark lower body (sidepod undercut, floor edges)
    c = _mix(nt, _band(nt, z, -1.0, 0.2, 0.01), c, "#0c0c10")
    # numbers: nose top (projected from above, top of the digit towards the nose)
    def decal(u, v, mask):
        cb = nt.nodes.new("ShaderNodeCombineXYZ"); nt.links.new(u, cb.inputs[0]); nt.links.new(v, cb.inputs[1])
        tx = nt.nodes.new("ShaderNodeTexImage"); tx.image = bpy.data.images.load(numpng, check_existing=True); tx.extension = "CLIP"; tx.interpolation = "Cubic"
        nt.links.new(cb.outputs[0], tx.inputs["Vector"]); return tx.outputs["Color"], _math(nt, "MULTIPLY", tx.outputs["Alpha"], mask)
    u = _math(nt, "MULTIPLY_ADD", x, 1 / 0.30, 0.5); v = _math(nt, "MULTIPLY_ADD", _math(nt, "SUBTRACT", y, 1.40), 1 / 0.30, 0.5)
    col, a = decal(u, v, _math(nt, "GREATER_THAN", sn.outputs[2], 0.55)); c = _mix(nt, a, c, col)
    # sides of the engine cover (mirrored per side so it reads correctly from both sides)
    sg = _math(nt, "SIGN", x)
    u = _math(nt, "MULTIPLY_ADD", _math(nt, "MULTIPLY", _math(nt, "SUBTRACT", y, -1.55), sg), 1 / 0.26, 0.5)
    v = _math(nt, "MULTIPLY_ADD", _math(nt, "SUBTRACT", z, 0.775), 1 / 0.26, 0.5)
    col, a = decal(u, v, _math(nt, "LESS_THAN", ax, 0.02)); c = _mix(nt, a, c, col)                    # on the shark fin
    b = nt.nodes.new("ShaderNodeBsdfPrincipled"); nt.links.new(c, b.inputs["Base Color"])
    b.inputs["Roughness"].default_value = 0.28; b.inputs["Coat Weight"].default_value = 0.7; b.inputs["Coat Roughness"].default_value = 0.04
    n2 = nt.nodes.new("ShaderNodeTexNoise"); n2.inputs["Scale"].default_value = 260.0; nt.links.new(tc.outputs["Object"], n2.inputs["Vector"])
    bp = nt.nodes.new("ShaderNodeBump"); bp.inputs["Strength"].default_value = 0.03; bp.inputs["Distance"].default_value = 0.001
    nt.links.new(n2.outputs["Fac"], bp.inputs["Height"]); nt.links.new(bp.outputs["Normal"], b.inputs["Normal"])
    nt.links.new(b.outputs[0], out.inputs["Surface"]); return m

def carbon_mat(name, tint="#1a1b1f"):
    """twill carbon weave (object space, 6 mm), clear coat"""
    m, nt, out = _new(name)
    tc = nt.nodes.new("ShaderNodeTexCoord"); mp = nt.nodes.new("ShaderNodeMapping"); mp.inputs["Scale"].default_value = (160, 160, 160)
    nt.links.new(tc.outputs["Object"], mp.inputs["Vector"])
    ck = nt.nodes.new("ShaderNodeTexChecker"); ck.inputs["Scale"].default_value = 1.0; ck.inputs["Color1"].default_value = hexc(tint); ck.inputs["Color2"].default_value = tuple(v * 0.55 for v in hexc(tint)[:3]) + (1,)
    nt.links.new(mp.outputs[0], ck.inputs["Vector"])
    b = nt.nodes.new("ShaderNodeBsdfPrincipled"); nt.links.new(ck.outputs["Color"], b.inputs["Base Color"])
    b.inputs["Roughness"].default_value = 0.32; b.inputs["Coat Weight"].default_value = 0.5; b.inputs["Coat Roughness"].default_value = 0.06
    b.inputs["Anisotropic"].default_value = 0.3
    nt.links.new(b.outputs[0], out.inputs["Surface"]); return m

def tyre_mat(name, stripe):
    """slick rubber; a coloured compound stripe (two arcs) on both sidewalls; local X = axle"""
    m, nt, out = _new(name)
    tc = nt.nodes.new("ShaderNodeTexCoord"); sp = nt.nodes.new("ShaderNodeSeparateXYZ"); nt.links.new(tc.outputs["Object"], sp.inputs[0])
    r = _math(nt, "SQRT", _math(nt, "ADD", _math(nt, "MULTIPLY", sp.outputs[1], sp.outputs[1]), _math(nt, "MULTIPLY", sp.outputs[2], sp.outputs[2])))
    ang = nt.nodes.new("ShaderNodeMath"); ang.operation = "ARCTAN2"; nt.links.new(sp.outputs[2], ang.inputs[0]); nt.links.new(sp.outputs[1], ang.inputs[1])
    arcs = _math(nt, "GREATER_THAN", _math(nt, "ABSOLUTE", _math(nt, "SINE", ang.outputs[0])), 0.22)
    st = _math(nt, "MULTIPLY", _band(nt, r, 0.288, 0.305, 0.002), arcs)
    st2 = _band(nt, r, 0.318, 0.322, 0.0015)
    nz = nt.nodes.new("ShaderNodeTexNoise"); nz.inputs["Scale"].default_value = 90.0; nt.links.new(tc.outputs["Object"], nz.inputs["Vector"])
    rub = _mix(nt, nz.outputs["Fac"], "#131315", "#1d1d20")
    c = _mix(nt, st, rub, stripe); c = _mix(nt, _math(nt, "MULTIPLY", st2, 0.8), c, stripe)
    b = nt.nodes.new("ShaderNodeBsdfPrincipled"); nt.links.new(c, b.inputs["Base Color"])
    rr = nt.nodes.new("ShaderNodeMapRange"); rr.inputs["From Min"].default_value = 0.345; rr.inputs["From Max"].default_value = 0.355; rr.inputs["To Min"].default_value = 0.55; rr.inputs["To Max"].default_value = 0.75
    nt.links.new(r, rr.inputs["Value"]); nt.links.new(rr.outputs[0], b.inputs["Roughness"])
    bp = nt.nodes.new("ShaderNodeBump"); bp.inputs["Strength"].default_value = 0.15; bp.inputs["Distance"].default_value = 0.002
    nt.links.new(nz.outputs["Fac"], bp.inputs["Height"]); nt.links.new(bp.outputs["Normal"], b.inputs["Normal"])
    nt.links.new(b.outputs[0], out.inputs["Surface"]); return m

def emis_principled(name, base, ecol, strength=0.0, rough=0.35):
    m, nt, out = _new(name)
    b = nt.nodes.new("ShaderNodeBsdfPrincipled"); b.inputs["Base Color"].default_value = hexc(base); b.inputs["Roughness"].default_value = rough
    b.inputs["Emission Color"].default_value = ecol; b.inputs["Emission Strength"].default_value = strength
    nt.links.new(b.outputs[0], out.inputs["Surface"]); return m

def car_mats(p, base, acc1, acc2, numpng, stripe):
    P = bk.pbr
    return {
        "paint": paint_mat(f"{p}_paint", base, acc1, acc2, numpng),
        "acc1": P(f"{p}_acc1", acc1, rough=0.25, noise=0.03, bump=0.0, coat=0.6),
        "acc2": P(f"{p}_acc2", acc2, rough=0.25, noise=0.03, bump=0.0, coat=0.6),
        "base": P(f"{p}_base", base, rough=0.25, noise=0.03, bump=0.0, coat=0.6),
        "carbon": carbon_mat(f"{p}_carbon"),
        "tyre": tyre_mat(f"{p}_tyre", stripe),
        "rim": P(f"{p}_rim", "#1c1d21", rough=0.3, metal=0.9, noise=0.05, bump=0.0),
        "rimlip": P(f"{p}_rimlip", acc1, rough=0.25, metal=0.3, noise=0.03, bump=0.0, coat=0.5),
        "steel": P(f"{p}_steel", "#b8bcc4", rough=0.25, metal=1.0, noise=0.05, bump=0.0),
        "black": P(f"{p}_black", "#0b0b0d", rough=0.5, noise=0.05, bump=0.0),
        "hole": bk.emit(f"{p}_hole", "#000000", 0.0),
        "mirror": P(f"{p}_mirror", "#e8eef4", rough=0.02, metal=1.0, noise=0.0, bump=0.0),
        "seat": P(f"{p}_seat", "#15151a", rough=0.75, noise=0.15, nscale=40, bump=0.15, bscale=200),
        "pad": P(f"{p}_pad", acc2, rough=0.8, noise=0.1, nscale=30, bump=0.1, bscale=150),
        "plank": P(f"{p}_plank", "#9a7a4a", rough=0.7, noise=0.2, bump=0.0),
        "caliper": P(f"{p}_caliper", acc1, rough=0.3, noise=0.03, bump=0.0, coat=0.4),
        "rain": emis_principled(f"{p}_rain", "#3a0606", (1.0, 0.02, 0.01, 1.0), 0.0, 0.2),
        "disc": emis_principled(f"{p}_disc", "#2a2826", (1.0, 0.28, 0.03, 1.0), 0.0, 0.55),
        "glass": P(f"{p}_glass", "#0a0c10", rough=0.05, noise=0.0, bump=0.0, spec=0.8),
    }

# ================================================================= body
def body(mb, M):
    pt, cb = M["paint"], M["carbon"]
    # monocoque + nose (closed loft), the cockpit walls are added separately
    loft(mb, [(2.66, 0, 0.035, 0.030, 0.185, 0.245, 2.2), (2.62, 0, 0.065, 0.055, 0.17, 0.27, 2.3), (2.40, 0, 0.10, 0.085, 0.16, 0.33, 2.4),
              (2.05, 0, 0.14, 0.11, 0.16, 0.41, 2.6), (1.70, 0, 0.18, 0.14, 0.15, 0.49, 2.8), (1.30, 0, 0.23, 0.17, 0.13, 0.57, 3.0),
              (0.95, 0, 0.29, 0.20, 0.09, 0.625, 3.2), (0.62, 0, 0.36, 0.25, 0.06, 0.655, 3.4), (0.48, 0, 0.38, 0.27, 0.06, 0.66, 3.4)], pt, 32)
    # cockpit sides (y 0.50 .. -0.36), the opening between x = +-0.23; seat, headrest, steering wheel
    for sx in (-1, 1):
        loft(mb, [(0.52, sx * 0.31, 0.08, 0.075, 0.06, 0.655, 3.0), (0.2, sx * 0.315, 0.085, 0.08, 0.06, 0.64, 3.0), (-0.2, sx * 0.315, 0.085, 0.08, 0.06, 0.63, 3.0),
                  (-0.38, sx * 0.31, 0.09, 0.085, 0.06, 0.66, 3.0)], pt, 16)
        mb.tube([V((sx * 0.235, 0.50, 0.655)), V((sx * 0.25, 0.2, 0.645)), V((sx * 0.25, -0.15, 0.64)), V((sx * 0.20, -0.33, 0.665))], 0.022, M["black"], 8)
        mb.rbox((sx * 0.20, -0.08, 0.66), (0.08, 0.38, 0.12), M["pad"], 0.03)                     # headrest side pads
    mb.box(-0.24, -0.36, 0.06, 0.24, 0.50, 0.12, M["seat"])                                          # cockpit floor
    mb.rbox((0, -0.27, 0.42), (0.44, 0.12, 0.50), M["seat"], 0.04)                                   # seat back
    mb.rbox((0, -0.22, 0.66), (0.26, 0.10, 0.13), M["pad"], 0.03)                                   # headrest
    mb.tube([V((-0.23, -0.34, 0.66)), V((0, -0.37, 0.685)), V((0.23, -0.34, 0.66))], 0.022, M["black"], 8)
    mb.rbox((0, 0.40, 0.56), (0.26, 0.04, 0.12), cb, 0.02); mb.box(-0.05, 0.38, 0.57, 0.05, 0.381, 0.62, M["glass"])   # steering wheel + display
    for sx in (-1, 1): mb.cyl((sx * 0.11, 0.40, 0.56), (sx * 0.13, 0.36, 0.56), 0.018, M["acc1"], 6)
    mb.cyl((0, 0.47, 0.52), (0, 0.42, 0.56), 0.02, cb, 6)
    # engine cover + airbox (y -0.30 .. -2.40): narrow top, coke-bottle waist
    loft(mb, [(-0.30, 0, 0.40, 0.16, 0.06, 0.88, 3.0), (-0.42, 0, 0.40, 0.14, 0.06, 0.95, 3.0), (-0.62, 0, 0.39, 0.12, 0.06, 0.94, 3.0),
              (-0.95, 0, 0.36, 0.09, 0.06, 0.86, 3.0), (-1.30, 0, 0.30, 0.08, 0.07, 0.73, 2.8), (-1.65, 0, 0.24, 0.07, 0.08, 0.60, 2.6),
              (-2.00, 0, 0.18, 0.07, 0.10, 0.49, 2.5), (-2.30, 0, 0.12, 0.06, 0.13, 0.41, 2.4), (-2.42, 0, 0.07, 0.04, 0.16, 0.37, 2.2)], pt, 32)
    # airbox inlet + roll-hoop intake divider
    loft(mb, [(-0.285, 0, 0.085, 0.07, 0.80, 0.925, 2.2), (-0.30, 0, 0.085, 0.07, 0.80, 0.925, 2.2)], M["hole"], 20)
    mb.box(-0.008, -0.29, 0.80, 0.008, -0.27, 0.93, cb)
    # T-cam on the airbox (accent), shark fin
    mb.rbox((0, -0.50, 0.975), (0.10, 0.14, 0.05), M["acc1"], 0.015)
    plate(mb, [(-0.62, 0.90), (-0.66, 0.955), (-1.10, 0.955), (-1.80, 0.92), (-2.28, 0.88), (-2.30, 0.50), (-1.60, 0.58), (-0.95, 0.80)], 0.0, 0.012, pt)
    # sidepods with inlets (open mouth = dark inlet face), downwash ramp to the rear
    for sx in (-1, 1):
        loft(mb, [(0.82, sx * 0.55, 0.23, 0.21, 0.31, 0.56, 6.0), (0.72, sx * 0.55, 0.26, 0.24, 0.27, 0.58, 6.0), (0.45, sx * 0.53, 0.29, 0.24, 0.17, 0.585, 5.0),
                  (0.05, sx * 0.50, 0.30, 0.21, 0.09, 0.565, 4.2), (-0.45, sx * 0.46, 0.28, 0.17, 0.07, 0.49, 3.6), (-0.95, sx * 0.42, 0.24, 0.12, 0.07, 0.39, 3.0),
                  (-1.35, sx * 0.36, 0.17, 0.08, 0.07, 0.29, 2.6), (-1.62, sx * 0.30, 0.09, 0.05, 0.08, 0.21, 2.2)], pt, 32)
        loft(mb, [(0.826, sx * 0.55, 0.20, 0.185, 0.335, 0.535, 6.0), (0.81, sx * 0.55, 0.20, 0.185, 0.335, 0.535, 6.0)], M["hole"], 24)
        # under-cut + sidepod "lip" in carbon
        mb.box(sx * 0.42, -1.0, 0.055, sx * 0.86, 0.80, 0.075, cb)
    # floor: plate y 1.30 .. -1.52 with edge fences, diffuser with strakes, plank
    fl = [(0.30, 1.32), (0.55, 1.20), (0.88, 0.80), (0.92, 0.40), (0.92, -0.90), (0.84, -1.20), (0.62, -1.50), (0.30, -1.55)]
    pts = [(-x, y) for x, y in fl[::-1]] + [(x, y) for x, y in fl]
    # floor outline is convex: one flat plate (axis Z: outline in XY)
    plate(mb, pts[::-1], 0.045, 0.03, cb, axis="Z")
    for sx in (-1, 1):
        plate(mb, [(1.30, 0.05), (1.30, 0.20), (0.9, 0.16), (0.7, 0.05)], sx * 0.50, 0.01, cb)                         # floor fences
        plate(mb, [(-1.25, 0.06), (-1.25, 0.12), (-0.40, 0.10), (-0.40, 0.06)], sx * 0.905, 0.008, cb)                  # edge wing
    mb.box(-0.15, -1.40, 0.028, 0.15, 1.20, 0.032, M["plank"])
    # diffuser: inclined roof + side walls + strakes, from y -1.50 to -2.30
    mb.face([(-0.62, -1.50, 0.06), (0.62, -1.50, 0.06), (0.55, -2.32, 0.34), (-0.55, -2.32, 0.34)], cb)
    mb.face([(-0.55, -2.32, 0.345), (0.55, -2.32, 0.345), (0.62, -1.50, 0.065), (-0.62, -1.50, 0.065)], cb)
    for x in (-0.6, -0.33, 0.0, 0.33, 0.6):
        plate(mb, [(-1.50, 0.03), (-1.50, 0.065), (-2.32, 0.345), (-2.32, 0.14)], x * (0.92 if abs(x) > 0.5 else 1.0), 0.008, cb)
    # gearbox / crash structure to the rain light, beam wing + swan-neck pylon
    loft(mb, [(-2.30, 0, 0.11, 0.09, 0.20, 0.40, 2.6), (-2.62, 0, 0.075, 0.065, 0.24, 0.40, 2.4), (-2.68, 0, 0.06, 0.05, 0.255, 0.39, 2.2)], cb, 20)
    wing(mb, [(-0.42, -2.40, 0.44, 0.15, math.radians(14)), (0.0, -2.40, 0.44, 0.15, math.radians(14)), (0.42, -2.40, 0.44, 0.15, math.radians(14))], cb)
    wing(mb, [(-0.42, -2.56, 0.48, 0.10, math.radians(28)), (0.42, -2.56, 0.48, 0.10, math.radians(28))], cb)
    plate(mb, [(-2.30, 0.40), (-2.48, 0.40), (-2.48, 0.73), (-2.36, 0.745)], 0.0, 0.03, cb)
    # front wing: full-span main plane (raised neutral centre), three flaps per side sweeping up into the nose, endplates
    def fspan(z_in, z_out, x_in=0.18, n=9):
        return [(x_in + (0.975 - x_in) * i / (n - 1), z_out + (z_in - z_out) * (1 - i / (n - 1)) ** 2.2) for i in range(n)]
    st = []
    for x, dz in [(-0.975, 0), (-0.75, 0), (-0.45, 0.004), (-0.25, 0.02), (0.0, 0.03), (0.25, 0.02), (0.45, 0.004), (0.75, 0), (0.975, 0)]:
        st.append((x, 2.90 - 0.03 * (abs(x) / 0.975) ** 2, 0.085 + dz, 0.34, math.radians(4)))
    wing(mb, st, cb, 0.07, -0.05)
    for sx in (-1, 1):
        for k, (yl, ch, z0, ang, zin) in enumerate([(2.62, 0.20, 0.135, 14, 0.20), (2.47, 0.16, 0.185, 24, 0.24), (2.36, 0.13, 0.235, 34, 0.27)]):
            mat = M["acc1"] if k == 2 else (pt if k == 1 else cb)
            stt = [(sx * x, yl + 0.04 * (1 - abs(x) / 0.975), z, ch, math.radians(ang)) for x, z in fspan(zin, z0)]
            if sx < 0: stt = stt[::-1]
            wing(mb, stt, mat, 0.08, -0.06)
        plate(mb, [(2.93, 0.06), (2.93, 0.20), (2.75, 0.30), (2.30, 0.33), (2.22, 0.30), (2.22, 0.07)], sx * 0.982, 0.012, pt)
        plate(mb, [(2.90, 0.04), (2.90, 0.07), (2.20, 0.07), (2.20, 0.04)], sx * 0.95, 0.06, cb)                       # foot plate
        mb.cyl((sx * 0.09, 2.55, 0.18), (sx * 0.06, 2.62, 0.105), 0.012, cb, 6)                                       # nose pillars
    # rear wing: swept endplates (paint), main plane (carbon), DRS pod; the flap is a separate object on the <p>_drs pivot
    for sx in (-1, 1):
        plate(mb, [(-2.16, 0.30), (-2.16, 0.74), (-2.22, 0.86), (-2.34, 0.93), (-2.52, 0.965), (-2.70, 0.965), (-2.76, 0.90), (-2.76, 0.40), (-2.60, 0.30)], sx * 0.505, 0.014, pt)
        mb.box(sx * 0.49, -2.76, 0.88, sx * 0.52, -2.70, 0.95, M["acc1"])
    wing(mb, [(-0.50, -2.19, 0.715, 0.30, math.radians(11)), (0.0, -2.19, 0.705, 0.30, math.radians(11)), (0.50, -2.19, 0.715, 0.30, math.radians(11))], cb, 0.10, -0.08)
    mb.rbox((0, -2.30, 0.79), (0.05, 0.16, 0.09), cb, 0.02)
    # mirrors (on stalks from the sidepods), nose camera pods, halo is a separate object
    for sx in (-1, 1):
        mb.sphere((sx * 0.57, 0.50, 0.725), 0.11, pt, 16, 8, sc=(1.0, 0.32, 0.42))
        mb.box(sx * 0.475, 0.462, 0.69, sx * 0.665, 0.464, 0.76, M["mirror"])
        mb.cyl((sx * 0.53, 0.49, 0.68), (sx * 0.50, 0.46, 0.585), 0.010, cb, 6); mb.cyl((sx * 0.61, 0.49, 0.68), (sx * 0.64, 0.42, 0.575), 0.010, cb, 6)
        mb.sphere((sx * 0.12, 1.55, 0.46), 0.03, M["acc2"], 10, 6, sc=(0.8, 2.2, 0.8))                             # nose camera pods
        mb.cyl((sx * 0.37, 0.15, 0.62), (sx * 0.37, 0.15, 0.70), 0.006, M["black"], 4)                            # antenna

def halo(mb, M, col):
    ring = [V((-0.28, -0.30, 0.66)), V((-0.29, -0.18, 0.80)), V((-0.27, 0.02, 0.855)), V((-0.21, 0.30, 0.86)), V((-0.11, 0.50, 0.85)), V((0.0, 0.555, 0.845)),
            V((0.11, 0.50, 0.85)), V((0.21, 0.30, 0.86)), V((0.27, 0.02, 0.855)), V((0.29, -0.18, 0.80)), V((0.28, -0.30, 0.66))]
    sm = []
    for i in range(len(ring) - 1):
        for t in np.linspace(0, 1, 4, endpoint=False):
            a = ring[max(i - 1, 0)]; b = ring[i]; c = ring[i + 1]; d = ring[min(i + 2, len(ring) - 1)]
            sm.append(0.5 * ((2 * b) + (-a + c) * t + (2 * a - 5 * b + 4 * c - d) * t * t + (-a + 3 * b - 3 * c + d) * t ** 3))
    sm.append(ring[-1])
    mb.tube(sm, 0.024, col, 10)
    mb.tube([V((0, 0.555, 0.845)), V((0, 0.62, 0.78)), V((0, 0.66, 0.66))], 0.026, col, 10)
    for sx in (-1, 1): mb.sphere((sx * 0.28, -0.30, 0.66), 0.035, col, 10, 6)

def drs_flap(mb, M):
    """the upper rear-wing flap in the pivot frame: pivot on the trailing edge (0, 0, 0); chord forward and down"""
    c = math.hypot(0.19, 0.16); a = math.atan2(0.16, 0.19)      # closed: LE 0.19 forward, 0.16 below the TE
    st = [(x, 0.19, -0.16, c, a) for x in (-0.497, 0.0, 0.497)]
    wing(mb, st, M["carbon"], 0.06, -0.05)
    mb.box(-0.497, -0.02, -0.03, 0.497, 0.0, 0.0, M["acc1"])                                   # accent gurney strip on the TE

# ================================================================= wheels
def tyre_profile(w):
    h = w / 2; R = R_TYRE; rr = 0.232
    return [(-h + 0.012, rr), (-h - 0.004, rr + 0.03), (-h - 0.008, 0.30), (-h - 0.004, 0.33), (-h + 0.012, 0.35), (-h + 0.04, R - 0.002), (-h + 0.07, R),
            (h - 0.07, R), (h - 0.04, R - 0.002), (h - 0.012, 0.35), (h + 0.004, 0.33), (h + 0.008, 0.30), (h + 0.004, rr + 0.03), (h - 0.012, rr)]

def wheel(mb, M, w, side):
    """tyre, rim (10 spokes, coloured lip, centre nut) about the local X axis; side +1 = outer face towards +X"""
    revolve(mb, tyre_profile(w), M["tyre"], 64)
    h = w / 2 - 0.012; s = side
    revolve(mb, [(-h, 0.232), (-h, 0.222), (h, 0.222), (h, 0.232)], M["rim"], 48)                    # barrel
    revolve(mb, [(s * (h + 0.002), 0.2335), (s * (h + 0.002), 0.212), (s * (h - 0.01), 0.205)], M["rimlip"], 48)
    revolve(mb, [(s * (h - 0.06), 0.205), (s * (h - 0.05), 0.07), (s * (h - 0.02), 0.06), (s * (h - 0.015), 0.0)], M["rim"], 32)   # dish (seen behind the spokes)
    for k in range(10):
        a = 2 * math.pi * k / 10; c, sn = math.cos(a), math.sin(a)
        mb.cyl((s * (h - 0.02), 0.06 * c, 0.06 * sn), (s * (h - 0.012), 0.21 * c, 0.21 * sn), 0.013, M["rim"], 6)
    mb.cyl((s * (h - 0.02), 0, 0), (s * (h + 0.012), 0, 0), 0.055, M["rimlip"], 16)
    mb.cyl((s * (h + 0.012), 0, 0), (s * (h + 0.03), 0, 0), 0.032, M["steel"], 6)

# ================================================================= rig
def empty(name, parent, loc, C, size=0.3, disp="PLAIN_AXES"):
    ob = bpy.data.objects.new(name, None); ob.empty_display_type = disp; ob.empty_display_size = size
    C.objects.link(ob); ob.parent = parent; ob.location = loc; ob.rotation_mode = "XYZ"; return ob

def build_car(p, base, acc1, acc2, num, numfill, numline, stripe, loc, yaw=0.0):
    C = bk.collection(p)
    numpng = __import__("circuito_tex").number_png(num, numfill, numline)
    M = car_mats(p, base, acc1, acc2, numpng, stripe)
    root = empty(p, None, loc, C, 1.2, "ARROWS"); root.rotation_euler = (0, 0, yaw)
    mb = MB(p + "_body"); body(mb, M); mb.done(C, root)
    mb = MB(p + "_halo"); halo(mb, M, M["acc2"] if p == "carD" else M["black"]); mb.done(C, root)
    # suspension (static, attached to the root): wishbones, push / pull rods, track rods, uprights live on the pivots
    mb = MB(p + "_susp")
    for sx in (-1, 1):
        hx = sx * (XF - 0.12); cx = sx * 0.17
        for (a, b, c) in (((cx, YF + 0.22, 0.47), (cx, YF - 0.25, 0.45), (hx, YF, 0.50)), ((cx, YF + 0.25, 0.20), (cx, YF - 0.28, 0.19), (hx, YF, 0.21))):
            mb.cyl(a, c, 0.017, M["carbon"], 6); mb.cyl(b, c, 0.017, M["carbon"], 6)
        mb.cyl((hx, YF - 0.02, 0.22), (sx * 0.17, YF - 0.05, 0.50), 0.015, M["carbon"], 6)                        # pushrod
        mb.cyl((hx, YF - 0.10, 0.30), (cx, YF - 0.12, 0.32), 0.012, M["carbon"], 6)                               # track rod
        rx = sx * (XR - 0.16); gx = sx * 0.12
        for (a, b, c) in (((gx, YR + 0.25, 0.44), (sx * 0.20, YR - 0.20, 0.42), (rx, YR, 0.48)), ((gx, YR + 0.30, 0.18), (gx, YR - 0.22, 0.17), (rx, YR, 0.18))):
            mb.cyl(a, c, 0.017, M["carbon"], 6); mb.cyl(b, c, 0.017, M["carbon"], 6)
        mb.cyl((rx, YR + 0.02, 0.46), (gx, YR + 0.05, 0.20), 0.015, M["carbon"], 6)                               # pullrod
        mb.cyl((rx, YR - 0.10, 0.30), (gx, YR - 0.12, 0.29), 0.012, M["carbon"], 6)
        mb.cyl((sx * 0.12, YR + 0.10, 0.30), (sx * 0.30, YR + 0.25, 0.28), 0.03, M["carbon"], 8)                  # driveshaft fairing
    # gearbox bell between the rear wheels
    mb.rbox((0, YR, 0.30), (0.26, 0.70, 0.26), M["carbon"], 0.05)
    mb.done(C, root)
    # brake discs (one object: four discs) + calipers
    md = MB(p + "_discs"); mc = MB(p + "_calipers")
    for (wx, wy, w) in ((-XF, YF, TW_F), (XF, YF, TW_F), (-XR, YR, TW_R), (XR, YR, TW_R)):
        sx = 1 if wx > 0 else -1; dx = wx - sx * (w / 2 - 0.10)
        md.cyl((dx - 0.016, wy, R_TYRE), (dx + 0.016, wy, R_TYRE), 0.165, M["disc"], 32)
        mc.rbox((dx + 0.0, wy - 0.10, R_TYRE + 0.12), (0.07, 0.14, 0.07), M["caliper"], 0.015)
        mc.rbox((wx - sx * (w / 2 - 0.02), wy, R_TYRE), (0.06, 0.08, 0.30), M["carbon"], 0.02)                   # upright / brake duct
    md.done(C, root); mc.done(C, root)
    # wheels on pivots
    for nm, (wx, wy, w, steer) in (("FL", (-XF, YF, TW_F, "steerL")), ("FR", (XF, YF, TW_F, "steerR")), ("RL", (-XR, YR, TW_R, None)), ("RR", (XR, YR, TW_R, None))):
        par = root
        if steer: par = empty(f"{p}_{steer}", root, (wx, wy, R_TYRE), C, 0.25, "SINGLE_ARROW"); loc = (0, 0, 0)
        else: loc = (wx, wy, R_TYRE)
        piv = empty(f"{p}_w{nm}", par, loc, C, 0.4, "CIRCLE"); piv.rotation_euler = (0, 0, 0)
        mb = MB(f"{p}_wheel{nm}"); wheel(mb, M, w, 1 if wx > 0 else -1); mb.done(C, piv)
    # DRS flap on its pivot (trailing edge), rain light
    drs = empty(f"{p}_drs", root, (0, -2.65, 0.935), C, 0.3, "SINGLE_ARROW")
    mb = MB(f"{p}_flap"); drs_flap(mb, M); mb.done(C, drs)
    mb = MB(f"{p}_rainlight"); mb.rbox((0, -2.69, 0.325), (0.10, 0.03, 0.05), M["rain"], 0.008); mb.done(C, root)
    head = empty(f"{p}_head", root, HEAD, C, 0.15, "SPHERE")
    return root
