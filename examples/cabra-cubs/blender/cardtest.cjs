const { chromium } = require("playwright"); const fs = require("fs"); (async () => {
const b = await chromium.launch(); const p = await b.newPage(); await p.addScriptTag({ path: "/home/user/cabra/cardtest.js" });
const d = await p.evaluate(() => window.sheet()); fs.writeFileSync("/home/user/cabra/out/cards.png", Buffer.from(d.split(",")[1], "base64")); await b.close(); console.log("ok"); })();
