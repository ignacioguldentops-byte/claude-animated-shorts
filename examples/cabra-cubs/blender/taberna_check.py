# checks the staging clearances of sets/taberna.blend: python taberna_check.py
import bpy, sys
from mathutils import Vector
bpy.ops.wm.open_mainfile(filepath="/home/user/cabra/sets/taberna.blend")
dg = bpy.context.evaluated_depsgraph_get()
def verts(ob):
    e = ob.evaluated_get(dg); me = e.to_mesh(); vs = [e.matrix_world @ v.co for v in me.vertices]; e.to_mesh_clear(); return vs
def bb(vs): return [min(v[i] for v in vs) for i in range(3)], [max(v[i] for v in vs) for i in range(3)]
def hit(mn, mx, b): return all(mx[i] > b[i][0] and mn[i] < b[i][1] for i in range(3))
zones = {"FREE FLOOR": ((-2.2, 2.2), (-3.9, 0.75), (0.02, 2.39)), "BARTENDER STRIP": ((-3.3, 3.0), (1.65, 2.3), (0.02, 2.44)), "GOAT SPOT": ((2.85, 3.55), (-1.45, -0.95), (0.03, 1.6))}
R = lambda v: [round(a, 3) for a in v]
low = []; out = []
for ob in bpy.data.objects:
    if ob.type != "MESH": continue
    vs = verts(ob)
    if not vs: continue
    mn, mx = bb(vs); nm = ob.name.split(".")[0]
    for zn, b in zones.items():
        if hit(mn, mx, b) and nm not in ("floor", "ceiling", "loosestraw"):
            if nm == "bunting" or nm == "beam":       # long objects: test their vertices, not their boxes
                if not any(all(b[i][0] < v[i] < b[i][1] for i in range(3)) for v in vs): continue
            print("IN", zn, ob.name, R(mn), R(mx))
    inx = [v for v in vs if -4.4 <= v.x <= 4.4 and -3.9 <= v.y <= 2.4 and v.z > 1.7]
    if inx and nm not in ("ceiling", "wb", "wl", "wf", "dado", "frieze", "rail") and not nm.startswith("wr"): low.append((min(v.z for v in inx), nm, round(min(v.y for v in inx), 2), round(max(v.y for v in inx), 2), round(min(v.x for v in inx), 2), round(max(v.x for v in inx), 2)))
    if mn[0] < -4.5 - 0.15 or mn[1] < -4 - 0.15 or mx[1] > 3.15 or mn[2] < -0.03 or mx[2] > 3.11:
        if nm not in ("outside", "pavement") and mx[0] < 4.7: out.append((ob.name, R(mn), R(mx)))
low.sort(); seen = set()
for z, n, y0, y1, x0, x1 in low:
    if n in seen: continue
    seen.add(n); print("LOW", round(z, 3), n, "y", y0, y1, "x", x0, x1)
for o in out: print("OUTSIDE THE ROOM", *o)
for ob in bpy.data.objects:
    if ob.name.split(".")[0] in ("ctop", "ctoprail", "counter", "footrail", "backtop", "cornice", "radio", "radiobase", "radiodial", "signpanel", "signframe", "register", "tapbar", "tapknob", "stseat", "stool", "strawbale", "bucket", "ropecoil", "hookplate", "keg", "kegsmall", "gumglobe", "jar", "pshade", "pbulb", "bargate", "wglass", "doorglass", "dframe", "wframe"):
        mn, mx = bb(verts(ob)); print("BB", ob.name, R(mn), R(mx))
print("objects", len(bpy.data.objects), "tris", sum(len(o.evaluated_get(dg).data.loop_triangles) if o.type == "MESH" else 0 for o in bpy.data.objects))
miss = [i.filepath for i in bpy.data.images if i.filepath and not __import__("os").path.exists(bpy.path.abspath(i.filepath))]
print("missing images", miss); print("image dirs", sorted({__import__("os").path.dirname(i.filepath) for i in bpy.data.images if i.filepath}))
