# python3 gen.py  -> seg/<id>.mp3, seg/<id>.wav (48 kHz mono, silence trimmed), seg/<id>.json (word times after the trim)
import sys, os, asyncio, json, subprocess, certifi
certifi.where = lambda: "/root/.ccr/ca-bundle.crt"
import edge_tts
from lines import LINES, PF
os.makedirs("seg", exist_ok=True)
async def one(i, v, text):
    voice, rate, pitch, vol = v
    c = edge_tts.Communicate(text, voice, rate=rate, pitch=pitch, volume=vol, proxy=os.environ.get("HTTPS_PROXY"), boundary="WordBoundary")
    words = []
    with open(f"seg/{i}.mp3", "wb") as f:
        async for ch in c.stream():
            if ch["type"] == "audio": f.write(ch["data"])
            elif ch["type"] == "WordBoundary": words.append({"t": ch["offset"] / 1e7, "d": ch["duration"] / 1e7, "w": ch["text"]})
    return words
async def main():
    only = sys.argv[1:]
    for i, who, v, text in LINES:
        if only and i not in only: continue
        for attempt in range(4):
            try: words = await one(i, v, text); break
            except Exception as e: print("retry", i, e); await asyncio.sleep(2 + attempt * 3)
        subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", f"seg/{i}.mp3", "-ac", "1", "-ar", "48000", "-af", f"rubberband=pitch={PF.get(who, 1.0)}:formant=preserved", f"seg/{i}_raw.wav"], check=True)   # tempo unchanged, so the word times hold
        # trim leading/trailing silence, keep the offset
        import wave, numpy as np
        w = wave.open(f"seg/{i}_raw.wav"); x = np.frombuffer(w.readframes(w.getnframes()), dtype=np.int16).astype(np.float32) / 32768
        e = np.abs(x) > 0.012; idx = np.where(e)[0]; a = max(0, idx[0] - 960); b = min(len(x), idx[-1] + 2400)
        y = (x[a:b] * 32767).astype(np.int16); o = wave.open(f"seg/{i}.wav", "wb"); o.setnchannels(1); o.setsampwidth(2); o.setframerate(48000); o.writeframes(y.tobytes()); o.close()
        for wd in words: wd["t"] = round(wd["t"] - a / 48000, 3); wd["d"] = round(wd["d"], 3)
        json.dump({"id": i, "who": who, "dur": round(len(y) / 48000, 3), "words": words, "text": text}, open(f"seg/{i}.json", "w"), ensure_ascii=False)
        print(i, who, round(len(y) / 48000, 2), [(wd["w"], wd["t"]) for wd in words][:12])
asyncio.run(main())
