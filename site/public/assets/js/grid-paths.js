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
