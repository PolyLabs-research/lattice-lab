// Protocell: the cell's wiring, and stage 4a's world from the project's own records
// (docs/prereg/stage4b.md, stage4d.md, stage4e.md, stage5.md, stage5c.md, stage6.md and
// stage6b.md, and docs/data/stage6/test/stage6.json for stage 6's B0), in
// https://github.com/PolyLabs-research/protocell at main.

// ---- the cell, drawn to its wiring: 16 wall nodes in a ring, 8 core neurons, spokes both ways ----
function drawCell() {
  const svg = $("cell-fig"), cx = 190, cy = 172, Rw = 112, Rc = 40, N = 16, K = 8, alpha = 0.35;
  const light = { x: 96, y: 78 };  // where the light is brightest, for the glow and the wall's shading
  let s = "";
  // a glow that has faded out before the picture's edges
  s += `<defs><radialGradient id="pc-glow" cx="${light.x}" cy="${light.y}" r="150" gradientUnits="userSpaceOnUse">
    <stop offset="0" style="stop-color: var(--gold); stop-opacity: 0.38"/><stop offset="0.5" style="stop-color: var(--gold); stop-opacity: 0.12"/>
    <stop offset="0.62" style="stop-color: var(--gold); stop-opacity: 0"/></radialGradient></defs>`;
  s += `<circle cx="${light.x}" cy="${light.y}" r="150" style="fill: url(#pc-glow)"/>`;
  const wall = [], core = [];
  for (let i = 0; i < N; i++) {
    const t = (2 * Math.PI * i) / N - Math.PI / 2;
    wall.push({ x: cx + Rw * Math.cos(t), y: cy + Rw * Math.sin(t), t });
  }
  for (let j = 0; j < K; j++) {
    const t = (2 * Math.PI * j) / K - Math.PI / 2 + Math.PI / K;
    core.push({ x: cx + Rc * Math.cos(t), y: cy + Rc * Math.sin(t) });
  }
  // the core's own links (all to all) and the spokes, both faint
  for (const a of core) for (const b of core) if (a !== b) s += `<line x1="${a.x.toFixed(1)}" y1="${a.y.toFixed(1)}" x2="${b.x.toFixed(1)}" y2="${b.y.toFixed(1)}" style="stroke: var(--cell); stroke-width: 0.6; opacity: 0.35"/>`;
  wall.forEach((w, i) => {
    const c = core[Math.floor(i / 2)];
    s += `<line x1="${w.x.toFixed(1)}" y1="${w.y.toFixed(1)}" x2="${c.x.toFixed(1)}" y2="${c.y.toFixed(1)}" style="stroke: var(--muted); stroke-width: 0.8; opacity: 0.6"/>`;
  });
  // the ring's links
  s += `<circle cx="${cx}" cy="${cy}" r="${Rw}" style="fill: none; stroke: var(--cell); stroke-width: 2"/>`;
  // cilia, each along its node's radius turned by one shared angle
  for (const w of wall) {
    const a = w.t + alpha, x0 = w.x + 11 * Math.cos(w.t), y0 = w.y + 11 * Math.sin(w.t);
    const x1 = x0 + 20 * Math.cos(a), y1 = y0 + 20 * Math.sin(a);
    const mx = (x0 + x1) / 2 + 4 * Math.cos(a + Math.PI / 2), my = (y0 + y1) / 2 + 4 * Math.sin(a + Math.PI / 2);
    s += `<path d="M${x0.toFixed(1)} ${y0.toFixed(1)} Q${mx.toFixed(1)} ${my.toFixed(1)} ${x1.toFixed(1)} ${y1.toFixed(1)}" style="fill: none; stroke: var(--muted); stroke-width: 1.4; stroke-linecap: round"/>`;
  }
  // wall nodes, shaded by the light where they sit
  for (const w of wall) {
    const d = Math.hypot(w.x - light.x, w.y - light.y), lit = Math.max(0, Math.min(1, (250 - d) / 200));
    s += `<circle cx="${w.x.toFixed(1)}" cy="${w.y.toFixed(1)}" r="9" style="fill: var(--panel); stroke: var(--cell); stroke-width: 1.6"/>`;
    s += `<circle cx="${w.x.toFixed(1)}" cy="${w.y.toFixed(1)}" r="9" style="fill: var(--gold); opacity: ${(0.1 + 0.85 * lit).toFixed(2)}"/>`;
  }
  for (const c of core) s += `<circle cx="${c.x.toFixed(1)}" cy="${c.y.toFixed(1)}" r="7" style="fill: var(--cell); stroke: var(--panel); stroke-width: 1.2"/>`;
  s += `<text x="${light.x - 60}" y="${light.y - 44}" font-family="IBM Plex Mono, monospace" font-size="12" style="fill: var(--muted)">light</text>`;
  svg.innerHTML = s;
}

// ---- stage 4a's world: each test against its own B0 and B8, on its own fresh starts ----
// cells: [fitness, 1 if above B8 with an interval clear of zero]
const ROWS = [
  { name: "evolved from nothing", detail: "stage 4b, the best of the pilots, 24 validation starts", b0: 0.148, b8: 0.567, cells: [[0.241, 0]] },
  { name: "fitted to B8's beats", detail: "stage 4d, the better of two modes", b0: 0.144, b8: 0.555, cells: [[0.142, 0]] },
  { name: "written weight by weight", detail: "stage 4e, the better of two modes", b0: 0.156, b8: 0.554, cells: [[0.152, 0]] },
  { name: "the same, sensing relative light", detail: "stage 5b, design 16: 0.909 of the gap", b0: 0.163, b8: 0.563, cells: [[0.527, 0]] },
  { name: "searched from design 16", detail: "stage 5c, three champions; design 16 scored 0.537 on these starts", b0: 0.168, b8: 0.557, cells: [[0.610, 1], [0.593, 1], [0.574, 0]] },
  { name: "evolved, relative sensing", detail: "stage 6, three runs from random genomes, 200 generations; design 16 scored 0.509 on these starts", b0: 0.165, b8: 0.538, cells: [[0.588, 1], [0.510, 0], [0.165, 0]] },
  { name: "the same, 400 generations", detail: "stage 6b, five fresh runs from random genomes; design 16 scored 0.560 on these starts", b0: 0.166, b8: 0.558, cells: [[0.642, 1], [0.623, 1], [0.569, 0], [0.556, 0], [0.425, 0]] },
];
function drawChart() {
  const svg = $("pc-chart"), W = chartWidth(svg), narrow = W < 560;
  const L = narrow ? 10 : 230, R = narrow ? 14 : 20, T = 12, B = 42, rowH = narrow ? 48 : 55;
  const H = T + B + rowH * ROWS.length;
  sizeChart(svg, W, H);
  const x0 = 0.1, x1 = 0.65, sx = v => L + ((v - x0) / (x1 - x0)) * (W - L - R);
  const muted = css("--muted"), line = css("--line");
  let s = "";
  for (let t = 0.1; t <= 0.651; t += 0.05) {
    const x = sx(t).toFixed(1);
    s += `<line x1="${x}" x2="${x}" y1="${T}" y2="${H - B}" stroke="${line}" stroke-width="1"/>`;
    if (Math.round(t * 100) % 10 === 0) s += `<text x="${x}" y="${H - B + 18}" text-anchor="middle" ${FONT} fill="${muted}">${t.toFixed(1)}</text>`;
  }
  s += `<text x="${((L + W - R) / 2).toFixed(1)}" y="${H - 6}" text-anchor="middle" ${FONT} fill="${muted}">${narrow ? "fitness" : "fitness: mean energy reserve over a lifetime"}</text>`;
  ROWS.forEach((r, i) => {
    // on a phone the row's name sits above its track
    const y = T + rowH * (i + (narrow ? 0.68 : 0.5));
    if (narrow) s += `<text x="${L}" y="${(y - 15).toFixed(1)}" ${FONT} style="fill: var(--ink)">${r.name}</text>`;
    else s += `<text x="${L - 12}" y="${(y + 4).toFixed(1)}" text-anchor="end" ${FONT} style="fill: var(--ink)">${r.name}</text>`;
    s += `<line x1="${sx(r.b0).toFixed(1)}" x2="${sx(r.b8).toFixed(1)}" y1="${y.toFixed(1)}" y2="${y.toFixed(1)}" style="stroke: var(--line); stroke-width: 6; stroke-linecap: round"/>`;
    s += `<circle cx="${sx(r.b0).toFixed(1)}" cy="${y.toFixed(1)}" r="4.5" style="fill: var(--panel); stroke: var(--muted); stroke-width: 2"/>`;
    const bx = sx(r.b8);
    s += `<rect x="${(bx - 5).toFixed(1)}" y="${(y - 5).toFixed(1)}" width="10" height="10" transform="rotate(45 ${bx.toFixed(1)} ${y.toFixed(1)})" style="fill: var(--gold)"/>`;
    for (const [v, beat] of r.cells) {
      const x = sx(v).toFixed(1);
      // a cell that clears the criterion is green and ringed, so it is not told by colour alone
      if (beat) s += `<circle cx="${x}" cy="${y.toFixed(1)}" r="${narrow ? 7 : 8.5}" style="fill: var(--panel); stroke: var(--ok); stroke-width: 1.5"/><circle cx="${x}" cy="${y.toFixed(1)}" r="${narrow ? 4 : 5}" style="fill: var(--ok)"/>`;
      else s += `<circle cx="${x}" cy="${y.toFixed(1)}" r="5.5" style="fill: var(--cell); stroke: var(--panel); stroke-width: 1.5"/>`;
    }
  });
  s += `<rect id="pc-cursor" x="0" y="0" width="${W}" height="${rowH}" style="fill: var(--ink)" opacity="0"/>`;
  svg.innerHTML = s;
  const cursor = svg.querySelector("#pc-cursor");
  svg.onpointermove = ev => {
    const box = svg.getBoundingClientRect(), yv = ((ev.clientY - box.top) / box.height) * H;
    const i = Math.max(0, Math.min(ROWS.length - 1, Math.floor((yv - T) / rowH))), row = ROWS[i];
    cursor.setAttribute("y", (T + rowH * i).toFixed(1));
    cursor.setAttribute("opacity", "0.05");
    const cells = row.cells.map(c => c[0].toFixed(3)).join(", ");
    $("pc-tip").textContent = `${row.name} (${row.detail}): cell ${cells}; B0 ${row.b0.toFixed(3)}; B8 ${row.b8.toFixed(3)}.`;
  };
  svg.onpointerdown = svg.onpointermove;  // a tap reads a row too
  svg.onpointerleave = () => cursor.setAttribute("opacity", "0");
}

numbersTable("pc-table", ["Approach", "Where it is from", "B0, a still cell", "The cell", "B8, the best of the first four rules"],
  ROWS.map(r => [r.name, r.detail, r.b0.toFixed(3),
                 r.cells.map(c => c[0].toFixed(3) + (c[1] ? " (above B8, interval clear of zero)" : "")).join("; "), r.b8.toFixed(3)]));

// ---- stage 9b: B12, tuned per world, against the nineteen generalists and the first four rules ----
// b12, old (the best of the first four rules, re-tuned there), b9 and med (the median generalist): the table in
// docs/decisions.md D92 A.2, starts 51-150. lo and hi: the lowest and highest of the nineteen generalists' fitness
// in docs/data/stage9/test/summary.json (worlds.<world>.fitness), to three places; stage 9b reads the generalists'
// lives from that test (docs/stages-4-5.md §22).
const WORLDS = [
  { name: "home", trained: true, b12: 0.648, old: 0.553, b9: 0.632, med: 0.628, lo: 0.619, hi: 0.638 },
  { name: "flickering clouds", trained: true, b12: 0.609, old: 0.580, b9: 0.537, med: 0.576, lo: 0.565, hi: 0.612 },
  { name: "travelling spot", trained: true, b12: 0.593, old: 0.509, b9: 0.239, med: 0.584, lo: 0.564, hi: 0.602 },
  { name: "shaded", trained: true, b12: 0.620, old: 0.591, b9: 0.628, med: 0.634, lo: 0.597, hi: 0.644, b9best: true },
  { name: "fixed mouth", trained: false, b12: 0.666, old: 0.657, b9: 0.659, med: 0.652, lo: 0.646, hi: 0.656 },
  { name: "tighter economy", trained: false, b12: 0.575, old: 0.397, b9: 0.517, med: 0.496, lo: 0.475, hi: 0.514 },
  { name: "sweep with clouds", trained: false, b12: 0.584, old: 0.522, b9: 0.470, med: 0.500, lo: 0.471, hi: 0.545 },
  { name: "slow clouds", trained: false, b12: 0.620, old: 0.539, b9: 0.558, med: 0.566, lo: 0.548, hi: 0.589 },
  { name: "slow spot", trained: false, b12: 0.622, old: 0.529, b9: 0.557, med: 0.587, lo: 0.568, hi: 0.613 },
];
function drawWorlds() {
  const svg = $("pc-worlds"), W = chartWidth(svg), narrow = W < 560;
  const L = narrow ? 10 : 170, R = narrow ? 14 : 24, T = 30, B = 42, rowH = narrow ? 44 : 34, gapG = 28;
  const H = T + rowH * WORLDS.length + gapG + B;
  sizeChart(svg, W, H);
  const x0 = 0.35, x1 = 0.70, sx = v => L + ((v - x0) / (x1 - x0)) * (W - L - R);
  const rowTop = i => T + rowH * i + (i >= 4 ? gapG : 0);
  const rowY = i => rowTop(i) + rowH * (narrow ? 0.68 : 0.5);
  const muted = css("--muted"), line = css("--line");
  let s = "";
  for (let k = 0; k <= 7; k++) {
    const t = x0 + 0.05 * k, x = sx(t).toFixed(1);
    s += `<line x1="${x}" x2="${x}" y1="${T}" y2="${H - B}" stroke="${line}" stroke-width="1"/>`;
    if (!narrow || k % 2 === 1) s += `<text x="${x}" y="${H - B + 18}" text-anchor="middle" ${FONT} fill="${muted}">${t.toFixed(narrow ? 1 : 2)}</text>`;
  }
  s += `<text x="${((L + W - R) / 2).toFixed(1)}" y="${H - 6}" text-anchor="middle" ${FONT} fill="${muted}">${narrow ? "fitness" : "fitness: mean energy reserve over a lifetime"}</text>`;
  // the two groups of worlds, each named above its rows
  s += `<text x="${narrow ? L : 0}" y="${T - 12}" ${FONT} fill="${muted}">${narrow ? "evolved in" : "the four worlds they evolved in"}</text>`;
  s += `<text x="${narrow ? L : 0}" y="${(rowTop(4) - 12).toFixed(1)}" ${FONT} fill="${muted}">${narrow ? "held back" : "the five held back"}</text>`;
  const bandW = narrow ? 8 : 10;
  WORLDS.forEach((w, i) => {
    const y = rowY(i), ys = y.toFixed(1);
    if (narrow) s += `<text x="${L}" y="${(y - 15).toFixed(1)}" ${FONT} style="fill: var(--ink)">${w.name}</text>`;
    else s += `<text x="${L - 12}" y="${(y + 4).toFixed(1)}" text-anchor="end" ${FONT} style="fill: var(--ink)">${w.name}</text>`;
    s += `<line x1="${sx(w.lo).toFixed(1)}" x2="${sx(w.hi).toFixed(1)}" y1="${ys}" y2="${ys}" style="stroke: var(--cell-soft); stroke-width: ${bandW}; stroke-linecap: round"/>`;
    const ox = sx(w.old);
    s += `<rect x="${(ox - 4).toFixed(1)}" y="${(y - 4).toFixed(1)}" width="8" height="8" transform="rotate(45 ${ox.toFixed(1)} ${ys})" style="fill: var(--paper); stroke: var(--muted); stroke-width: 2"/>`;
    s += `<circle cx="${sx(w.med).toFixed(1)}" cy="${ys}" r="5" style="fill: var(--cell); stroke: var(--paper); stroke-width: 2"/>`;
    const bx = sx(w.b12);
    s += `<rect x="${(bx - 5).toFixed(1)}" y="${(y - 5).toFixed(1)}" width="10" height="10" style="fill: var(--gold); stroke: var(--paper); stroke-width: 2"/>`;
    if (i === 0) {
      // each mark named once, on the first row
      s += `<text x="${(ox - 10).toFixed(1)}" y="${(y + 4).toFixed(1)}" text-anchor="end" ${FONT} style="fill: var(--ink)">${narrow ? "first four" : "first four rules"}</text>`;
      s += `<text x="${(bx + 10).toFixed(1)}" y="${(y + 4).toFixed(1)}" ${FONT} style="fill: var(--ink)">B12</text>`;
      s += `<text x="${sx(w.med).toFixed(1)}" y="${(y - 13).toFixed(1)}" text-anchor="middle" ${FONT} style="fill: var(--ink)">the 19 generalists</text>`;
    }
  });
  s += `<rect id="pc-worlds-cursor" x="0" y="0" width="${W}" height="${rowH}" style="fill: var(--ink)" opacity="0"/>`;
  svg.innerHTML = s;
  const cursor = svg.querySelector("#pc-worlds-cursor");
  svg.onpointermove = ev => {
    const box = svg.getBoundingClientRect(), yv = ((ev.clientY - box.top) / box.height) * H;
    let i = 0;
    WORLDS.forEach((w, k) => { if (Math.abs(rowTop(k) + rowH / 2 - yv) < Math.abs(rowTop(i) + rowH / 2 - yv)) i = k; });
    const w = WORLDS[i];
    cursor.setAttribute("y", rowTop(i).toFixed(1));
    cursor.setAttribute("opacity", "0.05");
    $("pc-worlds-tip").textContent = `${w.name[0].toUpperCase() + w.name.slice(1)} (${w.trained ? "evolved in" : "held back"}): B12 ${w.b12.toFixed(3)}; ` +
      `the nineteen generalists ${w.lo.toFixed(3)} to ${w.hi.toFixed(3)}, the median ${w.med.toFixed(3)}; the best of the first four rules ${w.old.toFixed(3)}; ` +
      `B9 ${w.b9.toFixed(3)}${w.b9best ? ", the best rule here" : ""}.`;
  };
  svg.onpointerdown = svg.onpointermove;
  svg.onpointerleave = () => cursor.setAttribute("opacity", "0");
}

numbersTable("pc-worlds-table", ["World", "B12, tuned here", "The nineteen generalists, lowest, median, highest", "Best of the first four rules", "B9, tuned here, not drawn"],
  WORLDS.map(w => [`${w.name} (${w.trained ? "evolved in" : "held back"})`, w.b12.toFixed(3), `${w.lo.toFixed(3)}, ${w.med.toFixed(3)}, ${w.hi.toFixed(3)}`,
                   w.old.toFixed(3), w.b9.toFixed(3) + (w.b9best ? ", the best rule here" : "")]));

// ---- stages 8 to 8e: every run from random genomes in four worlds, at 400 generations and at 800 ----
// Each run: [number, the trained worlds in which its champion does the bar's job at 400, the same at 800]; h home,
// f flickering clouds, p the travelling spot, s shaded. Stage 8's runs at both lengths and stage 8b's fresh runs:
// docs/data/stage8b/test/summary.json (reading; the table in docs/decisions.md D58 A.2). Stage 8c's runs at 400:
// docs/data/stage8c/test/summary.json (reading; D63 A.1 and A.3, the eight in D64); at 800:
// docs/data/stage8e/test/summary.json (reading; D79 A.1 to A.3).
const RUN_GROUPS = [
  { name: "stage 8: five runs, carried on in stage 8b", short: "stage 8",
    runs: [[8101, "hs", "hs"], [8102, "hfps", "hfps"], [8103, "hs", "hfps"], [8104, "hs", "hfps"], [8105, "s", "hs"]] },
  { name: "stage 8b: ten fresh runs", short: "stage 8b",
    runs: [[8201, "hs"], [8202, "hfps"], [8203, "hfps"], [8204, ""], [8205, "hfps"], [8206, "hfps"], [8207, "s"], [8208, "hps"], [8209, "s"], [8210, "hfps"]] },
  { name: "stage 8c: thirty fresh runs, carried on in stage 8e", short: "stage 8c",
    runs: [[8211, "hfps", "hfps"], [8212, "hs", "hfps"], [8213, "hps", "hfps"], [8214, "s", "hs"], [8215, "hfps", "hfps"], [8216, "s", "hfps"],
           [8217, "", ""], [8218, "hps", "hfps"], [8219, "hps", "hfps"], [8220, "hfps", "hfps"], [8221, "s", "hs"], [8222, "", ""],
           [8223, "hfps", "hfps"], [8224, "hps", "hfps"], [8225, "s", "hs"], [8226, "hs", "hs"], [8227, "hfps", "hfps"], [8228, "", ""],
           [8229, "s", "hfps"], [8230, "s", "hs"], [8231, "hps", "hfps"], [8232, "s", "hs"], [8233, "hps", "hfps"], [8234, "s", "hfps"],
           [8235, "hps", "hfps"], [8236, "s", "hs"], [8237, "hps", "hfps"], [8238, "hfps", "hfps"], [8239, "s", "hs"], [8240, "hfps", "hfps"]] },
];
// within a group, by how the run stood at 400 generations, then by number
for (const g of RUN_GROUPS) g.runs.sort((a, b) => b[1].length - a[1].length || a[0] - b[0]);
const WORLD_NAMES = { h: "home", f: "flickering clouds", p: "the travelling spot", s: "shaded" };
const generalists = (g, k) => g.runs.filter(r => r[k] !== undefined && r[k].length === 4).length;
const COUNT_WORDS = ["none", "one", "two", "three", "all four"];
function standing(code) {
  if (code === undefined) return "not carried on";
  if (code.length === 4) return "all four: a generalist";
  if (code.length === 0) return "none";
  const names = [...code].map(c => WORLD_NAMES[c]);
  return `${COUNT_WORDS[code.length]}: ${names.length > 1 ? names.slice(0, -1).join(", ") + " and " + names[names.length - 1] : names[0]}`;
}
function drawRuns() {
  const svg = $("pc-runs"), W = chartWidth(svg), narrow = W < 560;
  // on a phone a group of thirty is drawn as two halves of fifteen, each half's two rows together
  const per = narrow ? 15 : 30;
  const L = narrow ? 34 : 150, R = narrow ? 4 : 72;
  const col = Math.min(20, (W - L - R) / per), side = col - 4;
  const headH = 22, rowH = col + 6, gapG = 12, gapC = 6;
  const muted = css("--muted");
  // the rows: a heading for each group, then a row at 400 generations and, where the runs were carried on, at 800
  const rows = [];
  let y = 4, s = "";
  for (const g of RUN_GROUPS) {
    const n = g.runs.length, n4 = generalists(g, 1), later = g.runs[0][2] !== undefined, n8 = later ? generalists(g, 2) : 0;
    const head = narrow ? `${g.short}: ${n4} of ${n} at 400${later ? `, ${n8} at 800` : ""}` : g.name;
    s += `<text x="0" y="${(y + 14).toFixed(1)}" ${FONT} style="fill: var(--ink)">${head}</text>`;
    y += headH;
    for (let from = 0; from < n; from += per) {
      if (from) y += gapC;
      const chunk = g.runs.slice(from, from + per), block = [];
      for (const k of later ? [1, 2] : [1]) {
        const row = { g, k, from, count: chunk.length, top: y, block };
        rows.push(row); block.push(row);
        const mid = y + rowH / 2;
        s += `<text x="${L - (narrow ? 6 : 12)}" y="${(mid + 4).toFixed(1)}" text-anchor="end" ${FONT} fill="${muted}">${narrow ? (k === 1 ? "400" : "800") : (k === 1 ? "at 400 generations" : "at 800")}</text>`;
        chunk.forEach((r, c) => {
          const code = r[k], x = L + c * col + (col - side) / 2, yy = mid - side / 2;
          if (code.length === 4) s += `<rect x="${x.toFixed(1)}" y="${yy.toFixed(1)}" width="${side.toFixed(1)}" height="${side.toFixed(1)}" rx="1.5" style="fill: var(--cell)"/>`;
          else if (code.length === 3) {
            s += `<rect x="${(x + 1).toFixed(1)}" y="${(yy + 1).toFixed(1)}" width="${(side - 2).toFixed(1)}" height="${(side - 2).toFixed(1)}" rx="1.5" style="fill: var(--paper); stroke: var(--cell); stroke-width: 2"/>`;
            const q = side * 0.4;
            s += `<rect x="${(x + (side - q) / 2).toFixed(1)}" y="${(yy + (side - q) / 2).toFixed(1)}" width="${q.toFixed(1)}" height="${q.toFixed(1)}" style="fill: var(--cell)"/>`;
          } else s += `<rect x="${(x + 0.75).toFixed(1)}" y="${(yy + 0.75).toFixed(1)}" width="${(side - 1.5).toFixed(1)}" height="${(side - 1.5).toFixed(1)}" rx="1.5" style="fill: none; stroke: var(--muted); stroke-width: 1.5"/>`;
        });
        if (!narrow) s += `<text x="${(L + n * col + 8).toFixed(1)}" y="${(mid + 4).toFixed(1)}" ${FONT} style="fill: var(--ink)">${k === 1 ? n4 : n8} of ${n}</text>`;
        y += rowH;
      }
    }
    y += gapG;
  }
  const H = Math.ceil(y);
  sizeChart(svg, W, H);
  s += `<rect id="pc-runs-cursor" x="0" y="0" width="${col.toFixed(1)}" height="0" rx="2" style="fill: none; stroke: var(--ink); stroke-width: 1.2" opacity="0"/>`;
  svg.innerHTML = s;
  const cursor = svg.querySelector("#pc-runs-cursor");
  svg.onpointermove = ev => {
    const box = svg.getBoundingClientRect(), yv = ((ev.clientY - box.top) / box.height) * H, xv = pointerX(svg, ev, W);
    let row = rows[0];
    for (const r of rows) if (Math.abs(r.top + rowH / 2 - yv) < Math.abs(row.top + rowH / 2 - yv)) row = r;
    const g = row.g, c = Math.floor((xv - L) / col);
    if (c < 0 || c >= row.count) {
      cursor.setAttribute("opacity", "0");
      const n = g.runs.length;
      $("pc-runs-tip").textContent = `${g.name[0].toUpperCase() + g.name.slice(1)}: at 400 generations ${generalists(g, 1)} of ${n} give a generalist` +
        (g.runs[0][2] !== undefined ? `; at 800, ${generalists(g, 2)} of ${n}.` : "; they were not carried on.");
      return;
    }
    // a run's column, around both its rows
    const top = row.block[0].top, bottom = row.block[row.block.length - 1].top + rowH;
    cursor.setAttribute("x", (L + c * col + 1).toFixed(1)); cursor.setAttribute("width", (col - 2).toFixed(1));
    cursor.setAttribute("y", (top + 1).toFixed(1)); cursor.setAttribute("height", (bottom - top - 2).toFixed(1));
    cursor.setAttribute("opacity", "0.6");
    const r = g.runs[row.from + c];
    $("pc-runs-tip").textContent = `Run ${r[0]}, ${g.short}. Of the worlds it evolved in, it does the bar's job at 400 generations in ${standing(r[1])}` +
      (r[2] !== undefined ? `; at 800 in ${standing(r[2])}.` : ". It was not carried on.");
  };
  svg.onpointerdown = svg.onpointermove;
  svg.onpointerleave = () => cursor.setAttribute("opacity", "0");
}

numbersTable("pc-runs-table", ["Run", "Trained worlds where it does the bar's job, at 400 generations", "At 800 generations"],
  RUN_GROUPS.flatMap(g => g.runs.map(r => [`${r[0]} (${g.short})`, standing(r[1]), standing(r[2])])
    .concat([[`${g.short}, all ${g.runs.length}`, `generalists: ${generalists(g, 1)} of ${g.runs.length}`,
              g.runs[0][2] !== undefined ? `generalists: ${generalists(g, 2)} of ${g.runs.length}` : "not carried on"]])));

function draw() { drawCell(); drawChart(); drawWorlds(); drawRuns(); }
draw();
onRedraw(draw);
