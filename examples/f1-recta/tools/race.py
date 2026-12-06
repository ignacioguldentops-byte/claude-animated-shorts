# Race model for "la recta": speed and lateral-offset keyframes per car -> s(tau), d(tau). Prints key events.
import json, math, sys
R = 30.0; LA = 560.0; SU = LA + math.pi * R          # arclength: A [0, LA], U [LA, SU], B [SU, ...]
def pos(s, d):
    if s < LA: x, y, yaw = -R, -LA + s, 0.0
    elif s < SU: p = (s - LA) / R; x, y, yaw = -R * math.cos(p), R * math.sin(p), -p
    else: x, y, yaw = R, -(s - SU), -math.pi
    return x + d * math.cos(yaw), y + d * math.sin(yaw), yaw
def lin(K, t):
    if t <= K[0][0]: return K[0][1]
    for (a, va), (b, vb) in zip(K, K[1:]):
        if t <= b: u = (t - a) / (b - a); u = u * u * (3 - 2 * u); return va + (vb - va) * u
    return K[-1][1]
def run(s0, t0, V, D, T1=800):
    S = {}; s = s0
    for t in range(t0, T1 + 1): S[t] = (s, lin(D, t)); s += lin(V, t)
    s = s0
    for t in range(t0 - 1, -1, -1): s -= lin(V, t); S[t] = (s, lin(D, t))
    return S
# speeds in m/frame (1.85 = 55 m/s)
VD = [[0, 1.85], [352, 1.85], [376, 1.1], [425, 1.1], [445, 1.72], [470, 1.9], [500, 1.85], [520, 1.85], [532, 1.85], [566, 0.62], [612, 0.62], [622, 0.6], [648, 0.62], [716, 1.75], [760, 0.9]]
VL = [[0, 1.85], [280, 1.85], [312, 2.35], [345, 2.35], [362, 1.85], [376, 1.1], [425, 1.1], [432, 1.3], [445, 1.45], [470, 1.499], [490, 1.821], [532, 1.85], [560, 0.8], [600, 0.62], [612, 0.66], [622, 0.45], [650, 0.395], [662, 1.0], [716, 2.057], [760, 0.9]]
DD = [[0, 0], [470, 0], [800, 0]]
DL = [[0, 0], [290, 0], [330, 3.6], [368, 3.6], [392, 0], [440, 0], [458, 3.0], [800, 3.0]]
SD = run(70, 102, VD, DD); SL = run(48, 102, VL, DL)
def ev(name, t): print(f"{name:12s} tau {t:4d}  D s {SD[t][0]:7.1f} d {SD[t][1]:5.1f}   L s {SL[t][0]:7.1f} d {SL[t][1]:5.1f}   gap(D-L) {SD[t][0]-SL[t][0]:6.1f}")
for n, t in [("start", 102), ("drs L", 275), ("vuelas", 317), ("adelantas", 351), ("U in", 372), ("U out", 440), ("drs D", 426), ("adelantar", 480), ("frenan", 538), ("crawl", 590), ("freeze", 612), ("D cross", 648), ("L cross", 654), ("finish", 715)]: ev(n, t)
print("SU", SU, "U entry s", LA)
json.dump({"D": [SD[t] for t in range(0, 801)], "L": [SL[t] for t in range(0, 801)]}, open("/home/user/f1/tools/race.json", "w"))
