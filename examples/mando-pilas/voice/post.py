# python3 post.py -> fin/<id>.wav (48 kHz mono) from the converted takes in vc/<id>.wav
# Each converted line is cut to the length of its source take, the pauses are muted (the reference clip has a steady
# background that the conversion copies into the silences), the scream is stretched, the visitor's lines are lowered a
# little with a light flanger, and every line gets the same loudness.
# Mirror sketch: no effect on anybody (both characters are the same man, one voice, as in the reference); each line is moved
# toward the reference's register (median 226 Hz; calm lines ~225, excited ones higher) with a formant-preserving shift.
# Only lines that two pitch trackers (pyin and Praat) agree are off are moved; the shift is Praat's PSOLA ("Change gender"
# with the formants kept), cleaner on speech than a phase vocoder.
PITCH = {"P6": 1.25, "R1": 1.08, "R2": 1.08, "P5": 0.95}
import parselmouth
from parselmouth.praat import call
def psola(path, k):
    s = parselmouth.Sound(path); f = s.to_pitch_ac(pitch_floor=75, pitch_ceiling=450).selected_array["frequency"]; m = float(np.median(f[f > 0]))
    o = call(s, "Change gender", 75, 600, 1.0, m * k, 1.0, 1.0); o.values = o.values * 0.7; o.save(path, "WAV")   # headroom: the level is set later
import json, subprocess, os, numpy as np, soundfile as sf, librosa
from lines import LINES
SR = 48000; os.makedirs("fin", exist_ok=True)
def envl(x, win=int(0.01 * SR)):
    n = len(x) // win; return np.array([np.sqrt((x[k * win:(k + 1) * win] ** 2).mean()) for k in range(n)]), win
for i, who, v, text in LINES:
    src, _ = librosa.load(f"seg/{i}.wav", sr=SR); y, _ = librosa.load(f"vc/{i}.wav", sr=SR); y = y[:len(src)]; y = np.pad(y, (0, len(src) - len(y)))
    e, win = envl(src); on = e > 0.012
    import scipy.ndimage as nd
    on = nd.binary_dilation(on, structure=np.ones(9)); g = np.repeat(on.astype(np.float32), win); g = np.pad(g, (0, len(y) - len(g)), constant_values=float(on[-1]))
    g = nd.uniform_filter1d(g, int(0.02 * SR)); y = y * (0.02 + 0.98 * g)
    f = int(0.008 * SR); y[:f] *= np.linspace(0, 1, f); y[-f:] *= np.linspace(1, 0, f)
    sf.write("fin/_t.wav", y, SR)
    if i in PITCH: psola("fin/_t.wav", PITCH[i])
    af = ["highpass=f=85"]
    if i == "P2": af.append("rubberband=tempo=0.55:pitch=1.1:formant=preserved")       # the scream: longer and higher
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", "fin/_t.wav", "-af", ",".join(af), "-ar", str(SR), "-ac", "1", f"fin/{i}.wav"], check=True)
    z, _ = librosa.load(f"fin/{i}.wav", sr=SR); ez, _ = envl(z); act = ez[ez > 0.25 * ez.max()]; z = z * (0.085 * (1.25 if i == "P2" else 1.0) / np.sqrt((act ** 2).mean())); z = np.clip(z, -0.98, 0.98)
    j = json.load(open(f"seg/{i}.json"))
    if i == "P2":
        k = len(z) / len(src); j["words"] = [{"t": round(w["t"] * k, 3), "d": round(w["d"] * k, 3), "w": w["w"]} for w in j["words"]]
    z = z[:len(z)]; sf.write(f"fin/{i}.wav", z, SR, subtype="PCM_16"); j["dur"] = round(len(z) / SR, 3); json.dump(j, open(f"fin/{i}.json", "w"), ensure_ascii=False)
    print(i, who, "dur", j["dur"], "peak", round(float(np.abs(z).max()), 2))
os.remove("fin/_t.wav")
