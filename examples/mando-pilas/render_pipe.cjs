// node render_pipe.cjs <bundle.js> <out.mkv>  -> every frame is drawn in headless Chromium and piped as PNG into ffmpeg
// (x264 crf 3, 4:4:4: visually lossless intermediate, a few dozen MB instead of ~1 GB of PNG files)
const { chromium } = require("playwright"); const path = require("path"); const { spawn } = require("child_process");
(async () => {
  const [bundle, out] = process.argv.slice(2);
  const b = await chromium.launch(); const p = await b.newPage({ viewport: { width: 1080, height: 1920 } });
  p.on("pageerror", (e) => console.log("[pageerror]", e.message));
  await p.goto("file://" + path.resolve("page.html")); await p.addScriptTag({ path: path.resolve(bundle) });
  const T = await p.evaluate(() => window.TOTAL);
  const ff = spawn("ffmpeg", ["-y", "-loglevel", "error", "-f", "image2pipe", "-framerate", "30", "-c:v", "png", "-i", "-", "-c:v", "libx264", "-preset", "medium", "-crf", "3", "-pix_fmt", "yuv444p", out], { stdio: ["pipe", "inherit", "inherit"] });
  const done = new Promise((r) => ff.on("close", r)); const t0 = Date.now(); let bad = 0;
  for (let f = 0; f < T; f++) {
    const err = await p.evaluate((f) => { try { window.drawFrame(f); return null; } catch (e) { return String(e.stack || e); } }, f);
    if (err) { console.log("frame", f, err); bad++; }
    const d = await p.evaluate(() => document.getElementById("c").toDataURL("image/png"));
    if (!ff.stdin.write(Buffer.from(d.split(",")[1], "base64"))) await new Promise((r) => ff.stdin.once("drain", r));
  }
  ff.stdin.end(); await done; await b.close(); console.log("frames", T, "errors", bad, "in", ((Date.now() - t0) / 1000).toFixed(1), "s");
})();
