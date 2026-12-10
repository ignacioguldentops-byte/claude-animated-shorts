# The school corridor of the record (set "hall", Z up, metres): x -2.2..2.2, y -4..50, 3.3 m high. Lockers in bright colours
# along both walls, classroom doors, posters and pennants above, a chequered floor, light panels in the ceiling, a double
# door with a window at the far end. Loose props: mv_roll (the giant toilet roll, axis along x) and mv_strip (the paper it
# leaves on the floor: a unit cube whose origin is its near end, local y along its length).
# Run: /home/user/bvenv/bin/python hall.py  ->  sets/hall.blend
import bpy, sys, math, random, shutil, os
sys.path.insert(0, "/home/user/folio")
import bk, fol
from circuito_parts import MB
bk.TEX = "/home/user/folio/tex/hall"; shutil.rmtree(bk.TEX, ignore_errors=True); os.makedirs(bk.TEX, exist_ok=True)
sc = bk.reset(); C = bk.collection("hall"); Lc = bk.collection("lights"); Mv = bk.collection("movers"); rs = random.Random(3)
PAL = fol.PAL; X0, X1, Y0, Y1, H = -2.2, 2.2, -4.0, 50.0, 3.3
def P(n, c, **k): return bk.pbr("h_" + n, c, **k)
M = dict(wall=P("wall", "#ffe9a8", rough=0.9, noise=0.06, nscale=3, bump=0.1, bscale=60), ceil=P("ceil", "#fffdf4", rough=0.9, noise=0.03), dark=P("dark", "#20222c", rough=0.6, noise=0.0, bump=0.0),
         steel=P("steel", "#d0d4e0", rough=0.3, metal=1.0, noise=0.05, bump=0.0), panel=bk.emit("h_panel", "#fff8e8", 3.0), skirt=P("skirt", "#1f63e6", rough=0.5, noise=0.05, coat=0.3),
         door=P("door", "#17a84b", rough=0.5, noise=0.08, coat=0.3), glassw=P("glassw", "#9fe0ff", rough=0.08, noise=0.05, coat=0.8, emis="#bfeaff", emis_s=0.9), wood=P("wood", "#c8823a", rough=0.6, noise=0.3, nscale=12, bump=0.2),
         gold=P("gold", "#ffc21a", rough=0.25, metal=1.0, noise=0.05, bump=0.0, emis="#ffb000", emis_s=0.25), red=P("red", "#e3262a", rough=0.4, noise=0.05, coat=0.5), exit=bk.emit("h_exit", "#3fff7a", 3.0))
for i, c in enumerate(PAL): M[f"c{i}"] = P(f"c{i}", c, rough=0.42, noise=0.06, nscale=6, bump=0.0, coat=0.35)
def floor(d, im):
    for i in range(4):
        for j in range(4): d.rectangle([i * 64, j * 64, i * 64 + 64, j * 64 + 64], "#ff8a1a" if (i + j) % 2 else "#fff3d0"); d.rectangle([i * 64, j * 64, i * 64 + 64, j * 64 + 64], None, "#c8a070", 1)
fm = bk.imgmat("h_floor", fol.tex("floor", 256, 256, floor), rough=0.22, scale=(1 / 2.2, 1 / 2.2), spec=0.6)
mb = MB("shell"); mb.box(X0, Y0, -0.2, X1, Y1, 0, M["dark"], top=fm); mb.box(X0 - 0.2, Y0, 0, X0, Y1, H, M["wall"]); mb.box(X1, Y0, 0, X1 + 0.2, Y1, H, M["wall"]); mb.box(X0, Y1, 0, X1, Y1 + 0.2, H, M["wall"]); mb.box(X0, Y0 - 0.2, 0, X1, Y0, H, M["wall"])
mb.box(X0, Y0, H, X1, Y1, H + 0.2, M["ceil"])
for s, x in ((1, X0), (-1, X1)): mb.box(x, Y0, 2.0, x + s * 0.02, Y1, 2.12, M["skirt"]); mb.box(x, Y0, 0, x + s * 0.03, Y1, 0.12, M["skirt"])
y = -1.5
while y < Y1: mb.box(-0.7, y, H - 0.03, 0.7, y + 1.6, H - 0.005, M["panel"]); mb.box(-0.76, y - 0.06, H - 0.05, 0.76, y + 1.66, H - 0.02, M["steel"]); y += 4.5
# the far end: a double door with windows, an exit sign, a wall clock
mb.box(-1.1, Y1 - 0.06, 0, 1.1, Y1, 2.3, M["door"]); mb.box(-0.02, Y1 - 0.08, 0, 0.02, Y1, 2.3, M["dark"])
for x in (-0.55, 0.55): mb.box(x - 0.3, Y1 - 0.09, 1.2, x + 0.3, Y1 - 0.05, 2.0, M["glassw"]); mb.box(x - 0.42 + (0.72 if x < 0 else 0), Y1 - 0.12, 1.0, x - 0.3 + (0.72 if x < 0 else 0), Y1 - 0.05, 1.1, M["steel"])
mb.box(-0.4, Y1 - 0.1, 2.45, 0.4, Y1 - 0.04, 2.75, M["exit"])
mb.done(C)
# lockers (0.4 wide, 1.9 high, 0.45 deep) and a classroom door every 8 m, on both walls
def poster(k):
    def fn(d, im):
        c = PAL[k % 12]; d.rectangle([0, 0, 192, 256], c); d.rectangle([10, 10, 182, 246], None, "#fffdf4", 6)
        if k % 4 == 0: d.ellipse([46, 60, 146, 160], "#ffd21a"); [d.line([(96, 110), (96 + 90 * math.cos(a * 0.785), 110 + 90 * math.sin(a * 0.785))], "#ffd21a", 6) for a in range(8)]
        elif k % 4 == 1: d.polygon([(96, 40), (150, 200), (42, 200)], "#fffdf4"); d.ellipse([76, 110, 116, 150], c)
        elif k % 4 == 2: [d.rectangle([40 + i * 40, 200 - h, 68 + i * 40, 200], "#fffdf4") for i, h in enumerate((60, 110, 150))]
        else: d.ellipse([50, 50, 142, 142], "#fffdf4"); d.rectangle([86, 142, 106, 200], "#fffdf4"); d.rectangle([56, 196, 136, 214], "#fffdf4")
    return bk.imgmat(f"h_poster{k}", fol.tex(f"poster{k}", 192, 256, fn), rough=0.7, emis_s=0.15)
POST = [poster(k) for k in range(8)]
for side, xw in ((1, X0), (-1, X1)):
    mb = MB(f"lockers{side}"); y = Y0 + 0.3; k = 0 if side > 0 else 5
    while y < Y1 - 1.5:
        if int((y + 2.0) / 8.0) != int((y + 2.0 + 0.4) / 8.0) and y > 2:                       # a classroom door
            mb.box(xw, y, 0, xw + side * 0.06, y + 1.1, 2.15, M[f"c{(k * 3) % 12}"]); mb.box(xw + side * 0.05, y + 0.3, 1.2, xw + side * 0.08, y + 0.8, 1.9, M["glassw"]); mb.sphere((xw + side * 0.1, y + 0.95, 1.05), 0.045, M["gold"], 10, 6)
            mb.box(xw + side * 0.0, y - 0.08, 0, xw + side * 0.08, y, 2.23, M["ceil"]); mb.box(xw, y + 1.1, 0, xw + side * 0.08, y + 1.18, 2.23, M["ceil"]); mb.box(xw, y - 0.08, 2.15, xw + side * 0.08, y + 1.18, 2.23, M["ceil"]); y += 1.5; continue
        c = M[f"c{k % 12}"]; x0, x1 = xw, xw + side * 0.45; f = x1
        mb.box(x0, y + 0.01, 0.1, x1, y + 0.39, 1.95, c); mb.box(x0, y, 0, x1 - side * 0.03, y + 0.4, 0.1, M["dark"])
        for z in (1.62, 1.68, 1.74, 0.34, 0.4, 0.46): mb.box(f, y + 0.08, z, f + side * 0.006, y + 0.32, z + 0.025, M["dark"])
        mb.box(f, y + 0.3, 1.0, f + side * 0.02, y + 0.35, 1.16, M["steel"]); mb.box(f, y + 0.12, 1.3, f + side * 0.006, y + 0.28, 1.42, M["ceil"])
        y += 0.4; k += 1
    y = 0.6; k = 0 if side > 0 else 3
    while y < Y1 - 3:                                                                            # posters above the lockers
        fol.uvface(mb, [(xw + side * 0.012, y if side > 0 else y + 0.9, 2.25), (xw + side * 0.012, y + 0.9 if side > 0 else y, 2.25), (xw + side * 0.012, y + 0.9 if side > 0 else y, 3.1), (xw + side * 0.012, y if side > 0 else y + 0.9, 3.1)], POST[k % 8]); y += 2.6; k += 1
    mb.done(C)
# pennant garlands across the corridor, a trophy cabinet, a bin, a water fountain, a bench
mb = MB("garlands")
for gy in range(4, 48, 5):
    for i in range(12):
        x = X0 + 0.2 + i * (X1 - X0 - 0.4) / 11; z = 3.05 - 0.35 * math.sin(math.pi * i / 11); mb.face([(x - 0.13, gy, z), (x + 0.13, gy, z), (x, gy, z - 0.3)], M[f"c{(i + gy) % 12}"]); mb.face([(x + 0.13, gy + 0.004, z), (x - 0.13, gy + 0.004, z), (x, gy + 0.004, z - 0.3)], M[f"c{(i + gy) % 12}"])
mb.done(C)
mb = MB("things"); mb.cyl((1.5, 6.3, 0), (1.5, 6.3, 0.7), 0.22, M["c1"], 16, r1=0.26); mb.box(-1.74, 9.0, 0.5, -1.4, 9.5, 0.95, M["steel"]); mb.box(-1.74, 9.05, 0, -1.5, 9.45, 0.5, M["steel"])
mb.box(-1.74, 13.2, 0.42, -1.3, 14.8, 0.48, M["wood"])
for yy in (13.3, 14.7): mb.box(-1.7, yy - 0.04, 0, -1.34, yy + 0.04, 0.42, M["steel"])
mb.done(C)
# ---------------------------------------------------------------- props, light
fol.roll_mats(M); fol.toilet_roll(Mv, M)
fol.unit_cube("mv_strip", M["tp"], Mv, (0, -0.5, 0)); fol.unit_cube("mv_pa", fol.paper_mat(), Mv)
y = -0.7
while y < Y1: fol.light(Lc, f"l{y:.0f}", "AREA", (0, y, H - 0.1), 105, (1.0, 0.97, 0.9), 1.4, 1.6, look=(0, y, 0)); y += 4.5
fol.light(Lc, "key", "AREA", (0.8, -2.6, 2.2), 90, (1.0, 0.96, 0.9), 2.0, 1.2, look=(0, 3, 1.3))
w = bpy.data.worlds.new("w"); sc.world = w; w.use_nodes = True; w.node_tree.nodes["Background"].inputs[0].default_value = (0.4, 0.5, 0.7, 1); w.node_tree.nodes["Background"].inputs[1].default_value = 0.3
bk.setup_render(sc); bpy.context.preferences.filepaths.save_version = 0
bpy.ops.wm.save_as_mainfile(filepath="/home/user/folio/sets/hall.blend", compress=True); print("SAVED hall")
