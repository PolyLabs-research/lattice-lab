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

drawChart();
onRedraw(drawChart);
