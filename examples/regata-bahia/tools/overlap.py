# python3 tools/overlap.py : hull clearance between the two boats along race time (from tools/dump.json)
import json, math
D = json.load(open("/home/user/regata/tools/dump.json"))
def corners(s):
    p = math.radians(s["psi"]); hx, hy = -math.sin(p), math.cos(p); rx, ry = hy, -hx
    return [(s["x"] + lx * rx + ly * hx, s["y"] + lx * ry + ly * hy) for lx, ly in [(-1.3, -4), (1.3, -4), (1.3, 1.5), (0, 4), (-1.3, 1.5)]]
def inside(p, poly):
    c = False
    for i in range(len(poly)):
        a, b = poly[i], poly[(i + 1) % len(poly)]
        if (a[1] > p[1]) != (b[1] > p[1]) and p[0] < (b[0] - a[0]) * (p[1] - a[1]) / (b[1] - a[1]) + a[0]: c = not c
    return c
def segd(p, a, b):
    ax, ay = b[0] - a[0], b[1] - a[1]; t = max(0, min(1, ((p[0] - a[0]) * ax + (p[1] - a[1]) * ay) / (ax * ax + ay * ay))); return math.hypot(p[0] - a[0] - t * ax, p[1] - a[1] - t * ay)
out = []
for i, (a, b) in enumerate(zip(D["Y"], D["B"])):
    t = 100 + 2 * i; A, B = corners(a), corners(b)
    hit = any(inside(p, B) for p in A) or any(inside(p, A) for p in B)
    d = min(min(segd(p, B[j], B[(j + 1) % 5]) for j in range(5)) for p in A); d = min(d, min(min(segd(p, A[j], A[(j + 1) % 5]) for j in range(5)) for p in B))
    if hit: d = -d
    if d < 1.5 and t < 900: out.append((t, round(d, 2)))
print(out)
