// node qa.cjs <bundle.js>: draws every frame and prints what the frame cuts (held props, the cat) or what leaves the
// safe zone (heads), grouped by shot, plus which small wall items each shot leaves out.
const { chromium } = require("playwright"); const path = require("path");
(async () => {
  const b = await chromium.launch(); const p = await b.newPage({ viewport: { width: 1080, height: 1920 } });
  p.on("pageerror", (e) => console.log("[pageerror]", e.message));
  await p.goto("file://" + path.resolve("page.html")); await p.addScriptTag({ path: path.resolve(process.argv[2]) });
  const r = await p.evaluate(() => { for (let f = 0; f < window.TOTAL; f++) window.drawFrame(f); return window.QA; });
  const g = {}; for (const [f, shot, item, kind, box] of r) { const k = `${shot} ${item} ${kind}`; (g[k] ??= { n: 0, f0: f, f1: f, box }); g[k].n++; g[k].f1 = f; }
  for (const [k, v] of Object.entries(g)) console.log(k.padEnd(22), `frames ${v.f0}-${v.f1} (${v.n})`, "e.g.", JSON.stringify(v.box));
  console.log("issues:", r.length); await b.close();
})();
