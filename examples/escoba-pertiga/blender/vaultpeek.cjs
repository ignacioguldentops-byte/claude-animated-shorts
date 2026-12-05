// draw the vault cards of some frames side by side on one sheet (2D check, no Blender)
const { chromium } = require("playwright"); const fs = require("fs");
(async () => {
  const b = await chromium.launch(); const p = await b.newPage();
  await p.addScriptTag({ path: "/home/user/escoba/export.js" });
  const fl = process.argv[2].split(",").map(Number), out = process.argv[3];
  const urls = [];
  for (const f of fl) {
    const fr = await p.evaluate((f) => window.exportFrame(f), f);
    const c = fr.cards.find((c) => c.n.startsWith(process.argv[4] || "vault"));
    urls.push(c ? fr.imgs[c.file] : null);
  }
  const html = `<body style="margin:0;background:#9cc">` + urls.map((u, i) => `<div style="display:inline-block;position:relative;width:680px;height:340px;border:1px solid #555"><img src="${u}" style="width:680px;height:340px"><span style="position:absolute;left:4px;top:2px;font:20px sans-serif">${fl[i]}</span></div>`).join("") + `</body>`;
  await p.setViewportSize({ width: 2050, height: 400 }); await p.setContent(html);
  await p.screenshot({ path: out, fullPage: true }); await b.close();
})();
