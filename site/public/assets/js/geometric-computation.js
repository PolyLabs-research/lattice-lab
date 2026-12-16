// The browser computes the walks from the exchanges used in the public examples.
// PolyLabs-research/geometric-computation v0.1.0, explore.html and METHODS.md.
(() => {
  'use strict';

  // Keep the old section bookmarks usable on both Firebase and .html builds.
  function followQuantumLink() {
    const id = window.location.hash.slice(1);
    const section = document.getElementById('quantum');
    const link = id === 'quantum' ? section.querySelector('h2 a') : document.getElementById(id);
    if (!link || !section.contains(link) || !link.matches('a[href]')) return false;
    window.location.replace(link.href);
    return true;
  }
  if (followQuantumLink()) return;
  window.addEventListener('hashchange', followQuantumLink);

  const el = name => document.getElementById('gc-' + name);
  function svg(parent, tag, attrs, text) {
    const node = document.createElementNS('http://www.w3.org/2000/svg', tag);
    for (const [key, value] of Object.entries(attrs)) node.setAttribute(key, value);
    if (text !== undefined) node.textContent = text;
    parent.append(node);
    return node;
  }

  // A site is encoded by 100*i + j. Build both first returns directly.
  const sites = [];
  for (let i=0; i<=19; i++) for (let j=i; j<=38-i; j++) sites.push(100*i+j);
  function section(n) {
    return new Map(sites.map(site => {
      const counts = Array(n+1).fill(0);
      counts[0]++;
      counts[Math.floor(site/100)]++;
      counts[site%100]++;
      let free = n - Math.floor(site/100) - site%100;
      do {
        for (let i=0; i<n; i++) {
          const delta = Math.min(free, counts[i]) - counts[i+1];
          free -= delta;
          counts[i] -= delta;
          counts[i+1] += delta;
        }
      } while (!counts[0] || n-free>38);
      counts[0]--;
      const pair = counts.flatMap((c,k) => Array(c).fill(k));
      return [site, 100*pair[0]+pair[1]];
    }));
  }
  const invert = map => new Map([...map].map(([a,b]) => [b,a]));
  const black = section(38), back = invert(black);
  const white = new Map([...section(41)].map(([p,q]) => [p,back.get(q)]));
  function orbits(k, bits, reverse) {
    const [s,x,y,z] = bits;
    const d = new Map(sites.map(i => [i,i]));
    function swap(a,b) { d.set(a,b); d.set(b,a); }
    if (k === 2) {
      swap(22,33);
      if (s) swap(3,14);
      if (x) swap(2,24);
    } else {
      swap(3,36);
      [11,22,33].forEach((v,i) => d.set(v,11*(1+(s+(reverse ? 2 : 1)*i)%3)));
      if (x) swap(17,28);
      if (y) swap(12,34);
    }
    if (k===2 ? y : z) swap(4,15);
    const inv = invert(d), seen = new Set(), parts = [];
    for (const start of sites) {
      if (seen.has(start)) continue;
      const part = [];
      let p = start;
      while (!seen.has(p)) {
        seen.add(p);
        part.push(p);
        p = black.get(d.get(white.get(inv.get(p))));
      }
      parts.push(part);
    }
    return parts.sort((a,b) => b.length-a.length);
  }

  const keys = ['s', 'x', 'y', 'z'];
  const cycleColours = ['var(--cell)', 'var(--gold)', 'var(--bad)'];
  const shapes = [
    'm-3.5 0a3.5 3.5 0 1 0 7 0a3.5 3.5 0 1 0-7 0',
    'm-3.4-3.4h6.8v6.8h-6.8z',
    'm0-4.5 4.5 4.5-4.5 4.5-4.5-4.5z'
  ];
  let state = [1, 0, 0, 0];

  function decisionTree(k, active) {
    const tree = el('tree');
    tree.replaceChildren();
    const width = 330 / k;
    for (let j = 0; j < k; j++) {
      const x = 5 + width * (j + 0.5);
      const stroke = j === active ? 'var(--cell)' : 'var(--line)';
      const fill = j === active ? 'var(--cell)' : 'var(--muted)';
      svg(tree, 'path', {d: 'M170 24 V37 H' + x + ' V74', fill: 'none', stroke, 'stroke-width': 2});
      svg(tree, 'rect', {x: x-25, y: 43, width: 50, height: 20, fill: 'var(--panel)'});
      svg(tree, 'text', {x, y: 57, fill}, 's = ' + j);
      svg(tree, 'rect', {x: x-49, y: 73, width: 98, height: 31, rx: 6, stroke,
        fill: j === active ? 'var(--cell-soft)' : 'var(--paper)'});
      svg(tree, 'text', {x, y: 93, fill: j === active ? 'var(--ink)' : fill}, ['x', 'y', '1 − z'][j]);
    }
    // Draw the active path last so it remains visible along the common stem.
    const x = 5 + width * (active + 0.5);
    svg(tree, 'path', {d: 'M170 24 V37 H' + x + ' V43', stroke: 'var(--cell)', 'stroke-width': 2, fill: 'none'});
    svg(tree, 'rect', {x: 128, y: 1, width: 84, height: 25, rx: 6, fill: 'var(--cell)'});
    svg(tree, 'text', {x: 170, y: 18, fill: 'var(--paper)'}, 'Read s');
  }

  function plot(parts) {
    const chart = el('plot'), legend = el('legend');
    chart.replaceChildren();
    legend.replaceChildren();
    chart.setAttribute('aria-label', '400 sites. Cycle lengths ' + parts.map(p => p.length).join(', '));
    parts.forEach((part, j) => {
      const group = svg(chart, 'g', {fill: cycleColours[j]});
      for (const site of part) {
        const x = 10 * (site % 100), y = 190 - 10 * Math.floor(site / 100);
        svg(group, 'path', {d: 'M' + x + ' ' + y + shapes[j]});
      }
      const control = document.createElement('button');
      control.type = 'button';
      control.style.color = cycleColours[j];
      control.textContent = ['● ', '■ ', '◆ '][j] + part.length;
      control.setAttribute('aria-label', ['Circles', 'Squares', 'Diamonds'][j] + ', ' + part.length + ' sites');
      control.setAttribute('aria-pressed', 'false');
      control.onclick = () => {
        const reset = control.getAttribute('aria-pressed') === 'true';
        [...legend.children].forEach((button, idx) => {
          button.setAttribute('aria-pressed', !reset && idx === j);
          chart.children[idx].setAttribute('opacity', reset || idx === j ? 1 : 0.1);
        });
      };
      legend.append(control);
    });
  }

  function walk() {
    const k = Number(el('family').value), s = state[0];
    const reverse = k === 3 && el('flip').checked;
    el('z').hidden = el('reverse').hidden = k === 2;
    keys.forEach((key, i) => {
      el(key).textContent = key + ' = ' + state[i];
      el(key).classList.toggle('gc-read', i === 0 || i === s + 1);
    });
    const parts = orbits(k, state, reverse);
    const predicted = state[1+s] ^ Number(s === 2);
    const correct = predicted === Number(parts.length === 1);
    plot(parts);
    decisionTree(k, s);
    el('route').textContent = 'Read s = ' + s + ' → ' + ['x', 'y', '1 − z'][s] + ' = ' + predicted +
      (predicted ? ' → one cycle' : ' → several cycles');
    el('result').textContent = (correct ? 'Correct. ' : 'The prediction fails. ') +
      (parts.length === 1 ? 'One cycle covers all 400 sites.' :
        'The ' + parts.length + ' cycles cover ' + parts.map(p => p.length).join(' + ') + ' sites.') +
      (reverse ? ' With the triple reversed, the rule works in 14 of 24 cases.' : '');
    el('result').classList.toggle('gc-miss', !correct);
  }
  keys.forEach((key, i) => {
    el(key).onclick = () => {
      state[i] = (state[i]+1) % (i === 0 ? Number(el('family').value) : 2);
      walk();
    };
  });
  el('family').onchange = () => {
    state[0] %= Number(el('family').value);
    el('flip').checked = false;
    walk();
  };
  el('flip').onchange = walk;
  function preset(failure) {
    state = failure ? [0, 0, 0, 1] : [1, 0, 0, 0];
    el('family').value = failure ? '3' : '2';
    el('flip').checked = failure;
    walk();
  }
  el('fail').onclick = () => preset(true);
  el('reset').onclick = () => preset(false);
  preset(false);

  const bits = [1, 0];
  function memory() {
    const [x, y] = bits, z = Number(el('value').value);
    el('a').textContent = 'X = ' + x;
    el('b').textContent = 'Y = ' + y;
    el('amount').textContent = z;
    const counts = [8, 0, 8];
    function contact(free) {
      for (let i = 0; i < 2; i++) {
        const delta = Math.min(free, counts[i]) - counts[i+1];
        free -= delta;
        counts[i] -= delta;
        counts[i+1] += delta;
      }
      return free;
    }
    [0, 8*x, 12*y, 4, 4].forEach(contact);
    const start = counts.join(', '), supply = [4+z, 0, 4, 4], out = [];
    const panel = el('stacks');
    panel.replaceChildren();
    for (let j = 0; j <= 4; j++) {
      if (j) out.push(contact(supply[j-1]));
      const column = document.createElement('div');
      column.textContent = j || 'Start';
      const stack = document.createElement('div');
      stack.className = 'gc-stack';
      stack.setAttribute('role', 'img');
      stack.setAttribute('aria-label', 'Low, middle and high counts ' + counts.join(', '));
      stack.title = stack.getAttribute('aria-label');
      counts.forEach((n, i) => {
        for (let k = 0; k < n; k++) {
          const piece = document.createElement('i');
          piece.className = 'gc-piece-' + i;
          stack.append(piece);
        }
      });
      const label = document.createElement('strong');
      label.textContent = j ? out[j-1] : 'Out';
      column.append(stack, label);
      panel.append(column);
    }
    el('out').textContent = (x === y ? 'Block' : 'Pass') + ' · Answer ' + out[2] + ' · Copy ' + out[3];
    el('state').textContent = 'The counts start at (' + start + ') and return to (' + counts.join(', ') + ').';
    el('supply').textContent = 'Incoming amounts in order are ' + supply.join(', ') + '.';
  }
  ['a', 'b'].forEach((key, i) => {
    el(key).onclick = () => { bits[i] ^= 1; memory(); };
  });
  el('value').oninput = memory;
  memory();

  // The two completions of the five-name view, listed in binary order in METHODS.md.
  const tables = [['ac','a','bc','b','c','d','c','d'], ['ac','a','c','b','cd','d','c','b']];
  const known = [0, 3, 5, 6];
  const cube = el('cube');
  const corners = Array.from({length: 8}, (_, i) => [
    44 + 195 * (i >> 2) + 137 * (i >> 1 & 1), 260 - 50 * (i >> 1 & 1) - 174 * (i & 1)
  ]);
  function connect(i, j, colour, width, dash = '') {
    const [x1, y1] = corners[i], [x2, y2] = corners[j];
    svg(cube, 'line', {x1, y1, x2, y2, stroke: colour, 'stroke-width': width, 'stroke-dasharray': dash});
  }
  function drawCube(q) {
    cube.replaceChildren();
    for (const i of known) {
      const vertices = known.filter(j => j !== i).map(j => corners[j].join(',')).join(' ');
      svg(cube, 'polygon', {points: vertices, fill: 'var(--cell)', 'fill-opacity': 0.055,
        stroke: 'var(--cell)', 'stroke-opacity': 0.42, 'stroke-width': 1});
    }
    corners.forEach((_, i) => {
      for (const bit of [1, 2, 4]) if (!(i & bit)) connect(i, i | bit, 'var(--muted)', 1.6);
    });
    if (q !== undefined) connect(0, q, 'var(--gold)', 3, '5 5');
    corners.forEach(([x, y], i) => {
      const observed = known.includes(i), target = i === q;
      const colour = target ? 'var(--gold)' : observed ? 'var(--cell)' : 'var(--muted)';
      const fill = observed || target ? colour : 'var(--panel)';
      svg(cube, 'rect', {x: x-25, y: y-13, width: 50, height: 26, rx: 6, fill, stroke: colour});
      svg(cube, 'text', {x, y: y+5, fill: observed || target ? 'var(--paper)' : 'var(--ink)'},
        i.toString(2).padStart(3, '0'));
      if (observed) {
        const tx = x + (i === 6 ? -46 : 46);
        svg(cube, 'text', {x: tx, y: y+5, fill: 'var(--ink)', stroke: 'var(--panel)',
          'stroke-width': 5, 'paint-order': 'stroke'}, tables[0][i]);
      }
    });
  }
  const questions = [...el('questions').children];
  questions.forEach(button => {
    button.onclick = () => {
      const index = parseInt(button.textContent, 2);
      questions.forEach(other => other.setAttribute('aria-pressed', button === other));
      drawCube(index);
      const [first, second] = tables.map(t => t[index]);
      const common = [...first].find(c => second.includes(c));
      el('choices').textContent = 'At ' + button.textContent + ' · Model 1 allows ' + [...first].join(' or ') +
        ' · Model 2 allows ' + [...second].join(' or ');
      el('verdict').textContent = common ?
        'Both models allow ' + common + '. That reply leaves the first switch undecided.' :
        'This corner settles it. A reply of d means read switch 1 first. A reply of b means read switch 2 first.';
    };
  });
  drawCube();
  document.querySelectorAll('.gc-demo').forEach(panel => { panel.hidden = false; });
})();
