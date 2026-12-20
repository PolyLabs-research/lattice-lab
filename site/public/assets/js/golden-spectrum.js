// Model frequencies from the two cone representatives. Only phase is measured
// (GS2, lucas.csv, observed_phase at the known midpoint, rounded to 0.001°).
(() => {
  const pairs = {
    29:  { k: 5,  n: 1, phase: 178.409 },
    199: { k: 13, n: 3, phase: 179.814 },
    521: { k: 21, n: 5, phase: 179.997 },
  };
  const phi = (1 + Math.sqrt(5)) / 2;
  function frequency(k, n) {
    const a = Math.log(k + n * phi) / Math.log(phi);
    return Math.abs(a - Math.round(a));
  }
  const byId = name => document.getElementById('beat-' + name);
  const buttons = byId('controls').querySelectorAll('button');
  const slider = byId('time');
  const wave = t => Math.sin(Math.PI * t);
  const x = t => 20 + 300 * t;
  const y = t => 102 - 88 * wave(t);
  byId('line').setAttribute('d', Array.from({ length: 201 }, (_, i) =>
    (i ? 'L' : 'M') + x(i / 100) + ' ' + y(i / 100).toFixed(3)).join(' '));

  let period;
  function move() {
    const t = Number(slider.value) / 100;
    byId('dot').setAttribute('cx', x(t));
    byId('dot').setAttribute('cy', y(t));
    for (const key of ['x1', 'x2']) byId('rule').setAttribute(key, x(t));
    const strength = Math.round(1000 * wave(t)) / 1000;
    const value = 'Observation ≈ ' + Math.round(period * t).toLocaleString('en-GB')
      + ' · Signed strength ' + strength.toFixed(3);
    byId('value').textContent = value;
    slider.setAttribute('aria-valuetext', value);
  }
  function choose(key) {
    const { k, n, phase } = pairs[key];
    const [lo, hi] = [frequency(k, n), frequency(k, k - n)].sort((a, b) => a - b);
    period = 1 / (hi - lo);
    byId('lo').textContent = lo.toFixed(9);
    byId('hi').textContent = hi.toFixed(9);
    byId('length').textContent = period.toLocaleString('en-GB', { maximumFractionDigits: 2 });
    byId('middle').textContent = Math.round(period).toLocaleString('en-GB');
    byId('end').textContent = Math.round(2 * period).toLocaleString('en-GB');
    byId('phase').textContent = phase.toFixed(3) + '°';
    for (const button of buttons) button.setAttribute('aria-pressed', button.dataset.p === key);
    move();
  }
  for (const button of buttons) button.addEventListener('click', () => choose(button.dataset.p));
  slider.addEventListener('input', move);
  choose('521');
  byId('controls').hidden = false;
})();
