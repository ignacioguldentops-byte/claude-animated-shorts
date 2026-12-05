# python3 safe.py [step] [margin_x] [margin_top] : projects every card of every frame to the screen and reports, per shot,
# the cards whose visible drawing (alpha box; figures: head + torso) leaves the safe zone or the frame.
import json, sys, math, os, glob, collections
import numpy as np
from PIL import Image
STEP = int(sys.argv[1]) if len(sys.argv) > 1 else 4
MX = float(sys.argv[2]) if len(sys.argv) > 2 else 0.08
MT = float(sys.argv[3]) if len(sys.argv) > 3 else 0.07
MB = 0.12
ONLY = [int(v) for v in sys.argv[4].split(",")] if len(sys.argv) > 4 else None
D = "/home/user/regata"
VERB = len(sys.argv) > 5
_bb = {}
def bbox(file, kind):
    k = (file, kind)
    if k in _bb: return _bb[k]
    a = np.asarray(Image.open(f"{D}/cards/k/{file}.png").convert("RGBA"))[..., 3] > 100
    H, W = a.shape
    if kind == "fig": a = a.copy(); a[int(H * 0.57):] = False   # head + torso + arms only
    ys, xs = np.where(a)
    r = None if len(xs) == 0 else (xs.min() / W, (xs.max() + 1) / W, ys.min() / H, (ys.max() + 1) / H)
    _bb[k] = r; return r
def norm(v): return v / (np.linalg.norm(v) or 1)
rep = collections.OrderedDict()
for fp in sorted(glob.glob(f"{D}/frames/*.json"))[::STEP]:
    J = json.load(open(fp)); c = J["cam"]; sid = J["id"]
    if ONLY and sid not in ONLY: continue
    pos = np.array(c["pos"], float); fw = norm(np.array(c["look"], float) - pos); rt = norm(np.cross(fw, [0, 0, 1])); up = np.cross(rt, fw)
    tv = math.tan(math.radians(c["fov"]) / 2); th = tv * 9 / 16
    for cd in J["cards"]:
        if cd.get("mode", "bill") == "flat": continue
        kind = cd["kind"]; n = cd.get("n", "?")
        if kind == "fig":
            for tag, who in (("#e8b48c", "BRUNO"), ("tuft", "Y2"), ("curly", "Y3"), ("#8a3414", "LOLA"), ("stache:#1a120c", "B2"), ("k:side", "B3"), ("glasses", "UMP1"), ("bun,c:#1a120c", "UMP2"), ("bald", "COM")):
                if tag in n: n = who; break
        small = kind == "fx" and min(cd["w"], cd["h"]) < 0.24
        if small: continue
        b = bbox(cd["file"], kind)
        if not b: continue
        p = np.array([cd["x"], cd["y"], cd["z"]], float)
        if cd.get("mode") == "wall": yaw = cd.get("yaw", 0.0)
        else: dv = pos - p; yaw = math.atan2(dv[0], -dv[1])
        roll = cd.get("roll") or 0.0; sx = -1 if cd.get("mirror") else 1
        xs_, ys_ = [], []
        for u in (b[0], b[1]):
            for v in (b[2], b[3]):
                lx = (u - 0.5) * cd["w"] * sx; lz = ((0.975 - v) if kind == "fig" else (0.5 - v)) * cd["h"]
                x1 = lx * math.cos(-roll) + lz * math.sin(-roll); z1 = -lx * math.sin(-roll) + lz * math.cos(-roll)
                q = p + np.array([x1 * math.cos(yaw), x1 * math.sin(yaw), z1]); d = q - pos; zc = d @ fw
                if zc < 0.05: zc = 0.05
                xs_.append((d @ rt) / (zc * th)); ys_.append((d @ up) / (zc * tv))
        x0, x1, y0, y1 = min(xs_), max(xs_), min(ys_), max(ys_)
        if x1 < -1.05 or x0 > 1.05 or y1 < -1.05 or y0 > 1.05: continue   # completely off screen: fine
        # as fractions of the frame: left/right margins and top margin
        L, R, T, B = (x0 + 1) / 2, (1 - x1) / 2, (1 - y1) / 2, (y0 + 1) / 2
        bad = []
        if L < MX: bad.append(("L", L))
        if R < MX: bad.append(("R", R))
        if T < MT: bad.append(("T", T))
        if kind == "fx" and B < MB: bad.append(("B", B))
        for side, v in bad:
            if VERB: print(J["f"], side, round(v * 100, 1), n[:30])
            key = (sid, n[:46], side); e = rep.setdefault(key, [v, J["f"], J["f"], 0]); e[0] = min(e[0], v); e[2] = J["f"]; e[3] += 1
last = None
for (sid, n, side), (v, f0, f1, cnt) in rep.items():
    if sid != last: print(f"--- shot {sid}"); last = sid
    print(f"   {side} {v * 100:6.1f}%  f{f0}-{f1} ({cnt})  {n}")
print("issues:", len(rep))
