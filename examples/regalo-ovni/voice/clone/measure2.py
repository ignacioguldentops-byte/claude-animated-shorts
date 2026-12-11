# python measure2.py a.wav b.wav ... : speaker similarity (cosine of the CAM++ x-vector of the conversion model) with the
# reference clip, raw and cleaned, and pitch (10th, 50th, 90th percentile of the loud voiced frames)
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
E0 = {n: emb(librosa.load(p, sr=16000)[0]) for n, p in (("raw", "ref/ref_voice.wav"), ("clean", "ref/ref_speech.wav"))}
print("reference pitch", f0s(librosa.load("ref/ref_speech.wav", sr=16000)[0]))
tot = {}
for p in sys.argv[1:]:
    if os.path.isdir(p):
        fs = sorted(x for x in os.listdir(p) if x.endswith(".wav") and "_raw" not in x); w = np.concatenate([librosa.load(os.path.join(p, x), sr=16000)[0] for x in fs]); name = p + " (all lines joined)"
    else: w = librosa.load(p, sr=16000)[0]; name = p
    e = emb(w); print(name, "| sim raw/clean", round(float(e @ E0["raw"]), 3), round(float(e @ E0["clean"]), 3), "| f0", f0s(w))
