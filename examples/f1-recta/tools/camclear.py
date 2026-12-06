# python3 tools/camclear.py : the camera never inside or grazing a car (box 2.4 x 6.0 x 1.3 m around each car), never under 0.4 m,
# and the camera's distance to each car's cockpit (so close passes can be checked).
import json, glob, math
bad = 0
for fp in sorted(glob.glob("/home/user/f1/frames/*.json")):
    J = json.load(open(fp)); f = J["f"]; c = J["cam"]["pos"]; P = J["props"]
    if c[2] < 0.4: print(f, "low camera", round(c[2], 2)); bad += 1
    for k in ("L", "D"):
        yaw = P[k + "yaw"]; dx, dy = c[0] - P[k + "x"], c[1] - P[k + "y"]
        lx = dx * math.cos(yaw) + dy * math.sin(yaw); ly = -dx * math.sin(yaw) + dy * math.cos(yaw)
        if abs(lx) < 1.2 and abs(ly) < 3.0 and c[2] < 1.3: print(f, "inside car", k, round(lx, 2), round(ly, 2), round(c[2], 2)); bad += 1
        elif math.hypot(lx, ly, c[2] - 0.9) < 2.2: print(f, "very close to", k, round(math.hypot(lx, ly), 2))
print("problems:", bad)
