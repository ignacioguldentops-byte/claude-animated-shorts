# checks the staging clearances of sets/bar.blend: python bar_check.py
import bpy, sys
from mathutils import Vector
bpy.ops.wm.open_mainfile(filepath="/home/user/empa/sets/bar.blend")
dg = bpy.context.evaluated_depsgraph_get()
def verts(ob):
    e = ob.evaluated_get(dg); me = e.to_mesh(); vs = [e.matrix_world @ v.co for v in me.vertices]; e.to_mesh_clear(); return vs
def inbox(vs, b):
    mn = [min(v[i] for v in vs) for i in range(3)]; mx = [max(v[i] for v in vs) for i in range(3)]
    return all(mx[i] > b[i][0] and mn[i] < b[i][1] for i in range(3)), mn, mx
zones = {"FREE FLOOR": ((-1.8, 1.8), (-3.8, 0.75), (0.02, 2.35)), "BARTENDER STRIP": ((-3.0, 3.0), (1.65, 2.3), (0.02, 2.35))}
low = []
for ob in bpy.data.objects:
    if ob.type != "MESH": continue
    vs = verts(ob)
    if not vs: continue
    for zn, b in zones.items():
        hit, mn, mx = inbox(vs, b)
        if hit and ob.name.split(".")[0] not in ("floor", "ceiling") and not ob.name.startswith(("bunting", "beam")): print("IN", zn, ob.name, [round(v, 3) for v in mn], [round(v, 3) for v in mx])
    inx = [v for v in vs if -2.2 <= v.x <= 2.2 and -4 <= v.y <= 2.4 and v.z > 1.75]
    if inx and ob.name.split(".")[0] not in ("ceiling", "wb", "wfh", "wf0", "wf2", "wf4", "wf6"): low.append((min(v.z for v in inx), ob.name, round(min(v.y for v in inx), 2), round(max(v.y for v in inx), 2)))
low.sort()
seen = set()
for z, n, y0, y1 in low:
    k = n.split(".")[0]
    if k in seen: continue
    seen.add(k); print("LOW", round(z, 3), n, "y", y0, y1)
for ob in bpy.data.objects:
    if ob.name.startswith(("tv", "warmerbase", "warmertop", "ctop", "pumpknob", "pumpclip", "fontbar", "fruitbody", "counter", "backtop", "cornice", "footrail", "pbulb", "pring")):
        vs = verts(ob); _, mn, mx = inbox(vs, zones["FREE FLOOR"]); print("BB", ob.name, [round(v, 3) for v in mn], [round(v, 3) for v in mx])
print("objects", len(bpy.data.objects), "tris", sum(len(o.evaluated_get(dg).data.loop_triangles) if o.type == "MESH" else 0 for o in bpy.data.objects))
