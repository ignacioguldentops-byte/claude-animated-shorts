// node render.cjs <bundle.js> <outdir> [frames "a-b" or "1,5,9"] [scale]  -> outdir/NNNN.png
const { chromium } = require("playwright"); const fs = require("fs"); const path = require("path");
(async () => {
  const [bundle, out, sel] = process.argv.slice(2); fs.mkdirSync(out, { recursive: true });
  const b = await chromium.launch(); const p = await b.newPage({ viewport: { width: 1080, height: 1920 } });
  p.on("console", (m) => console.log("[page]", m.text())); p.on("pageerror", (e) => console.log("[pageerror]", e.message));
  await p.goto("file://" + path.resolve("page.html")); await p.addScriptTag({ path: path.resolve(bundle) });
  await p.evaluate(() => document.fonts.ready);
  const T = await p.evaluate(() => window.TOTAL); let list = [];
  if (!sel) for (let i = 0; i < T; i++) list.push(i);
  else for (const part of sel.split(",")) { if (part.includes("-")) { const [a, e] = part.split("-").map(Number); for (let i = a; i <= e; i++) list.push(i); } else list.push(+part); }
  const t0 = Date.now();
  for (const f of list) {
    const err = await p.evaluate((f) => { try { window.drawFrame(f); return null; } catch (e) { return String(e.stack || e); } }, f);
    if (err) { console.log("frame", f, err); continue; }
    const d = await p.evaluate((j) => document.getElementById("c").toDataURL(j ? "image/jpeg" : "image/png", 0.85), !!process.env.JPG);
    fs.writeFileSync(path.join(out, String(f).padStart(4, "0") + (process.env.JPG ? ".jpg" : ".png")), Buffer.from(d.split(",")[1], "base64"));
  }
  await b.close(); console.log("frames", list.length, "in", ((Date.now() - t0) / 1000).toFixed(1), "s");
})();
