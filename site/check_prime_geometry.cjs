// Check the written cycles in SHORT-RETURNS.md against the live pair controls.
'use strict';
const assert = require('node:assert/strict');
const {chromium} = require('playwright');
const origin = new URL(process.argv[2] || 'http://127.0.0.1:8000').origin;
const paths = [
  {low: [3, 11, 29, 41, 71], steps: ['10101', '01010']},
  {low: [5, 11, 29, 41, 71], steps: ['00101', '00010', '10001', '01000', '10100', '01010']}
];

function expected(path, turn) {
  const bits = [...path.steps[turn % path.steps.length]].map(Number);
  const terms = path.low.map((x, i) => x + 2 * bits[i]);
  const spare = 161 - terms.reduce((x, y) => x + y);
  assert.ok(spare === 0 || spare === 2);
  return {
    circles: terms.map(String).concat(spare ? '+2' : '–'),
    filled: bits.concat(spare / 2).join(''),
    sum: terms.concat(spare ? [2] : []).join(' + ') + ' = 161'
  };
}

async function check(page, turn) {
  assert.equal(await page.textContent('#pg-step'), 'Turn ' + turn + ' of 6');
  const shown = await page.locator('.pg-ring').evaluateAll(rings => rings.map(ring => ({
    circles: [...ring.querySelectorAll('.pg-num')].map(node => node.textContent),
    filled: [...ring.querySelectorAll('.pg-position')].map(node => Number(node.classList.contains('pg-high'))).join(''),
    sum: ring.querySelector('.pg-sum').textContent
  })));
  assert.deepEqual(shown, paths.map(path => expected(path, turn)));
  assert.ok(await page.evaluate(() => document.documentElement.scrollWidth <= innerWidth + 1));
}

async function main() {
  const browser = await chromium.launch();
  try {
    for (const width of [390, 1240]) {
      const page = await browser.newPage({viewport: {width, height: 900}});
      const errors = [];
      page.on('pageerror', e => errors.push(e.message));
      await page.goto(origin + '/prime-geometry');
      await check(page, 0);
      for (let i = 1; i <= 6; ++i) {
        await page.click('#pg-next');
        await check(page, i);
      }
      assert.ok(await page.isDisabled('#pg-next'));
      await page.click('#pg-prev');
      await check(page, 5);
      await page.click('#pg-reset');
      await check(page, 0);
      await page.click('#alternating');
      assert.ok((await page.textContent('#sum')).endsWith('= 163'));
      await page.click('#blocked');
      assert.ok((await page.textContent('#sum')).endsWith('= 161'));
      assert.deepEqual(errors, []);
      await page.close();
      console.log(width, 'px passed both return paths and the original walk');
    }
  } finally {
    await browser.close();
  }
}
main().catch(error => { console.error(error); process.exitCode = 1; });
