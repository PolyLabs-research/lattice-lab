// Protocell, chapter 2: a second system, wired six ways. Every number is from the project's own records in
// https://github.com/PolyLabs-research/protocell at main: docs/prereg/stage10b.md §3 (the wirings) and §18 (the
// test's median champions and bars), and docs/prereg/stage10e.md §9 (the held-back worlds).

// ---- the six wirings: the swimmer (seeker) and the keeper, and what may cross between them ----
const WIRINGS = [
  { name: "Apart", note: "The keeper senses the body and cannot be heard.", kind: "two", links: 0 },
  { name: "One wire", note: "One keeper neuron feeds every core neuron; nothing comes back.", kind: "two", links: 1 },
  { name: "Bolted on", note: "Every link between keeper and core, both ways, onto a swimmer held fixed.", kind: "bolted", links: 4 },
  { name: "Grown together", note: "The same links, with the swimmer free to change too.", kind: "two", links: 4 },
  { name: "One network", note: "No boundary: the keeper reaches the wall, and the core senses the body.", kind: "one" },
  { name: "Master", note: "Two complete swimmers share the wall; a third network senses the body and mixes their beats.", kind: "master" },
];
function drawWirings() {
  const box = (x, label, colour) =>
    `<rect x="${x}" y="16" width="54" height="38" rx="7" style="fill: var(--panel); stroke: ${colour}; stroke-width: 2"/>` +
    `<text x="${x + 27}" y="39" text-anchor="middle" ${FONT} style="fill: var(--ink)">${label}</text>`;
  $("c2-wirings").innerHTML = WIRINGS.map(w => {
    let s = "";
    if (w.kind === "one") {
      s += `<rect x="28" y="16" width="104" height="38" rx="7" style="fill: var(--panel); stroke: var(--cell); stroke-width: 2"/>`;
      s += `<rect x="28" y="16" width="104" height="38" rx="7" style="fill: var(--gold); opacity: 0.16"/>`;
      s += `<text x="80" y="39" text-anchor="middle" ${FONT} style="fill: var(--ink)">seek + keep</text>`;
    } else if (w.kind === "master") {
      s += box(4, "swim", "var(--cell)") + box(102, "swim", "var(--cell)");
      s += `<line x1="58" x2="68" y1="35" y2="35" style="stroke: var(--muted); stroke-width: 1.5"/><line x1="92" x2="102" y1="35" y2="35" style="stroke: var(--muted); stroke-width: 1.5"/>`;
      s += `<circle cx="80" cy="35" r="12" style="fill: var(--gold)"/>`;
    } else {
      s += box(8, "seek", "var(--cell)") + box(98, "keep", "var(--gold)");
      [27, 35, 43, 31].slice(0, w.links).forEach(y => { s += `<line x1="62" x2="98" y1="${y}" y2="${y}" style="stroke: var(--muted); stroke-width: 1.5"/>`; });
      if (w.kind === "bolted") {
        s += `<rect x="25" y="4" width="20" height="12" rx="2" style="fill: var(--muted)"/>`;
        s += `<path d="M29 5 a6 6 0 0 1 12 0" style="fill: none; stroke: var(--muted); stroke-width: 2"/>`;
      }
    }
    return `<div style="display: grid; gap: 6px; align-content: start; min-width: 0">` +
      `<svg viewBox="0 -4 160 64" style="width: 100%; max-width: 170px; height: auto" role="img" aria-label="${w.name}">${s}</svg>` +
      `<strong>${w.name}</strong><span class="note" style="margin: 0">${w.note}</span></div>`;
  }).join("");
  const grid = $("c2-wirings");
  grid.style.display = "grid";
  grid.style.gridTemplateColumns = "repeat(auto-fill, minmax(min(100%, 200px), 1fr))";
  grid.style.gap = "18px 20px";
}

// ---- each wiring's median champion in the four trained worlds (§18), and each world's bar ----
const TRAINED = [
  { name: "home", bar: 0.598, rule: "B11" },
  { name: "flickering clouds", bar: 0.609, rule: "B14" },
  { name: "travelling spot", bar: 0.552, rule: "B14" },
  { name: "shaded", bar: 0.605, rule: "B11" },
];
// [fitness, surviving] in home, flicker, spot, shaded; mean: the median champion's mean over the four
const MEDIANS = [
  { name: "apart", cell: "apart 10104", f: [[0.239, 23], [0.399, 55], [0.406, 2], [0.366, 56]], mean: 0.353 },
  { name: "one wire", cell: "wire 10115", f: [[0.601, 100], [0.545, 87], [0.529, 98], [0.266, 20]], mean: 0.485 },
  { name: "bolted on", cell: "bolted 10123", f: [[0.553, 91], [0.541, 82], [0.542, 100], [0.373, 57]], mean: 0.502 },
  { name: "grown together", cell: "grown 10135", f: [[0.591, 98], [0.539, 84], [0.526, 97], [0.374, 57]], mean: 0.507 },
  { name: "one network", cell: "one 10143", f: [[0.545, 92], [0.447, 68], [0.501, 78], [0.374, 57]], mean: 0.467 },
  { name: "master", cell: "master 10153", f: [[0.549, 92], [0.407, 58], [0.551, 100], [0.598, 95]], mean: 0.526 },
];
function drawWorlds() {
  const svg = $("c2-worlds"), W = chartWidth(svg), narrow = W < 640;
  const cols = narrow ? 1 : 4, L = narrow ? 112 : 128, R = 14, gap = 30, T = 26, B = 40, rowH = 26, panelGap = narrow ? 58 : 0;
  const panelH = rowH * MEDIANS.length, pw = (W - L - R - gap * (cols - 1)) / cols;
  const rows = Math.ceil(TRAINED.length / cols), H = T + rows * panelH + (rows - 1) * panelGap + B;
  sizeChart(svg, W, H);
  const x0 = 0.2, x1 = 0.65, muted = css("--muted"), line = css("--line");
  const px = k => L + (k % cols) * (pw + gap), py = k => T + Math.floor(k / cols) * (panelH + panelGap);
  const sx = (k, v) => px(k) + ((v - x0) / (x1 - x0)) * pw;
  let s = "";
  TRAINED.forEach((w, k) => {
    const top = py(k), bottom = top + panelH;
    for (const t of [0.2, 0.3, 0.4, 0.5, 0.6]) {
      const x = sx(k, t).toFixed(1), labelled = narrow || Math.round(t * 10) % 2 === 0;
      s += `<line x1="${x}" x2="${x}" y1="${top}" y2="${bottom}" stroke="${line}" stroke-width="1"/>`;
      if (labelled) s += `<text x="${x}" y="${bottom + 16}" text-anchor="middle" ${FONT} fill="${muted}">${t.toFixed(1)}</text>`;
    }
    s += `<text x="${px(k)}" y="${top - 11}" ${FONT} style="fill: var(--ink)">${w.name}</text>`;
    const bx = sx(k, w.bar).toFixed(1);
    s += `<line x1="${bx}" x2="${bx}" y1="${top - 2}" y2="${bottom}" style="stroke: var(--gold); stroke-width: 2"/>`;
    MEDIANS.forEach((m, i) => {
      const y = (top + rowH * (i + 0.5)).toFixed(1);
      if (k % cols === 0) s += `<text x="${L - 10}" y="${(+y + 4).toFixed(1)}" text-anchor="end" ${FONT} style="fill: var(--ink)">${m.name}</text>`;
      s += `<circle cx="${sx(k, m.f[k][0]).toFixed(1)}" cy="${y}" r="5" style="fill: var(--cell); stroke: var(--panel); stroke-width: 1.5"/>`;
    });
  });
  s += `<text x="${((L + W - R) / 2).toFixed(1)}" y="${H - 4}" text-anchor="middle" ${FONT} fill="${muted}">${narrow ? "fitness; gold: the bar" : "fitness; the gold line is the world's bar"}</text>`;
  svg.innerHTML = s;
  svg.onpointermove = ev => {
    const r = svg.getBoundingClientRect(), xv = ((ev.clientX - r.left) / r.width) * W, yv = ((ev.clientY - r.top) / r.height) * H;
    let k = 0;
    for (let j = 0; j < TRAINED.length; j++) if (xv >= px(j) - gap / 2 && yv >= py(j) - 20 && yv <= py(j) + panelH + 20) k = j;
    const i = Math.max(0, Math.min(MEDIANS.length - 1, Math.floor((yv - py(k)) / rowH))), m = MEDIANS[i], w = TRAINED[k];
    $("c2-worlds-tip").textContent = `${m.name} (${m.cell}), ${w.name}: ${m.f[k][0].toFixed(3)}, ${m.f[k][1]}% of starts surviving; ` +
      `the bar there is ${w.rule}, ${w.bar.toFixed(3)}.`;
  };
  svg.onpointerdown = svg.onpointermove;
}
numbersTable("c2-worlds-table", ["Wiring", "Median champion", ...TRAINED.map(w => `${w.name} (bar ${w.rule} ${w.bar.toFixed(3)})`), "Mean of the four"],
  MEDIANS.map(m => [m.name, m.cell, ...m.f.map(([f, sv]) => `${f.toFixed(3)} (${sv}%)`), m.mean.toFixed(3)]));

// ---- the median champions' means: the four trained worlds (§18) and the five held-back worlds (stage 10e §9) ----
const HELD = [
  { name: "master", trained: 0.526, held: 0.508, tcell: "master 10153", hcell: "master 10155" },
  { name: "grown together", trained: 0.507, held: 0.517, tcell: "grown 10135", hcell: "grown 10131" },
  { name: "bolted on", trained: 0.502, held: 0.502, tcell: "bolted 10123", hcell: "bolted 10121" },
  { name: "one wire", trained: 0.485, held: 0.486, tcell: "wire 10115", hcell: "wire 10113" },
  { name: "one network", trained: 0.467, held: 0.476, tcell: "one 10143", hcell: "one 10143" },
  { name: "apart", trained: 0.353, held: 0.336, tcell: "apart 10104", hcell: "apart 10105" },
];
function drawHeld() {
  const svg = $("c2-held"), W = chartWidth(svg), narrow = W < 560;
  const L = narrow ? 104 : 150, R = 26, T = 10, B = 40, rowH = 36, H = T + B + rowH * HELD.length;
  sizeChart(svg, W, H);
  const x0 = 0.30, x1 = 0.55, sx = v => L + ((v - x0) / (x1 - x0)) * (W - L - R), muted = css("--muted"), line = css("--line");
  let s = "";
  for (let t = 0.30; t <= 0.551; t += 0.05) {
    const x = sx(t).toFixed(1);
    s += `<line x1="${x}" x2="${x}" y1="${T}" y2="${H - B}" stroke="${line}" stroke-width="1"/>`;
    s += `<text x="${x}" y="${H - B + 16}" text-anchor="middle" ${FONT} fill="${muted}">${t.toFixed(2)}</text>`;
  }
  s += `<text x="${((L + W - R) / 2).toFixed(1)}" y="${H - 4}" text-anchor="middle" ${FONT} fill="${muted}">${narrow ? "fitness" : "fitness, the median champion's mean"}</text>`;
  HELD.forEach((r, i) => {
    // the trained worlds' dot just above the row's centre and the held-back worlds' diamond just below, so equal values both show
    const y = T + rowH * (i + 0.5), ya = y - 5, yb = y + 5, a = sx(r.trained), b = sx(r.held);
    s += `<text x="${L - 10}" y="${(y + 4).toFixed(1)}" text-anchor="end" ${FONT} style="fill: var(--ink)">${r.name}</text>`;
    s += `<line x1="${a.toFixed(1)}" x2="${b.toFixed(1)}" y1="${ya.toFixed(1)}" y2="${yb.toFixed(1)}" style="stroke: var(--muted); stroke-width: 1.5"/>`;
    s += `<circle cx="${a.toFixed(1)}" cy="${ya.toFixed(1)}" r="5" style="fill: var(--cell); stroke: var(--panel); stroke-width: 1.5"/>`;
    s += `<rect x="${(b - 4.5).toFixed(1)}" y="${(yb - 4.5).toFixed(1)}" width="9" height="9" transform="rotate(45 ${b.toFixed(1)} ${yb.toFixed(1)})" style="fill: var(--gold); stroke: var(--panel); stroke-width: 1.2"/>`;
  });
  svg.innerHTML = s;
  svg.onpointermove = ev => {
    const r = svg.getBoundingClientRect(), yv = ((ev.clientY - r.top) / r.height) * H;
    const i = Math.max(0, Math.min(HELD.length - 1, Math.floor((yv - T) / rowH))), row = HELD[i];
    $("c2-held-tip").textContent = `${row.name}: ${row.trained.toFixed(3)} in the four trained worlds (${row.tcell}); ` +
      `${row.held.toFixed(3)} in the five held-back worlds (${row.hcell}).`;
  };
  svg.onpointerdown = svg.onpointermove;
}
numbersTable("c2-held-table", ["Wiring", "Four trained worlds", "Its median champion there", "Five held-back worlds", "Its median champion there"],
  HELD.map(r => [r.name, r.trained.toFixed(3), r.tcell, r.held.toFixed(3), r.hcell]));

drawWirings();
function redraw() { drawWorlds(); drawHeld(); }
redraw();
onRedraw(redraw);
