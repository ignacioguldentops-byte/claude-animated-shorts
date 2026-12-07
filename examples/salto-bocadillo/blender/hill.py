# The ski-jump hill profile (pure Python; shared by the set salto.py and, through sets/hill.json, by the staging src/s).
# World: Z up, metres. Jumpers go down the in-run and fly towards +X; the hill is centred on y = 0.
#   In-run: from the start bar G = (0, 0, ZG) down at 35 deg, a transition to 11 deg, the table; take-off edge T at arclength S_T.
#   Landing hill: from the knoll (3 m under the edge) a slope that steepens to 36 deg, the transition and the flat out-run.
import math, json
import numpy as np
ZG = 154.0
A_IN, A_TAB = math.radians(35.0), math.radians(11.0)
S1, S2, S_T = 78.0, 104.0, 111.0                  # straight / end of the transition / take-off edge (arclength from the start bar)
TABLE_H = 3.0                                     # the edge stands this high over the knoll
def inrun_angle(s):
    if s <= S1: return A_IN
    if s <= S2: t = (s - S1) / (S2 - S1); return A_IN + (A_TAB - A_IN) * (t * t * (3 - 2 * t))
    return A_TAB
_S = np.linspace(-14.0, S_T, 2000)
_X = np.zeros_like(_S); _Z = np.zeros_like(_S)
for i in range(1, len(_S)):
    ds = _S[i] - _S[i - 1]; a = inrun_angle(0.5 * (_S[i] + _S[i - 1])) if _S[i] > 0 else 0.0   # 14 m of flat deck behind the bar
    _X[i] = _X[i - 1] + ds * math.cos(a); _Z[i] = _Z[i - 1] - ds * math.sin(a)
_X -= np.interp(0.0, _S, _X); _Z += ZG - np.interp(0.0, _S, _Z)
def inrun(s):
    """centreline point (x, z) and slope angle (rad, downwards) of the in-run at arclength s from the start bar"""
    return float(np.interp(s, _S, _X)), float(np.interp(s, _S, _Z)), (inrun_angle(s) if s > 0 else 0.0)
XT, ZT, _ = inrun(S_T)
# landing hill: slope angle (deg) as a function of u = x - XT
def land_angle(u):
    if u < 0: return 0.0
    def sm(a, b, x): t = min(1, max(0, (x - a) / (b - a))); return t * t * (3 - 2 * t)
    return 36.0 * sm(0, 40, u) * (1 - sm(122, 185, u)) - 4.0 * sm(250, 275, u)
_U = np.linspace(-30.0, 330.0, 3601); _H = np.zeros_like(_U)
for i in range(1, len(_U)):
    du = _U[i] - _U[i - 1]; _H[i] = _H[i - 1] - du * math.tan(math.radians(land_angle(0.5 * (_U[i] + _U[i - 1]))))
_H += (ZT - TABLE_H) - np.interp(0.0, _U, _H)
def land(u):
    """landing-hill surface height at u = x - XT (also under the table, flat)"""
    return float(np.interp(u, _U, _H))
def land_slope(u): return math.radians(land_angle(u))
def halfw(u):
    """half width of the groomed hill at u"""
    def sm(a, b, x): t = min(1, max(0, (x - a) / (b - a))); return t * t * (3 - 2 * t)
    return 9.0 + 10.0 * sm(0, 130, u) + 22.0 * sm(150, 215, u)
def dist_u(d):
    """horizontal u at which a jump of d metres (measured along the hill from the edge, as on the boards) lands"""
    acc, prev = 0.0, (0.0, land(0.0))
    for u in np.arange(0.25, 330, 0.25):
        p = (u, land(u)); acc += math.hypot(p[0] - prev[0], p[1] - prev[1]); prev = p
        if acc >= d: return float(u)
    return 330.0
K, HS = 120, 137                                   # K point and hill size (metres along the hill)
if __name__ == "__main__":
    out = {"ZG": ZG, "S_T": S_T, "XT": XT, "ZT": ZT, "TABLE_H": TABLE_H, "K": K, "HS": HS,
           "inrun": [[round(s, 3), round(x, 3), round(z, 3)] for s, x, z in zip(_S[::10], _X[::10], _Z[::10])],
           "land": [[round(u, 2), round(h, 3)] for u, h in zip(_U[::10], _H[::10])],
           "dist": {str(d): round(dist_u(d), 2) for d in range(40, 170, 5)}}
    json.dump(out, open("/home/user/salto/sets/hill.json", "w"))
    print("XT %.1f ZT %.1f  land(0) %.1f  K u %.1f z %.1f  HS u %.1f  outrun z %.1f" % (XT, ZT, land(0), dist_u(K), land(dist_u(K)), dist_u(HS), land(250)))
