// node export.cjs [a] [b]  -> frames/NNNN.json + cards/k/<file>.png  (all frames by default)
const { chromium } = require("playwright"); const fs = require("fs");
(async () => {
  const b = await chromium.launch(); const p = await b.newPage();
  await p.addScriptTag({ path: "/home/user/regata/export.js" });
  const T = await p.evaluate(() => window.TOTAL);
  const a = +(process.argv[2] ?? 0), e = +(process.argv[3] ?? T);
  fs.mkdirSync("/home/user/regata/frames", { recursive: true }); fs.mkdirSync("/home/user/regata/cards/k", { recursive: true });
  let n = 0;
  for (let f = a; f < e; f++) {
    const fr = await p.evaluate((f) => window.exportFrame(f), f);
    for (const [k, d] of Object.entries(fr.imgs)) { const fp = `/home/user/regata/cards/k/${k}.png`; if (!fs.existsSync(fp)) { fs.writeFileSync(fp, Buffer.from(d.split(",")[1], "base64")); n++; } }
    delete fr.imgs; fs.writeFileSync(`/home/user/regata/frames/${String(f).padStart(4, "0")}.json`, JSON.stringify(fr));
  }
  await b.close(); console.log("frames", a, e, "new cards", n);
})();
