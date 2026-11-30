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
    cart = bk.box("tvcart", -0.4, -0.35, 0.1, 0.4, 0.35, 1.03, m_black, bevel=0.01); cart.location = (S.x - n.x * 0.27, S.y - n.y * 0.27, 0); cart.rotation_euler = (0, 0, yaw); bk.move(cart, C)
    bk.move(bk.cyl("stoolseat", (-7.0, -4.95, 0.56), (-7.0, -4.95, 0.6), 0.18, m_black, 24), C)
    for k in range(3):
        a = k * 2 * math.pi / 3; bk.move(bk.cyl("stoolleg", (-7.0 + 0.16 * math.cos(a), -4.95 + 0.16 * math.sin(a), 0), (-7.0, -4.95, 0.56), 0.015, m_steel, 6), C)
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
    ld = bpy.data.lights.new("fill", "AREA"); ld.energy = 6000; ld.size = 16; ld.color = (0.85, 0.9, 1.0)
    ob = bpy.data.objects.new("fill", ld); C.objects.link(ob); ob.location = (0, -2, H - 0.6)

if __name__ == "__main__":
    sc = bk.reset(); build(sc); bk.setup_render(sc)
    os.makedirs("/home/user/ufc/sets", exist_ok=True)
    bpy.ops.wm.save_as_mainfile(filepath="/home/user/ufc/sets/warehouse.blend")
    print("SAVED")
