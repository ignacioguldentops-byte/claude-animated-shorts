# A Los Angeles warehouse, 1993: concrete floor, corrugated walls, steel columns and roof trusses, skylights with sun,
# a half-open roller door, workbench + tools, chain-link rolls, pallets, a CRT TV on a cart, a stool, and the octagon
# being built (wpost0..7 / wpanel0..7 toggled per frame). Z-up metres, octagon centre at the origin.
import bpy, bmesh, math, random, os, sys
import numpy as np
from mathutils import Vector
sys.path.insert(0, "/home/user/ufc")
import bk, arena
from bk import hexc

def concrete_png():
    N = 2048; a = bk.fbm(N, N, 7, seed=31, base=4); b = bk.fbm(N, N, 4, seed=32, base=40); c = bk.fbm(N, N, 6, seed=33, base=2)
    col = np.array([0.46, 0.45, 0.42]) * (0.82 + 0.3 * a[..., None]) * (0.95 + 0.1 * b[..., None])
    stains = np.clip((c - 0.55) * 3, 0, 1)[..., None]; col = col * (1 - 0.35 * stains)
    # saw-cut joints every 512 px
    j = np.zeros((N, N)); j[::512, :] = 1; j[:, ::512] = 1
    from PIL import Image, ImageFilter
    jj = np.array(Image.fromarray((j * 255).astype(np.uint8)).filter(ImageFilter.MaxFilter(3))) / 255
    col = col * (1 - 0.5 * jj[..., None])
    return bk.save_png(np.clip(col, 0, 1), "concretefloor")

def corrugated_mat(name, col):
    m, nt, out = bk._nodes(name)
    bs = nt.nodes.new("ShaderNodeBsdfPrincipled"); bs.inputs["Base Color"].default_value = hexc(col); bs.inputs["Metallic"].default_value = 0.6; bs.inputs["Roughness"].default_value = 0.5
    tc = nt.nodes.new("ShaderNodeTexCoord"); wv = nt.nodes.new("ShaderNodeTexWave"); wv.wave_type = "BANDS"; wv.bands_direction = "X"; wv.wave_profile = "SIN"
    wv.inputs["Scale"].default_value = 1.0; bk._link(nt, tc.outputs["Object"], wv.inputs["Vector"])
    mp = nt.nodes.new("ShaderNodeMapping"); mp.inputs["Scale"].default_value = (8, 8, 8); bk._link(nt, tc.outputs["Object"], mp.inputs["Vector"]); bk._link(nt, mp.outputs["Vector"], wv.inputs["Vector"])
    bp = nt.nodes.new("ShaderNodeBump"); bp.inputs["Strength"].default_value = 0.6; bp.inputs["Distance"].default_value = 0.05
    bk._link(nt, wv.outputs["Fac"], bp.inputs["Height"]); bk._link(nt, bp.outputs["Normal"], bs.inputs["Normal"])
    n = nt.nodes.new("ShaderNodeTexNoise"); n.inputs["Scale"].default_value = 0.8; n.inputs["Detail"].default_value = 3; bk._link(nt, tc.outputs["Object"], n.inputs["Vector"])
    mx = nt.nodes.new("ShaderNodeMix"); mx.data_type = "RGBA"; mx.inputs[6].default_value = hexc(col); mx.inputs[7].default_value = tuple(c * 0.6 for c in hexc(col)[:3]) + (1,)
    bk._link(nt, n.outputs["Fac"], mx.inputs["Factor"]); bk._link(nt, mx.outputs[2], bs.inputs["Base Color"])
    bk._link(nt, bs.outputs["BSDF"], out.inputs["Surface"]); return m


def blueprint_png():
    from PIL import Image, ImageDraw
    im = Image.new("RGB", (512, 384), (38, 72, 140)); d = ImageDraw.Draw(im)
    for x in range(0, 512, 32): d.line([(x, 0), (x, 384)], fill=(58, 95, 165), width=1)
    for y in range(0, 384, 32): d.line([(0, y), (512, y)], fill=(58, 95, 165), width=1)
    d.rectangle([60, 60, 300, 250], outline=(230, 236, 246), width=4); d.line([(60, 155), (300, 155)], fill=(230, 236, 246), width=3)
    d.line([(180, 60), (180, 250)], fill=(230, 236, 246), width=3); d.ellipse([340, 90, 450, 200], outline=(230, 236, 246), width=4)
    for k in range(5): d.line([(330, 240 + k * 20), (470, 240 + k * 20)], fill=(200, 212, 235), width=3)
    d.rectangle([8, 8, 503, 375], outline=(230, 236, 246), width=3)
    pth = "/home/user/ufc/tex/blueprint.png"; im.save(pth); return pth

def dress(C, X0, X1, Y0, Y1, H, m_beam, m_steel, m_wood, m_red, m_yellow, m_black):
    """Set dressing so no wall is an empty plane: block plinth, girts, daylight windows, pallet racks, drums, ladder..."""
    rnd = random.Random(5)
    m_block = bk.pbr("blockwall", "#b9b2a2", rough=0.9, noise=0.3, nscale=5, bump=0.35, bscale=14, base2="#9a9484")
    m_cap = bk.pbr("plinthcap", "#7c7a74", rough=0.7)
    m_girt = bk.pbr("girt", "#6d7880", rough=0.45, metal=0.8, noise=0.2)
    m_frame = bk.pbr("winframe", "#2c3238", rough=0.5, metal=0.6)
    m_pane = bk.emit("winpane", "#cfe2ff", 3.2)
    m_up = bk.pbr("rackup", "#2f5fa8", rough=0.45, metal=0.5, noise=0.2)
    m_or = bk.pbr("rackbeam", "#d9701c", rough=0.45, metal=0.4, noise=0.2)
    m_card = [bk.pbr(f"cardboard{k}", c, rough=0.85, noise=0.3, nscale=10, bump=0.1) for k, c in enumerate(("#b58a56", "#a67c4c", "#c49a66"))]
    m_tape = bk.pbr("boxtape", "#d8c9a0", rough=0.4)
    m_drum = [bk.pbr("drumblue", "#28508c", rough=0.4, metal=0.5, noise=0.25, coat=0.2), bk.pbr("drumred", "#9a2c26", rough=0.4, metal=0.5, noise=0.25, coat=0.2), bk.pbr("drumgreen", "#2f6a4a", rough=0.4, metal=0.5, noise=0.25)]
    m_alu = bk.pbr("ladderalu", "#b8bcc2", rough=0.35, metal=1.0, noise=0.1)
    m_grey = bk.pbr("panelgrey", "#8f959a", rough=0.5, metal=0.5)
    m_white = bk.pbr("clockface", "#efece2", rough=0.5)
    # walls: (axis, const, a0, a1, inward sign) ; openings on the back wall x -3..1
    def wallbox(name, wall, a0, a1, z0, z1, d0, d1, mat):
        # d0..d1 = distance from the wall towards the inside
        if wall == "W": return bk.move(bk.box(name, X0 + d0, a0, z0, X0 + d1, a1, z1, mat), C)
        if wall == "E": return bk.move(bk.box(name, X1 - d1, a0, z0, X1 - d0, a1, z1, mat), C)
        if wall == "S": return bk.move(bk.box(name, a0, Y0 + d0, z0, a1, Y0 + d1, z1, mat), C)
        if wall == "N": return bk.move(bk.box(name, a0, Y1 - d1, z0, a1, Y1 - d0, z1, mat), C)
    spans = {"W": [(Y0, Y1)], "E": [(Y0, Y1)], "S": [(X0, X1)], "N": [(X0, -3.2), (1.2, X1)]}
    for wall, sp in spans.items():
        for (a0, a1) in sp:
            wallbox("plinth", wall, a0, a1, 0, 1.15, 0, 0.07, m_block); wallbox("plinthcap", wall, a0, a1, 1.15, 1.2, 0, 0.1, m_cap)
            wallbox("girt", wall, a0, a1, 2.75, 2.9, 0, 0.1, m_girt)
        full = (Y0, Y1) if wall in "WE" else (X0, X1)
        wallbox("girt", wall, full[0], full[1], 4.85, 5.0, 0, 0.1, m_girt)
        # daylight windows high on the wall
        a = full[0] + 1.0
        while a + 1.7 < full[1] - 0.6:
            wallbox("winpane", wall, a, a + 1.7, 5.3, 6.7, 0.01, 0.03, m_pane)
            for (b0, b1, z0, z1) in [(a - 0.05, a + 1.75, 5.25, 5.31), (a - 0.05, a + 1.75, 6.69, 6.75), (a - 0.05, a + 0.01, 5.25, 6.75), (a + 1.69, a + 1.75, 5.25, 6.75), (a + 0.83, a + 0.87, 5.3, 6.7), (a, a + 1.7, 5.98, 6.02)]:
                wallbox("winframe", wall, b0, b1, z0, z1, 0.0, 0.06, m_frame)
            a += 2.5
    # pallet racks loaded with boxes: along a wall, depth 0.9
    def rack(wall, a0, a1, levels=(0.15, 1.5, 2.85), top=4.0):
        nb = max(1, round((a1 - a0) / 2.4)); bw = (a1 - a0) / nb
        for i in range(nb + 1):
            a = a0 + i * bw
            for d in (0.12, 0.98): wallbox("rackup", wall, a - 0.04, a + 0.04, 0, top, d, d + 0.07, m_up)
            for z in np.arange(0.4, top, 0.8): wallbox("rackbrace", wall, a - 0.015, a + 0.015, z, z + 0.03, 0.12, 1.05, m_up)
        for i in range(nb):
            a = a0 + i * bw
            for z in levels:
                for d in (0.11, 0.99): wallbox("rackbeam", wall, a + 0.04, a + bw - 0.04, z - 0.1, z, d, d + 0.05, m_or)
                wallbox("rackdeck", wall, a + 0.04, a + bw - 0.04, z, z + 0.025, 0.12, 1.04, m_wood)
                # load
                x = a + 0.1
                while x < a + bw - 0.45:
                    w = rnd.uniform(0.35, 0.7); h = rnd.uniform(0.3, 0.75); dd = rnd.uniform(0.45, 0.8)
                    if x + w > a + bw - 0.08: break
                    kind = rnd.random()
                    if kind < 0.72:
                        wallbox("cbox", wall, x, x + w, z + 0.025, z + 0.025 + h, 0.98 - dd, 0.98, rnd.choice(m_card))
                        wallbox("cboxtape", wall, x + w * 0.45, x + w * 0.55, z + 0.03, z + 0.03 + h, 0.975 - dd, 0.985, m_tape)
                        if h < 0.45 and rnd.random() < 0.5:
                            h2 = rnd.uniform(0.2, 0.35); wallbox("cbox", wall, x + 0.04, x + w - 0.06, z + 0.025 + h, z + 0.025 + h + h2, 0.98 - dd + 0.05, 0.95, rnd.choice(m_card))
                    elif kind < 0.86:
                        for k in range(2):
                            r = 0.13; cx = x + r + k * 0.3; dpt = 0.7
                            if wall == "W": p0 = (X0 + dpt, cx, z + 0.025)
                            elif wall == "E": p0 = (X1 - dpt, cx, z + 0.025)
                            elif wall == "S": p0 = (cx, Y0 + dpt, z + 0.025)
                            else: p0 = (cx, Y1 - dpt, z + 0.025)
                            bk.move(bk.cyl("paintcan", p0, (p0[0], p0[1], p0[2] + 0.3), r, rnd.choice([m_steel, m_red, m_yellow]), 20), C)
                        w = 0.62
                    else:
                        wallbox("crate", wall, x, x + w, z + 0.025, z + 0.025 + 0.32, 0.3, 0.95, rnd.choice([m_red, m_yellow, bk.pbr("crateblue", "#2c4f8a", rough=0.5)]))
                    x += w + rnd.uniform(0.05, 0.18)
    rack("W", -10.6, -5.7); rack("W", 3.0, 7.8); rack("N", -10.2, -3.9); rack("N", 4.5, 9.3); rack("E", -1.5, 5.7); rack("S", -9.6, -2.8); rack("S", 2.0, 9.2)
    # oil drums
    def drum(x, y, m, z=0.0):
        bk.move(bk.cyl("drum", (x, y, z), (x, y, z + 0.88), 0.29, m, 28), C)
        for zz in (0.02, 0.3, 0.58, 0.86): bk.move(bk.cyl("drumrib", (x, y, z + zz - 0.015), (x, y, z + zz + 0.015), 0.3, m, 28), C)
    for (x, y, k) in [(2.0, 8.3, 0), (2.65, 8.4, 1), (2.3, 7.75, 0), (3.3, 8.35, 2), (-9.2, 3.1, 0), (-9.25, 2.45, 1), (9.9, -2.6, 0), (9.9, -3.3, 2), (10.2, 6.6, 1)]: drum(x, y, m_drum[k])
    drum(2.32, 8.33, m_drum[1], 0.88)
    # ladder leaning on the left wall, between the rack and the TV corner
    for dy in (-0.22, 0.22): bk.move(bk.cyl("ladderrail", (-9.75, -5.0 + dy, 0.0), (-10.82, -5.0 + dy, 3.6), 0.028, m_alu, 8), C)
    for k in range(11):
        t = (k + 0.7) / 12; bk.move(bk.cyl("ladderrung", (-9.75 - 1.07 * t, -5.22, 3.6 * t), (-9.75 - 1.07 * t, -4.78, 3.6 * t), 0.015, m_alu, 8), C)
    # electrical panel + conduits, wall clock, extinguisher, blueprints (left wall, behind the TV)
    bk.move(bk.box("elpanel", X0 + 0.07, -4.25, 1.45, X0 + 0.25, -3.65, 2.35, m_grey, bevel=0.01), C)
    bk.move(bk.box("elhandle", X0 + 0.25, -3.75, 1.85, X0 + 0.28, -3.71, 2.0, m_black), C)
    for y in (-4.1, -3.95, -3.8): bk.move(bk.cyl("conduit", (X0 + 0.14, y, 2.35), (X0 + 0.14, y, H - 0.1), 0.018, m_steel, 8), C)
    bk.move(bk.cyl("clockrim", (X0 + 0.07, -2.9, 3.45), (X0 + 0.12, -2.9, 3.45), 0.3, m_black, 40), C)
    bk.move(bk.cyl("clockface", (X0 + 0.07, -2.9, 3.45), (X0 + 0.125, -2.9, 3.45), 0.27, m_white, 40), C)
    bk.move(bk.box("clockh", X0 + 0.125, -2.915, 3.45, X0 + 0.135, -2.885, 3.62, m_black), C)
    hh = bk.box("clockm", 0, -0.012, 0, 0.01, 0.012, 0.23, m_black); hh.location = (X0 + 0.127, -2.9, 3.45); hh.rotation_euler = (math.radians(-115), 0, 0); bk.move(hh, C)
    for (x, y) in [(-7.26, -7.0)]:
        bk.move(bk.cyl("exting", (x, y, 0.9), (x, y, 1.42), 0.075, m_red, 16), C); bk.move(bk.cyl("extingtop", (x, y, 1.42), (x, y, 1.5), 0.03, m_black, 10), C)
    m_bp = bk.imgmat("blueprint", blueprint_png(), rough=0.7)
    for (y, z, w) in [(-0.9, 3.5, 1.1), (0.5, 3.45, 0.9)]:
        o = bk.plane("blueprintsheet", w, w * 0.75, (X0 + 0.075, y, z), rot=(math.radians(90), 0, math.radians(90)), mat=m_bp); bk.move(o, C)
    # hand truck with boxes near the TV corner, cardboard pile, a pallet with sacks on the far side
    for k, (x, y, w, h) in enumerate([(-9.45, -5.95, 0.55, 0.45), (-9.4, -5.9, 0.45, 0.35)]):
        z0 = 0.0 if k == 0 else 0.45; bk.move(bk.box("floorbox", x - w / 2, y - w / 2, z0, x + w / 2, y + w / 2, z0 + h, m_card[k], bevel=0.005), C)
    # yellow floor line at the roller door + walkway line
    m_line = bk.pbr("floorline", "#d8b21e", rough=0.6, noise=0.4, nscale=20, bump=0.0, base2="#b8961a")
    bk.move(bk.box("doorline", -3.4, 8.2, 0.0, 1.4, 8.32, 0.003, m_line), C)
    for (x0, x1) in [(-9.6, -6.3), (6.3, 9.6)]: bk.move(bk.box("walkline", x0, 6.9, 0.0, x1, 7.0, 0.003, m_line), C)

def build(sc):
    random.seed(11)
    C = bk.collection("warehouse")
    X0, X1, Y0, Y1, H = -11.0, 11.0, -11.0, 9.0, 7.5
    m_floor = bk.imgmat("concretefloor", concrete_png(), rough=0.55, bump=0.08, spec=0.4)
    m_wall = corrugated_mat("corrugated", "#a3a8ad")
    m_beam = bk.pbr("ibeam", "#3f5a6e", rough=0.45, metal=0.7, noise=0.25, nscale=3, base2="#4a3a30")
    m_steel = bk.pbr("steel", "#8c9096", rough=0.32, metal=1.0, noise=0.15, bump=0.02)
    m_wood = bk.pbr("pallet", "#a8845a", rough=0.75, noise=0.35, nscale=12, bump=0.2, bscale=80, base2="#7a5a3a")
    m_bench = bk.pbr("benchtop", "#6a4a30", rough=0.6, noise=0.3, nscale=6, bump=0.15)
    m_red = bk.pbr("redpaint", "#a8302c", rough=0.4, noise=0.2, coat=0.3)
    m_yellow = bk.pbr("yellowpaint", "#d9a91a", rough=0.45, noise=0.2)
    m_black = bk.pbr("blackplastic", "#18181b", rough=0.4)
    m_beige = bk.pbr("beige", "#d6cfbd", rough=0.45, noise=0.08, bump=0.05)
    # floor (UV in metres / 4)
    fl = bk.plane("floor", X1 - X0, Y1 - Y0, (0, (Y0 + Y1) / 2, 0), mat=m_floor); bk.move(fl, C)
    me = fl.data; uvl = me.uv_layers.active.data
    for li, lp in enumerate(me.loops): co = me.vertices[lp.vertex_index].co; uvl[li].uv = (co.x / 8, co.y / 8)
    # walls (back wall has a roller-door opening x -3..1, z < 3.6)
    T = 0.1
    bk.move(bk.box("wl", X0 - T, Y0, 0, X0, Y1, H, m_wall), C); bk.move(bk.box("wr", X1, Y0, 0, X1 + T, Y1, H, m_wall), C)
    bk.move(bk.box("wf", X0, Y0 - T, 0, X1, Y0, H, m_wall), C)
    bk.move(bk.box("wb1", X0, Y1, 0, -3.0, Y1 + T, H, m_wall), C); bk.move(bk.box("wb2", 1.0, Y1, 0, X1, Y1 + T, H, m_wall), C); bk.move(bk.box("wb3", -3.0, Y1, 3.6, 1.0, Y1 + T, H, m_wall), C)
    # roller door, half up
    for z in np.arange(2.0, 3.6, 0.12): bk.move(bk.box("rdoor", -3.0, Y1 + 0.02, z, 1.0, Y1 + 0.06, z + 0.11, bk.pbr("rdoorm", "#9aa0a4", rough=0.4, metal=0.7)), C)
    # outside the door: sunlit yard
    bk.move(bk.plane("yard", 30, 20, (0, Y1 + 10, -0.01), mat=bk.pbr("asphalt", "#55524c", rough=0.9, noise=0.3, bump=0.3)), C)
    bk.move(bk.box("yardwall", -15, Y1 + 14, 0, 15, Y1 + 14.4, 4.0, bk.pbr("cinder", "#b8ad98", rough=0.9, noise=0.2, bump=0.3, bscale=10)), C)
    # roof + skylights
    for (y0, y1) in [(Y0, -6.0), (-4.5, 0.0), (1.5, 5.0), (6.5, Y1)]:
        bk.move(bk.box("roof", X0, y0, H, X1, y1, H + 0.1, m_wall), C)
    for (y0, y1) in [(-6.0, -4.5), (0.0, 1.5), (5.0, 6.5)]:
        for x0 in np.arange(X0, X1, 4.0):
            bk.move(bk.box("skyframe", x0, y0, H, x0 + 0.15, y1, H + 0.12, m_beam), C)
    # columns + trusses
    for x in (-7.5, 7.5):
        for y in (-7.0, -1.5, 4.0):
            bk.move(bk.box("colweb", x - 0.03, y - 0.15, 0, x + 0.03, y + 0.15, H, m_beam), C)
            for d in (-0.15, 0.15): bk.move(bk.box("colfl", x - 0.15, y + d - 0.015, 0, x + 0.15, y + d + 0.015, H, m_beam), C)
            bk.move(bk.box("colfoot", x - 0.3, y - 0.3, 0, x + 0.3, y + 0.3, 0.05, bk.pbr("footc", "#6a6862", rough=0.9)), C)
    for y in (-7.0, -1.5, 4.0):
        bk.move(bk.box("truss", X0, y - 0.1, H - 0.5, X1, y + 0.1, H - 0.35, m_beam), C)
        bk.move(bk.box("trussb", X0, y - 0.1, H - 1.4, X1, y + 0.1, H - 1.3, m_beam), C)
        for x in np.arange(X0 + 0.5, X1, 1.2):
            bk.move(bk.cyl("tweb", (x, y, H - 1.3), (x + 0.6, y, H - 0.5), 0.03, m_beam, 6), C)
    # hanging lamps (sodium-ish)
    for x in (-4.0, 4.0):
        for y in (-4.0, 2.5):
            bk.move(bk.cyl("lampcord", (x, y, H - 0.35), (x, y, 4.6), 0.008, m_black, 4), C)
            bpy.ops.mesh.primitive_cone_add(vertices=32, radius1=0.35, radius2=0.08, depth=0.3, location=(x, y, 4.45)); sh = bpy.context.object; sh.data.materials.append(bk.pbr("lampshade2", "#3a5a4a", rough=0.4, metal=0.4)); bk.move(sh, C)
            ld = bpy.data.lights.new("hang", "SPOT"); ld.energy = 900; ld.spot_size = math.radians(110); ld.spot_blend = 0.8; ld.color = (1.0, 0.86, 0.65); ld.shadow_soft_size = 0.15
            ob = bpy.data.objects.new("hang", ld); C.objects.link(ob); ob.location = (x, y, 4.3)
    # the octagon under construction (on a timber base frame)
    bm_mat = bk.pbr("plywood", "#c8a878", rough=0.7, noise=0.3, nscale=8, bump=0.1, base2="#a8885a")
    bm = bmesh.new(); vs = [bm.verts.new(p) for p in arena.oct_pts(arena.R + 0.3, 0.12)]; f = bm.faces.new(vs)
    bk.move(bk.obj_from_bm("ocbase", bm, bm_mat), C)
    bm = bmesh.new(); top = [bm.verts.new(p) for p in arena.oct_pts(arena.R + 0.3, 0.12)]; bot = [bm.verts.new(p) for p in arena.oct_pts(arena.R + 0.3, 0.0)]
    for i in range(8): bm.faces.new([bot[i], bot[(i + 1) % 8], top[(i + 1) % 8], top[i]])
    bk.move(bk.obj_from_bm("ocbaseside", bm, bm_mat), C)
    posts, panels = arena.cage(C, 0.12, prefix="w_")
    for i, g in enumerate(posts): o = bk.join(g, f"wpost{i}"); bk.move(o, C)
    for i, g in enumerate(panels):
        fence = [o for o in g if "fence" in o.name][0]; others = [o for o in g if o is not fence]
        o = bk.join(others, f"wpanel{i}"); fence.parent = None; fence.name = f"wpanelfence{i}"
        o2 = bk.join([o, fence], f"wpanel{i}") if False else o
        fence.name = f"wpanelf{i}"
        # keep fence as its own object (different UVs); name it so render.py toggles both
        o.name = f"wpanel{i}"; fence.name = f"wpanel{i}_f"
    # chain-link rolls + stacked posts + pallets
    m_fence = bpy.data.materials["chainlink"]
    for k, (x, y) in enumerate([(5.6, 3.2), (6.3, 3.6), (5.9, 4.4)]):
        bk.move(bk.cyl("roll", (x, y, 0.3), (x + 1.8, y, 0.3), 0.3, bk.pbr("rollcore", "#2a2c30", rough=0.4, metal=0.6), 32), C)
        bk.move(bk.cyl("rollskin", (x - 0.01, y, 0.3), (x + 1.81, y, 0.3), 0.305, m_fence, 32, cap=False), C)
    for k in range(6): bk.move(bk.cyl("spare", (-7.0, 6.0 + k * 0.12, 0.06), (-4.6, 6.0 + k * 0.12, 0.06), 0.045, m_steel, 12), C)
    for k in range(3):
        for (x, y) in [(7.0, -6.0), (8.4, -6.0)]:
            z0 = k * 0.15
            for j in range(5): bk.move(bk.box("pslat", x - 0.6, y - 0.6 + j * 0.28, z0 + 0.1, x + 0.6, y - 0.5 + j * 0.28, z0 + 0.13, m_wood), C)
            for j in range(3): bk.move(bk.box("pblock", x - 0.6 + j * 0.55, y - 0.6, z0, x - 0.5 + j * 0.55, y + 0.6, z0 + 0.1, m_wood), C)
    # workbench with tools + welding cart with gas bottles
    bk.move(bk.box("bench", -9.6, -2.0, 0.85, -8.6, 2.0, 0.92, m_bench, bevel=0.01), C)
    for (x, y) in [(-9.55, -1.95), (-8.65, -1.95), (-9.55, 1.95), (-8.65, 1.95)]: bk.move(bk.box("benchleg", x - 0.04, y - 0.04, 0, x + 0.04, y + 0.04, 0.85, m_beam), C)
    bk.move(bk.box("vise", -9.2, -1.5, 0.92, -8.9, -1.2, 1.08, m_beam), C)
    for k in range(5): bk.move(bk.box("tool", -9.4, -0.6 + k * 0.25, 0.92, -9.0, -0.55 + k * 0.25, 0.95, random.choice([m_red, m_steel, m_yellow])), C)
    bk.move(bk.box("pegboard", -10.98, -2.0, 1.1, -10.94, 2.0, 2.3, bk.pbr("peg", "#b89a70", rough=0.8)), C)
    for k in range(10): bk.move(bk.box("htool", -10.93, -1.8 + k * 0.38, 1.4 + 0.3 * (k % 3), -10.9, -1.6 + k * 0.38, 1.7 + 0.3 * (k % 3), random.choice([m_red, m_steel, m_yellow, m_black])), C)
    bk.move(bk.box("wcart", 6.2, -3.4, 0.1, 6.9, -2.9, 0.8, m_red, bevel=0.01), C)
    for x in (6.35, 6.75): bk.move(bk.cyl("bottle", (x, -3.0, 0.8), (x, -3.0, 1.75), 0.11, m_yellow if x < 6.5 else bk.pbr("greenb", "#2f6a4a", rough=0.4), 20), C)
    # TV on a rolling cart (screen = gag card placed by the stage) + a stool for Cusson
    S = Vector((-8.3, -3.2, 1.3)); n = Vector((0.585, -0.811, 0)); yaw = math.atan2(n.x, -n.y)
    tv = bk.box("tvbody", -0.3, -0.26, -0.24, 0.3, 0.26, 0.24, m_beige, bevel=0.03); tv.location = S - n * 0.27; tv.rotation_euler = (0, 0, yaw); bk.move(tv, C)
    scr = bk.box("tvscreen", -0.27, -0.01, -0.2, 0.27, 0.0, 0.2, bk.pbr("tvglass", "#0c0f10", rough=0.1, spec=0.8)); scr.location = S - n * 0.005; scr.rotation_euler = (0, 0, yaw); bk.move(scr, C)
    cc = (S.x - n.x * 0.27, S.y - n.y * 0.27, 0)
    def cartbox(name, x0, y0, z0, x1, y1, z1, mat, bevel=0.0):
        o = bk.box(name, x0, y0, z0, x1, y1, z1, mat, bevel=bevel); o.location = cc; o.rotation_euler = (0, 0, yaw); bk.move(o, C); return o
    m_chrome = bk.pbr("cartchrome", "#b4b8be", rough=0.25, metal=1.0, noise=0.05)
    for z in (0.14, 0.56, 1.0): cartbox("tvshelf", -0.42, -0.36, z, 0.42, 0.36, z + 0.03, m_black, bevel=0.005)
    for (x, y) in [(-0.4, -0.34), (0.4, -0.34), (-0.4, 0.34), (0.4, 0.34)]:
        cartbox("tvleg", x - 0.015, y - 0.015, 0.07, x + 0.015, y + 0.015, 1.0, m_chrome)
        cartbox("tvwheel", x - 0.02, y - 0.04, 0.0, x + 0.02, y + 0.04, 0.08, m_black, bevel=0.015)
    cartbox("vcr", -0.22, -0.3, 0.59, 0.22, 0.06, 0.68, bk.pbr("vcrbody", "#26272b", rough=0.35, metal=0.3), bevel=0.005)
    cartbox("vcrslot", -0.15, -0.302, 0.63, 0.1, -0.298, 0.655, m_black)
    cartbox("vcrled", 0.14, -0.302, 0.61, 0.16, -0.298, 0.62, bk.emit("vcrled", "#40ff60", 6.0))
    for k in range(4): cartbox("tape", -0.3 + 0.012 * (k % 2), -0.28, 0.17 + k * 0.027, -0.1 + 0.012 * (k % 2), -0.16 + 0.19, 0.195 + k * 0.027, m_black if k % 2 else bk.pbr("tapesleeve", "#a8302c", rough=0.5))
    cartbox("tape2", 0.05, -0.25, 0.17, 0.26, -0.12 + 0.2, 0.197, bk.pbr("tapesleeve2", "#d9a91a", rough=0.5))
    bk.move(bk.cyl("stoolseat", (-7.0, -4.95, 0.56), (-7.0, -4.95, 0.6), 0.18, m_black, 24), C)
    for k in range(3):
        a = k * 2 * math.pi / 3; bk.move(bk.cyl("stoolleg", (-7.0 + 0.16 * math.cos(a), -4.95 + 0.16 * math.sin(a), 0), (-7.0, -4.95, 0.56), 0.015, m_steel, 6), C)
    dress(C, X0, X1, Y0, Y1, H, m_beam, m_steel, m_wood, m_red, m_yellow, m_black)
    # practical lamp over the TV corner
    bk.move(bk.cyl("lampcord", (-7.7, -4.4, H - 0.35), (-7.7, -4.4, 3.75), 0.008, m_black, 4), C)
    bpy.ops.mesh.primitive_cone_add(vertices=32, radius1=0.35, radius2=0.08, depth=0.3, location=(-7.7, -4.4, 3.6)); sh = bpy.context.object; sh.data.materials.append(bpy.data.materials["lampshade2"]); bk.move(sh, C)
    ld = bpy.data.lights.new("hangtv", "SPOT"); ld.energy = 700; ld.spot_size = math.radians(115); ld.spot_blend = 0.8; ld.color = (1.0, 0.84, 0.6); ld.shadow_soft_size = 0.12
    ob = bpy.data.objects.new("hangtv", ld); C.objects.link(ob); ob.location = (-7.7, -4.4, 3.45)
    # light: sun through skylights + door, sky
    sun = bpy.data.lights.new("sun", "SUN"); sun.energy = 4.0; sun.angle = math.radians(0.8); sun.color = (1.0, 0.93, 0.82)
    so = bpy.data.objects.new("sun", sun); C.objects.link(so); so.rotation_euler = (math.radians(30), 0, math.radians(160))
    w = bpy.data.worlds.new("sky"); sc.world = w
    try: w.use_nodes = True
    except Exception: pass
    nt = w.node_tree; bg = nt.nodes.get("Background"); sky = nt.nodes.new("ShaderNodeTexSky")
    try: sky.sky_type = "NISHITA"; sky.sun_elevation = math.radians(60)
    except Exception: pass
    nt.links.new(sky.outputs[0], bg.inputs[0]); bg.inputs[1].default_value = 0.35
    # bounce fill so the interior is not black
    ld = bpy.data.lights.new("fill", "AREA"); ld.energy = 4200; ld.size = 16; ld.color = (0.85, 0.9, 1.0)
    ob = bpy.data.objects.new("fill", ld); C.objects.link(ob); ob.location = (0, -2, H - 0.6)

if __name__ == "__main__":
    sc = bk.reset(); build(sc); bk.setup_render(sc)
    os.makedirs("/home/user/ufc/sets", exist_ok=True)
    bpy.ops.wm.save_as_mainfile(filepath="/home/user/ufc/sets/warehouse.blend")
    print("SAVED")
