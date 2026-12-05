# A small Spanish village on a sunny late afternoon, three zones far apart in one file (Z up, metres, ground z = 0):
#   A "calle" (origin):        narrow cobbled street along y between whitewashed / colour-washed two-storey houses
#                              (facades at x = -2.6 and x = +2.6, street floor x -2.2..2.2 cobbles, slab gutters to the walls).
#                              Free floor for characters: x -1.6..1.6, y -6..14. Stone bench x -2.6..-2.12, y 3.6..5.6;
#                              fountain + trough on the right wall x 1.95..2.6, y 8.4..10.0; signpost at (-2.25, 17.6);
#                              laundry lines across at y ~ 6.2 and ~ 12.6 (lowest cloth z ~ 3.7); church at the end, y 40.5.
#   B "huerto" (0, 100, 0):    garden wall ("tapia") along x at y = 100 (x -9..9, thickness 0.5: faces y 99.75 / 100.25,
#                              plaster top z 1.5, tile coping to z ~ 1.68). Clear earth path x -1.5..1.5, y 93..108.
#   C "patio"  (0, 200, 0):    grandmother's facade plane y = 203 (x -5..5), blue door x -0.45..0.45 (z 0..2.15),
#                              broom hook (-0.8, 203, 1.5) with the broom's ghost on the wall, CRT TV on a table, screen
#                              "tvScreen" (material "tvScreenMat") centre (1.6, 202.195, 1.1), 0.45 x 0.34, facing -y.
# Run: /home/user/bvenv/bin/python pueblo.py  ->  sets/pueblo.blend      Look tests: pueblo_look.py / pueblo_looks.sh
import bpy, bmesh, math, random, os, sys
import numpy as np
from mathutils import Vector, Matrix
sys.path.insert(0, "/home/user/escoba")
import bk
from bk import hexc
from estadio import MB
bk.TEX = "/home/user/escoba/tex/pueblo"; os.makedirs(bk.TEX, exist_ok=True)
import pueblo_tex as PT
import pueblo_parts as PP
from pueblo_parts import PB, place, TRS, V

SUN = Vector((0.36, -0.52, 0.77)).normalized()          # direction towards the sun (from behind-right of cameras looking +y)
ZONES = os.environ.get("PUEBLO_ZONES", "ABCL")

# ================================================================= materials
_walls = {}
def wallmat(tint, grime=0.45):
    k = (tint, grime)
    if k not in _walls:
        pc, ph = PT.plaster_png()
        _walls[k] = PT.imat(f"pu_wall_{tint.strip('#')}_{int(grime * 100)}", pc, ph, tile=3.0, tint=tint, rough=0.92, bstr=0.55, bdist=0.006, grime=grime, grime_h=1.1, spec=0.3, vary=0.05, vscale=0.25)
    return _walls[k]

def mats():
    M = {}
    pc, ph = PT.slabs_png(); M["slab"] = PT.imat("pu_slabm", pc, ph, tile=2.0, tint="#efe2c8", rough=0.8, bstr=0.6, bdist=0.01, vary=0.06)
    M["ashlar"] = PT.imat("pu_ashlar", pc, ph, tile=2.0, tint="#f4d49a", rough=0.82, bstr=0.8, bdist=0.012, vary=0.08, vscale=0.15, grime=0.35, grime_h=1.5)
    sc, sh = PT.stone_png(); M["stone"] = PT.imat("pu_stonem", sc, sh, tile=1.0, tint="#e8d6b4", rough=0.75, bstr=0.4, bdist=0.006, vary=0.06)
    M["granite"] = PT.imat("pu_granite", sc, sh, tile=0.7, tint="#c9c2b6", rough=0.6, bstr=0.4, bdist=0.004, vary=0.05)
    wc, wm = PT.wood_png(); M["wood"] = PT.imat("pu_woodm", wc, None, tile=1.0, rough=0.7, vary=0.08)
    M["oldwood"] = PT.imat("pu_oldwood", wc, wm, tile=1.0, tint="#c8b8a0", rough=0.85, bstr=0.6, vary=0.1)
    M["cornice"] = wallmat("#f7f3ea", 0.0); M["wallg"] = wallmat("#f6f1e6")
    M["underlay"] = bk.pbr("pu_underlay", "#5a2a18", rough=0.9, noise=0.1, bump=0.0)
    M["tiles_c"] = [PT.terracotta(f"pu_tilec{i}", c, l) for i, c, l in ((0, "#9a3c1e", 0.2), (1, "#8a3a20", 0.15), (2, "#a8482a", 0.3), (3, "#7a3420", 0.1))]
    M["tiles"] = [PT.terracotta(f"pu_tile{i}", c, l) for i, c, l in ((0, "#c4532a", 0.35), (1, "#b84a26", 0.3), (2, "#d06a3a", 0.4), (3, "#a5452a", 0.2), (4, "#c97b48", 0.55), (5, "#bd5d30", 0.45))]
    M["brick"] = bk.pbr("pu_brick", "#b4512e", rough=0.85, noise=0.2, nscale=8, bump=0.2, bscale=40)
    M["iron"] = bk.pbr("pu_iron", "#24272b", rough=0.45, metal=0.7, noise=0.25, nscale=12, bump=0.1, bscale=80, base2="#4a3426")
    M["irong"] = bk.pbr("pu_irong", "#1d5a3a", rough=0.4, metal=0.4, noise=0.2, nscale=10, coat=0.2)
    M["brass"] = bk.pbr("pu_brass", "#d9a63c", rough=0.3, metal=1.0, noise=0.15)
    M["glass"] = PT.glass("pu_glass"); M["lampglass"] = PT.glass("pu_lampglass", "#ffe9b0", 0.35)
    M["bulb"] = bk.pbr("pu_bulb", "#fff4d8", rough=0.3, emis="#ffd890", emis_s=1.5)
    M["dark"] = bk.pbr("pu_dark", "#1e1b18", rough=0.8, noise=0.1)
    M["black"] = bk.pbr("pu_black", "#0d0d0f", rough=0.5, noise=0.05)
    lc = PT.curtain_png()
    M["curtain"] = [PT.imat("pu_lace", lc, None, tile=0.5, rough=0.9), PT.imat("pu_curt_r", PT.fabric_png("pu_f_rcheck", "check", "#f5f0e4", "#d8262a", 10), None, tile=0.5, rough=0.9),
                    PT.imat("pu_curt_y", PT.fabric_png("pu_f_ystripe", "stripes", "#f8d43a", "#f5f0e4", 12), None, tile=0.6, rough=0.9),
                    PT.imat("pu_curt_b", PT.fabric_png("pu_f_bdots", "dots", "#2a62d8", "#f5f0e4", 10), None, tile=0.5, rough=0.9)]
    M["paint"] = {k: PT.paintwood(f"pu_paint_{k}", c) for k, c in (("blue", "#1d58d0"), ("green", "#16884a"), ("ochre", "#e0a01a"), ("red", "#c0262a"),
                                                                  ("teal", "#0f9a96"), ("brown", "#7a3e1c"), ("sky", "#3aa0e8"), ("yellow", "#f2c21a"))}
    M["pots"] = {"terra": PT.terracotta("pu_potterra", "#c45a2c", 0.05), "blue": bk.pbr("pu_potblue", "#1446c8", rough=0.35, noise=0.1, coat=0.5),
                 "green": bk.pbr("pu_potgreen", "#14904a", rough=0.35, noise=0.1, coat=0.5), "yellow": bk.pbr("pu_potyel", "#f4b814", rough=0.35, noise=0.1, coat=0.5),
                 "white": bk.pbr("pu_potwhite", "#f3efe6", rough=0.4, noise=0.08, coat=0.4), "red": bk.pbr("pu_potred", "#c81e2a", rough=0.35, noise=0.1, coat=0.5)}
    M["flowers"] = [bk.pbr(f"pu_flower{i}", c, rough=0.55, noise=0.15, nscale=20, bump=0.0) for i, c in enumerate(["#e8102a", "#ff3d8a", "#ff4a2a", "#e0127a", "#ff1f3d"])]
    M["gleaf"] = [bk.pbr(f"pu_gleaf{i}", c, rough=0.55, noise=0.25, nscale=30, bump=0.0) for i, c in enumerate(["#3f8f2a", "#2c7322", "#58a434"])]
    M["leaf"] = [bk.pbr(f"pu_leaf{i}", c, rough=0.35, noise=0.2, nscale=25, bump=0.0) for i, c in enumerate(["#2a7a20", "#3d9a2a", "#1f6418", "#4caa30"])]
    M["figleaf"] = [bk.pbr(f"pu_figleaf{i}", c, rough=0.6, noise=0.2, nscale=20, bump=0.0) for i, c in enumerate(["#4a9a2e", "#3a8424", "#62b23a"])]
    M["bract"] = [bk.pbr(f"pu_bract{i}", c, rough=0.5, noise=0.2, nscale=30, bump=0.0) for i, c in enumerate(["#e0168f", "#ff2fa8", "#c40f7a", "#f0409e"])]
    M["bark"] = bk.pbr("pu_bark", "#6b5040", rough=0.9, noise=0.3, nscale=12, bump=0.6, bscale=30, base2="#4a3628")
    M["lettuce"] = [bk.pbr(f"pu_lett{i}", c, rough=0.5, noise=0.2, nscale=20, bump=0.0) for i, c in enumerate(["#8ccf3c", "#6fbf2e", "#a8dc58"])]
    M["lettuce_r"] = [bk.pbr(f"pu_lettr{i}", c, rough=0.5, noise=0.2, nscale=20, bump=0.0) for i, c in enumerate(["#8a1f3a", "#7cbf34", "#a52a48"])]
    M["tleaf"] = [bk.pbr(f"pu_tleaf{i}", c, rough=0.6, noise=0.2, nscale=20, bump=0.0) for i, c in enumerate(["#3a8a28", "#4c9e30", "#2f7420"])]
    M["tomato"] = [bk.pbr(f"pu_tom{i}", c, rough=0.25, noise=0.1, coat=0.6) for i, c in enumerate(["#e0201a", "#e8361a", "#f0781a", "#d01818", "#7cbf2a"])]
    M["pepper"] = [bk.pbr(f"pu_pep{i}", c, rough=0.2, noise=0.1, coat=0.7) for i, c in enumerate(["#d8141a", "#1f8a2a", "#f2b01a"])]
    M["stem"] = bk.pbr("pu_stem", "#4a7a2a", rough=0.6, noise=0.1); M["cane"] = bk.pbr("pu_cane", "#dcc48e", rough=0.5, noise=0.2, nscale=30, base2="#b89a5e")
    M["lemon"] = bk.pbr("pu_lemon", "#f6d21a", rough=0.35, noise=0.12, nscale=40, bump=0.4, bscale=200, coat=0.3)
    M["orange"] = bk.pbr("pu_orange", "#f77a0a", rough=0.35, noise=0.12, nscale=40, bump=0.4, bscale=200, coat=0.3)
    M["fig"] = bk.pbr("pu_fig", "#5e2a58", rough=0.5, noise=0.2)
    ec, eh = PT.earth_png()
    M["soil"] = PT.imat("pu_soil", ec, eh, tile=1.5, tint="#c09880", rough=0.95, bstr=0.8, bdist=0.02)
    M["earth"] = PT.imat("pu_earthm", ec, eh, tile=2.0, tint="#e8c8a8", rough=0.95, bstr=0.7, bdist=0.02, vary=0.1, vscale=0.3)
    M["path"] = PT.imat("pu_pathm", ec, eh, tile=2.0, tint="#fff0d0", rough=0.95, bstr=0.5, bdist=0.015, vary=0.08, vscale=0.4)
    M["fabric"] = [bk.pbr(f"pu_fab{i}", c, rough=0.85, noise=0.08, bump=0.1, bscale=300) for i, c in enumerate(["#e8262a", "#ffcf14", "#1d63f0", "#16b050", "#ff7a10", "#c02fd0", "#ff5fa8", "#f6f4ee", "#18b8c8"])]
    M["fabric"] += [PT.imat("pu_fabst", PT.fabric_png("pu_f_bstripe", "stripes", "#f5f0e4", "#1d63f0", 10), None, tile=0.5, rough=0.85),
                    PT.imat("pu_fabck", PT.fabric_png("pu_f_gcheck", "check", "#f5f0e4", "#16b050", 8), None, tile=0.5, rough=0.85),
                    PT.imat("pu_fabrd", PT.fabric_png("pu_f_rdots", "dots", "#e8262a", "#f5f0e4", 8), None, tile=0.5, rough=0.85)]
    M["cord"] = bk.pbr("pu_cord", "#ece4d0", rough=0.8, noise=0.0, bump=0.0)
    M["water"] = bk.pbr("pu_water", "#2a6a78", rough=0.04, noise=0.2, nscale=3, bump=0.15, bscale=8, spec=0.8)
    M["zinc"] = bk.pbr("pu_zinc", "#b8bec4", rough=0.35, metal=1.0, noise=0.2, nscale=8)
    M["wellwall"] = wallmat("#f4f0e6", 0.5)
    M["barrow"] = bk.pbr("pu_barrow", "#1f9a4a", rough=0.4, metal=0.5, noise=0.25, nscale=6, coat=0.2, base2="#7a5a2a")
    M["cangreen"] = bk.pbr("pu_can", "#2aa84a", rough=0.35, metal=0.6, noise=0.2, nscale=5)
    M["sfdisc"] = bk.pbr("pu_sfdisc", "#4a2a10", rough=0.8, noise=0.3, nscale=60, bump=0.6, bscale=150)
    M["sfpetal"] = bk.pbr("pu_sfpetal", "#ffc80a", rough=0.5, noise=0.1, nscale=20)
    M["weed"] = [bk.pbr(f"pu_weed{i}", c, rough=0.6, noise=0.2, bump=0.0) for i, c in enumerate(["#5a9a2a", "#7aae3a", "#a8a848", "#4a8a24"])]
    M["hen"] = [bk.pbr("pu_hen0", "#a8541e", rough=0.8, noise=0.3, nscale=30, base2="#7a3a14"), bk.pbr("pu_hen1", "#f4efe2", rough=0.8, noise=0.1, nscale=30), bk.pbr("pu_hen2", "#2a2420", rough=0.6, noise=0.2, nscale=30)]
    M["wire"] = PT.imat("pu_wirem", PT.wire_png(), None, tile=0.25, rough=0.4, alpha=True)
    M["tvbody"] = PT.imat("pu_tvbody", PT.T("pu_wood"), None, tile=0.6, tint="#a06a3a", rough=0.35, coat=0.4)
    M["plastic"] = bk.pbr("pu_plastic", "#2a2622", rough=0.4, noise=0.05)
    M["drum"] = bk.pbr("pu_drum", "#1a6ae0", rough=0.35, noise=0.1, coat=0.2)
    M["ghost"] = PT.imat("pu_ghostm", PT.ghost_png(), None, tile=1.0, rough=0.95, alpha=True, spec=0.2)
    M["glaze"] = [bk.pbr(f"pu_glaze{i}", c, rough=0.15, noise=0.1, coat=0.6) for i, c in enumerate(["#f2b81a", "#1f8a4a", "#2a62d8", "#e8e2cc"])]
    M["doily"] = bk.pbr("pu_doily", "#f8f4ea", rough=0.9, noise=0.1, bump=0.4, bscale=300)
    M["picado"] = [PT.picado_mat(f"pu_picado{i}", c) for i, c in enumerate(["#ff2a6a", "#ffd21a", "#1fb8e8", "#2ad05a", "#ff7a10", "#b030e0", "#ff3a2a"])]
    M["onion"] = [bk.pbr(f"pu_onion{i}", c, rough=0.4, noise=0.2) for i, c in enumerate(["#3a8a3a", "#5aa848", "#7ab85a"])]
    M["cabbage"] = [bk.pbr(f"pu_cabb{i}", c, rough=0.45, noise=0.2, nscale=20, bump=0.4, bscale=60) for i, c in enumerate(["#5a9a6a", "#8ac07a"])]
    M["hose"] = bk.pbr("pu_hose", "#1aa84a", rough=0.35, noise=0.05, coat=0.3)
    M["esparto"] = PT.imat("pu_espartom", PT.wicker_png(), None, tile=0.12, tint="#e8c890", rough=0.9)
    M["poppy"] = bk.pbr("pu_poppy", "#ff1a10", rough=0.5, noise=0.1); M["daisy"] = bk.pbr("pu_daisy", "#fbf8f0", rough=0.5, noise=0.05)
    M["sack"] = bk.pbr("pu_sack", "#c8a46a", rough=0.95, noise=0.2, nscale=40, bump=0.5, bscale=400)
    M["straw"] = bk.pbr("pu_straw", "#e8c45a", rough=0.8, noise=0.25, nscale=50, bump=0.5, bscale=300)
    bc, bh = PT.tiles_png(); M["barro"] = PT.imat("pu_barrom", bc, bh, tile=1.2, rough=0.75, bstr=0.6, bdist=0.006, vary=0.06, grime=0.25, grime_h=0.05)
    M["azulejo"] = PT.imat("pu_azulejom", PT.azulejo_png(), None, tile=0.3, rough=0.15, coat=0.5)
    M["enea"] = PT.imat("pu_eneam", PT.wicker_png(), None, tile=0.25, rough=0.8)
    return M

# ================================================================= light and sky
def light(sc):
    L = bk.collection("lights")
    ld = bpy.data.lights.new("sun", "SUN"); ld.energy = 4.6; ld.color = (1.0, 0.86, 0.68); ld.angle = math.radians(1.2)
    ob = bpy.data.objects.new("sun", ld); L.objects.link(ob); ob.rotation_mode = "QUATERNION"; ob.rotation_quaternion = (-SUN).to_track_quat("-Z", "Y")
    w = bpy.data.worlds.new("pueblo_sky"); sc.world = w
    try: w.use_nodes = True
    except Exception: pass
    nt = w.node_tree; nt.nodes.clear(); N = nt.nodes.new; lk = nt.links.new; out = N("ShaderNodeOutputWorld")
    tc = N("ShaderNodeTexCoord"); sp = N("ShaderNodeSeparateXYZ"); lk(tc.outputs["Generated"], sp.inputs[0])
    # sky gradient by elevation
    cr = N("ShaderNodeValToRGB"); lk(sp.outputs["Z"], cr.inputs["Fac"]); e = cr.color_ramp
    e.elements[0].position = 0.0; e.elements[0].color = (0.86, 0.80, 0.70, 1); e.elements[1].position = 0.55; e.elements[1].color = (0.07, 0.28, 0.85, 1)
    el = e.elements.new(0.06); el.color = (0.52, 0.68, 0.96, 1); el = e.elements.new(0.2); el.color = (0.20, 0.45, 0.95, 1)
    # cumulus on a flat cloud layer: p = dir.xy / (dir.z + 0.06)
    ad = N("ShaderNodeMath"); ad.operation = "ADD"; ad.inputs[1].default_value = 0.06; lk(sp.outputs["Z"], ad.inputs[0])
    dx = N("ShaderNodeMath"); dx.operation = "DIVIDE"; lk(sp.outputs["X"], dx.inputs[0]); lk(ad.outputs[0], dx.inputs[1])
    dy = N("ShaderNodeMath"); dy.operation = "DIVIDE"; lk(sp.outputs["Y"], dy.inputs[0]); lk(ad.outputs[0], dy.inputs[1])
    cb = N("ShaderNodeCombineXYZ"); lk(dx.outputs[0], cb.inputs[0]); lk(dy.outputs[0], cb.inputs[1])
    n1 = N("ShaderNodeTexNoise"); n1.noise_dimensions = "2D"; n1.inputs["Scale"].default_value = 0.55; n1.inputs["Detail"].default_value = 9; n1.inputs["Roughness"].default_value = 0.62; lk(cb.outputs[0], n1.inputs["Vector"])
    cm = N("ShaderNodeMapRange"); cm.inputs["From Min"].default_value = 0.56; cm.inputs["From Max"].default_value = 0.70; lk(n1.outputs["Fac"], cm.inputs["Value"])
    hz = N("ShaderNodeMapRange"); hz.inputs["From Min"].default_value = 0.015; hz.inputs["From Max"].default_value = 0.14; lk(sp.outputs["Z"], hz.inputs["Value"])
    ca = N("ShaderNodeMath"); ca.operation = "MULTIPLY"; lk(cm.outputs["Result"], ca.inputs[0]); lk(hz.outputs["Result"], ca.inputs[1])
    off = N("ShaderNodeVectorMath"); off.operation = "ADD"; off.inputs[1].default_value = (0.35, 0.25, 0); lk(cb.outputs[0], off.inputs[0])
    n2 = N("ShaderNodeTexNoise"); n2.noise_dimensions = "2D"; n2.inputs["Scale"].default_value = 0.55; n2.inputs["Detail"].default_value = 9; n2.inputs["Roughness"].default_value = 0.62; lk(off.outputs[0], n2.inputs["Vector"])
    sh = N("ShaderNodeMath"); sh.operation = "SUBTRACT"; lk(n1.outputs["Fac"], sh.inputs[0]); lk(n2.outputs["Fac"], sh.inputs[1])
    shm = N("ShaderNodeMapRange"); shm.inputs["From Min"].default_value = -0.05; shm.inputs["From Max"].default_value = 0.08; lk(sh.outputs[0], shm.inputs["Value"])
    ccol = N("ShaderNodeMix"); ccol.data_type = "RGBA"; lk(shm.outputs["Result"], ccol.inputs["Factor"]); ccol.inputs[6].default_value = (0.62, 0.66, 0.80, 1); ccol.inputs[7].default_value = (1.0, 0.95, 0.88, 1)
    mx = N("ShaderNodeMix"); mx.data_type = "RGBA"; lk(ca.outputs[0], mx.inputs["Factor"]); lk(cr.outputs["Color"], mx.inputs[6]); lk(ccol.outputs[2], mx.inputs[7])
    bgc = N("ShaderNodeBackground"); lk(mx.outputs[2], bgc.inputs["Color"]); bgc.inputs["Strength"].default_value = 1.0
    bgl = N("ShaderNodeBackground"); bgl.inputs["Color"].default_value = (0.58, 0.74, 1.0, 1); bgl.inputs["Strength"].default_value = 1.0
    lp = N("ShaderNodeLightPath"); ms = N("ShaderNodeMixShader"); lk(lp.outputs["Is Camera Ray"], ms.inputs[0]); lk(bgl.outputs[0], ms.inputs[1]); lk(bgc.outputs[0], ms.inputs[2])
    lk(ms.outputs[0], out.inputs["Surface"])
    try: w.cycles.sampling_method = "NONE"          # the light the scene gets from the sky is a flat colour: BSDF sampling is enough
    except Exception: pass

# ================================================================= ground pieces
_hcache = {}
def heightmap(path):
    if path not in _hcache:
        from PIL import Image
        _hcache[path] = np.asarray(Image.open(path).convert("L"), dtype=np.float32) / 255.0
    return _hcache[path]

def sample(img, u, v):
    """bilinear, wrapping; u, v in tiles (v up)"""
    H, W = img.shape; x = (u % 1.0) * W - 0.5; y = (1 - (v % 1.0)) * H - 0.5
    x0 = np.floor(x).astype(int); y0 = np.floor(y).astype(int); fx = x - x0; fy = y - y0
    g = lambda yy, xx: img[yy % H, xx % W]
    return (g(y0, x0) * (1 - fx) * (1 - fy) + g(y0, x0 + 1) * fx * (1 - fy) + g(y0 + 1, x0) * (1 - fx) * fy + g(y0 + 1, x0 + 1) * fx * fy)

def grid(C, name, xs, ys, zfun, mat, tile, uvo=(0, 0)):
    """a height-field mesh over the grid xs x ys (numpy), z = zfun(X, Y), UV = world xy / tile"""
    X, Y = np.meshgrid(xs, ys); Z = zfun(X, Y); nx, ny = len(xs), len(ys)
    co = np.stack([X, Y, Z], -1).reshape(-1, 3).astype(np.float32)
    i = np.arange(nx - 1); j = np.arange(ny - 1); I, J = np.meshgrid(i, j); a = (J * nx + I).ravel()
    quads = np.stack([a, a + 1, a + 1 + nx, a + nx], -1)
    me = bpy.data.meshes.new(name); me.vertices.add(len(co)); me.vertices.foreach_set("co", co.ravel())
    me.loops.add(quads.size); me.loops.foreach_set("vertex_index", quads.ravel().astype(np.int32))
    me.polygons.add(len(quads)); me.polygons.foreach_set("loop_start", (np.arange(len(quads)) * 4).astype(np.int32)); me.polygons.foreach_set("loop_total", np.full(len(quads), 4, np.int32))
    uv = me.uv_layers.new(name="UVMap"); vi = quads.ravel(); uvs = np.stack([co[vi, 0] / tile + uvo[0], co[vi, 1] / tile + uvo[1]], -1)
    uv.data.foreach_set("uv", uvs.ravel().astype(np.float32))
    me.polygons.foreach_set("use_smooth", np.ones(len(quads), bool)); me.update(calc_edges=True); me.validate()
    me.materials.append(mat); ob = bpy.data.objects.new(name, me); C.objects.link(ob); return ob

def cobbles(C, M, name, x0, x1, y0, y1, step=0.025, amp=0.032, tile=2.0, dip=0.0, xc=0.0):
    hp = PT.T("pu_cobble_h"); H = heightmap(hp)
    xs = np.arange(x0, x1 + 1e-6, step); ys = np.arange(y0, y1 + 1e-6, step)
    zf = lambda X, Y: amp * sample(H, X / tile, Y / tile) - dip * (1 - np.clip(np.abs(X - xc) / 2.0, 0, 1)) ** 2
    return grid(C, name, xs, ys, zf, M["cobble"], tile)

# ================================================================= houses
def opening_layout(W, rs, floors, door_x=None, balc=(), wins=True):
    """ground floor: door + windows (upper floor follows the same slots); forced balcony positions move the nearest slot"""
    slots = []; dx = door_x if door_x is not None else rs.choice([1.0, W / 2, W - 1.0]) if W < 4.6 else rs.uniform(1.1, W - 1.1)
    slots.append(["door", dx])
    x = 1.05
    while wins and x < W - 1.0:
        if abs(x - dx) > 1.3: slots.append(["win", x])
        x += 1.6
    for fx in balc:
        k = min(range(len(slots)), key=lambda i: abs(slots[i][1] - fx))
        if abs(slots[k][1] - fx) < 1.2: slots[k][1] = fx
        else: slots.append(["win", fx])
    return [tuple(q) for q in slots]

def house(C, M, name, origin, yaw, W, D, H, rs, tint, zoc=None, band=None, door_paint="blue", shut_paint="green", floors=2,
          door_x=None, lite=False, ts=1.0, chim=True, plants=True, lamp_x=None, balc_force=(), protos=None, zocalo_h=0.85, reja_p=0.7,
          wallpots=2, cable=True, back=True, wins=True, slots=None, door_w=1.05, antenna_p=0.3, attic=True, wall_grime=0.45):
    Mt = Matrix.Translation(V(origin)) @ Matrix.Rotation(yaw, 4, "Z")
    s = PB(name, Mt, uvo=(rs.uniform(0, 3), rs.uniform(0, 3)))
    wall = wallmat(tint, wall_grime); Mh = dict(M); Mh["wallg"] = wall
    zm = wallmat(zoc, 0.6) if zoc else None; bm = wallmat(band, 0.1) if band else None
    dp = M["paint"][door_paint]; sp = M["paint"][shut_paint]
    holes = []; pots = []; hang = []
    slots = slots or opening_layout(W, rs, floors, door_x, balc_force, wins)
    z2 = 3.3
    for kind, x in slots:
        if kind == "door":
            w = door_w if not lite else 1.0; x0, x1 = x - w / 2, x + w / 2; z1 = 2.18
            holes.append((x0, x1, 0, z1)); PP.reveal(s, x0, x1, 0, z1, 0.22, wall, bottom=False)
            if lite: s.box(x0, 0.22, 0, x1, 0.27, z1, dp); s.box(x0 - 0.1, -0.2, 0, x1 + 0.1, 0.22, 0.08, M["slab"])
            else: PP.door(s, M, x0, x1, z1, 0.22, dp, rs)
            if bm: PP.frame_band(s, x0, x1, 0, z1, bm)
            if not lite and rs.random() < 0.7: s.face([(x1 + 0.12, -0.006, 2.25), (x1 + 0.32, -0.006, 2.25), (x1 + 0.32, -0.006, 2.45), (x1 + 0.12, -0.006, 2.45)], M["azulejo"], uvs=[(0, 0), (0.667, 0), (0.667, 0.667), (0, 0.667)])
        else:
            w = 0.86; x0, x1 = x - w / 2, x + w / 2; z0, z1 = 0.95, 2.1
            holes.append((x0, x1, z0, z1)); PP.reveal(s, x0, x1, z0, z1, 0.26, wall)
            hasreja = (not lite) and rs.random() < reja_p
            PP.window(s, M, x0, x1, z0, z1, 0.26, sp, rs, shutters=None if hasreja else sp, sill=not hasreja)
            if bm: PP.frame_band(s, x0, x1, z0, z1, bm, bottom=True)
            if hasreja:
                PP.reja(s, M, x0, x1, z0, z1)
                s.box(x0 - 0.06, -0.24, z0 - 0.12, x1 + 0.06, 0, z0 - 0.06, M["slab"])
                if plants:
                    for k in range(2 if w < 1 else 3): pots.append(((x0 + 0.18 + k * (w - 0.36), -0.11, z0 - 0.06), rs.uniform(0, 6.28), 0.85))
        if floors == 2:
            up_balc = (not lite) and (any(abs(x - f) < 1e-6 for f in balc_force) or (kind == "door" and rs.random() < 0.75) or rs.random() < 0.35)
            if up_balc:
                w = 0.95; x0, x1 = x - w / 2, x + w / 2; z0, z1 = z2, z2 + 2.05
                holes.append((x0, x1, z0, z1)); PP.reveal(s, x0, x1, z0, z1, 0.24, wall, bottom=False)
                PP.window(s, M, x0, x1, z0, z1, 0.24, sp, rs, shutters=sp, sill=False, panes=4)
                if bm: PP.frame_band(s, x0, x1, z0, z1, bm)
                ba = PP.balcony(s, M, x0, x1, z0)
                if plants:
                    for k in range(rs.randint(2, 4)): pots.append(((rs.uniform(ba[0], ba[1]), rs.uniform(ba[2], -0.15), z0), rs.uniform(0, 6.28), 1.0))
                    for xx in (ba[0] + 0.05, ba[1] - 0.05):
                        if rs.random() < 0.6: hang.append(((xx, -0.53, z0 + 0.55), 0.0))
            else:
                w = 0.8; x0, x1 = x - w / 2, x + w / 2; z0, z1 = z2 + 0.75, z2 + 1.9
                holes.append((x0, x1, z0, z1)); PP.reveal(s, x0, x1, z0, z1, 0.24, wall)
                PP.window(s, M, x0, x1, z0, z1, 0.24, sp, rs, shutters=sp)
                if bm: PP.frame_band(s, x0, x1, z0, z1, bm, bottom=True)
                if plants and not lite and rs.random() < 0.6:
                    s.box(x0 - 0.02, -0.26, z0 - 0.06, x1 + 0.02, -0.07, z0 + 0.12, M["pots"]["terra"])
                    for k in range(2): pots.append(((x0 + 0.2 + k * (w - 0.4), -0.165, z0 + 0.12 - 0.15), rs.uniform(0, 6.28), 0.7))
    if floors == 1 and not lite and attic:
        for kind, x in slots[:1]:
            w = 0.5; holes.append((x - w / 2, x + w / 2, H - 0.95, H - 0.55)); PP.reveal(s, x - w / 2, x + w / 2, H - 0.95, H - 0.55, 0.2, wall)
            PP.window(s, M, x - w / 2, x + w / 2, H - 0.95, H - 0.55, 0.2, sp, rs, shutters=sp, panes=1)
    PP.facade_with_holes(s, 0, W, 0, H, holes, wall)
    s.face([(0, D, 0), (0, 0, 0), (0, 0, H), (0, D, H)], wall); s.face([(W, 0, 0), (W, D, 0), (W, D, H), (W, 0, H)], wall)
    s.face([(W, D, 0), (0, D, 0), (0, D, H), (W, D, H)], wall)
    if zm:                                                                       # painted plinth, broken at doors
        cuts = sorted([(h[0] - 0.12, h[1] + 0.12) for h in holes if h[2] == 0]); x = 0.0
        for (a, b) in cuts + [(W, W)]:
            if a > x + 0.01: s.box(x, -0.022, 0, a, 0, zocalo_h, zm)
            x = max(x, b)
        s.box(-0.022, 0, 0, 0, 0.6, zocalo_h, zm); s.box(W, 0, 0, W + 0.022, 0.6, zocalo_h, zm)
    zr = PP.gable_roof(s, Mh, W, D, H, rs, ts, back=back)
    if chim and rs.random() < 0.65:
        cx = rs.uniform(0.8, W - 0.8); cy = D * rs.uniform(0.62, 0.8); zc = H + (D + 0.35 - cy) * math.tan(math.radians(21))
        PP.chimney(s, Mh, cx, cy, zc - 0.3, zc + 1.0, rs)
    if rs.random() < antenna_p: PP.antenna(s, M, rs.uniform(0.6, W - 1.4), D / 2 + 0.6, zr - 0.25)
    if cable and not lite:
        s.cyl((-0.01, -0.03, H - 0.42), (W + 0.01, -0.03, H - 0.42), 0.006, M["black"], 5)
        for xx in np.arange(0.4, W, 1.6): s.box(xx - 0.01, -0.035, H - 0.44, xx + 0.01, 0, H - 0.4, M["black"])
    cand = []
    xs = sorted(x for _, x in slots)
    for a, b in zip([0.0] + xs, xs + [W]):
        if a > 0 and b < W:
            if b - a > 2.3: cand.append((a + b) / 2)
        elif a == 0 and b > 1.45: cand.append(0.38)
        elif b == W and W - a > 1.45: cand.append(W - 0.38)
    rs.shuffle(cand)
    if lamp_x is not None and cand: PP.lantern(s, M, cand.pop(0), 2.95)
    # wall pots between the openings (blue / green pots on iron rings)
    if plants and not lite and wallpots:
        for x in cand[:wallpots]:
            for z in ((1.95, 2.55) if rs.random() < 0.5 else (2.3,)):
                s.ring((x, -0.13, z + 0.12), 0.115, 0.006, M["iron"], "z", 12); s.cyl((x, 0, z + 0.12), (x, -0.03, z + 0.12), 0.012, M["iron"], 6)
                hang.append(((x, -0.13, z), 0.0))
    ob = s.done(C)
    if protos:
        for (p, yaw_, k) in pots: place(C, protos["pot"][rs.randrange(len(protos["pot"]))], Mt @ TRS(p, yaw_, k), "pot")
        for (p, yaw_) in hang: place(C, protos["hang"][rs.randrange(len(protos["hang"]))], Mt @ TRS(p, rs.uniform(0, 6.28)), "hangpot")
    return ob

def make_protos(M):
    rs = random.Random(77); P = {"pot": [], "hang": [], "big": []}
    for i, (pot, fl) in enumerate((("terra", 0), ("blue", 1), ("terra", 2), ("green", 3), ("yellow", 0), ("terra", 4), ("white", 1), ("red", 2))):
        s = PB(f"proto_pot{i}"); PP.geranium(s, rs, M, pot, M["flowers"][fl]); P["pot"].append(s.mesh())
    for i, (pot, fl) in enumerate((("blue", 0), ("blue", 1), ("green", 2), ("yellow", 3), ("blue", 4), ("white", 0))):
        s = PB(f"proto_hang{i}"); PP.geranium(s, rs, M, pot, M["flowers"][fl], r=0.1, h=0.14, trailing=True); P["hang"].append(s.mesh())
    for i, (pot, fl) in enumerate((("terra", 0), ("terra", 1), ("blue", 3))):
        s = PB(f"proto_big{i}"); PP.geranium(s, rs, M, pot, M["flowers"][fl], r=0.17, h=0.26)
        PP.bush(s, rs, M, (0, 0, 0.42), 0.2, 80, M["gleaf"], "round", 0.07, 0.07, 0, None, 0, 0.4, (1, 1, 0.7))
        for k in range(10):
            a = rs.uniform(0, 6.28); rr = rs.uniform(0.05, 0.22); c = V((rr * math.cos(a), rr * math.sin(a), rs.uniform(0.5, 0.66)))
            for j in range(10): s.sphere(c + V((rs.gauss(0, 1), rs.gauss(0, 1), abs(rs.gauss(0, .6)))).normalized() * rs.uniform(0.01, 0.035), 0.014, M["flowers"][fl], 6, 4)
        P["big"].append(s.mesh())
    return P

# ================================================================= street props
GARMENTS = {"shirt": (0.62, 0.66), "towel": (0.46, 0.72), "trousers": (0.44, 0.92), "sheet": (1.1, 1.05), "socks": (0.3, 0.32), "dress": (0.6, 0.9)}
def _inside(kind, u, v):
    if kind == "shirt": return (0.2 <= u <= 0.8) or (v < 0.36 and v > 0.0 + 0.0 * u)
    if kind == "trousers": return 0.08 <= u <= 0.92 and (v < 0.3 or u <= 0.47 or u >= 0.53)
    if kind == "dress": return abs(u - 0.5) < 0.18 + 0.32 * v
    if kind == "socks": return (0.1 <= u <= 0.42) or (0.58 <= u <= 0.9)
    return True

def laundry(C, M, p0, p1, sag, rs, name="laundry", items=("shirt", "trousers", "towel", "dress", "socks", "shirt", "towel")):
    s = PB(name); p0, p1 = V(p0), V(p1); P = lambda t: p0.lerp(p1, t) - V((0, 0, sag * 4 * t * (1 - t)))
    s.tube([P(k / 24) for k in range(25)], 0.005, M["cord"], 5)
    d = (p1 - p0); d.z = 0; d.normalize(); nrm = V((-d.y, d.x, 0)); L = (p1 - p0).length
    t = 0.09; fab = M["fabric"]
    for i, kind in enumerate(items):
        w, h = GARMENTS[kind]; w *= rs.uniform(0.9, 1.08); h *= rs.uniform(0.92, 1.06); dt = w / L
        if t + dt > 0.93: break
        m = fab[[9, 2, 1, 11, 0, 10, 3, 6, 4][i % 9]] if kind != "sheet" else fab[7]
        a, b = P(t), P(t + dt); ph = rs.uniform(0, 6); sway = rs.uniform(-0.12, 0.12)
        def pt(u, v):
            base = a.lerp(b, u); fold = (0.03 + 0.05 * v) * math.sin(u * math.pi * 3.2 + ph) + 0.02 * math.sin(u * 11 + ph * 2) * v
            return base + V((0, 0, -v * h)) + nrm * (fold + sway * v * h)
        nx, nz = 12, 10
        for iz in range(nz):
            for ix in range(nx):
                u0, u1, v0, v1 = ix / nx, (ix + 1) / nx, iz / nz, (iz + 1) / nz
                if not _inside(kind, (u0 + u1) / 2, (v0 + v1) / 2): continue
                s.face([pt(u0, v0), pt(u1, v0), pt(u1, v1), pt(u0, v1)], m, uvs=[(u0 * w, -v0 * h), (u1 * w, -v0 * h), (u1 * w, -v1 * h), (u0 * w, -v1 * h)], smooth=True)
        if kind == "shirt":                                                   # collar band and buttons
            for ix in range(4):
                u0, u1 = 0.38 + ix * 0.06, 0.38 + (ix + 1) * 0.06; q = [pt(u0, 0.0), pt(u1, 0.0), pt(u1, 0.06), pt(u0, 0.06)]
                s.face([x_ - nrm * 0.004 for x_ in q], fab[7])
            for k in range(4): s.sphere(pt(0.5, 0.15 + k * 0.17) - nrm * 0.006, 0.007, fab[7], 6, 4)
        for u in ((0.06, 0.94) if kind != "sheet" else (0.04, 0.5, 0.96)):
            c = a.lerp(b, u); s.box(c.x - 0.006, c.y - 0.012, c.z - 0.06, c.x + 0.006, c.y + 0.012, c.z + 0.02, fab[(i + int(u * 10)) % 9])
        t += dt + rs.uniform(0.02, 0.05)
    return s.done(C)

def signpost(C, M, x, y):
    s = PB("signpost"); s.cyl((x, y, 0), (x, y, 2.75), 0.045, M["paint"]["brown"], 10); s.sphere((x, y, 2.78), 0.06, M["brass"], 10, 6)
    s.cyl((x, y, 0), (x, y, 0.08), 0.09, M["iron"], 10)
    for (z, ang, L, col) in ((2.42, math.radians(90), 0.95, "red"), (2.08, math.radians(180), 0.85, "yellow"), (1.74, math.radians(-60), 0.9, "blue")):
        h = 0.2; prof = [(0.05, -h / 2), (L - 0.16, -h / 2), (L - 0.16, -h / 2 - 0.05), (L, 0), (L - 0.16, h / 2 + 0.05), (L - 0.16, h / 2), (0.05, h / 2)]
        dv = V((math.cos(ang), math.sin(ang), 0)); nv = V((-dv.y, dv.x, 0)); th = 0.025
        F = [V((x, y, z)) + dv * u + V((0, 0, v)) + nv * th for (u, v) in prof]; B = [V((x, y, z)) + dv * u + V((0, 0, v)) - nv * th for (u, v) in prof]
        pm = M["paint"][col]
        s.face(F, pm, uvs=[(u, v) for (u, v) in prof]); s.face(B[::-1], pm, uvs=[(u, v) for (u, v) in prof][::-1])
        for i in range(len(prof)):
            j = (i + 1) % len(prof); s.face([F[i], B[i], B[j], F[j]], M["paint"]["brown"])
        # a white painted border line on both faces
        prof2 = [(0.09, -h / 2 + 0.035), (L - 0.19, -h / 2 + 0.035), (L - 0.085, 0), (L - 0.19, h / 2 - 0.035), (0.09, h / 2 - 0.035)]
        for sg in (1, -1):
            pts = [V((x, y, z)) + dv * u + V((0, 0, v)) + nv * (th + 0.002) * sg for (u, v) in prof2]
            inner = [V((x, y, z)) + dv * (0.09 + (u - 0.09) * 0.93 + 0.012) + V((0, 0, v * 0.6)) + nv * (th + 0.002) * sg for (u, v) in prof2]
            for i in range(len(prof2) - 1):
                q = [pts[i], pts[i + 1], inner[i + 1], inner[i]]; s.face(q if sg > 0 else q[::-1], M["cornice"])
    return s.done(C)

def fountain(C, M, x_wall, yc):
    """wall fountain facing -x: stone back plate with a rounded top, bronze spout, water jet, stone trough with water"""
    s = PB("fountain"); xw = x_wall
    s.box(xw - 0.25, yc - 0.6, 0, xw, yc + 0.6, 1.55, M["ashlar"])
    n = 12
    for k in range(n):                                                       # rounded top
        a0, a1 = math.pi * k / n, math.pi * (k + 1) / n; r = 0.6
        pa = (yc + r * math.cos(a0), 1.55 + r * math.sin(a0)); pb = (yc + r * math.cos(a1), 1.55 + r * math.sin(a1))
        s.face([(xw - 0.25, pa[0], pa[1]), (xw - 0.25, pb[0], pb[1]), (xw - 0.25, yc, 1.55)][::-1], M["ashlar"])
        s.face([(xw - 0.25, pa[0], pa[1]), (xw, pa[0], pa[1]), (xw, pb[0], pb[1]), (xw - 0.25, pb[0], pb[1])], M["ashlar"])
    s.ring((xw - 0.27, yc, 1.62), 0.2, 0.025, M["ashlar"], "x", 16)
    s.cyl((xw - 0.25, yc, 1.05), (xw - 0.42, yc, 1.03), 0.022, M["brass"], 10); s.cyl((xw - 0.25, yc, 1.05), (xw - 0.29, yc, 1.05), 0.06, M["brass"], 10)
    s.cyl((xw - 0.42, yc, 1.03), (xw - 0.47, yc, 0.98), 0.02, M["brass"], 10)
    jet = [V((xw - 0.47 - 0.05 * t - 0.02 * t * t, yc, 0.97 - 0.42 * t)) for t in np.linspace(0, 1, 8)]
    s.tube(jet, 0.009, M["glass"], 8)
    # trough
    x0, x1, y0, y1, h = xw - 0.65, xw - 0.25, yc - 0.8, yc + 0.8, 0.55
    s.box(x0, y0, 0, x1 + 0.02, y0 + 0.1, h, M["ashlar"]); s.box(x0, y1 - 0.1, 0, x1 + 0.02, y1, h, M["ashlar"])
    s.box(x0, y0, 0, x0 + 0.1, y1, h, M["ashlar"]); s.box(x0, y0, 0, x1, y1, 0.12, M["ashlar"])
    s.box(x0 - 0.02, y0 - 0.02, h, x0 + 0.12, y1 + 0.02, h + 0.05, M["granite"])
    s.face([(x0 + 0.1, y0 + 0.1, h - 0.07), (x1, y0 + 0.1, h - 0.07), (x1, y1 - 0.1, h - 0.07), (x0 + 0.1, y1 - 0.1, h - 0.07)], M["water"])
    s.cyl((xw - 0.25, yc - 0.6, 0), (xw - 0.25, yc - 0.6, 0.02), 0.01, M["ashlar"])
    return s.done(C)

def bench(C, M, x_wall, y0, y1, sgn=1):
    """stone bench (poyo) against a wall; sgn = +1 for a wall at x_wall facing +x"""
    s = PB("bench"); xa = x_wall; xb = x_wall + sgn * 0.46
    s.box(min(xa, xb), y0, 0.38, max(xa, xb), y1, 0.46, M["granite"])
    for yy in (y0 + 0.12, y1 - 0.34): s.box(min(xa, xb - sgn * 0.06), yy, 0, max(xa, xb - sgn * 0.06), yy + 0.22, 0.38, M["ashlar"])
    return s.done(C)

# ================================================================= zone A: the street
def zone_a(M, P):
    C = bk.collection("calle"); rs = random.Random(11)
    M["cobble"] = PT.imat("pu_cobblem", PT.cobble_png()[0], None, tile=1.0, rough=0.72, vary=0.06, vscale=0.3)
    cobbles(C, M, "street", -2.2, 2.2, -16.0, 14.0, 0.025, dip=0.015)
    cobbles(C, M, "street_far", -2.2, 2.2, 14.0, 30.5, 0.05, dip=0.015)
    cobbles(C, M, "plaza", -12.0, 12.0, 30.5, 41.0, 0.06)
    cobbles(C, M, "sidestreet", -12.0, -2.2, 18.0, 21.5, 0.06)
    g = PB("gutters")
    for sx in (-1, 1):
        for (ya, yb) in ((-16.0, 18.0), (18.0, 30.5)) if sx < 0 else ((-16.0, 30.5),):
            if sx < 0 and ya == 18.0: ya = 21.5
            g.box(sx * 2.28, ya, -0.02, sx * 2.85, yb, 0.02, M["slab"])
            g.box(sx * 2.2, ya, -0.02, sx * 2.28, yb, 0.034, M["granite"])
    g.done(C)
    # houses: (y0, y1, x_offset, H, floors, tint, zocalo, band, door, shutters, door_x, lamp, forced balcony x)
    WH = "#f6f1e6"
    left = [(-16.0, -10.5, 0.0, 6.4, 2, "#f3d27a", "#c0562a", None, "green", "green"),
            (-10.5, -5.6, 0.12, 6.9, 2, WH, "#2a62c8", "#e8b04a", "blue", "blue"),
            (-5.6, -0.4, 0.0, 6.6, 2, "#f2b8a0", "#7a3e2a", "#f7f3ea", "brown", "green"),
            (-0.4, 4.0, -0.08, 4.3, 1, WH, "#e0a020", None, "teal", "teal"),
            (4.0, 9.2, 0.05, 6.8, 2, WH, "#2a62c8", "#3a80d8", "red", "blue"),
            (9.2, 13.4, 0.0, 7.1, 2, "#f8e6a8", "#b8562a", "#f7f3ea", "green", "green"),
            (13.4, 18.0, 0.1, 6.5, 2, WH, "#16884a", "#e8b04a", "ochre", "green"),
            (21.5, 26.0, 0.0, 6.9, 2, "#f2c0d0", "#2a62c8", "#f7f3ea", "blue", "blue"),
            (26.0, 30.5, 0.08, 5.6, 2, WH, "#c0562a", None, "brown", "red")]
    right = [(-16.0, -10.8, 0.0, 6.7, 2, WH, "#16884a", "#e8b04a", "green", "green"),
             (-10.8, -5.0, -0.1, 7.2, 2, "#a8d4f0", "#1d4fb8", "#f7f3ea", "ochre", "blue"),
             (-5.0, 0.2, 0.0, 6.5, 2, WH, "#c0562a", "#e8b04a", "blue", "ochre"),
             (0.2, 5.0, 0.12, 6.9, 2, "#f3d27a", "#2a62c8", "#f7f3ea", "red", "blue"),
             (5.0, 8.0, 0.0, 6.3, 2, WH, "#16884a", None, "green", "green"),
             (8.0, 11.6, 0.0, 4.4, 1, WH, "#2a62c8", "#3a80d8", "sky", "blue"),
             (11.6, 16.4, -0.08, 7.0, 2, "#f2b8a0", "#16884a", "#f7f3ea", "teal", "green"),
             (16.4, 22.0, 0.0, 6.6, 2, WH, "#e0a020", "#2a62c8", "blue", "blue"),
             (22.0, 26.5, 0.1, 6.3, 2, "#f8e6a8", "#c0562a", None, "red", "red"),
             (26.5, 30.5, 0.0, 6.8, 2, WH, "#2a62c8", "#e8b04a", "green", "blue")]
    lamps = {-10.5: 1, 0.2: 1, 16.4: 1, 13.4: 1, -5.6: 0, 22.0: 1}
    for i, (y0, y1, xo, H, fl, tint, zoc, band, dpt, spt) in enumerate(left):
        W = y1 - y0; bx = ()
        if y0 <= 6.2 <= y1: bx = (6.2 - y0,)
        if y0 <= 12.6 <= y1: bx = (12.6 - y0,)
        house(C, M, f"houseL{i}", (-2.6 - xo, y0, 0), math.radians(90), W, 7.0, H, rs, tint, zoc, band, dpt, spt, fl,
              door_x=None, lamp_x=1 if y0 in lamps else None, balc_force=bx, protos=P, chim=True)
    for i, (y0, y1, xo, H, fl, tint, zoc, band, dpt, spt) in enumerate(right):
        W = y1 - y0; bx = ()
        if y0 <= 6.2 <= y1: bx = (y1 - 6.2,)
        if y0 <= 12.6 <= y1: bx = (y1 - 12.6,)
        house(C, M, f"houseR{i}", (2.6 + xo, y1, 0), math.radians(-90), W, 7.0, H, rs, tint, zoc, band, dpt, spt, fl,
              door_x=(0.75 if y0 == 8.0 else None), lamp_x=1 if y0 in lamps else None, balc_force=bx, protos=P, wins=(y0 != 8.0))
    # the side street on the left (y 18..21.5): side walls of the corner houses are already there; end house facing +x
    house(C, M, "houseSide", (-12.0, 17.5, 0), math.radians(90), 4.5, 4.0, 6.2, rs, "#f3d27a", "#16884a", "#f7f3ea", "red", "green", 2, protos=P)
    # props
    bench(C, M, -2.65, 3.4, 5.3, 1)
    fountain(C, M, 2.6, 8.95)
    signpost(C, M, -2.32, 18.4)
    for (y0_, y1_) in ((6.0, 6.5), (12.4, 12.8)):
        laundry(C, M, (-2.58, y0_, 4.75), (2.58, y1_, 4.75), 0.26, rs, f"laundry{int(y0_)}", ("shirt", "trousers", "towel", "dress", "socks", "shirt", "towel") if y0_ < 10 else ("sheet", "shirt", "socks", "towel", "trousers"))
        hk = PB("laundryhooks")
        for (x_, y_) in ((-2.6, y0_), (2.6, y1_)):
            sg = 1 if x_ < 0 else -1; hk.box(x_, y_ - 0.04, 4.68, x_ + sg * 0.03, y_ + 0.04, 4.82, M["iron"]); hk.cyl((x_, y_, 4.75), (x_ + sg * 0.08, y_, 4.75), 0.008, M["iron"], 6)
            hk.ring((x_ + sg * 0.08, y_, 4.75), 0.02, 0.005, M["iron"], "y", 8)
        hk.done(C)
    # pots on the ground by the doors / bench, a few big ones
    for (x, y, k) in ((-2.3, 3.3, 0), (-2.35, 6.05, 1), (2.3, 4.1, 2), (2.32, 10.4, 0), (2.25, 11.2, 1), (-2.3, 9.9, 2), (-2.32, 14.5, 0), (2.3, -1.3, 1), (-2.3, -4.2, 2), (2.3, 17.9, 0)):
        place(C, P["big"][k], TRS((x, y, 0.0), rs.uniform(0, 6.28)), "bigpot")
    for (x, y) in ((-2.3, 0.6), (-2.28, 1.0), (2.28, 2.2), (2.3, 2.55), (-2.3, 11.6), (2.3, 13.3), (2.28, 13.7), (-2.3, 15.0), (2.28, -3.2), (-2.3, -2.0), (-2.27, 19.2), (2.3, 7.4)):
        place(C, P["pot"][rs.randrange(len(P["pot"]))], TRS((x, y, 0.0), rs.uniform(0, 6.28), rs.uniform(0.9, 1.15)), "pot")
    # bougainvillea over a doorway on the right and a climbing one on the left
    b = PB("bougainvA", TRS((2.6, 4.2, 0), math.radians(-90)))
    PP.bougainvillea(b, rs, M, [(0.2, 2.4, 0.5), (0.0, 3.0, 0.7), (-0.7, 3.25, 0.6), (-1.4, 3.15, 0.45), (0.3, 1.2, 0.3), (0.35, 0.6, 0.22)], 2600)
    b.cyl((0.3, -0.06, 0), (0.25, -0.08, 2.6), 0.03, M["bark"], 6); b.done(C)
    b = PB("bougainvB", TRS((-2.6, 15.2, 0), math.radians(90)))
    PP.bougainvillea(b, rs, M, [(0.0, 2.6, 0.55), (0.6, 3.1, 0.6), (1.2, 2.9, 0.45), (-0.4, 3.0, 0.4), (0.0, 1.4, 0.25)], 2000)
    b.cyl((0.0, -0.06, 0), (0.05, -0.08, 2.5), 0.03, M["bark"], 6); b.done(C)
    # street clutter: rush chairs out by a door, weeds at the foot of the walls, cables across the street
    for (cx, cy, yaw, pm) in ((2.12, -2.55, math.radians(-75), M["paint"]["green"]), (2.15, -1.75, math.radians(-110), M["paint"]["blue"])):
        ch = PB("chair"); PP.rush_chair(ch, M, pm, rs); place(C, ch.mesh(), TRS((cx, cy, 0.02), yaw), "rushChair")
    w = PB("weeds")
    tp = [(sx * rs.uniform(2.55, 2.6), y) for y in np.arange(-16, 30, 0.7) for sx in (-1, 1) if rs.random() < 0.45]
    tp += [(rs.uniform(-2.1, 2.1), rs.uniform(-16, 30)) for k in range(25)]
    PP.tufts(w, M, rs, tp, 9, 0.13); w.done(C)
    cb = PB("cables")
    for (y0_, y1_, z_) in ((1.8, 2.6, 5.9), (9.6, 9.2, 5.7), (17.0, 17.8, 5.95)):
        a, b = V((-2.6, y0_, z_)), V((2.6, y1_, z_)); cb.tube([a.lerp(b, t) - V((0, 0, 0.35 * 4 * t * (1 - t))) for t in np.linspace(0, 1, 16)], 0.006, M["black"], 5)
    cb.done(C)
    plaza(C, M, P, rs)
    backrows(C, M, P, rs)

def plaza(C, M, P, rs):
    s = PB("church"); Y = 40.5; A = M["ashlar"]
    # nave front (gable) and body
    s.box(-5.5, Y, 0, 5.5, Y + 18, 9.5, A)
    s.face([(-5.5, Y - 0.001, 9.5), (5.5, Y - 0.001, 9.5), (0, Y - 0.001, 12.4)], A)
    sr = PB("churchroof", Matrix.Translation(V((5.5, Y, 0))) @ Matrix.Rotation(math.radians(90), 4, "Z"))
    PP.roof_slope(sr, M, -0.3, 18.3, -0.3, 9.4, 1, math.radians(28), 6.6, rs, 1.4); PP.roof_slope(sr, M, -0.3, 18.3, 11.3, 9.4, -1, math.radians(28), 6.6, rs, 1.4)
    PP.ridge(sr, M, -0.3, 18.3, 5.5, 12.55, rs, 1.4); sr.done(C)
    # portal: recessed arch with voussoirs and a studded door
    for k in range(4):
        r = 1.1 + k * 0.18; yy = Y - 0.05 * (4 - k)
        s.box(-r, yy - 0.18, 0, -r + 0.18, Y, 2.6, A); s.box(r - 0.18, yy - 0.18, 0, r, Y, 2.6, A)
        PP.PB.arc(s, (0, yy - 0.09, 2.6), r - 0.09, 0, math.pi, 0.09, A, "y", 14, 6)
    s.box(-1.05, Y - 0.06, 0, 1.05, Y - 0.02, 2.55, M["paint"]["brown"])
    s.face([(-1.05, Y - 0.061, 2.55), (1.05, Y - 0.061, 2.55), (0, Y - 0.061, 3.5)], M["dark"])
    for zz in np.arange(0.3, 2.5, 0.35):
        for xx in np.arange(-0.9, 0.95, 0.3): s.sphere((xx, Y - 0.065, zz), 0.016, M["iron"], 6, 4)
    s.box(-2.2, Y - 0.7, 0, 2.2, Y - 0.0, 0.17, M["granite"]); s.box(-1.9, Y - 0.4, 0.17, 1.9, Y, 0.34, M["granite"])
    s.ring((0, Y - 0.05, 6.4), 0.9, 0.12, A, "y", 24); s.cyl((0, Y + 0.05, 6.4), (0, Y - 0.02, 6.4), 0.85, M["glass"], 24)
    for k in range(8):
        a = k * math.pi / 4; s.cyl((0, Y - 0.04, 6.4), (0.85 * math.cos(a), Y - 0.04, 6.4 + 0.85 * math.sin(a)), 0.03, A, 5)
    s.face([(-0.9, Y + 0.1, 5.5), (0.9, Y + 0.1, 5.5), (0.9, Y + 0.1, 7.3), (-0.9, Y + 0.1, 7.3)], M["dark"])
    # bell tower
    tx0, tx1, ty0, ty1 = 5.5, 9.5, Y, Y + 4.0
    s.box(tx0, ty0, 0, tx1, ty1, 15.0, A); s.box(tx0 - 0.15, ty0 - 0.15, 15.0, tx1 + 0.15, ty1 + 0.15, 15.3, A)
    for (a, b) in ((tx0, tx0 + 0.7), (tx1 - 0.7, tx1)):
        for (c, d) in ((ty0, ty0 + 0.7), (ty1 - 0.7, ty1)): s.box(a, c, 15.3, b, d, 19.0, A)
    s.box(tx0 + 0.7, ty0 + 0.7, 15.3, tx1 - 0.7, ty1 - 0.7, 15.4, A)
    for (a, b, c, d) in ((tx0 + 0.7, tx1 - 0.7, ty0, ty0 + 0.25), (tx0 + 0.7, tx1 - 0.7, ty1 - 0.25, ty1), (tx0, tx0 + 0.25, ty0 + 0.7, ty1 - 0.7), (tx1 - 0.25, tx1, ty0 + 0.7, ty1 - 0.7)):
        s.box(a, c, 18.0, b, d, 19.0, A)
    PP.PB.arc(s, (7.5, ty0 + 0.12, 18.0), 1.2, 0, math.pi, 0.12, A, "y", 12, 6)
    s.box(tx0 - 0.15, ty0 - 0.15, 19.0, tx1 + 0.15, ty1 + 0.15, 19.4, A)
    bx, by = 7.5, Y + 2.0
    s.cyl((bx, by, 17.0), (bx, by, 17.9), 0.32, M["brass"], 18, r1=0.18); s.cyl((bx, by, 16.95), (bx, by, 17.05), 0.36, M["brass"], 18); s.box(bx - 0.5, by - 0.05, 17.9, bx + 0.5, by + 0.05, 18.05, M["wood"])
    for k in range(10):                                                     # pyramidal tiled roof
        z0 = 19.4 + k * 0.38; f = 1 - k / 10; f1 = 1 - (k + 1) / 10; hw0 = 2.3 * f; hw1 = 2.3 * f1
        for sx, sy in ((0, -1), (0, 1), (-1, 0), (1, 0)):
            if sy: pts = [(7.5 - hw0, by + sy * hw0, z0), (7.5 + hw0, by + sy * hw0, z0), (7.5 + hw1, by + sy * hw1, z0 + 0.38), (7.5 - hw1, by + sy * hw1, z0 + 0.38)]
            else: pts = [(7.5 + sx * hw0, by - hw0, z0), (7.5 + sx * hw0, by + hw0, z0), (7.5 + sx * hw1, by + hw1, z0 + 0.38), (7.5 + sx * hw1, by - hw1, z0 + 0.38)]
            s.face(pts if (sy < 0 or sx > 0) else pts[::-1], M["tiles"][k % 6])
    s.cyl((7.5, by, 23.2), (7.5, by, 24.6), 0.03, M["iron"], 6)
    for k in range(40):                                                     # stork nest of twigs on the top
        a = rs.uniform(0, 6.28); r = rs.uniform(0.35, 0.6); b2 = a + rs.uniform(0.6, 1.4)
        s.cyl((7.5 + r * math.cos(a), by + r * math.sin(a), 23.25 + rs.uniform(0, .3)), (7.5 + r * math.cos(b2), by + r * math.sin(b2), 23.25 + rs.uniform(0, .3)), 0.025, M["bark"], 4)
    s.sphere((7.5, by, 24.65), 0.05, M["brass"], 8, 5)
    s.done(C)
    # plaza: orange trees, benches, lamps, a stone cross-free fountain basin in the middle
    t = PB("plazatrees")
    for (x, y) in ((-7.5, 33.5), (8.0, 34.0), (-9.5, 38.5)):
        PP.tree(t, rs, M, x, y, 2.3, 1.25, 3200, M["leaf"], "ell", 0.13, 0.055, 80, M["orange"], 0.045)
        t.cyl((x, y, 0), (x, y, 0.45), 0.6, M["cornice"], 16); t.cyl((x, y, 0.4), (x, y, 0.47), 0.55, M["soil"], 16)
    t.done(C)
    f = PB("plazafountain"); f.cyl((0, 34.5, 0), (0, 34.5, 0.55), 1.4, M["ashlar"], 24); f.cyl((0, 34.5, 0.47), (0, 34.5, 0.5), 1.25, M["water"], 24)
    f.cyl((0, 34.5, 0.5), (0, 34.5, 1.5), 0.15, M["ashlar"], 12); f.cyl((0, 34.5, 1.5), (0, 34.5, 1.65), 0.55, M["ashlar"], 18, r1=0.3); f.sphere((0, 34.5, 1.8), 0.15, M["ashlar"], 12, 8)
    for k in range(4):
        a = k * math.pi / 2; f.tube([V((0.3 * math.cos(a) * t_ * 2.5 if False else (0.2 + 0.9 * t_) * math.cos(a), 34.5 + (0.2 + 0.9 * t_) * math.sin(a), 1.6 + 0.3 * t_ - 1.4 * t_ * t_)) for t_ in np.linspace(0, 1, 7)], 0.012, M["glass"], 6)
    f.done(C)

def backrows(C, M, P, rs):
    """the rest of the village: back-to-back rows, a parallel street on each side, roofs for the high views"""
    tints = ["#f6f1e6", "#f6f1e6", "#f3d27a", "#f2b8a0", "#f6f1e6", "#a8d4f0", "#f8e6a8", "#f6f1e6", "#f2c0d0"]
    zocs = ["#2a62c8", "#16884a", "#c0562a", "#e0a020", None]
    paints = list(M["paint"].keys())
    k = 0
    for side in (-1, 1):
        for (xf, facing, y0, y1, D) in ((16.1, side, -22, 46, 6.4), (20.6, -side, -22, 46, 7.0)):
            y = y0
            while y < y1:
                W = rs.uniform(4.2, 7.0)
                if side < 0 and 17.0 < y + W and y < 22.5 and xf < 17: y = 22.5; continue
                if y + W > 30.0 and y < 41.5 and xf < 17: y = 41.5; continue
                H = rs.choice([4.3, 6.2, 6.6, 7.0]); fl = 1 if H < 5 else 2
                X = side * xf
                if facing == side: org, yaw = (X, y + W, 0) if side > 0 else (X, y, 0), (math.radians(90) if side > 0 else math.radians(-90))
                else: org, yaw = (X, y, 0) if side > 0 else (X, y + W, 0), (math.radians(90) if side < 0 else math.radians(-90))
                # the facade must face 'facing': yaw +90 faces +x, yaw -90 faces -x
                yaw = math.radians(90) if facing > 0 else math.radians(-90)
                org = (X, y, 0) if facing > 0 else (X, y + W, 0)
                house(C, M, f"back{k}", org, yaw, W, D, H, rs, rs.choice(tints), rs.choice(zocs), None, rs.choice(paints), rs.choice(paints), fl,
                      lite=True, ts=1.5, plants=False, chim=True, cable=False)
                k += 1; y += W
    # parallel streets (flat cobbles) and the ground between
    g = PB("backstreets")
    for side in (-1, 1):
        a, b = sorted((side * 16.1, side * 20.6)); g.face([(a, -22, 0.005), (b, -22, 0.005), (b, 46, 0.005), (a, 46, 0.005)], M["cobble"])
    g.done(C)
    # beyond the church: more rows of houses along x (back to back), streets between (the village goes on to the gardens)
    k = 0
    for (fy, face, D) in ((55.3, 1, 6.0), (62.0, -1, 6.0), (74.0, 1, 5.8), (80.5, -1, 6.0)):
        x = -30.0
        while x < 30.0:
            W = rs.uniform(4.5, 7.5)
            if fy < 63 and -8.0 < x + W and x < 12.0: x = 12.0; continue
            org, yaw = ((x, fy, 0), 0.0) if face < 0 else ((x + W, fy, 0), math.pi)
            house(C, M, f"backN{k}", org, yaw, W, D, rs.choice([4.3, 6.2, 6.6]), rs, rs.choice(tints), rs.choice(zocs), None, rs.choice(paints), rs.choice(paints), 2,
                  lite=True, ts=1.6, plants=False, chim=True, cable=False, antenna_p=0.2); k += 1
            x += W + (0.0 if rs.random() < 0.8 else 4.0)
    g = PB("northstreets")
    for (a, b) in ((55.3, 62.0), (74.0, 80.5)): g.face([(-32, a, 0.005), (32, a, 0.005), (32, b, 0.005), (-32, b, 0.005)], M["cobble"])
    g.done(C)

# ================================================================= zone B: the garden wall
def ground_mat(M):
    """garden earth with a lighter trodden path along x = 0 (object space = world)"""
    ec, eh = PT.earth_png(); m, nt, out = bk._nodes("pu_huertoground"); N = nt.nodes.new; lk = nt.links.new
    bs = N("ShaderNodeBsdfPrincipled"); bs.inputs["Roughness"].default_value = 0.95; bs.inputs["Specular IOR Level"].default_value = 0.25
    vec = PT._uvmap(nt, 2.0); tc = PT._img(nt, ec, vec); th = PT._img(nt, eh, vec, nc=True)
    geo = N("ShaderNodeNewGeometry"); sp = N("ShaderNodeSeparateXYZ"); lk(geo.outputs["Position"], sp.inputs[0])
    ab = N("ShaderNodeMath"); ab.operation = "ABSOLUTE"; lk(sp.outputs["X"], ab.inputs[0])
    nz = N("ShaderNodeTexNoise"); nz.inputs["Scale"].default_value = 1.3; nz.inputs["Detail"].default_value = 4; lk(geo.outputs["Position"], nz.inputs["Vector"])
    ad = N("ShaderNodeMath"); ad.operation = "MULTIPLY_ADD"; ad.inputs[1].default_value = 0.5; lk(nz.outputs["Fac"], ad.inputs[0]); lk(ab.outputs[0], ad.inputs[2])
    mr = N("ShaderNodeMapRange"); mr.inputs["From Min"].default_value = 1.55; mr.inputs["From Max"].default_value = 1.95; mr.inputs["To Min"].default_value = 1.0; mr.inputs["To Max"].default_value = 0.0; lk(ad.outputs[0], mr.inputs["Value"])
    c1 = PT._tint(nt, tc.outputs["Color"], "#c89878"); c2 = PT._tint(nt, tc.outputs["Color"], (1.75, 1.5, 1.2))
    mx = N("ShaderNodeMix"); mx.data_type = "RGBA"; lk(mr.outputs["Result"], mx.inputs["Factor"]); lk(c1, mx.inputs[6]); lk(c2, mx.inputs[7])
    c = PT._vary(nt, mx.outputs[2], 0.08, 0.35); lk(c, bs.inputs["Base Color"])
    bp = N("ShaderNodeBump"); bp.inputs["Strength"].default_value = 0.7; bp.inputs["Distance"].default_value = 0.02; lk(th.outputs["Color"], bp.inputs["Height"]); lk(bp.outputs["Normal"], bs.inputs["Normal"])
    lk(bs.outputs["BSDF"], out.inputs["Surface"]); return m

def tapia(C, M, rs, Y=100.0, X0=-9.0, X1=9.0, HT=1.42, T=0.25):
    """the garden wall: rubble + lime plaster faces with real relief, mortar cap, two-slope tile coping"""
    tc, th = PT.tapia_png(); H_ = heightmap(th); mat = PT.imat("pu_tapiam", tc, th, tile=1.0, rough=0.9, bstr=0.5, bdist=0.006, grime=0.5, grime_h=0.7, vary=0.06, vscale=0.4)
    lo = PT.tnoise(256, 2.4, 61)
    nt = mat.node_tree; bsd = [n for n in nt.nodes if n.type == "BSDF_PRINCIPLED"][0]; src = bsd.inputs["Base Color"].links[0].from_socket
    geo = nt.nodes.new("ShaderNodeNewGeometry"); sp = nt.nodes.new("ShaderNodeSeparateXYZ"); nt.links.new(geo.outputs["Position"], sp.inputs[0])
    nz = nt.nodes.new("ShaderNodeTexNoise"); nz.inputs["Scale"].default_value = 3.0; nz.inputs["Detail"].default_value = 2
    sv = nt.nodes.new("ShaderNodeVectorMath"); sv.operation = "MULTIPLY"; sv.inputs[1].default_value = (6.0, 6.0, 0.4); nt.links.new(geo.outputs["Position"], sv.inputs[0]); nt.links.new(sv.outputs[0], nz.inputs["Vector"])
    ad = nt.nodes.new("ShaderNodeMath"); ad.operation = "MULTIPLY_ADD"; ad.inputs[1].default_value = 0.5; nt.links.new(nz.outputs["Fac"], ad.inputs[0]); nt.links.new(sp.outputs["Z"], ad.inputs[2])
    mr = nt.nodes.new("ShaderNodeMapRange"); mr.inputs["From Min"].default_value = HT - 0.05; mr.inputs["From Max"].default_value = HT + 0.45; mr.inputs["To Min"].default_value = 0.0; mr.inputs["To Max"].default_value = 0.55
    nt.links.new(ad.outputs[0], mr.inputs["Value"])
    mx = nt.nodes.new("ShaderNodeMix"); mx.data_type = "RGBA"; mx.blend_type = "MULTIPLY"; nt.links.new(mr.outputs["Result"], mx.inputs["Factor"]); nt.links.new(src, mx.inputs[6]); mx.inputs[7].default_value = (0.42, 0.42, 0.34, 1)
    nt.links.new(mx.outputs[2], bsd.inputs["Base Color"])
    for side, yy, stp in ((-1, Y - T, 0.02), (1, Y + T, 0.04)):
        xs = np.arange(X0, X1 + 1e-6, stp); zs = np.arange(0.0, HT + 1e-6, stp)
        X, Z = np.meshgrid(xs, zs); hgt = sample(H_, X / 4.0 + (0.37 if side > 0 else 0), Z / 4.0)
        bulge = (lo[((Z / 6) % 1 * 255).astype(int), ((X / 12) % 1 * 255).astype(int)] - 0.5) * 0.05
        Yv = yy + side * (0.035 * (hgt - 0.5) + bulge)
        co = np.stack([X, Yv, Z], -1).reshape(-1, 3).astype(np.float32); nx = len(xs); nz = len(zs)
        i = np.arange(nx - 1); j = np.arange(nz - 1); I, J = np.meshgrid(i, j); a = (J * nx + I).ravel()
        quads = np.stack([a, a + 1, a + 1 + nx, a + nx], -1) if side < 0 else np.stack([a, a + nx, a + 1 + nx, a + 1], -1)
        me = bpy.data.meshes.new(f"tapia{side}"); me.vertices.add(len(co)); me.vertices.foreach_set("co", co.ravel())
        me.loops.add(quads.size); me.loops.foreach_set("vertex_index", quads.ravel().astype(np.int32))
        me.polygons.add(len(quads)); me.polygons.foreach_set("loop_start", (np.arange(len(quads)) * 4).astype(np.int32)); me.polygons.foreach_set("loop_total", np.full(len(quads), 4, np.int32))
        uv = me.uv_layers.new(name="UVMap"); vi = quads.ravel(); uu = np.stack([co[vi, 0] / 4.0 + (0.37 if side > 0 else 0), co[vi, 2] / 4.0], -1); uv.data.foreach_set("uv", uu.ravel().astype(np.float32))
        me.polygons.foreach_set("use_smooth", np.ones(len(quads), bool)); me.update(calc_edges=True); me.materials.append(mat)
        ob = bpy.data.objects.new(f"tapia_face{'N' if side < 0 else 'S'}", me); C.objects.link(ob)
    s = PB("tapia_top")
    for x in (X0, X1): s.face([(x, Y - T, 0), (x, Y + T, 0), (x, Y + T, HT), (x, Y - T, HT)], mat)
    s.box(X0 - 0.03, Y - T - 0.04, HT - 0.02, X1 + 0.03, Y + T + 0.04, HT + 0.05, M["cornice"])
    th_ = math.radians(20); ov = 0.1; Ls = (T + ov) / math.cos(th_)
    PP.roof_slope(s, M, X0 - 0.05, X1 + 0.05, Y - T - ov, HT + 0.05, 1, th_, Ls, rs, 1.0)
    PP.roof_slope(s, M, X0 - 0.05, X1 + 0.05, Y + T + ov, HT + 0.05, -1, th_, Ls, rs, 1.0)
    PP.ridge(s, M, X0 - 0.05, X1 + 0.05, Y, HT + 0.05 + (T + ov) * math.tan(th_) + 0.06, rs)
    # side garden walls (lower), running back towards the house
    for x in (X0, X1):
        sg = -1 if x < 0 else 1
        s.box(x - 0.22 * (sg > 0) + 0.0, 89.0, 0, x + 0.22 * (sg < 0), Y - T, 1.05, mat)
        s.box(x - 0.25 * (sg > 0) - 0.03, 89.0, 1.05, x + 0.25 * (sg < 0) + 0.03, Y - T, 1.12, M["cornice"])
    s.done(C)
    return HT

def coop(C, M, rs, x0, y0):
    """chicken coop: a wooden hut on legs with a tiled roof and a wire run in front, three hens"""
    s = PB("coop"); W_, D_ = 1.4, 1.0; x1, y1 = x0 + W_, y0 + D_; z0, z1 = 0.35, 1.25
    wood = M["paint"]["red"]; ow = M["oldwood"]
    for (x, y) in ((x0, y0), (x1, y0), (x0, y1), (x1, y1)): s.box(x - 0.04, y - 0.04, 0, x + 0.04, y + 0.04, z0, ow)
    s.box(x0, y0, z0, x1, y1, z0 + 0.04, ow)
    s.box(x0, y0, z0 + 0.04, x1, y0 + 0.03, z1, wood); s.box(x0, y1 - 0.03, z0 + 0.04, x1, y1, z1 + 0.25, wood)
    s.box(x0, y0, z0 + 0.04, x0 + 0.03, y1, z1, wood); s.box(x1 - 0.03, y0, z0 + 0.04, x1, y1, z1, wood)
    s.box(x0 + 0.45, y0 - 0.005, z0 + 0.1, x0 + 0.8, y0 + 0.01, z0 + 0.5, M["dark"])
    s.box(x0 + 0.42, y0 - 0.03, z0 + 0.08, x0 + 0.83, y0, z0 + 0.12, ow); s.box(x0 + 0.42, y0 - 0.03, z0 + 0.5, x0 + 0.83, y0, z0 + 0.54, ow)
    for k in range(7): s.box(x0 + 0.47, y0 - 0.06 - k * 0.07, z0 + 0.06 - k * 0.05, x0 + 0.78, y0 - 0.0 - k * 0.07, z0 + 0.08 - k * 0.05, ow)
    sc_ = PB("coop_roof", Matrix.Translation(V((x0, y0, 0))))
    PP.roof_slope(sc_, M, -0.1, W_ + 0.1, -0.15, z1, 1, math.radians(14), (D_ + 0.3) / math.cos(math.radians(14)), rs, 0.8, True)
    sc_.done(C)
    s.face([(x0, y0, z1), (x0, y1, z1 + 0.25), (x0, y0, z1 + 0.0)], wood)
    # run: posts, rails and chicken wire towards +x
    rx0, rx1 = x1, x1 + 1.6
    for (x, y) in ((rx1, y0 - 0.6), (rx1, y1), (x1 + 0.8, y0 - 0.6)): s.box(x - 0.03, y - 0.03, 0, x + 0.03, y + 0.03, 1.0, ow)
    s.box(x1, y0 - 0.63, 0.97, rx1, y0 - 0.57, 1.0, ow); s.box(rx1 - 0.03, y0 - 0.6, 0.97, rx1 + 0.03, y1, 1.0, ow)
    s.face([(x1, y0 - 0.6, 0), (rx1, y0 - 0.6, 0), (rx1, y0 - 0.6, 0.97), (x1, y0 - 0.6, 0.97)], M["wire"])
    s.face([(rx1, y0 - 0.6, 0), (rx1, y1, 0), (rx1, y1, 0.97), (rx1, y0 - 0.6, 0.97)], M["wire"])
    s.cyl((x1 + 0.5, y0 - 0.2, 0), (x1 + 0.5, y0 - 0.2, 0.06), 0.13, M["zinc"], 14); s.cyl((x1 + 0.5, y0 - 0.2, 0.045), (x1 + 0.5, y0 - 0.2, 0.05), 0.12, M["water"], 14)
    for (hx, hy, yaw, c) in ((x1 + 0.9, y0 - 0.2, 2.6, 0), (x1 + 0.35, y0 + 0.45, 0.6, 1), (x0 - 0.6, y0 - 0.9, -0.8, 0), (x0 + 0.4, y0 - 1.4, 2.0, 2)):
        PP.hen(s, M, hx, hy, yaw, M["hen"][c], rs)
    s.done(C)

def scarecrow(C, M, rs, x, y):
    s = PB("scarecrow"); ow = M["oldwood"]
    s.cyl((x, y, -0.1), (x, y, 1.75), 0.035, ow, 8); s.cyl((x - 0.7, y, 1.35), (x + 0.7, y, 1.35), 0.03, ow, 8)
    shirt = M["fabric"][10]; s.cyl((x, y, 0.85), (x, y, 1.45), 0.2, shirt, 14, r1=0.23)
    for sg in (-1, 1): s.cyl((x, y, 1.36), (x + sg * 0.62, y, 1.33), 0.085, shirt, 10, r1=0.07)
    s.cyl((x, y, 0.5), (x, y, 0.88), 0.17, M["fabric"][2], 12, r1=0.2)
    for sg in (-1, 1): s.cyl((x + sg * 0.08, y, 0.0), (x + sg * 0.09, y, 0.55), 0.075, M["fabric"][2], 10)
    straw = M["cane"]
    for k in range(14):
        sg = 1 if k % 2 else -1; a = rs.uniform(-0.6, 0.6); s.cyl((x + sg * 0.66, y, 1.33), (x + sg * (0.78 + rs.uniform(0, .06)), y + rs.uniform(-.08, .08), 1.33 + a * 0.15), 0.006, straw, 4)
    s.sphere((x, y, 1.62), 0.15, M["sack"], 14, 9, (1, 1, 1.1)); s.cyl((x, y, 1.47), (x, y, 1.52), 0.06, M["cord"], 8)
    s.cyl((x, y, 1.72), (x, y, 1.75), 0.32, M["straw"], 20); s.cyl((x, y, 1.74), (x, y, 1.92), 0.15, M["straw"], 16, r1=0.12)
    s.cyl((x, y, 1.75), (x, y, 1.8), 0.155, M["fabric"][0], 16)
    s.box(x - 0.08, y - 0.205, 1.05, x + 0.02, y - 0.19, 1.15, M["fabric"][1])
    s.done(C)

def zone_b(M, P):
    C = bk.collection("huerto"); rs = random.Random(21); Y = 100.0
    gm = ground_mat(M); M["huertoground"] = gm
    eh = heightmap(PT.T("pu_earth_h"))
    def zf(X, Yy):
        z = 0.02 * sample(eh, X / 2.0, Yy / 2.0) - 0.015
        return np.where(np.abs(X) < 1.6, z * 0.5, z)
    grid(C, "huerto_ground", np.arange(-10.0, 10.0001, 0.05), np.arange(89.0, 112.0001, 0.05), zf, gm, 2.0)
    HT = tapia(C, M, rs)
    s = PB("huerto")
    # near side: beds parallel to the wall on both sides of the path (|x| 1.9..5.9 right, 1.9..5.4 left)
    rows = [(98.75, "lett"), (98.2, "red"), (97.6, "pep"), (97.0, "cab"), (96.4, "lett"), (95.8, "onion"), (95.2, "mix")]
    for sx, xa, xb in ((1, 1.9, 5.9), (-1, 1.9, 5.4)):
        for (yr, kind) in rows:
            s.M = Matrix.Rotation(-math.pi / 2, 4, "Z"); PP.mound(s, M, -yr, xa * (sx > 0) - xb * (sx < 0), xb * (sx > 0) - xa * (sx < 0), 0.44, 0.1); s.M = None
            xs_ = np.arange(xa + 0.15, xb - 0.1, 0.34 if kind != "cab" else 0.5)
            for x in xs_:
                X = sx * x + rs.uniform(-.03, .03); Yy = yr + rs.uniform(-.03, .03)
                if kind == "lett": PP.lettuce(s, rs, M, X, Yy)
                elif kind == "red": PP.lettuce(s, rs, M, X, Yy, red=True)
                elif kind == "mix": PP.lettuce(s, rs, M, X, Yy, red=(rs.random() < 0.4), R=0.13)
                elif kind == "pep": PP.pepper_plant(s, rs, M, X, Yy, rs.uniform(0.45, 0.6))
                elif kind == "cab":
                    for k in range(16):
                        a = k * 2.4; e = math.radians(10 + 50 * k / 16); t = V((math.cos(a) * math.cos(e), math.sin(a) * math.cos(e), math.sin(e)))
                        s.leaf((X, Yy, 0.08), V((-math.cos(a) * math.sin(e), -math.sin(a) * math.sin(e), math.cos(e))), t, 0.2 * (1 - 0.4 * k / 16), 0.17 * (1 - 0.4 * k / 16), M["cabbage"][k % 2], "round", 0.3)
                    s.sphere((X, Yy, 0.15), 0.09, M["cabbage"][1], 10, 6)
            if kind == "onion": PP.tufts(s, {"weed": M["onion"]}, rs, [(sx * x, yr) for x in np.arange(xa + 0.1, xb - 0.05, 0.17)], 7, 0.3)
    s.M = Matrix.Rotation(-math.pi / 2, 4, "Z"); PP.tomato_row(s, rs, M, -94.3, -5.4, -2.2); s.M = None      # tomatoes in front (left)
    PP.tomato_row(s, rs, M, 6.7, 94.4, 99.0); PP.tomato_row(s, rs, M, 7.55, 94.4, 99.0)                   # and at the far right
    PP.tree(s, rs, M, 8.0, 93.2, 2.0, 1.15, 3600, M["leaf"], "ell", 0.12, 0.05, 70, M["lemon"], 0.042)
    PP.well(s, M, 4.1, 93.1, rs)
    PP.ladder(s, M, 5.3, 99.05, Y - 0.26, HT + 0.1)
    PP.wheelbarrow(s, M, 2.6, 93.8, math.radians(160), rs)
    scarecrow(C, M, rs, -7.3, 95.6)
    coop(C, M, rs, -8.7, 98.5)
    s.box(-2.24, Y - 0.29, 0.42, -2.16, Y - 0.25, 0.5, M["brass"]); s.cyl((-2.2, Y - 0.26, 0.46), (-2.2, Y - 0.34, 0.46), 0.012, M["brass"], 8)
    s.cyl((-2.2, Y - 0.34, 0.46), (-2.2, Y - 0.36, 0.42), 0.011, M["brass"], 8)
    PP.coil(s, M, -2.5, 99.27, 0.22, 3.2, M["hose"], tail=[(-2.9, 99.05, 0.012), (-4.2, 99.0, 0.012), (-5.0, 98.5, 0.012)])
    s.tube([V((-2.2, Y - 0.36, 0.42)), V((-2.24, Y - 0.38, 0.2)), V((-2.3, Y - 0.45, 0.03)), V((-2.4, 99.4, 0.015))], 0.012, M["hose"], 6)
    s.cyl((-6.4, 96.7, 0), (-6.4, 96.7, 0.85), 0.29, M["drum"], 18); s.cyl((-6.4, 96.7, 0.85), (-6.4, 96.7, 0.86), 0.27, M["water"], 18)
    for z in (0.25, 0.6): s.cyl((-6.4, 96.7, z), (-6.4, 96.7, z + 0.03), 0.295, M["drum"], 18)
    PP.watering_can(s, M, -1.75, 96.6, 0.4)
    for k, (x, y) in enumerate(((-1.72, 95.0), (1.75, 99.35), (-1.7, 99.45))):
        place(C, P["pot"][k], TRS((x, y, 0), rs.uniform(0, 6)), "pot")
    # wild flowers at the foot of the wall (poppies, daisies) and a horseshoe nailed to the wall
    for k in range(70):
        x = rs.uniform(1.6, 8.8) * rs.choice((-1, 1)); y = (Y - 0.3 - rs.uniform(0, 0.25)) if k % 2 else (Y + 0.3 + rs.uniform(0, 0.25)); hh = rs.uniform(0.2, 0.45)
        s.cyl((x, y, 0), (x + rs.uniform(-.04, .04), y, hh), 0.003, M["stem"], 4)
        fm = M["poppy"] if rs.random() < 0.6 else M["daisy"]
        for j in range(5):
            a = 2 * math.pi * j / 5; s.leaf((x, y, hh), (0.1 * math.cos(a), 0.1 * math.sin(a), 1), (math.cos(a), math.sin(a), 0.3), 0.03, 0.03, fm, "round", 0.3)
        s.sphere((x, y, hh + 0.006), 0.008, M["black"] if fm is M["poppy"] else M["sfpetal"], 6, 4)
    s.arc((0.95, Y - 0.27, 1.05), 0.06, -math.pi * 0.15, math.pi * 1.15, 0.009, M["iron"], "y", 10)
    # weeds along the wall foot, path edges and beds
    tp = [(x, 99.68 - rs.uniform(0, 0.12)) for x in np.arange(-8.8, 8.8, 0.3) if rs.random() < 0.85 and abs(x) > 1.55] + [(x, 100.32 + rs.uniform(0, 0.12)) for x in np.arange(-8.8, 8.8, 0.3) if rs.random() < 0.85 and abs(x) > 1.55]
    tp += [(sx * rs.uniform(1.55, 1.85), y) for y in np.arange(89.5, 110, 0.4) for sx in (-1, 1) if rs.random() < 0.7]
    PP.tufts(s, M, rs, tp, 30, 0.2)
    # far side: fig tree, orange tree, bean teepees, sunflowers
    PP.tree(s, rs, M, 3.1, 103.6, 2.5, 2.1, 5200, M["figleaf"], "lobed", 0.2, 0.18, 40, M["fig"], 0.03, sz=(1, 1, 0.8))
    PP.tree(s, rs, M, -5.4, 104.2, 2.1, 1.25, 3600, M["leaf"], "ell", 0.12, 0.05, 75, M["orange"], 0.045)
    for (x, y) in ((-2.7, 102.2), (-3.4, 106.4), (-2.6, 108.6)): PP.teepee(s, M, rs, x, y)
    for i, x in enumerate(np.arange(5.2, 8.9, 0.55)): PP.sunflower(s, M, rs, x, 101.3 + rs.uniform(-.15, .15), rs.uniform(1.6, 2.1))
    for x in np.arange(-8.0, -4.0, 0.6):
        for y in np.arange(101.2, 103.0, 0.6): PP.pepper_plant(s, rs, M, x + rs.uniform(-.05, .05), y, 0.4)
    s.done(C)
    # the village around: house backs beyond the garden, a house at the left, a shed at the right
    tints = ["#f6f1e6", "#f3d27a", "#f6f1e6", "#f2b8a0", "#f6f1e6"]
    x = -18.0; k = 0
    while x < 18:
        W = rs.uniform(4.5, 6.5)
        house(C, M, f"hb{k}", (x, 113.0, 0), 0.0, W, 7.0, rs.choice([4.3, 6.4, 6.8]), rs, rs.choice(tints), rs.choice(["#2a62c8", "#16884a", "#c0562a"]), None,
              rs.choice(["blue", "green", "brown"]), rs.choice(["green", "blue"]), 2, lite=True, ts=1.2, plants=False)
        x += W; k += 1
    house(C, M, "hbL", (-11.6, 91.0, 0), math.radians(90), 10.0, 7.0, 6.6, rs, "#f6f1e6", "#2a62c8", "#f7f3ea", "green", "green", 2, protos=P, lite=False, reja_p=0.5)
    house(C, M, "shed", (11.0, 95.5, 0), math.radians(-90), 4.0, 3.0, 3.0, rs, "#f6f1e6", "#16884a", None, "green", "green", 1, protos=P, lite=False, attic=False, wallpots=1)

# ================================================================= zone C: the patio
def zone_c(M, P):
    C = bk.collection("patio"); rs = random.Random(31); Y = 203.0
    # the grandmother's house: facade y = 203 facing -y, x -5..5; blue door at x 0, windows at x -3.0 and 3.6
    house(C, M, "abuelaHouse", (-5.0, Y, 0), 0.0, 10.0, 8.0, 4.35, rs, "#f8f4ea", None, None, "blue", "blue", 1,
          slots=[("door", 5.0), ("win", 2.0), ("win", 8.6)], door_w=0.95, protos=P, wallpots=0, lamp_x=None, reja_p=1.0, cable=False, antenna_p=1.0, wall_grime=0.18)
    # (the house's wall material is the cleanest white with light grime: the broom ghost must read on it)
    s = PB("patio")
    s.face([(-5.2, 190.0, 0), (5.2, 190.0, 0), (5.2, Y, 0), (-5.2, Y, 0)], M["barro"])
    # side walls with tile coping and pots on top
    sw = wallmat("#f6f1e6", 0.5)
    for sx in (-1, 1):
        x0, x1 = sorted((sx * 5.2, sx * 5.55))
        s.box(x0, 194.0, 0, x1, Y, 2.6, sw); s.box(x0 - 0.04, 194.0, 2.6, x1 + 0.04, Y, 2.66, M["cornice"])
        for yy in np.arange(194.6, 202.6, 1.1): place(C, P["pot"][rs.randrange(8)], TRS((sx * 5.375, yy, 2.66), rs.uniform(0, 6), 0.9), "pot")
        for yy in np.arange(195.2, 202.5, 0.9):
            for z in (1.45, 2.05):
                if rs.random() < 0.7:
                    xx = sx * 5.2 - sx * 0.13; s.ring((xx, yy, z + 0.12), 0.115, 0.006, M["iron"], "z", 12); s.cyl((sx * 5.2, yy, z + 0.12), (sx * 5.17, yy, z + 0.12), 0.012, M["iron"], 6)
                    place(C, P["hang"][rs.randrange(6)], TRS((xx, yy, z), rs.uniform(0, 6)), "hangpot")
    # tiled step in front of the door: azulejo riser, barro tread
    s.box(-0.8, 202.42, 0, 0.8, Y, 0.16, M["barro"])
    s.face([(-0.8, 202.419, 0), (0.8, 202.419, 0), (0.8, 202.419, 0.16), (-0.8, 202.419, 0.16)], M["azulejo"], uvs=[(0, 0), (1.6, 0), (1.6, 0.16), (0, 0.16)])
    s.box(-0.82, 202.4, 0.16, 0.82, 202.5, 0.18, M["granite"])
    s.box(-0.42, 201.95, 0, 0.42, 202.35, 0.012, M["esparto"])
    # TV on a small table with a crochet doily, rabbit ears, a vase of flowers
    tx, ty = 1.6, 202.4
    s.box(1.22, 202.02, 0.76, 1.98, 202.82, 0.8, M["wood"])
    for (lx, ly) in ((1.27, 202.07), (1.93, 202.07), (1.27, 202.77), (1.93, 202.77)): s.cyl((lx, ly, 0), (lx, ly, 0.76), 0.022, M["wood"], 8, r1=0.016)
    s.box(1.24, 202.04, 0.6, 1.96, 202.8, 0.62, M["wood"])
    s.cyl((tx, 202.42, 0.8), (tx, 202.42, 0.803), 0.33, M["doily"], 24)
    s.box(1.3, 202.2, 0.82, 1.9, 202.62, 1.36, M["tvbody"]); s.box(1.38, 202.62, 0.88, 1.82, 202.86, 1.3, M["plastic"])
    s.box(1.3, 202.19, 0.82, 1.9, 202.2, 0.92, M["plastic"])
    for kx in (1.79, 1.85): s.cyl((kx, 202.19, 0.87), (kx, 202.17, 0.87), 0.018, M["brass"], 10)
    for k in range(6): s.box(1.36 + k * 0.035, 202.188, 0.85, 1.375 + k * 0.035, 202.19, 0.9, M["black"])
    s.box(1.33, 202.193, 0.92, 1.87, 202.2, 0.935, M["plastic"]); s.box(1.33, 202.193, 1.265, 1.87, 202.2, 1.34, M["plastic"])
    s.box(1.33, 202.193, 0.92, 1.375, 202.2, 1.34, M["plastic"]); s.box(1.825, 202.193, 0.92, 1.87, 202.2, 1.34, M["plastic"])
    s.cyl((tx - 0.1, 202.45, 1.36), (tx - 0.1, 202.45, 1.39), 0.05, M["plastic"], 12)
    s.cyl((tx - 0.1, 202.45, 1.38), (tx - 0.38, 202.5, 1.78), 0.005, M["zinc"], 5); s.cyl((tx - 0.1, 202.45, 1.38), (tx + 0.16, 202.52, 1.8), 0.005, M["zinc"], 5)
    s.cyl((tx + 0.18, 202.4, 1.36), (tx + 0.18, 202.4, 1.5), 0.035, M["glaze"][2], 12, r1=0.025)
    for k in range(5): PP.umbel(s, rs, (tx + 0.18 + rs.uniform(-.05, .05), 202.4 + rs.uniform(-.04, .04), 1.56 + rs.uniform(0, .06)), M["flowers"][k % 5], 0.03, 10)
    # two rush chairs
    for (cx, cy, yaw, pm) in ((-1.75, 201.95, math.radians(200), M["paint"]["green"]), (2.5, 201.6, math.radians(150), M["paint"]["red"])):
        ch = PB("chair"); PP.rush_chair(ch, M, pm, rs); me = ch.mesh(); place(C, me, TRS((cx, cy, 0), yaw), "rushChair")
    # a glazed jug (cántaro) by the door, a bird cage on the wall, an olive-oil-tin planter
    jx, jy = -1.45, 202.62
    prof = [(0.0, 0.0), (0.085, 0.0), (0.13, 0.06), (0.16, 0.16), (0.14, 0.26), (0.08, 0.33), (0.055, 0.37), (0.065, 0.4)]
    for (r0, z0), (r1, z1) in zip(prof[:-1], prof[1:]): s.cyl((jx, jy, z0), (jx, jy, z1), max(r0, 0.001), M["glaze"][0], 18, r1=r1, cap=False)
    s.arc((jx + 0.12, jy, 0.3), 0.07, -math.pi * 0.6, math.pi * 0.7, 0.012, M["glaze"][0], "y", 8)
    s.cyl((jx, jy, 0.12), (jx, jy, 0.2), 0.162, M["glaze"][1], 18)
    bx, by, bz = -1.85, Y - 0.2, 1.95
    s.cyl((bx, Y, bz + 0.55), (bx, by, bz + 0.55), 0.008, M["iron"], 6); s.cyl((bx, by, bz + 0.55), (bx, by, bz + 0.42), 0.006, M["iron"], 5)
    s.cyl((bx, by, bz), (bx, by, bz + 0.025), 0.15, M["cornice"], 18)
    for k in range(18):
        a = 2 * math.pi * k / 18; s.cyl((bx + 0.14 * math.cos(a), by + 0.14 * math.sin(a), bz), (bx + 0.14 * math.cos(a), by + 0.14 * math.sin(a), bz + 0.26), 0.003, M["brass"], 4)
        s.cyl((bx + 0.14 * math.cos(a), by + 0.14 * math.sin(a), bz + 0.26), (bx, by, bz + 0.4), 0.003, M["brass"], 4)
    s.ring((bx, by, bz + 0.13), 0.14, 0.004, M["brass"], "z", 18); s.ring((bx, by, bz + 0.26), 0.14, 0.004, M["brass"], "z", 18)
    s.cyl((bx - 0.12, by, bz + 0.1), (bx + 0.12, by, bz + 0.1), 0.005, M["wood"], 5)
    s.sphere((bx + 0.01, by, bz + 0.14), 0.035, M["sfpetal"], 10, 6, (1.3, 0.9, 1)); s.sphere((bx + 0.05, by, bz + 0.175), 0.022, M["sfpetal"], 8, 5)
    s.cyl((bx + 0.07, by, bz + 0.175), (bx + 0.085, by, bz + 0.172), 0.006, M["pepper"][2], 5, r1=0); s.leaf((bx - 0.03, by, bz + 0.14), (0, -1, 0), (-1, 0, -0.4), 0.07, 0.03, M["sfpetal"], "ell", 0)
    for (x, y, c) in ((4.55, 202.6, 2), (-4.6, 202.6, 0), (-3.95, 202.62, 1)):
        s.box(x - 0.13, y - 0.13, 0, x + 0.13, y + 0.13, 0.34, M["glaze"][c])
        place(C, P["pot"][rs.randrange(8)], TRS((x, y, 0.2), rs.uniform(0, 6), 1.1), "pot")
    # ceramic plates on the wall above the TV, hanging blue pots either side of the door
    for (px, pz, r, c) in ((1.32, 2.05, 0.13, 0), (1.72, 2.25, 0.15, 2), (2.08, 2.0, 0.12, 1)):
        s.cyl((px, Y, pz), (px, Y - 0.02, pz), r, M["glaze"][3], 20); s.cyl((px, Y - 0.02, pz), (px, Y - 0.025, pz), r * 0.82, M["azulejo"], 20)
        s.ring((px, Y - 0.023, pz), r * 0.9, 0.008, M["glaze"][c], "y", 20)
    for (x, z) in ((-1.45, 2.45), (0.95, 2.45), (-2.6, 1.85), (-2.6, 2.55)):
        xx = x; s.ring((xx, Y - 0.13, z + 0.12), 0.115, 0.006, M["iron"], "z", 12); s.cyl((xx, Y, z + 0.12), (xx, Y - 0.03, z + 0.12), 0.012, M["iron"], 6)
        place(C, P["hang"][rs.randrange(6)], TRS((xx, Y - 0.13, z), rs.uniform(0, 6)), "hangpot")
    s.done(C)
    # the broom hook and the broom's ghost on the wall (decal plane 3 mm in front of the lime wash)
    hk = PB("broomHook")
    hk.cyl((-0.8, Y + 0.02, 1.5), (-0.8, Y - 0.07, 1.5), 0.007, M["iron"], 8); hk.cyl((-0.8, Y - 0.07, 1.5), (-0.8, Y - 0.075, 1.535), 0.007, M["iron"], 8)
    hk.sphere((-0.8, Y - 0.075, 1.537), 0.008, M["iron"], 6, 4); hk.cyl((-0.8, Y + 0.0, 1.5), (-0.8, Y - 0.006, 1.5), 0.016, M["iron"], 8)
    hk.done(C)
    gh = bk.plane("broomGhost", 0.72, 1.6, (-0.8, Y - 0.003, 0.8), (math.pi / 2, 0, 0), M["ghost"]); bk.move(gh, C)
    gh.visible_shadow = False
    # the TV screen (a card goes on top of it)
    tvm = bpy.data.materials.new("tvScreenMat"); tvm.use_nodes = True
    bsdf = tvm.node_tree.nodes.get("Principled BSDF"); bsdf.inputs["Base Color"].default_value = (0.012, 0.018, 0.02, 1); bsdf.inputs["Roughness"].default_value = 0.12; bsdf.inputs["Specular IOR Level"].default_value = 0.6
    sc_ = bk.plane("tvScreen", 0.45, 0.34, (1.6, 202.195, 1.1), (math.pi / 2, 0, 0), tvm); bk.move(sc_, C)
    # bougainvillea on the right climbing round the window and along the eave; lantern; bunting
    b = PB("bougainvC", Matrix.Translation(V((0, Y, 0))))
    PP.bougainvillea(b, rs, M, [(4.4, 1.0, 0.45), (4.6, 2.0, 0.6), (4.3, 3.0, 0.7), (3.4, 3.6, 0.6), (2.4, 3.85, 0.5), (1.5, 4.0, 0.45), (0.7, 4.05, 0.35), (2.6, 2.6, 0.35), (4.75, 0.4, 0.3)], 5200, 0.0, 0.4)
    b.tube([V((4.7, -0.05, 0)), V((4.6, -0.08, 1.2)), V((4.4, -0.1, 2.6)), V((3.5, -0.1, 3.5)), V((1.5, -0.12, 3.95))], 0.035, M["bark"], 6)
    place(C, P["big"][0], TRS((4.75, 202.55, 0)), "bigpot")
    b.done(C)
    l = PB("patiolamp", Matrix.Translation(V((-5.0, Y, 0)))); PP.lantern(l, M, 6.25, 2.95); l.done(C)
    bu = PB("bunting")
    for (p0, p1, sag) in (((-5.2, 202.7, 3.85), (5.2, 197.0, 3.3), 0.25), ((5.2, 202.7, 3.85), (-5.2, 197.0, 3.3), 0.25), ((-5.2, 199.6, 3.45), (5.2, 199.6, 3.45), 0.2)):
        p0, p1 = V(p0), V(p1); P_ = lambda t: p0.lerp(p1, t) - V((0, 0, sag * 4 * t * (1 - t)))
        bu.tube([P_(k / 30) for k in range(31)], 0.004, M["cord"], 4)
        L = (p1 - p0).length; n = int(L / 0.4); d = (p1 - p0).normalized()
        for k in range(n):
            t0 = (k + 0.12) / n; t1 = (k + 0.88) / n; a, c = P_(t0), P_(t1); sw = V((-d.y, d.x, 0)) * rs.uniform(-0.04, 0.04)
            bu.face([a + sw + V((0, 0, -0.36)), c + sw + V((0, 0, -0.36)), c, a], M["picado"][k % 7], uvs=[(0, 0), (1, 0), (1, 1), (0, 1)])
    for (x, y) in ((-5.2, 197.0), (5.2, 197.0), (-5.2, 199.6), (5.2, 199.6)): bu.cyl((x, y, 2.66), (x, y, 3.5), 0.02, M["iron"], 6)
    for x in (-5.2, 5.2): bu.box(x - 0.03, 202.66, 3.8, x + 0.03, 202.74, 3.9, M["iron"])
    bu.done(C)
    # neighbours: trees peeking over the side walls, roofs beyond
    t = PB("patiotrees")
    PP.tree(t, rs, M, -7.2, 199.0, 2.9, 1.4, 3800, M["leaf"], "ell", 0.13, 0.055, 80, M["lemon"], 0.045)
    PP.tree(t, rs, M, 7.4, 200.5, 2.9, 1.4, 3800, M["leaf"], "ell", 0.13, 0.055, 80, M["orange"], 0.045)
    t.done(C)
    for i, (x, yaw) in enumerate(((-12.0, 0.0), (5.6, 0.0))):
        house(C, M, f"patioN{i}", (x, 204.5, 0), yaw, 6.4, 7.0, 6.4, rs, "#f6f1e6", "#2a62c8", None, "green", "green", 2, lite=True, ts=1.2, plants=False)

# ================================================================= landscape
def landscape(M):
    C = bk.collection("paisaje"); rs = random.Random(41)
    fc = PT.fields_png()
    m, nt, out = bk._nodes("pu_land"); N = nt.nodes.new
    bs = N("ShaderNodeBsdfPrincipled"); bs.inputs["Roughness"].default_value = 0.95; bs.inputs["Specular IOR Level"].default_value = 0.2
    tc = N("ShaderNodeTexCoord")
    def img(path, tile, nc=False):
        mp = N("ShaderNodeMapping"); mp.inputs["Scale"].default_value = (1 / tile, 1 / tile, 1); nt.links.new(tc.outputs["Object"], mp.inputs["Vector"])
        tx = N("ShaderNodeTexImage"); tx.image = bpy.data.images.load(path, check_existing=True); nt.links.new(mp.outputs["Vector"], tx.inputs["Vector"])
        if nc: tx.image.colorspace_settings.name = "Non-Color"
        return tx
    tf = img(fc, 400.0); te = img(PT.T("pu_earth_h"), 3.0, True); th = img(PT.T("pu_earth_h"), 2.0, True)
    mx = N("ShaderNodeMix"); mx.data_type = "RGBA"; mx.blend_type = "MULTIPLY"; mx.inputs["Factor"].default_value = 0.5
    nt.links.new(tf.outputs["Color"], mx.inputs[6]); nt.links.new(te.outputs["Color"], mx.inputs[7])
    sc = N("ShaderNodeVectorMath"); sc.operation = "SCALE"; sc.inputs["Scale"].default_value = 1.3; nt.links.new(mx.outputs[2], sc.inputs[0])
    cam = N("ShaderNodeCameraData"); hz = N("ShaderNodeMapRange"); hz.inputs["From Min"].default_value = 120.0; hz.inputs["From Max"].default_value = 1200.0
    hz.inputs["To Min"].default_value = 0.0; hz.inputs["To Max"].default_value = 0.5; nt.links.new(cam.outputs["View Distance"], hz.inputs["Value"])
    hm = N("ShaderNodeMix"); hm.data_type = "RGBA"; nt.links.new(hz.outputs["Result"], hm.inputs["Factor"]); nt.links.new(sc.outputs["Vector"], hm.inputs[6]); hm.inputs[7].default_value = (0.70, 0.78, 0.92, 1)
    nt.links.new(hm.outputs[2], bs.inputs["Base Color"])
    bp = N("ShaderNodeBump"); bp.inputs["Strength"].default_value = 0.5; bp.inputs["Distance"].default_value = 0.03; nt.links.new(th.outputs["Color"], bp.inputs["Height"]); nt.links.new(bp.outputs["Normal"], bs.inputs["Normal"])
    nt.links.new(bs.outputs["BSDF"], out.inputs["Surface"]); M["land"] = m
    nz = PT.tnoise(256, 2.2, 5)
    def hfun(X, Y):
        dx = np.maximum(np.abs(X) - 45, 0); dy = np.maximum(np.maximum(-40 - Y, Y - 250), 0); d = np.hypot(dx, dy)
        u = (X / 1600.0) % 1; v = (Y / 1600.0) % 1; n = nz[(v * 255).astype(int), (u * 255).astype(int)]
        return PT.sstep(0, 260, d) * (10 + 120 * n) - 0.02
    xs = np.concatenate([np.arange(-800, -60, 10.0), np.arange(-60, 60, 4.0), np.arange(60, 801, 10.0)])
    ys = np.concatenate([np.arange(-700, -50, 10.0), np.arange(-50, 260, 4.0), np.arange(260, 1001, 10.0)])
    grid(C, "land", xs, ys, hfun, m, 1.0)
    # olive / almond trees dotted over the hills (low-poly blobs, one mesh)
    s = PB("olives"); ol = [bk.pbr(f"pu_olive{i}", c, rough=0.8, noise=0.3, nscale=3) for i, c in enumerate(["#4f6e2a", "#5e7a30", "#3e5e24"])]
    for i in range(2600):
        x = rs.uniform(-600, 600); y = rs.uniform(-400, 800)
        if abs(x) < 40 and -40 < y < 250: continue
        z = float(hfun(np.array([x]), np.array([y]))[0]); r = rs.uniform(1.2, 2.0)
        s.sphere((x, y, z + r * 0.9), r, ol[i % 3], 7, 4, (1, 1, 0.8)); s.cyl((x, y, z - 0.2), (x, y, z + r * 0.4), 0.2, M["bark"], 5)
    s.done(C)
    # distant mountains (hazy)
    hz = bk.pbr("pu_haze", "#8d9cc4", rough=1.0, noise=0.1, nscale=0.01, emis="#9fb0d8", emis_s=0.35)
    s = PB("mountains"); n = 160; R = 1900.0
    for i in range(n):
        a0, a1 = 2 * math.pi * i / n, 2 * math.pi * (i + 1) / n
        h0 = 90 + 110 * nz[int(i * 1.6) % 256, 40]; h1 = 90 + 110 * nz[int((i + 1) * 1.6) % 256, 40]
        if i == n - 1: h1 = 90 + 110 * nz[0, 40]
        p = lambda a, h: (R * math.cos(a), 100 + R * math.sin(a), h)
        s.face([p(a0, -5), p(a1, -5), p(a1, h1), p(a0, h0)][::-1], hz)
    s.done(C)

# ================================================================= build
def build(sc):
    light(sc); M = mats(); P = make_protos(M)
    if "A" in ZONES: zone_a(M, P)
    if "B" in ZONES: zone_b(M, P)
    if "C" in ZONES: zone_c(M, P)
    if "L" in ZONES: landscape(M)
    for mm in bpy.data.materials:
        if mm.name in ("pu_bulb",):
            try: mm.cycles.emission_sampling = "NONE"
            except Exception: pass

if __name__ == "__main__":
    import time; t0 = time.time()
    sc = bk.reset(); build(sc); bk.setup_render(sc)
    os.makedirs("/home/user/escoba/sets", exist_ok=True)
    out = os.environ.get("PUEBLO_OUT", "/home/user/escoba/sets/pueblo.blend")
    bpy.ops.wm.save_as_mainfile(filepath=out)
    nf = sum(len(o.data.polygons) for o in bpy.data.objects if o.type == "MESH")
    print("objects", len(bpy.data.objects), "faces(all objects)", nf, "SAVED", out, round(time.time() - t0, 1), "s")
