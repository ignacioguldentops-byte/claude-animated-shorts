# The bar of the cochinillo reel (sets/bar0.blend, built by bar.py of that reel) plus the loose props of the "folio" reel:
#  mv_pa, mv_pb: the two halves of the sheet (unit cubes; local y = thickness; the object's red colour = number of layers);
#  mv_tower: the paper column (a unit cube standing on its origin); mv_case + mv_lid: the briefcase with the million
#  (the lid's origin is its hinge); mv_roll: the giant toilet roll; mv_tray: the tray under the diagram.
# Run: /home/user/bvenv/bin/python barx.py  ->  sets/bar.blend
import bpy, sys, math
sys.path.insert(0, "/home/user/folio")
import bk, fol
from circuito_parts import MB
bpy.ops.wm.open_mainfile(filepath="/home/user/folio/sets/bar0.blend")
C = bk.collection("movers"); M = {}
fol.roll_mats(M); P = fol.paper_mat(); TW = fol.tower_mat("tower", 0.035)
fol.unit_cube("mv_pa", P, C); fol.unit_cube("mv_pb", P, C); fol.unit_cube("mv_tower", TW, C, (0, 0, -0.5))
fol.toilet_roll(C, M)
# the briefcase: 0.5 x 0.32 x 0.11, open side up, hinge along x at y = +0.16 (the far edge), origin at the middle of its base
lea = bk.pbr("f_leather", "#7a2fd0", rough=0.45, noise=0.12, nscale=30, bump=0.3, bscale=90, coat=0.3); gold = bk.pbr("f_gold", "#ffc21a", rough=0.22, metal=1.0, noise=0.05, bump=0.0, emis="#ffb000", emis_s=0.25)
note = bk.pbr("f_note", "#3fd06a", rough=0.7, noise=0.1, nscale=60, bump=0.0, emis="#2fc060", emis_s=0.3); band = bk.pbr("f_band", "#fffdf4", rough=0.8, noise=0.0, bump=0.0, emis="#fffdf4", emis_s=0.3)
lin = bk.pbr("f_lining", "#e3262a", rough=0.8, noise=0.05, bump=0.0)
mb = MB("mv_case"); W, D, H, t = 0.5, 0.32, 0.11, 0.012
mb.box(-W / 2, -D / 2, 0, W / 2, D / 2, t, lea); mb.box(-W / 2 + t, -D / 2 + t, t, W / 2 - t, D / 2 - t, t + 0.004, lin)
for (a, b) in [((-W / 2, -D / 2, 0), (W / 2, -D / 2 + t, H)), ((-W / 2, D / 2 - t, 0), (W / 2, D / 2, H)), ((-W / 2, -D / 2, 0), (-W / 2 + t, D / 2, H)), ((W / 2 - t, -D / 2, 0), (W / 2, D / 2, H))]: mb.box(*a, *b, lea)
for x in (-W / 2, W / 2 - 0.03):
    for y in (-D / 2, D / 2 - 0.03): mb.box(x - 0.002, y - 0.002, -0.002, x + 0.032, y + 0.032, H + 0.002, gold)
for i in range(3):
    for j in range(2):
        x = -0.155 + i * 0.155; y = -0.07 + j * 0.14
        for k in range(4 if (i + j) % 2 else 5):
            z = t + 0.004 + k * 0.021; mb.box(x - 0.07, y - 0.062, z, x + 0.07, y + 0.062, z + 0.019, note); mb.box(x - 0.018, y - 0.064, z - 0.001, x + 0.018, y + 0.064, z + 0.02, band)
mb.done(C)
mb = MB("mv_lid")                                   # shut: it lies over the case (y from -D to 0 from the hinge, z 0..0.03)
mb.box(-W / 2, -D, 0, W / 2, 0, 0.03, lea); mb.box(-W / 2 + t, -D + t, -0.003, W / 2 - t, -t, 0, lin)
for x in (-0.13, 0.13): mb.box(x - 0.025, -D - 0.006, 0.0, x + 0.025, -D + 0.004, 0.03, gold)
mb.cyl((-0.06, -D - 0.012, 0.015), (0.06, -D - 0.012, 0.015), 0.009, gold, 10)
mb.done(C)
# the tray under the sheet of the diagram (0.72 x 0.36): deep blue with a gold rim, origin at the middle of its base
tray = bk.pbr("f_tray", "#1f3ac0", rough=0.35, noise=0.06, nscale=20, bump=0.1, bscale=60, coat=0.4)
mb = MB("mv_tray"); mb.box(-0.36, -0.18, 0, 0.36, 0.18, 0.012, tray)
for (x0, y0, x1, y1) in [(-0.36, -0.18, 0.36, -0.165), (-0.36, 0.165, 0.36, 0.18), (-0.36, -0.18, -0.345, 0.18), (0.345, -0.18, 0.36, 0.18)]: mb.box(x0, y0, 0, x1, y1, 0.022, gold)
mb.done(C)
bpy.context.preferences.filepaths.save_version = 0
bpy.ops.wm.save_as_mainfile(filepath="/home/user/folio/sets/bar.blend", compress=True); print("SAVED bar")
