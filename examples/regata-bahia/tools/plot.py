# top-down plot of both tracks: python3 plot.py dump.json out.png
import json, sys, math
from PIL import Image, ImageDraw
D = json.load(open(sys.argv[1])); S = 6; W, H = 160 * S, 200 * S; ox, oy = 80, 140   # world x -80..80, y -60..140
im = Image.new("RGB", (W, H), (20, 60, 110)); d = ImageDraw.Draw(im)
P = lambda x, y: ((x + ox) * S, (oy - y) * S)
d.line([P(-32, 0), P(32, 0)], fill=(255, 140, 0), width=2); d.line([P(-14, 58), P(14, 58)], fill=(255, 230, 0), width=2)
for k, col in (("Y", (255, 220, 40)), ("B", (60, 200, 255))):
    for i, s in enumerate(D[k]):
        t = 100 + 2 * i; x, y = P(s["x"], s["y"]); d.point((x, y), fill=col)
        if t % 50 == 0 or t in (311, 432, 469, 490, 509, 554, 708, 748):
            r = math.radians(s["psi"]); hx, hy = -math.sin(r), math.cos(r)
            d.line([(x, y), (x + hx * 25, y - hy * 25)], fill=col, width=3); d.text((x + 6, y), f"{t}", fill=(255, 255, 255))
im.save(sys.argv[2])
for t in (300, 311, 360, 400, 425, 440, 462, 483, 502, 521, 534, 544, 554, 600, 708, 748, 760):
    i = (t - 100) // 2; a, b = D["Y"][i], D["B"][i]
    print(t, "Y", round(a["x"], 1), round(a["y"], 1), round(a["psi"]), " B", round(b["x"], 1), round(b["y"], 1), round(b["psi"]), " d", round(math.hypot(a["x"] - b["x"], a["y"] - b["y"]), 1), " dB-Y", round(b["x"] - a["x"], 1), round(b["y"] - a["y"], 1))
