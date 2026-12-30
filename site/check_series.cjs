// Each destination must resolve, expose the requested section and respond to a visitor action.
const { chromium } = require('playwright');
const assert = require('node:assert/strict');
const origin = new URL(process.argv[2] || 'http://127.0.0.1:8000').origin;

async function press(page, selector) {
  const button = page.locator(selector);
  await button.click();
  assert.equal(await button.getAttribute('aria-pressed'), 'true', selector);
}

async function changed(page, output, action) {
  const before = await page.locator(output).innerText();
  await action();
  assert.notEqual(await page.locator(output).innerText(), before, output);
}

const tests = [
  ['/experiment-design', p => changed(p, '#credits', () => p.click('#pulse'))],
  ['/emergent-mathematics#experiment', p => press(p, '#em-plane button[data-step="1"]')],
  ['/golden-spectrum#beats', p => press(p, '#beats [data-p="29"]')],
  ['/lattice#surfaces', p => press(p, '[data-surface="klein"]')],
  ['/geometric-ai#experiment', async p => {
    const f = p.frameLocator('#experiment iframe');
    await press(f, '#st-depth');
    await changed(f, '#st-odds', () => press(f, '#st-a'));
  }],
  ['/geometry-atlas#experiment', async p => {
    const slider = p.frameLocator('#experiment iframe').locator('#blend');
    await slider.waitFor();
    const value = await slider.inputValue();
    await slider.press(value === '0' ? 'ArrowRight' : 'ArrowLeft');
    assert.notEqual(await slider.inputValue(), value);
  }],
  ['/protocell#experiment', async p => {
    await p.frameLocator('#experiment iframe').locator('.is-experiment').waitFor();
    await press(p, 'button[data-view="motion"]');
    const f = p.frameLocator('#experiment iframe');
    await changed(f, '#demo-out', () => f.locator('#pattern').selectOption('one'));
  }],
  ['/parity#sim', p => changed(p, '#sim-gen', () => p.click('#sim-step'))],
  ['/geometric-computation#stopping', p => press(p, '#gc-questions button:first-child')],
  ['/quantum-geometry#repeatable-tests', p => changed(p, '#q-final', () => p.selectOption('#q-mode', 'skip'))],
  ['/prime-geometry#walk', async p => {
    await p.click('#next');
    assert.ok(await p.isEnabled('#back'));
  }],
  ['/digit-maps#explore', async p => {
    await p.click('a[href$="/digit-maps-3d.html"]');
    // The input exists before the inline explorer finishes streaming and sets its base.
    await p.waitForFunction(() => Number(document.getElementById('base')?.value) >= 2);
    const previous = Number(await p.inputValue('#base'));
    await p.click('#nextB');
    assert.equal(Number(await p.inputValue('#base')), previous + 1);
  }],
  ['/corpus-lens#gate-title', async p => {
    await p.click('[data-q="0"]');
    await changed(p, '#gate-verdict', () => p.click('[data-q="1"]'));
  }],
  ['/investigations#filters', async p => {
    await p.click('.refine');
    await p.click('button[aria-controls="transfer"]');
    await p.locator('#transfer').waitFor();
  }],
  ['/codes#checks', p => press(p, '#chk-z')],
  ['/atlas#eigen', p => press(p, '#ev-mode-order')],
];

const comparisonTests = [
  ...['/research-loop#lab-go', '/microwave-background#rings', '/protocell-chapter-3#valve',
      '/platos-key#aliases', '/grid-paths#tail-sweep', '/geometric-computation#read-cost'].map(route =>
    [route, async p => {
      const buttons = p.locator('.plot-controls button');
      const index = await buttons.evaluateAll(bs => bs.findIndex(b => b.getAttribute('aria-pressed') === 'false'));
      assert.ok(index >= 0);
      await buttons.nth(index).click();
      assert.equal(await buttons.nth(index).getAttribute('aria-pressed'), 'true');
    }]),
  ['/golden-families#density', p => press(p, '[data-power="1"]')],
  ['/scale-up#su-rung-title', p => press(p, '#su-walls')],
  ['/settling#st-title', p => press(p, '#st-log')],
  ['/census#d-title', p => press(p, '#d-top')],
];

async function followUp(page) {
  const anchor = new URL(page.url()).hash;
  if (anchor.startsWith('#view-')) {
    assert.equal(await page.locator(anchor).getAttribute('aria-pressed'), 'true');
    const iframe = page.frameLocator('#experiment iframe:visible');
    await iframe.locator('.is-experiment').waitFor();
    assert.equal(await iframe.locator('html').getAttribute('data-view'), anchor.slice(6));
  } else {
    await page.locator(anchor).locator('button:visible, select:visible, input:visible').first().waitFor();
  }
}

async function checkShelf(browser) {
  const url = origin + '/experiments';
  const page = await browser.newPage({reducedMotion:'reduce'});
  page.setDefaultTimeout(6000);
  const errors = [];
  page.on('pageerror', e => errors.push(String(e)));
  page.on('request', r => {
    if (new URL(r.url()).origin !== origin) errors.push('Off-site request on shelf');
  });
  await page.goto(url);
  const routes = selector => page.locator(selector).evaluateAll(links => links.map(a => a.pathname + a.hash));
  const entries = await routes('.run-tile h3 a');
  const comparisons = await routes('.study-link h3 a');
  assert.deepEqual(entries, tests.map(t => t[0]));
  assert.deepEqual(comparisons, comparisonTests.map(t => t[0]));
  const follow = await routes('.series-resources a[href*="#"]');
  const all = [...entries, ...comparisons, ...follow];
  assert.equal(new Set(all).size, all.length);
  const schema = await page.locator('script[type="application/ld+json"]').textContent();
  assert.equal(JSON.parse(schema)['@graph'][0].mainEntity.numberOfItems, entries.length);
  await page.evaluate(() => document.fonts.ready);
  for (const width of [320,360,390,520,600,700,768,800,801,850,851,980,1000,1001,1100,1280,1600]) {
    await page.setViewportSize({width,height:810});
    for (const mode of ['light','dark']) {
      const overflow = await page.evaluate(mode => {
        document.documentElement.dataset.theme = mode;
        return ['html','.site-head .bar','.series-copy','.series-tools','.series-resources'].flatMap(sel =>
          [...document.querySelectorAll(sel)].filter(el => el.scrollWidth > el.clientWidth + 1).map(() => sel));
      },mode);
      assert.deepEqual(overflow, [], 'Overflow at ' + width + 'px ' + overflow);
    }
  }
  for (const button of await page.locator('[data-filter]').all()) {
    const subject = await button.getAttribute('data-filter');
    await button.click();
    const matches = await page.locator('article:visible').evaluateAll(els => els.map(el => el.dataset.subject));
    assert.ok(matches.length && matches.every(topic => subject === 'all' || topic === subject));
  }
  await page.fill('#series-search','no such measurement');
  assert.ok(await page.isDisabled('#surprise'));
  assert.equal(await page.locator('article:visible').count(), 0);
  await page.click('#clear-series');
  assert.equal(await page.locator('article:visible').count(), entries.length + comparisons.length);
  await page.fill('#series-search','AI');
  assert.equal(await page.locator('article:not([data-subject="evidence"]):visible').count(), 0);
  await page.setViewportSize({width:360,height:640});
  await page.click('#clear-series');
  await page.click('button[data-filter="physics"]');
  await page.click('#try-turn h3 a');
  await page.waitForURL(origin+'/quantum-geometry#repeatable-tests');
  await page.goBack();
  await page.waitForSelector('button[data-filter="physics"][aria-pressed="true"]');
  assert.equal(await page.locator('article:not([data-subject="physics"]):visible').count(), 0);
  await page.click('#clear-series');
  await page.fill('#series-search','klein');
  assert.equal(await page.locator('article:visible').count(), 1);
  await page.click('#surprise');
  await page.waitForURL(origin+'/lattice#surfaces');
  assert.deepEqual(errors, []);
  await page.close();
  const plain = await browser.newPage({javaScriptEnabled:false, viewport:{width:390,height:720}});
  await plain.goto(url);
  assert.equal(await plain.locator('article h3 a:visible').count(), entries.length + comparisons.length);
  assert.equal(await plain.locator('#surprise:visible').count(), 0);
  await plain.close();
  console.log('Shelf, topics, search, shuffle, no-script links and both themes passed');
  return follow.map(path => [path, followUp]);
}

(async () => {
  const browser = await chromium.launch({executablePath: process.env.CHROME_BIN || undefined, headless:true});
  let failures = 0;
  try {
    const related = await checkShelf(browser);
    const destinations = [...tests, ...comparisonTests, ...related];
    const context = await browser.newContext({viewport:{width:1200,height:850}, reducedMotion:'reduce', serviceWorkers:'block'});
    await context.route('**/*', route => {
      const req = route.request();
      if (new URL(req.url()).origin !== origin || req.method() !== 'GET') return route.abort();
      return route.continue();
    });
    context.setDefaultTimeout(7000);
    for (const [path, test] of destinations) {
      const page = await context.newPage();
      const errors = [];
      page.on('pageerror', e => errors.push(String(e)));
      try {
        const url = new URL(path, origin);
        const response = await page.goto(url.href, {waitUntil:'load', timeout:20000});
        assert.equal(response.status(), 200);
        assert.equal(page.url(),url.href);
        if (url.hash) await page.locator(url.hash).waitFor();
        await test(page);
        assert.deepEqual(errors, []);
        console.log('OK', path);
      } catch (e) {
        console.error('FAIL', path, String(e).slice(0,480), errors.slice(0,2));
        failures++;
      } finally { await page.close(); }
    }
    console.log(destinations.length - failures, 'of', destinations.length, 'passed');
  } finally { await browser.close(); }
  if (failures) process.exitCode = 1;
})().catch(e => {console.error(e); process.exitCode = 1;});
