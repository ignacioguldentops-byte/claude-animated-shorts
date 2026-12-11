import sys, os, types, importlib, numpy as np, torch, librosa
sp = [p for p in sys.path if p.endswith("site-packages")][0]
pkg = types.ModuleType("chatterbox"); pkg.__path__ = [os.path.join(sp, "chatterbox")]; sys.modules["chatterbox"] = pkg
from safetensors.torch import load_file
s3 = importlib.import_module("chatterbox.models.s3gen"); g = s3.S3Gen(); g.load_state_dict(load_file("cb/s3gen.safetensors"), strict=False); g.eval()
def emb(w16):
    with torch.inference_mode(): return torch.nn.functional.normalize(g.speaker_encoder.inference(torch.from_numpy(w16.astype(np.float32))[None]).flatten(), dim=0)
def f0s(w16):
    f, v, _ = librosa.pyin(w16, fmin=70, fmax=420, sr=16000, frame_length=1024); e = librosa.feature.rms(y=w16, frame_length=1024, hop_length=256)[0][:len(f)]; ff = f[v & ~np.isnan(f) & (e > 0.25 * e.max())]
    return [int(x) for x in np.percentile(ff, [10, 50, 90])] if len(ff) else None
w, _ = librosa.load("ref/full24.wav", sr=16000)
S = {"A": (0.14, 2.14), "B": (2.92, 3.54), "C": (4.30, 5.62), "D": (6.02, 7.24), "Y": (7.28, 8.0), "E": (8.26, 9.08), "F": (9.94, 11.15)}
cut = {k: w[int(a * 16000):int(b * 16000)] for k, (a, b) in S.items()}
for k in S:
    rest = np.concatenate([cut[j] for j in S if j != k and j != "Y"])
    print(k, S[k], "sim with the rest", round(float(emb(cut[k]) @ emb(rest)), 3), "f0", f0s(cut[k]))
