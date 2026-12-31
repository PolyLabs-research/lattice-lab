// Check the cycles from SHORT-RETURNS.md, ELIMINATION.md and GROWTH.md in the browser.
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

// Compute each turn as exchanges of actual prime values. Check all 95 slider
// positions, the first match for each start and the jump buttons.
async function checkSpacing(page) {
  const lower = [11, 17, 29, 41, 59, 71, 101, 107, 137, 149, 179, 191, 197];
  const starts = [[2, 5, 6, 9, 10, 12], [3, 5, 6, 9, 10, 12]];
  const shown = await page.evaluate(() => {
    const slider = document.getElementById('pg-time');
    return Array.from({length: 95}, (_, t) => {
      slider.value = t;
      slider.dispatchEvent(new Event('input'));
      return [...document.querySelectorAll('.pg-path')].map(p => [
        p.querySelector('.pg-primes').textContent, p.querySelector('.pg-total').textContent
      ]);
    });
  });
  for (const [i, high] of starts.entries()) {
    const original = lower.map((v, j) => high.includes(j + 1) ? v + 2 : v);
    const primes = original.slice();
    const returns = [];
    for (let t = 0; t <= 94; ++t) {
      const bits = primes.map((v, j) => (v - lower[j]) / 2).join('');
      const spare = (1301 - primes.reduce((a,b) => a + b)) / 2;
      assert.deepEqual(shown[t][i], [bits, primes.concat(Array(spare).fill(2)).join(' + ') + ' = 1301']);
      if (t && primes.every((v, j) => v === original[j])) returns.push(t);
      for (const [j, v] of primes.entries()) {
        if (v > lower[j]) primes[j] -= 2;
        else if (primes.reduce((a, b) => a + b) < 1301) primes[j] += 2;
      }
    }
    assert.deepEqual(returns, i === 0 ? [94] : [47, 94]);
  }
  for (const t of [0, 94, 47]) {
    await page.click('#pg-race [data-turn="' + t + '"]');
    assert.equal(await page.inputValue('#pg-time'), String(t));
    assert.equal(await page.textContent('#pg-time-label'), 'Turn ' + t + ' of 94');
    assert.match(await page.textContent('#pg-compare-result'), [ /^Turn 0\. Both sums/, /^Turn 47\. Only/, /^Turn 94\. Both are back/ ][t / 47]);
  }
}

// Rebuild the two families from their column heights. Find the first aligned
// periods by stepping through multiples, independently of the closed forms.
function familyPeriod(n, columns) {
  let width = n;
  const layers = columns.map((height, i) => {
    width -= 2 * height - 1;
    return {width, marks: height - (columns[i + 1] || 0)};
  });
  let visits = 1, peaks = 0;
  for (const {width, marks} of layers.reverse()) {
    let joint = visits;
    while (marks && joint % width) joint += visits;
    peaks = (joint / visits) * peaks + joint * marks / width;
    visits = joint + 2 * peaks;
  }
  let aligned = visits;
  while (aligned % n) aligned += visits;
  return aligned / n;
}

async function checkGrowth(page) {
  const slider = page.locator('#pg-width');
  assert.deepEqual(await slider.evaluate(s => [s.min, s.max, s.value]), ['10', '150', '73']);
  const plot = page.locator('svg#pg-plot');
  await plot.scrollIntoViewIfNeeded();
  assert.ok(await plot.isVisible());
  assert.ok(await plot.evaluate(svg => svg.getBBox().width > 0 && svg.getBBox().height > 0));
  const states = await slider.evaluate(s => {
    const read = () => ['pg-cubic', 'pg-quadratic', 'pg-longest', 'pg-winner']
      .map(id => document.getElementById(id).textContent.trim());
    const initial = read();
    const values = Array.from({length: 141}, (_, i) => {
      s.value = i + 10;
      s.dispatchEvent(new Event('input'));
      return read();
    });
    return {initial, values};
  });
  assert.deepEqual(states.initial, states.values[73 - 10]);
  for (const [i, shown] of states.values.entries()) {
    const n = i + 10;
    const cubic = familyPeriod(n, [3, 2, 1]);
    const quadratic = familyPeriod(n, [2, 1, 1, 1, 1]);
    const expected = [cubic, quadratic, Math.max(cubic, quadratic)].map(x => x.toLocaleString('en-GB'));
    expected.push(cubic > quadratic ? '3 + 2 + 1' : '5 + 1');
    assert.deepEqual(shown, expected, n + ' pairs');
  }
  for (const n of [72, 73, 144]) {
    await page.click('#pg-growth [data-width="' + n + '"]');
    assert.equal(await slider.inputValue(), String(n));
    assert.equal(await page.textContent('#pg-longest'), states.values[n - 10][2]);
    assert.ok(await page.evaluate(() => document.documentElement.scrollWidth <= innerWidth + 1));
  }
}

async function main() {
  const browser = await chromium.launch();
  try {
    for (const width of [390, 1240]) {
      const page = await browser.newPage({viewport: {width, height: 900}});
      const errors = [];
      page.on('pageerror', e => errors.push(e.message));
      await page.goto(origin + '/prime-geometry');
      await checkGrowth(page);
      await checkSpacing(page);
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
      console.log(width, 'px passed 141 widths at six twos, 95 turns at 1,301, both rings and the original walk');
    }
  } finally {
    await browser.close();
  }
}
main().catch(error => { console.error(error); process.exitCode = 1; });
