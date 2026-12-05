# python3 tools/sep.py : solves a smooth offset for Lola's track so the hulls never touch (except the scripted near-miss),
# writes src/r/boff.ts (tau, dx, dy every 2 frames). Run tools/plot.sh first with BOFF zeroed (the dump is the raw track).
import json, math, sys
sys.path.insert(0, "/home/user/regata/tools")
from overlap import corners, inside, segd
D = json.load(open("/home/user/regata/tools/dump.json")); n = len(D["Y"]); T0 = 100
def clear(a, b, ox, oy):
    b = dict(b); b["x"] += ox; b["y"] += oy; A, B = corners(a), corners(b)
    hit = any(inside(p, B) for p in A) or any(inside(p, A) for p in B)
    d = min(min(segd(p, B[j], B[(j + 1) % 5]) for j in range(5)) for p in A); d = min(d, min(min(segd(p, A[j], A[(j + 1) % 5]) for j in range(5)) for p in B))
    return -d if hit else d
def target(t): return 0.25 if 548 <= t <= 556 else 0.9
ox = [0.0] * n; oy = [0.0] * n
def smooth(v, s=5):
    w = [math.exp(-0.5 * (k / s) ** 2) for k in range(-3 * s, 3 * s + 1)]; out = []
    for i in range(n):
        acc = sw = 0
        for k, wk in zip(range(-3 * s, 3 * s + 1), w):
            j = min(n - 1, max(0, i + k)); acc += v[j] * wk; sw += wk
        out.append(acc / sw)
    return out
for it in range(300):
    worst = 9
    for i in range(n):
        t = T0 + 2 * i
        if t > 900: continue
        a, b = D["Y"][i], D["B"][i]; c = clear(a, b, ox[i], oy[i]); worst = min(worst, c - target(t))
        if c < target(t):
            dx, dy = b["x"] + ox[i] - a["x"], b["y"] + oy[i] - a["y"]; L = math.hypot(dx, dy) or 1
            g = min(0.6, (target(t) - c) * 0.8 + 0.05); ox[i] += g * dx / L; oy[i] += g * dy / L
    ox, oy = smooth(ox), smooth(oy)
    if worst >= -0.02: break
# final report
mx = max(math.hypot(x, y) for x, y in zip(ox, oy)); sp = max(math.hypot(ox[i + 1] - ox[i], oy[i + 1] - oy[i]) / 2 for i in range(n - 1))
bad = [(T0 + 2 * i, round(clear(D["Y"][i], D["B"][i], ox[i], oy[i]), 2)) for i in range(n) if T0 + 2 * i <= 900 and clear(D["Y"][i], D["B"][i], ox[i], oy[i]) < target(T0 + 2 * i) - 0.05]
print("iters", it, "max offset", round(mx, 2), "max slide m/frame", round(sp, 3), "short", bad[:20])
with open("/home/user/regata/src/r/boff.ts", "w") as f:
    f.write("// Lola's track offset (tools/sep.py): keeps the hulls apart; [tau0, step, dx[], dy[]]\n")
    f.write(f"export const BOFF = {{ t0: {T0}, step: 2, dx: {json.dumps([round(v, 3) for v in ox])}, dy: {json.dumps([round(v, 3) for v in oy])} }};\n")
