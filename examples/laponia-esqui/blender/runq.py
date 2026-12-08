# python3 runq.py [minutes] : renders the missing full-resolution frames shot by shot (pieces of 40 frames) and stops
# cleanly when the time budget is spent, so that it can run as one tracked command under the 2 h limit. Resume-safe.
import json, os, subprocess, sys, time
D = "/home/user/laponia"; OUT = f"{D}/out/full"; BUD = float(sys.argv[1]) * 60 if len(sys.argv) > 1 else 6000
os.makedirs(OUT, exist_ok=True); t0 = time.time(); N = len([x for x in os.listdir(f"{D}/frames") if x.endswith(".json")])
sets = [json.load(open(f"{D}/frames/{f:04d}.json"))["set"] for f in range(N)]
runs = []; a = 0
for f in range(1, N + 1):
    if f == N or sets[f] != sets[a] or f - a >= 40: runs.append((a, f - 1, sets[a])); a = f
for a, b, s in runs:
    if all(os.path.exists(f"{OUT}/{f:04d}.jpg") for f in range(a, b + 1)): continue
    if time.time() - t0 > BUD: print("BUDGET", len(os.listdir(OUT))); sys.exit(0)
    subprocess.run(["/home/user/bvenv/bin/python", "render.py", s, OUT, f"{a}-{b}", "100", "4" if s.endswith("_n") else "2"], cwd=D, env={**os.environ, "JPG": "1"}, stdout=open(f"{D}/out/full.log", "a"), stderr=subprocess.STDOUT)
    print(a, b, s, len(os.listdir(OUT)), round((time.time() - t0) / 60, 1), flush=True)
print("ALL_DONE", len(os.listdir(OUT)))
