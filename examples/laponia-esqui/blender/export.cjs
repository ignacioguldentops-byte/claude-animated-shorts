// node export.cjs [a] [b]  -> frames/NNNN.json + cards/k/<file>.png  (all frames by default)
const { chromium } = require("playwright"); const fs = require("fs");
(async () => {
  const b = await chromium.launch(); const p = await b.newPage();
  await p.addScriptTag({ path: "/home/user/laponia/export.js" });
  const T = await p.evaluate(() => window.TOTAL);
  const a = +(process.argv[2] ?? 0), e = +(process.argv[3] ?? T);
  fs.mkdirSync("/home/user/laponia/frames", { recursive: true }); fs.mkdirSync("/home/user/laponia/cards/k", { recursive: true });
  let n = 0;
  for (let f = a; f < e; f++) {
    const fr = await p.evaluate((f) => window.exportFrame(f), f);
    for (const [k, d] of Object.entries(fr.imgs)) { const fp = `/home/user/laponia/cards/k/${k}.png`; if (!fs.existsSync(fp)) { fs.writeFileSync(fp, Buffer.from(d.split(",")[1], "base64")); n++; } }
    delete fr.imgs; fs.writeFileSync(`/home/user/laponia/frames/${String(f).padStart(4, "0")}.json`, JSON.stringify(fr));
  }
  await b.close(); console.log("frames", a, e, "new cards", n);
})();
