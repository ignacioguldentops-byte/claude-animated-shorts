# python3 post_tts.py -> fin/<id>.wav/.json from the cloned-voice takes listed in tts_final.json ([id, take dir, text, cut end s]).
# The scream P2 and the one-word P6 keep their converted takes (the TTS model fails on them). Silence is trimmed, the lines are levelled, and the word times are estimated:
# the words are spread over the voiced stretches in proportion to their letters (the mouth also follows the loudness).
import json, re, subprocess, numpy as np, soundfile as sf, librosa
import scipy.ndimage as nd
SR = 48000
# The model adds junk after some lines (breath noise, or a second phrase such as R5's "¿Qué es esto?"); Whisper on each tail
# found no word of the script there, so the lines end here (s after the silence trim):
END = {"R1": 0.82, "R2": 2.4, "P3": 1.2, "P4": 1.05, "R4": 1.95, "R5": 1.25}
for i, d, text, cut in json.load(open("tts_final.json")):
    y, _ = librosa.load(f"{d}/{i}.wav", sr=SR); win = int(0.01 * SR)
    if cut: y = y[:int(cut * SR)]
    e = np.array([np.sqrt((y[k * win:(k + 1) * win] ** 2).mean()) for k in range(len(y) // win)]); on = e > 0.06 * e.max()
    on = nd.binary_closing(on, np.ones(8)); on = nd.binary_opening(on, np.ones(3)); idx = np.where(on)[0]
    a, b = max(0, idx[0] - 4), min(len(on), idx[-1] + 8); y = y[a * win:b * win].copy(); on = on[a:b]
    if i in END: y = y[:int(END[i] * SR)]; on = on[:int(END[i] * 100)]
    f = int(0.008 * SR); y[:f] *= np.linspace(0, 1, f); y[-f:] *= np.linspace(1, 0, f)
    sf.write("fin/_t.wav", y, SR)
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", "fin/_t.wav", "-af", "highpass=f=85", "-ar", str(SR), "-ac", "1", f"fin/{i}.wav"], check=True)
    z, _ = librosa.load(f"fin/{i}.wav", sr=SR); ez = np.array([np.sqrt((z[k * win:(k + 1) * win] ** 2).mean()) for k in range(len(z) // win)])
    z = np.clip(z * 0.085 / np.sqrt((ez[ez > 0.25 * ez.max()] ** 2).mean()), -0.98, 0.98); sf.write(f"fin/{i}.wav", z, SR, subtype="PCM_16")
    # word times: walk the voiced 10 ms frames, give each word a share by its letters
    words = [w for w in re.findall(r"[^\s]+", text)]; L = [max(1, len(re.sub(r"[^\wáéíóúñü]", "", w))) for w in words]
    vt = np.where(on)[0] * 0.01; n = len(vt); out = []; c = 0
    for w, l in zip(words, L):
        k0 = int(c / sum(L) * n); c += l; k1 = max(k0 + 1, int(c / sum(L) * n) - 1)
        out.append({"t": round(float(vt[min(k0, n - 1)]), 3), "d": round(float(vt[min(k1, n - 1)] - vt[min(k0, n - 1)] + 0.01), 3), "w": w.strip(".,¡!¿?")})
    who = "PACO" if i.startswith("P") else "REFL"
    json.dump({"id": i, "who": who, "dur": round(len(z) / SR, 3), "words": out, "text": text}, open(f"fin/{i}.json", "w"), ensure_ascii=False)
    print(i, who, round(len(z) / SR, 2), [(w["w"], w["t"]) for w in out])
import os; os.remove("fin/_t.wav")
