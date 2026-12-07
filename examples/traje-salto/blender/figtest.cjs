const { chromium } = require("playwright"); const fs = require("fs"); (async () => {
const b = await chromium.launch(); const p = await b.newPage(); p.on("console", m => console.log(m.text())); p.on("pageerror", e => console.log("ERR", e.message));
await p.addScriptTag({ path: "/home/user/traje/figtest.js" });
const d = await p.evaluate(() => window.sheet()); fs.writeFileSync("/home/user/traje/out/figs.png", Buffer.from(d.split(",")[1], "base64")); await b.close(); console.log("ok"); })();
