# python3 lay.py <out.jpg> <frames comma list> : quick 2D layout preview (no Blender): the cards of each frame pasted at
# their projected place, the basket as a wire box, and the safe zone (8 % sides, 7 % top, 12 % bottom) as a red frame.
import json, sys, math
import numpy as np
from PIL import Image, ImageDraw
D = "/home/user/cesto"; out = sys.argv[1]; frames = [int(v) for v in sys.argv[2].split(",")]
TW, TH = 324, 576
def norm(v): return v / (np.linalg.norm(v) or 1)
tiles = []
for f in frames:
    J = json.load(open(f"{D}/frames/{f:04d}.json")); c = J["cam"]
    pos = np.array(c["pos"], float); fw = norm(np.array(c["look"], float) - pos); rt = norm(np.cross(fw, [0, 0, 1])); up = np.cross(rt, fw)
    tv = math.tan(math.radians(c["fov"]) / 2); th = tv * 9 / 16
    def proj(q):
        d = np.array(q, float) - pos; zc = max(0.05, d @ fw); return ((d @ rt) / (zc * th) * 0.5 + 0.5) * TW, (0.5 - (d @ up) / (zc * tv) * 0.5) * TH, zc
    im = Image.new("RGB", (TW, TH), {"lav": (150, 190, 185), "vest": (205, 190, 150), "pas": (170, 180, 205), "dentro": (70, 55, 40)}[J["set"]])
    dr = ImageDraw.Draw(im)
    items = []
    for cd in J["cards"]:
        if cd.get("mode", "bill") == "flat": continue
        cz = cd["z"] + (0.475 * cd["h"] if cd["kind"] == "fig" else 0)
        x, y, zc = proj((cd["x"], cd["y"], cz)); items.append((zc, x, y, cd))
    P = J.get("props", {})
    if P.get("bshow"):
        bx, by, yaw = P["bx"], P["by"], P["byaw"]; cs, sn = math.cos(yaw), math.sin(yaw)
        pts = [proj((bx + lx * cs - ly * sn, by + lx * sn + ly * cs, z)) for z in (0.17, 0.88) for (lx, ly) in ((-0.52, -0.33), (0.52, -0.33), (0.52, 0.33), (-0.52, 0.33))]
        items.append((float(np.mean([p[2] for p in pts])), 0, 0, pts))
    for zc, x, y, cd in sorted(items, key=lambda t: -t[0]):
        if isinstance(cd, list):
            poly = [(p[0], p[1]) for p in cd]
            for a, b in [(0, 1), (1, 2), (2, 3), (3, 0), (4, 5), (5, 6), (6, 7), (7, 4), (0, 4), (1, 5), (2, 6), (3, 7)]: dr.line([poly[a], poly[b]], fill=(120, 70, 20), width=3)
            continue
        hpx = cd["h"] / (zc * 2 * tv) * TH; wpx = hpx * cd["w"] / cd["h"]
        if hpx < 2 or wpx < 2 or hpx > 4000: continue
        ci = Image.open(f"{D}/cards/k/{cd['file']}.png").convert("RGBA").resize((max(1, int(wpx)), max(1, int(hpx))))
        if cd.get("mirror"): ci = ci.transpose(Image.FLIP_LEFT_RIGHT)
        if cd.get("roll"): ci = ci.rotate(-math.degrees(cd["roll"]), expand=False)
        im.paste(ci, (int(x - wpx / 2), int(y - hpx / 2)), ci)
    dr = ImageDraw.Draw(im); dr.rectangle([TW * 0.08, TH * 0.07, TW * 0.92, TH * 0.88], outline=(230, 30, 30), width=1)
    dr.text((4, 2), f"{J['id']}:{f}", fill=(255, 255, 0)); tiles.append(im)
n = len(tiles); cols = min(n, 10); rows = (n + cols - 1) // cols
sheet = Image.new("RGB", (cols * TW, rows * TH))
for i, t in enumerate(tiles): sheet.paste(t, ((i % cols) * TW, (i // cols) * TH))
sheet.save(out, quality=88); print(out, sheet.size)
