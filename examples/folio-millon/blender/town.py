# The town outside Toni's bar, by day (set "town", Z up, metres): the bar's front at y 0 (the building is x -6..6, y 0..9,
# 4.4 m high, a hole in its flat roof at (0, 4)), a street along x in front of it, colourful houses, a clock tower, a glass
# tower block, trees, parasols, a car, hills and snow-capped mountains far behind, cloud banks between 45 and 75 m, a
# hot-air balloon. The paper tower is the loose prop mv_tower (a unit cube standing on its origin, scaled per frame).
# Run: /home/user/bvenv/bin/python town.py  ->  sets/town.blend
import bpy, sys, math, random, shutil, os
sys.path.insert(0, "/home/user/folio")
import bk, fol
from circuito_parts import MB
from mathutils import Vector
bk.TEX = "/home/user/folio/tex/town"; shutil.rmtree(bk.TEX, ignore_errors=True); os.makedirs(bk.TEX, exist_ok=True)
sc = bk.reset(); C = bk.collection("town"); Lc = bk.collection("lights"); Mv = bk.collection("movers"); rs = random.Random(7)
PAL = fol.PAL
def P(n, c, **k): return bk.pbr("t_" + n, c, **k)
M = dict(grass=P("grass", "#4fc03a", rough=0.9, noise=0.35, nscale=0.6, bump=0.3, bscale=30, base2="#2f9a2a"), road=P("road", "#4a5068", rough=0.85, noise=0.15, nscale=4, bump=0.2, bscale=80),
         walk=P("walk", "#e8dcc4", rough=0.8, noise=0.12, nscale=8, bump=0.2, bscale=60), roof=P("roof", "#d8532a", rough=0.7, noise=0.3, nscale=14, bump=0.5, bscale=50),
         white=P("white", "#fff8ec", rough=0.7, noise=0.05), dark=P("dark", "#20222c", rough=0.8, noise=0.0, bump=0.0), trunk=P("trunk", "#7a4a2a", rough=0.9, noise=0.3, nscale=20),
         leaf=P("leaf", "#2fa83a", rough=0.85, noise=0.4, nscale=5, bump=0.5, bscale=18, base2="#7ed04a"), leaf2=P("leaf2", "#17a86a", rough=0.85, noise=0.4, nscale=5, bump=0.5, bscale=18, base2="#5fd08a"),
         hill=P("hill", "#5fc84a", rough=0.95, noise=0.4, nscale=0.05, bump=0.0, base2="#3fa83a"), rock=P("rock", "#8a7ad0", rough=0.95, noise=0.35, nscale=0.04, bump=0.0, base2="#6a5ab8"),
         snow=P("snow", "#ffffff", rough=0.6, noise=0.03, bump=0.0, emis="#e8f0ff", emis_s=0.25), cloud=P("cloud", "#ffffff", rough=1.0, noise=0.04, nscale=0.2, bump=0.0, emis="#f4f8ff", emis_s=0.55),
         steel=P("steel", "#c8ccd8", rough=0.3, metal=1.0, noise=0.05, bump=0.0), brick=P("brick", "#c8643a", rough=0.9, noise=0.3, nscale=20), yellow=P("yellow", "#ffd21a", rough=0.5, noise=0.05, coat=0.3),
         red=P("red", "#e3262a", rough=0.4, noise=0.05, coat=0.5), blue=P("blue", "#1f63e6", rough=0.4, noise=0.05, coat=0.5), tyre=P("tyre", "#1c1c24", rough=0.8, noise=0.05), basket=P("basket", "#b8803a", rough=0.9, noise=0.4, nscale=60, bump=0.6, bscale=90),
         glassw=P("glassw", "#9fe0ff", rough=0.08, noise=0.05, coat=0.8, emis="#9fe0ff", emis_s=0.2))
for i, c in enumerate(PAL): M[f"c{i}"] = P(f"c{i}", c, rough=0.75, noise=0.08, nscale=3, bump=0.15, bscale=50)

def facade(name, col, floors, cols, door=False, shop=None):
    def fn(d, im):
        W, H = im.size; d.rectangle([0, 0, W, H], col); fh = H / floors
        for f in range(floors):
            y0 = H - (f + 1) * fh
            for c in range(cols):
                x = (c + 0.5) * W / cols; w = W / cols * 0.5; h = fh * 0.56; top = y0 + fh * 0.2
                if f == 0 and door and c == cols // 2: d.rectangle([x - w * 0.5, y0 + fh * 0.18, x + w * 0.5, H], "#7a4a2a", "#20222c", 4); d.ellipse([x + w * 0.25, y0 + fh * 0.6, x + w * 0.4, y0 + fh * 0.68], "#ffd21a"); continue
                d.rectangle([x - w / 2 - 6, top - 6, x + w / 2 + 6, top + h + 6], "#fff8ec"); d.rectangle([x - w / 2, top, x + w / 2, top + h], "#5fc8ff" if (f + c) % 3 else "#ffe27a", "#20222c", 3)
                d.line([(x, top), (x, top + h)], "#fff8ec", 4); d.line([(x - w / 2, top + h / 2), (x + w / 2, top + h / 2)], "#fff8ec", 4)
                for s in (-1, 1): d.rectangle([x + s * (w / 2 + 8) - 10, top, x + s * (w / 2 + 8) + 10, top + h], shop or "#17a84b", "#20222c", 2)
                d.rectangle([x - w / 2 - 10, top + h + 6, x + w / 2 + 10, top + h + 18], "#e3262a"); [d.ellipse([x - w / 2 + k * w / 3, top + h - 6, x - w / 2 + k * w / 3 + 16, top + h + 10], "#ff8fb0") for k in range(3)]
            d.line([(0, y0), (W, y0)], "#00000030", 3)
    return bk.imgmat("t_" + name, fol.tex(name, 96 * cols + 40, 128 * floors, fn), rough=0.8)

def house(x0, x1, y0, y1, h, ci, pitched=True, door=True):
    mb = MB("house"); floors = max(1, round(h / 3.0)); cols = max(2, round((x1 - x0) / 2.2)); fm = facade(f"fac{x0:.0f}_{y0:.0f}", PAL[ci], floors, cols, door, PAL[(ci + 4) % 12]); body = M[f"c{ci}"]
    mb.box(x0, y0 + 0.01, 0, x1, y1, h, body, top=M["roof"])
    fol.uvface(mb, [(x0, y0, 0), (x1, y0, 0), (x1, y0, h), (x0, y0, h)], fm)
    if pitched:
        xm = (x0 + x1) / 2; rh = (x1 - x0) * 0.32; o = 0.3
        mb.face([(x0 - o, y0 - o, h), (xm, y0 - o, h + rh), (xm, y1 + o, h + rh), (x0 - o, y1 + o, h)], M["roof"]); mb.face([(xm, y0 - o, h + rh), (x1 + o, y0 - o, h), (x1 + o, y1 + o, h), (xm, y1 + o, h + rh)], M["roof"])
        mb.face([(x0, y0, h), (x1, y0, h), (xm, y0, h + rh)], body); mb.face([(x1, y1, h), (x0, y1, h), (xm, y1, h + rh)], body)
        mb.box(xm + 0.6, (y0 + y1) / 2, h, xm + 1.2, (y0 + y1) / 2 + 0.6, h + rh + 0.7, M["brick"])
    else:
        for (a, b) in [((x0, y0, h), (x1, y0 + 0.25, h + 0.5)), ((x0, y1 - 0.25, h), (x1, y1, h + 0.5)), ((x0, y0, h), (x0 + 0.25, y1, h + 0.5)), ((x1 - 0.25, y0, h), (x1, y1, h + 0.5))]: mb.box(*a, *b, M["white"])
    mb.done(C)

def tree(x, y, h=4.0, r=1.5, leaf="leaf"):
    mb = MB("tree"); mb.cyl((x, y, 0), (x, y, h * 0.55), 0.16, M["trunk"], 8)
    for k in range(5): a = k * 1.3; mb.sphere((x + 0.5 * r * math.cos(a) * (k > 0), y + 0.5 * r * math.sin(a) * (k > 0), h * 0.62 + (0.5 * r if k == 0 else 0.15 * r * (k % 2))), r * (1.0 if k == 0 else 0.72), M[leaf], 14, 9)
    mb.done(C)

# ---------------------------------------------------------------- ground, street
mb = MB("ground"); mb.box(-400, -400, -0.5, 400, 400, 0, M["grass"]); mb.box(-200, -9, 0, 200, -2.2, 0.02, M["road"]); mb.box(-200, -2.2, 0, 200, 0, 0.14, M["walk"]); mb.box(-200, -11.2, 0, 200, -9, 0.14, M["walk"])
for x in range(-60, 61, 6): mb.box(x, -5.7, 0.02, x + 3, -5.5, 0.03, M["white"])
mb.done(C)
# ---------------------------------------------------------------- the bar
def barfront(d, im):
    W, H = im.size; d.rectangle([0, 0, W, H], "#ffd86a"); d.rectangle([0, H - 60, W, H], "#0c9c8c")
    for k in range(0, W, 48): d.rectangle([k, H - 60, k + 24, H], "#14b8a6")
    d.rectangle([W / 2 - 70, 170, W / 2 + 70, H], "#7a2a1a", "#20222c", 5); d.rectangle([W / 2 - 54, 190, W / 2 + 54, 330], "#9fe0ff", "#20222c", 4); d.ellipse([W / 2 + 40, 340, W / 2 + 58, 358], "#ffd21a")
    for x in (150, W - 390): d.rectangle([x, 190, x + 240, 380], "#9fe0ff", "#fff8ec", 10); d.line([(x + 120, 190), (x + 120, 380)], "#fff8ec", 8); d.rectangle([x - 10, 380, x + 250, 396], "#e3262a")
    d.rectangle([W / 2 - 240, 30, W / 2 + 240, 130], "#e3262a", "#20222c", 6); fol.ImageDraw.Draw(im).text((W / 2, 80), "BAR TONI", font=fol.font(72), fill="#fff8ec", anchor="mm")
bm = bk.imgmat("t_barfront", fol.tex("barfront", 1100, 440, barfront), rough=0.8)
def awn(d, im):
    for k in range(0, 512, 64): d.rectangle([k, 0, k + 32, 128], "#e3262a")
am = bk.imgmat("t_awn", fol.tex("awn", 512, 128, awn), rough=0.8)
mb = MB("bar"); mb.box(-6, 0.01, 0, 6, 9, 4.4, M["c2"], top=M["walk"]); fol.uvface(mb, [(-6, 0, 0), (6, 0, 0), (6, 0, 4.4), (-6, 0, 4.4)], bm)
for (a, b) in [((-6, 0, 4.4), (6, 0.3, 4.9)), ((-6, 8.7, 4.4), (6, 9, 4.9)), ((-6, 0, 4.4), (-5.7, 9, 4.9)), ((5.7, 0, 4.4), (6, 9, 4.9))]: mb.box(*a, *b, M["white"])
for x0, x1 in ((-4.7, -1.7), (1.7, 4.7)): fol.uvface(mb, [(x0, -1.5, 2.3), (x1, -1.5, 2.3), (x1, -0.02, 2.95), (x0, -0.02, 2.95)], am); mb.face([(x1, -1.5, 2.3), (x0, -1.5, 2.3), (x0, -1.5, 2.1), (x1, -1.5, 2.1)], M["white"])
mb.cyl((0, 4, 4.38), (0, 4, 4.47), 1.5, M["dark"], 24)                                   # the hole the tower came through
for k in range(26): a = rs.uniform(0, 6.28); r = rs.uniform(1.3, 2.6); s = rs.uniform(0.12, 0.3); mb.box(r * math.cos(a) - s, 4 + r * math.sin(a) - s, 4.4, r * math.cos(a) + s, 4 + r * math.sin(a) + s, 4.4 + s, M["brick" if k % 2 else "walk"])
mb.done(C)
for x in (-3.2, 3.2):                                                                       # the terrace: parasols, tables
    mb = MB("terrace"); mb.cyl((x, -1.3, 0.14), (x, -1.3, 2.5), 0.04, M["steel"], 8); mb.cyl((x, -1.3, 2.2), (x, -1.3, 2.75), 1.25, M["c5" if x < 0 else "c9"], 16, r1=0.02)
    mb.cyl((x, -1.3, 0.14), (x, -1.3, 0.85), 0.05, M["steel"], 8); mb.cyl((x, -1.3, 0.85), (x, -1.3, 0.9), 0.5, M["white"], 20)
    for s in (-1, 1): mb.box(x + s * 0.8 - 0.2, -1.5, 0.14, x + s * 0.8 + 0.2, -1.1, 0.6, M["c0" if s < 0 else "c1"])
    mb.done(C)
# ---------------------------------------------------------------- the rest of the street and the block behind
xs = -6.0; k = 0
for wdt, h in ((7, 9.5), (6, 7.0), (8, 12.5), (6, 8.5), (7, 10.5), (6, 7.5)): house(xs - wdt - 0.3, xs - 0.3, 0, 9, h, (k * 5 + 0) % 12, k % 2 == 0); xs -= wdt + 0.3; k += 1
xs = 6.0
for wdt, h in ((6, 8.0), (8, 11.5), (6, 6.5), (7, 13.0), (6, 9.0), (7, 7.5)): house(xs + 0.3, xs + wdt + 0.3, 0, 9, h, (k * 5 + 3) % 12, k % 2 == 1); xs += wdt + 0.3; k += 1
for row, (y0, y1) in enumerate(((14, 22), (27, 35), (40, 48))):
    x = -62.0
    while x < 60:
        wdt = rs.choice((6, 7, 8, 9)); h = rs.uniform(7, 15) + row * 2
        if not (-9 < x + wdt / 2 < 9 and row == 0): house(x, x + wdt, y0, y1, h, rs.randrange(12), rs.random() < 0.6, False)
        x += wdt + rs.uniform(0.4, 2.5)
for x in range(-58, 60, 7):
    if abs(x) > 7: tree(x + 0.5, -1.1, 3.6, 1.2, "leaf" if x % 2 else "leaf2")
    if abs(x) > 12: tree(x, -10.2, 4.2, 1.5, "leaf2" if x % 2 else "leaf")
for x in range(-54, 60, 12): mb = MB("lamp"); mb.cyl((x, -2.0, 0.14), (x, -2.0, 3.6), 0.05, M["dark"], 8); mb.sphere((x, -2.0, 3.75), 0.22, M["yellow"], 12, 8); mb.done(C)
def car(x, y, col):
    mb = MB("car"); mb.rbox((x, y, 0.62), (3.6, 1.6, 0.6), M[col], 0.14); mb.rbox((x - 0.2, y, 1.15), (2.0, 1.45, 0.6), M[col], 0.2); mb.rbox((x - 0.2, y - 0.02, 1.17), (1.7, 1.5, 0.42), M["glassw"], 0.12)
    for sx in (-1.15, 1.15):
        for sy in (-0.78, 0.78): mb.cyl((x + sx, y + sy - 0.08, 0.36), (x + sx, y + sy + 0.08, 0.36), 0.34, M["tyre"], 16); mb.cyl((x + sx, y + sy - 0.09, 0.36), (x + sx, y + sy + 0.09, 0.36), 0.16, M["steel"], 10)
    mb.done(C)
car(-10.5, -3.4, "red"); car(9.5, -3.4, "yellow"); car(21, -7.6, "blue")
# the clock tower and the glass tower block
def clock(d, im):
    d.rectangle([0, 0, 256, 256], "#fff0c4"); d.ellipse([28, 28, 228, 228], "#fffdf4", "#20222c", 10); d.line([(128, 128), (128, 60)], "#20222c", 10); d.line([(128, 128), (176, 150)], "#e3262a", 8)
    for a in range(12): t = a * math.pi / 6; d.line([(128 + 84 * math.sin(t), 128 - 84 * math.cos(t)), (128 + 96 * math.sin(t), 128 - 96 * math.cos(t))], "#20222c", 6)
cm = bk.imgmat("t_clock", fol.tex("clock", 256, 256, clock), rough=0.7)
mb = MB("clocktower"); mb.box(-19, 15, 0, -14, 20, 24, M["c8"]); mb.box(-19.4, 14.6, 24, -13.6, 20.4, 24.6, M["white"]); fol.uvface(mb, [(-18.4, 14.98, 18.6), (-14.6, 14.98, 18.6), (-14.6, 14.98, 22.4), (-18.4, 14.98, 22.4)], cm)
mb.face([(-19.4, 14.6, 24.6), (-13.6, 14.6, 24.6), (-16.5, 17.5, 31)], M["c1"]); mb.face([(-13.6, 14.6, 24.6), (-13.6, 20.4, 24.6), (-16.5, 17.5, 31)], M["c1"]); mb.face([(-13.6, 20.4, 24.6), (-19.4, 20.4, 24.6), (-16.5, 17.5, 31)], M["c1"]); mb.face([(-19.4, 20.4, 24.6), (-19.4, 14.6, 24.6), (-16.5, 17.5, 31)], M["c1"])
mb.done(C)
def glass(d, im):
    W, H = im.size; d.rectangle([0, 0, W, H], "#0c9c8c")
    for j in range(24):
        for i in range(6): d.rectangle([8 + i * 42, 8 + j * 42, 40 + i * 42, 40 + j * 42], ["#7ff0e0", "#3fd0ff", "#c8fff4", "#ffe27a"][(i * 3 + j * 7 + (i * j) % 5) % 4])
gm = bk.imgmat("t_glass", fol.tex("glass", 256, 1012, glass), rough=0.15, emis_s=0.25)
mb = MB("block"); mb.box(13, 15.01, 0, 22, 24, 42, M["c6"], top=M["white"]); fol.uvface(mb, [(13, 15, 0), (22, 15, 0), (22, 15, 42), (13, 15, 42)], gm); fol.uvface(mb, [(13, 24, 0), (13, 15, 0), (13, 15, 42), (13, 24, 42)], gm)
mb.cyl((17.5, 19.5, 42), (17.5, 19.5, 50), 0.12, M["steel"], 8); mb.sphere((17.5, 19.5, 50), 0.4, M["red"], 10, 6); mb.done(C)
# hills and mountains
mb = MB("hills")
for (x, y, r, h) in ((-120, 150, 90, 30), (40, 170, 110, 38), (160, 140, 80, 26), (-30, 120, 60, 16), (-220, 190, 120, 40), (250, 200, 130, 44)): mb.sphere((x, y, -2), r, M["hill"], 28, 12, sc=(1, 0.8, h / r))
for (x, y, r, h) in ((-70, 300, 70, 150), (30, 330, 90, 190), (130, 310, 75, 160), (-170, 320, 80, 140), (230, 340, 90, 170)):
    mb.cyl((x, y, 0), (x, y, h), r, M["rock"], 9, r1=0.5); mb.cyl((x, y, h * 0.66), (x, y, h + 0.5), r * 0.36, M["snow"], 9, r1=0.3)
mb.done(C)
# clouds: banks of puffs around the tower's axis (0, 4), most of them behind it
def cloud(x, y, z, s):
    mb = MB("cloud")
    for k in range(7): mb.sphere((x + s * (k - 3) * 0.75 + rs.uniform(-0.3, 0.3) * s, y + rs.uniform(-0.5, 0.5) * s, z + (0.55 * s if k in (2, 3, 4) else 0) + rs.uniform(-0.15, 0.15) * s), s * rs.uniform(0.8, 1.25), M["cloud"], 16, 10, sc=(1, 1, 0.72))
    mb.done(C)
for (x, y, z, s) in ((-11, 22, 46, 3.2), (12, 26, 50, 3.6), (-4, 34, 56, 4.4), (15, 18, 60, 2.6), (-14, 14, 63, 2.8), (7, 30, 67, 4.0), (-9, 24, 72, 3.4), (11, 12, 75, 2.4), (-26, 40, 52, 5.0), (28, 44, 58, 5.0),
                     (-5.5, 1.5, 58.5, 1.5), (6.5, 2.5, 69.5, 1.7), (-30, 60, 80, 6), (30, 70, 84, 6), (0, 80, 90, 7)): cloud(x, y, z, s)
# the hot-air balloon
bm_, nt, out = bk._nodes("t_balloon"); lk = nt.links.new
tc = fol.N(nt, "ShaderNodeTexCoord"); sp = fol.N(nt, "ShaderNodeSeparateXYZ"); lk(tc.outputs["Object"], sp.inputs[0]); a = fol.mth(nt, "ARCTAN2", sp.outputs["Y"], sp.outputs["X"])
fr = fol.mth(nt, "FRACT", fol.mth(nt, "MULTIPLY", a, 6 / math.pi)); cr = fol.N(nt, "ShaderNodeValToRGB"); lk(fr, cr.inputs["Fac"]); cr.color_ramp.interpolation = "CONSTANT"
e = cr.color_ramp.elements; e[0].position = 0; e[0].color = bk.hexc("#e3262a"); e[1].position = 0.5; e[1].color = bk.hexc("#ffd21a")
bs = fol.N(nt, "ShaderNodeBsdfPrincipled"); lk(cr.outputs["Color"], bs.inputs["Base Color"]); lk(cr.outputs["Color"], bs.inputs["Emission Color"]); bs.inputs["Emission Strength"].default_value = 0.25; bs.inputs["Roughness"].default_value = 0.6; lk(bs.outputs[0], out.inputs["Surface"])
bx, by, bz = 7.5, 9, 52.5
ob = bpy.data.objects.new("balloon", None); C.objects.link(ob); ob.location = (bx, by, bz)
mb = MB("balloon_env"); mb.sphere((0, 0, 0), 3.0, bm_, 24, 14, sc=(1, 1, 1.15)); mb.cyl((0, 0, -4.2), (0, 0, -2.6), 0.7, bm_, 16, r1=2.0, cap=False); o2 = mb.done(C); o2.location = (bx, by, bz)
mb = MB("balloon_basket"); mb.box(bx - 0.6, by - 0.6, bz - 6.4, bx + 0.6, by + 0.6, bz - 5.4, M["basket"])
for sx in (-0.55, 0.55):
    for sy in (-0.55, 0.55): mb.cyl((bx + sx, by + sy, bz - 5.4), (bx + sx * 1.2, by + sy * 1.2, bz - 4.2), 0.025, M["dark"], 6)
mb.done(C)
# ---------------------------------------------------------------- the tower, light
fol.unit_cube("mv_tower", fol.tower_mat("tower", 0.5, 0.35), Mv, (0, 0, -0.5))
fol.light(Lc, "sun", "SUN", (0, 0, 100), 4.2, (1.0, 0.95, 0.86), 1.2, look=(-40, 60, 0))
fol.sky_world(sc, strength=1.15)
bk.setup_render(sc); bpy.context.preferences.filepaths.save_version = 0
bpy.ops.wm.save_as_mainfile(filepath="/home/user/folio/sets/town.blend", compress=True); print("SAVED town")
