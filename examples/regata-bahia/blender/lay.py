# python3 lay.py <out.jpg> <frames comma list> : quick 2D layout preview (no Blender): the cards of each frame pasted at
# their projected place, the basket as a wire box, and the safe zone (8 % sides, 7 % top, 12 % bottom) as a red frame.
import json, sys, math
import numpy as np
from PIL import Image, ImageDraw
D = "/home/user/regata"; out = sys.argv[1]; frames = [int(v) for v in sys.argv[2].split(",")]
TW, TH = 324, 576
def norm(v): return v / (np.linalg.norm(v) or 1)
tiles = []
for f in frames:
    J = json.load(open(f"{D}/frames/{f:04d}.json")); c = J["cam"]
    pos = np.array(c["pos"], float); fw = norm(np.array(c["look"], float) - pos); rt = norm(np.cross(fw, [0, 0, 1])); up = np.cross(rt, fw)
    tv = math.tan(math.radians(c["fov"]) / 2); th = tv * 9 / 16
    def proj(q):
        d = np.array(q, float) - pos; zc = max(0.05, d @ fw); return ((d @ rt) / (zc * th) * 0.5 + 0.5) * TW, (0.5 - (d @ up) / (zc * tv) * 0.5) * TH, zc
    im = Image.new("RGB", (TW, TH), {"bahia": (150, 200, 240)}.get(J["set"], (200, 80, 50)))
    dr = ImageDraw.Draw(im)
    items = []
    for cd in J["cards"]:
        if cd.get("mode", "bill") == "flat": continue
        cx_, cy_, cz = cd["x"], cd["y"], cd["z"]
        if cd["kind"] == "fig":   # render.py pivots a figure about its sole: the card centre is 0.475 h up the rolled card
            r = cd.get("roll") or 0.0; yaw = math.atan2(pos[0] - cx_, -(pos[1] - cy_)); k = 0.475 * cd["h"]
            cx_, cy_, cz = cx_ - k * math.sin(r) * math.cos(yaw), cy_ - k * math.sin(r) * math.sin(yaw), cz + k * math.cos(r)
        x, y, zc = proj((cx_, cy_, cz)); items.append((zc, x, y, cd))
    P = J.get("props", {})
    def bw(k, l):   # boat local -> world (as story.ts toWorld)
        h, ps = P[k + "heel"], P[k + "yaw"]; x1 = l[0] * math.cos(h) + l[2] * math.sin(h); z1 = -l[0] * math.sin(h) + l[2] * math.cos(h)
        return (P[k + "x"] + x1 * math.cos(ps) - l[1] * math.sin(ps), P[k + "y"] + x1 * math.sin(ps) + l[1] * math.cos(ps), z1 + P.get(k + "z", 0))
    for k, hc, sc in (("Y", (250, 210, 30), (255, 240, 200)), ("B", (40, 80, 220), (220, 235, 255))):
        if k + "x" not in P: continue
        hull = [(0, 4.0), (0.9, 2.5), (1.25, 0.5), (1.22, -2.5), (1.1, -4.0), (-1.1, -4.0), (-1.22, -2.5), (-1.25, 0.5), (-0.9, 2.5)]
        b = P[k + "boom"]; clew = (3.6 * math.sin(b), 0.9 - 3.6 * math.cos(b), 2.75); j = P[k + "jib"]; jc = (2.7 * math.sin(j), 3.85 - 2.7 * math.cos(j), 1.4)
        for poly, col in (([(x, y, 0.0) for x, y in hull], hc), ([(x, y, 0.75) for x, y in hull], (235, 235, 225)),
                          ([(0, 0.9, 2.7), (0, 0.9, 11.4), clew], sc), ([(0, 3.85, 0.85), (0, 1.0, 9.6), jc], sc)):
            pts = [proj(bw(k, q)) for q in poly]; items.append((float(np.mean([p_[2] for p_ in pts])), 0, 0, ("poly", pts, col)))
    if "Rx" in P:
        cs, sn = math.cos(P["Ryaw"]), math.sin(P["Ryaw"])
        pts = [proj((P["Rx"] + lx * cs - ly * sn, P["Ry"] + lx * sn + ly * cs, 0.5)) for lx, ly in ((-1.1, -2.7), (1.1, -2.7), (1.1, 2.0), (0, 2.8), (-1.1, 2.0))]
        items.append((float(np.mean([p_[2] for p_ in pts])), 0, 0, ("poly", pts, (255, 120, 20))))
    hz = proj((pos[0] + fw[0] * 2000, pos[1] + fw[1] * 2000, 0))[1]; dr.rectangle([0, hz, TW, TH], fill=(30, 110, 170))
    if P.get("bshow"):
        bx, by, yaw = P["bx"], P["by"], P["byaw"]; cs, sn = math.cos(yaw), math.sin(yaw)
        pts = [proj((bx + lx * cs - ly * sn, by + lx * sn + ly * cs, z)) for z in (0.17, 0.88) for (lx, ly) in ((-0.52, -0.33), (0.52, -0.33), (0.52, 0.33), (-0.52, 0.33))]
        items.append((float(np.mean([p[2] for p in pts])), 0, 0, pts))
    for zc, x, y, cd in sorted(items, key=lambda t: -t[0]):
        if isinstance(cd, tuple):
            if min(p_[2] for p_ in cd[1]) > 0.06: dr.polygon([(p_[0], p_[1]) for p_ in cd[1]], fill=cd[2], outline=(20, 20, 20))
            continue
        if isinstance(cd, list):
            poly = [(p[0], p[1]) for p in cd]
            for a, b in [(0, 1), (1, 2), (2, 3), (3, 0), (4, 5), (5, 6), (6, 7), (7, 4), (0, 4), (1, 5), (2, 6), (3, 7)]: dr.line([poly[a], poly[b]], fill=(120, 70, 20), width=3)
            continue
        hpx = cd["h"] / (zc * 2 * tv) * TH; wpx = hpx * cd["w"] / cd["h"]
        if hpx < 2 or wpx < 2 or hpx > 4000: continue
        ci = Image.open(f"{D}/cards/k/{cd['file']}.png").convert("RGBA").resize((max(1, int(wpx)), max(1, int(hpx))))
        if cd.get("mirror"): ci = ci.transpose(Image.FLIP_LEFT_RIGHT)
        if cd.get("roll"): ci = ci.rotate(math.degrees(cd["roll"]), expand=True)
        im.paste(ci, (int(x - ci.width / 2), int(y - ci.height / 2)), ci)
    dr = ImageDraw.Draw(im); dr.rectangle([TW * 0.08, TH * 0.07, TW * 0.92, TH * 0.88], outline=(230, 30, 30), width=1)
    dr.text((4, 2), f"{J['id']}:{f}", fill=(255, 255, 0)); tiles.append(im)
n = len(tiles); cols = min(n, 10); rows = (n + cols - 1) // cols
sheet = Image.new("RGB", (cols * TW, rows * TH))
for i, t in enumerate(tiles): sheet.paste(t, ((i % cols) * TW, (i // cols) * TH))
sheet.save(out, quality=88); print(out, sheet.size)
