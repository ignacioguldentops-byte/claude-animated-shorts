# python3 runq.py [minutes] : renders the missing full-resolution frames shot by shot (pieces of 40 frames) and stops
# cleanly when the time budget is spent, so that it can run as one tracked command under the 2 h limit. Resume-safe.
import json, os, subprocess, sys, time
D = "/home/user/cabra"; OUT = f"{D}/out/full"; BUD = float(sys.argv[1]) * 60 if len(sys.argv) > 1 else 6000
os.makedirs(OUT, exist_ok=True); t0 = time.time()
sets = [json.load(open(f"{D}/frames/{f:04d}.json"))["set"] for f in range(1510)]
runs = []; a = 0
for f in range(1, 1511):
    if f == 1510 or sets[f] != sets[a] or f - a >= 40: runs.append((a, f - 1, sets[a])); a = f
for a, b, s in runs:
    if all(os.path.exists(f"{OUT}/{f:04d}.png") for f in range(a, b + 1)): continue
    if time.time() - t0 > BUD: print("BUDGET", len(os.listdir(OUT))); sys.exit(0)
    subprocess.run(["/home/user/bvenv/bin/python", "render.py", s, OUT, f"{a}-{b}", "100", "6"], cwd=D, stdout=open(f"{D}/out/full.log", "a"), stderr=subprocess.STDOUT)
    print(a, b, s, len(os.listdir(OUT)), round((time.time() - t0) / 60, 1), flush=True)
print("ALL_DONE", len(os.listdir(OUT)))
