# python3 tools/camclear.py [FBx] : frames where the camera is inside / too close to a hull, the committee boat or the finish boat
import json, math, sys
D = "/home/user/regata"; N = 966
def local(p, x, y, yaw): dx, dy = p[0] - x, p[1] - y; c, s = math.cos(-yaw), math.sin(-yaw); return dx * c - dy * s, dx * s + dy * c
bad = []
for f in range(N):
    J = json.load(open(f"{D}/frames/{f:04d}.json")); P = J["props"]; c = J["cam"]["pos"]
    fbx = float(sys.argv[1]) if len(sys.argv) > 1 else P.get("FBx", 14)
    boxes = [("finish", fbx, P.get("FBy", 58), 0, 2.2, 4.6, 5.0), ("committee", 32, 1.4, 0, 2.8, 8.8, 9), ("pin", -32, 0, 0, 1.4, 1.4, 2.0), ("markFin", P.get("FMx", -14), P.get("FMy", 58), 0, 1.4, 1.4, 2.0)]
    for k in "YB":
        if k + "x" in P: boxes.append((k, P[k + "x"], P[k + "y"], P[k + "yaw"], 1.9, 4.6, 13))
    if "Rx" in P: boxes.append(("rib", P["Rx"], P["Ry"], P["Ryaw"], 1.6, 3.6, 3.0))
    if c[2] < 0.4: bad.append((f, "low"))
    for n, x, y, yaw, hx, hy, hz in boxes:
        lx, ly = local(c, x, y, yaw)
        if abs(lx) < hx and abs(ly) < hy and c[2] < hz: bad.append((f, n))
runs = {}
for f, n in bad: runs.setdefault(n, []).append(f)
for n, fs in runs.items(): print(n, fs[0], fs[-1], len(fs), fs[:20])
print("bad", len(bad))
