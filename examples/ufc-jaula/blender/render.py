# python render.py <set> <out_dir> <frames: "a-b" or comma list> [pct] [samples]
# Opens sets/<set>.blend and renders every listed frame whose JSON belongs to this set: camera, variant, cards, props.
import bpy, sys, os, json, math, time
sys.path.insert(0, "/home/user/ufc")
import bk
from mathutils import Vector, Matrix, Quaternion

SET, OUT, FR = sys.argv[-5], sys.argv[-4], sys.argv[-3]
PCT, SPP = int(sys.argv[-2]), int(sys.argv[-1])
bpy.ops.wm.open_mainfile(filepath=f"/home/user/ufc/sets/{SET}.blend")
sys.path.insert(0, "/home/user/ufc")
import arena
sc = bpy.context.scene
bk.setup_render(sc, samples=SPP); sc.render.resolution_percentage = PCT
EXPO = {"arena": 0.35, "office": 0.0, "warehouse": 0.0}
sc.view_settings.exposure = EXPO.get(SET, 0.0)
os.makedirs(OUT, exist_ok=True)
frames = []
for part in FR.split(","):
    if "-" in part: a, b = part.split("-"); frames += list(range(int(a), int(b) + 1))
    else: frames.append(int(part))

# camera
cd = bpy.data.cameras.new("rcam"); cd.sensor_fit = "VERTICAL"; cd.sensor_height = 24.0; cd.clip_start = 0.05; cd.clip_end = 400
cam = bpy.data.objects.new("rcam", cd); sc.collection.objects.link(cam); sc.camera = cam
cd.dof.use_dof = True; cd.dof.aperture_fstop = 3.2

# card pools
CK = bk.collection("cards")
FIG_ME = bk.card_mesh("figmesh")
import bmesh
def unit_mesh():
    bm = bmesh.new(); vs = [bm.verts.new(v) for v in [(-0.5, 0, -0.5), (0.5, 0, -0.5), (0.5, 0, 0.5), (-0.5, 0, 0.5)]]
    f = bm.faces.new(vs); uv = bm.loops.layers.uv.new()
    for l, c in zip(f.loops, [(0, 0), (1, 0), (1, 1), (0, 1)]): l[uv].uv = c
    me = bpy.data.meshes.new("fxmesh"); bm.to_mesh(me); bm.free(); return me
FX_ME = unit_mesh()
FIG_ME.materials.append(None) if False else None
pool = {"fig": [], "fx": []}
def get(kind, i):
    lst = pool[kind]
    while len(lst) <= i:
        me = (FIG_ME if kind == "fig" else FX_ME).copy()
        ob = bpy.data.objects.new(f"{kind}{len(lst)}", me); CK.objects.link(ob); lst.append(ob)
    return lst[i]
FIGSU = 600 * bk.SU
mats = {}
def cmat(file, emit, lit):
    k = (file, round(emit, 2), round(lit, 2))
    if k not in mats: mats[k] = bk.card_mat(f"/home/user/ufc/cards/k/{file}.png", emit_k=emit, lit_k=lit, key=f"{file}|{k[1]}|{k[2]}")
    return mats[k]
# light pool
LK = bk.collection("fxlights"); lpool = []
def getl(i):
    while len(lpool) <= i:
        ld = bpy.data.lights.new(f"fxl{len(lpool)}", "POINT"); ld.shadow_soft_size = 0.1
        ob = bpy.data.objects.new(f"fxl{len(lpool)}", ld); LK.objects.link(ob); lpool.append(ob)
    return lpool[i]
def hexrgb(h): return tuple(bk.hexc(h)[:3])

# crowd image swap
crowd_tx = []
for m in bpy.data.materials:
    if m.name.startswith("card:f") and m.node_tree:
        for n in m.node_tree.nodes:
            if n.type == "TEX_IMAGE" and n.image and "/crowd/" in n.image.filepath:
                p0 = n.image.filepath; p1 = p0.replace("_0.png", "_1.png")
                crowd_tx.append((n, bpy.data.images.load(p0, check_existing=True), bpy.data.images.load(p1, check_existing=True)))
fans = [o for o in bpy.data.objects if o.name.startswith("fan")]
FIGK = {"arena": (0.55, 0.55), "office": (0.3, 0.8), "warehouse": (0.35, 0.75)}[SET]

last_var = None; last_crowd = -1
ORDER = {6: 0, 7: 1, 5: 2, 0: 3, 4: 4, 1: 5, 3: 6, 2: 7}
for f in frames:
    fp = f"/home/user/ufc/frames/{f:04d}.json"; J = json.load(open(fp))
    if J["set"] != SET: continue
    out = f"{OUT}/{f:04d}.png"
    if os.path.exists(out): continue
    t0 = time.time()
    if SET == "arena" and J["v"] != last_var: arena.set_variant(J["v"]); last_var = J["v"]
    # camera
    c = J["cam"]; pos = Vector(c["pos"]); look = Vector(c["look"]); d = look - pos
    cam.location = pos; q = d.to_track_quat("-Z", "Y"); cam.rotation_mode = "QUATERNION"
    cam.rotation_quaternion = q @ Quaternion((0, 0, 1), c["roll"])
    cd.lens = 12.0 / math.tan(math.radians(c["fov"]) / 2); cd.dof.focus_distance = d.length
    # crowd
    cr = J.get("crowd", 0)
    if crowd_tx and cr != last_crowd:
        for n, i0, i1 in crowd_tx: n.image = i1 if cr else i0
        last_crowd = cr
    hide = J.get("hide")
    if fans:
        for o in fans: o.hide_render = bool(hide) and (o.location.x - hide[0]) ** 2 + (o.location.y - hide[1]) ** 2 < hide[2] ** 2
    # props
    P = J.get("props", {})
    dcg = bpy.data.objects.get("deathcage")
    if dcg: dcg.location.z = P.get("deathcage", 40.0)
    wm = bpy.data.materials.get("water")
    if wm and "water" in P: wm.node_tree.nodes["ripple"].inputs["W"].default_value = P["water"] * 0.03
    for k in range(8):
        for nm, key in (("wpost", "posts"), ("wpanel", "panels")):
            for suf in ("", "_f"):
                ob = bpy.data.objects.get(f"{nm}{k}{suf}")
                if ob is not None: ob.hide_render = ORDER[k] >= P.get(key, 8)
    # cards
    used = {"fig": 0, "fx": 0}
    for o in pool["fig"] + pool["fx"]: o.hide_render = True
    for cdat in J["cards"]:
        kind = cdat["kind"]; ob = get(kind, used[kind]); used[kind] += 1; ob.hide_render = False
        emit = cdat.get("emit"); lit = cdat.get("lit")
        if kind == "fig" and emit is None: emit, lit = FIGK
        elif emit is None: emit, lit = 1.0, 0.0
        if lit is None: lit = 0.0 if emit >= 1 else 0.5
        m = cmat(cdat["file"], emit, lit)
        if ob.data.materials: ob.data.materials[0] = m
        else: ob.data.materials.append(m)
        ob.visible_shadow = bool(cdat.get("shadow", False))
        p = Vector((cdat["x"], cdat["y"], cdat["z"]))
        mode = cdat.get("mode", "bill"); roll = cdat.get("roll") or 0.0
        if mode == "flat": R = Matrix.Rotation(-math.pi / 2, 4, "X") @ Matrix.Rotation(roll, 4, "Y")
        else:
            if mode == "wall": yaw = cdat.get("yaw", 0.0)
            else: dv = pos - p; yaw = math.atan2(dv.x, -dv.y)
            R = Matrix.Rotation(yaw, 4, "Z") @ Matrix.Rotation(-roll, 4, "Y")
        sx = (-1 if cdat.get("mirror") else 1)
        if kind == "fig": S = Matrix.Diagonal((sx * cdat["w"] / FIGSU, 1, cdat["h"] / (1000 * bk.SU), 1))
        else: S = Matrix.Diagonal((sx * cdat["w"], 1, cdat["h"], 1))
        ob.matrix_world = Matrix.Translation(p) @ R @ S
    # gag lights
    for o in lpool: o.hide_render = True
    for i, L in enumerate(J.get("lights", [])):
        o = getl(i); o.hide_render = False; o.location = L["p"]; o.data.color = hexrgb(L["c"]); o.data.energy = L["e"]
    sc.render.filepath = out
    bpy.ops.render.render(write_still=True)
    print(f"FRAME {f} {time.time() - t0:.1f}s", flush=True)
print("DONE", SET, FR)
