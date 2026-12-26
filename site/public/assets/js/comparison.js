// Read the same figures that are available without scripting in the source table.
(() => {
  const make = (tag, cls, text) => {
    const node = document.createElement(tag);
    node.className = cls;
    if (text != null) node.textContent = text;
    return node;
  };
  const number = s => Number(s.replaceAll(',', '').replace('−', '-'));
  for (const root of document.querySelectorAll('[data-compare]')) {
    const plot = root.querySelector('.plot');
    const table = root.querySelector('table');
    const heads = Array.from(table.tHead.rows[0].cells, c => c.textContent);
    const rows = Array.from(table.tBodies[0].rows);
    const cells = rows.map(r => Array.from(r.cells, c => c.textContent));
    const mode = root.dataset.compare;
    const controls = make('div', 'plot-controls');
    controls.setAttribute('role', 'group');
    controls.setAttribute('aria-label', root.dataset.choose);
    const chart = make('div', 'chart-rows' + (mode === 'signed' ? ' signed' : ''));
    const caption = make('div', 'reading');
    caption.setAttribute('role','status');
    caption.setAttribute('aria-atomic','true');
    plot.append(controls, chart, caption);
    const buttons = [];
    const byColumn = mode === 'valve';
    const labels = byColumn ? heads.slice(1) : cells.map(r => r[0]);
    const extent = Number(root.dataset.max);
    const scale = x => 100 * x / extent;
    function bar(label, text, low, high, accent, marker, dot) {
      const row = make('div', 'chart-row' + (accent ? ' accent' : ''));
      const rail = make('div', 'rail');
      rail.setAttribute('aria-hidden', 'true');
      const fill = make('span', '');
      fill.style.left = scale(low) + '%';
      fill.style.width = scale(high - low) + '%';
      rail.append(fill);
      for (const [value, tag] of [[marker,'i'], [dot,'em']]) {
        if (value == null) continue;
        const point = make(tag, '');
        point.style.left = scale(value) + '%';
        rail.append(point);
      }
      row.append(make('span', '', label), rail, make('b', '', text));
      chart.append(row);
      return row;
    }
    function show(index) {
      for (const [i, button] of buttons.entries()) button.setAttribute('aria-pressed', i === index);
      rows.forEach((row, i) => row.classList.toggle('selected', !byColumn && i === index));
      chart.replaceChildren();
      const line = cells[index];
      let message, key;
      if (byColumn) {
        const col = index + 1;
        const target = cells[0][col];
        for (const [i, r] of cells.entries()) {
          if (!i) continue;
          const row = bar(r[0], r[col], 0, number(r[col]), i > 5, number(target));
          if (i === 6) row.classList.add('group');
        }
        key = 'Fitness · vertical mark = reference rule (' + target + ')';
        message = ['Both designs have a median of 0.589. Grown run 4 never used the valve.',
          'At home, some cells exceed the reference rule.',
          'Under flicker, every score falls below the reference. The original test allowed a margin.',
          'Under the spot, the failed run stands out.',
          'With shade, nine scores clear the reference.'][index];
      } else if (mode === 'signed') {
        const zero = extent / 2;
        cells.forEach(([label, value, err], i) => {
          const x = zero + number(value), e = number(err);
          const row = bar(label, value, x-e, x+e, i === index, zero, x);
          if (i === index) row.classList.add('current');
        });
        key = 'Skewness · line at zero · dots show estimates with reported errors';
        message = 'At ' + line[0] + ' skewness the estimate is ' + line[1] + ' ± ' + line[2] + '.';
      } else if (mode === 'ranges') {
        cells.forEach(([label, lo, mid, hi], i) => {
          const row = bar(label, mid, number(lo), number(hi), i === index, null, number(mid));
          if (i === index) row.classList.add('current');
        });
        key = 'Directions · band from the 5th to 95th percentile · dot at median';
        message = ['Excluding the sky near the Galactic plane', 'Keeping all rings under the foreground mask', 'Requiring half of each ring under the same mask'][index]
          + ' gives a median of ' + line[2] + '. The middle 90% span ' + line[1] + ' to ' + line[3] + ' directions.';
      } else {
        const size = mode === 'loop' ? number(line[1]) : extent;
        const start = mode === 'loop' ? 2 : 1;
        for (let j = start; j < line.length; j++) {
          bar(heads[j], line[j], 0, number(line[j]) * extent / size, j === start);
        }
        key = root.dataset.unit;
        if (mode === 'loop') {
          key += ' · out of ' + line[1] + ' questions';
          message = rows[index].dataset.note;
        } else if (mode === 'cost') {
          const diff = number(line[1]) - number(line[2]);
          message = 'The two-read rule costs ' + Math.abs(diff).toLocaleString('en-GB') + (diff > 0 ? ' fewer' : ' more') + ' units than the best fixed order.';
        } else {
          message = 'Among ' + line[0] + ' titles, the prompted state finds the right article first across models in ' + (number(line[1])*100).toFixed(1) + '% of cases.';
        }
      }
      chart.prepend(make('div','sub',key));
      caption.textContent = message;
    }
    labels.forEach((label, index) => {
      const button = make('button', '', label);
      button.type = 'button';
      button.addEventListener('click', () => show(index));
      controls.append(button);
      buttons.push(button);
    });
    show(Number(root.dataset.start || 0));
  }
})();
