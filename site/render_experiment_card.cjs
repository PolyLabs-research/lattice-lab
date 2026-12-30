// Use the built page's logo, typography and unplayed instrument for link previews.
// Run after build_pages.py in an environment with Playwright and Chromium.
const { chromium } = require("playwright");
const { pathToFileURL } = require("node:url");
const path = require("node:path");

(async () => {
  const browser = await chromium.launch({executablePath: process.env.CHROME_BIN || undefined});
  try {
    const page = await browser.newPage({viewport: {width: 1200, height: 630}});
    await page.goto(pathToFileURL(path.join(__dirname, "public/experiment-design.html")).href);
    await page.locator("#pulse").waitFor();
    await page.evaluate(() => {
      const logo = document.querySelector(".brand");
      const title = document.querySelector("h1");
      const label = document.querySelector(".design-heading .eyebrow");
      const board = document.querySelector(".schematic");
      const header = document.createElement("header");
      header.append(logo, label);
      const sub = document.createElement("p");
      sub.textContent = "Five gauges point left. Two point right. You have 11 credits to investigate.";
      document.body.replaceChildren(header, title, sub, board);
    });
    await page.addStyleTag({content: `
      body { padding: 31px 66px; }
      header { display:flex; justify-content:space-between; align-items:center; border-bottom:1px solid var(--edge); padding-bottom:22px; }
      .brand-name { font-size:28px; }
      .brand-mark { width:38px; height:38px; }
      .eyebrow { font-size:19px; color:var(--cell); }
      h1 { margin:28px 0 8px; font-size:78px; letter-spacing:-.05em; }
      p { font-size:29px; margin:0; color:var(--reading); }
      .schematic { margin-top:23px; padding:6px 42px; background-color:var(--panel); border:1px solid var(--edge); border-radius:18px; }
    `});
    await page.evaluate(() => document.fonts.ready);
    await page.screenshot({path: path.join(__dirname, "public/assets/experiment-design/seven-gauges.png")});
  } finally {
    await browser.close();
  }
})().catch(error => { console.error(error); process.exitCode = 1; });
