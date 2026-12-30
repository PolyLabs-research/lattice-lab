// Refresh the collection's social preview from the reviewed, built HTML.
const { chromium } = require("playwright");
const { pathToFileURL } = require("node:url");
const path = require("node:path");

(async () => {
  const browser = await chromium.launch({executablePath: process.env.CHROME_BIN || undefined});
  try {
    const page = await browser.newPage({viewport: {width: 1200, height: 630}});
    await page.goto(pathToFileURL(path.join(__dirname, "public/experiments.html")).href);
    await page.evaluate(() => {
      const header = document.createElement("header");
      const url = document.createElement("span");
      url.textContent = "polylabs-research.net/experiments";
      header.append(document.querySelector(".brand"), url);
      const title = document.querySelector(".series-intro");
      title.querySelector("div").remove();
      const sub = document.createElement("p");
      sub.textContent = "Make a prediction, then put it to the test.";
      const grid = document.createElement("div");
      grid.className = "grid";
      for (const [key, text] of [
        ["gauges","Trace a shared mistake"],
        ["line","Recover a missing line"],
        ["waves","Find where waves cancel"]
      ]) {
        const item = document.getElementById("try-" + key);
        const label = document.createElement("strong");
        label.textContent = text;
        item.replaceChildren(item.querySelector(".series-art"), label);
        item.classList.remove("opener");
        grid.append(item);
      }
      const body = document.createElement("div");
      body.className = "collection wrap";
      body.append(header, title, sub, grid);
      document.body.replaceChildren(body);
    });
    await page.addStyleTag({content: `
      .collection.wrap { display: block; padding: 42px 54px; }
      header:first-child { display: flex; align-items: center; border-bottom: 1px solid var(--edge); padding-bottom: 23px; }
      header > span { color: var(--muted); font: 22px var(--mono); }
      .brand-name { font-size: 29px; }
      .brand-mark { width: 39px; height: 39px; }
      .series-intro h1 { font-size: 89px; margin: 42px 0 12px; }
      .collection p { font-size: 31px; margin: 0; }
      .grid { display: grid; grid-template-columns: repeat(3, 1fr); gap: 22px; margin-top: 42px; }
      .series-art { height: 170px; padding: 0 10px; }
      strong { display:block; padding: 15px 12px; text-align: center; font-size: 23px; font-weight: 500; }
    `});
    await page.evaluate(() => document.fonts.ready);
    await page.screenshot({path:path.join(__dirname,"public/assets/experiments/series.png")});
  } finally { await browser.close(); }
})().catch(e => { console.error(e); process.exitCode = 1; });
