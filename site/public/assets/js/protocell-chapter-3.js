// Protocell, chapter 3: both systems grown from nothing. Every number is from the project's own records in
// https://github.com/PolyLabs-research/protocell at main: docs/prereg/stage11.md §12 (the runs, against stage 10b's
// medians on the same starts) and docs/data/stage11/test/readings/summary.json (each master's swimmers alone,
// without harm, the mean over the four worlds of "seeker alone", and the reference generalist's "reference alone").

// ---- five runs from nothing per wiring, against chapter 2's median of the same wiring ----
// runs: [seed, mean fitness over the four trained worlds, share of starts surviving]
const RUNS = [
  { name: "grown together", ch2: 0.507, ch2cell: "grown 10135", median: 11013,
    runs: [[11015, 0.148, 0], [11012, 0.302, 34], [11013, 0.357, 45], [11014, 0.453, 73], [11011, 0.488, 81]] },
  { name: "one network", ch2: 0.467, ch2cell: "one 10143", median: 11024,
    runs: [[11022, 0.147, 0], [11023, 0.307, 35], [11024, 0.430, 63], [11025, 0.456, 76], [11021, 0.472, 72]] },
  { name: "master", ch2: 0.526, ch2cell: "master 10153", median: 11033,
    runs: [[11035, 0.368, 43], [11032, 0.428, 58], [11033, 0.487, 76], [11034, 0.507, 84], [11031, 0.530, 89]] },
];
const BOLTED = 0.502;  // chapter 2's bolted-on median, bolted 10123, on the same starts
function drawRuns() {
  const svg = $("c3-runs"), W = chartWidth(svg), narrow = W < 560;
  const L = narrow ? 10 : 140, R = 18, T = 34, B = 40, rowH = narrow ? 70 : 62, H = T + B + rowH * RUNS.length;
  sizeChart(svg, W, H);
  const x0 = 0.1, x1 = 0.6, sx = v => L + ((v - x0) / (x1 - x0)) * (W - L - R), muted = css("--muted"), line = css("--line");
  let s = "";
  for (let k = 0; k <= 5; k++) {
    const t = x0 + 0.1 * k, x = sx(t).toFixed(1);
    s += `<line x1="${x}" x2="${x}" y1="${T - 8}" y2="${H - B}" stroke="${line}" stroke-width="1"/>`;
    s += `<text x="${x}" y="${H - B + 16}" text-anchor="middle" ${FONT} fill="${muted}">${t.toFixed(1)}</text>`;
  }
  s += `<text x="${((L + W - R) / 2).toFixed(1)}" y="${H - 4}" text-anchor="middle" ${FONT} fill="${muted}">${narrow ? "fitness, four worlds" : "fitness, mean over the four trained worlds"}</text>`;
  const bx = sx(BOLTED).toFixed(1);
  s += `<line x1="${bx}" x2="${bx}" y1="${T - 14}" y2="${H - B}" style="stroke: var(--ink); stroke-width: 1.2"/>`;
  s += `<text x="${(sx(BOLTED) - 6).toFixed(1)}" y="${T - 18}" text-anchor="end" ${FONT} fill="${muted}">bolted on, chapter 2: ${BOLTED.toFixed(3)}</text>`;
  RUNS.forEach((r, i) => {
    const y = T + rowH * (i + (narrow ? 0.62 : 0.55));
    if (narrow) s += `<text x="${L}" y="${(y - 24).toFixed(1)}" ${FONT} style="fill: var(--ink)">${r.name}</text>`;
    else s += `<text x="${L - 12}" y="${(y + 4).toFixed(1)}" text-anchor="end" ${FONT} style="fill: var(--ink)">${r.name}</text>`;
    const lo = Math.min(...r.runs.map(u => u[1])), hi = Math.max(...r.runs.map(u => u[1]));
    s += `<line x1="${sx(lo).toFixed(1)}" x2="${sx(hi).toFixed(1)}" y1="${y.toFixed(1)}" y2="${y.toFixed(1)}" style="stroke: var(--line); stroke-width: 3"/>`;
    for (const [seed, v] of r.runs) {
      const x = sx(v).toFixed(1);
      if (seed === r.median) s += `<circle cx="${x}" cy="${y.toFixed(1)}" r="9.5" style="fill: none; stroke: var(--ink); stroke-width: 1.4"/>`;
      s += `<circle cx="${x}" cy="${y.toFixed(1)}" r="5.5" style="fill: var(--cell); stroke: var(--panel); stroke-width: 1.5"/>`;
    }
    const dx = sx(r.ch2), dy = y - 17;
    s += `<line x1="${dx.toFixed(1)}" x2="${dx.toFixed(1)}" y1="${(dy + 5).toFixed(1)}" y2="${(y - 3).toFixed(1)}" style="stroke: var(--gold); stroke-width: 1.5"/>`;
    s += `<rect x="${(dx - 5).toFixed(1)}" y="${(dy - 5).toFixed(1)}" width="10" height="10" transform="rotate(45 ${dx.toFixed(1)} ${dy.toFixed(1)})" style="fill: var(--gold); stroke: var(--panel); stroke-width: 1.2"/>`;
  });
  svg.innerHTML = s;
  svg.onpointermove = ev => {
    const box = svg.getBoundingClientRect(), xv = ((ev.clientX - box.left) / box.width) * W, yv = ((ev.clientY - box.top) / box.height) * H;
    const i = Math.max(0, Math.min(RUNS.length - 1, Math.floor((yv - T) / rowH))), r = RUNS[i];
    let best = r.runs[0];
    for (const u of r.runs) if (Math.abs(sx(u[1]) - xv) < Math.abs(sx(best[1]) - xv)) best = u;
    $("c3-runs-tip").textContent = `${r.name}, run ${best[0]}${best[0] === r.median ? " (the median run)" : ""}: ${best[1].toFixed(3)}, ` +
      `${best[2]}% of starts surviving. Chapter 2's median for this wiring, ${r.ch2cell}: ${r.ch2.toFixed(3)}.`;
  };
  svg.onpointerdown = svg.onpointermove;
}
numbersTable("c3-runs-table", ["Wiring", "Five runs from nothing (share of starts surviving)", "Median run", "Chapter 2's median, same starts"],
  RUNS.map(r => [r.name, r.runs.map(([seed, v, sv]) => `${seed}: ${v.toFixed(3)} (${sv}%)`).join("; "), String(r.median),
                 `${r.ch2.toFixed(3)} (${r.ch2cell})`]));

// ---- each master's two swimmers alone, without harm, and the reference generalist alone ----
const MASTERS = [[11031, 0.583, 0.086], [11032, 0.437, 0.099], [11033, 0.592, 0.097], [11034, 0.601, 0.082], [11035, 0.508, 0.110]];
const REFERENCE = 0.605;
function drawMasters() {
  const svg = $("c3-master"), W = chartWidth(svg), narrow = W < 560;
  const L = narrow ? 96 : 130, R = 18, T = 30, B = 40, rowH = 44, H = T + B + rowH * MASTERS.length;
  sizeChart(svg, W, H);
  const x1 = 0.7, sx = v => L + (v / x1) * (W - L - R), muted = css("--muted"), line = css("--line");
  let s = "";
  for (let k = 0; k <= 7; k++) {
    const t = 0.1 * k, x = sx(t).toFixed(1);
    s += `<line x1="${x}" x2="${x}" y1="${T - 6}" y2="${H - B}" stroke="${line}" stroke-width="1"/>`;
    if (!narrow || k % 2 === 0) s += `<text x="${x}" y="${H - B + 16}" text-anchor="middle" ${FONT} fill="${muted}">${t.toFixed(1)}</text>`;
  }
  s += `<text x="${((L + W - R) / 2).toFixed(1)}" y="${H - 4}" text-anchor="middle" ${FONT} fill="${muted}">fitness alone, without harm</text>`;
  const rx = sx(REFERENCE).toFixed(1);
  s += `<line x1="${rx}" x2="${rx}" y1="${T - 14}" y2="${H - B}" style="stroke: var(--ink); stroke-width: 1.2"/>`;
  s += `<text x="${(sx(REFERENCE) - 6).toFixed(1)}" y="${T - 17}" text-anchor="end" ${FONT} fill="${muted}">chapter 1's generalist alone: ${REFERENCE.toFixed(3)}</text>`;
  const bar = (v, y, h, colour) => {
    const w = Math.max(3, sx(v) - L);
    return `<path d="M${L} ${y} h${(w - 3).toFixed(1)} a3 3 0 0 1 3 3 v${h - 6} a3 3 0 0 1 -3 3 h-${(w - 3).toFixed(1)} z" style="fill: ${colour}"/>`;
  };
  MASTERS.forEach(([seed, a, b], i) => {
    const y0 = T + rowH * i + 6;
    s += `<text x="${L - 10}" y="${(y0 + 16).toFixed(1)}" text-anchor="end" ${FONT} style="fill: var(--ink)">master ${seed}</text>`;
    s += bar(a, y0, 14, "var(--cell)") + bar(b, y0 + 16, 14, "var(--gold)");
    s += `<text x="${(sx(a) - 6).toFixed(1)}" y="${(y0 + 11).toFixed(1)}" text-anchor="end" ${FONT} style="fill: var(--panel)">${a.toFixed(3)}</text>`;
    s += `<text x="${(sx(b) + 6).toFixed(1)}" y="${(y0 + 27).toFixed(1)}" ${FONT} style="fill: var(--ink)">${b.toFixed(3)}</text>`;
  });
  svg.innerHTML = s;
  svg.onpointermove = ev => {
    const box = svg.getBoundingClientRect(), yv = ((ev.clientY - box.top) / box.height) * H;
    const i = Math.max(0, Math.min(MASTERS.length - 1, Math.floor((yv - T) / rowH))), [seed, a, b] = MASTERS[i];
    $("c3-master-tip").textContent = `master ${seed}: the better swimmer alone ${a.toFixed(3)}, its partner alone ${b.toFixed(3)}; ` +
      `chapter 1's generalist alone ${REFERENCE.toFixed(3)}.`;
  };
  svg.onpointerdown = svg.onpointermove;
}
numbersTable("c3-master-table", ["Master", "The better swimmer alone", "Its partner alone"],
  MASTERS.map(([seed, a, b]) => [`master ${seed}`, a.toFixed(3), b.toFixed(3)]));

function redraw() { drawRuns(); drawMasters(); }
redraw();
onRedraw(redraw);
