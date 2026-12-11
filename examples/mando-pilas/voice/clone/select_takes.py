# python select_takes.py <tts_dir> <lines.json> <takes log>
# Picks one take per line: the take must say the line (Whisper small, run locally: character error rate after
# normalising), then the one closest to the reference voice wins. Writes <id>.wav (the pick) and <id>.words.json (word
# times from the recogniser, seconds in the take) and prints a table.
import sys, os, re, json, shutil, unicodedata, numpy as np, librosa, torch
from transformers import pipeline
d, lines, log = sys.argv[1], json.load(open(sys.argv[2])), open(sys.argv[3]).read()
asr = pipeline("automatic-speech-recognition", model="/dev/shm/wsm", device="cpu")
def norm(s): s = unicodedata.normalize("NFD", s.lower()); s = "".join(c for c in s if unicodedata.category(c) != "Mn"); return re.sub(r"[^a-zñ ]", "", s).split()
def cer(a, b):
    a, b = " ".join(a), " ".join(b); D = np.arange(len(b) + 1)
    for i, ca in enumerate(a, 1):
        P = D.copy(); D[0] = i
        for j, cb in enumerate(b, 1): D[j] = min(P[j] + 1, D[j - 1] + 1, P[j - 1] + (ca != cb))
    return D[-1] / max(1, len(b))
sims = {(m[0], int(m[1])): float(m[2]) for m in re.findall(r"(\w+) take (\d) [\d.]+ s, sim ([\d.]+)", log)}
kept = {m[0]: int(m[1]) for m in re.findall(r"(\w+) kept take (\d)", log)}
for i, text, ex, cfg in lines:
    import glob
    files = sorted(glob.glob(os.path.join(d, f"{i}_t*.wav"))) + ([os.path.join(d, f"{i}.wav")] if i in kept and os.path.exists(os.path.join(d, f"{i}.wav")) else [])
    if not files: print(i, "no takes"); continue
    cands = []
    for p in files:
        k = int(re.search(r"_t(\d+)", p).group(1)) if "_t" in os.path.basename(p) else kept[i]
        w, _ = librosa.load(p, sr=16000)
        r = asr(w.copy(), return_timestamps="word", generate_kwargs={"language": "spanish", "task": "transcribe"})
        c = cer(norm(r["text"]), norm(text)); dur = len(w) / 16000
        cands.append((c, sims.get((i, k), 0), k, p, r, dur)); print(f"{i} take {k}: {dur:.2f} s sim {sims.get((i, k), 0):.3f} cer {c:.2f} | {r['text'].strip()}")
    ok = [x for x in cands if x[0] <= 0.12] or sorted(cands)[:1]
    c, s, k, p, r, dur = max(ok, key=lambda x: x[1])
    tmp = os.path.join(d, f"_{i}.wav"); shutil.copy(p, tmp)
    for x in cands:
        if os.path.exists(x[3]): os.remove(x[3])
    os.replace(tmp, os.path.join(d, f"{i}.wav"))
    words = [{"w": ch["text"].strip(), "t": float(ch["timestamp"][0]), "e": float(ch["timestamp"][1] if ch["timestamp"][1] is not None else ch["timestamp"][0] + 0.3)} for ch in r["chunks"]]
    json.dump(words, open(os.path.join(d, f"{i}.words.json"), "w"), ensure_ascii=False)
    print(f"==> {i}: take {k}, cer {c:.2f}, sim {s:.3f}, {dur:.2f} s")
