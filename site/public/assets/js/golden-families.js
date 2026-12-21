// GS11 counts live in the accessible table so the chart and text use one dataset.
(() => {
  const get = id => document.getElementById(id);
  const buttons = get('family-chart').querySelectorAll('button');
  const primeCount = 50847534;
  const labels = ['Pair at m', 'First pair at 4m', 'Second pair at 4m'];
  const format = n => n.toLocaleString('en-GB');
  function plot(power) {
    const row = document.querySelector('#family-counts tr[data-exponent="' + power + '"]');
    const [a, b, c, limit] = Array.from(row.querySelectorAll('td'),
      td => Number(td.textContent.replaceAll(',', '')));
    const bars = [a, b, c].map((count, i) => {
      const bar = document.createElement('div');
      const head = document.createElement('div');
      head.className = 'bar-head';
      const name = document.createElement('span');
      name.textContent = labels[i];
      const percent = 100 * count / primeCount;
      const value = document.createElement('span');
      value.textContent = format(count) + ' · ' + percent.toFixed(3) + '%';
      head.append(name, value);
      const track = document.createElement('div');
      track.className = 'bar-track';
      const fill = document.createElement('div');
      fill.style.width = (100 * percent / 12) + '%';
      track.append(fill);
      bar.append(head, track);
      return bar;
    });
    get('family-bars').replaceChildren(...bars);
    get('family-observed').textContent = (2 * a / (b + c)).toFixed(3) + ' ×';
    get('family-limit').textContent = limit + ' ×';
    for (const button of buttons) button.setAttribute('aria-pressed', button.dataset.power === power);
  }
  for (const button of buttons) button.addEventListener('click', () => plot(button.dataset.power));
  plot('3');
  get('family-chart').hidden = false;

  // GS7 and GS8. Calculate the values from the starting coordinates, using exact integers.
  function term(t, r, index) {
    const u = (x, y) => x*x + 5n*x*y + 5n*y*y;
    let a = u(t, r), b = u(2n*t + 5n*r, t + 2n*r);
    for (let i = 0; i < index; i++) [a, b] = [b, 18n*b - a];
    return a;
  }
  const select = get('prime-index');
  function showTerm() {
    const i = Number(select.value);
    const j = 3*i + 2;
    const source = term(3n, 2n, i);
    const target = term(56n, 19n, j);
    const digits = source.toString().length;
    const result = target > source && target % source === 0n;
    const description = digits < 10 ? format(source) : 'a ' + format(digits) + '-digit prime';
    get('term-number').textContent = source.toString();
    get('term-report').textContent = 'Index ' + format(i) + ' gives ' + description + '. '
      + (result ? 'It divides the larger term at index ' + format(j) + ' exactly. Remainder 0.'
                : 'The divisibility check failed.');
  }
  select.addEventListener('change', showTerm);
  showTerm();
  get('term-explorer').hidden = false;
})();
