// Microwave background: the limits of the frozen search, read against the real sky, from the project's
// decisions log (docs/decisions.md, D18, "The limits"): for each shape and radius, the strength in µK at which the
// frozen search finds 95 patterns in 100 in fresh simulated skies (stage 6a, D14). The plain ramp and the squared start
// are in the table and not drawn: the ramp lies within 2% of the rounded ramp from 10° up.
const RADII = [2, 3, 5, 7, 10, 15, 20, 30, 45, 60, 90];
const SHAPES = [
  { key: "disk", name: "sharp disk", narrow: "disk", edged: true, dash: "", v: [123, 102, 78, 65, 56, 45, 41, 35, 30, 27, 24] },
  { key: "edge025", name: "edge 0.25°", narrow: "edge ¼°", edged: true, dash: "7 4", v: [181, 148, 113, 95, 80, 65, 59, 50, 44, 39, 35] },
  { key: "edge1", name: "edge 1°", edged: true, dash: "2 4", v: [281, 220, 163, 137, 115, 94, 86, 72, 63, 57, 51] },
  { key: "edge3", name: "edge 3°", edged: true, dash: "10 3 2 3", v: [497, 320, 217, 177, 150, 123, 112, 95, 84, 75, 68] },
  { key: "ramp", name: "ramp", edged: false, hidden: true, v: [369, 307, 261, 235, 217, 206, 203, 208, 216, 239, 332] },
  { key: "ramp1", name: "rounded ramp", label: "rounded", narrow: "rounded", edged: false, dash: "", v: [428, 332, 269, 239, 220, 207, 204, 208, 216, 239, 332] },
  { key: "ramp2", name: "squared start", edged: false, hidden: true, v: [460, 363, 303, 276, 253, 239, 231, 234, 240, 250, 306] },
  { key: "bump", name: "bump", edged: false, dash: "7 4", v: [451, 377, 322, 296, 276, 263, 257, 259, 271, 300, 450] },
];

function drawFloor() {
  const svg = $("mb-chart"), W = chartWidth(svg), narrow = W < 560, H = narrow ? 300 : 340;
  const L = narrow ? 34 : 58, R = narrow ? 66 : 84, T = 14, B = 42;
  sizeChart(svg, W, H);
  const F = frame({ W, H, L, R, T, B,
                    x: { min: 2, max: 90, log: true, ticks: narrow ? [2, 5, 10, 20, 45, 90] : RADII, fmt: v => v + "°", label: "radius of the pattern" },
                    y: { min: 20, max: 600, log: true, ticks: [20, 50, 100, 200, 500], label: narrow ? "" : "95% limit, µK" } });
  let s = F.markup;
  for (const shape of SHAPES) {
    if (shape.hidden) continue;
    const colour = shape.edged ? "var(--cell)" : "var(--gold)";
    const d = shape.v.map((v, i) => `${i ? "L" : "M"}${F.sx(RADII[i]).toFixed(1)} ${F.sy(v).toFixed(1)}`).join(" ");
    s += `<path d="${d}" style="fill: none; stroke: ${colour}; stroke-width: 2.2; stroke-linejoin: round"${shape.dash ? ` stroke-dasharray="${shape.dash}"` : ""}/>`;
  }
  // each line is named at its right end, so it is not told by colour or dash alone; the names are
  // kept a line apart where two lines end close together; a short name where the margin is narrow (the full names are
  // in the legend, the readings and the table)
  const names = SHAPES.filter(sh => !sh.hidden).map(sh => ({ sh, y: F.sy(sh.v[RADII.length - 1]) + 4 })).sort((p, q) => q.y - p.y);
  names.forEach((n, i) => { if (i && names[i - 1].y - n.y < 13) n.y = names[i - 1].y - 13; });
  for (const n of names) {
    s += `<text x="${(W - R + 8).toFixed(1)}" y="${n.y.toFixed(1)}" ${FONT} style="fill: var(--ink)">${narrow ? (n.sh.narrow || n.sh.name) : (n.sh.label || n.sh.name)}</text>`;
  }
  s += `<line id="mb-cursor" x1="0" x2="0" y1="${T}" y2="${H - B}" style="stroke: var(--ink)" opacity="0"/>`;
  svg.innerHTML = s;
  const cursor = svg.querySelector("#mb-cursor");
  svg.onpointermove = ev => {
    const x = pointerX(svg, ev, W);
    let best = 0;
    RADII.forEach((r, i) => { if (Math.abs(F.sx(r) - x) < Math.abs(F.sx(RADII[best]) - x)) best = i; });
    const cx = F.sx(RADII[best]).toFixed(1);
    cursor.setAttribute("x1", cx); cursor.setAttribute("x2", cx); cursor.setAttribute("opacity", "0.35");
    $("mb-tip").textContent = `Radius ${RADII[best]}°: ` + SHAPES.map(sh => `${sh.name} ${sh.v[best]} µK`).join("; ") + ".";
  };
  svg.onpointerdown = svg.onpointermove;  // a tap reads a radius too
  svg.onpointerleave = () => cursor.setAttribute("opacity", "0");
}

numbersTable("mb-table", ["Shape"].concat(RADII.map(r => r + "°")),
  SHAPES.map(sh => [sh.name].concat(sh.v.map(v => String(v)))));

drawFloor();
onRedraw(drawFloor);
// ---- Hawking points (cmb_analysis main: docs/decisions.md D32 to D34) ----
// The registered test: each of the 699 null skies' marginalised A- (its largest A- over the 52 annuli, from
// docs/data/hawking/h2/null-statistics.npz, `minus` taken at its largest along each row), counted in bins 0.5 wide
// from 1 to 17; the real sky's 11.34 (D32) and the null's 95% point (docs/data/hawking/h2/null.json).
const HP_BINS = { from: 1, width: 0.5, counts: [0, 0, 10, 37, 101, 115, 115, 103, 83, 43, 31, 21, 15, 8, 5, 2, 3, 1, 2, 1, 0, 0, 0, 0, 1, 0, 0, 1, 0, 0, 1, 0] };
const HP_REAL = 11.34, HP_Q95 = 7.13, HP_ABOVE = 3, HP_SKIES = 699;
// R1 (D33): the k strongest spots taken away from every sky alike, and from the real sky alone (the reply's way);
// p and the real sky's marginalised A- (docs/data/hawking/looks/r1-spots.json; the table in D33).
const HP_R1 = [{"k": 0, "fair": 0.0057, "alone": 0.0057, "a": 11.34}, {"k": 1, "fair": 0.0029, "alone": 0.0143, "a": 9.25}, {"k": 2, "fair": 0.0043, "alone": 0.0329, "a": 7.61}, {"k": 3, "fair": 0.0029, "alone": 0.0557, "a": 7.08}, {"k": 5, "fair": 0.0071, "alone": 0.24, "a": 5.34}];
// H3 (D34): the ten strongest spots' strongest normalised slopes, the real sky's against the null's median at the
// same rank, and the share of null skies stronger there (docs/data/hawking/h3/profiles.json).
const HP_RANKS = [{"rank": 1, "lb": [137.81, 78.28], "real": -5.36, "median": -4.75, "stronger": 0.01}, {"rank": 2, "lb": [0.7, -37.17], "real": -4.77, "median": -4.55, "stronger": 0.095}, {"rank": 3, "lb": [3.21, -79.75], "real": -4.66, "median": -4.43, "stronger": 0.055}, {"rank": 4, "lb": [132.19, -22.67], "real": -4.58, "median": -4.36, "stronger": 0.035}, {"rank": 5, "lb": [262.97, 16.33], "real": -4.32, "median": -4.3, "stronger": 0.46}, {"rank": 6, "lb": [272.81, 16.33], "real": -4.29, "median": -4.25, "stronger": 0.36}, {"rank": 7, "lb": [81.0, 56.64], "real": -4.28, "median": -4.21, "stronger": 0.215}, {"rank": 8, "lb": [281.25, -81.22], "real": -4.24, "median": -4.18, "stronger": 0.25}, {"rank": 9, "lb": [244.69, 25.28], "real": -4.23, "median": -4.16, "stronger": 0.16}, {"rank": 10, "lb": [222.19, 78.28], "real": -4.22, "median": -4.13, "stronger": 0.1}];

const minus = v => (v < 0 ? "−" : "") + Math.abs(v);
function diamond(x, y, r, colour) {
  return `<rect x="${(x - 0.75 * r).toFixed(1)}" y="${(y - 0.75 * r).toFixed(1)}" width="${(1.5 * r).toFixed(1)}" height="${(1.5 * r).toFixed(1)}" transform="rotate(45 ${x.toFixed(1)} ${y.toFixed(1)})" style="fill: ${colour}; stroke: var(--paper); stroke-width: 2"/>`;
}
function dot(x, y, r, colour) {
  return `<circle cx="${x.toFixed(1)}" cy="${y.toFixed(1)}" r="${r}" style="fill: ${colour}; stroke: var(--paper); stroke-width: 2"/>`;
}

// The registered test: the null skies' marginalised A-, binned, with the real sky's marked.
function drawHist() {
  const svg = $("hp-hist"), W = chartWidth(svg), narrow = W < 560, H = narrow ? 260 : 290;
  const L = narrow ? 34 : 58, R = 16, T = 34, B = 42;
  sizeChart(svg, W, H);
  const n = HP_BINS.counts.length, last = HP_BINS.from + HP_BINS.width * n;
  const F = frame({ W, H, L, R, T, B,
                    x: { min: HP_BINS.from, max: last, ticks: narrow ? [2, 6, 10, 14] : [2, 4, 6, 8, 10, 12, 14, 16], label: "largest A− over the 52 ring sizes" },
                    y: { min: 0, max: 120, ticks: [0, 40, 80, 120], label: narrow ? "" : "simulated skies" } });
  let s = F.markup;
  const bw = F.sx(HP_BINS.from + HP_BINS.width) - F.sx(HP_BINS.from);
  HP_BINS.counts.forEach((c, i) => {
    if (!c) return;
    const x0 = F.sx(HP_BINS.from + i * HP_BINS.width) + 1, y0 = Math.min(F.sy(c), F.sy(0) - 2);
    s += `<rect x="${x0.toFixed(1)}" y="${y0.toFixed(1)}" width="${Math.max(1, bw - 2).toFixed(1)}" height="${(F.sy(0) - y0).toFixed(1)}" rx="1.5" style="fill: var(--cell)"/>`;
  });
  // the real sky is named to the right of its line, in shorter words where the chart is narrow
  const q = F.sx(HP_Q95), r = F.sx(HP_REAL), short = W - R - r < 150;
  s += `<line x1="${q.toFixed(1)}" x2="${q.toFixed(1)}" y1="${T - 18}" y2="${H - B}" style="stroke: var(--muted); stroke-width: 1.2" stroke-dasharray="4 3"/>`;
  s += `<text x="${(short ? q - 5 : q + 5).toFixed(1)}" y="${T - 8}" ${FONT} text-anchor="${short ? "end" : "start"}" style="fill: var(--muted)">${short ? "95%: " : "95% below "}${HP_Q95}</text>`;
  s += `<line x1="${r.toFixed(1)}" x2="${r.toFixed(1)}" y1="${T - 18}" y2="${H - B}" style="stroke: var(--gold); stroke-width: 2.2"/>`;
  s += `<text x="${(r + 6).toFixed(1)}" y="${T + 10}" ${FONT} style="fill: var(--ink)">${short ? "real sky" : "the real sky, " + HP_REAL}</text>`;
  s += `<text x="${(r + 6).toFixed(1)}" y="${T + 25}" ${FONT} style="fill: var(--muted)">${short ? HP_REAL + "; " + HP_ABOVE + " reach" : HP_ABOVE + " of " + HP_SKIES + " reach it"}</text>`;
  s += `<rect id="hp-hist-cursor" x="0" y="${T}" width="${bw.toFixed(1)}" height="${H - B - T}" style="fill: var(--ink)" opacity="0"/>`;
  svg.innerHTML = s;
  const cursor = svg.querySelector("#hp-hist-cursor");
  svg.onpointermove = ev => {
    const v = HP_BINS.from + (pointerX(svg, ev, W) - L) / (W - L - R) * (last - HP_BINS.from);
    const i = Math.max(0, Math.min(n - 1, Math.floor((v - HP_BINS.from) / HP_BINS.width)));
    const a = HP_BINS.from + i * HP_BINS.width, c = HP_BINS.counts[i];
    cursor.setAttribute("x", F.sx(a).toFixed(1)); cursor.setAttribute("opacity", "0.08");
    $("hp-hist-tip").textContent = `A− from ${a} to ${a + HP_BINS.width}: ${c} simulated sk${c === 1 ? "y" : "ies"}.` +
      (a <= HP_REAL && HP_REAL < a + HP_BINS.width ? ` The real sky is here, at ${HP_REAL}.` : "");
  };
  svg.onpointerdown = svg.onpointermove;
  svg.onpointerleave = () => cursor.setAttribute("opacity", "0");
}

// R1: p with the strongest spots taken away, from every sky alike and from the real sky alone.
function drawR1() {
  const svg = $("hp-r1"), W = chartWidth(svg), narrow = W < 560, H = narrow ? 260 : 290;
  const L = narrow ? 44 : 58, R = narrow ? 52 : 150, T = 14, B = 42;
  sizeChart(svg, W, H);
  const F = frame({ W, H, L, R, T, B,
                    x: { min: -0.3, max: 5.3, ticks: [0, 1, 2, 3, 5], label: "strongest spots taken away" },
                    y: { min: 0.002, max: 0.5, log: true, ticks: narrow ? [0.002, 0.01, 0.05, 0.2] : [0.002, 0.005, 0.01, 0.02, 0.05, 0.1, 0.2, 0.5], label: narrow ? "" : "p" } });
  let s = F.markup;
  const t = F.sy(0.05);
  s += `<line x1="${L}" x2="${W - R}" y1="${t.toFixed(1)}" y2="${t.toFixed(1)}" style="stroke: var(--muted); stroke-width: 1.2" stroke-dasharray="4 3"/>`;
  s += `<text x="${(L + 6).toFixed(1)}" y="${(t - 6).toFixed(1)}" ${FONT} style="fill: var(--muted)">0.05, agreed beforehand</text>`;
  const series = [
    { key: "fair", colour: "var(--cell)", dash: "", mark: dot, name: narrow ? "alike" : "every sky alike" },
    { key: "alone", colour: "var(--gold)", dash: "6 4", mark: diamond, name: narrow ? "alone" : "the real sky alone" },
  ];
  for (const sr of series) {
    const d = HP_R1.map((row, i) => `${i ? "L" : "M"}${F.sx(row.k).toFixed(1)} ${F.sy(row[sr.key]).toFixed(1)}`).join(" ");
    s += `<path d="${d}" style="fill: none; stroke: ${sr.colour}; stroke-width: 2; stroke-linejoin: round"${sr.dash ? ` stroke-dasharray="${sr.dash}"` : ""}/>`;
    for (const row of HP_R1) s += sr.mark(F.sx(row.k), F.sy(row[sr.key]), 5, sr.colour);
    const end = HP_R1[HP_R1.length - 1];
    s += `<text x="${(F.sx(end.k) + 10).toFixed(1)}" y="${(F.sy(end[sr.key]) + 4).toFixed(1)}" ${FONT} style="fill: var(--ink)">${sr.name}</text>`;
  }
  s += `<line id="hp-r1-cursor" x1="0" x2="0" y1="${T}" y2="${H - B}" style="stroke: var(--ink)" opacity="0"/>`;
  svg.innerHTML = s;
  const cursor = svg.querySelector("#hp-r1-cursor");
  svg.onpointermove = ev => {
    const x = pointerX(svg, ev, W);
    let best = HP_R1[0];
    for (const row of HP_R1) if (Math.abs(F.sx(row.k) - x) < Math.abs(F.sx(best.k) - x)) best = row;
    const cx = F.sx(best.k).toFixed(1);
    cursor.setAttribute("x1", cx); cursor.setAttribute("x2", cx); cursor.setAttribute("opacity", "0.35");
    $("hp-r1-tip").textContent = `${best.k} taken away: p = ${best.fair} from every sky alike; p = ${best.alone} from the real sky alone. The real sky's A− is then ${best.a}.`;
  };
  svg.onpointerdown = svg.onpointermove;
  svg.onpointerleave = () => cursor.setAttribute("opacity", "0");
}

// H3: the ten strongest spots' strengths, the real sky's against the simulated skies' median at each rank.
function drawRanks() {
  const svg = $("hp-ranks"), W = chartWidth(svg), narrow = W < 560, H = narrow ? 260 : 290;
  const L = narrow ? 44 : 58, R = narrow ? 56 : 132, T = 14, B = 42;
  sizeChart(svg, W, H);
  const F = frame({ W, H, L, R, T, B,
                    x: { min: 0.5, max: 10.5, ticks: [1, 2, 3, 4, 5, 6, 7, 8, 9, 10], label: "rank of the spot, strongest first" },
                    y: { min: -5.5, max: -4.0, ticks: [-5.5, -5, -4.5, -4], fmt: v => minus(v.toFixed(1)), label: narrow ? "" : "strength" } });
  let s = F.markup;
  for (const row of HP_RANKS) {
    const x = F.sx(row.rank);
    s += `<line x1="${x.toFixed(1)}" x2="${x.toFixed(1)}" y1="${F.sy(row.median).toFixed(1)}" y2="${F.sy(row.real).toFixed(1)}" style="stroke: var(--muted); stroke-width: 1.5"/>`;
    s += dot(x, F.sy(row.median), 5, "var(--cell)");
    s += diamond(x, F.sy(row.real), 5.5, "var(--gold)");
  }
  // the two series named at their right-hand ends, kept a line apart
  const end = HP_RANKS[HP_RANKS.length - 1], ex = F.sx(end.rank) + 12;
  const yReal = F.sy(end.real) + 4, yMed = Math.min(F.sy(end.median) + 4, yReal - 13);
  s += `<text x="${ex.toFixed(1)}" y="${yReal.toFixed(1)}" ${FONT} style="fill: var(--ink)">${narrow ? "real" : "the real sky"}</text>`;
  s += `<text x="${ex.toFixed(1)}" y="${yMed.toFixed(1)}" ${FONT} style="fill: var(--ink)">${narrow ? "median" : "simulated median"}</text>`;
  s += `<line id="hp-ranks-cursor" x1="0" x2="0" y1="${T}" y2="${H - B}" style="stroke: var(--ink)" opacity="0"/>`;
  svg.innerHTML = s;
  const cursor = svg.querySelector("#hp-ranks-cursor");
  svg.onpointermove = ev => {
    const k = Math.max(1, Math.min(10, Math.round(0.5 + (pointerX(svg, ev, W) - L) / (W - L - R) * 10 - 0.5 + 0.5)));
    const row = HP_RANKS[k - 1], cx = F.sx(k).toFixed(1);
    cursor.setAttribute("x1", cx); cursor.setAttribute("x2", cx); cursor.setAttribute("opacity", "0.35");
    $("hp-ranks-tip").textContent = `Rank ${k}, at l, b = ${row.lb[0]}°, ${row.lb[1]}°: the real sky ${minus(row.real)}; the simulated skies' median ${minus(row.median)}; ` +
      `${(100 * row.stronger).toFixed(1)}% of simulated skies have a stronger spot at this rank.`;
  };
  svg.onpointerdown = svg.onpointermove;
  svg.onpointerleave = () => cursor.setAttribute("opacity", "0");
}

numbersTable("hp-hist-table", ["A−, from", "to", "simulated skies"],
  HP_BINS.counts.map((c, i) => [String(HP_BINS.from + i * HP_BINS.width), String(HP_BINS.from + (i + 1) * HP_BINS.width), String(c)])
    .concat([["the real sky", "", String(HP_REAL)], ["95% of simulated skies below", "", String(HP_Q95)]]));
numbersTable("hp-r1-table", ["Spots taken away", "p, every sky alike", "p, the real sky alone", "The real sky's A−"],
  HP_R1.map(r => [String(r.k), String(r.fair), String(r.alone), String(r.a)]));
numbersTable("hp-ranks-table", ["Rank", "l, b", "The real sky", "Simulated median", "Simulated skies stronger"],
  HP_RANKS.map(r => [String(r.rank), `${r.lb[0]}°, ${r.lb[1]}°`, minus(r.real), minus(r.median), (100 * r.stronger).toFixed(1) + "%"]));

function drawHawking() { drawHist(); drawR1(); drawRanks(); }
drawHawking();
onRedraw(drawHawking);
