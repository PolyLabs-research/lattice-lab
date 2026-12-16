// Quantum Geometry v0.1.0. The extra cross-section shows the measurement
// contrast r as the tip of a vector on the positive z axis of a unit sphere.
(() => {
  const get = name => document.getElementById('q-' + name);
  const bits = Array.from({length: 8}, (_, n) => n.toString(2).padStart(3, '0'));
  function select(name, items, value) {
    for (const item of items) get(name).add(new Option(item, item));
    get(name).value = value;
  }
  select('state', bits, '000');
  select('test', bits, '001');
  select('alice', bits.slice(0, 4), '000');
  select('bob', bits.slice(0, 4), '001');
  function fraction(n, d) {
    if (n === 0) return '0';
    if (n === d) return '1';
    if (n < 0) return '−' + fraction(-n, d);
    let a = n, b = d;
    while (b) [a, b] = [b, a % b];
    return (n/a) + '/' + (d/a);
  }
  function element(parent, tag, label, className) {
    const item = document.createElement(tag);
    if (className) item.className = className;
    if (label !== undefined) item.textContent = label;
    parent.append(item);
    return item;
  }
  function shape(tag, attributes, label) {
    const node = document.createElementNS('http://www.w3.org/2000/svg', tag);
    for (const [name, value] of Object.entries(attributes)) node.setAttribute(name, value);
    if (label !== undefined) node.textContent = label;
    get('cube').append(node);
  }
  const coords = bits.map(([i,j,k]) => [42 + 203*i + 125*j, 235 - 52*j - 148*k]);
  function agreements(x, t) {
    return [...x].filter((b, j) => b === t[j]).length;
  }
  function forecast() {
    const x = get('state').value, t = get('test').value;
    const corners = bits.filter(b => [...b].reduce((n, bit) => n + Number(bit), 0) % 2 === Number(get('parity').value));
    const count = agreements(x, t);
    get('cube').replaceChildren();
    get('cube').setAttribute('aria-label', 'Prepared ' + x + ', test ' + t + ', tetrahedron ' + corners.join(', '));
    for (const b of corners) {
      const points = corners.filter(v => v !== b).map(v => coords[parseInt(v, 2)].join(',')).join(' ');
      shape('polygon', {points, fill: 'var(--cell)', 'fill-opacity': 0.08, stroke: 'var(--cell)', 'stroke-opacity': 0.5});
    }
    coords.forEach(([x1,y1], i) => {
      for (const mask of [1,2,4]) if (!(mask & i)) {
        const [x2,y2] = coords[mask | i];
        shape('line', {x1,y1,x2,y2,stroke:'var(--muted)','stroke-width':1.5});
      }
    });
    coords.forEach(([cx,cy], i) => {
      const b = bits[i];
      if (b === t) shape('ellipse', {cx,cy,rx:36,ry:23,fill:'none',stroke:'var(--gold)','stroke-width':3});
      shape('rect', {x:cx-25,y:cy-14,width:50,height:28,rx:6,
        fill:b === x ? 'var(--cell-soft)' : 'var(--panel)',
        stroke:corners.includes(b) ? 'var(--cell)' : 'var(--muted)', 'stroke-width': b === x ? 3 : 1.2});
      shape('text', {x:cx,y:cy+5}, b);
    });
    get('agree').textContent = x + ' and ' + t + ' agree in ' + count + ' of 3 positions. The chance of yes is ' + fraction(count, 3) + '.';
    get('forecasts').replaceChildren();
    for (const corner of corners) {
      const n = agreements(x, corner);
      const row = element(get('forecasts'), 'div', undefined, 'q-bar-row');
      element(row, 'span', corner);
      const track = element(row, 'span', undefined, 'q-track');
      element(track, 'i', undefined, 'q-fill').style.width = 100*n/6 + '%';
      element(row, 'strong', fraction(n, 6));
    }
  }
  function turn(b) { return b[2] + (1-Number(b[1])) + b[0]; }
  function sequence() {
    const t = get('middle').value, mode = get('mode').value;
    const start = turn('000');
    get('middle').disabled = mode === 'skip';
    get('paths').replaceChildren();
    let yes = 0;
    for (let i = 0; i < 3; i++) {
      const match = start[i] === t[i];
      const updated = match ? t : bits[7-parseInt(t, 2)];
      const beforeFinal = turn(mode === 'update' ? updated : start);
      const group = element(get('paths'), 'div');
      element(group, 'small', mode === 'skip' ? 'No test' : 'Bit ' + (i+1));
      element(group, 'b', mode === 'skip' ? '—' : match ? 'Yes' : 'No');
      element(group, 'small', '→ ' + beforeFinal);
      for (const bit of beforeFinal) {
        if (bit === '0') yes++;
        element(group, 'span', bit === '0' ? '✓' : '×', bit === '0' ? '' : 'q-no')
          .setAttribute('aria-label', bit === '0' ? 'Yes' : 'No');
      }
    }
    get('final').textContent = mode === 'skip' ? 'Both turns cancel. The final reply is always yes.' :
      'The final reply is yes on ' + yes + ' of the 9 equally likely paths. Its probability is ' + fraction(yes, 9) + '.';
    get('caption').textContent = mode === 'skip' ?
      'Without a middle reading, all three columns repeat the same final test.' :
      'Each column gives the middle reply and the state after the second turn. The marks show the three possible final replies.';
  }
  function pair() {
    const a = get('alice').value, b = get('bob').value;
    get('grid').replaceChildren();
    let opposite = 0;
    for (let j = 0; j < 3; j++) {
      for (const sign of [1, -1]) {
        const first = sign * (1-2*Number(a[j])), second = -sign * (1-2*Number(b[j]));
        if (first !== second) opposite++;
        const record = element(get('grid'), 'span');
        element(record, 'small', (j+1) + (sign > 0 ? '+' : '−'));
        for (const value of [first,second]) element(record, 'b', value === 1 ? '+' : '−');
      }
    }
    get('pair').textContent = opposite + ' of 6 records give opposite replies. The correlation is ' + fraction(6 - 2*opposite, 6) + '.';
  }
  function bell() {
    const f = Number(get('strength').value)/1000;
    const r = (1-f)/Math.sqrt(3) + f;
    const score = 4/3 + 2*r/Math.sqrt(3);
    const tip = 136 - 120*r;
    get('vector').setAttribute('y2', tip);
    get('tip').setAttribute('cy', tip);
    get('contrast').textContent = (100*r).toFixed(2) + '%';
    get('strength').setAttribute('aria-valuetext', get('contrast').textContent + ' contrast');
    get('score').textContent = score.toFixed(6);
    get('target').style.width = 100*score/3 + '%';
    get('limit').textContent = f === 0 ? 'At the local bound. The face mixture fits.' :
      'The required score exceeds the local bound by ' + (score-2).toFixed(6) + '.';
    get('mix').setAttribute('aria-pressed', f === 0);
    get('sharp').setAttribute('aria-pressed', f === 1);
  }
  for (const name of ['state','test','parity']) get(name).onchange = forecast;
  for (const name of ['mode','middle']) get(name).onchange = sequence;
  for (const name of ['alice','bob']) get(name).onchange = pair;
  get('mix').onclick = () => { get('strength').value = 0; bell(); };
  get('sharp').onclick = () => { get('strength').value = 1000; bell(); };
  get('strength').oninput = bell;
  forecast();
  sequence();
  pair();
  bell();
  document.querySelectorAll('[data-q-live]').forEach(node => {node.hidden = false;});
})();
