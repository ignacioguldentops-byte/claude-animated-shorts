# Find Lola's leg speeds so that she sits in Bruno's wind shadow at tau 400-425 and nearly hits him at tau 554.
import json, math, itertools
D = json.load(open("/home/user/regata/tools/dump.json")); Yt = {100 + 2 * i: s for i, s in enumerate(D["Y"])}
def sm(u): t = max(0, min(1, u)); return t * t * (3 - 2 * t)
def head(p0, turns, t):
    p = p0
    for a, b, to in turns:
        if t >= b: p = to
        elif t > a: return p + (to - p) * sm((t - a) / (b - a))
        else: break
    return p
def spd(k, t):
    if t <= k[0][0]: return k[0][1]
    for i in range(1, len(k)):
        if t <= k[i][0]: (a, va), (b, vb) = k[i - 1], k[i]; return va + (vb - va) * (t - a) / (b - a)
    return k[-1][1]
TURNS = [[214, 300, 405], [425, 438, 315], [480, 493, 405], [544, 553, 380], [566, 584, 405]]
def sim(x0, y0, sp, t0=425, t1=556):
    x, y = x0, y0; out = {}
    for t in range(t0, t1 + 1):
        out[t] = (x, y); p = math.radians(head(140, TURNS, t)); v = spd(sp, t); x += -math.sin(p) * v / 30; y += math.cos(p) * v / 30
    return out
Y425 = Yt[424]; h = (-math.sqrt(.5), math.sqrt(.5)); r = (-math.sqrt(.5), -math.sqrt(.5))   # starboard: heading NW, leeward = left
best = None
for back, right in [(b, r) for b in range(5, 12) for r in range(1, 8)]:
    x0 = Y425["x"] - back * h[0] + right * r[0]; y0 = Y425["y"] - back * h[1] + right * r[1]
    for va, vb, vc in itertools.product([x / 10 for x in range(40, 75, 2)], repeat=3):
        sp = [[425, 4.4], [432, 3.8], [445, va], [478, va], [486, 4.4], [496, vb], [536, vb], [542, vc], [548, 3.4], [585, 5.6]]
        o = sim(x0, y0, sp); bx, by = o[554]; yx, yy = Yt[554]["x"], Yt[554]["y"]
        dx, dy = bx - yx, by - yy; err = (dx - 3.0) ** 2 + (dy + 4.0) ** 2
        if best is None or err < best[0]: best = (err, back, right, va, vb, vc, round(x0, 2), round(y0, 2), round(dx, 2), round(dy, 2))
print(best)
