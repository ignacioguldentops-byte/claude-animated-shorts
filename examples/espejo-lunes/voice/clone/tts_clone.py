# python tts_clone.py <reference.wav> <out_dir> <lines.json> [takes]
# Zero-shot voice cloning with Chatterbox Multilingual (MIT): the speech is generated from the text, conditioned on the
# reference clip, so it copies the reference's rhythm and intonation, not only its timbre (speech-to-speech conversion
# kept the stock voice's acting). Several takes per line; the one closest to the reference (speaker vector) is kept.
# lines.json: [[id, text, exaggeration, cfg_weight], ...]. Weights: t3 + ve in /dev/shm/cbm (RAM), s3gen in ./cb.
import sys, os, json, types, importlib, time
import numpy as np, torch, librosa, soundfile as sf
sp = [p for p in sys.path if p.endswith("site-packages")][0]
pkg = types.ModuleType("chatterbox"); pkg.__path__ = [os.path.join(sp, "chatterbox")]; sys.modules["chatterbox"] = pkg
mtl = importlib.import_module("chatterbox.mtl_tts")
from safetensors.torch import load_file
torch.set_num_threads(4)
ref, out, lines = sys.argv[1], sys.argv[2], json.load(open(sys.argv[3])); TAKES = int(sys.argv[4]) if len(sys.argv) > 4 else 2; SEED0 = int(sys.argv[5]) if len(sys.argv) > 5 else 100
os.makedirs(out, exist_ok=True); D = "/dev/shm/cbm"; t0 = time.time()
ve = mtl.VoiceEncoder(); ve.load_state_dict(torch.load(f"{D}/ve.pt", map_location="cpu", weights_only=True)); ve.eval()
t3 = mtl.T3(mtl.T3Config.multilingual()); st = load_file(f"{D}/t3_mtl23ls_v2.safetensors"); st = st["model"][0] if "model" in st else st; t3.load_state_dict(st); t3.eval(); del st
s3 = mtl.S3Gen(); s3.load_state_dict(load_file(os.path.join(os.path.dirname(os.path.abspath(__file__)), "cb", "s3gen.safetensors")), strict=False); s3.eval()
m = mtl.ChatterboxMultilingualTTS(t3, s3, ve, mtl.MTLTokenizer(f"{D}/grapheme_mtl_merged_expanded_v1.json"), "cpu")
m.prepare_conditionals(ref, exaggeration=0.5)
print("model ready", round(time.time() - t0, 1), "s", flush=True)
def spk(w24):
    w16 = librosa.resample(w24, orig_sr=24000, target_sr=16000)
    with torch.inference_mode(): return torch.nn.functional.normalize(s3.speaker_encoder.inference(torch.from_numpy(w16.astype(np.float32))[None]).flatten(), dim=0)
R = spk(librosa.load(ref, sr=24000)[0])
for i, text, ex, cfg in lines:
    best = None
    for k in range(TAKES):
        t = time.time(); torch.manual_seed(SEED0 + k)
        try: w = m.generate(text, "es", exaggeration=ex, cfg_weight=cfg).squeeze(0).numpy()
        except Exception as err: print(i, "take", k, "failed", err, flush=True); continue
        sim = float(spk(w) @ R); print(i, "take", k, round(len(w) / 24000, 2), "s, sim", round(sim, 3), "in", round(time.time() - t, 1), "s", flush=True)
        sf.write(os.path.join(out, f"{i}_t{k}.wav"), w, 24000)
        if best is None or sim > best[0]: best = (sim, k)
    if best: print(i, "kept take", best[1], flush=True)   # the takes stay as <id>_t<k>.wav; select_takes.py picks
