// Check the walks, period surveys and winning partitions in the browser.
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

// Rebuild families from column heights, independently of the closed forms.
// Each alignment divides the raw product by one common factor.
function familyPeriod(n, columns) {
  function gcd(a, b) {
    while (b) [a, b] = [b, a % b];
    return a;
  }
  let width = n;
  const layers = columns.map((height, i) => {
    width -= 2 * height - 1;
    return {width, marks: height - (columns[i + 1] || 0)};
  });
  let visits = 1, peaks = 0, divisor = 1;
  for (const {width, marks} of layers.reverse()) {
    const factor = marks ? gcd(visits, width) : 1;
    const copies = marks ? width / factor : 1;
    divisor *= factor;
    peaks = copies * peaks + (visits / factor) * marks;
    visits = copies * visits + 2 * peaks;
  }
  const stride = gcd(visits, n);
  return {turns: visits / stride, divisor: divisor * stride};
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
    const cubic = familyPeriod(n, [3, 2, 1]).turns;
    const quadratic = familyPeriod(n, [2, 1, 1, 1, 1]).turns;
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

function sevenRow(n) {
  const a = familyPeriod(n, [3, 2, 1, 1]);
  const b = familyPeriod(n, [4, 2, 1]);
  assert.notEqual(a.turns, b.turns);
  const winner = a.turns > b.turns ? a : b;
  return [n.toLocaleString('en-GB'), winner === a ? '4 + 2 + 1' : '3 + 2 + 1 + 1',
    winner.divisor.toLocaleString('en-GB'), winner.turns.toLocaleString('en-GB')];
}

// Keep all 2,200 input events in the page to avoid a round trip per width.
function readSeven(scan) {
  const input = document.getElementById('pg-seven-n');
  const rows = () => [...document.querySelectorAll('#pg-seven .pg-seven-row')].map(row =>
    ['width', 'name', 'divisor', 'turns'].map(key => row.querySelector('.pg-seven-' + key).textContent.trim()));
  if (!scan) return rows();
  return Array.from({length: 2200}, (_, i) => {
    input.value = i + 21;
    input.dispatchEvent(new Event('input'));
    return rows();
  });
}

async function checkSeven(page) {
  const input = page.locator('#pg-seven-n');
  assert.deepEqual(await input.evaluate(s => [s.min, s.max, s.value]), ['21', '2220', '44']);
  const expected = n => [n, n + 1100, n + 2200].map(sevenRow);
  assert.deepEqual(await page.evaluate(readSeven, false), expected(44));
  const states = await page.evaluate(readSeven, true);
  for (const [i, shown] of states.entries()) {
    assert.deepEqual(shown, expected(i + 21), 'Seven twos starting at ' + (i + 21) + ' pairs');
  }
  for (const n of [2220, 110, 35, 44]) {
    if (n !== 2220) await page.click('#pg-seven [data-seven="' + n + '"]');
    assert.equal(await input.inputValue(), String(n));
    assert.deepEqual(await page.evaluate(readSeven, false), expected(n));
    assert.ok(await page.evaluate(() => document.documentElement.scrollWidth <= innerWidth + 1));
  }
}

async function checkSurvey(page) {
  const data = require('node:fs').readFileSync(__dirname + '/public/assets/prime-geometry/survey-190.csv', 'utf8');
  const rows = data.trim().split(/\r?\n/).slice(1).map(row => row.split(','));
  const actual = await page.evaluate(() => {
    const slider = document.querySelector('#pg-budget');
    const text = id => document.querySelector('#pg-' + id).textContent.replaceAll(',', '');
    return Array.from({length: 190}, (_, i) => {
      slider.value = i+1;
      slider.dispatchEvent(new Event('input'));
      return [text('budget-label'), text('candidates'), text('joint'), text('winning'), text('outcome'), text('geometry'),
        document.querySelector('#pg-win-count').textContent.trim(), text('win-detail').trim(),
        document.querySelector('#pg-map [aria-pressed=true]').textContent, document.documentElement.scrollWidth <= innerWidth+1];
    });
  });
  assert.equal(rows.length, 190);
  rows.forEach(([n, count, joint, period, removed], i) => {
    assert.equal(BigInt(period)*BigInt(removed), BigInt(joint));
    let k = 1;
    while ((k+1)*(k+2)/2 <= Number(n)) ++k;
    const base = k*(k+1)/2, r = Number(n)-base;
    const overlap = k-r;
    const geometry = !r ? "Staircase height " + k + ". One centre." :
      "Height " + k + " · " + base + " + " + r + " = " + n + ". Neighbouring centres share " +
      overlap + (overlap === 1 ? " position." : " positions.");
    const losses = n === '5' ? 2 : n === '9' ? 1 : 0;
    const winners = (count-losses).toLocaleString('en-GB') + ' of ' + Number(count).toLocaleString('en-GB') + ' can win';
    const detail = actual[i][7];
    assert.ok(detail.length > 0, 'Missing explanation at budget ' + n);
    if (['2','5','9'].includes(n)) assert.match(detail, /tie|equal/i);
    assert.deepEqual(actual[i], [n, n + (n === '1' ? ' two' : ' twos') + ' · ' + count +
      (count === '1' ? ' candidate' : ' candidates'), joint, period,
      removed === '1' ? 'Full period' : 'Shorter by a factor of ' + removed, geometry, winners, detail, n, true]);
  });
  await page.click('[data-example="187"]');
  assert.ok(await page.locator('#pg-combined').isHidden());
  assert.match(await page.textContent('#pg-period-caption'), /^Both periods/);
  assert.equal(await page.locator('#pg-map [data-kind=short]').count(), 3);
  if (await page.locator('#pg-map').isVisible()) {
    await page.locator('#pg-map button').nth(25).click();
    await page.keyboard.press('ArrowRight');
    assert.equal(await page.inputValue('#pg-budget'), '27');
  }
  assert.equal(await page.locator('#pg-map [data-kind=extra]').count(), 16);
  assert.equal(await page.locator('#pg-budget').getAttribute('max'), '190');
  for (const n of [187, 25, 10, 26, 27, 9]) {
    await page.click('[data-example="' + n + '"]');
    assert.equal(await page.inputValue('#pg-budget'), String(n));
  }
}

async function checkHalf(page) {
  const rows = require('node:fs').readFileSync(__dirname + '/public/assets/prime-geometry/half.csv', 'utf8')
    .trim().split('\n').slice(1).map(line => line.split(',').map(Number));
  assert.equal(rows.length, 702);
  const states = await page.evaluate(() => {
    const get = id => document.getElementById('pg-half-' + id);
    const slider = get('budget');
    return Array.from({length: Number(slider.max)}, (_, i) => {
      slider.value = String(i+1);
      slider.dispatchEvent(new Event('input'));
      return [get('label').textContent, get('run').textContent, get('kept').textContent,
        get('track').children.length, get('track').querySelectorAll('.pg-needed').length,
        get('summary').textContent];
    });
  });
  assert.equal(states.length, rows.length);
  const count = n => n.toLocaleString('en-GB');
  rows.forEach(([n,k,r,cutoff,total,dropped], i) => {
    assert.equal(n, i+1);
    assert.equal(n, k*(k+1)/2+r);
    assert.equal(cutoff, Math.floor((k+1)/2));
    assert.deepEqual(states[i], [String(n), cutoff+' of '+(k+1)+' positions',
      count(total-dropped)+' of '+count(total), k+1, cutoff,
      (dropped ? count(dropped)+' set aside.' : 'All qualify.')+' Combined period unchanged.']);
  });
  for (const n of [19,65,187,702,64]) {
    const button = page.locator('[data-half-budget="'+n+'"]');
    await button.click();
    assert.equal(await button.getAttribute('aria-pressed'), 'true');
    assert.equal(await page.inputValue('#pg-half-budget'), String(n));
    assert.ok(await page.evaluate(() => document.documentElement.scrollWidth <= innerWidth+1));
  }
}

// Rebuild each partition from the staircase and derive offsets from the
// part sizes. The omission products give the gcd without a period table.
function divisorData(n, sizes, repeat) {
  const parts = sizes.concat(repeat);
  sizes = sizes.concat(0);
  const factors = sizes.map(s => n - BigInt(2*parts.reduce((sum, x) => sum + Math.min(s,x), 0) - s));
  const product = factors.reduce((acc, x) => acc*x, 1n);
  let divisor = product / factors[0];
  for (let i = 0; i < sizes.length-1; ++i) {
    let other = BigInt(sizes[i]-sizes[i+1]) * product / (factors[i]*factors[i+1]);
    while (other) [divisor, other] = [other, divisor % other];
  }
  return {factors, divisor};
}

function mixedRow(a) {
  const n = 149826367704096962041731198043184299807584366365337674n;
  const sizes = Array.from({length: 18}, (_, i) => 18-i + Number(i < a));
  const {factors, divisor} = divisorData(n, sizes, 18-a);
  const hits = p => String(factors.filter(x => x % p === 0n).length);
  return [divisor.toLocaleString('en-GB'), hits(11n), hits(23n)];
}

async function checkMixed(page) {
  const slider = page.locator('#pg-split');
  assert.deepEqual(await slider.evaluate(s => [s.min, s.max, s.value]), ['1', '17', '9']);
  const states = await slider.evaluate(s => {
    const read = () => ['pg-split-divisor', 'pg-hit-11', 'pg-hit-23']
      .map(id => document.getElementById(id).textContent.trim());
    const initial = read();
    const values = Array.from({length: 17}, (_, i) => {
      s.value = String(i+1);
      s.dispatchEvent(new Event('input'));
      return [...read(), document.documentElement.scrollWidth <= innerWidth+1];
    });
    return {initial, values};
  });
  assert.deepEqual(states.initial, ['92,160', '1', '1']);
  states.values.forEach((shown, i) => assert.deepEqual(shown, [...mixedRow(i+1), true], 'Raise ' + (i+1)));
}

async function checkDouble(page) {
  const n = 2320723323423534803333591786517719908334n;
  assert.equal(await page.textContent('#pg-double-width'), String(n));
  assert.equal(n % 35n, 19n);
  const rows = [];
  for (let a = 1; a <= 10; ++a) {
    for (let b = a; a+b < 21; ++b) {
      const d = 21-a-b;
      const sizes = Array.from({length:21}, (_, i) => 21-i + Number(i < a) + Number(i < b));
      const {divisor} = divisorData(n, sizes, d);
      const factor = (divisor % 5n ? 1 : 5) * (divisor % 7n ? 1 : 7);
      rows.push({a, b, d, divisor, factor});
    }
  }
  rows.sort((x,y) => x.divisor > y.divisor ? 1 : x.divisor < y.divisor ? -1 : 0);
  assert.equal(rows.length, 100);
  assert.deepEqual(rows.slice(0,2).map(r => r.divisor), [4096n, 140800n]);
  const grid = page.locator('#pg-double-grid');
  const cells = grid.locator('button');
  assert.equal(await cells.count(), 100);
  assert.equal(await page.textContent('#pg-double-count'), '100 of 100 kept');
  const actual = await cells.evaluateAll(buttons => buttons.map(button => {
    button.click();
    return ['a','b','d','value'].map(id => document.getElementById('pg-double-' + id).textContent)
      .concat(button.dataset.factor, button.getAttribute('aria-pressed'));
  }));
  assert.deepEqual(actual, rows.map(({a,b,d,divisor,factor}) => [
    String(a), String(b), String(d), divisor.toLocaleString('en-GB'), String(factor), 'true'
  ]));
  for (const [test, count] of [[5,9],[7,26],[35,1],[1,100]]) {
    const filter = page.locator('#pg-double-demo [data-avoid="' + test + '"]');
    await filter.click();
    assert.equal(await filter.getAttribute('aria-pressed'), 'true');
    assert.equal(await page.textContent('#pg-double-count'), count + ' of 100 kept');
    const visible = await cells.evaluateAll(buttons => buttons.map(b => b.textContent));
    const symbols = {1:'★', 5:'●', 7:'◆', 35:'■'};
    assert.deepEqual(visible, rows.map(({factor}) =>
      [5,7].some(p => test % p === 0 && factor % p === 0) ? '×' : symbols[factor]));
    if (test === 35) {
      assert.equal(await page.textContent('#pg-double-value'), '4,096');
      await cells.nth(1).click();
      assert.match(await page.textContent('#pg-double-reason'), /^Excluded/);
      await cells.first().click();
      assert.match(await page.textContent('#pg-double-reason'), /^Kept/);
    }
    assert.ok(await page.evaluate(() => document.documentElement.scrollWidth <= innerWidth+1));
  }
  await cells.first().focus();
  for (const [key,i] of [['ArrowRight',1],['ArrowDown',11],['ArrowLeft',10],
                         ['ArrowUp',0],['End',99],['Home',0]]) {
    await page.keyboard.press(key);
    assert.equal(await cells.nth(i).getAttribute('aria-pressed'), 'true');
    assert.ok(await cells.nth(i).evaluate(b => b === document.activeElement));
    assert.equal(await grid.locator('button[tabindex="0"]').count(), 1);
  }
  const summary = page.locator('#pg-double summary');
  await summary.click();
  assert.ok(await page.locator('#pg-double-width').isVisible());
  assert.ok(await page.evaluate(() => document.documentElement.scrollWidth <= innerWidth+1));
  await summary.click();
}

async function checkPaired(page) {
  const grid = page.locator('#pg-paired-grid');
  const cells = grid.locator('button');
  const left = () => page.textContent('#pg-paired-left');
  const hint = () => page.textContent('#pg-paired-hint');
  const selected = () => cells.evaluateAll(buttons => buttons.flatMap((b, i) =>
    b.getAttribute('aria-pressed') === 'true' ? [i] : []));
  const expect = async (positions, remaining) => {
    assert.deepEqual(await selected(), positions);
    assert.equal(await page.textContent('#pg-paired-count'), String(positions.length));
    assert.equal(await left(), remaining);
  };
  // Independently enumerated with periods.contenders(230) and square_core.build.
  const offsets = [438,437,434,429,415,406,384,371,356,339,320,299,276,251,224,193,160,123,84,43];
  const matches = [3544,2438,1522,1014,989,694,1469,1595,1679,1721,1860,1818,1873,1886,1954,1982,2382,2588,3093,3544];
  assert.deepEqual(await cells.locator('strong').allTextContents(), offsets.map(String));
  await expect([3,4,6,15], '4');
  assert.match(await hint(), /Row 5/);
  await page.click('#pg-paired-clear');
  await expect([], '24,841');
  const actual = await cells.evaluateAll(buttons => buttons.map(b => {
    b.click();
    const n = document.getElementById('pg-paired-left').textContent;
    b.click();
    return Number(n.replaceAll(',', ''));
  }));
  assert.deepEqual(actual, matches);
  await page.click('#pg-paired-four');
  await cells.nth(16).click();
  await expect([3,4,6,15,16], '4');
  await page.keyboard.press('Space');
  await expect([3,4,6,15], '4');
  await page.keyboard.press('End');
  assert.ok(await cells.nth(19).evaluate(b => document.activeElement === b));
  await page.keyboard.press('Enter');
  await expect([3,4,6,15,19], '0');
  assert.match(await hint(), /minimum/);
  await cells.nth(3).click();
  assert.match(await hint(), /Row 1/);
  await page.click('#pg-paired-five');
  await expect([3,4,6,15,19], '0');
  assert.ok(await page.evaluate(() => document.documentElement.scrollWidth <= innerWidth+1));
  await page.click('#pg-paired-four');
}

// Check each displayed prime by trial division, comparing the continuous
// interval lengths with the integer memberships at both weights.
async function checkFirstPair(page) {
  await page.locator('#pg-first-demo').waitFor();
  assert.equal(await page.textContent('#pg-first-error'), '−3.733');
  await page.click('#pg-first [data-root="4"]');
  assert.equal(await page.textContent('#pg-left-list'), 'No primes');
  assert.equal(await page.textContent('#pg-right-list'), '5');
  for (const weight of [1, 2]) {
    await page.click(weight === 1 ? '#pg-equal' : '#pg-twice');
    const cases = await page.evaluate(() => {
      const byId = id => document.getElementById(id);
      const slider = byId('pg-first-m');
      return Array.from({length:99}, (_, i) => {
        slider.value = i+2;
        slider.dispatchEvent(new Event('input'));
        return ['pg-left-list','pg-right-list','pg-first-sum','pg-first-main','pg-first-error']
          .map(id => byId(id).textContent);
      });
    });
    for (const [i, actual] of cases.entries()) {
      const n = (i + 2) ** 2;
      const left = [], right = [];
      for (let p = 2; 3*p <= n; p++) {
        if (5*p <= n) continue;
        let divisor = 2;
        while (divisor * divisor <= p && p % divisor !== 0) divisor++;
        if (divisor * divisor > p) (4*p <= n ? left : right).push(p);
      }
      const logs = ps => ps.reduce((sum, p) => sum + Math.log(p), 0);
      const sum = weight * logs(left) - logs(right);
      const base = n * (weight/20 - 1/12);
      assert.deepEqual(actual.slice(0, 2), [left,right].map(ps => ps.join('  ') || 'No primes'));
      for (const [j, value] of [sum, base, sum-base].entries())
        assert.ok(Math.abs(value - Number(actual[j+2].replace('−','-'))) < .000501, [weight,i,j]);
    }
    assert.ok(await page.evaluate(() => document.documentElement.scrollWidth <= innerWidth + 1));
  }
  await page.click('#pg-first [data-root="12"]');
  await page.locator('[aria-labelledby="staircase"] summary').click();
}

// All demo heights have K = 34 and use bands below 840.
function comparisonData() {
  // Build the weights by stretched masks, independently of the page's interval sums.
  const f = Math.floor, mask = q => 3*(f(q/4)%2)-2*(f(q/5)%2)-f(q/3)%2;
  const a = [0,1];
  for (let d = 2; d <= 34; ++d) {
    a[d] = 0;
    for (let r = 1; r < d; ++r) if (d%r === 0) a[d] -= a[r]*(-1)**(d/r-1);
  }
  const prime = Array(f(1096**2/105)+1).fill(true);
  for (let i = 2; i*i < prime.length; ++i) if (prime[i])
    for (let j = i*i; j < prime.length; j += i) prime[j] = false;
  const weights = Array.from({length:840}, (_, q) =>
    a.slice(1).reduce((v, x, r) => v+x*mask(f(q/(r+1))), 0));
  return {prime, weights};
}

async function checkNeighbours(page) {
  await page.locator('#pg-neighbour-demo').waitFor();
  await page.click('[data-terms="99"]');
  assert.equal(await page.textContent('#pg-nb-signed'), '2,788.7');
  assert.equal(await page.locator('#pg-neighbour-bars line[opacity="1"]').count(), 99);
  await page.click('[data-terms="1"]');
  assert.equal(await page.textContent('#pg-neighbour-label'), '1');
  const shown = await page.evaluate(() => {
    const input = document.getElementById('pg-neighbour-count');
    return Array.from({length:209}, (_, i) => {
      input.value = i+1;
      input.dispatchEvent(new Event('input'));
      return ['pg-nb-gross','pg-nb-signed','pg-nb-last']
        .map(id => Number(document.getElementById(id).textContent.replace('−','-').replaceAll(',','')));
    });
  });
  const f = Math.floor, {prime, weights} = comparisonData();
  const bands = Array.from({length:210}, (_, i) => {
    const q = i+210, b = f(602**2/q), l = f(602**2/(q+1));
    let sum = 0;
    for (let j = l+1; j <= b; ++j) if (prime[j]) sum += Math.log(j);
    return {d:sum/(b-l), w:weights[q], size:b-l};
  });
  let prefix = 0, net = 0, gross = 0;
  for (const [i, actual] of shown.entries()) {
    prefix += (bands[i].w + 1711/863)*bands[i].size;
    const jump = prefix*(bands[i].d - bands[i+1].d);
    net += jump;
    gross += Math.abs(jump);
    [gross,net,jump].forEach((x,j) => assert.ok(Math.abs(x-actual[j]) < .050001, [i,j,x,actual[j]]));
  }
  await page.click('[data-terms="209"]');
  assert.equal(await page.textContent('#pg-nb-signed'), '3,586.7');
  assert.ok(await page.evaluate(() => document.documentElement.scrollWidth <= innerWidth + 1));
  await page.locator('[aria-labelledby="interval-overlap"] summary').click();
  await page.locator('#pg-neighbours summary').click();
}

async function checkStretches(page) {
  await page.locator('#pg-stretch-demo').waitFor();
  const slider = page.locator('#pg-stretch-m');
  assert.deepEqual(await slider.evaluate(x => [x.min, x.max, x.value]), ['420','1096','920']);
  assert.equal(await page.textContent('#pg-stretch-local'), '1.435074');
  for (const m of [602,654,920]) {
    await page.click('[data-stretch-m="' + m + '"]');
    assert.equal(await slider.inputValue(), String(m));
  }

  // Reconstruct the costs from a separate prime log table. At each band,
  // charge its incoming and outgoing prefix terms to their own stretches.
  const {prime, weights} = comparisonData();
  const theta = [0, 0];
  for (let i = 2; i < prime.length; ++i)
    theta.push(theta[i-1] + (prime[i] ? Math.log(i) : 0));
  const expected = [];
  for (let m = 420; m <= 1096; ++m) {
    const edge = q => Math.floor(m*m/q);
    const caps = m*Math.log(m);
    const result = {m, separate:0, paired:0};
    for (let a = 105; 2*a <= m; a *= 2) {
      const length = edge(a)-edge(2*a);
      let drift = 0, raw = 0;
      for (let q = a; q < 2*a; ++q) {
        drift += weights[q]*(edge(q)-edge(q+1));
        raw += weights[q]*(theta[edge(q)]-theta[edge(q+1)]);
      }
      if (a === 105) {
        result.separate = result.paired = Math.abs(raw-drift);
        continue;
      }
      const runs = [];
      let prefix = 0;
      for (let q = a; q < 2*a; ++q) {
        const size = edge(q)-edge(q+1);
        const density = (theta[edge(q)]-theta[edge(q+1)])/size;
        const next = prefix + (weights[q]*length-drift)*size;
        if (prefix) runs[runs.length-1] -= prefix*density/length;
        if (next) {
          if (Math.sign(next) !== Math.sign(prefix)) runs.push(0);
          runs[runs.length-1] += next*density/length;
          if (a === 210 && next < 0 && !result.split) result.split = q;
        }
        prefix = next;
      }
      assert.equal(prefix, 0);
      const separate = runs.reduce((s, x) => s+Math.abs(x), 0);
      let paired = 0;
      for (let i = 0; i < runs.length; i += 2) paired += Math.abs(runs[i]+(runs[i+1] ?? 0));
      if (a === 210) {
        assert.equal(runs.length, 2);
        result.local = {separate:separate/caps, paired:paired/caps};
      }
      result.separate += separate;
      result.paired += paired;
    }
    for (const mode of ['separate','paired']) result[mode] /= caps*Math.log(m);
    expected.push(result);
  }

  for (const mode of ['separate', 'paired']) {
    await page.click('[data-stretch-mode="' + mode + '"]');
    const rows = await slider.evaluate(input => {
      const read = name => document.getElementById('pg-stretch-' + name).textContent;
      return Array.from({length:677}, (_, i) => {
        input.value = i+420;
        input.dispatchEvent(new Event('input'));
        return {m:Number(input.value), split:Number(read('split')), local:read('local'), total:read('total')};
      });
    });
    for (const [i, row] of rows.entries()) {
      const want = expected[i];
      assert.deepEqual([row.m, row.split, row.local, row.total],
        [want.m, want.split, want.local[mode].toFixed(6), want[mode].toFixed(6)], mode+' at '+want.m);
    }
    assert.deepEqual(rows.filter(r => r.split === 310).map(r => r.m), [423,427,437,451]);
    assert.deepEqual(rows.filter(r => Number(r.local) > 1).map(r => r.m),
      mode === 'paired' ? [] : [647,648,649,652,654,656,660,918,919,920,921,922]);
    const peak = k => rows.reduce((x, y) => Number(y[k]) > Number(x[k]) ? y : x).m;
    assert.equal(peak('local'), mode === 'paired' ? 602 : 920);
    assert.equal(peak('total'), mode === 'paired' ? 852 : 920);
    assert.ok(await page.evaluate(() => document.documentElement.scrollWidth <= innerWidth + 1));
  }
  await page.click('[data-stretch-m="920"]');
  await page.click('[data-stretch-mode="separate"]');
  if (!await page.locator('#pg-stretch-figures').evaluate(x => x.open))
    await page.locator('#pg-stretch-figures summary').click();
}

async function checkShift(page) {
  await page.locator('#pg-shift-demo').waitFor();
  assert.equal(await page.locator('#pg-shift-bars rect').count(), 59);
  assert.equal(await page.locator('#pg-shift-bars .pg-shift-prime').count(), 4);
  for (const n of [17, 18, 59]) {
    await page.click('[data-shift-count="' + n + '"]');
    assert.equal(await page.inputValue('#pg-shift-count'), String(n));
  }
  const states = await page.evaluate(() => Array.from({length: 59}, (_, i) => {
    const el = id => document.getElementById('pg-shift-' + id);
    el('count').value = i + 1;
    el('count').dispatchEvent(new Event('input'));
    return ['signed', 'absolute', 'label', 'current'].map(name => el(name).textContent)
      .concat(el('bars').querySelectorAll('rect[opacity="1"]').length);
  }));
  const fmt = x => x.toFixed(2).replace('-', '−');
  let added = 0, size = 0;
  states.forEach(([signed, absolute, label, current, bars], i) => {
    const j = 21194 + i;
    const prime = [21211, 21221, 21227, 21247].includes(j);
    const step = (prime ? 4*Math.log(j) : 0) - 4;
    added += step;
    size += Math.abs(step);
    assert.equal(bars, i+1);
    assert.equal(label, String(i+1));
    assert.ok(current.includes(j.toLocaleString('en-GB')) && current.includes(prime ? 'prime' : 'composite'));
    assert.equal(signed, fmt(added));
    assert.equal(absolute, fmt(size));
  });
  assert.deepEqual(states[58].slice(0, 2), ['−76.59', '363.41']);
  const image = page.locator('#pg-shift-picture img');
  await image.evaluate(img => { img.loading = 'eager'; return img.decode(); });
  assert.ok(await image.evaluate(img => img.naturalWidth && img.alt.trim()));
}

async function checkEndpoints(page) {
  await page.locator('#pg-endpoint-demo').waitFor();
  const csv = require('node:fs').readFileSync(__dirname + '/public/assets/prime-geometry/class-endpoint.csv', 'utf8');
  const rows = csv.trim().split('\n').slice(1).map(line => line.split(','));
  for (const [m, count] of [['69694507', 6411], ['87931248', 7381]]) {
    const sample = rows.filter(row => row[0] === m);
    assert.equal(sample.length, count);
    await page.click('[data-endpoint-m="' + m + '"]');
    assert.equal(await page.textContent('#pg-endpoint-width'), '131,072');
    await page.click('#pg-endpoint-largest');
    assert.equal(await page.textContent('#pg-endpoint-width'), '98,304');
    const shown = await page.evaluate(() => {
      const el = id => document.getElementById('pg-endpoint-' + id);
      const index = el('index');
      return Array.from({length:Number(index.max)}, (_, i) => {
        index.value = i+1;
        index.dispatchEvent(new Event('input'));
        return [Number(el('width').textContent.replaceAll(',', '')), el('class').textContent,
          ...['end', 'alt', 'total'].map(id => parseFloat(el(id).textContent.replace('−', '-')))];
      });
    });
    assert.equal(shown.length, count);
    const unit = 4e7 * Number(m) * Math.log(Number(m)) ** 2;
    sample.forEach((row, i) => {
      const [u, group, endpoint, alt, total] = shown[i];
      const [, width, c, , a, b, d, e, f, g] = row.map(BigInt);
      assert.equal(u, Number(width));
      assert.equal(group, 'Class ' + Math.log2(u & -u));
      assert.ok(Math.abs(endpoint + Number(c*(a+b))/unit) < 0.000051);
      assert.ok(Math.abs(alt - Number(2n*c*(d+e))/unit) < 0.000051);
      assert.ok(Math.abs(total + Number(f+g)/unit) < 0.000051);
    });
    await page.click('#pg-endpoint-single');
    assert.equal(await page.textContent('#pg-endpoint-class'), 'Class 17');
    assert.ok(await page.evaluate(() => document.documentElement.scrollWidth <= innerWidth + 1));
  }
}

async function checkCommon(page) {
  await page.locator('#pg-common-demo').waitFor();
  const csv = require('node:fs').readFileSync(__dirname + '/public/assets/prime-geometry/common-half.csv', 'utf8');
  const rows = csv.trim().split('\n').slice(1).map(line => line.split(','));
  for (const m of ['69694507', '87931248']) {
    const target = Number(m) * Math.log(Number(m)) ** 2;
    const bars = rows.filter(r => r[0] === m).map(([, , ...values]) =>
      -Number(values.map(BigInt).reduce((s, x) => s + x, 0n)) / (4e7 * target));
    assert.equal(bars.length, 18);
    await page.click('[data-common-m="' + m + '"]');
    await page.click('#pg-common-prev');
    assert.equal(await page.inputValue('#pg-common-count'), '17');
    await page.click('#pg-common-first');
    assert.ok(await page.isDisabled('#pg-common-prev'));
    await page.click('#pg-common-next');
    assert.equal(await page.inputValue('#pg-common-count'), '2');
    await page.click('#pg-common-all');
    const values = await page.evaluate(() => {
      const el = id => document.getElementById('pg-common-' + id);
      return Array.from({length:18}, (_, i) => {
        el('count').value = i+1;
        el('count').dispatchEvent(new Event('input'));
        return [el('bars').querySelectorAll('span:not(.excluded)').length,
          ...['value', 'total', 'cost'].map(id => parseFloat(el(id).textContent.replace('−', '-')))];
      });
    });
    let total = 0, cost = 0;
    bars.forEach((v, i) => {
      total += v;
      cost += Math.abs(v);
      const [count, last, signed, bound] = values[i];
      assert.equal(count, i+1);
      assert.ok(Math.abs(last-v) < 0.000051);
      assert.ok(Math.abs(signed-total) < 0.000051);
      assert.ok(Math.abs(bound-cost) < 0.00051);
    });
  }
}

async function checkReversal(page) {
  await page.locator('#pg-rev-demo').waitFor();
  const csv = require('node:fs').readFileSync(__dirname + '/public/assets/prime-geometry/mix-trace.csv', 'utf8');
  const rows = csv.trim().split('\n').slice(1).map(line => line.split(','));
  for (const [m, first, flips] of [['69694507', 3, 67], ['87931248', 1, 55]]) {
    const trace = rows.filter(row => row[0] === m).map(([, , lo, hi]) => Number(BigInt(lo) + BigInt(hi))/2e15);
    assert.equal(trace.length, 4097);
    await page.click('[data-rev-m="' + m + '"]');
    await page.click('#pg-rev-next');
    await page.click('#pg-rev-start');
    assert.equal(await page.inputValue('#pg-rev-shift'), '0');
    assert.match(await page.textContent('#pg-rev-count'), new RegExp(String(flips)));
    await page.click('#pg-rev-flip');
    assert.equal(await page.inputValue('#pg-rev-shift'), String(first));
    await page.click('#pg-rev-prev');
    assert.equal(await page.inputValue('#pg-rev-shift'), String(first-1));
    await page.click('#pg-rev-next');
    assert.equal(await page.inputValue('#pg-rev-shift'), String(first));
    const read = await page.evaluate(() => {
      const el = id => document.getElementById('pg-rev-' + id);
      const indices = [0, 1, 2, 3, 4, 16, 255, 256, 1023, 1943, 1954, 2048, 4095, 4096];
      return indices.map(i => {
        el('shift').value = i;
        el('shift').dispatchEvent(new Event('input'));
        return [i, ...['initial', 'total', 'change'].map(name =>
          parseFloat(el(name).textContent.replace(/,/g, '').replace('−', '-')))];
      });
    });
    for (const [i, start, y, diff] of read) {
      assert.ok(Math.abs(start-trace[0]) < 0.051);
      assert.ok(Math.abs(y-trace[i]) < 0.051, m + ' at shift ' + i + ': ' + y);
      assert.ok(Math.abs(diff-(trace[i]-trace[0])) < 0.051);
    }
    assert.ok(await page.evaluate(() => document.documentElement.scrollWidth <= innerWidth + 1));
  }
}

async function checkNested(page) {
  await page.locator('#pg-nest-demo').waitFor({timeout: 6000});
  const csv = require('node:fs').readFileSync(__dirname + '/public/assets/prime-geometry/nest-costs.csv', 'utf8');
  const [header, ...rows] = csv.trim().split(/\r?\n/);
  const cols = header.split(',');
  assert.equal(rows.length, 12);
  for (const row of rows) {
    const cells = row.split(',');
    const [m, kind, cut] = cells;
    for (const [key, value] of Object.entries({m, kind, cut})) {
      const button = page.locator('[data-nest-' + key + '="' + value + '"]');
      await button.click();
      assert.equal(await button.getAttribute('aria-pressed'), 'true');
    }
    const shown = await page.locator('.pg-nest-plot strong').allTextContents();
    const scale = 100/(Number(m) * Math.log(Number(m))**2 * 1e9);
    for (const [i, key] of ['separate','grouped','depth','terminal'].entries()) {
      for (const end of ['_lo','_hi']) {
        assert.equal(shown[i], (Number(cells[cols.indexOf(key + end)]) * scale).toFixed(2) + '%');
      }
    }
    assert.ok(await page.evaluate(() => document.documentElement.scrollWidth <= innerWidth+1));
  }
}

async function checkFold(page) {
  const slider = page.locator('#pg-fold-d');
  await slider.waitFor();
  assert.deepEqual(await page.locator('#pg-fold-rules span').allTextContents(),
    ['−1 every 22', '−1 every 26', '+1 every 30']);
  await page.click('#pg-fold-toggle');
  assert.equal(await slider.inputValue(), '22');
  assert.equal(await page.locator('#pg-fold-grid strong').nth(10).innerText(), '0');
  await page.click('#pg-fold-toggle');
  assert.equal(await slider.inputValue(), '16');
  // Independent check using all divisors, with no odd/even pairing.
  function mu(n) {
    let v = 1;
    for (let p = 2; p <= n; ++p) {
      if (n % p) continue;
      if (n % (p*p) === 0) return 0;
      n /= p;
      v *= -1;
    }
    return v;
  }
  for (let D = 4; D <= 32; ++D) {
    const cells = await slider.evaluate((el, d) => {
      el.value = d;
      el.dispatchEvent(new Event('input'));
      return [...document.querySelectorAll('#pg-fold-grid strong')]
        .map(c => Number(c.textContent.replace('−','-')));
    }, D);
    const expected = Array.from({length:32}, (_, i) => {
      let v = 0;
      for (let d = 1; d <= D; ++d) if ((2*i+2) % d === 0) v += mu(d);
      return v;
    });
    assert.deepEqual(cells, expected, 'D=' + D);
    assert.ok(await page.evaluate(() => document.documentElement.scrollWidth <= innerWidth+1));
  }
}

async function checkRelease(page) {
  for (const id of ['odd-columns', 'row-cancellation', 'direct-levels', 'repeat-endpoints', 'surviving-class', 'nested-intervals', 'class-endpoints', 'common', 'upper', 'front', 'reversal', 'reversal-rows', 'shift-band', 'shift', 'combined', 'stretches', 'interval-overlap', 'neighbours', 'first-pair', 'first-wave', 'staircase', 'readings', 'cutoff', 'types', 'winners', 'centres', 'mixed', 'double', 'paired']) {
    assert.equal(await page.locator('#' + id).count(), 1);
    assert.ok(await page.locator('#' + id).isVisible(), id);
  }
  for (const name of ['fold-strips', 'row-cancellation', 'direct-levels', 'repeat-endpoints', 'nest-class', 'nest-shells', 'class-endpoint', 'common-shifts', 'upper-pairs', 'front-interval', 'reversal-rows', 'shift-window', 'combined-cut', 'stretch-pairs', 'stretch-total', 'interval-overlap', 'interval-window', 'neighbour-signs', 'first-wave', 'staircase-error', 'strip-pairs', 'dyadic-blocks', 'readings', 'reading-profile', 'cutoff', 'types', 'winners', 'winning', 'centres', 'mixed', 'double', 'paired']) {
    const image = page.locator('img[src$="/prime-geometry/' + name + '.svg"]').first();
    await image.scrollIntoViewIfNeeded();
    await image.evaluate(img => img.decode());
    assert.ok(await image.evaluate(img => img.naturalWidth > 0 && img.alt.trim() && img.offsetWidth > 0), name);
  }
  for (const name of ['prime-geometry-fold.zip', 'direct-scan.csv', 'direct-endpoints.csv', 'row-scan.csv', 'fold-scan.csv', 'fold_odd.csv', 'prime-geometry-nest.zip', 'repeat-endpoints.csv', 'nest-samples.csv', 'nest-costs.csv', 'prime-geometry-class.zip', 'class-endpoint.csv', 'prime-geometry-common.zip', 'common-half.csv', 'common-trace.csv', 'upper-examples.csv', 'upper-spans.csv', 'prime-geometry-reversal.zip', 'front-examples.csv', 'mix-examples.csv', 'mix-trace.csv', 'mix-reversals.svg', 'reversal-examples.csv', 'prime-geometry-shift.zip', 'shift-examples.csv', 'combined-scan.csv', 'prime-geometry-stretches.zip', 'stretch-peaks.csv', 'stretch-exceptions.csv', 'prime-geometry-neighbours.zip', 'neighbour-peak.svg', 'neighbour-peaks.csv', 'neighbour-signs.csv', 'neighbour-examples.csv', 'prime-geometry-first-pair.zip', 'first-intervals.svg', 'first-pair.csv', 'dyadic-blocks.csv', 'reading-height.svg', 'repeat-windows.svg', 'prime-geometry-paired.zip', 'paired-widths.txt', 'prime-geometry-double.zip', 'double-widths.txt', 'prime-geometry-mixed.zip']) {
    const link = page.locator('a[href$="/prime-geometry/' + name + '"]').first();
    const response = await page.request.get(await link.evaluate(a => a.href));
    assert.equal(response.status(), 200);
    const expected = require('node:fs').readFileSync(__dirname + '/public/assets/prime-geometry/' + name);
    assert.ok((await response.body()).equals(expected), name + ' differs from the local copy');
  }

  // Follow the actual explorer link, including the host's clean URL redirect.
  const explorer = page.locator('#winners').locator('xpath=ancestor-or-self::section[1]')
    .locator('a[href*="/prime-geometry/winners-54"]').first();
  await page.goto(await explorer.evaluate(a => a.href));
  assert.equal(await page.locator('#groups input[name=partition]').count(), 300);
  const detail = () => page.evaluate(() => ['width', 'best', 'second', 'turns']
    .map(id => document.getElementById(id).textContent));
  assert.deepEqual(await detail(), ['149 pairs', '12', '16', '31,507,293,997,913,324']);
  await page.click('#compare');
  assert.deepEqual(await detail(), ['109 pairs', '4', '4', '221,389,580,948,332']);
  await page.click('#next');
  assert.deepEqual(await detail(), ['256 pairs', '32', '48', '13,014,696,338,979,739,643']);
  assert.ok(await page.evaluate(() => document.documentElement.scrollWidth <= innerWidth+1));
  const failed = await page.evaluate(() => {
    const inputs = document.querySelectorAll('#groups input[name=partition]');
    const shown = id => document.getElementById(id).textContent.replaceAll(',', '');
    return [...inputs].filter(input => {
      input.dispatchEvent(new Event('change'));
      return !input.checked || shown('width') !== input.value + ' pairs' ||
        BigInt(shown('best')) >= BigInt(shown('second')) || document.querySelector('#check[data-failed]');
    }).map(input => input.value);
  });
  assert.deepEqual(failed, []);
}

async function main() {
  const browser = await chromium.launch();
  try {
    const fallback = await browser.newPage({javaScriptEnabled: false});
    await fallback.goto(origin + '/prime-geometry#first-pair');
    const diagram = fallback.locator('#pg-first-picture img');
    assert.ok(await diagram.isVisible());
    assert.ok(await diagram.evaluate(img => img.naturalWidth > 0 && img.alt.trim()));
    assert.ok(await fallback.locator('#pg-first-demo').isHidden());
    const peak = fallback.locator('#pg-nb-picture img');
    assert.ok(await peak.isVisible());
    assert.ok(await peak.evaluate(img => img.naturalWidth > 0 && img.alt.trim()));
    assert.ok(await fallback.locator('#pg-neighbour-demo').isHidden());
    assert.ok(await fallback.locator('#pg-stretch-demo').isHidden());
    const sum = fallback.locator('img[src$="/stretch-total.svg"]');
    await sum.scrollIntoViewIfNeeded();
    await sum.evaluate(img => img.decode());
    assert.ok(await sum.evaluate(img => img.naturalWidth > 0 && img.alt.trim()));
    assert.ok(await fallback.locator('#pg-shift-demo').isHidden());
    const band = fallback.locator('#pg-shift-picture img');
    await band.scrollIntoViewIfNeeded();
    await band.evaluate(img => img.decode());
    assert.ok(await band.isVisible());
    assert.ok(await fallback.locator('#pg-rev-demo').isHidden());
    const rev = fallback.locator('#pg-rev-picture img');
    await rev.scrollIntoViewIfNeeded();
    await rev.evaluate(img => img.decode());
    assert.ok(await rev.isVisible());
    assert.ok(await fallback.locator('#pg-common-demo').isHidden());
    const common = fallback.locator('#pg-common-picture img');
    await common.scrollIntoViewIfNeeded();
    await common.evaluate(img => img.decode());
    assert.ok(await common.isVisible());
    assert.ok(await fallback.locator('#pg-endpoint-demo').isHidden());
    const endpoint = fallback.locator('#pg-endpoint-picture img');
    await endpoint.scrollIntoViewIfNeeded();
    await endpoint.evaluate(img => img.decode());
    assert.ok(await endpoint.isVisible());
    assert.ok(await fallback.locator('#pg-fold-demo').isHidden());
    assert.ok(await fallback.locator('#pg-nest-demo').isHidden());
    for (const name of ['fold-strips', 'row-cancellation', 'direct-levels', 'repeat-endpoints', 'nest-class', 'nest-shells']) {
      const img = fallback.locator('img[src$="/prime-geometry/' + name + '.svg"]');
      await img.scrollIntoViewIfNeeded();
      await img.evaluate(im => im.decode());
      assert.ok(await img.isVisible());
    }
    await fallback.close();
    for (const width of [390, 1240]) {
      const page = await browser.newPage({viewport: {width, height: 900}});
      const errors = [];
      page.on('pageerror', e => errors.push(e.message));
      await page.goto(origin + '/prime-geometry');
      await checkFirstPair(page);
      await checkNeighbours(page);
      await checkStretches(page);
      await checkShift(page);
      await checkReversal(page);
      await checkCommon(page);
      await checkEndpoints(page);
      await checkNested(page);
      await checkFold(page);
      await checkSurvey(page);
      await checkHalf(page);
      await checkPaired(page);
      await checkDouble(page);
      await checkMixed(page);
      await checkSeven(page);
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
      await checkRelease(page);
      assert.deepEqual(errors, []);
      await page.close();
      console.log(width, 'px passed 928 even column weights, all 12 nested interval comparisons, 13,792 widths, 36 class totals, both sign reversals, all 59 shifted rows, 677 heights with separate and paired stretches, 209 density comparisons, all 99 squares at both weights, 702 cutoffs, 190 periods and winner counts, 20 offsets across 24,841 rivals, 100 two-raise splits, 17 mixed splits, 300 winning partitions, release diagrams, all listed release archives and the widths, 2,200 widths at seven twos, 141 at six twos, 95 turns at 1,301, both rings and the original walk');
    }
  } finally {
    await browser.close();
  }
}
main().catch(error => { console.error(error); process.exitCode = 1; });
