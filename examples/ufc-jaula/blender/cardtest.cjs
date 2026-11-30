const { chromium } = require("playwright"); const fs = require("fs"); (async () => {
const b = await chromium.launch(); const p = await b.newPage();
await p.addScriptTag({ path: "/home/user/ufc/cardtest.js" });
fs.mkdirSync("/home/user/ufc/cards", { recursive: true });
for (const n of ["davie", "gracie", "cusson", "f0", "f1", "folk3"]) { const d = await p.evaluate((n) => window.drawTest(n), n); fs.writeFileSync(`/home/user/ufc/cards/${n}.png`, Buffer.from(d.split(",")[1], "base64")); }
await b.close(); console.log("ok"); })();
