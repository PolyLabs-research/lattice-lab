// Grid paths: every square world of stages 0 to 2b whose limit is on the record, from the project's table of them,
// lab/sharp.json (PolyLabs-research/grid-paths at main). For each world: its kind, its stage, the kind's exact skewness
// ("skewness", to two decimals), the direction of its hazard ("hazard": f falls, l level, r rises, m rises then
// falls), and its limit read with the power of the approach held at -2/3, with its error ("limit", "error", to four
// decimals). The number after each row is the line of that world's "limit" in lab/sharp.json. Gamma numbers of shape
// 0.25 (sharp.json:213), where the loop gave no limit ("read": false), are left out. The coin with p = 0.8 reads
// 1.0000 and is in the table, not drawn (DRAWN below), so that the other 48 are not squeezed into a tenth of the chart.
const WORLDS = [
  ["exponential", "0", 2.00, "l", 1.9995, 0.0017],  // :11
  ["geometric, q = 0.1", "0", 3.48, "l", 2.0005, 0.0021],  // :32
  ["geometric, q = 0.2", "0", 2.68, "l", 2.0002, 0.0018],  // :53
  ["geometric, q = 0.3", "0", 2.37, "l", 1.9989, 0.0018],  // :74
  ["geometric, q = 0.4", "0", 2.21, "l", 2.0009, 0.0018],  // :95
  ["geometric, q = 0.5", "0", 2.12, "l", 2.0013, 0.0017],  // :116
  ["geometric, q = 0.6", "0", 2.07, "l", 2.0001, 0.0018],  // :137
  ["geometric, q = 0.7", "0", 2.03, "l", 2.0018, 0.0017],  // :158
  ["geometric, q = 0.8", "0", 2.01, "l", 1.9974, 0.0017],  // :179
  ["geometric, q = 0.9", "0", 2.00, "l", 2.0000, 0.0017],  // :200
  ["gamma, shape 0.354", "1", 3.36, "f", 2.0834, 0.0021],  // :242
  ["gamma, shape 0.5", "1", 2.83, "f", 2.0577, 0.0018],  // :263
  ["gamma, shape 0.707", "1", 2.38, "f", 2.0322, 0.0019],  // :284
  ["gamma, shape 1 (exponential)", "1", 2.00, "l", 2.0028, 0.0017],  // :305
  ["gamma, shape 1.414", "1", 1.68, "r", 1.9712, 0.0016],  // :326
  ["gamma, shape 2", "1", 1.41, "r", 1.9439, 0.0015],  // :347
  ["gamma, shape 2.828", "1", 1.19, "r", 1.9184, 0.0014],  // :368
  ["gamma, shape 4", "1", 1.00, "r", 1.8933, 0.0014],  // :389
  ["gamma, shape 5.657", "1", 0.84, "r", 1.8753, 0.0013],  // :410
  ["gamma, shape 8", "1", 0.71, "r", 1.8530, 0.0012],  // :431
  ["gamma, shape 11.31", "1", 0.59, "r", 1.8390, 0.0012],  // :452
  ["gamma, shape 16", "1", 0.50, "r", 1.8235, 0.0012],  // :473
  ["gamma, shape 22.63", "1", 0.42, "r", 1.8106, 0.0012],  // :494
  ["gamma, shape 32", "1", 0.35, "r", 1.8006, 0.0011],  // :515
  ["bell curve", "1", 0.00, "r", 1.7404, 0.0011],  // :534
  ["Weibull, c = 0.8", "2", 2.81, "f", 2.0611, 0.0018],  // :555
  ["two exponentials mixed (averages 1 and 4)", "2", 2.80, "f", 2.0561, 0.0020],  // :577
  ["Lomax, alpha = 8", "2", 3.12, "f", 2.0770, 0.0022],  // :598
  ["negative binomial, r = 0.5, q = 0.5", "2", 3.00, "f", 2.0478, 0.0020],  // :620
  ["Weibull, c = 1.5", "2", 1.07, "r", 1.9051, 0.0014],  // :641
  ["Weibull, c = 3", "2", 0.17, "r", 1.7700, 0.0011],  // :662
  ["negative binomial, r = 3, q = 0.5", "2", 1.22, "r", 1.9200, 0.0014],  // :684
  ["Poisson, average 2", "2", 0.71, "r", 1.8457, 0.0012],  // :705
  ["negative binomial, r = 1, q = 0.35 (geometric)", "2", 2.28, "l", 1.9981, 0.0017],  // :727
  ["coin, p = 0.1", "2b", 2.67, "r", 1.9342, 0.0018],  // :748
  ["coin, p = 0.03", "2b", 5.51, "r", 1.9794, 0.0025],  // :769
  ["Poisson, average 0.15", "2b", 2.58, "r", 1.9571, 0.0018],  // :790
  ["negative binomial, r = 2, q = 0.1", "2b", 2.46, "r", 1.9776, 0.0018],  // :812
  ["fair coin", "2b", 0.00, "r", 1.6394, 0.0009],  // :833
  ["coin, p = 0.8", "2b", -1.50, "r", 1.0000, 0.0001],  // :854
  ["uniform", "2b", 0.00, "r", 1.7254, 0.0009],  // :873
  ["triangular", "2b", 0.00, "r", 1.7359, 0.0010],  // :892
  ["logistic", "2b", 0.00, "r", 1.7494, 0.0011],  // :911
  ["Laplace", "2b", 0.00, "r", 1.7561, 0.0013],  // :930
  ["lognormal, sigma = 0.5", "2b", 1.75, "m", 1.9787, 0.0017],  // :951
  ["Gumbel", "2b", 1.14, "r", 1.9113, 0.0014],  // :970
  ["half-normal", "2b", 1.00, "r", 1.8954, 0.0014],  // :989
  ["beta (2, 5)", "2b", 0.60, "r", 1.8385, 0.0012],  // :1011
  ["beta (5, 2)", "2b", -0.60, "r", 1.6101, 0.0008],  // :1033
].map(([name, stage, skew, hazard, limit, error]) => ({ name, stage, skew, hazard, limit, error }));
const DRAWN = WORLDS.filter(w => w.limit > 1.5);

// Each direction of hazard has its own shape as well as its colour: up for falling (the side above 2), down for
// rising, a ring for no memory, a diamond for the one kind whose hazard rises and then falls.
const HAZARD = {
  f: { word: "falls", colour: "var(--cell)" },
  l: { word: "is level (no memory)", colour: "var(--ink)" },
  r: { word: "rises", colour: "var(--gold)" },
  m: { word: "rises, then falls", colour: "var(--muted)" },
};
function mark(h, x, y, r) {
  const c = HAZARD[h].colour, f = v => v.toFixed(1);
  if (h === "f") return `<path d="M${f(x)} ${f(y - 1.2 * r)} L${f(x + r)} ${f(y + 0.75 * r)} L${f(x - r)} ${f(y + 0.75 * r)} Z" style="fill: ${c}"/>`;
  if (h === "r") return `<path d="M${f(x)} ${f(y + 1.2 * r)} L${f(x + r)} ${f(y - 0.75 * r)} L${f(x - r)} ${f(y - 0.75 * r)} Z" style="fill: ${c}"/>`;
  if (h === "l") return `<circle cx="${f(x)}" cy="${f(y)}" r="${f(0.85 * r)}" style="fill: none; stroke: ${c}; stroke-width: 1.6"/>`;
  return `<path d="M${f(x)} ${f(y - r)} L${f(x + r)} ${f(y)} L${f(x)} ${f(y + r)} L${f(x - r)} ${f(y)} Z" style="fill: none; stroke: ${c}; stroke-width: 1.6"/>`;
}
const reading = w => `${w.name}, stage ${w.stage}: skewness ${w.skew.toFixed(2)}, limit ${w.limit.toFixed(4)} ± ${w.error.toFixed(4)}; its hazard ${HAZARD[w.hazard].word}.`;

function drawSides() {
  const svg = $("gp-chart"), W = chartWidth(svg), narrow = W < 560, H = narrow ? 320 : 360;
  const L = narrow ? 40 : 58, R = narrow ? 12 : 20, T = 14, B = 42, r = narrow ? 4 : 4.6;
  sizeChart(svg, W, H);
  const F = frame({ W, H, L, R, T, B,
                    x: { min: -0.8, max: 5.8, ticks: [0, 1, 2, 3, 4, 5], label: "skewness of the kind of number" },
                    y: { min: 1.58, max: 2.12, ticks: [1.6, 1.7, 1.8, 1.9, 2.0, 2.1], fmt: v => v.toFixed(1), label: narrow ? "" : "limit, square grid" } });
  let s = F.markup;
  s += `<line x1="${L}" x2="${W - R}" y1="${F.sy(2).toFixed(1)}" y2="${F.sy(2).toFixed(1)}" style="stroke: var(--ink); stroke-width: 1.4" stroke-dasharray="5 4" opacity="0.7"/>`;
  // the filled marks first, so that the rings and the diamond stay visible on top of them
  for (const h of ["r", "f", "m", "l"]) {
    for (const w of DRAWN) if (w.hazard === h) s += mark(h, F.sx(w.skew), F.sy(w.limit), r);
  }
  s += `<circle id="gp-cursor" cx="0" cy="0" r="${(2.2 * r).toFixed(1)}" style="fill: none; stroke: var(--ink); stroke-width: 1.2" opacity="0"/>`;
  svg.innerHTML = s;
  const cursor = svg.querySelector("#gp-cursor");
  svg.onpointermove = ev => {
    const box = svg.getBoundingClientRect(), x = pointerX(svg, ev, W), y = ((ev.clientY - box.top) / box.height) * H;
    let best = DRAWN[0], dist = Infinity;
    for (const w of DRAWN) {
      const d = Math.hypot(F.sx(w.skew) - x, F.sy(w.limit) - y);
      if (d < dist) { dist = d; best = w; }
    }
    cursor.setAttribute("cx", F.sx(best.skew).toFixed(1));
    cursor.setAttribute("cy", F.sy(best.limit).toFixed(1));
    cursor.setAttribute("opacity", "0.6");
    $("gp-tip").textContent = reading(best);
  };
  svg.onpointerdown = svg.onpointermove;  // a tap reads a mark too
  svg.onpointerleave = () => cursor.setAttribute("opacity", "0");
}

numbersTable("gp-table", ["Kind", "Stage", "Skewness", "Hazard", "Limit"],
  WORLDS.map(w => [w.name, w.stage, w.skew.toFixed(2), HAZARD[w.hazard].word, `${w.limit.toFixed(4)} ± ${w.error.toFixed(4)}`]));

drawSides();
onRedraw(drawSides);

// ---- Off the square: two worlds from the square to 1 by 181 (stages 3 and 3b) ----
// Limits read with the power of the approach held at -2/3, as PolyLabs-research/grid-paths (main) gives them, to four
// decimals: docs/stage-3.md:44-54 (the square to 1 by 32, gamma of shape 0.354 and the bell curve) and
// docs/stage-3b.md:44-48 (the bell curve from 1 by 45 to 1 by 181). k numbers the proportion: a grid has 2^(k/2)
// columns for each row, and "by" is how the record writes that. The bell curve's limits at 1 by 4 and 1 by 32 are the
// ones the record gives in brackets ("not read": the loop gave no limit there; unread: true). The solved worlds are from
// docs/stage-3.md:57-58 (1 by 4, 16, 64) and docs/stage-3b.md:50-51 (1 by 128, 181). Its errors, 0.0010 to 0.0032,
// are too small to draw at this scale.
const DIR = [
  { k: 0, by: "the square", gamma: [2.0834, 0.0021], bell: [1.7404, 0.0011] },
  { k: 1, by: "1 by 1.41", gamma: [2.0846, 0.0021], bell: [1.7438, 0.0010] },
  { k: 2, by: "1 by 2", gamma: [2.0798, 0.0021], bell: [1.7508, 0.0010] },
  { k: 3, by: "1 by 2.83", gamma: [2.0805, 0.0021], bell: [1.7608, 0.0012] },
  { k: 4, by: "1 by 4", gamma: [2.0734, 0.0022], bell: [1.7763, 0.0012], unread: true, solved: ["geometric, q = 0.5", 2.0014, 0.0019] },
  { k: 5, by: "1 by 5.66", gamma: [2.0729, 0.0023], bell: [1.7921, 0.0013] },
  { k: 6, by: "1 by 8", gamma: [2.0654, 0.0023], bell: [1.8111, 0.0015] },
  { k: 7, by: "1 by 11.3", gamma: [2.0645, 0.0025], bell: [1.8299, 0.0016] },
  { k: 8, by: "1 by 16", gamma: [2.0605, 0.0026], bell: [1.8490, 0.0018], solved: ["exponential", 2.0024, 0.0024] },
  { k: 9, by: "1 by 22.6", gamma: [2.0529, 0.0028], bell: [1.8675, 0.0020] },
  { k: 10, by: "1 by 32", gamma: [2.0473, 0.0029], bell: [1.8814, 0.0021], unread: true },
  { k: 11, by: "1 by 45", bell: [1.8986, 0.0017] },
  { k: 12, by: "1 by 64", bell: [1.9149, 0.0020], solved: ["geometric, q = 0.5", 1.9985, 0.0032] },
  { k: 13, by: "1 by 91", bell: [1.9225, 0.0021] },
  { k: 14, by: "1 by 128", bell: [1.9330, 0.0024], solved: ["exponential", 2.0017, 0.0027] },
  { k: 15, by: "1 by 181", bell: [1.9431, 0.0028], solved: ["geometric, q = 0.5", 1.9965, 0.0031] },
];
const dirColumns = row => 2 ** (row.k / 2);
const plusMinus = ([v, e]) => `${v.toFixed(4)} ± ${e.toFixed(4)}`;
// Marks with a ring of the page's colour, so that they stand off the lines and each other.
function hazardTriangle(x, y, r, up, colour, hollow) {
  const f = v => v.toFixed(1), d = up ? 1 : -1;
  return `<path d="M${f(x)} ${f(y - d * 1.25 * r)} L${f(x + 1.1 * r)} ${f(y + d * 0.8 * r)} L${f(x - 1.1 * r)} ${f(y + d * 0.8 * r)} Z" ` +
    `style="fill: ${hollow ? "var(--paper)" : colour}; stroke: ${hollow ? colour : "var(--paper)"}; stroke-width: 2; stroke-linejoin: round"/>`;
}
const solvedRing = (x, y, r) => `<circle cx="${x.toFixed(1)}" cy="${y.toFixed(1)}" r="${r}" style="fill: var(--paper); stroke: var(--ink); stroke-width: 2"/>`;

function drawDirections() {
  const svg = $("gp-dir"), W = chartWidth(svg), narrow = W < 560, H = narrow ? 300 : 340;
  const L = narrow ? 40 : 58, R = narrow ? 14 : 24, T = 14, B = 42, r = narrow ? 4.5 : 5;
  sizeChart(svg, W, H);
  const F = frame({ W, H, L, R, T, B,
                    x: { min: 0.84, max: 215, log: true, ticks: narrow ? [1, 4, 16, 64] : [1, 2, 4, 8, 16, 32, 64, 128],
                         label: narrow ? "columns per row (1: the square)" : "columns for each row of the grid, on a log scale (1: the square)" },
                    y: { min: 1.70, max: 2.12, ticks: [1.7, 1.8, 1.9, 2.0, 2.1], fmt: v => v.toFixed(1), label: narrow ? "" : "limit" } });
  let s = F.markup;
  const two = F.sy(2);
  s += `<line x1="${L}" x2="${W - R}" y1="${two.toFixed(1)}" y2="${two.toFixed(1)}" style="stroke: var(--ink); stroke-width: 1.4" stroke-dasharray="5 4" opacity="0.7"/>`;
  const series = [
    { key: "gamma", up: true, colour: "var(--cell)", dash: "", name: narrow ? "gamma 0.354" : "gamma, shape 0.354" },
    { key: "bell", up: false, colour: "var(--gold)", dash: "6 4", name: "bell curve" },
  ];
  for (const sr of series) {
    const rows = DIR.filter(row => row[sr.key]);
    const d = rows.map((row, i) => `${i ? "L" : "M"}${F.sx(dirColumns(row)).toFixed(1)} ${F.sy(row[sr.key][0]).toFixed(1)}`).join(" ");
    s += `<path d="${d}" style="fill: none; stroke: ${sr.colour}; stroke-width: 2; stroke-linejoin: round"${sr.dash ? ` stroke-dasharray="${sr.dash}"` : ""}/>`;
    for (const row of rows) s += hazardTriangle(F.sx(dirColumns(row)), F.sy(row[sr.key][0]), r, sr.up, sr.colour, sr.key === "bell" && row.unread);
    // each line named at its right-hand end: gamma above its end, where the line has come down from, the bell curve
    // below its end, where it has come up from (further below on a phone, where the line climbs more steeply)
    const end = rows[rows.length - 1], ex = F.sx(dirColumns(end)), ey = F.sy(end[sr.key][0]);
    s += sr.up
      ? `<text x="${(ex + 8).toFixed(1)}" y="${(ey - 10).toFixed(1)}" ${FONT} style="fill: var(--ink)">${sr.name}</text>`
      : `<text x="${(ex + 4).toFixed(1)}" y="${(ey + (narrow ? 40 : 24)).toFixed(1)}" ${FONT} text-anchor="end" style="fill: var(--ink)">${sr.name}</text>`;
  }
  for (const row of DIR) if (row.solved) s += solvedRing(F.sx(dirColumns(row)), F.sy(row.solved[1]), narrow ? 3.8 : 4.2);
  s += `<text x="${(L + 6).toFixed(1)}" y="${(two + 16).toFixed(1)}" ${FONT} style="fill: var(--muted)">${narrow ? "2" : "2, the solved kinds' limit"}</text>`;
  s += `<line id="gp-dir-cursor" x1="0" x2="0" y1="${T}" y2="${H - B}" style="stroke: var(--ink)" opacity="0"/>`;
  svg.innerHTML = s;
  const cursor = svg.querySelector("#gp-dir-cursor");
  svg.onpointermove = ev => {
    const x = pointerX(svg, ev, W);
    let best = DIR[0];
    for (const row of DIR) if (Math.abs(F.sx(dirColumns(row)) - x) < Math.abs(F.sx(dirColumns(best)) - x)) best = row;
    const cx = F.sx(dirColumns(best)).toFixed(1);
    cursor.setAttribute("x1", cx); cursor.setAttribute("x2", cx); cursor.setAttribute("opacity", "0.35");
    $("gp-dir-tip").textContent = `${best.by[0].toUpperCase() + best.by.slice(1)}: ` +
      (best.gamma ? `gamma (shape 0.354) ${plusMinus(best.gamma)}; ` : "gamma not run this thin; ") +
      `bell curve ${plusMinus(best.bell)}${best.unread ? " (the loop gave no limit here: the sharper reading alone)" : ""}` +
      (best.solved ? `; solved, ${best.solved[0]}, ${plusMinus(best.solved.slice(1))}.` : ".");
  };
  svg.onpointerdown = svg.onpointermove;
  svg.onpointerleave = () => cursor.setAttribute("opacity", "0");
}

numbersTable("gp-dir-table", ["Grid", "Gamma, shape 0.354", "Bell curve", "Solved world"],
  DIR.map(row => [row.by, row.gamma ? plusMinus(row.gamma) : "not run", plusMinus(row.bell) + (row.unread ? " (the loop gave none)" : ""),
                  row.solved ? `${row.solved[0]}: ${plusMinus(row.solved.slice(1))}` : ""]));

// ---- How far from 2: every fresh world whose limit a formula gave before its run (stages 4 and 11 to 14) ----
// From the stage write-ups of PolyLabs-research/grid-paths (main), to four decimals: what the formula said, the
// limit found, and the two apart (found minus formula, as each write-up gives it, from the unrounded values), with the
// test's own reading in its errors where it had one ("test", written as the write-up writes it). Stage 4,
// docs/stage-4.md:120-131 (bound 0.006, :133), the measured limit's error as given there. Stages 11 to 14 (bound 3 of the test's errors): docs/stage-11.md:103-108,
// docs/stage-12.md:62-67, docs/stage-13.md:61-63 and docs/stage-14.md:77-82; the measured limit's error from each
// study's records ("error" in the detail of studies/parabola, whole, tails and above-two/records.jsonl:1), rounded to
// four decimals here.
const PRED_STAGES = {
  4: { wide: "Stage 4 · the first-order formula, nothing fitted", short: "4 · first-order formula", formula: "the formula" },
  11: { wide: "Stage 11 · the parabola, its curvature from the bell curve", short: "11 · the parabola", formula: "the parabola" },
  12: { wide: "Stage 12 · whole numbers, at their jittered partner's skewness", short: "12 · jittered partner", formula: "the partner" },
  13: { wide: "Stage 13 · the tail term at skewness 0", short: "13 · tail term at skewness 0", formula: "the rule" },
  14: { wide: "Stage 14 · the cubic term above skewness 2", short: "14 · cubic, above skewness 2", formula: "the cubic" },
};
const PRED = [
  // stage, the world, its label where the chart is wide and where it is narrow, grid, formula, found, error, apart, test,
  // and the verdict the write-up gives (true: held)
  [4, "gamma, shape 0.85", "gamma, shape 0.85", "gamma 0.85", "square", 2.0141, 2.0132, 0.0012, -0.0008, null, true],
  [4, "gamma, shape 1.2", "gamma, shape 1.2", "gamma 1.2", "square", 1.9855, 1.9847, 0.0011, -0.0008, null, true],
  [4, "Weibull, c = 0.9", "Weibull, c = 0.9", "Weibull 0.9", "square", 2.0277, 2.0260, 0.0013, -0.0017, null, true],
  [4, "Weibull, c = 1.12", "Weibull, c = 1.12", "Weibull 1.12", "square", 1.9733, 1.9709, 0.0011, -0.0024, null, true],
  [4, "eased exponential, bend 0.4", "eased, bend 0.4", "eased 0.4", "square", 2.0277, 2.0269, 0.0013, -0.0009, null, true],
  [4, "eased exponential, bend −0.4", "eased, bend −0.4", "eased −0.4", "square", 1.9773, 1.9780, 0.0011, 0.0007, null, true],
  [4, "wavy exponential, wave 0.25 (its hazard rises and falls by turns)", "wavy, wave 0.25", "wavy 0.25", "square", 1.9689, 1.9648, 0.0012, -0.0041, null, true],
  [4, "wavy exponential, wave −0.25 (its hazard rises and falls by turns)", "wavy, wave −0.25", "wavy −0.25", "square", 2.0311, 2.0259, 0.0012, -0.0052, null, true],
  [4, "Weibull, c = 0.9", "Weibull, c = 0.9, 1 by 4", "Weibull 0.9 1/4", "1 by 4", 2.0246, 2.0214, 0.0014, -0.0032, null, true],
  [4, "Weibull, c = 0.9", "Weibull, c = 0.9, 1 by 16", "Weibull 0.9 1/16", "1 by 16", 2.0177, 2.0182, 0.0018, 0.0004, null, true],
  [4, "eased exponential, bend −0.4", "eased, bend −0.4, 1 by 4", "eased −0.4 1/4", "1 by 4", 1.9798, 1.9804, 0.0012, 0.0006, null, true],
  [4, "eased exponential, bend −0.4", "eased, bend −0.4, 1 by 16", "eased −0.4 1/16", "1 by 16", 1.9855, 1.9861, 0.0016, 0.0006, null, true],
  [11, "lognormal, σ 0.314", "lognormal, σ 0.314", "lognormal", "square", 1.8934, 1.8950, 0.0010, 0.0016, "1.3", true],
  [11, "beta (3, 4.91), bounded", "beta (3, 4.91)", "beta (3, 4.91)", "square", 1.7912, 1.7902, 0.0008, -0.0010, "0.7", true],
  [11, "Weibull, c = 1.836", "Weibull, c = 1.836, 1 by 8", "Weibull 1/8", "1 by 8", 1.8960, 1.8993, 0.0012, 0.0033, "2.0", true],
  [11, "lognormal, σ 0.382", "lognormal, σ 0.382, 1 by 5.66", "lognormal 1/5.66", "1 by 5.66", 1.9382, 1.9364, 0.0012, -0.0018, "1.2", true],
  [11, "gamma, shape 64", "gamma, shape 64, 1 by 16", "gamma 1/16", "1 by 16", 1.8727, 1.8718, 0.0013, -0.0009, "0.4", true],
  [11, "half-normal", "half-normal, 1 by 22.6", "half-normal 1/22.6", "1 by 22.6", 1.9426, 1.9450, 0.0016, 0.0024, "1.2", true],
  [12, "Poisson, average 0.7", "Poisson 0.7", "Poisson 0.7", "square", 1.8947, 1.8965, 0.0010, 0.0019, "1.5", true],
  [12, "Poisson, average 1.5", "Poisson 1.5", "Poisson 1.5", "square", 1.8599, 1.8596, 0.0009, -0.0004, "0.3", true],
  [12, "negative binomial (2, 0.4)", "neg. binomial (2, 0.4)", "neg. binomial", "square", 1.9505, 1.9539, 0.0011, 0.0034, "2.6", true],
  [12, "Poisson, average 0.5", "Poisson 0.5, 1 by 4", "Poisson 0.5 1/4", "1 by 4", 1.9204, 1.9218, 0.0011, 0.0013, "1.0", true],
  [12, "negative binomial (5, 0.3)", "neg. binomial (5, 0.3), 1 by 8", "neg. binomial 1/8", "1 by 8", 1.9224, 1.9249, 0.0013, 0.0024, "1.6", true],
  [12, "negative binomial (1.5, 0.5)", "neg. binomial (1.5, 0.5), 1 by 16", "neg. binomial 1/16", "1 by 16", 1.9807, 1.9780, 0.0016, -0.0027, "1.4", true],
  [13, "beta (2, 2)", "beta (2, 2)", "beta (2, 2)", "square", 1.7308, 1.7308, 0.0007, 0.0000, "0.04", true],
  [13, "generalized normal, shape 4", "generalized normal, shape 4", "gen. normal 4", "square", 1.7324, 1.7316, 0.0007, -0.0008, "0.5", true],
  [13, "Student's t, 6 degrees of freedom", "Student's t (6)", "Student's t (6)", "square", 1.7522, 1.7584, 0.0009, 0.0062, "3.6", false],
  [14, "Weibull, c = 0.75", "Weibull, c = 0.75", "Weibull 0.75", "square", 2.0717, 2.0790, 0.0015, 0.0073, "3.9", false],
  [14, "lognormal, σ 0.7", "lognormal, σ 0.7, 1 by 2", "lognormal 1/2", "1 by 2", 2.0588, 2.0603, 0.0015, 0.0015, "0.8", true],
  [14, "Lomax, alpha = 10", "Lomax, alpha = 10, 1 by 4", "Lomax 1/4", "1 by 4", 2.0508, 2.0528, 0.0015, 0.0020, "1.2", true],
  [14, "gamma, shape 0.4", "gamma, shape 0.4, 1 by 8", "gamma 1/8", "1 by 8", 2.0607, 2.0596, 0.0017, -0.0011, "0.5", true],
  [14, "mixed exponential (0.2, 3)", "mixed exponential (0.2, 3)", "mixed exp.", "square", 2.0905, 2.1012, 0.0016, 0.0107, "4.7", false],
  [14, "eased exponential, bend 0.8", "eased exponential 0.8, 1 by 16", "eased 0.8 1/16", "1 by 16", 2.0357, 2.0337, 0.0017, -0.0020, "1.0", true],
].map(([stage, name, wide, short, grid, said, found, error, apart, test, held]) => ({ stage, name, wide, short, grid, said, found, error, apart, test, held }));
const signedDiff = v => (v > 0 ? "+" : v < 0 ? "−" : "") + Math.abs(v).toFixed(4);
const predVerdict = p => p.test === null
  ? (p.held ? "held: inside the registered 0.006" : "failed: outside the registered 0.006")
  : `${p.held ? "held" : "failed"}: ${p.test} of the test's errors, against a bound of 3`;

function drawPredictions() {
  const svg = $("gp-pred"), W = chartWidth(svg), narrow = W < 560;
  const L = narrow ? 132 : 236, R = narrow ? 12 : 24, T = 4, B = 44, rowH = 16, headH = 24, r = narrow ? 4.5 : 5;
  // the rows, a stage at a time under a heading, top to bottom
  const groups = [];
  let y = T;
  for (const p of PRED) {
    if (!groups.length || groups[groups.length - 1].stage !== p.stage) {
      groups.push({ stage: p.stage, head: y + 16, top: y + headH - 2, rows: [] });
      y += headH;
    }
    groups[groups.length - 1].rows.push({ p, y: y + rowH / 2 });
    y += rowH;
  }
  for (const g of groups) g.bottom = g.rows[g.rows.length - 1].y + rowH / 2;
  const H = y + 6 + B;
  sizeChart(svg, W, H);
  // on a phone: fewer ticks, no plus signs, and only as much room either side as the bars need
  const ticks = narrow ? [-0.005, 0, 0.005, 0.01] : [-0.006, -0.003, 0, 0.003, 0.006, 0.009, 0.012];
  const tick = v => v === 0 ? "0" : narrow ? (v < 0 ? "−" : "") + String(Math.abs(v)) : (v < 0 ? "−" : "+") + Math.abs(v).toFixed(3);
  const F = frame({ W, H, L, R, T, B,
                    x: { min: narrow ? -0.0068 : -0.0075, max: narrow ? 0.0126 : 0.0135, ticks, fmt: tick,
                         label: narrow ? "measured minus predicted" : "the limit measured, minus the one the formula gave before the run" },
                    y: { min: 0, max: 1, ticks: [] } });
  let s = F.markup;
  for (const g of groups) {
    const st = PRED_STAGES[g.stage];
    s += `<text x="0" y="${g.head}" ${FONT} font-weight="600" style="fill: var(--ink)">${narrow ? st.short : st.wide}</text>`;
    for (const t of ticks) {
      s += `<line x1="${F.sx(t).toFixed(1)}" x2="${F.sx(t).toFixed(1)}" y1="${g.top}" y2="${g.bottom}" style="stroke: var(--line); stroke-width: 1"/>`;
    }
    s += `<line x1="${F.sx(0).toFixed(1)}" x2="${F.sx(0).toFixed(1)}" y1="${g.top}" y2="${g.bottom}" style="stroke: var(--ink); stroke-width: 1.4" stroke-dasharray="5 4" opacity="0.7"/>`;
    for (const { p, y: cy } of g.rows) {
      s += `<text x="${L - 10}" y="${(cy + 4).toFixed(1)}" text-anchor="end" ${FONT} style="fill: var(--ink)">${narrow ? p.short : p.wide}</text>`;
      const colour = p.held ? "var(--cell)" : "var(--gold)", x0 = F.sx(p.apart - p.error), x1 = F.sx(p.apart + p.error), x = F.sx(p.apart);
      s += `<line x1="${x0.toFixed(1)}" x2="${x1.toFixed(1)}" y1="${cy.toFixed(1)}" y2="${cy.toFixed(1)}" style="stroke: ${colour}; stroke-width: 2"/>`;
      s += p.held
        ? `<circle cx="${x.toFixed(1)}" cy="${cy.toFixed(1)}" r="${r}" style="fill: ${colour}; stroke: var(--paper); stroke-width: 2"/>`
        : `<rect x="${(x - 0.8 * r).toFixed(1)}" y="${(cy - 0.8 * r).toFixed(1)}" width="${(1.6 * r).toFixed(1)}" height="${(1.6 * r).toFixed(1)}" transform="rotate(45 ${x.toFixed(1)} ${cy.toFixed(1)})" style="fill: ${colour}; stroke: var(--paper); stroke-width: 2"/>`;
      if (!p.held && (!narrow || W - R - x1 > 50)) {
        // named where there is room: past the end of its bar, or else before its start; on a phone only past its
        // end, so as not to cross the dashed line, and otherwise by its mark and the legend alone
        const right = W - R - x1 > 50;
        s += `<text x="${(right ? x1 + 7 : x0 - 7).toFixed(1)}" y="${(cy + 4).toFixed(1)}" ${FONT} text-anchor="${right ? "start" : "end"}" style="fill: var(--ink)">failed</text>`;
      }
    }
  }
  s += `<rect id="gp-pred-cursor" x="0" y="0" width="${W}" height="${rowH}" style="fill: var(--ink)" opacity="0"/>`;
  svg.innerHTML = s;
  const cursor = svg.querySelector("#gp-pred-cursor"), rows = groups.flatMap(g => g.rows);
  svg.onpointermove = ev => {
    const box = svg.getBoundingClientRect(), py = ((ev.clientY - box.top) / box.height) * H;
    let best = rows[0];
    for (const row of rows) if (Math.abs(row.y - py) < Math.abs(best.y - py)) best = row;
    const p = best.p, st = PRED_STAGES[p.stage];
    cursor.setAttribute("y", (best.y - rowH / 2).toFixed(1)); cursor.setAttribute("opacity", "0.07");
    $("gp-pred-tip").textContent = `Stage ${p.stage}, ${p.name}, ${p.grid === "square" ? "on the square" : "at " + p.grid}: ` +
      `${st.formula} said ${p.said.toFixed(4)}, and it read ${p.found.toFixed(4)} ± ${p.error.toFixed(4)}, ` +
      (p.apart === 0 ? "on it to four decimals" : `${Math.abs(p.apart).toFixed(4)} ${p.apart > 0 ? "above" : "below"} it`) + `. ${predVerdict(p)[0].toUpperCase() + predVerdict(p).slice(1)}.`;
  };
  svg.onpointerdown = svg.onpointermove;
  svg.onpointerleave = () => cursor.setAttribute("opacity", "0");
}

// three columns, so that the table fits a phone's width
numbersTable("gp-pred-table", ["Stage: world", "Formula; measured", "Apart, and the verdict"],
  PRED.map(p => [`${p.stage}: ${p.name}, ${p.grid === "square" ? "on the square" : "at " + p.grid}`,
                 `${p.said.toFixed(4)}; ${p.found.toFixed(4)} ± ${p.error.toFixed(4)}`, `${signedDiff(p.apart)}; ${predVerdict(p)}`]));

function drawMore() { drawDirections(); drawPredictions(); }
drawMore();
onRedraw(drawMore);
