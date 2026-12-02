const { chromium } = require("playwright"); const fs = require("fs"); (async () => {
const b = await chromium.launch(); const p = await b.newPage(); await p.addScriptTag({ path: "/home/user/coch/cardtest.js" });
fs.mkdirSync("/home/user/coch/cards/crowd", { recursive: true });
for (let i = 0; i < 32; i++) for (const c of [0, 1]) { const d = await p.evaluate(([i, c]) => window.drawFolk(i, c), [i, c]); fs.writeFileSync(`/home/user/coch/cards/crowd/f${i}_${c}.png`, Buffer.from(d.split(",")[1], "base64")); }
await b.close(); console.log("ok"); })();
