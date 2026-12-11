const { chromium } = require("playwright"); const path = require("path");
(async () => { const b = await chromium.launch(); const p = await b.newPage(); p.on("pageerror", (e) => console.log("[pageerror]", e.message));
  await p.goto("file://" + path.resolve("page.html")); await p.addScriptTag({ path: path.resolve(process.argv[2]) });
  console.log(JSON.stringify(await p.evaluate(() => window.SHOTS))); await b.close(); })();
