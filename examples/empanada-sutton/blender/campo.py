# The touchline of a small non-league ground on a cup night (2017): floodlit 3G pitch, red apron, the home dugout
# (amber steel frame, perspex back, a row of bucket seats), advertising boards, a covered terrace full of fans in amber
# and brown, a far stand, floodlight pylons, houses with lit windows, deep blue night sky.
# Z-up metres. The touchline runs along x at y = 0; the pitch is y < 0 (far touchline y = -56, halfway line x = 0).
# The dugout stands at x -2.6..2.6, y 2.0..3.1 (seats: top z 0.46, y 2.5..2.9). Terrace behind: y 4.0..9.0.
import bpy, bmesh, math, random, glob, os, sys, importlib.util
import numpy as np
from mathutils import Vector
sys.path.insert(0, "/home/user/empa")
import bk, kit
from bk import hexc
_sp = importlib.util.spec_from_file_location("stadium_old", "/home/user/coch/stadium.py"); st = importlib.util.module_from_spec(_sp); _sp.loader.exec_module(st)

AMB, BRN = "#f5a30f", "#5a3216"

def crowd_cards():
    """the fan cards of the cochinillo reel with the striped shirts repainted amber and brown"""
    from PIL import Image
    import colorsys
    D = "/home/user/empa/cards/crowd"; os.makedirs(D, exist_ok=True)
    for fp in sorted(glob.glob("/home/user/coch/cards/crowd/f*_*.png")):
        out = f"{D}/{os.path.basename(fp)}"
        if os.path.exists(out): continue
        a = np.asarray(Image.open(fp).convert("RGBA")).astype(np.float32) / 255
        r, g, b = a[..., 0], a[..., 1], a[..., 2]; mx = a[..., :3].max(-1); mn = a[..., :3].min(-1); sat = (mx - mn) / (mx + 1e-6)
        blue = (b > r * 1.25) & (b > g * 1.1) & (sat > 0.3)
        red = (r > g * 1.6) & (r > b * 1.15) & (sat > 0.4) & (mx > 0.3)
        v = mx[..., None]
        a[..., :3] = np.where(blue[..., None], np.array(hexc(BRN)[:3]) ** (1 / 2.2) * (0.7 + 0.9 * v), a[..., :3])
        a[..., :3] = np.where(red[..., None], np.array([0.98, 0.66, 0.08]) * (0.55 + 0.6 * v), a[..., :3])
        Image.fromarray((np.clip(a, 0, 1) * 255).astype(np.uint8)).save(out)
    return sorted(glob.glob(f"{D}/f*_0.png"))

def boards_png():
    """a strip of colourful static advertising boards: emblem + bars that read as brand names, no words"""
    from PIL import Image, ImageDraw
    os.makedirs(bk.TEX + "/campo", exist_ok=True); path = f"{bk.TEX}/campo/emp_boards.png"   # own folder: another set's builder must not drop these
    if os.path.exists(path): return path
    n = 12; PW, Hh = 1024, 224; W = PW * n; im = Image.new("RGB", (W, Hh), (240, 240, 240)); d = ImageDraw.Draw(im); rs = random.Random(11)
    pal = [((226, 51, 43), (255, 240, 200)), ((20, 80, 224), (255, 214, 40)), ((247, 200, 30), (30, 30, 40)), ((47, 180, 85), (255, 255, 255)), ((238, 92, 150), (255, 255, 255)),
           ((245, 131, 31), (40, 30, 90)), ((23, 184, 176), (255, 255, 255)), ((120, 60, 200), (255, 220, 60))]
    for k in range(n):
        bg, fg = pal[k % len(pal)]; x0 = k * PW; d.rectangle([x0, 0, x0 + PW - 1, Hh], fill=bg)
        ex = x0 + rs.randint(80, 140); kind = k % 4
        if kind == 0: d.ellipse([ex - 64, 46, ex + 64, 178], fill=fg); d.ellipse([ex - 34, 76, ex + 34, 148], fill=bg)
        elif kind == 1: d.polygon([(ex - 68, 176), (ex, 46), (ex + 68, 176)], fill=fg)
        elif kind == 2: d.rectangle([ex - 60, 50, ex + 60, 174], fill=fg); d.rectangle([ex - 60, 100, ex + 60, 124], fill=bg)
        else: d.polygon([(ex - 66, 112), (ex, 44), (ex + 66, 112), (ex, 180)], fill=fg)
        x = ex + 120
        while x < x0 + PW - 100:
            w = rs.randint(38, 84); t = rs.choice([0, 1, 2])
            if t == 0: d.rectangle([x, 68, x + w, 156], fill=fg)
            elif t == 1: d.ellipse([x, 68, x + 88, 156], fill=fg); d.ellipse([x + 26, 94, x + 62, 130], fill=bg); w = 88
            else: d.rectangle([x, 68, x + w, 96], fill=fg); d.rectangle([x, 68, x + 26, 156], fill=fg); d.rectangle([x, 128, x + w, 156], fill=fg)
            x += w + rs.randint(16, 30)
        d.rectangle([x0, 0, x0 + 11, Hh], fill=(250, 250, 250)); d.rectangle([x0 + PW - 12, 0, x0 + PW - 1, Hh], fill=(250, 250, 250))
    im.save(path); return path

def corrug_png(name, cols, n=6):
    N = 512; y, x = np.mgrid[0:N, 0:N] / N
    band = np.floor(x * n).astype(int) % len(cols); col = np.array(cols)[band]
    rib = 0.86 + 0.14 * np.cos(x * n * 8 * 2 * np.pi); f = bk.fbm(N, N, 4, seed=5, base=16)[..., None]
    return bk.save_png(np.clip(col * rib[..., None] * (0.92 + 0.16 * f), 0, 1), name)

def brick_png():
    N = 512; a = np.zeros((N, N, 3)); rs = np.random.RandomState(4); rows = 16; bh = N // rows
    for r in range(rows):
        off = (r % 2) * 32
        for c in range(-1, 9):
            x0 = c * 64 + off; col = np.array([0.62, 0.20, 0.12]) * (0.8 + 0.4 * rs.rand()) + rs.rand(3) * 0.04
            a[r * bh + 3:(r + 1) * bh, max(0, x0 + 3):max(0, min(N, x0 + 64))] = col
    a[a.sum(-1) == 0] = (0.72, 0.68, 0.6)
    return bk.save_png(np.clip(a * (0.9 + 0.2 * bk.fbm(N, N, 5, seed=2, base=8)[..., None]), 0, 1), "campo/emp_brick")

def pie(C, name, bitten):
    """a round golden pie in a foil tray (radius 0.1 at scale 1), optionally with a bite out of it"""
    m_p = bk.pbr("emp_pastry", "#e0a13c", rough=0.55, noise=0.5, nscale=9.0, bump=0.5, bscale=60.0, base2="#b06a1e")
    m_f = bk.pbr("emp_filling", "#4a230f", rough=0.5, noise=0.4, nscale=20, bump=0.4)
    m_t = bk.pbr("emp_foil", "#d8dce2", rough=0.25, metal=1.0, noise=0.2, nscale=30, bump=0.3, bscale=90)
    obs = []
    bpy.ops.mesh.primitive_uv_sphere_add(segments=40, ring_count=20, radius=1); ob = bpy.context.object; ob.scale = (0.092, 0.092, 0.042); ob.location = (0, 0, 0.045)
    bpy.ops.object.transform_apply(scale=True, location=True); ob.data.materials.append(m_p); ob.data.materials.append(m_f)
    for p in ob.data.polygons: p.use_smooth = True
    BC = (0.1, -0.05); BR = 0.052
    if bitten:   # cut the bite out of the body alone (a clean closed mesh); a boolean on the joined pie deleted the whole body
        bpy.ops.mesh.primitive_uv_sphere_add(segments=24, ring_count=12, radius=BR, location=(BC[0], BC[1], 0.05)); cut = bpy.context.object
        cut.data.materials.append(m_f)
        md = ob.modifiers.new("bite", "BOOLEAN"); md.operation = "DIFFERENCE"; md.object = cut; md.solver = "EXACT"
        bpy.context.view_layer.objects.active = ob; bpy.ops.object.modifier_apply(modifier="bite"); bpy.data.objects.remove(cut)
    obs.append(ob)
    for k in range(22):  # crimped rim
        t = k / 22 * 2 * math.pi; cx, cy = 0.092 * math.cos(t), 0.092 * math.sin(t)
        if bitten and math.hypot(cx - BC[0], cy - BC[1]) < BR + 0.008: continue
        bpy.ops.mesh.primitive_uv_sphere_add(segments=10, ring_count=6, radius=0.017, location=(cx, cy, 0.05)); o = bpy.context.object
        o.scale = (1, 1, 0.6); o.data.materials.append(m_p); obs.append(o)
        for p in o.data.polygons: p.use_smooth = True
    for t in (0.5, 2.6, 4.7):  # steam slits
        if bitten and math.hypot(0.02 * math.cos(t) - BC[0], 0.02 * math.sin(t) - BC[1]) < BR + 0.02: continue
        o = bk.box("slit", -0.018, -0.003, 0.084, 0.018, 0.003, 0.0875, m_f); o.rotation_euler = (0, 0, t); o.location.x += 0.02 * math.cos(t); o.location.y += 0.02 * math.sin(t); obs.append(o)
    ob = bk.join(obs, name)
    tray = bk.cyl(name + "tray", (0, 0, 0), (0, 0, 0.03), 0.105, m_t, 28)
    ob2 = bk.join([ob, tray], name); bk.move(ob2, C); return ob2

def build(sc):
    random.seed(7)
    C = bk.collection("campo"); L = bk.collection("lights")
    # ------------- pitch, lines, apron
    g = bk.plane("pitch", 150, 66, (0, -32, 0), mat=st.grass_mat()); kit.uvscale(g, 1 / 44, 1 / 44); bk.move(g, C)
    m_line = bk.pbr("emp_line", "#f4f4ee", rough=0.7, noise=0.1)
    for (x0, y0, x1, y1) in [(-50, -0.06, 50, 0.06), (-0.06, -56, 0.06, 0), (-50, -56.06, 50, -55.94), (-50.06, -56, -49.94, 0), (49.94, -56, 50.06, 0)]:
        bk.move(bk.box("line", x0, y0, 0.0, x1, y1, 0.004, m_line), C)
    for x in (-6, 6): bk.move(bk.box("tline", x - 0.04, 0.0, 0.0, x + 0.04, 0.9, 0.004, m_line), C)
    m_track = bk.pbr("emp_track", "#d2452a", rough=0.85, noise=0.35, nscale=40, bump=0.3, bscale=160, base2="#a8301c")
    bk.move(bk.box("apron", -75, 0.95, -0.05, 75, 3.6, 0.012, m_track), C)
    bk.move(bk.box("aprond", -75, 3.6, -0.05, 75, 12, 0.01, bk.pbr("emp_conc", "#8c8a92", rough=0.9, noise=0.3, nscale=12, bump=0.2)), C)
    # ------------- the dugout
    m_fr = bk.pbr("emp_frame", AMB, rough=0.35, noise=0.08, coat=0.4); m_frb = bk.pbr("emp_frameb", BRN, rough=0.4, noise=0.1, coat=0.3)
    m_px = kit.glass_mat("emp_perspex", "#bfe6ff", 0.05)
    DX, Y0, Y1, ZR = 2.6, 2.0, 3.1, 2.1
    for x in (-DX, -1.3, 0, 1.3, DX):
        bk.move(bk.box("dpost", x - 0.035, Y1 - 0.07, 0, x + 0.035, Y1, ZR, m_fr), C)
    for x in (-DX, DX):
        bk.move(bk.box("dpostf", x - 0.035, Y0 - 0.25, 0, x + 0.035, Y0 - 0.18, ZR + 0.12, m_fr), C)
        bk.move(bk.box("dside", x - 0.01, Y0 - 0.2, 0.25, x + 0.01, Y1 - 0.05, ZR, m_px), C)
        bk.move(bk.box("dsidek", x - 0.03, Y0 - 0.2, 0.0, x + 0.03, Y1, 0.25, m_frb), C)
    bk.move(bk.box("dback", -DX, Y1 - 0.045, 0.3, DX, Y1 - 0.025, ZR, m_px), C)
    bk.move(bk.box("dbackk", -DX, Y1 - 0.06, 0.0, DX, Y1, 0.3, m_frb), C)
    bk.move(bk.box("drail", -DX, Y1 - 0.07, 1.15, DX, Y1, 1.21, m_fr), C)
    roof = bk.box("droof", -DX - 0.12, Y0 - 0.45, ZR + 0.02, DX + 0.12, Y1 + 0.1, ZR + 0.07, m_fr); roof.rotation_euler = (-0.09, 0, 0); roof.location.z += 0.07; bk.move(roof, C)
    fas = bk.box("dfascia", -DX - 0.12, Y0 - 0.47, ZR + 0.02, DX + 0.12, Y0 - 0.43, ZR + 0.3, bk.pbr("emp_dfascia", "#1f4fd8", rough=0.35, noise=0.08, coat=0.4)); bk.move(fas, C)
    m_sa = bk.pbr("emp_seatA", AMB, rough=0.3, noise=0.05, coat=0.5); m_sb = bk.pbr("emp_seatB", "#7a4a22", rough=0.3, noise=0.05, coat=0.5)
    m_steel = bk.pbr("emp_steel", "#9aa0aa", rough=0.3, metal=1.0, noise=0.1)
    for i in range(7):
        x = -2.1 + 0.7 * i; m = m_sa if i % 2 == 0 else m_sb
        bk.move(bk.box("dseat", x - 0.27, 2.5, 0.38, x + 0.27, 2.92, 0.46, m, bevel=0.03), C)
        bk.move(bk.box("dseatb", x - 0.27, 2.86, 0.44, x + 0.27, 2.94, 0.98, m, bevel=0.03), C)
    bk.move(bk.box("dbeam", -2.4, 2.66, 0.3, 2.4, 2.76, 0.38, m_steel), C)
    for x in (-2.3, -0.7, 0.7, 2.3): bk.move(bk.box("dleg", x - 0.03, 2.66, 0, x + 0.03, 2.76, 0.3, m_steel), C)
    # things in and around the dugout (kept at |x| > 1.5 so the middle seats stay clear for the characters)
    cols = [kit.RED, kit.BLUE, kit.GRN, kit.PNK, kit.TEAL, kit.YEL, kit.ORG]
    m_crate = bk.pbr("emp_crate", kit.BLUE, rough=0.4, noise=0.1)
    bk.move(bk.box("crate", 3.0, 2.3, 0, 3.55, 2.7, 0.3, m_crate, bevel=0.01), C)
    for i in range(6):
        x = 3.1 + 0.17 * (i % 3); y = 2.4 + 0.2 * (i // 3)
        bk.move(bk.cyl("bottle", (x, y, 0.05), (x, y, 0.4), 0.04, bk.pbr(f"emp_bot{i}", cols[i], rough=0.25, coat=0.5), 12), C)
        bk.move(bk.cyl("bcap", (x, y, 0.4), (x, y, 0.45), 0.02, m_line, 10), C)
    for i, x in enumerate((-3.0, -3.25, -3.5)):
        for k in range(3): bk.move(bk.cyl("cone", (x, 2.2, 0.02 + 0.04 * k), (x, 2.2, 0.3 + 0.04 * k), 0.11 - 0.012 * k, bk.pbr(f"emp_cone{i}", cols[(i * 2) % 7], rough=0.5), 14), C)
    bag = bk.box("kitbag", -3.9, 2.4, 0, -3.1, 2.8, 0.36, bk.pbr("emp_bag", kit.TEAL, rough=0.7, noise=0.3, bump=0.3), bevel=0.12); bk.move(bag, C)
    m_ball = bk.pbr("emp_ball", "#fbfbf6", rough=0.35, noise=0.05, coat=0.3)
    for (x, y) in [(3.9, 2.3), (4.2, 2.55), (-4.3, 2.3)]:
        bpy.ops.mesh.primitive_uv_sphere_add(segments=24, ring_count=12, radius=0.11, location=(x, y, 0.11)); b = bpy.context.object; b.data.materials.append(m_ball); bk.move(b, C)
        for p in b.data.polygons: p.use_smooth = True
    for i, c in enumerate([kit.PNK, kit.GRN, kit.ORG]):   # bibs folded on the end seats
        bk.move(bk.box("bib", 1.9, 2.55, 0.46 + 0.035 * i, 2.3, 2.85, 0.495 + 0.035 * i, bk.pbr(f"emp_bib{i}", c, rough=0.8, noise=0.2), bevel=0.012), C)
    # ------------- boards and wall behind the apron
    m_bd = bk.imgmat("emp_boardsm", boards_png(), rough=0.45, emis_s=0.08)
    for (y, sgn) in [(3.55, 1), (-58.2, -1)]:
        bm = bmesh.new(); uv = bm.loops.layers.uv.new(); x0, x1 = -60 * sgn, 60 * sgn
        vs = [bm.verts.new(v) for v in [(x0, y, 0.0), (x1, y, 0.0), (x1, y, 0.95), (x0, y, 0.95)]]; f = bm.faces.new(vs)
        for l, c in zip(f.loops, [(0, 0), (120 / 52.0, 0), (120 / 52.0, 1), (0, 1)]): l[uv].uv = c
        bk.move(bk.obj_from_bm("boards", bm, m_bd), C)
    bk.move(bk.box("boardback", -60, 3.56, 0, 60, 3.66, 0.98, m_frb), C)
    # ------------- the terrace: steps, crush barriers, fans, back wall, roof
    m_step = bk.pbr("emp_step", "#9a989f", rough=0.9, noise=0.3, nscale=10, bump=0.2); NS, SD, SH, TZ = 8, 0.62, 0.27, 0.35
    files = crowd_cards(); cmesh = bk.card_mesh("crowdcard"); cmats = [bk.card_mat(fp, emit_k=0.3, lit_k=0.6) for fp in files]; cmesh.materials.append(cmats[0])
    crowd = bk.collection("crowd")
    def fans(x0, x1, y, z, yaw, pitch=0.6, occ=0.93, s=0.92):
        x = x0
        while x < x1:
            if random.random() < occ:
                ob = bpy.data.objects.new("fan", cmesh); crowd.objects.link(ob); ob.location = (x + random.uniform(-0.08, 0.08), y + random.uniform(-0.06, 0.06), z)
                ob.rotation_euler = (0, 0, yaw + random.uniform(-0.2, 0.2)); k = s * random.uniform(0.94, 1.04); ob.scale = (k, k, k)
                ob.material_slots[0].link = "OBJECT"; ob.material_slots[0].material = random.choice(cmats)
            x += pitch
    for r in range(NS):
        y = 4.0 + r * SD; z = TZ + r * SH
        bk.move(bk.box("step", -40, y, 0, 40, y + SD, z, m_step), C)
        fans(-26, 26, y + 0.32, z, 0.0)
        if r in (2, 5):
            for x in range(-24, 25, 4):
                bk.move(bk.cyl("barr", (x - 1.2, y + 0.05, z + 0.95), (x + 1.2, y + 0.05, z + 0.95), 0.03, m_fr, 10), C)
                for xx in (x - 1.2, x + 1.2): bk.move(bk.cyl("barp", (xx, y + 0.05, z), (xx, y + 0.05, z + 0.95), 0.03, m_fr, 10), C)
    yb = 4.0 + NS * SD; zt = TZ + NS * SH
    m_cor = bk.imgmat("emp_corrm", corrug_png("campo/emp_corr2", [(0.96, 0.52, 0.04), (0.33, 0.16, 0.06)], 2), rough=0.5)
    kit.wallplane(C, "terrback", (-40, yb), (40, yb), 0, 7.2, m_cor, reps_per_m=1 / 1.3)
    m_roof = bk.pbr("emp_troof", "#3a2a22", rough=0.6, noise=0.2)
    rf = bk.box("troof", -40, 2.9, 7.2, 40, yb + 0.3, 7.32, m_roof); rf.rotation_euler = (0.06, 0, 0); bk.move(rf, C)
    bk.move(bk.box("tfascia", -40, 2.85, 6.55, 40, 2.95, 7.05, bk.pbr("emp_fascia", AMB, rough=0.4, noise=0.1)), C)
    for x in range(-36, 37, 8):
        bk.move(bk.box("tcol", x - 0.09, yb - 0.3, 0, x + 0.09, yb - 0.12, 7.2, m_frb), C)
        bk.move(bk.box("ttruss", x - 0.06, 3.0, 6.95, x + 0.06, yb, 7.15, m_frb), C)
        bk.move(bk.box("tlamp", x + 3.6, 3.3, 6.86, x + 4.4, 3.5, 6.92, bk.emit("emp_tlampglow", "#fff0d0", 14.0)), C)
        o = kit.light(L, f"tl{x}", "AREA", (x + 4, 3.6, 6.8), 650, (1.0, 0.93, 0.8), 1.2, look=(x + 4, 7.0, 1.5)); o.visible_camera = False
    # ------------- far side: boards, a low seated stand with fans, clubhouse
    for r in range(6):
        y = -59.0 - r * 0.8; z = 0.5 + r * 0.42
        bk.move(bk.box("fstep", -44, y - 0.8, 0, 44, y, z, m_step), C)
        fans(-42, 42, y - 0.4, z, math.pi, pitch=0.62, occ=0.9, s=1.0)
    kit.wallplane(C, "farback", (40 + 4, -64.0), (-44, -64.0), 0, 8.0, m_cor, reps_per_m=1 / 3.0)
    fr = bk.box("froof", -44, -64.3, 8.0, 44, -57.6, 8.12, m_roof); fr.rotation_euler = (-0.05, 0, 0); bk.move(fr, C)
    bk.move(bk.box("ffascia", -44, -57.65, 7.3, 44, -57.55, 7.8, bk.pbr("emp_fascia2", kit.RED, rough=0.4, noise=0.1)), C)
    for x in range(-40, 41, 10):
        o = kit.light(L, f"fl{x}", "AREA", (x, -58.2, 7.4), 1300, (1.0, 0.93, 0.8), 1.5, look=(x, -61.5, 2.0)); o.visible_camera = False
    # ------------- the ends: goals, brick walls, houses with lit windows
    m_net = bk.imgmat("emp_netm", st.net_png(), rough=0.8, alpha=True); m_post = bk.pbr("emp_post", "#fbfbf6", rough=0.3, coat=0.4)
    for sx in (-1, 1):
        gx = 50 * sx
        for y in (-24.34, -31.66): bk.move(bk.cyl("gpost", (gx, y, 0), (gx, y, 2.44), 0.06, m_post, 14), C)
        bk.move(bk.cyl("gbar", (gx, -24.34, 2.44), (gx, -31.66, 2.44), 0.06, m_post, 14), C)
        n = bk.plane("gnet", 7.32, 2.44, (gx + 1.8 * sx, -28, 1.22), (math.pi / 2, 0, math.pi / 2), m_net); kit.uvscale(n, 0.5, 0.5); bk.move(n, C)
        m_br = bk.imgmat("emp_brickm", brick_png(), rough=0.85, bump=0.4)
        kit.wallplane(C, "endwall", (58 * sx, -70) if sx > 0 else (58 * sx, 14), (58 * sx, 14) if sx > 0 else (58 * sx, -70), 0, 3.0, m_br, reps_per_m=1 / 2.0)
        for k in range(9):
            y = -66 + k * 9.2; h = random.uniform(6.5, 9.5); col = random.choice(["#b5523a", "#c9843c", "#8a4a5e", "#4a6a9a", "#b0a070"])
            bk.move(bk.box("house", 62 * sx - 3.5, y, 0, 62 * sx + 3.5, y + 8.4, h, bk.pbr(f"emp_house{k}{sx}", col, rough=0.9, noise=0.3)), C)
            for wy in (1.4, 4.2, 6.4):
                for wz in (3.8, 5.6):
                    if random.random() < 0.7: bk.move(bk.box("win", 62 * sx - 3.56 * sx - 0.02, y + wy, wz, 62 * sx - 3.56 * sx + 0.02, y + wy + 0.9, wz + 1.1, bk.emit(f"emp_winglow{random.randint(0, 2)}", random.choice(["#ffd27a", "#ffe9b0", "#a8d8ff"]), 3.0)), C)
    # ------------- floodlight pylons
    m_py = bk.pbr("emp_pylon", "#b9bcc4", rough=0.4, metal=0.8, noise=0.1); m_lamp = bk.emit("emp_floodglow", "#fff8ea", 60.0)
    PY = [(-30, 12.5), (30, 12.5), (-30, -67), (30, -67)]
    for i, (x, y) in enumerate(PY):
        bk.move(bk.cyl("pylon", (x, y, 0), (x, y, 24), 0.28, m_py, 12), C)
        sy = -1 if y > 0 else 1
        bk.move(bk.box("pframe", x - 2.2, y - 0.15, 22.4, x + 2.2, y + 0.15, 25.6, m_py), C)
        for a in range(4):
            for b in range(3):
                d = bk.cyl("plamp", (x - 1.65 + 1.1 * a, y + 0.16 * sy, 23.0 + 1.0 * b), (x - 1.65 + 1.1 * a, y + 0.22 * sy, 23.0 + 1.0 * b), 0.4, m_lamp, 14); bk.move(d, C)
    for o in bpy.data.objects:
        if o.name.split(".")[0] in ("troof", "tfascia", "ttruss", "froof", "ffascia", "pframe", "plamp", "droof", "dfascia"): o.visible_shadow = False
    for i, (x, y, e, tgt) in enumerate([(-30, -66, 15000, (-6, 0, 0)), (30, -66, 15000, (6, 0, 0)), (-30, 12.5, 3500, (-10, -26, 0)), (30, 12.5, 3500, (10, -26, 0))]):
        st.light(L, f"flood{i}", "SPOT", (x, y, 24), e * 4, (1.0, 0.97, 0.92), 1.4, look=tgt, spot=(95, 0.6))
    o = kit.light(L, "dugfill", "AREA", (0, -5.0, 3.6), 420, (1.0, 0.96, 0.9), 6.0, look=(0, 2.4, 1.0)); o.visible_camera = False
    o = kit.light(L, "dugstrip", "AREA", (0, 2.3, 2.02), 90, (1.0, 0.86, 0.62), 4.6, size_y=0.25, rot=(0, 0, 0)); o.visible_camera = False
    o = kit.light(L, "pitchfill", "AREA", (0, -28, 40), 24000, (0.85, 0.92, 1.0), 50); o.visible_camera = False
    for mm in bpy.data.materials:
        if "glow" in mm.name:
            try: mm.cycles.emission_sampling = "NONE"
            except Exception: pass
    # ------------- the pie (moved by the staging: props pshow 1 = whole, 2 = bitten; px, py, pz, pyaw, ps)
    PC = bk.collection("pie"); root = bpy.data.objects.new("pieRoot", None); PC.objects.link(root)
    for nm, bit in (("pieWhole", False), ("pieBitten", True)):
        o = pie(PC, nm, bit); o.parent = root
    root.location = (0.7, 2.6, 0.47)
    # ------------- night sky
    w = bpy.data.worlds.new("night"); sc.world = w
    try: w.use_nodes = True
    except Exception: pass
    bg = w.node_tree.nodes.get("Background")
    if bg:   # dusk gradient: magenta-purple at the horizon, deep navy overhead (colour behind every pitch shot)
        nt = w.node_tree; tc = nt.nodes.new("ShaderNodeTexCoord"); sp = nt.nodes.new("ShaderNodeSeparateXYZ"); rp = nt.nodes.new("ShaderNodeValToRGB")
        nt.links.new(tc.outputs["Generated"], sp.inputs[0]); nt.links.new(sp.outputs[2], rp.inputs[0])
        e = rp.color_ramp.elements; e[0].position = 0.0; e[0].color = (0.30, 0.04, 0.34, 1); e[1].position = 1.0; e[1].color = (0.008, 0.02, 0.09, 1)
        m = rp.color_ramp.elements.new(0.22); m.color = (0.035, 0.04, 0.22, 1)
        nt.links.new(rp.outputs[0], bg.inputs[0]); bg.inputs[1].default_value = 1.0

if __name__ == "__main__":
    sc = bk.reset(); build(sc); bk.setup_render(sc)
    bpy.ops.wm.save_as_mainfile(filepath="/home/user/empa/sets/campo.blend")
    print("fans", len([o for o in bpy.data.objects if o.name.startswith("fan")]), "SAVED")
