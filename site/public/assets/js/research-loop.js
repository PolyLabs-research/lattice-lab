// Research loop: the first new question, settling times at L = 1024, from research-loop's
// examples/settling-times-large/README.md: the measured means and the two laws' recorded
// predictions from its tables "What happened" (five rules tested in the registered run) and
// "Completion" (three rules completed after the verdict), and each law's p on one rule alone from
// lab/reports/settling-times-large-0.md ("Held-out tests") and the completion table. Each law was
// fitted at L = 8 to 512 and its prediction for L = 1024 recorded before any soup of that size ran.
// The percentages are worked out here, (measured - predicted) / predicted, as the page says.
// A p of "below 0.00025" is the least the simulated test can give (4,000 simulations).
const RULES = [
  { name: "square, B3567/S248", rule: "square.B3567-S248", m: 385.9, se: "2.0", log: 402.0, logP: "0.023", eased: 415.2, easedP: "0.001", tested: true },
  { name: "square, B358/S034", rule: "square.B358-S034", m: 214.4, se: "1.4", log: 226.8, logP: "below 0.00025", eased: 226.0, easedP: "0.00075", tested: true },
  { name: "triangle by edge, B123/S012", rule: "triangle-edge.B123-S012", m: 88.8, se: "0.6", log: 92.5, logP: "below 0.00025", eased: 87.8, easedP: "0.35", tested: true },
  { name: "triangle by edge and vertex, B2.5.7.8.10", rule: "triangle-edge-vertex.B2.5.7.8.10-S0.2.7.8.9.10.11", m: 59.8, se: "0.4", log: 57.1, logP: "0.088", eased: 67.3, easedP: "below 0.00025", tested: true },
  { name: "triangle by edge and vertex, B3.7.8.9", rule: "triangle-edge-vertex.B3.7.8.9-S0.5.6.9.12", m: 193.9, se: "1.7", log: 201.0, logP: "0.0032", eased: 192.9, easedP: "0.75", tested: true },
  { name: "hexagon, B1/S126", rule: "hexagon.B1-S126", m: 44.6, se: "0.4", log: 46.2, logP: "0.001", eased: 45.2, easedP: "0.28", tested: false },
  { name: "hexagon, B134/S01345", rule: "hexagon.B134-S01345", m: 42.9, se: "0.6", log: 42.1, logP: "0.11", eased: 41.9, easedP: "0.086", tested: false },
  { name: "triangle by edge, B23/S013", rule: "triangle-edge.B23-S013", m: 55.7, se: "0.5", log: 57.5, logP: "0.002", eased: 56.0, easedP: "0.76", tested: false },
];
const GROUPS = [
  { head: "tested in the registered run", rows: RULES.filter(r => r.tested) },
  { head: "completed after the verdict", rows: RULES.filter(r => !r.tested) },
];
const off = (m, p) => (100 * (m - p)) / p;
const pct = v => (v > 0.05 ? "+" : v < -0.05 ? "−" : "") + Math.abs(v).toFixed(1) + "%";
const passes = p => !p.startsWith("below") && Number(p) >= 0.01;
const pText = p => (p.startsWith("below") ? "p " : "p = ") + p;

function drawChart() {
  const svg = $("rl-chart"), W = chartWidth(svg), narrow = W < 560;
  // on a phone each rule's name sits above its track; on a wide screen, to its left
  const L = narrow ? 10 : 300, R = narrow ? 14 : 24, T = 6, B = 44, rowH = narrow ? 46 : 34, headH = 28;
  const rows = [], heads = [];
  let y = T;
  for (const g of GROUPS) {
    heads.push({ text: g.head, top: y });
    y += headH;
    for (const r of g.rows) {
      rows.push({ r, top: y, y: y + rowH * (narrow ? 0.66 : 0.5) });
      y += rowH;
    }
  }
  const H = y + B;
  sizeChart(svg, W, H);
  const x0 = -12, x1 = 6, sx = v => L + ((v - x0) / (x1 - x0)) * (W - L - R);
  const muted = css("--muted"), line = css("--line");
  let s = "";
  for (let t = x0; t <= x1; t += 1) {
    if (t % 5 !== 0) continue;
    const x = sx(t).toFixed(1);
    s += `<line x1="${x}" x2="${x}" y1="${T}" y2="${H - B}" stroke="${line}" stroke-width="1"/>`;
    s += `<text x="${x}" y="${H - B + 18}" text-anchor="middle" ${FONT} fill="${muted}">${t === 0 ? "0" : pct(t).replace(".0", "")}</text>`;
  }
  // zero: the prediction itself
  s += `<line x1="${sx(0).toFixed(1)}" x2="${sx(0).toFixed(1)}" y1="${T}" y2="${H - B}" style="stroke: var(--ink); stroke-width: 1.2" opacity="0.55"/>`;
  s += `<text x="${((L + W - R) / 2).toFixed(1)}" y="${H - 6}" text-anchor="middle" ${FONT} fill="${muted}">${narrow ? "measured against predicted, %" : "measured mean at L = 1024 against the law's recorded prediction, % of the prediction"}</text>`;
  heads.forEach((h, i) => {
    if (i) s += `<line x1="0" x2="${W}" y1="${h.top.toFixed(1)}" y2="${h.top.toFixed(1)}" style="stroke: var(--muted); stroke-width: 1" stroke-dasharray="4 4"/>`;
    s += `<text x="${narrow ? L : 14}" y="${(h.top + 18).toFixed(1)}" ${FONT} fill="${muted}">${h.text}</text>`;
  });
  for (const { r, y: yc } of rows) {
    if (narrow) s += `<text x="${L}" y="${(yc - 14).toFixed(1)}" ${FONT} style="fill: var(--ink)">${r.name}</text>`;
    else s += `<text x="${L - 14}" y="${(yc + 4).toFixed(1)}" text-anchor="end" ${FONT} style="fill: var(--ink)">${r.name}</text>`;
    s += `<line x1="${L}" x2="${W - R}" y1="${yc.toFixed(1)}" y2="${yc.toFixed(1)}" stroke="${line}" stroke-width="1"/>`;
    // the logarithm a little above the track, the eased law a little below, so the two never hide each other
    const lx = sx(off(r.m, r.log)), ly = yc - 5, ex = sx(off(r.m, r.eased)), ey = yc + 5;
    const lFill = passes(r.logP) ? "var(--cell)" : "var(--panel)", eFill = passes(r.easedP) ? "var(--gold)" : "var(--panel)";
    s += `<circle cx="${lx.toFixed(1)}" cy="${ly.toFixed(1)}" r="5.5" style="fill: ${lFill}; stroke: var(--cell); stroke-width: 2"/>`;
    s += `<rect x="${(ex - 4.6).toFixed(1)}" y="${(ey - 4.6).toFixed(1)}" width="9.2" height="9.2" transform="rotate(45 ${ex.toFixed(1)} ${ey.toFixed(1)})" style="fill: ${eFill}; stroke: var(--gold); stroke-width: 2"/>`;
  }
  s += `<rect id="rl-cursor" x="0" y="0" width="${W}" height="${rowH}" style="fill: var(--ink)" opacity="0"/>`;
  svg.innerHTML = s;
  const cursor = svg.querySelector("#rl-cursor");
  svg.onpointermove = ev => {
    const box = svg.getBoundingClientRect(), yv = ((ev.clientY - box.top) / box.height) * H;
    const hit = rows.find(row => yv >= row.top && yv < row.top + rowH);
    if (!hit) { cursor.setAttribute("opacity", "0"); return; }
    const r = hit.r;
    cursor.setAttribute("y", hit.top.toFixed(1));
    cursor.setAttribute("opacity", "0.05");
    $("rl-tip").textContent = `${r.rule}: measured ${r.m.toFixed(1)} ± ${r.se} at L = 1024` +
      `${r.tested ? "" : " (completed after the verdict)"}; the logarithm predicted ${r.log.toFixed(1)} ` +
      `(${pct(off(r.m, r.log))}, ${pText(r.logP)} on this rule alone); the eased law ${r.eased.toFixed(1)} ` +
      `(${pct(off(r.m, r.eased))}, ${pText(r.easedP)}).`;
  };
  svg.onpointerdown = svg.onpointermove;  // a tap reads a rule too
  svg.onpointerleave = () => cursor.setAttribute("opacity", "0");
}

// the table names each rule in full; a break is allowed after the slash, so a phone can wrap it
const fullName = r => r.name.replace(/, (B[\d.]+)$/, (_, b) => `, ${b}/<wbr>S${r.rule.split("-S")[1]}`).replace("/S", "/<wbr>S");
const lawCell = (pred, p, r) => `${pred.toFixed(1)}: measured ${pct(off(r.m, pred))}; ${pText(p)} on this rule alone`;
numbersTable("rl-table",
  ["Rule", "Measured at L = 1024", "The logarithm predicted", "The eased law predicted", "In the registered test"],
  RULES.map(r => [fullName(r), `${r.m.toFixed(1)} ± ${r.se}`, lawCell(r.log, r.logP, r), lawCell(r.eased, r.easedP, r),
                  r.tested ? "yes" : "no: completed after the verdict"]));

// ---- Kepler's calibration, registered run (kepler main: benchmark/HISTORY.md lines 150 to 160, the
// same numbers as benchmark/results/calibration-registered.md lines 113 to 121) ----
// The share of questions, in percent, in which a TRUE law failed its held-out test at the 1% level,
// averaged over six laws and two spreads (2,000 questions in each cell), by runs per setting. "own"
// is the record's "today (lattice-lab, research-loop)": each setting's own scatter, by the median
// absolute deviation, taken as exact. "pooled" is kepler.runs: the scatter pooled over the settings,
// with t and F on its degrees of freedom. Shown as the record shows them, to three digits.
const CAL = [
  { runs: 1, own: 0.92, pooled: 0.92 },
  { runs: 2, own: 4.55, pooled: 0.93 },
  { runs: 3, own: 16.1, pooled: 1.07 },
  { runs: 4, own: 5.81, pooled: 0.96 },
  { runs: 5, own: 5.28, pooled: 1.02 },
  { runs: 8, own: 1.71, pooled: 1.00 },
  { runs: 20, own: 0.78, pooled: 1.00 },
];
const calPct = v => (v >= 10 ? v.toFixed(1) : v.toFixed(2)) + "%";
const rlDot = (x, y, r, colour) =>
  `<circle cx="${x.toFixed(1)}" cy="${y.toFixed(1)}" r="${r}" style="fill: ${colour}; stroke: var(--paper); stroke-width: 2"/>`;
const rlDiamond = (x, y, r, colour) =>
  `<rect x="${(x - 0.75 * r).toFixed(1)}" y="${(y - 0.75 * r).toFixed(1)}" width="${(1.5 * r).toFixed(1)}" height="${(1.5 * r).toFixed(1)}" ` +
  `transform="rotate(45 ${x.toFixed(1)} ${y.toFixed(1)})" style="fill: ${colour}; stroke: var(--paper); stroke-width: 2"/>`;

function drawCal() {
  const svg = $("rl-cal"), W = chartWidth(svg), narrow = W < 560, H = narrow ? 270 : 300;
  const L = narrow ? 44 : 64, R = narrow ? 56 : 160, T = 14, B = 42;
  sizeChart(svg, W, H);
  const F = frame({ W, H, L, R, T, B,
                    x: { min: 0.85, max: 22, log: true, ticks: [1, 2, 3, 4, 5, 8, 20], label: narrow ? "runs at each setting" : "runs at each setting (log scale)" },
                    y: { min: 0.4, max: 25, log: true, ticks: [0.5, 1, 2, 5, 10, 20], fmt: v => v + "%", label: narrow ? "" : "true law failed (log scale)" } });
  let s = F.markup;
  // the level: a true law should fail 1 time in 100; named under its line, clear of the first points
  const lv = F.sy(1);
  s += `<line x1="${L}" x2="${W - R}" y1="${lv.toFixed(1)}" y2="${lv.toFixed(1)}" style="stroke: var(--muted); stroke-width: 1.2" stroke-dasharray="4 3"/>`;
  s += `<text x="${(F.sx(1) + 12).toFixed(1)}" y="${(lv + 22).toFixed(1)}" ${FONT} style="fill: var(--muted)">${narrow ? "level, 1%" : "the level, 1%"}</text>`;
  const series = [
    { key: "own", colour: "var(--gold)", dash: "6 4", mark: rlDiamond, r: 5.5, name: narrow ? "own" : "own, as exact" },
    { key: "pooled", colour: "var(--cell)", dash: "", mark: rlDot, r: 5, name: narrow ? "pooled" : "pooled, Kepler" },
  ];
  for (const sr of series) {
    const d = CAL.map((row, i) => `${i ? "L" : "M"}${F.sx(row.runs).toFixed(1)} ${F.sy(row[sr.key]).toFixed(1)}`).join(" ");
    s += `<path d="${d}" style="fill: none; stroke: ${sr.colour}; stroke-width: 2; stroke-linejoin: round"${sr.dash ? ` stroke-dasharray="${sr.dash}"` : ""}/>`;
    for (const row of CAL) s += sr.mark(F.sx(row.runs), F.sy(row[sr.key]), sr.r, sr.colour);
  }
  // each series named at its right-hand end, in the margin, kept a line apart
  const end = CAL[CAL.length - 1], ex = W - R + 8;
  const yOwn = F.sy(end.own) + 4, yPooled = Math.min(F.sy(end.pooled) + 4, yOwn - 13);
  s += `<text x="${ex}" y="${yOwn.toFixed(1)}" ${FONT} style="fill: var(--ink)">${series[0].name}</text>`;
  s += `<text x="${ex}" y="${yPooled.toFixed(1)}" ${FONT} style="fill: var(--ink)">${series[1].name}</text>`;
  s += `<line id="rl-cal-cursor" x1="0" x2="0" y1="${T}" y2="${H - B}" style="stroke: var(--ink)" opacity="0"/>`;
  svg.innerHTML = s;
  const cursor = svg.querySelector("#rl-cal-cursor");
  svg.onpointermove = ev => {
    const x = pointerX(svg, ev, W);
    let best = CAL[0];
    for (const row of CAL) if (Math.abs(F.sx(row.runs) - x) < Math.abs(F.sx(best.runs) - x)) best = row;
    const cx = F.sx(best.runs).toFixed(1);
    cursor.setAttribute("x1", cx); cursor.setAttribute("x2", cx); cursor.setAttribute("opacity", "0.35");
    $("rl-cal-tip").textContent = `${best.runs} run${best.runs === 1 ? "" : "s"} at each setting: the true law failed ` +
      `${calPct(best.own)} of the time with each setting's own scatter taken as exact, and ${calPct(best.pooled)} ` +
      `with the scatter pooled. The level is 1%.` + (best.runs === 1 ? " With one run the two ways are the same." : "");
  };
  svg.onpointerdown = svg.onpointermove;
  svg.onpointerleave = () => cursor.setAttribute("opacity", "0");
}

numbersTable("rl-cal-table", ["Runs at each setting", "Own scatter, taken as exact", "Kepler: scatter pooled"],
  CAL.map(r => [String(r.runs), calPct(r.own), calPct(r.pooled)]));

// ---- How close each law came at L = 1024 (research-loop main, examples/settling-times-large) ----
// Over all eight rules, once the three were completed: completion.json, "closeness" (lines 970 to
// 1361; each law's "bound" and "worst_miss" at lines 975-977, 1030-1032, 1085-1087, 1140-1142,
// 1195-1197, 1250-1252 and 1305-1307, and the rule where the miss is largest from its "points").
// In the registered run, five rules: lab/reports/settling-times-large-0.md lines 294 to 302. A
// bound is how far the law's recorded predictions can be from the true mean at every setting, 95%
// for every law at once, as a share of the true value. A miss is (predicted - measured) / measured.
// The completion's values are rounded here to one decimal, as the report rounds.
const CLOSE = [
  { name: "the logarithm", law: "logarithmic", bound: 7.8, miss: 5.8, rule: "square.B358-S034", reg: 7.6, regMiss: 5.8 },
  { name: "the eased logarithm", law: "log_loglog", bound: 14.6, miss: 12.5, rule: "triangle-edge-vertex.B2.5.7.8.10-S0.2.7.8.9.10.11", reg: 14.4, regMiss: 12.5 },
  { name: "the power law", law: "power", bound: 19.2, miss: 16.4, rule: "triangle-edge-vertex.B3.7.8.9-S0.5.6.9.12", reg: 19.1, regMiss: 16.4 },
  { name: "a constant", law: "constant", bound: 55.9, miss: -50.2, rule: "hexagon.B134-S01345", reg: 51.2, regMiss: -47.8 },
  { name: "a straight line", law: "linear", bound: 66.3, miss: 62.3, rule: "triangle-edge-vertex.B3.7.8.9-S0.5.6.9.12", reg: 66.0, regMiss: 62.3 },
  { name: "the exponential in L", law: "exponential", bound: 133.4, miss: 127.8, rule: "triangle-edge-vertex.B3.7.8.9-S0.5.6.9.12", reg: 133.0, regMiss: 127.8 },
  { name: "the exponential in L²", law: "exponential_area", bound: 773.4, miss: 741.5, rule: "hexagon.B134-S01345", reg: 719.0, regMiss: 700.4 },
];
const ruleName = id => RULES.find(r => r.rule === id).name;
const signed = v => (v < 0 ? "−" : "+") + Math.abs(v).toFixed(1) + "%";
const missWords = v => `${Math.abs(v).toFixed(1)}% ${v < 0 ? "below" : "above"} the measured mean`;

function drawClose() {
  const svg = $("rl-close"), W = chartWidth(svg), narrow = W < 560;
  // on a phone each law's name sits above its track; on a wide screen, to its left
  const L = narrow ? 10 : 190, R = narrow ? 14 : 24, T = 6, B = 44, rowH = narrow ? 44 : 30;
  const rows = CLOSE.map((c, i) => ({ c, top: T + i * rowH, y: T + i * rowH + rowH * (narrow ? 0.66 : 0.5) }));
  const H = T + CLOSE.length * rowH + B;
  sizeChart(svg, W, H);
  const lo = 4, hi = 1000, sx = v => L + (Math.log(v / lo) / Math.log(hi / lo)) * (W - L - R);
  const ticks = narrow ? [5, 20, 100, 500] : [5, 10, 20, 50, 100, 200, 500, 1000];
  const muted = css("--muted"), line = css("--line");
  let s = "";
  for (const t of ticks) {
    const x = sx(t).toFixed(1);
    s += `<line x1="${x}" x2="${x}" y1="${T}" y2="${H - B}" stroke="${line}" stroke-width="1"/>`;
    s += `<text x="${x}" y="${H - B + 18}" text-anchor="middle" ${FONT} fill="${muted}">${t}%</text>`;
  }
  s += `<text x="${((L + W - R) / 2).toFixed(1)}" y="${H - 6}" text-anchor="middle" ${FONT} fill="${muted}">${narrow ? "bound, % of the true value (log)" : "how far the recorded predictions can be from the true value, 95% (log scale)"}</text>`;
  for (const { c, y } of rows) {
    const x = sx(c.bound), label = c.bound.toFixed(1) + "%";
    // on a phone the value follows the law's name above its track; on a wide screen it sits by the point
    if (narrow) s += `<text x="${L}" y="${(y - 14).toFixed(1)}" ${FONT} style="fill: var(--ink)">${c.name}: ${label}</text>`;
    else s += `<text x="${L - 14}" y="${(y + 4).toFixed(1)}" text-anchor="end" ${FONT} style="fill: var(--ink)">${c.name}</text>`;
    s += `<line x1="${L}" x2="${W - R}" y1="${y.toFixed(1)}" y2="${y.toFixed(1)}" stroke="${line}" stroke-width="1"/>`;
    s += rlDot(x, y, 5, "var(--cell)");
    if (!narrow) {
      const room = W - R - x > 12 + 6.8 * label.length;
      s += `<text x="${(room ? x + 10 : x - 10).toFixed(1)}" y="${(y - 6).toFixed(1)}" text-anchor="${room ? "start" : "end"}" ${FONT} style="fill: var(--ink)">${label}</text>`;
    }
  }
  s += `<rect id="rl-close-cursor" x="0" y="0" width="${W}" height="${rowH}" style="fill: var(--ink)" opacity="0"/>`;
  svg.innerHTML = s;
  const cursor = svg.querySelector("#rl-close-cursor");
  svg.onpointermove = ev => {
    const box = svg.getBoundingClientRect(), yv = ((ev.clientY - box.top) / box.height) * H;
    const hit = rows.find(row => yv >= row.top && yv < row.top + rowH);
    if (!hit) { cursor.setAttribute("opacity", "0"); return; }
    const c = hit.c;
    cursor.setAttribute("y", hit.top.toFixed(1));
    cursor.setAttribute("opacity", "0.05");
    $("rl-close-tip").textContent = `${c.name[0].toUpperCase()}${c.name.slice(1)} (${c.law}): over all eight rules its recorded predictions came within ` +
      `${c.bound.toFixed(1)}% of every true value; its largest miss, in ${ruleName(c.rule)}, was ${missWords(c.miss)}. ` +
      `In the registered run, five rules: within ${c.reg.toFixed(1)}%, largest miss ${signed(c.regMiss)}.`;
  };
  svg.onpointerdown = svg.onpointermove;
  svg.onpointerleave = () => cursor.setAttribute("opacity", "0");
}

// three narrow columns, so that the table fits a phone; a rule's name may break after its dots
const breakable = name => name.replace(/([./])/g, "$1<wbr>");
numbersTable("rl-close-table",
  ["Law", "All eight rules: bound; largest miss, and where", "Five rules, at the verdict: bound; largest miss"],
  CLOSE.map(c => [c.name, `${c.bound.toFixed(1)}%; ${signed(c.miss)}, ${breakable(ruleName(c.rule))}`,
                  `${c.reg.toFixed(1)}%; ${signed(c.regMiss)}`]));

drawChart();
drawCal();
drawClose();
onRedraw(drawChart);
onRedraw(drawCal);
onRedraw(drawClose);
