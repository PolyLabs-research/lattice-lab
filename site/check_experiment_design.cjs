// Smoke test the public challenge without submitting data or loading external services.
// Run against preview.py by default, or pass the site's origin as the first argument.
const assert = require("node:assert/strict");
const { chromium } = require("playwright");
const origin = process.argv[2] || "http://127.0.0.1:8000";
const publicUrl = "https://polylabs-research.net/experiment-design";

async function exercise(browser, width, height) {
  const page = await browser.newPage({viewport: {width, height}, hasTouch: width < 500});
  const errors = [];
  page.setDefaultTimeout(8000);
  page.on("request", req => {
    if (new URL(req.url()).origin !== origin) errors.push("Unexpected request to " + req.url());
  });
  page.on("pageerror", error => errors.push(String(error)));
  page.on("response", response => {
    if (response.status() >= 400) errors.push("Error loading " + response.url());
  });
  const text = id => page.locator("#" + id).textContent();
  const press = selector => width < 500 ? page.tap(selector) : page.click(selector);
  const limit = n => press('[data-limit="' + n + '"]');
  const pulse = () => press("#pulse");
  const fit = async () => assert.ok(await page.evaluate(() =>
    document.documentElement.scrollWidth <= innerWidth && [...document.querySelectorAll(".design button:not([hidden])")]
      .every(b => b.scrollWidth <= b.clientWidth + 1)), "Overflow at width " + width);
  await page.goto(origin + "/experiment-design");
  await page.evaluate(() => document.fonts.ready);
  assert.equal(await page.locator('link[rel="canonical"]').getAttribute("href"), publicUrl);
  assert.equal(await page.locator('meta[property="og:image"]').getAttribute("content"),
    "https://polylabs-research.net/assets/experiment-design/seven-gauges.png");

  for (const theme of ["dark", "light"]) {
    if (theme === "light") await press(".theme-toggle");
    for (let i = 0; i < 4; i++) {
      for (const n of [2, 1]) {
        await limit(n);
        await fit();
        assert.equal(await text("credits"), [11, 7, 3, 0][i] + " credits left");
        assert.equal(await text("left-count"), ["1–5 sources","1–3 sources","1 source","1 source"][i]);
        assert.equal(await text("right-count"), i < 3 ? "1–2 sources" : "2 sources");
        assert.equal(await text("verdict"), i < 2 ? "Either direction is possible." :
          i === 2 ? (n === 1 ? "The last test could decide it." : "You can save 3 credits.") :
          n === 1 ? "Go right." : "Either direction is possible.");
        assert.equal(await page.isVisible("#stop"), i === 2 && n === 2);
        if (i === 2 && n === 2) {
          await press("#stop");
          assert.equal(await text("credits"), "3 credits left");
          assert.equal(await text("verdict"), "You saved 3 credits.");
          await press("#undo");
          assert.equal(await text("verdict"), "You can save 3 credits.");
        }
      }
      await pulse();
    }
    assert.equal(await text("credits"), "11 credits left");
    await pulse();
    await press("#undo");
    assert.equal(await page.evaluate(() => document.activeElement.id), "pulse");
    assert.ok(await page.locator("#pulse").evaluate(b => {
      const rect=b.getBoundingClientRect();
      return rect.bottom > 0 && rect.top < innerHeight;
    }));
    await pulse();
    await pulse();
    await limit(2);
    await press("#stop");
    await pulse();
    assert.equal(await text("verdict"), "Either direction is possible.");
    await press("#reset");
    assert.equal(await text("credits"), "11 credits left");
  }
  await page.close();
  assert.deepEqual(errors, []);
  console.log(width, height, "both themes, eight evidence states, stop, resume, replay and reset passed");
}

(async()=>{
  const browser = await chromium.launch({executablePath: process.env.CHROME_BIN || undefined});
  try {
    for (const sizes of [[[320,568],[390,680],[660,480]],[[768,920],[1024,768],[1280,850]]]) {
      await Promise.all(sizes.map(args => exercise(browser,...args)));
    }
    const plain = await browser.newPage({javaScriptEnabled:false});
    await plain.goto(origin + "/experiment-design");
    assert.ok(await plain.locator(".launch .primary").isVisible());
    assert.ok(await plain.locator('a[href$=".pdf"]').isVisible());
    assert.equal(await plain.locator("#experiment").isVisible(), false);
    console.log("Demo and note links available without scripts");
  } finally { await browser.close(); }
})().catch(e=>{console.error(e); process.exitCode=1;});
