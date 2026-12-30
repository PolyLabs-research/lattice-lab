// Run against the site preview or the deployed host. Only the site itself can be read.
'use strict';
const assert = require('node:assert/strict');
const {chromium} = require('playwright');
const origin = new URL(process.argv[2] || 'http://127.0.0.1:8000').origin;
const studies = {
  'digit-maps#mirror-bases': {
    'calculator-2618': '#num', 'mirror-bases': '#num', 'base-pi': '#inp',
    'primes-in-base-2618': '#tab-tail', 'primes-in-base-pi': '#tab-digits',
    'order-in-bases': '#themeBtn'
  },
  'emergent-mathematics#repair': {
    decoder: '#answersTab', repair: '#readTab', 'geometry-match': '#gs17-two'
  },
  'golden-spectrum#prime-gaps': {
    'prime-return': 'button[aria-pressed]:has-text("11")', 'prime-selection': 'button[data-cat=B]',
    'prime-question': '#blind', 'prime-sequence': '#exercise2'
  }
};

async function inspect(page, path, width) {
  const res = await page.goto(new URL(path, origin).href, {waitUntil:'load'});
  assert.equal(res.status(), 200, path);
  if (path.includes('#')) await page.locator('#'+path.split('#')[1]).waitFor();
  await page.evaluate(() => document.fonts.ready);
  const excess = await page.evaluate(() => document.documentElement.scrollWidth - innerWidth);
  assert.ok(excess <= 1, path + ' overflows by ' + excess + 'px at ' + width);
}

async function act(page, selector) {
  const control = page.locator(selector).first();
  if (['#num','#inp'].includes(selector)) {
    const before = await page.locator('body').innerText();
    await control.fill('18');
    await control.press('Enter');
    await page.waitForFunction(s => document.body.innerText !== s, before);
  } else {
    const attribute = await control.getAttribute('aria-pressed') === null ? 'aria-selected' : 'aria-pressed';
    if (selector === '#themeBtn') {
      const previous = await control.textContent();
      await control.click();
      assert.notEqual(await control.textContent(), previous);
    } else {
      assert.equal(await control.getAttribute(attribute), 'false');
      await control.click();
      assert.equal(await control.getAttribute(attribute), 'true');
    }
  }
}

(async () => {
  const browser = await chromium.launch({executablePath: process.env.CHROME_BIN || undefined, headless:true});
  const issues = [];
  try {
    for (const width of [390, 1240]) {
      const context = await browser.newContext({viewport: {width,height:880}});
      context.setDefaultTimeout(6500);
      await context.route('**/*', route => {
        const r = route.request();
        if (r.method() !== 'GET' || new URL(r.url()).origin !== origin) return route.abort();
        return route.continue();
      });
      const page = await context.newPage();
      page.on('pageerror', e => issues.push([page.url(),String(e)]));
      const check = async (path, action) => {
        try {
          await inspect(page, path, width);
          if (action) await action();
          console.log('OK', width, path);
        } catch (e) { issues.push([width,path,String(e).slice(0,280)]); console.error('Failed', width, path); }
      };
      for (const path of ['/', '/experiments#further-studies','/proofs#golden-proofs',
                          '/codes#efficiency','/research-loop#no-law','/platos-key#million-aliases',
                          '/research','/golden-families']) await check(path);
      for (const [source, items] of Object.entries(studies)) {
        const links = new Map();
        await check('/'+source, async () => {
          for (const name of Object.keys(items)) {
            const dest = await page.locator('a[href$="/'+name+'.html"]').first().evaluate(a => a.href);
            assert.equal(new URL(dest).origin, origin);
            links.set(name,dest);
          }
        });
        for (const [name, path] of links) await check(path, () => act(page,items[name]));
      }
      await context.close();
    }
  } finally { await browser.close(); }
  assert.deepEqual(issues, []);
})().catch(e => {console.error(e); process.exitCode=1;});
