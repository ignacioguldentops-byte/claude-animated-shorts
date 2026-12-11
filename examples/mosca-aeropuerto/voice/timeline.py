# python3 timeline.py -> ../src/timeline.json (line starts, word times, beats in seconds/frames) and ../audio/voice.wav
# Inner silences longer than 0.42 s are shortened to 0.32 s (the user wants no gaps); the word times follow the cuts.
import json, wave, numpy as np
SR = 48000; FPS = 30
def load(i):
    w = wave.open(f"seg/{i}.wav"); x = np.frombuffer(w.readframes(w.getnframes()), dtype=np.int16).astype(np.float32) / 32768
    j = json.load(open(f"seg/{i}.json")); return x, j
def tighten(x, words, maxgap=0.42, keep=0.32):
    win = int(0.02 * SR); n = len(x) // win; e = np.array([np.abs(x[k * win:(k + 1) * win]).max() for k in range(n)]) > 0.015
    cuts = []; k = 0
    while k < n:
        if not e[k]:
            a = k
            while k < n and not e[k]: k += 1
            if a > 0 and k < n and (k - a) * 0.02 > maxgap: cuts.append((a * 0.02 + keep / 2, k * 0.02 - keep / 2))
        else: k += 1
    out = []; pos = 0
    for a, b in cuts: out.append(x[pos:int(a * SR)]); pos = int(b * SR)
    out.append(x[pos:]); y = np.concatenate(out)
    def mp(t):
        s = 0
        for a, b in cuts:
            if t >= b: s += b - a
            elif t > a: s += t - a
        return t - s
    return y, [{"t": round(mp(w["t"]), 3), "d": w["d"], "w": w["w"]} for w in words], cuts
# (kind, id or beat name, gap before in s / beat length)
PLAN = [("L", "L1", 0.10), ("L", "L2", 0.12), ("L", "L3", 0.12), ("L", "L4", 0.15), ("B", "enter", 1.55), ("L", "L5", 0.0), ("B", "aim", 1.25), ("L", "L6", 0.05), ("L", "L7", 0.12),
        ("B", "row", 1.15), ("L", "L8", 0.0), ("B", "runway", 0.85), ("L", "L9", 0.0), ("B", "land", 1.35), ("L", "L10", 0.1), ("B", "end", 0.45)]
t = 0.0; lines = {}; beats = {}; track = np.zeros(SR * 60, dtype=np.float32)
for kind, name, g in PLAN:
    if kind == "B": beats[name] = [round(t, 3), round(t + g, 3)]; t += g; continue
    x, j = load(name); y, words, cuts = tighten(x, j["words"])
    t += g; a = int(round(t * FPS)) / FPS; t = a   # lines start on a frame
    track[int(a * SR):int(a * SR) + len(y)] += y
    lines[name] = {"who": j["who"], "t": round(a, 3), "dur": round(len(y) / SR, 3), "f0": int(round(a * FPS)), "f1": int(round((a + len(y) / SR) * FPS)), "words": [{"t": round(a + w["t"], 3), "d": w["d"], "w": w["w"]} for w in words], "text": j["text"]}
    print(name, j["who"], "start", round(a, 2), "dur", round(len(y) / SR, 2), "cut", [(round(c[0], 2), round(c[1], 2)) for c in cuts]); t += len(y) / SR
total = int(np.ceil(t * FPS)); 
for k in beats: beats[k] = {"t": beats[k], "f": [int(round(beats[k][0] * FPS)), int(round(beats[k][1] * FPS))]}
json.dump({"fps": FPS, "total": total, "lines": lines, "beats": beats}, open("../src/timeline.json", "w"), ensure_ascii=False, indent=1)
tr = track[:int(total / FPS * SR)]; o = wave.open("../audio/voice.wav", "wb"); o.setnchannels(1); o.setsampwidth(2); o.setframerate(SR); o.writeframes((np.clip(tr, -1, 1) * 32767).astype(np.int16).tobytes()); o.close()
print("total frames", total, "seconds", round(total / FPS, 2)); print({k: v["f"] for k, v in beats.items()}); print({k: (v["f0"], v["f1"]) for k, v in lines.items()})
