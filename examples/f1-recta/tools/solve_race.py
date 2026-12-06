# 1-D bisections on Leo's speed keys so the gaps hit their marks; rewrites VL in race.py
import re, importlib.util, sys, io, contextlib
src = open("race.py").read()
def load(VL):
    s = re.sub(r"VL = \[.*\]\n", "VL = " + repr(VL) + "\n", src)
    ns = {}
    with contextlib.redirect_stdout(io.StringIO()): exec(compile(s, "race", "exec"), ns)
    return ns, s
ns, _ = load(eval(re.search(r"VL = (\[.*\])\n", src).group(1)))
VL = ns["VL"]
def gap(VL, t): n, _ = load(VL); return n["SD"][t][0] - n["SL"][t][0]
def key(t): return [k for k in VL if k[0] == t][0]
targets = [(470, 480, 3.0), (490, 538, 5.0), (600, 606, 2.5), (650, 650, 8.0), (716, 715, -3.0)]
for kt, tt, g in targets:
    k = key(kt); lo, hi = 0.2, 3.5
    for _ in range(30):
        k[1] = (lo + hi) / 2
        if gap(VL, tt) > g: lo = k[1]
        else: hi = k[1]
    print(kt, round(k[1], 3), "gap at", tt, round(gap(VL, tt), 2))
n, s = load([[a, round(b, 3)] for a, b in VL]); open("race.py", "w").write(s)
