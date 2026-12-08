# A sunny F1 circuit section for the DRS reel (Z up, metres, asphalt at z = 0, +Y = north).
#   Track (centreline): straight A x = XA = -R from y = Y_S to 0 (cars drive north), the north U-turn (centre (0, 0), radius R,
#   clockwise through (0, R)), straight B x = XB = +R from y = 0 to Y_S (cars drive south), a south hairpin (centre (0, Y_S))
#   closes the loop (scenery).  Width W.  Lines on B: DRS detection Y_DRS_B, finish Y_FIN; on A: DRS detection Y_DRS_A;
#   DRS zone boards at Y_DRSZ_A (A) and Y_DRSZ_B (B).  Paddock / pit building between the straights (inner side of B),
#   grandstands outside B (Y_GB), outside the U-turn and outside A (Y_GA).
#   Cars (rigged, see circuito_car.py): carL (yellow, 8) and carD (purple, 5).
# Run: /home/user/bvenv/bin/python circuito.py  ->  sets/circuito.blend      Look tests: circuito_look.py / circuito_looks.sh
import bpy, bmesh, math, random, os, sys, time
import numpy as np
from mathutils import Vector, Matrix, Euler
from mathutils.bvhtree import BVHTree
sys.path.insert(0, "/home/user/laponia")
import bk
from bk import hexc
bk.TEX = "/home/user/laponia/tex/salto"; os.makedirs(bk.TEX, exist_ok=True)
import circuito_tex as CT
import circuito_parts as CP
from circuito_parts import MB, V
import circuito_car as CAR

T0 = time.time()
# ================================================================= track constants (world metres)
R = 30.0                     # U-turn centreline radius
XA, XB = -R, R               # straights' centrelines
W = 14.0; HW = W / 2         # track width
Y_S = -700.0                 # south end of both straights (south hairpin centre)
Y_DRS_B = -250.0             # DRS detection line on B
Y_FIN = -331.0               # finish line on B (chequered band 1.2 m deep, gantry)
Y_DRS_A = -120.0             # small DRS detection line on A
Y_DRSZ_A = -540.0            # DRS zone start board on A
Y_DRSZ_B = -20.0             # DRS zone start board on B
Y_GB = (-200.0, -460.0)      # grandstand outside B
Y_GA = (-300.0, -420.0)      # grandstand outside A
VERGE_IN = 3.5               # inner verge (kerb + grass) -> inner barrier at lat -(HW + VERGE_IN)
VERGE_OUT = 4.0              # outer verge on the straights -> outer barrier at lat HW + VERGE_OUT
RUNOFF = 25.0                # outer run-off depth (paint + gravel + tyre wall) at the turns
PIT = (-200.0, -470.0)       # pit lane extent (y) on the inner side of B
LAT_IN = -(HW + VERGE_IN); LAT_OUT = HW + VERGE_OUT
SUN = Vector((-0.55, 0.38, 0.74)).normalized()           # towards the sun: west-north-west, ~48 deg high
HAZE = (0.64, 0.76, 0.93, 1)

# ================================================================= the track path (closed loop, s = 0 at (XA, Y_S) heading north)
LA = -Y_S; LT = math.pi * R
SEG = [0.0, LA, LA + LT, 2 * LA + LT, 2 * LA + 2 * LT]
LTOT = SEG[-1]

def path(s):
    """centreline point, unit tangent, segment id (0 A, 1 north turn, 2 B, 3 south turn) at arc length s"""
    s = s % LTOT
    if s < SEG[1]: return V((XA, Y_S + s, 0)), V((0, 1, 0)), 0
    if s < SEG[2]:
        th = math.pi - (s - SEG[1]) / R; return V((R * math.cos(th), R * math.sin(th), 0)), V((math.sin(th), -math.cos(th), 0)), 1
    if s < SEG[3]: return V((XB, -(s - SEG[2]), 0)), V((0, -1, 0)), 2
    th = -(s - SEG[3]) / R; return V((R * math.cos(th), Y_S + R * math.sin(th), 0)), V((math.sin(th), -math.cos(th), 0)), 3

def left(t): return V((-t.y, t.x, 0))          # lat > 0 = left of the driving direction = outside of the loop

def turn_dist(s):
    """signed distance (m) along the track to the nearest turn: < 0 before entry, 0..LT inside, measured from its entry"""
    best = None
    for e in (SEG[1], SEG[3]):
        for k in (-1, 0, 1):
            d = s - (e + k * LTOT)
            if best is None or abs(d - LT / 2) < abs(best - LT / 2): best = d
    return best

def lat_out(s):
    """outer barrier offset: LAT_OUT on the straights, HW + RUNOFF + ... around the turns (tapering over 60 m)"""
    d = turn_dist(s); full = HW + RUNOFF + 0.5
    if 0 <= d <= LT: return full
    e = -d if d < 0 else d - LT
    t = min(1.0, e / 60.0); t = t * t * (3 - 2 * t)
    return full + (LAT_OUT - full) * t

def racing_line(s):
    d = turn_dist(s)
    if d < -150: return 0.6 * math.sin(s / 97.0)
    if d < 0: t = (d + 150) / 150; return 5.0 * t * t * (3 - 2 * t)
    if d <= LT: return 5.0 * math.cos(math.pi * d / LT) - 0.5 * math.sin(math.pi * d / LT) ** 2 * 0
    e = d - LT
    if e < 160: t = e / 160; return -5.0 * (1 - t * t * (3 - 2 * t)) + 0.0
    return 0.6 * math.sin(s / 97.0)

def kerb_spans():
    """(s0, s1, side) kerb ranges: side -1 inside, +1 outside"""
    out = []
    for e in (SEG[1], SEG[3]):
        out.append((e - 45, e + LT + 45, -1))        # inside: through the whole turn + straight ends
        out.append((e - 45, e + 12, 1))              # outside at the entry
        out.append((e + LT - 25, e + LT + 55, 1))    # outside at the exit
    return out

# ================================================================= shader helpers (as in /home/user/regata/bahia.py)
def nn(nt, t, **kw):
    n = nt.nodes.new(t)
    for k, v in kw.items():
        if k.startswith("i_"): n.inputs[k[2:].replace("_", " ")].default_value = v
        else: setattr(n, k, v)
    return n
def math_(nt, op, *xs, clamp=False):
    n = nt.nodes.new("ShaderNodeMath"); n.operation = op; n.use_clamp = clamp
    for i, x in enumerate(xs):
        if x is None: continue
        if isinstance(x, (int, float)): n.inputs[i].default_value = x
        else: nt.links.new(x, n.inputs[i])
    return n.outputs[0]
def mixc(nt, f, a, b, blend="MIX"):
    n = nt.nodes.new("ShaderNodeMix"); n.data_type = "RGBA"; n.blend_type = blend
    for sock, x in ((n.inputs["Factor"], f), (n.inputs[6], a), (n.inputs[7], b)):
        if isinstance(x, (int, float)): sock.default_value = x
        elif isinstance(x, tuple): sock.default_value = x
        elif isinstance(x, str): sock.default_value = hexc(x)
        else: nt.links.new(x, sock)
    return n.outputs[2]
def mrange(nt, x, a, b, c=0.0, d=1.0, smooth=False):
    n = nt.nodes.new("ShaderNodeMapRange"); n.inputs["From Min"].default_value = a; n.inputs["From Max"].default_value = b
    n.inputs["To Min"].default_value = c; n.inputs["To Max"].default_value = d
    if smooth: n.interpolation_type = "SMOOTHSTEP"
    nt.links.new(x, n.inputs["Value"]); return n.outputs["Result"]
def band(nt, v, a, b, soft=0.01):
    return math_(nt, "MULTIPLY", mrange(nt, v, a - soft, a + soft), mrange(nt, v, b + soft, b - soft))
def attr(nt, name, kind="Fac", inst=False):
    a = nt.nodes.new("ShaderNodeAttribute"); a.attribute_name = name
    if inst: a.attribute_type = "INSTANCER"
    return a.outputs[kind]
def haze(m, D=5000.0, mx=0.75, col=HAZE):
    """aerial perspective: mix the surface towards the haze colour with distance from the camera"""
    nt = m.node_tree; out = next(n for n in nt.nodes if n.type == "OUTPUT_MATERIAL"); src = out.inputs["Surface"].links[0].from_socket
    cd = nt.nodes.new("ShaderNodeCameraData")
    f = math_(nt, "MULTIPLY", cd.outputs["View Distance"], -1.0 / D); f = math_(nt, "EXPONENT", f); f = math_(nt, "SUBTRACT", 1.0, f); f = math_(nt, "MINIMUM", f, mx)
    em = nt.nodes.new("ShaderNodeEmission"); em.inputs["Color"].default_value = col; em.inputs["Strength"].default_value = 1.0
    ms = nt.nodes.new("ShaderNodeMixShader"); nt.links.new(f, ms.inputs[0]); nt.links.new(src, ms.inputs[1]); nt.links.new(em.outputs[0], ms.inputs[2])
    nt.links.new(ms.outputs[0], out.inputs["Surface"])
    try: m.cycles.emission_sampling = "NONE"
    except Exception: pass
    return m
def principled(nt, col=None, rough=0.5, **kw):
    b = nt.nodes.new("ShaderNodeBsdfPrincipled"); b.inputs["Roughness"].default_value = rough
    if col is not None:
        if isinstance(col, str): b.inputs["Base Color"].default_value = hexc(col)
        elif isinstance(col, tuple): b.inputs["Base Color"].default_value = col
        else: nt.links.new(col, b.inputs["Base Color"])
    for k, v in kw.items(): b.inputs[k.replace("_", " ")].default_value = v
    return b
def newmat(name): return bk._nodes(name)
def img(nt, path, vec=None, nonc=False, interp="Linear", ext="REPEAT"):
    tx = nn(nt, "ShaderNodeTexImage"); tx.image = bpy.data.images.load(path, check_existing=True); tx.interpolation = interp; tx.extension = ext
    if nonc: tx.image.colorspace_settings.name = "Non-Color"
    if vec is not None: nt.links.new(vec, tx.inputs["Vector"])
    return tx
def vmul(nt, v, s):
    n = nt.nodes.new("ShaderNodeVectorMath"); n.operation = "MULTIPLY"; n.inputs[1].default_value = s; nt.links.new(v, n.inputs[0]); return n.outputs[0]
def bump(nt, b, h, strength, dist):
    bp = nn(nt, "ShaderNodeBump", i_Strength=strength, i_Distance=dist); nt.links.new(h, bp.inputs["Height"])
    if b is not None: nt.links.new(bp.outputs["Normal"], b.inputs["Normal"])
    return bp
P = bk.pbr
def Ph(name, base, D=3500.0, **kw): return haze(P(name, base, **kw), D)

# ================================================================= materials
def asphalt_mat(name, markings=True, tone=1.0):
    """fine aggregate (image, two scales against tiling), large-scale patches + repairs, rubbered racing line, painted lines"""
    m, nt, out = newmat(name)
    geo = nn(nt, "ShaderNodeNewGeometry"); pos = geo.outputs["Position"]
    sp = nn(nt, "ShaderNodeSeparateXYZ"); nt.links.new(pos, sp.inputs[0]); X, Y = sp.outputs[0], sp.outputs[1]
    a1 = img(nt, CT.asphalt_png(), vmul(nt, pos, (1 / 2.5, 1 / 2.5, 0)), True).outputs["Color"]
    rot = nn(nt, "ShaderNodeVectorRotate"); rot.rotation_type = "Z_AXIS"; rot.inputs["Angle"].default_value = 0.61; nt.links.new(pos, rot.inputs["Vector"])
    a2 = img(nt, CT.asphalt_png(), vmul(nt, rot.outputs[0], (1 / 3.7, 1 / 3.7, 0)), True).outputs["Color"]
    g = math_(nt, "ADD", math_(nt, "MULTIPLY", a1, 0.6), math_(nt, "MULTIPLY", a2, 0.4))
    cd = nn(nt, "ShaderNodeCameraData"); far = mrange(nt, cd.outputs["View Distance"], 20, 160)
    g = mixc(nt, far, g, (0.36, 0.36, 0.36, 1))                                             # no aliasing far away
    def noise(scale, det=3, vec=pos):
        n = nn(nt, "ShaderNodeTexNoise", i_Scale=scale, i_Detail=det); nt.links.new(vec, n.inputs["Vector"]); return n.outputs["Fac"]
    n_big = noise(0.02, 4); n_mid = noise(0.15, 3)
    lum = math_(nt, "MULTIPLY", g, mrange(nt, n_big, 0.3, 0.7, 0.82 * tone, 1.12 * tone))
    lum = math_(nt, "MULTIPLY", lum, mrange(nt, n_mid, 0.35, 0.65, 0.93, 1.05))
    c = mixc(nt, mrange(nt, lum, 0.22, 0.52), (0.026, 0.027, 0.030, 1), (0.20, 0.19, 0.18, 1))
    # repairs: darker rectangular patches (voronoi cells, few)
    vo = nn(nt, "ShaderNodeTexVoronoi", i_Scale=0.06); vo.feature = "F1"; vo.distance = "CHEBYCHEV"; nt.links.new(pos, vo.inputs["Vector"])
    sv = nn(nt, "ShaderNodeSeparateColor"); nt.links.new(vo.outputs["Color"], sv.inputs[0])
    patch = math_(nt, "MULTIPLY", math_(nt, "GREATER_THAN", sv.outputs[0], 0.88), mrange(nt, vo.outputs["Distance"], 0.42, 0.38))
    c = mixc(nt, math_(nt, "MULTIPLY", patch, 0.6), c, (0.022, 0.022, 0.025, 1))
    rough = math_(nt, "ADD", 0.62, math_(nt, "MULTIPLY", g, 0.25))
    if markings:
        lat = attr(nt, "lat"); rl = attr(nt, "rl")
        dl = math_(nt, "SUBTRACT", lat, rl)
        rub = math_(nt, "ADD", math_(nt, "EXPONENT", math_(nt, "MULTIPLY", math_(nt, "POWER", math_(nt, "SUBTRACT", dl, 0.8), 2.0), -1.2)),
                    math_(nt, "EXPONENT", math_(nt, "MULTIPLY", math_(nt, "POWER", math_(nt, "ADD", dl, 0.8), 2.0), -1.2)))
        rub = math_(nt, "MULTIPLY", math_(nt, "ADD", rub, math_(nt, "MULTIPLY", math_(nt, "EXPONENT", math_(nt, "MULTIPLY", math_(nt, "POWER", dl, 2.0), -0.08)), 0.35)), mrange(nt, noise(0.8, 3), 0.3, 0.7, 0.55, 1.0))
        c = mixc(nt, math_(nt, "MINIMUM", math_(nt, "MULTIPLY", rub, 0.55), 0.8), c, (0.012, 0.012, 0.013, 1))
        rough = math_(nt, "SUBTRACT", rough, math_(nt, "MULTIPLY", rub, 0.12))
        # painted markings: edge lines, DRS detection lines, chequered finish, grid slots
        al = math_(nt, "ABSOLUTE", lat)
        paint = band(nt, al, HW - 0.22, HW + 0.1, 0.008)
        onB = math_(nt, "GREATER_THAN", X, 0.0); onA = math_(nt, "LESS_THAN", X, 0.0)
        inS = math_(nt, "LESS_THAN", Y, -2.0)                                                    # on the straights only (y < 0)
        drsB = math_(nt, "MULTIPLY", math_(nt, "MULTIPLY", onB, inS), band(nt, Y, Y_DRS_B - 0.15, Y_DRS_B + 0.15, 0.006))
        drsA = math_(nt, "MULTIPLY", math_(nt, "MULTIPLY", onA, inS), band(nt, Y, Y_DRS_A - 0.12, Y_DRS_A + 0.12, 0.006))
        paint = math_(nt, "MAXIMUM", paint, math_(nt, "MAXIMUM", drsB, drsA))
        # grid slots on B behind (north of) the finish line: white brackets, staggered left / right every 8 m
        gy = math_(nt, "SUBTRACT", Y, Y_FIN + 8.0)
        k = math_(nt, "FLOOR", math_(nt, "DIVIDE", gy, 8.0)); fy = math_(nt, "SUBTRACT", gy, math_(nt, "MULTIPLY", k, 8.0))
        sidek = math_(nt, "SUBTRACT", math_(nt, "MULTIPLY", math_(nt, "MODULO", k, 2.0), 2.0), 1.0)          # +-1
        cx = math_(nt, "MULTIPLY", sidek, 3.3); dxs = math_(nt, "ABSOLUTE", math_(nt, "SUBTRACT", lat, cx))
        bar = math_(nt, "MULTIPLY", band(nt, fy, 0.0, 0.18, 0.006), band(nt, dxs, -1, 1.35, 0.006))
        legs = math_(nt, "MULTIPLY", band(nt, fy, 0.0, 1.1, 0.006), band(nt, dxs, 1.2, 1.35, 0.006))
        grid = math_(nt, "MULTIPLY", math_(nt, "MAXIMUM", bar, legs), math_(nt, "MULTIPLY", onB, math_(nt, "MULTIPLY", band(nt, gy, 0.0, 80.0, 0.01), inS)))
        paint = math_(nt, "MAXIMUM", paint, grid)
        wear = mrange(nt, noise(3.0, 4), 0.25, 0.6, 0.45, 1.0)
        c = mixc(nt, math_(nt, "MULTIPLY", paint, wear), c, (0.86, 0.86, 0.84, 1))
        # chequered finish band
        fin = math_(nt, "MULTIPLY", math_(nt, "MULTIPLY", onB, inS), band(nt, Y, Y_FIN - 0.6, Y_FIN + 0.6, 0.005))
        cq = math_(nt, "MODULO", math_(nt, "ADD", math_(nt, "FLOOR", math_(nt, "DIVIDE", math_(nt, "ADD", lat, 7.0), 0.6)), math_(nt, "FLOOR", math_(nt, "DIVIDE", math_(nt, "SUBTRACT", Y, Y_FIN - 0.6), 0.6))), 2.0)
        fin = math_(nt, "MULTIPLY", fin, band(nt, al, -1, HW - 0.22, 0.005))
        c = mixc(nt, fin, c, mixc(nt, cq, (0.02, 0.02, 0.022, 1), (0.88, 0.88, 0.86, 1)))
        paint = math_(nt, "MAXIMUM", paint, fin)
        rough = math_(nt, "ADD", math_(nt, "MULTIPLY", rough, math_(nt, "SUBTRACT", 1.0, paint)), math_(nt, "MULTIPLY", paint, 0.45))
    b = principled(nt, c, 0.6, Specular_IOR_Level=0.45)
    nt.links.new(rough, b.inputs["Roughness"])
    near = mrange(nt, cd.outputs["View Distance"], 4, 40, 1.0, 0.0)
    bp = nn(nt, "ShaderNodeBump", i_Distance=0.008); nt.links.new(near, bp.inputs["Strength"]); nt.links.new(g, bp.inputs["Height"]); nt.links.new(bp.outputs["Normal"], b.inputs["Normal"])
    nt.links.new(b.outputs[0], out.inputs["Surface"])
    return haze(m, 6000.0, 0.6)

def runoff_mat(name):
    """painted run-off asphalt: red / blue stripes 2 m wide across the track direction (attribute s), aggregate shows through"""
    m, nt, out = newmat(name); geo = nn(nt, "ShaderNodeNewGeometry"); pos = geo.outputs["Position"]
    a1 = img(nt, CT.asphalt_png(), vmul(nt, pos, (1 / 2.5, 1 / 2.5, 0)), True).outputs["Color"]
    s = attr(nt, "s"); st = math_(nt, "MODULO", math_(nt, "FLOOR", math_(nt, "DIVIDE", s, 2.0)), 2.0)
    col = mixc(nt, st, "#c81020", "#1440c0")
    nz = nn(nt, "ShaderNodeTexNoise", i_Scale=0.8, i_Detail=4); nt.links.new(pos, nz.inputs["Vector"])
    col = mixc(nt, 1.0, col, mrange(nt, a1, 0.2, 0.55, 0.55, 1.15), "MULTIPLY")
    col = mixc(nt, math_(nt, "MULTIPLY", mrange(nt, nz.outputs["Fac"], 0.55, 0.75), 0.4), col, "#2a2a2c")
    b = principled(nt, col, 0.55); bump(nt, b, a1, 0.3, 0.003); nt.links.new(b.outputs[0], out.inputs["Surface"])
    return haze(m, 6000.0, 0.6)

def grass_mat(name, D=4000.0):
    """mown grass: stripes (8 m bands along world X and Y), colour noise, fine bump; far: plain average"""
    m, nt, out = newmat(name); geo = nn(nt, "ShaderNodeNewGeometry"); pos = geo.outputs["Position"]
    sp = nn(nt, "ShaderNodeSeparateXYZ"); nt.links.new(pos, sp.inputs[0])
    st = math_(nt, "MODULO", math_(nt, "FLOOR", math_(nt, "DIVIDE", math_(nt, "ADD", sp.outputs[1], 1000.0), 7.0)), 2.0)
    n1 = nn(nt, "ShaderNodeTexNoise", i_Scale=0.05, i_Detail=4); nt.links.new(pos, n1.inputs["Vector"])
    n2 = nn(nt, "ShaderNodeTexNoise", i_Scale=1.5, i_Detail=4); nt.links.new(pos, n2.inputs["Vector"])
    n3 = nn(nt, "ShaderNodeTexNoise", i_Scale=60.0, i_Detail=2); nt.links.new(pos, n3.inputs["Vector"])
    c = mixc(nt, st, "#2f8a1c", "#45a82a")
    c = mixc(nt, 1.0, c, mrange(nt, n1.outputs["Fac"], 0.3, 0.7, 0.82, 1.12), "MULTIPLY")
    c = mixc(nt, 1.0, c, mrange(nt, n2.outputs["Fac"], 0.3, 0.7, 0.88, 1.08), "MULTIPLY")
    c = mixc(nt, math_(nt, "MULTIPLY", mrange(nt, n3.outputs["Fac"], 0.55, 0.75), 0.5), c, "#6fae2e")
    b = principled(nt, c, 0.85, Specular_IOR_Level=0.3)
    cd = nn(nt, "ShaderNodeCameraData"); near = mrange(nt, cd.outputs["View Distance"], 3, 30, 0.5, 0.0)
    bp = nn(nt, "ShaderNodeBump", i_Distance=0.01); nt.links.new(near, bp.inputs["Strength"]); nt.links.new(n3.outputs["Fac"], bp.inputs["Height"]); nt.links.new(bp.outputs["Normal"], b.inputs["Normal"])
    nt.links.new(b.outputs[0], out.inputs["Surface"]); return haze(m, D, 0.7)

def gravel_mat(name):
    m, nt, out = newmat(name); geo = nn(nt, "ShaderNodeNewGeometry"); pos = geo.outputs["Position"]
    t1 = img(nt, CT.gravel_png(), vmul(nt, pos, (1 / 1.6, 1 / 1.6, 0)))
    rot = nn(nt, "ShaderNodeVectorRotate"); rot.rotation_type = "Z_AXIS"; rot.inputs["Angle"].default_value = 1.1; nt.links.new(pos, rot.inputs["Vector"])
    t2 = img(nt, CT.gravel_png(), vmul(nt, rot.outputs[0], (1 / 2.3, 1 / 2.3, 0)))
    nz = nn(nt, "ShaderNodeTexNoise", i_Scale=0.08, i_Detail=3); nt.links.new(pos, nz.inputs["Vector"])
    c = mixc(nt, mrange(nt, nz.outputs["Fac"], 0.4, 0.6), t1.outputs["Color"], t2.outputs["Color"])
    cd = nn(nt, "ShaderNodeCameraData"); c = mixc(nt, mrange(nt, cd.outputs["View Distance"], 30, 200), c, "#b8a582")
    b = principled(nt, c, 0.85)
    near = mrange(nt, cd.outputs["View Distance"], 3, 40, 0.8, 0.0)
    bp = nn(nt, "ShaderNodeBump", i_Distance=0.02); nt.links.new(near, bp.inputs["Strength"]); nt.links.new(t1.outputs["Color"], bp.inputs["Height"]); nt.links.new(bp.outputs["Normal"], b.inputs["Normal"])
    nt.links.new(b.outputs[0], out.inputs["Surface"]); return haze(m, 5000.0, 0.6)

def kerb_mat(name):
    """red / white kerb blocks (1.2 m along s), worn paint, rubber marks, ridge bump across"""
    m, nt, out = newmat(name); geo = nn(nt, "ShaderNodeNewGeometry"); pos = geo.outputs["Position"]
    s = attr(nt, "s"); st = math_(nt, "MODULO", math_(nt, "FLOOR", math_(nt, "DIVIDE", s, 1.2)), 2.0)
    c = mixc(nt, st, "#d4141c", "#f2f0ea")
    nz = nn(nt, "ShaderNodeTexNoise", i_Scale=2.5, i_Detail=5); nt.links.new(pos, nz.inputs["Vector"])
    nz2 = nn(nt, "ShaderNodeTexNoise", i_Scale=0.4, i_Detail=3); nt.links.new(pos, nz2.inputs["Vector"])
    c = mixc(nt, math_(nt, "MULTIPLY", mrange(nt, nz.outputs["Fac"], 0.55, 0.7), 0.5), c, "#3a3a3c")
    c = mixc(nt, math_(nt, "MULTIPLY", mrange(nt, nz2.outputs["Fac"], 0.5, 0.7), 0.35), c, "#151515")
    b = principled(nt, c, 0.4, Coat_Weight=0.2)
    rid = math_(nt, "SINE", math_(nt, "MULTIPLY", s, 2 * math.pi / 0.3))
    bump(nt, b, rid, 0.25, 0.01)
    nt.links.new(b.outputs[0], out.inputs["Surface"]); return haze(m, 6000.0, 0.6)

def wall_mat(name):
    """concrete barrier; the track face (attribute face = 1) carries the advertising atlas: one 8 m board per row pick"""
    m, nt, out = newmat(name); geo = nn(nt, "ShaderNodeNewGeometry"); pos = geo.outputs["Position"]
    uv = nn(nt, "ShaderNodeUVMap"); sp = nn(nt, "ShaderNodeSeparateXYZ"); nt.links.new(uv.outputs[0], sp.inputs[0])
    U, Vv = sp.outputs[0], sp.outputs[1]
    k = math_(nt, "FLOOR", U); hsh = math_(nt, "FRACT", math_(nt, "MULTIPLY", math_(nt, "SINE", math_(nt, "MULTIPLY", k, 12.9898)), 43758.5453))
    row = math_(nt, "FLOOR", math_(nt, "MULTIPLY", hsh, 8.0))
    vv = math_(nt, "DIVIDE", math_(nt, "ADD", row, math_(nt, "MINIMUM", math_(nt, "MAXIMUM", Vv, 0.0), 1.0)), 8.0)
    cb = nn(nt, "ShaderNodeCombineXYZ"); nt.links.new(math_(nt, "FRACT", U), cb.inputs[0]); nt.links.new(vv, cb.inputs[1])
    ad = img(nt, CT.ads_png(), cb.outputs[0], interp="Cubic", ext="EXTEND").outputs["Color"]
    face = attr(nt, "face")
    nz = nn(nt, "ShaderNodeTexNoise", i_Scale=3.0, i_Detail=5); nt.links.new(pos, nz.inputs["Vector"])
    conc = mixc(nt, mrange(nt, nz.outputs["Fac"], 0.3, 0.7), "#d9d6cf", "#b4b0a6")
    edge = math_(nt, "MULTIPLY", face, math_(nt, "MAXIMUM", band(nt, Vv, -1, 0.0, 0.002), band(nt, Vv, 1.0, 9, 0.002)))
    c = mixc(nt, math_(nt, "MULTIPLY", face, math_(nt, "SUBTRACT", 1.0, edge)), conc, ad)
    b = principled(nt, c, 0.7)
    nt.links.new(mixc(nt, face, (0.8, 0.8, 0.8, 1), (0.35, 0.35, 0.35, 1)), b.inputs["Roughness"])
    bump(nt, b, nz.outputs["Fac"], 0.2, 0.01)
    nt.links.new(b.outputs[0], out.inputs["Surface"]); return haze(m, 5000.0, 0.6)

def fence_mat(name, col="#8a9096"):
    """chain-link / debris fence: thin wire grid near the camera (alpha), uniform thin veil far away (no moire)"""
    m, nt, out = newmat(name); geo = nn(nt, "ShaderNodeNewGeometry"); uv = nn(nt, "ShaderNodeUVMap")
    sp = nn(nt, "ShaderNodeSeparateXYZ"); nt.links.new(uv.outputs[0], sp.inputs[0])
    def wires(v, period, w):
        f = math_(nt, "FRACT", math_(nt, "DIVIDE", v, period)); return math_(nt, "LESS_THAN", math_(nt, "ABSOLUTE", math_(nt, "SUBTRACT", f, 0.5)), w / period / 2)
    d1 = math_(nt, "ADD", sp.outputs[0], sp.outputs[1]); d2 = math_(nt, "SUBTRACT", sp.outputs[0], sp.outputs[1])
    g = math_(nt, "MAXIMUM", wires(d1, 0.07, 0.006), wires(d2, 0.07, 0.006))
    cd = nn(nt, "ShaderNodeCameraData"); t = mrange(nt, cd.outputs["View Distance"], 6, 14)
    a = math_(nt, "ADD", math_(nt, "MULTIPLY", g, math_(nt, "SUBTRACT", 1.0, t)), math_(nt, "MULTIPLY", t, 0.13))
    b = principled(nt, col, 0.4, Metallic=0.8); nt.links.new(a, b.inputs["Alpha"])
    nt.links.new(b.outputs[0], out.inputs["Surface"]); m.use_backface_culling = False
    return m

def belt_mat(name):
    """tyre-wall conveyor belt: coloured panels (instancer-free: attribute s picks red / white / blue every 3 m)"""
    m, nt, out = newmat(name); s = attr(nt, "s")
    k = math_(nt, "MODULO", math_(nt, "FLOOR", math_(nt, "DIVIDE", s, 3.0)), 3.0)
    c = mixc(nt, math_(nt, "GREATER_THAN", k, 0.5), "#d8141c", mixc(nt, math_(nt, "GREATER_THAN", k, 1.5), "#f4f2ec", "#1846d0"))
    geo = nn(nt, "ShaderNodeNewGeometry"); nz = nn(nt, "ShaderNodeTexNoise", i_Scale=4.0, i_Detail=4); nt.links.new(geo.outputs["Position"], nz.inputs["Vector"])
    c = mixc(nt, math_(nt, "MULTIPLY", mrange(nt, nz.outputs["Fac"], 0.55, 0.75), 0.4), c, "#2a2a2a")
    b = principled(nt, c, 0.55); bump(nt, b, nz.outputs["Fac"], 0.2, 0.01)
    nt.links.new(b.outputs[0], out.inputs["Surface"]); return haze(m, 5000.0, 0.6)

def image_mat(name, path, rough=0.5, emis=0.0, D=5000.0, interp="Cubic", alpha=False):
    m, nt, out = newmat(name); uv = nn(nt, "ShaderNodeUVMap"); tx = img(nt, path, uv.outputs[0], interp=interp, ext="EXTEND")
    b = principled(nt, tx.outputs["Color"], rough)
    if emis: nt.links.new(tx.outputs["Color"], b.inputs["Emission Color"]); b.inputs["Emission Strength"].default_value = emis
    if alpha: nt.links.new(tx.outputs["Alpha"], b.inputs["Alpha"])
    nt.links.new(b.outputs[0], out.inputs["Surface"]); return haze(m, D, 0.6)

def tinted(name, rough=0.6, attr_name="tint", noise=0.0, D=3500.0, bscale=3.0, bmp=0.0, coat=0.0):
    m, nt, out = newmat(name); c = attr(nt, attr_name, "Color", inst=True)
    if noise:
        tc = nn(nt, "ShaderNodeTexCoord"); nz = nn(nt, "ShaderNodeTexNoise", i_Scale=bscale, i_Detail=3); nt.links.new(tc.outputs["Object"], nz.inputs["Vector"])
        c = mixc(nt, 1.0, c, mrange(nt, nz.outputs["Fac"], 0.3, 0.7, 1 - noise, 1 + noise), "MULTIPLY")
    b = principled(nt, c, rough, Coat_Weight=coat)
    if bmp: bump(nt, b, nz.outputs["Fac"], bmp, 0.3)
    nt.links.new(b.outputs[0], out.inputs["Surface"]); return haze(m, D)

def seat_mat(name):
    """grandstand seats: colour blocks along the stand (attribute u, 9 m sections) from a bright palette"""
    m, nt, out = newmat(name); u = attr(nt, "u"); sec = attr(nt, "sec")
    k = math_(nt, "FLOOR", math_(nt, "DIVIDE", u, 9.0))
    hsh = math_(nt, "FRACT", math_(nt, "MULTIPLY", math_(nt, "SINE", math_(nt, "ADD", math_(nt, "MULTIPLY", k, 7.31), sec)), 43758.5453))
    cr = nn(nt, "ShaderNodeValToRGB"); cr.color_ramp.interpolation = "CONSTANT"; nt.links.new(hsh, cr.inputs["Fac"])
    pal = ["#e0141e", "#ffc400", "#1a5ae0", "#18a848", "#ff6a10", "#8a2ad8", "#00b4c8", "#ff3a8a"]
    e = cr.color_ramp.elements; e[0].position = 0.0; e[0].color = hexc(pal[0]); e[1].position = 1 / 8; e[1].color = hexc(pal[1])
    for i in range(2, 8): el = e.new(i / 8); el.color = hexc(pal[i])
    b = principled(nt, cr.outputs["Color"], 0.35, Coat_Weight=0.3)
    nt.links.new(b.outputs[0], out.inputs["Surface"]); return haze(m, 4000.0, 0.6)

def sea_mat(name):
    m, nt, out = newmat(name); geo = nn(nt, "ShaderNodeNewGeometry"); pos = geo.outputs["Position"]
    n1 = nn(nt, "ShaderNodeTexNoise", i_Scale=0.02, i_Detail=6); nt.links.new(vmul(nt, pos, (1.0, 2.5, 0)), n1.inputs["Vector"])
    cd = nn(nt, "ShaderNodeCameraData")
    b = principled(nt, mixc(nt, mrange(nt, cd.outputs["View Distance"], 300, 3000), (0.01, 0.10, 0.20, 1), (0.01, 0.05, 0.16, 1)), 0.06, IOR=1.33)
    bump(nt, b, n1.outputs["Fac"], 0.25, 1.0)
    nt.links.new(b.outputs[0], out.inputs["Surface"]); return haze(m, 9000.0, 0.8)

def terrain_mat(name):
    """flat circuit grounds (attribute flat = 1: mown grass) blending into dry Mediterranean hills, rock on slopes, fields"""
    m, nt, out = newmat(name); geo = nn(nt, "ShaderNodeNewGeometry"); pos = geo.outputs["Position"]
    sp = nn(nt, "ShaderNodeSeparateXYZ"); nt.links.new(pos, sp.inputs[0]); z = sp.outputs[2]
    sn = nn(nt, "ShaderNodeSeparateXYZ"); nt.links.new(geo.outputs["Normal"], sn.inputs[0]); slope = math_(nt, "SUBTRACT", 1.0, sn.outputs[2])
    def noise(scale, det=4):
        n = nn(nt, "ShaderNodeTexNoise", i_Scale=scale, i_Detail=det); nt.links.new(pos, n.inputs["Vector"]); return n.outputs["Fac"]
    n1 = noise(0.006, 5); n2 = noise(0.03, 4); n3 = noise(0.3, 3)
    veg = mixc(nt, mrange(nt, n1, 0.4, 0.62), "#6f9a2a", "#335e1e")
    veg = mixc(nt, mrange(nt, n2, 0.56, 0.66), veg, "#c4a040")
    veg = mixc(nt, mrange(nt, n2, 0.32, 0.22), veg, "#7aa83a")
    vo = nn(nt, "ShaderNodeTexVoronoi", i_Scale=0.008); nt.links.new(pos, vo.inputs["Vector"]); svc = nn(nt, "ShaderNodeSeparateColor"); nt.links.new(vo.outputs["Color"], svc.inputs[0])
    fields = mixc(nt, mrange(nt, svc.outputs[0], 0.0, 1.0), "#9cba3a", "#d8b45a")
    veg = mixc(nt, math_(nt, "MULTIPLY", mrange(nt, n1, 0.45, 0.35), mrange(nt, slope, 0.15, 0.05)), veg, fields)
    veg = mixc(nt, 1.0, veg, mrange(nt, n3, 0.3, 0.7, 0.85, 1.12), "MULTIPLY")
    fo = attr(nt, "forest"); veg = mixc(nt, math_(nt, "MULTIPLY", fo, 0.85), veg, "#1f4a16")
    rock = mixc(nt, mrange(nt, n3, 0.35, 0.65), "#d6bb8a", "#9a7a56")
    rf = math_(nt, "MAXIMUM", mrange(nt, slope, 0.3, 0.55), math_(nt, "MULTIPLY", mrange(nt, z, 350, 700), mrange(nt, n2, 0.5, 0.65, 0.0, 0.8)))
    c = mixc(nt, rf, veg, rock)
    tw = attr(nt, "town"); c = mixc(nt, math_(nt, "MULTIPLY", tw, mrange(nt, n2, 0.3, 0.7, 0.2, 0.6)), c, "#bfae8a")
    bc = attr(nt, "beach"); c = mixc(nt, bc, c, "#ecd7a4")
    # the mown grounds around the circuit
    st = math_(nt, "MODULO", math_(nt, "FLOOR", math_(nt, "DIVIDE", math_(nt, "ADD", sp.outputs[1], 1000.0), 9.0)), 2.0)
    g = mixc(nt, st, "#2f8a1c", "#45a82a"); g = mixc(nt, 1.0, g, mrange(nt, noise(0.05, 4), 0.3, 0.7, 0.8, 1.12), "MULTIPLY")
    g = mixc(nt, math_(nt, "MULTIPLY", mrange(nt, noise(0.012, 3), 0.55, 0.7), 0.6), g, "#86a83a")
    fl = attr(nt, "flat"); c = mixc(nt, fl, c, g)
    b = principled(nt, c, 0.9, Specular_IOR_Level=0.3)
    cdd = nn(nt, "ShaderNodeCameraData"); bs_ = mrange(nt, cdd.outputs["View Distance"], 100, 900, 0.5, 0.05)
    bp = nn(nt, "ShaderNodeBump", i_Distance=0.5); nt.links.new(bs_, bp.inputs["Strength"]); nt.links.new(n3, bp.inputs["Height"]); nt.links.new(bp.outputs["Normal"], b.inputs["Normal"])
    nt.links.new(b.outputs[0], out.inputs["Surface"])
    return haze(m, 6500.0, 0.75)

# ================================================================= sky + sun (from the bay set)
def light(sc):
    L = bk.collection("lights")
    ld = bpy.data.lights.new("sun", "SUN"); ld.energy = 4.6; ld.color = (1.0, 0.94, 0.85); ld.angle = math.radians(0.8)
    ob = bpy.data.objects.new("sun", ld); L.objects.link(ob); ob.rotation_mode = "QUATERNION"; ob.rotation_quaternion = (-SUN).to_track_quat("-Z", "Y")
    w = bpy.data.worlds.new("circuito_sky"); sc.world = w
    try: w.use_nodes = True
    except Exception: pass
    nt = w.node_tree; nt.nodes.clear(); N = nt.nodes.new; lk = nt.links.new; out = N("ShaderNodeOutputWorld")
    tc = N("ShaderNodeTexCoord"); sp = N("ShaderNodeSeparateXYZ"); lk(tc.outputs["Generated"], sp.inputs[0])
    cr = N("ShaderNodeValToRGB"); lk(sp.outputs["Z"], cr.inputs["Fac"]); e = cr.color_ramp
    e.elements[0].position = 0.0; e.elements[0].color = (0.70, 0.80, 0.95, 1); e.elements[1].position = 0.6; e.elements[1].color = (0.06, 0.25, 0.85, 1)
    el = e.elements.new(0.05); el.color = (0.45, 0.63, 0.97, 1); el = e.elements.new(0.2); el.color = (0.17, 0.42, 0.96, 1)
    ad = N("ShaderNodeMath"); ad.operation = "ADD"; ad.inputs[1].default_value = 0.05; lk(sp.outputs["Z"], ad.inputs[0])
    dx = N("ShaderNodeMath"); dx.operation = "DIVIDE"; lk(sp.outputs["X"], dx.inputs[0]); lk(ad.outputs[0], dx.inputs[1])
    dy = N("ShaderNodeMath"); dy.operation = "DIVIDE"; lk(sp.outputs["Y"], dy.inputs[0]); lk(ad.outputs[0], dy.inputs[1])
    cb = N("ShaderNodeCombineXYZ"); lk(dx.outputs[0], cb.inputs[0]); lk(dy.outputs[0], cb.inputs[1])
    n1 = N("ShaderNodeTexNoise"); n1.noise_dimensions = "2D"; n1.inputs["Scale"].default_value = 0.32; n1.inputs["Detail"].default_value = 12; n1.inputs["Roughness"].default_value = 0.62; lk(cb.outputs[0], n1.inputs["Vector"])
    cm = N("ShaderNodeMapRange"); cm.inputs["From Min"].default_value = 0.53; cm.inputs["From Max"].default_value = 0.63; lk(n1.outputs["Fac"], cm.inputs["Value"])
    hz = N("ShaderNodeMapRange"); hz.inputs["From Min"].default_value = 0.42; hz.inputs["From Max"].default_value = 0.10; lk(sp.outputs["Z"], hz.inputs["Value"])
    hz2 = N("ShaderNodeMapRange"); hz2.inputs["From Min"].default_value = 0.004; hz2.inputs["From Max"].default_value = 0.03; lk(sp.outputs["Z"], hz2.inputs["Value"])
    hh = N("ShaderNodeMath"); hh.operation = "MULTIPLY"; lk(hz.outputs["Result"], hh.inputs[0]); lk(hz2.outputs["Result"], hh.inputs[1])
    ca = N("ShaderNodeMath"); ca.operation = "MULTIPLY"; lk(cm.outputs["Result"], ca.inputs[0]); lk(hh.outputs[0], ca.inputs[1])
    off = N("ShaderNodeVectorMath"); off.operation = "ADD"; off.inputs[1].default_value = (0.25, 0.18, 0); lk(cb.outputs[0], off.inputs[0])
    n2 = N("ShaderNodeTexNoise"); n2.noise_dimensions = "2D"; n2.inputs["Scale"].default_value = 0.32; n2.inputs["Detail"].default_value = 12; n2.inputs["Roughness"].default_value = 0.62; lk(off.outputs[0], n2.inputs["Vector"])
    sh = N("ShaderNodeMath"); sh.operation = "SUBTRACT"; lk(n1.outputs["Fac"], sh.inputs[0]); lk(n2.outputs["Fac"], sh.inputs[1])
    shm = N("ShaderNodeMapRange"); shm.inputs["From Min"].default_value = -0.05; shm.inputs["From Max"].default_value = 0.08; lk(sh.outputs[0], shm.inputs["Value"])
    ccol = N("ShaderNodeMix"); ccol.data_type = "RGBA"; lk(shm.outputs["Result"], ccol.inputs["Factor"]); ccol.inputs[6].default_value = (0.55, 0.62, 0.80, 1); ccol.inputs[7].default_value = (1.0, 0.97, 0.92, 1)
    mx = N("ShaderNodeMix"); mx.data_type = "RGBA"; lk(ca.outputs[0], mx.inputs["Factor"]); lk(cr.outputs["Color"], mx.inputs[6]); lk(ccol.outputs[2], mx.inputs[7])
    bl = N("ShaderNodeMath"); bl.operation = "LESS_THAN"; bl.inputs[1].default_value = 0.0; lk(sp.outputs["Z"], bl.inputs[0])
    mx2 = N("ShaderNodeMix"); mx2.data_type = "RGBA"; lk(bl.outputs[0], mx2.inputs["Factor"]); lk(mx.outputs[2], mx2.inputs[6]); mx2.inputs[7].default_value = HAZE
    bgc = N("ShaderNodeBackground"); lk(mx2.outputs[2], bgc.inputs["Color"]); bgc.inputs["Strength"].default_value = 1.0
    bgl = N("ShaderNodeBackground"); bgl.inputs["Color"].default_value = (0.55, 0.72, 1.0, 1); bgl.inputs["Strength"].default_value = 0.9
    lp = N("ShaderNodeLightPath"); mxr = N("ShaderNodeMath"); mxr.operation = "MAXIMUM"; lk(lp.outputs["Is Camera Ray"], mxr.inputs[0]); lk(lp.outputs["Is Glossy Ray"], mxr.inputs[1])
    ms = N("ShaderNodeMixShader"); lk(mxr.outputs[0], ms.inputs[0]); lk(bgl.outputs[0], ms.inputs[1]); lk(bgc.outputs[0], ms.inputs[2])
    lk(ms.outputs[0], out.inputs["Surface"])
    try: w.cycles.sampling_method = "NONE"
    except Exception: pass

# ================================================================= mesh helpers
def mesh_obj(name, co, faces, C, mat=None, attrs=None, uvs=None, smooth=False):
    """mesh from numpy verts (n, 3) and quads (m, 4); attrs: {name: per-vertex float array}; uvs: per-vertex (n, 2) (loop UVs)"""
    co = np.asarray(co, np.float32); faces = np.asarray(faces, np.int32)
    me = bpy.data.meshes.new(name); me.vertices.add(len(co)); me.vertices.foreach_set("co", co.ravel())
    nl = faces.shape[1]
    me.loops.add(faces.size); me.loops.foreach_set("vertex_index", faces.ravel())
    me.polygons.add(len(faces)); me.polygons.foreach_set("loop_start", (np.arange(len(faces)) * nl).astype(np.int32)); me.polygons.foreach_set("loop_total", np.full(len(faces), nl, np.int32))
    me.polygons.foreach_set("use_smooth", np.full(len(faces), smooth))
    me.update(calc_edges=True)
    for k, v in (attrs or {}).items():
        a = me.attributes.new(k, "FLOAT", "POINT"); a.data.foreach_set("value", np.asarray(v, np.float32))
    if uvs is not None:
        ul = me.uv_layers.new(name="UVMap"); ul.data.foreach_set("uv", np.asarray(uvs, np.float32)[faces.ravel()].ravel())
    if mat: me.materials.append(mat)
    ob = bpy.data.objects.new(name, me); C.objects.link(ob); return ob

def strip(ss, prof, C, name, mat, closed=False, extra=None, uvf=None, smooth=False):
    """sweep a cross-section along the track: ss = arc lengths, prof = [(lat, z)] or a function s -> [(lat, z)];
    attrs s, lat (+ extra: {name: f(s, lat)}); uvf(s, lat, z, j) -> (u, v)"""
    rows = []; A = {"s": [], "lat": []}; U = []
    for k in (extra or {}): A[k] = []
    for s in ss:
        p, t, _ = path(s); n = left(t); pr = prof(s) if callable(prof) else prof
        for j, (la, z) in enumerate(pr):
            q = p + n * la; rows.append((q.x, q.y, z)); A["s"].append(s); A["lat"].append(la)
            for k, f in (extra or {}).items(): A[k].append(f(s, la))
            if uvf: U.append(uvf(s, la, z, j))
    nj = len(pr); ni = len(ss); faces = []
    for i in range(ni - 1 + (1 if closed else 0)):
        i2 = (i + 1) % ni
        for j in range(nj - 1):
            faces.append((i * nj + j, i2 * nj + j, i2 * nj + j + 1, i * nj + j + 1))
    faces = np.array(faces)
    # orientation: make normals point up / towards the track
    return mesh_obj(name, rows, faces, C, mat, A, np.array(U) if uvf else None, smooth)

def arange_s(s0, s1, ds):
    n = max(2, int(math.ceil((s1 - s0) / ds)) + 1); return np.linspace(s0, s1, n)

def track_samples(s0, s1, ds_str=1.0, ds_turn=0.4):
    """arc-length samples, denser in the turns"""
    out = [s0]; s = s0
    while s < s1 - 1e-6:
        seg = path(s)[2]; s = min(s1, s + (ds_turn if seg in (1, 3) else ds_str)); out.append(s)
    return np.array(out)

# ================================================================= ground, hills, sea
def stadium_d(x, y):
    """distance from the segment (0, 0) - (0, Y_S)"""
    yy = np.clip(y, Y_S, 0.0); return np.hypot(x, y - yy)

def sstep(a, b, x): t = np.clip((np.asarray(x) - a) / (b - a), 0, 1); return t * t * (3 - 2 * t)
_NZ = {}
def nsamp(seed, x, y, period=3000.0, beta=1.8):
    if seed not in _NZ: _NZ[seed] = CT.tnoise(512, beta, 100 + seed)
    img_ = _NZ[seed]; H, Wd = img_.shape; u = (np.asarray(x) / period % 1.0) * Wd; v = (np.asarray(y) / period % 1.0) * H
    x0 = np.floor(u).astype(int); y0 = np.floor(v).astype(int); fx = u - x0; fy = v - y0; g = lambda a, b: img_[b % H, a % Wd]
    return g(x0, y0) * (1 - fx) * (1 - fy) + g(x0 + 1, y0) * fx * (1 - fy) + g(x0, y0 + 1) * (1 - fx) * fy + g(x0 + 1, y0 + 1) * fx * fy

FLAT = 260.0                                  # flat grounds out to this distance from the circuit spine
def coast_x(y): return -1250.0 + 120 * np.sin(np.asarray(y) / 420.0) + 60 * np.sin(np.asarray(y) / 170.0 + 1)
def height(x, y):
    x = np.asarray(x, float); y = np.asarray(y, float); d = stadium_d(x, y)
    n1 = nsamp(1, x, y); n2 = nsamp(2, x, y, 1200.0); n3 = nsamp(3, x, y, 6000.0, 2.2)
    west = sstep(-150, -700, x)                                                       # west: coastal plain down to the sea
    hills = (60 + 90 * n2) * sstep(FLAT, FLAT + 600, d) + 40 * (n1 - 0.4) * sstep(FLAT + 200, 900, d)
    mount = 520 * sstep(1400, 3600, d) * (0.4 + 0.8 * n3)
    h = (hills + mount) * (1 - west) + west * (3 + 10 * n1 * sstep(FLAT, FLAT + 400, d))
    cx = coast_x(y); h = np.where(x < cx + 80, h * sstep(cx - 10, cx + 80, x) - 6 * (1 - sstep(cx - 60, cx, x)), h)
    return np.where(d < FLAT, -0.04, h - 0.04)

def forest(x, y): return sstep(0.48, 0.62, nsamp(5, x, y, 1600.0, 2.0))
def town_w(x, y):
    """town density: hills east / north-east of the circuit"""
    x = np.asarray(x, float); y = np.asarray(y, float)
    blobs = np.maximum(np.exp(-((x - 760) / 330) ** 2 - ((y + 330) / 520) ** 2), 0.85 * np.exp(-((x - 420) / 300) ** 2 - ((y - 520) / 260) ** 2))
    blobs = np.maximum(blobs, 0.7 * np.exp(-((x - 650) / 300) ** 2 - ((y + 1150) / 300) ** 2))
    w = np.maximum(sstep(0.45, 0.7, blobs * (0.75 + 0.5 * nsamp(6, x, y, 900.0, 2.0))), 0.6 * sstep(0.38, 0.6, nsamp(6, x, y, 2200.0, 2.0)))
    return w * sstep(FLAT + 90, FLAT + 180, stadium_d(x, y)) * (1 - sstep(1600, 2100, stadium_d(x, y))) * sstep(100, 300, x + 0.4 * (y + 350))

def terrain(C, mat):
    def axis(c0, c1, step, far):
        inner = np.arange(c0, c1 + 1e-6, step); lo = c0 - np.geomspace(step, far, 22); hi = c1 + np.geomspace(step, far, 22)
        return np.concatenate([lo[::-1], inner, hi])
    xs = axis(-420, 420, 12.0, 7000); ys = axis(-1150, 450, 12.0, 7000)
    X, Y = np.meshgrid(xs, ys, indexing="xy"); Z = height(X, Y)
    nx, ny = len(xs), len(ys)
    co = np.stack([X, Y, Z], -1).reshape(-1, 3)
    i = np.arange(nx - 1); j = np.arange(ny - 1); I, J = np.meshgrid(i, j); a = (J * nx + I).ravel()
    quads = np.stack([a, a + 1, a + 1 + nx, a + nx], -1)
    d = stadium_d(X, Y)
    cx = coast_x(Y)
    ob = mesh_obj("terrain", co, quads, C, mat, {"flat": (1 - sstep(FLAT - 20, FLAT + 30, d)).ravel(), "forest": forest(X, Y).ravel(),
                                                "town": town_w(X, Y).ravel(), "beach": (sstep(cx - 5, cx + 5, X) * (1 - sstep(cx + 30, cx + 70, X))).ravel()}, smooth=True)
    bvh = BVHTree.FromPolygons([tuple(v) for v in co], [tuple(q) for q in quads])
    return ob, bvh

def ground(bvh, x, y):
    hit = bvh.ray_cast(V((x, y, 3000)), V((0, 0, -1)))
    return hit[0].z if hit[0] else 0.0

def sea(C, mat):
    me = bpy.data.meshes.new("sea"); bm = bmesh.new()
    pts = [(-40000, -40000), (-600, -40000), (-600, 40000), (-40000, 40000)]
    vs = [bm.verts.new((x, y, -1.2)) for x, y in pts]; bm.faces.new(vs); bm.to_mesh(me); bm.free()
    me.materials.append(mat); ob = bpy.data.objects.new("sea", me); C.objects.link(ob); return ob

# ================================================================= instancing (geometry nodes: points -> collection instances, from the bay set)
def scatter(name, coll, pos, pid, rot=None, scl=None, attrs=None, C=None):
    pos = np.asarray(pos, np.float32).reshape(-1, 3); n = len(pos)
    me = bpy.data.meshes.new(name); me.vertices.add(n); me.vertices.foreach_set("co", pos.ravel())
    a = me.attributes.new("pid", "INT", "POINT"); a.data.foreach_set("value", np.asarray(pid, np.int32))
    rot = np.zeros((n, 3), np.float32) if rot is None else np.asarray(rot, np.float32).reshape(-1, 3)
    scl = np.ones((n, 3), np.float32) if scl is None else np.asarray(scl, np.float32).reshape(-1, 3)
    a = me.attributes.new("rot", "FLOAT_VECTOR", "POINT"); a.data.foreach_set("vector", rot.ravel())
    a = me.attributes.new("scl", "FLOAT_VECTOR", "POINT"); a.data.foreach_set("vector", scl.ravel())
    for k, val in (attrs or {}).items():
        val = np.asarray(val, np.float32)
        if val.ndim == 2:
            v4 = np.ones((n, 4), np.float32); v4[:, :val.shape[1]] = val
            a = me.attributes.new(k, "FLOAT_COLOR", "POINT"); a.data.foreach_set("color", v4.ravel())
        else:
            a = me.attributes.new(k, "FLOAT", "POINT"); a.data.foreach_set("value", val)
    ob = bpy.data.objects.new(name, me); (C or bpy.context.scene.collection).objects.link(ob)
    ng = bpy.data.node_groups.new(name + "_gn", "GeometryNodeTree")
    ng.interface.new_socket("Geometry", in_out="INPUT", socket_type="NodeSocketGeometry"); ng.interface.new_socket("Geometry", in_out="OUTPUT", socket_type="NodeSocketGeometry")
    gi = ng.nodes.new("NodeGroupInput"); go = ng.nodes.new("NodeGroupOutput")
    ci = ng.nodes.new("GeometryNodeCollectionInfo"); ci.transform_space = "ORIGINAL"; ci.inputs["Collection"].default_value = coll
    ci.inputs["Separate Children"].default_value = True; ci.inputs["Reset Children"].default_value = True
    io = ng.nodes.new("GeometryNodeInstanceOnPoints"); io.inputs["Pick Instance"].default_value = True
    def na(t, nm):
        x = ng.nodes.new("GeometryNodeInputNamedAttribute"); x.data_type = t; x.inputs["Name"].default_value = nm; return x.outputs["Attribute"]
    ng.links.new(gi.outputs[0], io.inputs["Points"]); ng.links.new(ci.outputs[0], io.inputs["Instance"])
    ng.links.new(na("INT", "pid"), io.inputs["Instance Index"]); ng.links.new(na("FLOAT_VECTOR", "rot"), io.inputs["Rotation"]); ng.links.new(na("FLOAT_VECTOR", "scl"), io.inputs["Scale"])
    ng.links.new(io.outputs[0], go.inputs[0])
    md = ob.modifiers.new("inst", "NODES"); md.node_group = ng
    return ob

def proto_coll(name, meshes):
    c = bpy.data.collections.new(name); bpy.data.collections["protos"].children.link(c)
    for i, me in enumerate(meshes):
        ob = bpy.data.objects.new(f"{name}_{i:02d}", me); c.objects.link(ob)
    return c

# ================================================================= the track surfaces
def build_track(M):
    TC = bk.collection("track")
    ss = track_samples(0.0, LTOT - 0.4, 1.0, 0.4)
    lats = list(np.linspace(-HW, HW, 29))
    strip(ss, [(la, 0.0) for la in lats], TC, "asphalt", M["asphalt"], closed=True, extra={"rl": lambda s, la: racing_line(s)})
    # kerbs: raised profile, ridges by shader
    for k, (s0, s1, side) in enumerate(kerb_spans()):
        kss = arange_s(s0, s1, 0.25)
        prof = [(HW - 0.005, -0.01), (HW + 0.02, 0.012), (HW + 0.3, 0.045), (HW + 1.0, 0.055), (HW + 1.2, 0.04), (HW + 1.25, -0.02)]
        if side < 0: prof = [(-a, z) for a, z in prof][::-1]
        else: prof = prof
        strip(kss, prof, TC, f"kerb{k}", M["kerb"], smooth=True)
    # verges: grass on the straights; red / blue painted run-off around the turns; gravel traps outside the turns
    def kerb_at(s, side):
        for (s0, s1, sd) in kerb_spans():
            for kk in (-1, 0, 1):
                if sd == side and s0 <= s + kk * LTOT <= s1: return True
        return False
    gss = track_samples(0.0, LTOT - 0.4, 2.0, 0.6)
    strip(gss, lambda s: [(LAT_IN + 0.3, -0.03), (-HW, -0.03)], TC, "verge_in", M["grass"], closed=True)
    # outer: run-off paint 5 m where the barrier is far, grass otherwise
    def outer_prof(s):
        lo = lat_out(s)
        if lo > LAT_OUT + 1.0: return [(HW, -0.02), (min(HW + 5.0, lo - 0.6), -0.02)]
        return [(HW, -0.03), (lo - 0.3, -0.03)]
    run = []; grass = []
    for s in gss: (run if lat_out(s) > LAT_OUT + 1.0 else grass).append(s)
    def runs(lst):
        out = []; cur = [lst[0]]
        for a, b in zip(lst[:-1], lst[1:]):
            if b - a > 3.0: out.append(cur); cur = [b]
            else: cur.append(b)
        out.append(cur); return out
    for i, r in enumerate(runs(run)):
        if len(r) > 1: strip(np.array(r), outer_prof, TC, f"runoff{i}", M["runoff"])
    for i, r in enumerate(runs(grass)):
        if len(r) > 1: strip(np.array(r), outer_prof, TC, f"verge_out{i}", M["grass"])
    # gravel traps (slightly raised, lumpy edges) between the paint and the tyre wall
    for i, r in enumerate(runs(run)):
        r = [s for s in r if lat_out(s) > HW + 7.0]
        if len(r) < 2: continue
        rng = np.random.RandomState(i)
        strip(np.array(r), lambda s: [(HW + 5.0, -0.02), (HW + 5.3, 0.03), (lat_out(s) - 1.2, 0.03), (lat_out(s) - 0.4, 0.0)], TC, f"gravel{i}", M["gravel"])
    return TC

# ================================================================= barriers, fences, tyre walls
def build_barriers(M):
    BC = bk.collection("barriers")
    ss = track_samples(0.0, LTOT - 0.5, 2.0, 0.5)
    # outer concrete wall (track face carries ads), inner wall (pit wall on B along the pit lane)
    def outer_prof(s):
        lo = lat_out(s); return [(lo, -0.05), (lo, 1.05), (lo + 0.002, 1.05), (lo + 0.5, 1.05), (lo + 0.5, -0.05)]
    def inner_prof(s):
        li = LAT_IN; return [(li - 0.5, -0.05), (li - 0.5, 1.1), (li - 0.002, 1.1), (li, 1.1), (li, -0.05)]
    uo = lambda s, la, z, j: (s / 8.0, (z + 0.0) / 1.05 if j <= 1 else -1.0)
    ui = lambda s, la, z, j: (-s / 8.0 + 0.37, (z + 0.0) / 1.1 if j >= 3 else -1.0)
    strip(ss, outer_prof, BC, "wall_out", M["wall"], closed=True, extra={"face": lambda s, la: 1.0 if abs(la - lat_out(s)) < 0.001 else 0.0}, uvf=uo)
    strip(ss, inner_prof, BC, "wall_in", M["wall"], closed=True, extra={"face": lambda s, la: 1.0 if abs(la - LAT_IN) < 0.001 else 0.0}, uvf=ui)
    # debris fences on both walls (wire grid near the camera), posts every 4 m leaning towards the track, 3 cables
    fu = lambda s, la, z, j: (s, z)
    strip(ss, lambda s: [(lat_out(s) + 0.3, 1.05), (lat_out(s) + 0.3, 4.2)], BC, "fence_out", M["fence"], closed=True, uvf=fu)
    strip(ss, lambda s: [(LAT_IN - 0.3, 1.1), (LAT_IN - 0.3, 3.6)], BC, "fence_in", M["fence"], closed=True, uvf=fu)
    mb = MB("fence_posts")
    for s in np.arange(0.0, LTOT, 4.0):
        p, t, _ = path(s); n = left(t)
        for (la, h, lean) in ((lat_out(s) + 0.3, 4.3, -0.35), (LAT_IN - 0.3, 3.7, 0.3)):
            b = p + n * la + V((0, 0, 1.0)); top = p + n * (la + lean) + V((0, 0, h))
            mb.cyl(b, b + V((0, 0, h - 1.4)), 0.045, M["galv"], 6); mb.cyl(b + V((0, 0, h - 1.4)), top, 0.04, M["galv"], 6)
    mb.done(BC)
    for k, z in enumerate((1.6, 2.6, 3.6)):
        strip(ss, lambda s, z=z: [(lat_out(s) + 0.28 - 0.35 * max(0, (z - 2.9) / 1.4), z), (lat_out(s) + 0.28 - 0.35 * max(0, (z - 2.9) / 1.4), z + 0.025)], BC, f"cable_out{k}", M["galv"], closed=True)
    # tyre walls (stacks of five, two rows) + conveyor belt in front, where the run-off is deep (the turns)
    tw_s = [s for s in np.arange(0.0, LTOT, 0.62) if lat_out(s) > LAT_OUT + 3.0]
    pos, rot = [], []
    for s in tw_s:
        p, t, _ = path(s); n = left(t); lo = lat_out(s)
        for row in (0.35, 0.95):
            q = p + n * (lo - row); pos.append((q.x, q.y, 0.0)); rot.append((0, 0, math.atan2(t.y, t.x)))
    pc = proto_coll("p_tyrestack", [CP.tyre_stack_proto("tyrestack", M)])
    scatter("tyrewall", pc, pos, np.zeros(len(pos), int), rot, None, None, BC)
    groups = []; cur = [tw_s[0]]
    for a, b in zip(tw_s[:-1], tw_s[1:]):
        if b - a > 2.0: groups.append(cur); cur = [b]
        else: cur.append(b)
    groups.append(cur)
    for i, g in enumerate(groups):
        strip(np.array(g), lambda s: [(lat_out(s) - 1.32, 0.0), (lat_out(s) - 1.32, 1.32), (lat_out(s) - 1.25, 1.36)], BC, f"belt{i}", M["belt"])
    return BC

# ================================================================= grandstands + crowd
CROWD = {"pos": [], "pid": [], "rot": [], "scl": [], "tint": [], "skin": [], "hair": [], "pants": [], "tint2": [], "uvo": []}
SHIRTS = ["#e0141e", "#ffd400", "#1a5ae0", "#18a848", "#ff6a10", "#8a2ad8", "#00b4c8", "#ff3a8a", "#f4f2ec", "#f4f2ec", "#101014", "#a8ff1a", "#ffd400", "#7a1fd6"]
SKINS = ["#f1c7a5", "#e0ac84", "#c68a62", "#8d5a3c", "#5a3826", "#f6d2b8"]
HAIRS = ["#1a1410", "#3a2414", "#6a4422", "#b8863a", "#d8c8a0", "#141414"]
PANTS = ["#1c2a4a", "#2a2a30", "#3a4a6a", "#c8bca0", "#1a1a1a", "#506080"]
def stand(name, frames, M, rs, rows=(14, 12), roof=True, front_h=2.2, crowd=0.9, colour="#1a5ae0", sec=0.0):
    """grandstand swept along frames [(p, n, u)] (front line point, outward normal, length along); rows = (lower, upper)"""
    C = bk.collection(name)
    D, H = 0.85, 0.42; prof = [(0.0, -0.1), (0.0, front_h), (0.6, front_h)]; treads = []
    x, z = 0.6, front_h
    for tier, nr in enumerate(rows):
        if tier > 0:
            x += 1.6; prof.append((x, z)); z += 1.1; prof.append((x, z)); x += 0.3; prof.append((x, z))
        for r in range(nr):
            treads.append((x, z)); x += D; prof.append((x, z)); z += H; prof.append((x, z))
    back = x; ztop = z; prof += [(back + 0.3, ztop), (back + 0.3, ztop + 1.4), (back + 0.6, ztop + 1.4), (back + 0.6, -0.1)]
    def frame_pts(xo, zo):
        return [p + n * xo + V((0, 0, zo)) for (p, n, u) in frames]
    mb = MB(name + "_terrace")
    G = [frame_pts(a, b) for (a, b) in prof]
    G = [list(r) for r in zip(*G)]
    mb.grid(G, M["concrete"], [[(u, j * 0.5) for j in range(len(prof))] for (p, n, u) in frames], smooth=False, flip=True)
    mb.done(C)
    # ad band on the front wall + on the tier wall: thin boards just proud of the walls (face attribute for wall_mat)
    def board(z0, z1, xo, nm):
        co = []; uv = []; fa = []
        for (p, n, u) in frames:
            for zz in (z0, z1):
                q = p + n * (xo - 0.02) + V((0, 0, zz)); co.append((q.x, q.y, q.z)); uv.append((u / 8.0 + sec, (zz - z0) / (z1 - z0))); fa.append(1.0)
        nf = len(frames); faces = [(2 * i, 2 * i + 2, 2 * i + 3, 2 * i + 1) for i in range(nf - 1)]
        return mesh_obj(nm, co, faces, C, M["wall"], {"face": fa}, np.array(uv))
    board(0.9, 2.1, 0.0, name + "_ads")
    if len(rows) > 1:
        xt = treads[rows[0]][0] - 0.3; board(treads[rows[0]][1] - 1.05, treads[rows[0]][1] - 0.05, xt, name + "_ads2")
    # seat rows (pan + back) as continuous strips coloured by section, crowd on top
    seats = MB(name + "_seats"); sx_pts = []
    for ri, (tx, tz) in enumerate(treads):
        sp = [(tx + 0.12, tz + 0.40), (tx + 0.50, tz + 0.42), (tx + 0.55, tz + 0.46), (tx + 0.60, tz + 0.80), (tx + 0.66, tz + 0.80), (tx + 0.62, tz + 0.40), (tx + 0.12, tz + 0.36)]
        G = [list(r) for r in zip(*[frame_pts(a, b) for (a, b) in sp])]
        seats.grid(G, M["seat"], [[(u, ri) for j in range(len(sp))] for (p, n, u) in frames], smooth=False, flip=True)
    me = seats.mesh(); ob = bpy.data.objects.new(name + "_seats", me); C.objects.link(ob)
    # per-vertex 'u' (along) for the seat colours
    uvs = np.zeros(len(me.loops) * 2, np.float32); me.uv_layers[0].data.foreach_get("uv", uvs); uvs = uvs.reshape(-1, 2)
    vu = np.zeros(len(me.vertices), np.float32); li = np.zeros(len(me.loops), np.int32); me.loops.foreach_get("vertex_index", li); vu[li] = uvs[:, 0]
    a = me.attributes.new("u", "FLOAT", "POINT"); a.data.foreach_set("value", vu)
    a = me.attributes.new("sec", "FLOAT", "POINT"); a.data.foreach_set("value", np.full(len(me.vertices), sec, np.float32))
    # crowd: spectators along the rows every ~0.56 m, aisles every 18 m left empty
    Lf = frames[-1][2]
    for ri, (tx, tz) in enumerate(treads):
        u = 0.4 + rs.uniform(0, 0.3)
        while u < Lf - 0.4:
            if (u % 18.0) < 1.2: u += 0.56; continue
            if rs.rand() < crowd:
                # interpolate the frame at u
                k = max(0, min(len(frames) - 2, int(np.searchsorted([f[2] for f in frames], u)) - 1)); (p0, n0, u0), (p1, n1, u1) = frames[k], frames[k + 1]
                t = (u - u0) / max(1e-6, u1 - u0); p = p0.lerp(p1, t); n = n0.lerp(n1, t).normalized()
                r = rs.rand(); standing = r < 0.22
                if standing: kind = 5 if rs.rand() < 0.35 else (4 if rs.rand() < 0.6 else 6); q = p + n * (tx + 0.25) + V((0, 0, tz))
                else: kind = [0, 0, 0, 1, 2, 3, 0][rs.randint(7)]; q = p + n * (tx + 0.42) + V((0, 0, tz + 0.42))
                f = -n; yaw = math.atan2(-f.x, f.y) + rs.uniform(-0.25, 0.25)
                CROWD["pos"].append(tuple(q)); CROWD["pid"].append(kind); CROWD["rot"].append((0, 0, yaw)); s_ = rs.uniform(0.92, 1.08); CROWD["scl"].append((s_, s_, s_ * rs.uniform(0.95, 1.05)))
                CROWD["tint"].append(hexc(SHIRTS[rs.randint(len(SHIRTS))])[:3]); CROWD["skin"].append(hexc(SKINS[rs.randint(len(SKINS))])[:3])
                CROWD["hair"].append(hexc(HAIRS[rs.randint(len(HAIRS))])[:3]); CROWD["pants"].append(hexc(PANTS[rs.randint(len(PANTS))])[:3])
                CROWD["tint2"].append(hexc(SHIRTS[rs.randint(len(SHIRTS))])[:3]); CROWD["uvo"].append(rs.randint(16))
            u += 0.56 + rs.uniform(-0.04, 0.04)
    # waving banners held over the rows: abstract fan-flag atlas cells on two poles
    bm = MB(name + "_banners")
    for _ in range(int(Lf / 7)):
        u = rs.uniform(3, Lf - 3); ri = rs.randint(len(treads)); tx, tz = treads[ri]
        k = max(0, min(len(frames) - 2, int(np.searchsorted([f[2] for f in frames], u)) - 1)); (p0, n0, u0), (p1, n1, u1) = frames[k], frames[k + 1]
        t = (u - u0) / max(1e-6, u1 - u0); p = p0.lerp(p1, t); n = n0.lerp(n1, t).normalized(); along = (p1 - p0).normalized()
        base = p + n * (tx + 0.3) + V((0, 0, tz)); wdt = rs.uniform(2.0, 3.2); hgt = wdt * 0.42; z0 = rs.uniform(1.5, 2.0)
        cell = rs.randint(16); u0c, v0c = (cell % 4) * 0.25, 1 - (cell // 4 + 1) * 0.25
        G = []; UV = []
        for i in range(7):
            tt = i / 6; q = base + along * (wdt * (tt - 0.5)) + n * (0.12 * math.sin(tt * 7 + u))
            G.append([q + V((0, 0, z0)), q + V((0, 0, z0 + hgt))]); UV.append([(u0c + 0.25 * tt, v0c), (u0c + 0.25 * tt, v0c + 0.25)])
        bm.grid(G, M["banner"], UV)
        for e in (-0.5, 0.5): q = base + along * (wdt * e); bm.cyl(q + V((0, 0, 0.9)), q + V((0, 0, z0 + hgt + 0.1)), 0.015, M["pole"], 5)
    bm.done(C)
    # roof over the upper tier: columns at the back, a cantilevered coloured roof + flags along its edge
    if roof:
        rm = MB(name + "_roof"); zr = ztop + 6.5; x0 = treads[rows[0]][0] + 2.0
        G = [list(r) for r in zip(*[frame_pts(a, b) for (a, b) in [(back + 0.8, zr - 0.6), (x0, zr + 0.6), (x0 - 0.1, zr + 0.3), (back + 0.8, zr - 0.9)]])]
        rm.grid(G, M["roof"], [[(u, j) for j in range(4)] for (p, n, u) in frames], smooth=False, flip=True)
        for (p, n, u) in frames[::3]:
            b0 = p + n * (back + 0.5); rm.cyl(b0, b0 + V((0, 0, zr - 0.6)), 0.18, M["frame"], 8)
            rm.cyl(b0 + V((0, 0, zr - 0.7)), p + n * (x0 + 0.5) + V((0, 0, zr + 0.5)), 0.08, M["frame"], 6)
        fl = M["flags_pole"]
        for (p, n, u) in frames[::2]:
            q = p + n * (x0 - 0.05) + V((0, 0, zr + 0.5)); rm.cyl(q, q + V((0, 0, 3.5)), 0.03, M["galv"], 5)
            cell = rs.randint(16); u0c, v0c = (cell % 4) * 0.25, 1 - (cell // 4 + 1) * 0.25; along = (frames[min(len(frames) - 1, frames.index((p, n, u)) + 1)][0] - p)
            along = along.normalized() if along.length > 0 else V((1, 0, 0))
            G = []; UV = []
            for i in range(5):
                tt = i / 4; qq = q + V((0, 0, 3.45)) + along * (1.4 * tt) + n * (0.15 * math.sin(tt * 4 + u))
                G.append([qq + V((0, 0, -0.7 - 0.05 * tt)), qq]); UV.append([(u0c + 0.25 * tt, v0c), (u0c + 0.25 * tt, v0c + 0.25)])
            rm.grid(G, fl, UV)
        rm.done(C)
    return C

def line_frames(p0, p1, n, step=3.0):
    p0, p1 = V(p0), V(p1); L = (p1 - p0).length; k = max(2, int(L / step) + 1)
    return [(p0.lerp(p1, i / (k - 1)), V(n), L * i / (k - 1)) for i in range(k)]

def arc_frames(c, r, a0, a1, step=3.0):
    c = V(c); L = abs(a1 - a0) * r; k = max(2, int(L / step) + 1); out = []
    for i in range(k):
        a = a0 + (a1 - a0) * i / (k - 1); n = V((math.cos(a), math.sin(a), 0)); out.append((c + n * r, n, L * i / (k - 1)))
    return out

def crowd_instances(M):
    kinds = ["sit", "sit_one", "sit_up", "sit_cap", "stand", "stand_flag", "stand_up"]
    rs = np.random.RandomState(5)
    pc = proto_coll("p_fans", [CP.spectator_proto(f"fan_{k}", M, k, rs) for k in kinds])
    c = CROWD
    scatter("crowd", pc, c["pos"], c["pid"], c["rot"], c["scl"], {"tint": c["tint"], "skin": c["skin"], "hair": c["hair"], "pants": c["pants"], "tint2": c["tint2"], "uvo": np.array(c["uvo"], np.float32)}, bk.collection("crowd_c"))
    print("crowd", len(c["pos"]))

# ================================================================= boards, gantry, posts
def board_obj(name, M, mat, w, h, p, yaw, legs=2, z0=0.0, C=None, frame="#20242a", depth=0.18):
    """a framed board (image on the front, +Y side after yaw = facing direction), on legs"""
    mb = MB(name); fm = M["frame_dark"]
    mb.box(-w / 2 - 0.08, -depth, z0 - 0.08, w / 2 + 0.08, 0.0, z0 + h + 0.08, fm)
    mb.face([(-w / 2, 0.005, z0), (w / 2, 0.005, z0), (w / 2, 0.005, z0 + h), (-w / 2, 0.005, z0 + h)], mat, uvs=[(1, 0), (0, 0), (0, 1), (1, 1)])   # seen from +Y, +x is on the left: u runs right to left
    if legs:
        for x in np.linspace(-w / 2 + 0.3, w / 2 - 0.3, legs): mb.box(x - 0.08, -depth / 2 - 0.08, 0, x + 0.08, -depth / 2 + 0.08, z0, M["galv"])
    ob = mb.done(C or bk.collection("boards")); ob.location = p; ob.rotation_euler = (0, 0, yaw); return ob

def facing_yaw(fx, fy):
    """yaw so that the board front (local -Y... built facing +Y with the image at y = +0.005) faces direction (fx, fy)"""
    return math.atan2(-fx, fy)

def build_boards(M):
    BC = bk.collection("boards")
    det = image_mat("ci_drsdet", CT.drs_board_png(), 0.45, emis=0.15)
    zone = image_mat("ci_drszone", CT.drs_zone_png(), 0.45, emis=0.15)
    # B detection board: outer side, on tall legs, faces the oncoming cars (north) turned 30 deg towards the track
    x_out = XB + LAT_OUT + 2.0
    board_obj("drs_board_B", M, det, 7.0, 3.5, (x_out, Y_DRS_B - 1.0, 0), facing_yaw(-0.57, 0.82), 2, 4.4, BC, depth=0.3)
    # overhead banner across B on a slim lime truss at the detection line (extra marker; hide 'drs_banner_B' if unwanted)
    mb = MB("drs_banner_B"); xi, xo = XB + LAT_IN - 0.25, XB + LAT_OUT + 0.25; y = Y_DRS_B; lime = M["lime"]
    for x in (xi, xo):
        for dy in (-0.35, 0.35): mb.cyl((x, y + dy, 1.0), (x, y + dy, 8.9), 0.07, lime, 8)
        for z in np.arange(1.4, 8.6, 0.9): mb.cyl((x, y - 0.35, z), (x, y + 0.35, z + 0.45), 0.025, lime, 4)
    for z in (8.4, 8.9):
        for dy in (-0.35, 0.35): mb.cyl((xi, y + dy, z), (xo, y + dy, z), 0.06, lime, 8)
    for x in np.arange(xi, xo, 1.0): mb.cyl((x, y - 0.35, 8.4), (x + 0.5, y + 0.35, 8.9), 0.02, lime, 4)
    bw, bh = 6.0, 3.0
    mb.box(XB - bw / 2 - 0.1, y - 0.12, 8.35 - bh - 0.1, XB + bw / 2 + 0.1, y + 0.12, 8.4, M["frame_dark"])
    mb.face([(XB + bw / 2, y + 0.125, 8.3 - bh), (XB - bw / 2, y + 0.125, 8.3 - bh), (XB - bw / 2, y + 0.125, 8.3), (XB + bw / 2, y + 0.125, 8.3)], det, uvs=[(0, 0), (1, 0), (1, 1), (0, 1)])
    mb.face([(XB - bw / 2, y - 0.125, 8.3 - bh), (XB + bw / 2, y - 0.125, 8.3 - bh), (XB + bw / 2, y - 0.125, 8.3), (XB - bw / 2, y - 0.125, 8.3)], det, uvs=[(0, 0), (1, 0), (1, 1), (0, 1)])
    mb.done(BC)
    board_obj("drs_board_A", M, det, 2.4, 1.2, (XA - LAT_OUT - 1.6, Y_DRS_A + 0.5, 0), facing_yaw(0.5, -0.87), 2, 1.6, BC)
    board_obj("drs_zone_A", M, zone, 2.2, 2.2, (XA - LAT_OUT - 1.6, Y_DRSZ_A, 0), facing_yaw(0.5, -0.87), 2, 1.4, BC)
    board_obj("drs_zone_B", M, zone, 2.2, 2.2, (XB + LAT_OUT + 1.6, Y_DRSZ_B, 0), facing_yaw(-0.5, 0.87), 2, 1.4, BC)
    # orange marker posts on both sides of the detection lines
    mb = MB("drs_posts")
    for (xc, y, sgn) in ((XB, Y_DRS_B, 1), (XA, Y_DRS_A, -1)):
        for la in (-(HW + 1.6), HW + 1.6):
            q = V((xc + la, y, 0)); h = 1.4 if xc > 0 else 1.0; r = 0.14 if xc > 0 else 0.1
            mb.box(q.x - r * 1.6, q.y - r * 1.6, -0.02, q.x + r * 1.6, q.y + r * 1.6, 0.06, M["black"])
            mb.cyl(q, q + V((0, 0, h)), r, M["orange"], 16, r1=r * 0.8); mb.cyl(q + V((0, 0, h * 0.55)), q + V((0, 0, h * 0.72)), r * 0.9 + 0.005, M["white"], 16, r1=r * 0.86 + 0.005)
            mb.sphere(q + V((0, 0, h)), r * 0.8, M["orange"], 16, 6, sc=(1, 1, 0.5))
    mb.done(BC)
    return BC

def build_gantry(M):
    """start / finish gantry over B at Y_FIN: two pillars on the walls, a truss beam with the five red light pods,
    a chequered banner on both faces, and a timing tower on the outer pillar"""
    GC = bk.collection("gantry"); mb = MB("gantry")
    xi, xo = XB + LAT_IN - 0.25, XB + lat_out(SEG[2] - Y_FIN) + 0.25; y = Y_FIN
    st, dk = M["gantry"], M["frame_dark"]
    for x in (xi, xo): mb.box(x - 0.45, y - 0.45, 1.0, x + 0.45, y + 0.45, 8.6, st)
    mb.box(xi - 0.45, y - 0.6, 6.6, xo + 0.45, y + 0.6, 8.4, dk)
    cq = M["checker"]
    for sy in (-1, 1):
        yy = y + sy * 0.62; pts = [(xi + 0.45, yy, 6.7), (xo - 0.45, yy, 6.7), (xo - 0.45, yy, 8.3), (xi + 0.45, yy, 8.3)]
        mb.face(pts if sy > 0 else pts[::-1], cq, uvs=[(0, 0), (1, 0), (1, 1), (0, 1)] if sy > 0 else [(0, 1), (1, 1), (1, 0), (0, 0)])
    # light pods: 5 columns x 2 red lamps, hung under the beam over the track centre
    for i in range(5):
        x = XB - 2.4 + i * 1.2
        mb.box(x - 0.42, y + 0.05, 5.0, x + 0.42, y + 0.55, 6.6, dk)
        for j in range(2):
            for k in range(2): mb.cyl((x - 0.18 + k * 0.36, y + 0.56, 5.35 + j * 0.42), (x - 0.18 + k * 0.36, y + 0.62, 5.35 + j * 0.42), 0.14, M["redlamp"], 16)
        mb.box(x - 0.42, y + 0.55, 6.05, x + 0.42, y + 0.75, 6.12, dk)
    # timing tower on the outer pillar
    mb.box(xo - 0.6, y - 0.1, 8.6, xo + 0.6, y + 0.5, 14.0, dk)
    mb.face([(xo - 0.5, y + 0.51, 8.8), (xo + 0.5, y + 0.51, 8.8), (xo + 0.5, y + 0.51, 13.8), (xo - 0.5, y + 0.51, 13.8)], M["pylon"], uvs=[(0, 0), (1, 0), (1, 1), (0, 1)])
    mb.done(GC)
    return GC

# ================================================================= paddock: pit lane, garages, pit wall stands, motorhomes, pylon
def build_paddock(M, rs):
    PC = bk.collection("paddock")
    y0, y1 = PIT
    xw = XB + LAT_IN                        # inner wall face (pit wall) x
    xl0, xl1 = xw - 8.6, xw - 0.6           # pit lane
    pl = MB("pitlane"); pl.face([(xl0, y1, 0.0), (xl1, y1, 0.0), (xl1, y0, 0.0), (xl0, y0, 0.0)], M["asphalt_pit"]); pl.done(PC)
    lines = MB("pit_lines")
    lines.face([(xl0 + 3.2, y1, 0.004), (xl0 + 3.35, y1, 0.004), (xl0 + 3.35, y0, 0.004), (xl0 + 3.2, y0, 0.004)], M["paint_w"])
    for y in np.arange(y1 + 6, y0 - 4, 9.0): lines.face([(xl0 + 0.2, y, 0.004), (xl0 + 3.0, y, 0.004), (xl0 + 3.0, y + 0.12, 0.004), (xl0 + 0.2, y + 0.12, 0.004)], M["paint_y"])
    lines.done(PC)
    # paddock ground (light asphalt) between the inner walls
    pg = MB("paddock_ground"); xa_in = XA - LAT_IN
    pg.face([(xa_in + 0.5, Y_S + 40, -0.02), (xl0, Y_S + 40, -0.02), (xl0, -40, -0.02), (xa_in + 0.5, -40, -0.02)], M["asphalt_pad"]); pg.done(PC)
    # pit building: open garages facing the pit lane (east) with lit, team-coloured interiors; offices behind; a glass
    # hospitality floor with coloured fins above; roof terrace with parasols
    gb = MB("pit_building"); bx0, bx1 = xl0 - 13.0, xl0; by0, by1 = -248.0, -420.0; gd = 7.5          # garage depth
    door_cols = [M[k] for k in ("tc_yellow", "tc_purple", "tc_red", "tc_blue", "tc_green", "tc_orange", "tc_teal", "tc_pink", "tc_white", "tc_navy")]
    gb.box(bx0, by1, 0, bx1 - gd, by0, 4.8, M["building"])                                                   # offices block
    gb.box(bx1 - gd, by1, 4.3, bx1, by0, 4.8, M["building"])                                                 # garage ceiling slab
    ng = int((by0 - by1) / 17.0); gw = (by0 - by1) / ng
    for i in range(ng + 1):                                                                                   # dividing walls
        y = by1 + i * gw; gb.box(bx1 - gd, y - 0.2, 0, bx1 + 0.1, y + 0.2, 4.3, M["white"])
    for i in range(ng):
        ya = by1 + i * gw + 0.2; yb = ya + gw - 0.4; dm = door_cols[i % len(door_cols)]
        gb.face([(bx1 - gd + 0.01, ya, 0.0), (bx1 - gd + 0.01, yb, 0.0), (bx1 - gd + 0.01, yb, 4.3), (bx1 - gd + 0.01, ya, 4.3)], dm)          # back wall
        gb.face([(bx1 - gd + 0.02, ya + 1.0, 1.2), (bx1 - gd + 0.02, yb - 1.0, 1.2), (bx1 - gd + 0.02, yb - 1.0, 3.4), (bx1 - gd + 0.02, ya + 1.0, 3.4)], M["screen_img"],
                uvs=[(0.1 + 0.08 * i, 0.125 * (i % 8)), (0.6 + 0.08 * i, 0.125 * (i % 8)), (0.6 + 0.08 * i, 0.125 * (i % 8) + 0.125), (0.1 + 0.08 * i, 0.125 * (i % 8) + 0.125)])
        gb.face([(bx1 - gd, ya, 0.005), (bx1 + 0.1, ya, 0.005), (bx1 + 0.1, yb, 0.005), (bx1 - gd, yb, 0.005)], M["epoxy"])                   # floor
        gb.face([(bx1 - gd, yb, 4.29), (bx1 + 0.1, yb, 4.29), (bx1 + 0.1, ya, 4.29), (bx1 - gd, ya, 4.29)], M["white"])                       # ceiling
        for k in range(3): gb.box(bx1 - gd + 1.0 + k * 2.2, ya + 1.0, 4.2, bx1 - gd + 1.6 + k * 2.2, yb - 1.0, 4.28, M["lamp_strip"])
        for k in range(4):                                                                                    # tyre racks with coloured blankets
            yy = ya + 0.8 + k * 0.75; gb.box(bx1 - gd + 0.3, yy - 0.3, 0, bx1 - gd + 0.9, yy + 0.3, 2.2, M["frame_dark"])
            for j in range(3): gb.cyl((bx1 - gd + 0.6, yy, 0.25 + j * 0.65), (bx1 - gd + 0.6, yy, 0.75 + j * 0.65), 0.29, dm if j % 2 == 0 else M["black"], 12)
        gb.rbox((bx1 - 3.0, yb - 1.5, 0.55), (1.6, 0.7, 1.1), dm, 0.06); gb.box(bx1 - 3.8, yb - 1.9, 1.1, bx1 - 2.2, yb - 1.1, 1.13, M["galv"])  # toolbox trolley
        gb.box(bx1 - 2.0, ya + 0.6, 0, bx1 - 1.9, ya + 0.7, 1.8, M["galv"]); gb.box(bx1 - 2.05, ya + 0.2, 1.4, bx1 - 1.95, ya + 1.1, 1.95, M["screen"])
        gb.box(bx1 + 0.02, ya, 4.3, bx1 + 0.3, yb, 4.8, dm)                                                  # fascia in team colour
        gb.face([(bx1 + 0.31, ya + 2.0, 4.35), (bx1 + 0.31, yb - 2.0, 4.35), (bx1 + 0.31, yb - 2.0, 4.75), (bx1 + 0.31, ya + 2.0, 4.75)], M["white"])
    gb.box(bx0 - 0.5, by1 - 0.5, 4.8, bx1 + 1.6, by0 + 0.5, 5.15, M["white"])                                   # canopy slab over the pit lane edge
    gb.box(bx0 + 0.3, by1, 5.15, bx1 - 0.6, by0, 8.4, M["glass_refl"])                                         # glass hospitality floor
    for k, y in enumerate(np.arange(by1 + 1.5, by0, 3.0)):                                                     # coloured vertical fins
        gb.box(bx1 - 0.6, y - 0.12, 5.15, bx1 - 0.2, y + 0.12, 8.4, door_cols[(k // 2) % len(door_cols)])
    gb.box(bx0, by1 - 0.3, 8.4, bx1 + 0.8, by0 + 0.3, 8.8, M["tc_navy"])
    gb.box(bx1 + 0.4, by1 + 8, 8.8, bx1 + 0.8, by0 - 8, 9.9, M["white"])                                        # terrace balustrade
    gb.box(bx0 - 0.3, by1 + 10, 8.8, bx1, by0 - 10, 8.85, M["terrace"])
    for y in np.arange(by1 + 12, by0 - 10, 8.0):                                                                # roof-terrace parasols
        gb.cyl((bx0 + 5, y, 8.85), (bx0 + 5, y, 10.9), 0.05, M["white"], 5); gb.cyl((bx0 + 5, y, 10.9), (bx0 + 5, y, 10.5), 2.4, door_cols[int(-y) % 10], 12, r1=0.05)
    gb.done(PC)
    # pit wall team stands: raised platforms with screens and canopies along the wall, on the pit lane side
    sw = MB("pitwall_stands")
    for i, y in enumerate(np.arange(-262.0, -412.0, -15.0)):
        dm = door_cols[i % len(door_cols)]; x0 = xw - 0.55
        sw.box(x0 - 2.0, y - 2.6, 0, x0, y + 2.6, 1.0, M["frame_dark"]); sw.box(x0 - 2.0, y - 2.6, 1.0, x0, y + 2.6, 1.1, dm)
        for k in range(4): sw.rbox((x0 - 1.2, y - 1.8 + k * 1.2, 1.5), (0.5, 0.5, 0.8), M["seat_dark"], 0.06)
        sw.box(x0 - 0.35, y - 2.5, 1.1, x0 - 0.05, y + 2.5, 2.2, M["frame_dark"]); sw.box(x0 - 0.36, y - 2.3, 1.4, x0 - 0.34, y + 2.3, 2.0, M["screen"])
        for (a, b) in ((y - 2.5, y + 2.5),):
            for yy in (a, b): sw.cyl((x0 - 1.9, yy, 1.1), (x0 - 1.9, yy, 3.6), 0.05, M["galv"], 6); sw.cyl((x0 - 0.1, yy, 1.1), (x0 - 0.1, yy, 3.4), 0.05, M["galv"], 6)
        sw.face([(x0 - 2.3, y - 2.7, 3.65), (x0 + 0.3, y - 2.7, 3.35), (x0 + 0.3, y + 2.7, 3.35), (x0 - 2.3, y + 2.7, 3.65)], dm)
        sw.face([(x0 - 2.3, y + 2.7, 3.64), (x0 + 0.3, y + 2.7, 3.34), (x0 + 0.3, y - 2.7, 3.34), (x0 - 2.3, y - 2.7, 3.64)], dm)
    sw.done(PC)
    # motorhomes (two / three storeys, bright, glass bands, awnings) + containers + hospitality tents
    mh = MB("motorhomes"); cols = ["tc_yellow", "tc_purple", "tc_red", "tc_blue", "tc_green", "tc_orange", "tc_teal", "tc_pink"]
    xm0 = xa_in + 1.5; xm1 = bx0 - 2.5
    y = -235.0; i = 0
    while y > -440:
        L = rs.uniform(16, 22); fl = rs.choice([2, 3]); dm = M[cols[i % len(cols)]]; xx1 = min(xm1, xm0 + 12)
        for f in range(fl):
            z = f * 3.2; mb_w = 0.0 if f == 0 else 0.6
            mh.box(xm0 + mb_w, y - L, z, xx1 - mb_w, y, z + 2.2, dm); mh.box(xm0 + mb_w - 0.05, y - L + 0.3, z + 2.2, xx1 - mb_w + 0.05, y - 0.3, z + 3.2, M["glass"])
        mh.box(xm0, y - L, fl * 3.2, xx1, y, fl * 3.2 + 0.3, M["white"])
        mh.face([(xx1, y - L + 1, 2.9), (xx1, y - 1, 2.9), (xx1 + 3.0, y - 1, 2.5), (xx1 + 3.0, y - L + 1, 2.5)][::-1], dm)
        y -= L + rs.uniform(4, 7); i += 1
    for k in range(14):                                                                                  # containers stacked near the south end
        x = xm0 + (k % 2) * 2.5; yy = -455 - (k // 4) * 6.5; z = ((k // 2) % 2) * 2.6
        mh.box(x, yy - 6.0, z, x + 2.4, yy, z + 2.55, M[cols[(k * 3) % len(cols)]])
    mh.done(PC)
    # timing pylon: tall double-sided display in the paddock, visible over the pit building
    py = MB("pylon"); px, pyy = bx0 - 1.3, -300.0
    py.box(px - 0.6, pyy - 1.6, 0, px + 0.6, pyy + 1.6, 26.0, M["frame_dark"])
    for sx in (-1, 1):
        x = px + sx * 0.61; pts = [(x, pyy - 1.4, 2.0), (x, pyy + 1.4, 2.0), (x, pyy + 1.4, 25.0), (x, pyy - 1.4, 25.0)]
        py.face(pts if sx > 0 else pts[::-1], M["pylon"], uvs=[(0, 0), (1, 0), (1, 1), (0, 1)] if sx > 0 else [(1, 0), (0, 0), (0, 1), (1, 1)][::-1][::-1])
    py.box(px - 0.8, pyy - 1.8, 26.0, px + 0.8, pyy + 1.8, 26.4, M["tc_red"])
    py.done(PC)
    return PC

# ================================================================= screens, towers, marshal posts, flags, arches, tents, ferris wheel
def screen(name, M, p, yaw, w=9.0, h=5.0, z0=6.0, C=None):
    mb = MB(name); mb.box(-w / 2 - 0.3, -0.6, z0 - 0.3, w / 2 + 0.3, 0.0, z0 + h + 0.3, M["frame_dark"])
    mb.face([(-w / 2, 0.01, z0), (w / 2, 0.01, z0), (w / 2, 0.01, z0 + h), (-w / 2, 0.01, z0 + h)], M["screen_img"], uvs=[(0, 0.5), (1, 0.5), (1, 0.75), (0, 0.75)])
    for x in (-w / 4, w / 4): mb.box(x - 0.25, -0.55, 0, x + 0.25, -0.05, z0 - 0.3, M["galv"])
    ob = mb.done(C); ob.location = p; ob.rotation_euler = (0, 0, yaw); return ob

def arch(name, M, p, yaw, span, C, h=None):
    """inflatable arch: a fat tube on a semicircle-ish arc, alternating coloured segments"""
    mb = MB(name); h = h or span * 0.55; segs = 24; cols = [M["tc_red"], M["white"], M["tc_yellow"], M["tc_blue"]]
    pts = [V((-span / 2 * math.cos(math.pi * i / segs), 0, h * math.sin(math.pi * i / segs))) for i in range(segs + 1)]
    for i in range(segs):
        mb.tube([pts[i], pts[i + 1]], 0.9, cols[(i // 3) % 4], 14)
        mb.sphere(pts[i + 1], 0.9, cols[(i // 3) % 4], 14, 8)
    for e in (-1, 1): mb.cyl((e * span / 2, 0, -0.1), (e * span / 2, 0, 0.6), 1.1, M["frame_dark"], 14)
    ob = mb.done(C); ob.location = p; ob.rotation_euler = (0, 0, yaw); return ob

def ferris(name, M, p, C, r=22.0):
    mb = MB(name); hub = V((0, 0, r + 4))
    for k in range(24):
        a = 2 * math.pi * k / 24; q = hub + V((r * math.cos(a), 0, r * math.sin(a)))
        mb.cyl(hub, q, 0.08, M["white"], 5); mb.rbox(q + V((0, 0, -1.4)), (1.8, 1.6, 1.8), M[["tc_red", "tc_yellow", "tc_blue", "tc_green", "tc_pink", "tc_orange"][k % 6]], 0.3)
    for off in (-0.6, 0.6): mb.tube([hub + V((r * math.cos(a), off, r * math.sin(a))) for a in np.linspace(0, 2 * math.pi, 73)], 0.18, M["white"], 8)
    for sx in (-1, 1): mb.cyl(hub + V((0, -1.5, 0)), V((sx * 8, -1.5, 0)), 0.4, M["frame"], 8); mb.cyl(hub + V((0, 1.5, 0)), V((sx * 8, 1.5, 0)), 0.4, M["frame"], 8)
    ob = mb.done(C); ob.location = p; ob.rotation_euler = (0, 0, 0.5); return ob

def tents(name, M, centres, C, rs, smin=4.0, smax=7.0):
    mb = MB(name); cols = ["tc_red", "tc_yellow", "tc_blue", "tc_green", "tc_pink", "tc_orange", "tc_purple", "tc_teal"]
    for (x, y) in centres:
        s = rs.uniform(smin, smax); c = M[cols[rs.randint(len(cols))]]
        mb.box(x - s, y - s, 0, x + s, y + s, 2.6, M["tent_w"])
        mb.face([(x - s - 0.2, y - s - 0.2, 2.6), (x + s + 0.2, y - s - 0.2, 2.6), (x, y, 2.6 + s * 0.55)], c); mb.face([(x + s + 0.2, y - s - 0.2, 2.6), (x + s + 0.2, y + s + 0.2, 2.6), (x, y, 2.6 + s * 0.55)], c)
        mb.face([(x + s + 0.2, y + s + 0.2, 2.6), (x - s - 0.2, y + s + 0.2, 2.6), (x, y, 2.6 + s * 0.55)], c); mb.face([(x - s - 0.2, y + s + 0.2, 2.6), (x - s - 0.2, y - s - 0.2, 2.6), (x, y, 2.6 + s * 0.55)], c)
    return mb.done(C)

def flagpoles(name, M, pts, C, rs, h=8.0):
    mb = MB(name)
    for (x, y, z) in pts:
        q = V((x, y, z)); mb.cyl(q, q + V((0, 0, h)), 0.06, M["galv"], 6)
        cell = rs.randint(16); u0c, v0c = (cell % 4) * 0.25, 1 - (cell // 4 + 1) * 0.25; d = V((math.cos(rs.uniform(0, 1) + 0.3), math.sin(0.3), 0)).normalized()
        G = []; UV = []
        for i in range(6):
            t = i / 5; qq = q + V((0, 0, h - 0.1)) + d * (2.6 * t) + d.cross(V((0, 0, 1))) * (0.25 * math.sin(t * 5 + x))
            G.append([qq + V((0, 0, -1.4 - 0.1 * t)), qq]); UV.append([(u0c + 0.25 * t, v0c), (u0c + 0.25 * t, v0c + 0.25)])
        mb.grid(G, M["flags_pole"], UV)
    return mb.done(C)

def build_scenery(M, rs):
    SC = bk.collection("trackside")
    # marshal posts every ~120 m behind the outer wall (and on the inner side of A)
    for k, s in enumerate(np.arange(60.0, LTOT, 120.0)):
        p, t, seg = path(s); n = left(t); lo = lat_out(s)
        if seg in (1, 3): continue
        q = p + n * (lo + 2.4); ob = CP.marshal_post(f"marshal{k}", M, SC); ob.location = (q.x, q.y, 0.0)
        ob.rotation_euler = (0, 0, math.atan2(n.y, n.x) + math.pi / 2)
    # lattice TV / light towers
    for k, (x, y, h) in enumerate([(XB + 16, -150, 26), (XA - 16, -240, 24), (70, 60, 28), (-74, 40, 26), (XB + 16, -520, 24), (XA - 16, -470, 24), (0, -600, 30), (XB + 50, -330, 30)]):
        ob = CP.lattice_tower(f"tower{k}", M, SC, h); ob.location = (x, y, 0); ob.rotation_euler = (0, 0, math.atan2(-x, 0.1) if abs(x) > 1 else 0)
    # big screens
    screen("screen_B", M, (XB + LAT_IN - 14.0, -470.0, 0), facing_yaw(0.55, 0.83), 10, 5.6, 6.5, SC)
    screen("screen_N", M, (0.0, 8.0, 0), facing_yaw(0, -1), 9, 5, 5.5, SC)
    screen("screen_A", M, (XA - 26.0, -230.0, 0), facing_yaw(1, 0.3), 9, 5, 7.0, SC)
    screen("screen_GB", M, (XB + 34.0, -175.0, 0), facing_yaw(-0.6, -0.8), 10, 5.6, 9.0, SC)
    # inflatable arches: over straight A, and at the paddock entrance
    arch("arch_A", M, (XA, -205.0, 0), 0.0, W + 2 * VERGE_OUT + 6.0, SC, 11.0)
    arch("arch_paddock", M, (0.0, -150.0, 0), 0.0, 12.0, SC, 7.0)
    # flags behind the walls
    pts = []
    for s in np.arange(10.0, LTOT, 26.0):
        p, t, seg = path(s); n = left(t); q = p + n * (lat_out(s) + 1.2)
        if XB + 5 < q.x < XB + 20 and Y_GB[1] < q.y < Y_GB[0]: continue
        pts.append((q.x, q.y, 0.0))
    flagpoles("trackflags", M, pts, SC, rs, 7.5)
    tents("tents", M, [(rs.uniform(110, 170) * (1 if i % 2 else -1), rs.uniform(-650, 80), ) for i in range(26)], SC, rs)
    ferris("ferris", M, (150.0, 70.0, 0.0), SC)
    # U-turn infield: hospitality tents, a helipad, palms (handled in vegetation), service trucks
    tents("tents_infield", M, [(-11.0, -26.0), (0.0, -27.0), (11.0, -26.0), (-10.0, -12.0), (10.0, -12.0)], SC, rs, 2.6, 3.4)
    hp = MB("helipad"); hp.cyl((0, 2.0, 0.0), (0, 2.0, 0.05), 7.5, M["paint_w"], 40); hp.cyl((0, 2.0, 0.05), (0, 2.0, 0.07), 6.8, M["tc_navy"], 40)
    hp.box(-2.2, 0.0, 0.07, -1.4, 4.0, 0.09, M["paint_y"]); hp.box(1.4, 0.0, 0.07, 2.2, 4.0, 0.09, M["paint_y"]); hp.box(-1.4, 1.6, 0.07, 1.4, 2.4, 0.09, M["paint_y"])
    hp.done(SC)
    tr = MB("trucks")
    for k, (x, y, c) in enumerate([(-15.5, -470.0, "tc_red"), (-15.5, -490.0, "tc_blue"), (-15.5, -510.0, "tc_yellow"), (-15.5, -530.0, "tc_purple"), (-15.5, -550.0, "tc_green")]):
        tr.box(x - 1.3, y - 13.6, 1.1, x + 1.3, y, 4.0, M[c]); tr.box(x - 1.25, y + 0.3, 0.6, x + 1.25, y + 2.6, 3.6, M["white"]); tr.box(x - 1.2, y + 2.55, 2.2, x + 1.2, y + 2.62, 3.3, M["glass"])
        for yy in (y - 12, y - 10.6, y - 9.2, y + 1.6):
            for sx in (-1, 1): tr.cyl((x + sx * 1.0, yy, 0.5), (x + sx * 1.3, yy, 0.5), 0.5, M["black"], 14)
    tr.done(SC)
    # cones / extinguishers at the pit lane ends and the run-off
    cp = proto_coll("p_cone", [CP.cone_proto("cone", M)])
    cpos = [(XB + LAT_IN - 1.2 + 0.0 * k, -200.0 - 1.0 * k, 0.0) for k in range(6)] + [(XB + LAT_IN - 1.2, -470.0 + 1.0 * k, 0.0) for k in range(6)]
    for s in np.arange(SEG[1] - 30, SEG[1] + LT + 30, 9.0):
        p, t, seg = path(s); q = p + left(t) * (lat_out(s) - 2.2)
        if lat_out(s) > LAT_OUT + 3: cpos.append((q.x, q.y, 0.03))
    scatter("cones", cp, cpos, np.zeros(len(cpos), int), [(0, 0, rs.uniform(0, 6)) for _ in cpos], None, None, SC)
    return SC

# ================================================================= town, vegetation, far boats
def town(M, bvh, rs):
    TC = bk.collection("town")
    facs = [haze(image_facade(f"ci_facade_m{v}", CT.facade_png(v)), 3500.0) for v in range(3)]
    Mh = dict(M); Mh["roof"] = M["roof_tile"]; Mh["eave"] = M["eave"]; Mh["plaster_w"] = M["plaster_w"]; Mh["terrace"] = M["terrace"]; Mh["tank"] = M["tank"]
    for k in ("awn_r", "awn_g", "awn_y", "awn_b"): Mh[k] = M[k]
    protos = []; spec = []
    for Wd in (6.0, 8.0, 10.5):
        for fl in (2, 3, 4):
            for roof in ("hip", "flat"):
                for fv in range(3):
                    Mh["facade"] = facs[fv]; protos.append(CP.house_proto(f"house_{Wd}_{fl}_{roof}_{fv}", Wd, 9.0, fl, roof, Mh, TC, rs)); spec.append((Wd, fl, roof))
    pc = proto_coll("p_house", protos)
    tints = ["#f4a0b0", "#e9b04a", "#f8d64a", "#de7a4e", "#46c8c0", "#f6f1e6", "#f6f1e6", "#8cc4f2", "#f79a74", "#f2c6d8", "#ffe08a", "#e86a5a", "#9ed27a"]
    pos, pid, rot, tint, uvo, rooft = [], [], [], [], [], []
    tries = 0
    while len(pos) < 3400 and tries < 90000:
        tries += 1
        x = rs.uniform(-100, 1900); y = rs.uniform(-2000, 1300)
        if rs.rand() > float(town_w(x, y)) * 0.9 + (0.03 if stadium_d(x, y) > FLAT + 150 and x > coast_x(y) + 150 else 0.0): continue
        Wd = rs.choice([6.0, 8.0, 10.5]); fl = rs.choice([2, 3, 3, 4]); roof = rs.choice(["hip", "hip", "flat"])
        ks = [i for i, s_ in enumerate(spec) if s_ == (Wd, fl, roof)]; k = ks[rs.randint(len(ks))]
        yaw = math.atan2(-(0 - x), (-350 - y)) + math.pi + rs.uniform(-0.3, 0.3)                 # front faces the circuit
        z = min(ground(bvh, x, y), ground(bvh, x + 4 * math.cos(yaw), y + 4 * math.sin(yaw))) - 0.3
        if z < 0.5: continue
        pos.append((x, y, z)); pid.append(k); rot.append((0, 0, yaw)); tint.append(hexc(tints[rs.randint(len(tints))])[:3]); uvo.append(rs.randint(4) * 0.25); rooft.append((1.0 - 0.25 * rs.rand(),) * 3)
    scatter("town_houses", pc, pos, pid, rot, None, {"tint": tint, "uvo": uvo, "rooft": rooft}, TC)
    print("houses", len(pos))
    return TC

def image_facade(name, path):
    m, nt, out = newmat(name); uv = nn(nt, "ShaderNodeUVMap")
    off = nn(nt, "ShaderNodeCombineXYZ"); nt.links.new(attr(nt, "uvo", "Fac", True), off.inputs[0])
    ad = nt.nodes.new("ShaderNodeVectorMath"); ad.operation = "ADD"; nt.links.new(uv.outputs[0], ad.inputs[0]); nt.links.new(off.outputs[0], ad.inputs[1])
    tx = img(nt, path, ad.outputs[0]); tx.image.alpha_mode = "CHANNEL_PACKED"
    wall = mixc(nt, 1.0, tx.outputs["Color"], attr(nt, "tint", "Color", True), "MULTIPLY")
    c = mixc(nt, tx.outputs["Alpha"], tx.outputs["Color"], wall)
    b = principled(nt, c, 0.8, Specular_IOR_Level=0.35); nt.links.new(b.outputs[0], out.inputs["Surface"]); return m

def vegetation(M, bvh, rs):
    VC = bk.collection("vegetation")
    Mv = dict(M)
    pines = [CP.pine_proto(f"pine{k}", Mv, rs, rs.uniform(11, 15), rs.uniform(5.5, 7.5)) for k in range(4)]
    cyps = [CP.cypress_proto(f"cyp{k}", Mv, rs, rs.uniform(9, 13)) for k in range(2)]
    shrubs = [CP.shrub_proto(f"shrub{k}", Mv, rs, rs.uniform(1.2, 2.0), M["shrub"]) for k in range(3)]
    palms = [CP.palm_proto(f"palm{k}", Mv, rs, rs.uniform(8, 11)) for k in range(2)]
    pc = proto_coll("p_tree", pines + cyps + shrubs + palms)
    pos, pid, rot, scl, tint = [], [], [], [], []
    greens = [(0.045, 0.15, 0.03), (0.03, 0.10, 0.025), (0.07, 0.19, 0.035), (0.05, 0.17, 0.05), (0.09, 0.18, 0.03)]
    def add(x, y, kind, s=1.0, zmin=-1.0):
        z = ground(bvh, x, y)
        if z < zmin: return
        k = {"pine": rs.randint(4), "cyp": 4 + rs.randint(2), "shrub": 6 + rs.randint(3), "palm": 9 + rs.randint(2)}[kind]
        pos.append((x, y, z - 0.2)); pid.append(k); rot.append((0, 0, rs.uniform(0, 6.283))); ss = s * rs.uniform(0.8, 1.25); scl.append((ss, ss, ss * rs.uniform(0.9, 1.1)))
        tint.append(greens[rs.randint(5)] if kind != "palm" else (0.10, 0.30, 0.05))
    def free(x, y):
        """keep trees off the circuit structures"""
        if abs(x) < 125 and Y_S - 110 < y < 115: return False
        return True
    for _ in range(30000):
        x = rs.uniform(-1300, 2600); y = rs.uniform(-2600, 1900)
        if not free(x, y) or x < coast_x(y) + 30: continue
        if rs.rand() < float(town_w(x, y)) * 0.9: continue
        d = float(stadium_d(x, y)); f = float(forest(x, y))
        if d < FLAT + 40: f = 0.15
        if rs.rand() > 0.05 + 0.95 * f: continue
        add(x, y, "pine" if rs.rand() < 0.8 else "cyp", 1.0 + 0.3 * (d > 900))
    for _ in range(4000):
        x = rs.uniform(-1000, 1600); y = rs.uniform(-1800, 1100)
        if not free(x, y) or x < coast_x(y) + 20: continue
        add(x, y, "shrub", rs.uniform(0.8, 1.8))
    # palms and cypresses behind the grandstands and around the grounds (seen over the stands)
    for y in np.arange(-190, -470, -11.0): add(XB + 112 + rs.uniform(-3, 3), y, "palm", 1.2); add(XB + 120 + rs.uniform(-3, 3), y + 5, "pine", 1.0)
    for y in np.arange(-290, -430, -10.0): add(XA - 85 + rs.uniform(-3, 3), y, "palm", 1.1)
    for a in np.linspace(0.2, math.pi - 0.2, 16): add(108 * math.cos(a), 108 * math.sin(a), "palm", 1.2); add(118 * math.cos(a + 0.1), 118 * math.sin(a + 0.1), "cyp", 1.1)
    for a in np.linspace(-0.2, -math.pi + 0.2, 14): add(100 * math.cos(a), Y_S + 100 * math.sin(a), "palm", 1.2); add(112 * math.cos(a), Y_S + 112 * math.sin(a), "pine", 1.0)
    for (x, y) in ((-15, -38), (15, -38), (-16, 2), (16, 2), (-6, 13), (6, 13), (0, -18)): add(x, y, "palm", 1.0)
    for y in np.arange(-480, -690, -14.0): add(XB + 40 + rs.uniform(0, 10), y, rs.choice(["pine", "cyp"]), 1.0); add(XA - 40 - rs.uniform(0, 10), y, rs.choice(["pine", "palm"]), 1.0)
    for y in np.arange(-30, -190, -13.0): add(XB + 42 + rs.uniform(0, 8), y, rs.choice(["pine", "palm", "cyp"]), 1.0)
    for y in np.arange(-30, -290, -13.0): add(XA - 42 - rs.uniform(0, 8), y, rs.choice(["pine", "palm", "cyp"]), 1.0)
    scatter("trees", pc, pos, pid, rot, scl, {"tint": tint}, VC)
    print("trees", len(pos))
    return VC

def far_boats(M, rs):
    FC = bk.collection("far_boats")
    for k in range(12):
        y = rs.uniform(-2500, 1500); x = coast_x(y) - rs.uniform(250, 2500)
        mb = MB(f"farboat{k}"); hull = M["boat_w"] if k % 3 else M["tc_blue"]
        mb.rbox((0, 0, 0.4), (2.6, 10, 1.4), hull, 0.4); mb.rbox((0, -1, 1.6), (1.8, 4, 1.0), M["white"], 0.2)
        if k % 2: mb.face([(0, 1.0, 1.2), (0, -3.5, 1.4), (0, 1.0, 13.0)], M["sail"]); mb.cyl((0, 1.0, 1.0), (0, 1.0, 13.5), 0.08, M["galv"], 5)
        ob = mb.done(FC); ob.location = (x, y, -1.2); ob.rotation_euler = (0, 0, rs.uniform(0, 6.3))
    return FC

# ================================================================= materials table
def mats():
    M = {}
    M["asphalt"] = asphalt_mat("ci_asphalt", True)
    M["asphalt_pit"] = asphalt_mat("ci_asphalt_pit", False, 1.05)
    M["asphalt_pad"] = asphalt_mat("ci_asphalt_pad", False, 1.35)
    M["runoff"] = runoff_mat("ci_runoff"); M["grass"] = grass_mat("ci_grass"); M["gravel"] = gravel_mat("ci_gravel")
    M["kerb"] = kerb_mat("ci_kerb"); M["wall"] = wall_mat("ci_wall"); M["fence"] = fence_mat("ci_fence"); M["belt"] = belt_mat("ci_belt")
    M["galv"] = Ph("ci_galv", "#b8bec6", rough=0.35, metal=1.0, noise=0.1, bump=0.0)
    M["steel"] = M["galv"]; M["lattice"] = Ph("ci_lattice", "#e8e8ec", rough=0.4, metal=0.6, noise=0.05, bump=0.0)
    M["tyre"] = Ph("ci_tyre", "#141416", rough=0.7, noise=0.1, nscale=20, bump=0.2, bscale=60)
    M["concrete"] = Ph("ci_concrete", "#cfcac0", rough=0.85, noise=0.15, nscale=2, bump=0.15, bscale=8)
    M["seat"] = seat_mat("ci_seat")
    M["roof"] = Ph("ci_roof", "#f4f2ee", rough=0.5, noise=0.05, bump=0.0)
    M["frame"] = Ph("ci_frame", "#1a5ae0", rough=0.35, metal=0.5, noise=0.05, bump=0.0)
    M["lime"] = Ph("ci_lime", "#98e610", rough=0.35, metal=0.3, noise=0.04, bump=0.0, coat=0.3)
    M["frame_dark"] = Ph("ci_framedk", "#1c1e24", rough=0.45, noise=0.05, bump=0.0)
    M["gantry"] = Ph("ci_gantry", "#e0141e", rough=0.35, noise=0.05, bump=0.0, coat=0.3)
    M["orange"] = Ph("ci_orange", "#ff5a00", rough=0.4, noise=0.05, bump=0.0); M["cone"] = M["orange"]
    M["white"] = Ph("ci_white", "#f4f2ec", rough=0.5, noise=0.04, bump=0.0)
    M["black"] = Ph("ci_black", "#121214", rough=0.5, noise=0.04, bump=0.0)
    M["red"] = Ph("ci_red", "#d81e1e", rough=0.4, noise=0.04, bump=0.0)
    M["glass"] = Ph("ci_glass", "#14283a", rough=0.05, noise=0.05, bump=0.0, spec=0.8)
    M["grating"] = Ph("ci_grating", "#5a6068", rough=0.6, metal=0.7, noise=0.2, nscale=40, bump=0.4, bscale=80)
    M["screen"] = Ph("ci_screen", "#1a2a44", rough=0.1, noise=0.0, bump=0.0, emis="#3a7ad8", emis_s=1.0)
    M["seat_dark"] = Ph("ci_seatdk", "#22252c", rough=0.6, noise=0.05, bump=0.0)
    M["lamp"] = Ph("ci_lamp", "#f4f4f0", rough=0.2, noise=0.0, bump=0.0, emis="#fff6e0", emis_s=0.5)
    M["light_g"] = Ph("ci_lightg", "#20ff60", rough=0.2, emis="#20ff60", emis_s=2.0)
    M["redlamp"] = Ph("ci_redlamp", "#3a0404", rough=0.08, noise=0.0, bump=0.0, emis="#ff1a10", emis_s=0.25)
    M["paint_w"] = Ph("ci_paintw", "#eeeeea", rough=0.5, noise=0.1, bump=0.0); M["paint_y"] = Ph("ci_painty", "#ffd000", rough=0.5, noise=0.1, bump=0.0)
    for k, c in (("flag_y", "#ffd400"), ("flag_b", "#1846d8"), ("flag_r", "#e0141e"), ("flag_g", "#18b040"), ("flag_k", "#121212")):
        M[k] = Ph("ci_" + k, c, rough=0.7, noise=0.05, bump=0.0)
    for k, c in (("tc_yellow", "#ffd400"), ("tc_purple", "#7a1fd6"), ("tc_red", "#e0141e"), ("tc_blue", "#1a5ae0"), ("tc_green", "#18a848"), ("tc_orange", "#ff6a10"),
                 ("tc_teal", "#00a8b4"), ("tc_pink", "#ff3a8a"), ("tc_white", "#f2f2ee"), ("tc_navy", "#14286a")):
        M[k] = Ph("ci_" + k, c, rough=0.3, noise=0.04, bump=0.0, coat=0.3)
    M["building"] = Ph("ci_building", "#e8e6e0", rough=0.6, noise=0.06, bump=0.0)
    M["epoxy"] = Ph("ci_epoxy", "#9aa2ae", rough=0.25, noise=0.08, bump=0.0, coat=0.4)
    M["lamp_strip"] = Ph("ci_lampstrip", "#ffffff", rough=0.2, noise=0.0, bump=0.0, emis="#fff8ee", emis_s=6.0)
    M["glass_refl"] = Ph("ci_glassrefl", "#2a4a66", rough=0.03, metal=0.6, noise=0.05, bump=0.0, spec=0.9)
    M["garage_in"] = Ph("ci_garagein", "#2a2c32", rough=0.6, noise=0.1, bump=0.0, emis="#ffffff", emis_s=0.08)
    M["terrace"] = Ph("ci_terrace", "#c9a888", rough=0.9, noise=0.15, bump=0.0)
    M["tent_w"] = Ph("ci_tentw", "#f6f4f0", rough=0.8, noise=0.05, bump=0.0)
    M["checker"] = checker_mat("ci_checker")
    M["pylon"] = image_mat("ci_pylon", CT.pylon_png(), 0.3, emis=1.2)
    M["screen_img"] = image_mat("ci_screenimg", CT.ads_png(), 0.2, emis=1.0)
    fl = image_mat("ci_flagsm", CT.flags_png(), 0.7, D=4000.0); fl.use_backface_culling = False
    M["flags_pole"] = fl; M["banner"] = fl
    M["boat_w"] = Ph("ci_boatw", "#f4f2ec", rough=0.3, D=9000.0); M["sail"] = Ph("ci_sail", "#f8f6f0", rough=0.6, D=9000.0)
    # crowd (instancer attributes)
    M["shirt"] = tinted("ci_shirt", 0.75, "tint", 0.1, 2500.0, 8.0)
    M["skin"] = tinted("ci_skin", 0.55, "skin", 0.0, 2500.0)
    M["hair"] = tinted("ci_hair", 0.6, "hair", 0.0, 2500.0)
    M["pants"] = tinted("ci_pants", 0.8, "pants", 0.0, 2500.0)
    M["tint2"] = tinted("ci_tint2", 0.5, "tint2", 0.0, 2500.0)
    M["pole"] = M["black"]
    M["flag"] = fan_flag_mat("ci_fanflag")
    # town / vegetation (from the bay set)
    M["roof_tile"] = roof_mat("ci_rooftile"); M["eave"] = Ph("ci_eave", "#efe8da", rough=0.8, noise=0.1, bump=0.0)
    M["plaster_w"] = Ph("ci_plw", "#f4f0e6", rough=0.85, noise=0.08, bump=0.0); M["tank"] = Ph("ci_tank", "#2a2c30", rough=0.4, noise=0.05, bump=0.0)
    for k, c in (("awn_r", "#e0262a"), ("awn_g", "#18a050"), ("awn_y", "#ffcc1a"), ("awn_b", "#1d58d0")): M[k] = Ph("ci_" + k, c, rough=0.8, noise=0.1, bump=0.0)
    M["pinebark"] = Ph("ci_pinebark", "#6a4a32", rough=0.9, noise=0.3, bump=0.3)
    M["pineleaf"] = [tinted("ci_pineleaf", 0.8, "tint", 0.25, 3500.0, 1.2, 0.8)]
    M["cypress"] = tinted("ci_cypress", 0.8, "tint", 0.22, 3500.0, 2.0, 0.8)
    M["shrub"] = tinted("ci_shrub", 0.85, "tint", 0.25, 3500.0, 2.5, 0.6)
    M["palmbark"] = Ph("ci_palmbark", "#8a6a48", rough=0.9, noise=0.3, bump=0.4, bscale=10)
    M["palmleaf"] = tinted("ci_palmleaf", 0.6, "tint", 0.1, 3500.0)
    return M

def checker_mat(name, n=(24, 3)):
    m, nt, out = newmat(name); uv = nn(nt, "ShaderNodeUVMap"); sp = nn(nt, "ShaderNodeSeparateXYZ"); nt.links.new(uv.outputs[0], sp.inputs[0])
    k = math_(nt, "MODULO", math_(nt, "ADD", math_(nt, "FLOOR", math_(nt, "MULTIPLY", sp.outputs[0], n[0])), math_(nt, "FLOOR", math_(nt, "MULTIPLY", sp.outputs[1], n[1]))), 2.0)
    b = principled(nt, mixc(nt, k, "#101012", "#f6f6f2"), 0.6); nt.links.new(b.outputs[0], out.inputs["Surface"]); return haze(m, 5000.0, 0.6)

def fan_flag_mat(name):
    m, nt, out = newmat(name); uv = nn(nt, "ShaderNodeUVMap"); u = attr(nt, "uvo", "Fac", True)
    cx = math_(nt, "MULTIPLY", math_(nt, "MODULO", u, 4.0), 0.25); cy = math_(nt, "MULTIPLY", math_(nt, "FLOOR", math_(nt, "DIVIDE", u, 4.0)), 0.25)
    off = nn(nt, "ShaderNodeCombineXYZ"); nt.links.new(cx, off.inputs[0]); nt.links.new(cy, off.inputs[1])
    ad = nt.nodes.new("ShaderNodeVectorMath"); ad.operation = "ADD"; nt.links.new(uv.outputs[0], ad.inputs[0]); nt.links.new(off.outputs[0], ad.inputs[1])
    tx = img(nt, CT.flags_png(), ad.outputs[0])
    b = principled(nt, tx.outputs["Color"], 0.7); nt.links.new(b.outputs[0], out.inputs["Surface"]); m.use_backface_culling = False
    return haze(m, 2500.0)

def roof_mat(name):
    m, nt, out = newmat(name); tc = nn(nt, "ShaderNodeTexCoord")
    nz = nn(nt, "ShaderNodeTexNoise", i_Scale=0.5, i_Detail=3); nt.links.new(tc.outputs["Object"], nz.inputs["Vector"])
    c = mixc(nt, mrange(nt, nz.outputs["Fac"], 0.35, 0.65), "#c8582a", "#9a3e22")
    c = mixc(nt, 1.0, c, attr(nt, "rooft", "Color", True), "MULTIPLY")
    b = principled(nt, c, 0.75); nt.links.new(b.outputs[0], out.inputs["Surface"]); return haze(m, 3500.0)

# ================================================================= build
def build(quick=False):
    sc = bk.reset(); bk.setup_render(sc, samples=6)
    protos = bpy.data.collections.new("protos")
    rs = np.random.RandomState(11); random.seed(11)
    M = mats(); light(sc); print("mats", round(time.time() - T0, 1))
    LC = bk.collection("land")
    ter, bvh = terrain(LC, terrain_mat("ci_terrain")); sea(LC, sea_mat("ci_sea")); print("terrain", round(time.time() - T0, 1))
    build_track(M); print("track", round(time.time() - T0, 1))
    build_barriers(M); print("barriers", round(time.time() - T0, 1))
    build_boards(M); build_gantry(M); build_paddock(M, rs); print("paddock", round(time.time() - T0, 1))
    # grandstands: outside B (long, two tiers + roof), outside the U-turn (arc), outside A
    xg = XB + LAT_OUT + 4.0
    stand("stand_B", line_frames((xg, Y_GB[0], 0), (xg, Y_GB[1], 0), (1, 0, 0)), M, rs, (14, 12), True, 2.2, 0.92, sec=0.0)
    rN = R + HW + RUNOFF + 4.0
    stand("stand_N", arc_frames((0, 0, 0), rN, math.radians(160), math.radians(20)), M, rs, (12, 8), True, 2.2, 0.88, sec=3.0)
    stand("stand_A", line_frames((XA - LAT_OUT - 4.0, Y_GA[1], 0), (XA - LAT_OUT - 4.0, Y_GA[0], 0), (-1, 0, 0)), M, rs, (12,), False, 2.0, 0.85, sec=7.0)
    stand("stand_S", arc_frames((0, Y_S, 0), rN, math.radians(-160), math.radians(-20)), M, rs, (10,), False, 2.2, 0.8, sec=11.0)
    crowd_instances(M); print("stands", round(time.time() - T0, 1))
    build_scenery(M, rs); print("scenery", round(time.time() - T0, 1))
    if not quick:
        town(M, bvh, rs); print("town", round(time.time() - T0, 1))
        vegetation(M, bvh, rs); print("veg", round(time.time() - T0, 1))
        far_boats(M, rs)
    # the two cars
    CAR.build_car("carL", "#ffd400", "#1e6bff", "#0c0c10", "8", "#101014", "#1e6bff", "#ffd000", (XA, -500.0, 0.0))
    CAR.build_car("carD", "#7a1fd6", "#a8ff1a", "#ff3da8", "5", "#ffffff", "#a8ff1a", "#ff2a2a", (XA, -480.0, 0.0))
    sc.frame_set(1)
    os.makedirs("/home/user/laponia/sets", exist_ok=True)
    out = "/home/user/laponia/sets/circuito.blend"
    bpy.context.preferences.filepaths.save_version = 0
    bpy.ops.wm.save_as_mainfile(filepath=out, compress=True)
    print("SAVED", out, round(time.time() - T0, 1), "s")

if __name__ == "__main__":
    build(quick="--quick" in sys.argv)
