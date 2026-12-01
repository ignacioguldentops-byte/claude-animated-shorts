# The 1993 arena: raised platform + canvas, five variants in their own collections (eight-sided chain-link cage, boxing
# ring, ring in a crocodile moat, electrified cage with barbed wire, death cage hanging from the roof), spot truss,
# ringside, tiered stands full of doodle fans. Z-up metres, cage centre at the origin, mat top at MAT_Z + 0.06.
import bpy, bmesh, math, random, glob, os, sys
import numpy as np
from mathutils import Vector
sys.path.insert(0, "/home/user/ufc")
import bk
from bk import hexc

MAT_Z = 1.0
R = 4.6            # cage circumradius (vertex distance)
FENCE_H = 1.85     # fence top above the mat

def chainlink_png():
    N = 1024; cells = 12; y, x = np.mgrid[0:N, 0:N] / N * cells
    u = (x + y) % 1.0; v = (x - y) % 1.0
    w = 0.055
    d1 = np.minimum(u, 1 - u); d2 = np.minimum(v, 1 - v)
    m = np.clip(1.0 - np.minimum(d1, d2) / w, 0, 1) ** 0.6
    a = (m > 0.25).astype(float)
    shade = 0.10 + 0.08 * m
    return bk.save_png(np.dstack([shade, shade, shade * 1.05, a]), "chainlink")

def canvas_png():
    N = 2048; f = bk.fbm(N, N, 7, seed=3, base=3); g = bk.fbm(N, N, 5, seed=9, base=12); h = bk.fbm(N, N, 4, seed=21, base=40)
    base = np.array([0.80, 0.78, 0.73])
    stain = np.clip((f - 0.5) * 2.6, 0, 1)[..., None] * np.array([0.10, 0.12, 0.14])
    scuff = np.clip((g - 0.6) * 4.0, 0, 1)[..., None] * np.array([0.09, 0.09, 0.09])
    weave = (h[..., None] - 0.5) * 0.06
    yy, xx = np.mgrid[0:N, 0:N] / N - 0.5; r = np.hypot(xx, yy); ang = np.arctan2(yy, xx)
    k = np.pi / 8; oct_r = r * np.cos(((ang + k) % (2 * k)) - k) / math.cos(k)
    band = ((oct_r > 0.43) & (oct_r < 0.485)).astype(float)[..., None]
    col = base - stain - scuff + weave
    col = col * (1 - band) + band * (np.array([0.05, 0.09, 0.20]) * (0.9 + 0.2 * f[..., None]))
    ring = (np.abs(r - 0.14) < 0.006).astype(float)[..., None] * 0.6
    col = col * (1 - ring) + ring * np.array([0.08, 0.12, 0.25])
    return bk.save_png(np.clip(col, 0, 1), "canvas")

def oct_pts(r, z, rot=math.pi / 8):
    return [(r * math.cos(rot + i * math.pi / 4), r * math.sin(rot + i * math.pi / 4), z) for i in range(8)]

def M():
    """shared materials (created once)"""
    if "foampad" in bpy.data.materials:
        return {k: bpy.data.materials[n] for k, n in [("vinyl", "vinyl"), ("foam", "foampad"), ("steel", "steel"), ("dsteel", "darksteel"), ("fence", "chainlink")]}
    return dict(
        vinyl=bk.pbr("vinyl", "#0d0d10", rough=0.38, noise=0.2, bump=0.05, bscale=60, coat=0.3),
        foam=bk.pbr("foampad", "#121216", rough=0.55, noise=0.25, bump=0.12, bscale=25),
        steel=bk.pbr("steel", "#8c9096", rough=0.32, metal=1.0, noise=0.15, bump=0.02),
        dsteel=bk.pbr("darksteel", "#26282c", rough=0.45, metal=0.9, noise=0.2),
        fence=bk.imgmat("chainlink", chainlink_png(), rough=0.35, metal=0.2, alpha=True, spec=0.6))

def cage(C, z0, prefix="", parts=None):
    """posts + pads + rails + chain-link panels of the octagon, bottom at z0. Returns (posts[i], panels[i]) object lists."""
    m = M(); vt = oct_pts(R, z0); posts, panels = [], []
    for i, (x, y, z) in enumerate(vt):
        g = [bk.cyl(f"{prefix}post{i}", (x, y, z), (x, y, z + FENCE_H + 0.05), 0.045, m["dsteel"], 16),
             bk.cyl(f"{prefix}pad{i}", (x, y, z + 0.06), (x, y, z + FENCE_H - 0.1), 0.115, m["foam"], 24),
             bk.cyl(f"{prefix}padcap{i}", (x, y, z + FENCE_H - 0.1), (x, y, z + FENCE_H + 0.02), 0.09, m["foam"], 24)]
        for o in g: bk.move(o, C)
        posts.append(g)
    for i in range(8):
        (ax, ay, _), (bx, by, _) = vt[i], vt[(i + 1) % 8]
        g = [bk.cyl(f"{prefix}toprail{i}", (ax, ay, z0 + FENCE_H), (bx, by, z0 + FENCE_H), 0.07, m["foam"], 16),
             bk.cyl(f"{prefix}botrail{i}", (ax, ay, z0 + 0.08), (bx, by, z0 + 0.08), 0.03, m["dsteel"], 12)]
        mx, my = (ax + bx) / 2, (ay + by) / 2; L = math.hypot(bx - ax, by - ay); ang = math.atan2(by - ay, bx - ax)
        p = bk.plane(f"{prefix}fence{i}", L - 0.12, FENCE_H - 0.12, (mx, my, z0 + FENCE_H / 2), (math.pi / 2, 0, ang), m["fence"])
        me = p.data; uvl = me.uv_layers.active.data
        for li, lp in enumerate(me.loops):
            co = me.vertices[lp.vertex_index].co
            uvl[li].uv = (math.hypot(co.x - ax, co.y - ay) / 0.6, (co.z - z0) / 0.6)
        g.append(p)
        for o in g: bk.move(o, C)
        panels.append(g)
    return posts, panels

def build(sc):
    random.seed(4)
    m = M()
    CC = bk.collection("a_common"); Ccage = bk.collection("a_cage"); Cring = bk.collection("a_ring"); Cmoat = bk.collection("a_moat")
    Cbarb = bk.collection("a_barbed"); Cdc = bk.collection("a_deathcage"); Cside = bk.collection("a_ringside")
    m_canvas = bk.imgmat("canvas", canvas_png(), rough=0.85, bump=0.04)
    m_floor = bk.pbr("floor", "#16171b", rough=0.22, noise=0.35, nscale=2.0, bump=0.03, coat=0.3)
    m_conc = bk.pbr("concrete", "#3a3835", rough=0.85, noise=0.3, nscale=3.0, bump=0.25, bscale=30)
    m_wall = bk.pbr("barrier", "#1c222c", rough=0.45, noise=0.15, coat=0.2)
    m_seatA = bk.pbr("seatA", "#24407a", rough=0.4, noise=0.15, coat=0.4)
    m_seatB = bk.pbr("seatB", "#7a2630", rough=0.4, noise=0.15, coat=0.4)
    # ------------- platform + mat
    bm = bmesh.new(); top = [bm.verts.new(p) for p in oct_pts(R + 0.35, MAT_Z)]; bot = [bm.verts.new(p) for p in oct_pts(R + 0.35, 0.0)]
    bm.faces.new(top)
    for i in range(8): bm.faces.new([bot[i], bot[(i + 1) % 8], top[(i + 1) % 8], top[i]])
    bk.move(bk.obj_from_bm("platform", bm, m["vinyl"]), CC)
    bm = bmesh.new(); vs = [bm.verts.new(p) for p in oct_pts(R + 0.3, MAT_Z + 0.06)]; f = bm.faces.new(vs); uv = bm.loops.layers.uv.new()
    for l in f.loops: l[uv].uv = ((l.vert.co.x / (2 * (R + 0.3))) + 0.5, (l.vert.co.y / (2 * (R + 0.3))) + 0.5)
    bk.move(bk.obj_from_bm("mat", bm, m_canvas), CC)
    pts = oct_pts(R + 0.3, MAT_Z + 0.03)
    for i in range(8): bk.move(bk.cyl(f"apron{i}", pts[i], pts[(i + 1) % 8], 0.06, m["vinyl"], 12), CC)
    for k in range(3): bk.move(bk.box(f"step{k}", R + 0.4 + k * 0.35, -0.8, 0, R + 0.75 + k * 0.35, 0.8, MAT_Z * (3 - k) / 3, m["vinyl"], bevel=0.02), CC)
    # ------------- variants
    cage(Ccage, MAT_Z)
    # ring: 4 corner posts + 3 ropes
    s = 3.4; cs = [(s, s), (-s, s), (-s, -s), (s, -s)]
    m_rope = bk.pbr("rope", "#b8282e", rough=0.5, noise=0.1); m_rope2 = bk.pbr("ropeW", "#e2dfd8", rough=0.5)
    for i, (x, y) in enumerate(cs):
        bk.move(bk.cyl(f"rpost{i}", (x, y, MAT_Z), (x, y, MAT_Z + 1.45), 0.06, m["steel"], 16), Cring)
        bk.move(bk.cyl(f"rpad{i}", (x, y, MAT_Z + 0.35), (x, y, MAT_Z + 1.4), 0.1, m_seatB if i % 2 else m_seatA, 12), Cring)
    for i in range(4):
        (ax, ay), (bx, by) = cs[i], cs[(i + 1) % 4]
        for k, h in enumerate((0.45, 0.85, 1.25)):
            bk.move(bk.cyl(f"rope{i}_{k}", (ax, ay, MAT_Z + h), (bx, by, MAT_Z + h), 0.025, m_rope if k == 1 else m_rope2, 10), Cring)
    # moat: dark green water annulus with ripples, stone kerbs
    m_water = water_mat()
    bm = bmesh.new(); n = 96
    inn = [bm.verts.new(((R + 0.36) * math.cos(t), (R + 0.36) * math.sin(t), 0.12)) for t in np.linspace(0, 2 * math.pi, n, endpoint=False)]
    out = [bm.verts.new((7.9 * math.cos(t), 7.9 * math.sin(t), 0.12)) for t in np.linspace(0, 2 * math.pi, n, endpoint=False)]
    for i in range(n): bm.faces.new([inn[i], inn[(i + 1) % n], out[(i + 1) % n], out[i]])
    bk.move(bk.obj_from_bm("water", bm, m_water), Cmoat)
    for i, ang in enumerate((-2.0, -1.57, -1.1, 0.9, 2.6)):
        ld = bpy.data.lights.new(f"moatspot{i}", "SPOT"); ld.energy = 1800; ld.spot_size = math.radians(70); ld.spot_blend = 0.6; ld.color = (0.75, 0.95, 0.85)
        ob = bpy.data.objects.new(f"moatspot{i}", ld); Cmoat.objects.link(ob); ob.location = (6.4 * math.cos(ang), 6.4 * math.sin(ang), 6.5)
        ob.rotation_mode = "QUATERNION"; ob.rotation_quaternion = (Vector((6.4 * math.cos(ang), 6.4 * math.sin(ang), 0.1)) - ob.location).to_track_quat("-Z", "Y")
    m_stone = bk.pbr("kerb", "#7c776c", rough=0.8, noise=0.35, nscale=5, bump=0.4, bscale=14)
    for i in range(32):
        a0 = i / 32 * 2 * math.pi; o = bk.box(f"kerb{i}", -0.2, -0.82, 0, 0.2, 0.82, 0.34, m_stone, bevel=0.03)
        o.location = (8.1 * math.cos(a0), 8.1 * math.sin(a0), 0); o.rotation_euler = (0, 0, a0); bk.move(o, Cmoat)
    # barbed wire: a helix coil round the top rail + extra strands
    m_barb = bk.pbr("barb", "#9aa0a6", rough=0.3, metal=1.0)
    vt = oct_pts(R, MAT_Z)
    for i in range(8):
        a, b = Vector(vt[i]) + Vector((0, 0, FENCE_H + 0.18)), Vector(vt[(i + 1) % 8]) + Vector((0, 0, FENCE_H + 0.18))
        d = (b - a); L = d.length; t = d.normalized(); nrm = Vector((0, 0, 1)); bi = t.cross(nrm)
        crv = bpy.data.curves.new(f"barb{i}", "CURVE"); crv.dimensions = "3D"; crv.bevel_depth = 0.006; crv.bevel_resolution = 2
        sp = crv.splines.new("POLY"); N = int(L / 0.03); sp.points.add(N)
        for j in range(N + 1):
            u = j / N; ang = u * L / 0.14 * 2 * math.pi
            p = a + d * u + nrm * 0.17 * math.cos(ang) + bi * 0.17 * math.sin(ang)
            sp.points[j].co = (p.x, p.y, p.z, 1)
        ob = bpy.data.objects.new(f"barb{i}", crv); ob.data.materials.append(m_barb); Cbarb.objects.link(ob)
        for k, h in enumerate((0.45, 1.0)):
            crv2 = bpy.data.curves.new(f"barbw{i}{k}", "CURVE"); crv2.dimensions = "3D"; crv2.bevel_depth = 0.004
            sp = crv2.splines.new("POLY"); N2 = int(L / 0.12); sp.points.add(N2)
            out_ = Vector((vt[i][0], vt[i][1], 0)).normalized() * 0.0
            for j in range(N2 + 1):
                u = j / N2; p = Vector(vt[i]) + (Vector(vt[(i + 1) % 8]) - Vector(vt[i])) * u + Vector((0, 0, h)) - t.cross(Vector((0, 0, 1))) * 0.05
                if j % 2: p = p + Vector((0, 0, 0.03))
                sp.points[j].co = (p.x, p.y, p.z, 1)
            ob = bpy.data.objects.new(f"barbw{i}{k}", crv2); ob.data.materials.append(m_barb); Cbarb.objects.link(ob)
    # warning lamps on two posts (glow blue, flicker driven by lights)
    for i in (2, 6):
        x, y, z = vt[i]; bk.move(bk.cyl(f"wlamp{i}", (x, y, z + FENCE_H + 0.05), (x, y, z + FENCE_H + 0.2), 0.07, bk.emit("wlampglow", "#7fc8ff", 8), 16), Cbarb)
    # death cage: heavy square bar cage with chains, parented to an empty moved by props.deathcage
    m_iron = bk.pbr("iron", "#2b2724", rough=0.6, metal=0.8, noise=0.4, nscale=8, bump=0.3, bscale=50, base2="#4a3020")
    emp = bpy.data.objects.new("deathcage", None); Cdc.objects.link(emp); emp.location = (0, 0, MAT_Z)
    hs_, hh = 3.5, 3.0
    obs = []
    for (ax, ay, bx, by) in [(-hs_, -hs_, hs_, -hs_), (hs_, -hs_, hs_, hs_), (hs_, hs_, -hs_, hs_), (-hs_, hs_, -hs_, -hs_)]:
        n_ = 14
        for j in range(n_):
            u = j / n_; x, y = ax + (bx - ax) * u, ay + (by - ay) * u
            obs.append(bk.cyl("dcbar", (x, y, 0), (x, y, hh), 0.035, m_iron, 8))
        for h in (0.05, hh * 0.5, hh):
            obs.append(bk.cyl("dcrail", (ax, ay, h), (bx, by, h), 0.06, m_iron, 8))
    for x in np.linspace(-hs_, hs_, 8):
        obs.append(bk.cyl("dcroof", (x, -hs_, hh), (x, hs_, hh), 0.05, m_iron, 8))
    # chains: stacks of links (tori) from the corners up to the roof
    for (x, y) in [(-hs_, -hs_), (hs_, -hs_), (hs_, hs_), (-hs_, hs_)]:
        for j in range(60):
            bpy.ops.mesh.primitive_torus_add(major_radius=0.07, minor_radius=0.016, major_segments=12, minor_segments=6, location=(x * 0.8, y * 0.8, hh + 0.1 + j * 0.12), rotation=(math.pi / 2, 0, (j % 2) * math.pi / 2))
            o = bpy.context.object; o.data.materials.append(m_iron); obs.append(o)
    dc = bk.join(obs, "dcage")
    bk.move(dc, Cdc); dc.parent = emp
    # ------------- arena floor, barrier, ringside
    bk.move(bk.plane("floor", 90, 90, (0, 0, 0), mat=m_floor), CC)
    for i in range(16):
        a0 = i / 16 * 2 * math.pi; rr = 8.6
        o = bk.box(f"barrier{i}", -rr * math.sin(math.pi / 16) - 0.01, -0.06, 0, rr * math.sin(math.pi / 16) + 0.01, 0.06, 1.15, m_wall, bevel=0.01)
        o.location = (rr * math.cos(a0 + math.pi / 16), rr * math.sin(a0 + math.pi / 16), 0); o.rotation_euler = (0, 0, a0 + math.pi / 16 + math.pi / 2); bk.move(o, CC)
    m_cloth = bk.pbr("cloth", "#1d2a4a", rough=0.9, bump=0.2, bscale=80)
    for ang in (math.pi * 0.72, math.pi * 1.28, math.pi * 0.25):
        cx, cy = 6.9 * math.cos(ang), 6.9 * math.sin(ang)
        o = bk.box("judgetable", -0.4, -1.0, 0, 0.4, 1.0, 0.76, m_cloth, bevel=0.01); o.location = (cx, cy, 0); o.rotation_euler = (0, 0, ang); bk.move(o, Cside)
        for k in (-0.5, 0.5):
            o = bk.box("monitor", -0.18, -0.2, 0.76, 0.18, 0.2, 1.05, bk.pbr("crt", "#d8d2c4", rough=0.5), bevel=0.02)
            o.location = (cx + 0.1 * math.cos(ang) - k * math.sin(ang), cy + 0.1 * math.sin(ang) + k * math.cos(ang), 0); o.rotation_euler = (0, 0, ang); bk.move(o, Cside)
    # TV camera on a tripod
    cam_m = bk.pbr("tvcam", "#2a2b30", rough=0.4, metal=0.3)
    for ang in (math.pi * 1.62, math.pi * 0.9):
        cx, cy = 7.6 * math.cos(ang), 7.6 * math.sin(ang)
        for k in range(3):
            a = k * 2 * math.pi / 3; bk.move(bk.cyl("leg", (cx + 0.4 * math.cos(a), cy + 0.4 * math.sin(a), 0), (cx, cy, 1.5), 0.02, m["dsteel"], 6), Cside)
        o = bk.box("tvbody", -0.35, -0.15, 1.5, 0.35, 0.15, 1.85, cam_m, bevel=0.03); o.location.x += cx; o.location.y += cy; o.rotation_euler = (0, 0, ang + math.pi / 2); bk.move(o, Cside)
    # ------------- stands
    cmesh, cmats, crowd = crowd_stands(CC, m_conc, m_seatA, m_seatB)
    upper_bowl(CC, m, m_conc, m_seatA, m_seatB, cmesh, cmats, crowd)
    # ------------- roof, truss, scoreboard, lights
    bk.move(bk.plane("roof", 120, 120, (0, 0, 26), mat=bk.pbr("roofm", "#232a36", rough=0.8, noise=0.25, nscale=1.5, bump=0.2, bscale=6, detail=3)), CC)
    tz = 9.5; ts = 4.2
    for (ax, ay, bx, by) in [(-ts, -ts, ts, -ts), (ts, -ts, ts, ts), (ts, ts, -ts, ts), (-ts, ts, -ts, -ts)]:
        for dz in (0, 0.45):
            for d in (-0.22, 0.22):
                o = bk.cyl("truss", (ax + (d if ax == bx else 0), ay + (0 if ax == bx else d), tz + dz), (bx + (d if ax == bx else 0), by + (0 if ax == bx else d), tz + dz), 0.025, m["steel"], 8)
                bk.move(o, CC)
        for j in range(12):
            u = j / 12; x, y = ax + (bx - ax) * u, ay + (by - ay) * u
            bk.move(bk.cyl("trussx", (x, y, tz), (x, y, tz + 0.45), 0.015, m["steel"], 6), CC)
    for (x, y) in [(ts, ts), (-ts, ts), (ts, -ts), (-ts, -ts)]: bk.move(bk.cyl("hang", (x, y, tz + 0.45), (x, y, 26), 0.02, m["dsteel"], 6), CC)
    sb = bk.box("scoreboard", -1.6, -1.6, 13.0, 1.6, 1.6, 15.2, bk.pbr("sbm", "#141418", rough=0.4), bevel=0.04); bk.move(sb, CC)
    for i, ang in enumerate((0, math.pi / 2, math.pi, 3 * math.pi / 2)):
        bk.move(bk.plane("sbscreen", 2.6, 1.5, (1.62 * math.cos(ang), 1.62 * math.sin(ang), 14.1), (math.pi / 2, 0, ang + math.pi / 2), bk.emit(f"sbglow{i}", "#3a5c9c", 2.2)), CC)
    L = bk.collection("lights")
    for i in range(8):
        a = i * math.pi / 4 + math.pi / 8; x, y = ts * math.cos(a) * 1.1, ts * math.sin(a) * 1.1
        ld = bpy.data.lights.new(f"spot{i}", "SPOT"); ld.energy = 3400; ld.spot_size = math.radians(58); ld.spot_blend = 0.45; ld.shadow_soft_size = 0.25
        ld.color = (1.0, 0.93, 0.84)
        ob = bpy.data.objects.new(f"spot{i}", ld); L.objects.link(ob); ob.location = (x, y, tz - 0.1)
        d = Vector((-x * 0.25, -y * 0.25, MAT_Z)) - ob.location; ob.rotation_mode = "QUATERNION"; ob.rotation_quaternion = d.to_track_quat("-Z", "Y")
        bk.move(bk.cyl(f"can{i}", ob.location + d.normalized() * -0.25, ob.location + d.normalized() * 0.15, 0.16, m["dsteel"], 16), CC)
        lens = bk.cyl(f"lens{i}", ob.location + d.normalized() * 0.15, ob.location + d.normalized() * 0.17, 0.13, bk.emit("lensglow", "#fff2dc", 40.0), 16); bk.move(lens, CC)
    ld = bpy.data.lights.new("ringsideL", "AREA"); ld.energy = 2500; ld.size = 7; ld.color = (1.0, 0.92, 0.85)
    ob = bpy.data.objects.new("ringsideL", ld); L.objects.link(ob); ob.location = (-1.0, -7.2, 7.0)
    ld = bpy.data.lights.new("house", "AREA"); ld.energy = 30000; ld.size = 60; ld.color = (0.55, 0.65, 1.0)
    ob = bpy.data.objects.new("house", ld); L.objects.link(ob); ob.location = (0, 0, 24)
    for mm in bpy.data.materials:
        if "glow" in mm.name:
            try: mm.cycles.emission_sampling = "NONE"
            except Exception: pass
    w = bpy.data.worlds.new("arena"); sc.world = w
    try: w.use_nodes = True
    except Exception: pass
    bg = w.node_tree.nodes.get("Background")
    if bg: bg.inputs[0].default_value = (0.004, 0.005, 0.008, 1)

def water_mat():
    m, nt, out = bk._nodes("water")
    bs = nt.nodes.new("ShaderNodeBsdfPrincipled"); bs.inputs["Base Color"].default_value = hexc("#0e1f18"); bs.inputs["Roughness"].default_value = 0.06
    bs.inputs["Specular IOR Level"].default_value = 0.6
    tc = nt.nodes.new("ShaderNodeTexCoord"); n = nt.nodes.new("ShaderNodeTexNoise"); n.name = "ripple"; n.noise_dimensions = "4D"
    n.inputs["Scale"].default_value = 1.6; n.inputs["Detail"].default_value = 3
    bk._link(nt, tc.outputs["Object"], n.inputs["Vector"])
    bp = nt.nodes.new("ShaderNodeBump"); bp.inputs["Strength"].default_value = 0.35; bp.inputs["Distance"].default_value = 0.05
    bk._link(nt, n.outputs["Fac"], bp.inputs["Height"]); bk._link(nt, bp.outputs["Normal"], bs.inputs["Normal"])
    bk._link(nt, bs.outputs["BSDF"], out.inputs["Surface"])
    return m

def crowd_stands(CC, m_conc, m_seatA, m_seatB):
    rows = 16; r0 = 10.0
    crowd_files = sorted(glob.glob("/home/user/ufc/cards/crowd/f*_0.png"))
    cmesh = bk.card_mesh("crowdcard")
    cmats = [bk.card_mat(fp, emit_k=0.12, lit_k=0.75) for fp in crowd_files]
    cmesh.materials.append(cmats[0])
    crowd = bk.collection("crowd")
    seat = bk.join([bk.box("seat", -0.22, -0.2, 0, 0.22, 0.2, 0.45, m_seatA, bevel=0.03), bk.box("seatback", -0.22, 0.14, 0.45, 0.22, 0.2, 0.85, m_seatA, bevel=0.03)], "seat0")
    meA = seat.data; meB = meA.copy(); meB.materials[0] = m_seatB
    bpy.data.objects.remove(seat)
    for r in range(rows):
        rad = r0 + r * 0.85; z = 0.6 + r * 0.42
        bm = bmesh.new(); n = 64; ts_ = np.linspace(0, 2 * math.pi, n, endpoint=False)
        inner = [bm.verts.new((rad * math.cos(t), rad * math.sin(t), z)) for t in ts_]
        outer = [bm.verts.new(((rad + 0.85) * math.cos(t), (rad + 0.85) * math.sin(t), z)) for t in ts_]
        innerb = [bm.verts.new((rad * math.cos(t), rad * math.sin(t), z - 0.42)) for t in ts_]
        for i in range(n):
            j = (i + 1) % n; bm.faces.new([inner[i], inner[j], outer[j], outer[i]]); bm.faces.new([innerb[i], innerb[j], inner[j], inner[i]])
        bk.move(bk.obj_from_bm(f"tier{r}", bm, m_conc), CC)
        nseat = int(2 * math.pi * (rad + 0.4) / 0.55)
        for s in range(nseat):
            t = s / nseat * 2 * math.pi + (r % 2) * 0.02
            if abs(((t + math.pi / 4) % (math.pi / 2)) - math.pi / 4) < 0.05: continue
            sx, sy = (rad + 0.45) * math.cos(t), (rad + 0.45) * math.sin(t)
            st = bpy.data.objects.new("seat", meB if (r // 4) % 2 else meA); CC.objects.link(st); st.location = (sx, sy, z); st.rotation_euler = (0, 0, t + math.pi / 2)
            if random.random() < 0.88:
                ob = bpy.data.objects.new("fan", cmesh); crowd.objects.link(ob)
                ob.location = (sx - 0.05 * math.cos(t), sy - 0.05 * math.sin(t), z + 0.02)
                ob.rotation_euler = (0, 0, t + math.pi / 2 + random.uniform(-0.25, 0.25)); ob.scale = (0.9, 0.9, 0.9)
                ob.material_slots[0].link = "OBJECT"; ob.material_slots[0].material = random.choice(cmats)
    return cmesh, cmats, crowd

def ribbon_png():
    """LED ribbon board: colour blocks and chevrons, no text"""
    h, w = 64, 4096; a = np.zeros((h, w, 3)); yy, xx = np.mgrid[0:h, 0:w]
    cols = [(0.9, 0.08, 0.1), (0.95, 0.95, 1.0), (0.1, 0.25, 0.95), (0.95, 0.95, 1.0)]
    seg = w // 16
    for k in range(16):
        c = cols[k % 4]; m_ = (xx >= k * seg) & (xx < (k + 1) * seg)
        chev = (((xx - k * seg) + np.abs(yy - h / 2) * 1.2) % 48) < 26
        for j in range(3): a[..., j] = np.where(m_, c[j] * np.where(chev, 1.0, 0.25), a[..., j])
    a[:3] *= 0.1; a[-3:] *= 0.1
    return bk.save_png(a, "ribbon")

def suites_png():
    """strip of lit hospitality boxes: warm windows with mullions, a few dark ones"""
    h, w = 64, 4096; a = np.zeros((h, w, 3)) + 0.01; rs = np.random.RandomState(7)
    n = 96; cw = w / n
    for k in range(n):
        x0 = int(k * cw + 4); x1 = int((k + 1) * cw - 4); b = rs.choice([0.0, 0.5, 0.8, 1.0, 1.0]); warm = rs.rand() < 0.75
        c = np.array([1.0, 0.78, 0.5]) if warm else np.array([0.55, 0.75, 1.0])
        a[10:54, x0:x1] = c * b
        if b > 0: a[34:54, x0 + 6:x1 - 6:9] *= 0.25   # heads of people in the box
    return bk.save_png(a, "suites")

def ring_strip(name, r0, z0, r1, z1, mat, reps=1.0, n=96):
    bm = bmesh.new(); uv = bm.loops.layers.uv.new(); ts_ = np.linspace(0, 2 * math.pi, n + 1)
    for i in range(n):
        t0, t1 = ts_[i], ts_[i + 1]
        vs = [bm.verts.new((r0 * math.cos(t0), r0 * math.sin(t0), z0)), bm.verts.new((r0 * math.cos(t1), r0 * math.sin(t1), z0)),
              bm.verts.new((r1 * math.cos(t1), r1 * math.sin(t1), z1)), bm.verts.new((r1 * math.cos(t0), r1 * math.sin(t0), z1))]
        f = bm.faces.new(vs)
        for l, (u, v) in zip(f.loops, [(i / n * reps, 0), ((i + 1) / n * reps, 0), ((i + 1) / n * reps, 1), (i / n * reps, 1)]): l[uv].uv = (u, v)
    return bk.obj_from_bm(name, bm, mat)

def upper_bowl(CC, m, m_conc, m_seatA, m_seatB, cmesh, cmats, crowd):
    """everything above the lower bowl: concourse wall with lit vomitories, LED ribbon, upper tier with fans, suites, roof steel and lamps"""
    rw = 23.7; zt = 6.9
    m_cw = bk.pbr("concwall", "#2a3140", rough=0.6, noise=0.2, nscale=1.0, bump=0.1, bscale=8, detail=3)
    m_dark = bk.pbr("fascia", "#12151c", rough=0.4, noise=0.1, detail=3)
    bk.move(ring_strip("walk", rw - 0.1, zt, rw + 0.05, zt, m_conc), CC)
    bk.move(ring_strip("concwall", rw, zt, rw, 9.5, m_cw), CC)
    bk.move(ring_strip("ribbon", rw - 0.04, 9.5, rw - 0.04, 10.3, bk.imgmat("ribbonglow", ribbon_png(), emis_s=2.6, rough=0.3), reps=2), CC)
    bk.move(ring_strip("fascia", rw - 0.02, 10.3, rw - 0.02, 10.75, m_dark), CC)
    bk.move(ring_strip("fasciatop", rw - 0.02, 10.75, 24.1, 10.75, m_dark), CC)
    for k in range(8):      # vomitories: warm lit doorways in the concourse wall, a green exit lamp over each
        t = k * math.pi / 4 + math.pi / 8; c, s_ = math.cos(t), math.sin(t)
        bk.move(bk.plane("vomglow", 2.2, 2.1, ((rw - 0.03) * c, (rw - 0.03) * s_, zt + 1.05), (math.pi / 2, 0, t + math.pi / 2), bk.emit("vomglow", "#ffc98a", 3.0)), CC)
        bk.move(bk.plane("exitglow", 0.7, 0.22, ((rw - 0.05) * c, (rw - 0.05) * s_, zt + 2.35), (math.pi / 2, 0, t + math.pi / 2), bk.emit("exitglow", "#35ff7a", 6.0)), CC)
    seat = bk.join([bk.box("useat", -0.22, -0.2, 0, 0.22, 0.2, 0.45, m_seatA, bevel=0.03), bk.box("useatback", -0.22, 0.14, 0.45, 0.22, 0.2, 0.85, m_seatA, bevel=0.03)], "useat0")
    meA = seat.data; meB = meA.copy(); meB.materials[0] = m_seatB; bpy.data.objects.remove(seat)
    rows = 9
    for r in range(rows):
        rad = 24.1 + r * 0.82; z = 10.75 + (r + 1) * 0.56
        bk.move(ring_strip(f"utread{r}", rad, z, rad + 0.82, z, m_conc), CC)
        bk.move(ring_strip(f"uriser{r}", rad, z - 0.56, rad, z, m_conc), CC)
        nseat = int(2 * math.pi * (rad + 0.4) / 0.6)
        for s in range(nseat):
            t = s / nseat * 2 * math.pi + (r % 2) * 0.012
            if abs(((t + math.pi / 4) % (math.pi / 2)) - math.pi / 4) < 0.035: continue
            sx, sy = (rad + 0.45) * math.cos(t), (rad + 0.45) * math.sin(t)
            st = bpy.data.objects.new("useat", meA if (r // 3) % 2 else meB); CC.objects.link(st); st.location = (sx, sy, z); st.rotation_euler = (0, 0, t + math.pi / 2)
            if random.random() < 0.86:
                ob = bpy.data.objects.new("fan", cmesh); crowd.objects.link(ob)
                ob.location = (sx - 0.05 * math.cos(t), sy - 0.05 * math.sin(t), z + 0.02)
                ob.rotation_euler = (0, 0, t + math.pi / 2 + random.uniform(-0.25, 0.25)); ob.scale = (0.9, 0.9, 0.9)
                ob.material_slots[0].link = "OBJECT"; ob.material_slots[0].material = random.choice(cmats)
    rb = 24.1 + rows * 0.82; zb = 10.75 + rows * 0.56
    bk.move(ring_strip("backwall0", rb, zb, rb, zb + 2.2, m_cw), CC)
    bk.move(ring_strip("suites", rb - 0.03, zb + 2.2, rb - 0.03, zb + 3.5, bk.imgmat("suiteglow", suites_png(), emis_s=2.2, rough=0.2), reps=1), CC)
    bk.move(ring_strip("backwall1", rb, zb + 3.5, rb, 26.0, m_dark), CC)
    # roof steel: radial beams, ring beams, lamps
    zr = 24.7; m_beam = bk.pbr("roofsteel", "#3b424e", rough=0.5, metal=0.6, noise=0.2, detail=3)
    lamp = bk.emit("lampglow", "#fff6e6", 30.0)
    for k in range(16):
        t = k * math.pi / 8; c, s_ = math.cos(t), math.sin(t)
        b = bk.box(f"rbeam{k}", 5.0, -0.14, zr, rb + 0.5, 0.14, zr + 0.7, m_beam); cx = (5.0 + rb + 0.5) / 2; b.location = (cx * c, cx * s_, zr + 0.35); b.rotation_euler = (0, 0, t); bk.move(b, CC)
        for rr in (8.5, 13.5, 18.5, 23.5, 28.5):
            bk.move(bk.cyl("lamp", (rr * c, rr * s_, zr - 0.22), (rr * c, rr * s_, zr - 0.02), 0.3, m["dsteel"], 12), CC)
            bk.move(bk.cyl("lampl", (rr * c, rr * s_, zr - 0.25), (rr * c, rr * s_, zr - 0.22), 0.24, lamp, 12), CC)
    for rr in (5.0, 11.0, 16.0, 21.0, 26.0, 31.0):
        bk.move(ring_strip(f"rring{rr}", rr, zr + 0.1, rr, zr + 0.6, m_beam, n=64), CC)
        bk.move(ring_strip(f"rringb{rr}", rr - 0.12, zr + 0.1, rr + 0.12, zr + 0.1, m_beam, n=64), CC)
    L = bpy.data.collections.get("lights") or bk.collection("lights")
    ld = bpy.data.lights.new("roofup", "AREA"); ld.energy = 26000; ld.size = 46; ld.color = (0.6, 0.72, 1.0)
    ob = bpy.data.objects.new("roofup", ld); L.objects.link(ob); ob.location = (0, 0, 18.5); ob.rotation_euler = (math.pi, 0, 0); ob.visible_camera = False

VARIANTS = {"octagon": ["a_cage", "a_ringside"], "ring": ["a_ring", "a_ringside"], "moat": ["a_ring", "a_moat"],
            "electric": ["a_cage", "a_barbed", "a_ringside"], "descend": ["a_deathcage", "a_ringside"]}
ALLV = ["a_cage", "a_ring", "a_moat", "a_barbed", "a_deathcage", "a_ringside"]
def set_variant(v):
    on = set(VARIANTS.get(v, []))
    for n in ALLV:
        c = bpy.data.collections.get(n)
        if c: c.hide_render = n not in on

if __name__ == "__main__":
    sc = bk.reset(); build(sc); bk.setup_render(sc)
    os.makedirs("/home/user/ufc/sets", exist_ok=True)
    bpy.ops.wm.save_as_mainfile(filepath="/home/user/ufc/sets/arena.blend")
    print("SAVED")
