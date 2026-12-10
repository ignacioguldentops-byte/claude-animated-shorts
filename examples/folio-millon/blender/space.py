# Space and the Moon (set "space", Z up, metres), two places in one blend under a starry sky:
#  - near the origin: a small round Earth below (centre (0, 14, -11.1), radius 10: its top is at z -1.1), the tip of the paper
#    tower (mv_tower, a unit cube standing on its origin) rises from it; a satellite (mv_sat) floats at the right;
#  - at x 300: the Moon's ground (z about 0 around (300, 3)), craters, rocks, a lander, a flag; the Earth small in the sky at
#    (297, 90, 30); the paper tower comes down from it: mv_tw2, a unit cube whose origin is its far (Earth) end, local z along
#    its length.
# Run: /home/user/bvenv/bin/python space.py  ->  sets/space.blend
import bpy, sys, math, random, shutil, os
import numpy as np
sys.path.insert(0, "/home/user/folio")
import bk, fol
from circuito_parts import MB
from mathutils import Vector
bk.TEX = "/home/user/folio/tex/space"; shutil.rmtree(bk.TEX, ignore_errors=True); os.makedirs(bk.TEX, exist_ok=True)
sc = bk.reset(); C = bk.collection("space"); Lc = bk.collection("lights"); Mv = bk.collection("movers"); rs = random.Random(5)
MXO = 300.0
def P(n, c, **k): return bk.pbr("s_" + n, c, **k)
N, mth = fol.N, fol.mth
# ---------------------------------------------------------------- the sky: stars and a soft nebula
w = bpy.data.worlds.new("stars"); sc.world = w; w.use_nodes = True; nt = w.node_tree; nt.nodes.clear(); lk = nt.links.new
out = N(nt, "ShaderNodeOutputWorld"); tc = N(nt, "ShaderNodeTexCoord")
vo = N(nt, "ShaderNodeTexVoronoi"); vo.inputs["Scale"].default_value = 90.0; lk(tc.outputs["Generated"], vo.inputs["Vector"])
star = mth(nt, "MULTIPLY", mth(nt, "LESS_THAN", vo.outputs["Distance"], 0.055), mth(nt, "POWER", N(nt, "ShaderNodeSeparateColor").outputs[0], 1.0))
sc_ = N(nt, "ShaderNodeSeparateColor"); lk(vo.outputs["Color"], sc_.inputs[0]); star = mth(nt, "MULTIPLY", mth(nt, "LESS_THAN", vo.outputs["Distance"], 0.055), mth(nt, "ADD", mth(nt, "MULTIPLY", sc_.outputs[0], 5.0), 0.6))
no = N(nt, "ShaderNodeTexNoise"); no.inputs["Scale"].default_value = 1.7; no.inputs["Detail"].default_value = 5; lk(tc.outputs["Generated"], no.inputs["Vector"])
cr = N(nt, "ShaderNodeValToRGB"); lk(no.outputs["Fac"], cr.inputs["Fac"]); e = cr.color_ramp.elements; e[0].position = 0.3; e[0].color = (0.004, 0.006, 0.05, 1); e[1].position = 0.75; e[1].color = (0.12, 0.03, 0.30, 1)
el = cr.color_ramp.elements.new(0.52); el.color = (0.02, 0.03, 0.16, 1)
tint = N(nt, "ShaderNodeMix", data_type="RGBA"); tint.inputs["Factor"].default_value = 0.35; tint.inputs[6].default_value = (1, 1, 1, 1); lk(vo.outputs["Color"], tint.inputs[7])
sm = N(nt, "ShaderNodeMix", data_type="RGBA", blend_type="ADD"); sm.inputs["Factor"].default_value = 1.0; lk(cr.outputs["Color"], sm.inputs[6])
sv = N(nt, "ShaderNodeVectorMath", operation="SCALE"); lk(tint.outputs[2], sv.inputs[0]); lk(star, sv.inputs["Scale"]); lk(sv.outputs[0], sm.inputs[7])
bg = N(nt, "ShaderNodeBackground"); lk(sm.outputs[2], bg.inputs["Color"]); bg.inputs["Strength"].default_value = 1.0; lk(bg.outputs[0], out.inputs["Surface"])
# ---------------------------------------------------------------- the Earth: oceans, land, clouds (unit-sphere noise) + a blue rim
def earth_mat(name, emis=0.55):
    m, nt, out = bk._nodes(name); lk = nt.links.new; tc = N(nt, "ShaderNodeTexCoord")
    n1 = N(nt, "ShaderNodeTexNoise"); n1.inputs["Scale"].default_value = 2.2; n1.inputs["Detail"].default_value = 7; n1.inputs["Roughness"].default_value = 0.6; lk(tc.outputs["Normal"], n1.inputs["Vector"])
    land = N(nt, "ShaderNodeMapRange"); land.inputs["From Min"].default_value = 0.49; land.inputs["From Max"].default_value = 0.51; lk(n1.outputs["Fac"], land.inputs["Value"])
    n2 = N(nt, "ShaderNodeTexNoise"); n2.inputs["Scale"].default_value = 6.0; n2.inputs["Detail"].default_value = 4; lk(tc.outputs["Normal"], n2.inputs["Vector"])
    lc = N(nt, "ShaderNodeValToRGB"); lk(n2.outputs["Fac"], lc.inputs["Fac"]); e = lc.color_ramp.elements; e[0].position = 0.35; e[0].color = bk.hexc("#2fb83a"); e[1].position = 0.7; e[1].color = bk.hexc("#f0d060")
    oc = N(nt, "ShaderNodeValToRGB"); lk(n1.outputs["Fac"], oc.inputs["Fac"]); e = oc.color_ramp.elements; e[0].position = 0.3; e[0].color = bk.hexc("#0f3fd0"); e[1].position = 0.49; e[1].color = bk.hexc("#2fa0ff")
    m1 = N(nt, "ShaderNodeMix", data_type="RGBA"); lk(land.outputs["Result"], m1.inputs["Factor"]); lk(oc.outputs["Color"], m1.inputs[6]); lk(lc.outputs["Color"], m1.inputs[7])
    n3 = N(nt, "ShaderNodeTexNoise"); n3.inputs["Scale"].default_value = 3.4; n3.inputs["Detail"].default_value = 8; n3.inputs["Distortion"].default_value = 1.6; lk(tc.outputs["Normal"], n3.inputs["Vector"])
    cl = N(nt, "ShaderNodeMapRange"); cl.inputs["From Min"].default_value = 0.56; cl.inputs["From Max"].default_value = 0.66; lk(n3.outputs["Fac"], cl.inputs["Value"])
    m2 = N(nt, "ShaderNodeMix", data_type="RGBA"); lk(cl.outputs["Result"], m2.inputs["Factor"]); lk(m1.outputs[2], m2.inputs[6]); m2.inputs[7].default_value = (1, 1, 1, 1)
    bs = N(nt, "ShaderNodeBsdfPrincipled"); lk(m2.outputs[2], bs.inputs["Base Color"]); bs.inputs["Roughness"].default_value = 0.6; lk(m2.outputs[2], bs.inputs["Emission Color"]); bs.inputs["Emission Strength"].default_value = emis
    lk(bs.outputs[0], out.inputs["Surface"]); return m
def rim_mat(name, col="#5fb8ff", s=2.2):
    m, nt, out = bk._nodes(name); lk = nt.links.new
    lw = N(nt, "ShaderNodeLayerWeight"); lw.inputs["Blend"].default_value = 0.35; k = mth(nt, "POWER", lw.outputs["Facing"], 2.2)
    tr = N(nt, "ShaderNodeBsdfTransparent"); em = N(nt, "ShaderNodeEmission"); em.inputs["Color"].default_value = bk.hexc(col); lk(mth(nt, "MULTIPLY", k, s), em.inputs["Strength"])
    ad = N(nt, "ShaderNodeAddShader"); lk(tr.outputs[0], ad.inputs[0]); lk(em.outputs[0], ad.inputs[1]); lk(ad.outputs[0], out.inputs["Surface"]); return m
EM = earth_mat("s_earth"); RM = rim_mat("s_rim")
def earth(name, c, r, seg=96):
    mb = MB(name); mb.sphere((0, 0, 0), r, EM, seg, seg // 2); o = mb.done(C); o.location = c; o.rotation_euler = (0.5, 0.3, 1.0)
    mb = MB(name + "_air"); mb.sphere((0, 0, 0), r * 1.035, RM, 64, 32); o = mb.done(C); o.location = c; o.visible_shadow = False
earth("earth", (0, 14, -11.1), 10.0); earth("earth_far", (MXO - 3, 90, 30), 6.0, 64)
# ---------------------------------------------------------------- the satellite (origin at its body's centre)
gold = P("gold", "#ffc21a", rough=0.3, metal=1.0, noise=0.2, nscale=30, bump=0.6, bscale=60, emis="#ffb000", emis_s=0.2); steel = P("steel", "#d0d4e0", rough=0.3, metal=1.0, noise=0.05, bump=0.0)
white = P("white", "#ffffff", rough=0.5, noise=0.03, bump=0.0, emis="#ffffff", emis_s=0.15); red = P("red", "#e3262a", rough=0.4, noise=0.05, bump=0.0, emis="#e3262a", emis_s=0.3)
def panel(d, im):
    d.rectangle([0, 0, 256, 128], "#1f3fd0")
    for i in range(8):
        for j in range(4): d.rectangle([4 + i * 32, 4 + j * 32, 30 + i * 32, 30 + j * 32], "#3f7fff" if (i + j) % 2 else "#2f5fe8", "#9fd0ff", 1)
pm = bk.imgmat("s_panel", fol.tex("panel", 256, 128, panel), rough=0.2, emis_s=0.5)
mb = MB("mv_sat"); mb.rbox((0, 0, 0), (0.5, 0.5, 0.7), gold, 0.04)
for s in (-1, 1):
    mb.cyl((s * 0.25, 0, 0), (s * 0.45, 0, 0), 0.03, steel, 8)
    for y in (-0.004, 0.004): fol.uvface(mb, [(s * 0.45, y, -0.3), (s * 1.55, y, -0.3), (s * 1.55, y, 0.3), (s * 0.45, y, 0.3)][::(1 if y < 0 else -1)], pm)
mb.cyl((0, -0.25, 0.1), (0, -0.5, 0.2), 0.02, steel, 8); mb.cyl((0, -0.5, 0.2), (0, -0.62, 0.25), 0.28, white, 20, r1=0.02); mb.cyl((0, 0, 0.35), (0, 0, 0.75), 0.012, steel, 6); mb.sphere((0, 0, 0.78), 0.05, red, 10, 6)
mb.done(Mv)
# ---------------------------------------------------------------- the Moon
G = 161; S = 80.0; xs = np.linspace(-S / 2, S / 2, G); X, Y = np.meshgrid(xs, xs + 18, indexing="ij"); Z = (bk.fbm(G, G, 5, seed=3, base=3) - 0.5) * 1.6
craters = [(-6.5, 9, 3.2, 0.9), (7, 13, 4.0, 1.1), (-2, 22, 6, 1.4), (12, 28, 5, 1.2), (-14, 20, 4.5, 1.0), (3.6, 6.2, 1.1, 0.3), (-3.4, 5.4, 0.9, 0.25), (18, 16, 3, 0.8), (-20, 34, 7, 1.5), (5, 40, 8, 1.6), (-9, 2.5, 1.4, 0.35), (9, 4, 1.6, 0.4)]
for cx, cy, r, dp in craters:
    d = np.hypot(X - cx, Y - cy); Z -= dp * np.clip(1 - (d / r) ** 2, 0, 1); Z += dp * 0.35 * np.exp(-((d - r) / (0.22 * r)) ** 2)
flat = np.exp(-((X - 0.3) ** 2 + (Y - 3.4) ** 2) / 14.0); Z = Z * (1 - 0.92 * flat)                      # level ground where the actors stand
Z -= (X ** 2 + (Y - 3) ** 2) / (2 * 55.0)
mg = P("moon", "#b9a4f0", rough=0.95, noise=0.3, nscale=1.2, bump=0.8, bscale=14, base2="#8f7ad8")
mb = MB("moon"); mb.grid([[Vector((MXO + X[i, j], Y[i, j], Z[i, j])) for j in range(G)] for i in range(G)], mg, uvs=[[(X[i, j], Y[i, j]) for j in range(G)] for i in range(G)], flip=True); mb.done(C)
rk = P("mrock", "#7a66c8", rough=0.95, noise=0.4, nscale=3, bump=0.8, bscale=20)
mb = MB("rocks")
for k in range(40):
    x = rs.uniform(-14, 14); y = rs.uniform(1, 30)
    if abs(x - 0.3) < 2.4 and abs(y - 3.4) < 2.2: continue
    i = int((x + S / 2) / S * (G - 1)); j = int((y - 18 + S / 2) / S * (G - 1)); r = rs.uniform(0.12, 0.5); mb.sphere((MXO + x, y, Z[i, j] + r * 0.3), r, rk, 8, 6, sc=(1, rs.uniform(0.7, 1.2), rs.uniform(0.5, 0.8)))
mb.done(C)
# the lander and the flag
foil = P("foil", "#ffb81a", rough=0.35, metal=1.0, noise=0.4, nscale=40, bump=0.9, bscale=50, emis="#ff9a00", emis_s=0.15)
lx, ly = MXO - 3.4, 9.5; i = int((lx - MXO + S / 2) / S * (G - 1)); j = int((ly - 18 + S / 2) / S * (G - 1)); lz = Z[i, j]
mb = MB("lander"); mb.cyl((lx, ly, lz + 0.9), (lx, ly, lz + 1.9), 1.1, foil, 8); mb.cyl((lx, ly, lz + 1.9), (lx, ly, lz + 2.9), 0.9, steel, 8, r1=0.6); mb.cyl((lx, ly, lz + 0.5), (lx, ly, lz + 0.9), 0.5, P("nozzle", "#3a3a48", rough=0.5, metal=1.0), 12, r1=0.3)
for a in range(4):
    t = a * math.pi / 2 + 0.78; mb.cyl((lx + 0.9 * math.cos(t), ly + 0.9 * math.sin(t), lz + 1.2), (lx + 2.0 * math.cos(t), ly + 2.0 * math.sin(t), lz + 0.08), 0.05, steel, 8); mb.cyl((lx + 2.0 * math.cos(t), ly + 2.0 * math.sin(t), lz), (lx + 2.0 * math.cos(t), ly + 2.0 * math.sin(t), lz + 0.08), 0.22, foil, 12)
mb.cyl((lx + 0.4, ly, lz + 2.9), (lx + 0.4, ly, lz + 3.7), 0.015, steel, 6); mb.cyl((lx - 0.3, ly - 0.2, lz + 2.9), (lx - 0.5, ly - 0.5, lz + 3.3), 0.35, white, 16, r1=0.03); mb.box(lx - 0.25, ly - 1.12, lz + 1.3, lx + 0.25, ly - 1.08, lz + 1.8, P("hatch", "#3fd0ff", rough=0.1, emis="#3fd0ff", emis_s=0.8))
mb.done(C)
def flag(d, im):
    for k, c in enumerate(("#ee4c96", "#ffd21a", "#3fd0ff", "#ee4c96")): d.rectangle([0, k * 32, 192, k * 32 + 32], c)
    d.ellipse([70, 38, 122, 90], "#ffffff")
fm = bk.imgmat("s_flag", fol.tex("flag", 192, 128, flag), rough=0.7, emis_s=0.35)
fx, fy = MXO + 2.0, 4.6
mb = MB("flag"); mb.cyl((fx, fy, -0.1), (fx, fy, 2.1), 0.022, steel, 8)
for y in (-0.004, 0.004): fol.uvface(mb, [(fx, fy + y, 1.45), (fx + 0.9, fy + y, 1.45), (fx + 0.9, fy + y, 2.05), (fx, fy + y, 2.05)][::(1 if y < 0 else -1)], fm)
mb.done(C)
# ---------------------------------------------------------------- the towers, lights
TW = fol.tower_mat("tower", 0.12, 0.45)
fol.unit_cube("mv_tower", TW, Mv, (0, 0, -0.5)); fol.unit_cube("mv_tw2", TW, Mv, (0, 0, -0.5))
fol.light(Lc, "sun", "SUN", (0, 0, 100), 5.0, (1.0, 0.96, 0.9), 1.5, look=(60, 50, 0))
fol.light(Lc, "fill0", "AREA", (-3, 4, 4), 900, (0.6, 0.75, 1.0), 4.0, look=(0, 12, 1)); fol.light(Lc, "fill1", "AREA", (MXO - 3, -3, 4), 1300, (0.7, 0.75, 1.0), 5.0, look=(MXO, 4, 1))
fol.light(Lc, "moonrim", "AREA", (MXO + 6, 14, 5), 1500, (1.0, 0.8, 0.9), 5.0, look=(MXO, 4, 0.5))
bk.setup_render(sc); bpy.context.preferences.filepaths.save_version = 0
bpy.ops.wm.save_as_mainfile(filepath="/home/user/folio/sets/space.blend", compress=True); print("SAVED space")
