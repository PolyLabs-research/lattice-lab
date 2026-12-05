// The scale-up ladder: four rungs of two worlds of territories, from step 4g's registered run
// (lattice-lab docs/scale-up-plan.md, step 4g, the table "The ladder as the run read it"). Each
// world against its copy under the standoff, on a 2,048 grid to generation 16,384, eight fresh
// starts each; blocks of 4 to 32, each read at its matched age on the square clock.
const BLOCKS = [4, 8, 16, 32];
const AGES = ["64 to 256", "256 to 1,024", "1,024 to 4,096", "4,096 to 16,384"];
// walls: the share of neighbouring blocks with different leaders when the rung's age starts, and
// when it ends; gap: the rule from the rung below, more surprise than the rung's own, in percent;
// run: the rung's own rule run on over the rung's age, blocks amiss over blocks that changed
// leader; below: the same with the rule from the rung below; kept: walls kept, its own rule.
const WORLDS = [
  { key: "still", name: "still world", rule: "B245678/S3678", colour: "var(--cell)", dash: "", square: false,
    walls: [0.178, 0.166, 0.173, 0.178], wallsEnd: [0.092, 0.091, 0.092, 0.093],
    gap: [null, 8.6, 2.8, 1.4], run: [null, 0.60, 0.54, 0.51], below: [null, 0.73, 0.61, 0.55],
    kept: [null, 0.86, 0.90, 0.92] },
  { key: "busy", name: "busy world", rule: "B23467/S4568", colour: "var(--gold)", dash: "7 4", square: true,
    walls: [0.162, 0.163, 0.164, 0.168], wallsEnd: [0.088, 0.085, 0.086, 0.084],
    gap: [null, 5.6, 3.0, 1.6], run: [null, 0.53, 0.46, 0.39], below: [null, 0.55, 0.53, 0.41],
    kept: [null, 0.89, 0.94, 1.00] },
];
const MEASURES = {
  gap: { label: "more surprise", narrow: "more surprise", min: 0, max: 10, ticks: [0, 2, 4, 6, 8, 10],
         tick: v => v + "%", fmt: v => v.toFixed(1) + "%" },
  walls: { label: "walls when the age starts", narrow: "walls", min: 0, max: 0.25, ticks: [0, 0.05, 0.1, 0.15, 0.2, 0.25],
           tick: v => v.toFixed(2), fmt: v => v.toFixed(3) },
  run: { label: "run on: amiss over changed", narrow: "amiss / changed", min: 0, max: 1, ticks: [0, 0.2, 0.4, 0.6, 0.8, 1],
         tick: v => v.toFixed(1), fmt: v => v.toFixed(2) },
};
let shown = "gap";

function tipText(i) {
  const b = BLOCKS[i], head = `Blocks of ${b}, generations ${AGES[i]}`;
  const [s, y] = WORLDS;
  if (shown === "gap") {
    if (i === 0) return `${head}: the lowest rung, with no rung below it.`;
    return `${head}: the rule from blocks of ${BLOCKS[i - 1]} has ${MEASURES.gap.fmt(s.gap[i])} more surprise than the rung's own in the still world, ${MEASURES.gap.fmt(y.gap[i])} in the busy one.`;
  }
  if (shown === "walls") {
    return `${head}: walls ${s.walls[i].toFixed(3)} when the age starts and ${s.wallsEnd[i].toFixed(3)} when it ends in the still world; ${y.walls[i].toFixed(3)} and ${y.wallsEnd[i].toFixed(3)} in the busy one.`;
  }
  if (i === 0) return `${head}: no run-on was read at this rung.`;
  return `${head}: its own rule run on is amiss in ${s.run[i].toFixed(2)} of the blocks that changed leader in the still world, ${y.run[i].toFixed(2)} in the busy one; the rule from blocks of ${BLOCKS[i - 1]}, ${s.below[i].toFixed(2)} and ${y.below[i].toFixed(2)}.`;
}

function marker(w, x, y) {
  const ring = "stroke: var(--panel); stroke-width: 1.5";
  return w.square
    ? `<rect x="${(x - 5).toFixed(1)}" y="${(y - 5).toFixed(1)}" width="10" height="10" style="fill: ${w.colour}; ${ring}"/>`
    : `<circle cx="${x.toFixed(1)}" cy="${y.toFixed(1)}" r="5.5" style="fill: ${w.colour}; ${ring}"/>`;
}

function drawRungs() {
  const svg = $("su-chart"), W = chartWidth(svg), narrow = W < 560, H = narrow ? 290 : 330;
  const L = narrow ? 44 : 64, R = narrow ? 44 : 60, T = 16, B = 42;
  sizeChart(svg, W, H);
  const M = MEASURES[shown];
  const F = frame({ W, H, L, R, T, B,
                    x: { min: -0.35, max: 3.35, ticks: [0, 1, 2, 3], fmt: i => (narrow ? String(BLOCKS[i]) : `blocks of ${BLOCKS[i]}`),
                         label: narrow ? "blocks of" : "the block a rung reads through, each at its matched age" },
                    y: { min: M.min, max: M.max, ticks: M.ticks, fmt: M.tick, label: narrow ? M.narrow : M.label } });
  let s = F.markup;
  const ends = [];
  for (const w of WORLDS) {
    const values = w[shown];
    const pts = values.map((v, i) => (v == null ? null : [F.sx(i), F.sy(v)])).filter(Boolean);
    const d = pts.map(([x, y], i) => `${i ? "L" : "M"}${x.toFixed(1)} ${y.toFixed(1)}`).join(" ");
    s += `<path d="${d}" style="fill: none; stroke: ${w.colour}; stroke-width: 2.2; stroke-linejoin: round"${w.dash ? ` stroke-dasharray="${w.dash}"` : ""}/>`;
    for (const [x, y] of pts) s += marker(w, x, y);
    const [lx, ly] = pts[pts.length - 1];
    ends.push({ w, x: lx, y: ly + 4 });
  }
  // each line is named at its right end, so it is not told by colour alone; the names are kept a
  // line apart where the two lines end close together
  ends.sort((a, b) => a.y - b.y);
  if (ends[1].y - ends[0].y < 15) {
    const mid = (ends[0].y + ends[1].y) / 2;
    ends[0].y = mid - 7.5; ends[1].y = mid + 7.5;
  }
  for (const e of ends) {
    s += `<text x="${(e.x + 10).toFixed(1)}" y="${e.y.toFixed(1)}" ${FONT} style="fill: var(--ink)">${e.w.key}</text>`;
  }
  const slot = F.sx(1) - F.sx(0);
  s += `<rect id="su-cursor" x="0" y="${T}" width="${slot.toFixed(1)}" height="${H - T - B}" style="fill: var(--ink)" opacity="0"/>`;
  svg.innerHTML = s;
  const cursor = svg.querySelector("#su-cursor");
  svg.onpointermove = ev => {
    const x = pointerX(svg, ev, W);
    let best = 0;
    BLOCKS.forEach((_, i) => { if (Math.abs(F.sx(i) - x) < Math.abs(F.sx(best) - x)) best = i; });
    cursor.setAttribute("x", (F.sx(best) - slot / 2).toFixed(1));
    cursor.setAttribute("opacity", "0.06");
    $("su-tip").textContent = tipText(best);
  };
  svg.onpointerdown = svg.onpointermove;  // a tap reads a rung too
  svg.onpointerleave = () => cursor.setAttribute("opacity", "0");
}

function show(key) {
  shown = key;
  for (const k of Object.keys(MEASURES)) $(`su-${k}`).setAttribute("aria-pressed", String(k === key));
  drawRungs();
}
for (const k of Object.keys(MEASURES)) $(`su-${k}`).addEventListener("click", () => show(k));

const dash = v => (v == null ? "–" : v);
numbersTable("su-table", ["", "blocks of 4", "8", "16", "32"], [
  ["matched age, generations", ...AGES],
  ...WORLDS.flatMap(w => [
    [`${w.key}: walls when its age starts, and ends`, ...w.walls.map((v, i) => `${v.toFixed(3)}, ${w.wallsEnd[i].toFixed(3)}`)],
    [`${w.key}: the rule from the rung below, more surprise`, ...w.gap.map(v => (v == null ? "–" : v.toFixed(1) + "%"))],
    [`${w.key}: run on, amiss over changed, its own rule`, ...w.run.map(v => dash(v == null ? null : v.toFixed(2)))],
    [`${w.key}: the same with the rule from the rung below`, ...w.below.map(v => dash(v == null ? null : v.toFixed(2)))],
    [`${w.key}: walls kept, its own rule`, ...w.kept.map(v => dash(v == null ? null : v.toFixed(2)))],
  ]),
]);

drawRungs();
onRedraw(drawRungs);

// ---- Which worlds the still world's table serves: step 4f's 38 fresh worlds, from the four tables of
// "The 38 worlds, by what they did" in lattice-lab docs/scale-up-plan.md (lines 1784 to 1836; the same values
// unrounded are in examples/scale-up-class/ledger.jsonl, the verdict's "worlds"). For each world: its rule; the
// share of its grid live at the end; the power of time its walls thin by; how much more surprise, in percent, the
// still world's rule at its best pace has than the world's own, one tick ahead at blocks of 8; and the heading the
// record puts it under.
const CLASS_WORLDS = [
  ["B2357/S015678", 0.98, 0.51, 0.5, "served"], ["B24578/S034678", 0.98, 0.45, 0.9, "served"],
  ["B3568/S24678", 0.97, 0.46, 0.8, "served"], ["B23456/S34678", 0.95, 0.46, 0.2, "served"],
  ["B23456/S4678", 0.95, 0.51, 0.5, "served"], ["B345678/S03467", 0.74, 0.47, 0.2, "served"],
  ["B34567/S012457", 0.69, 0.50, 0.2, "served"], ["B356/S2456", 0.62, 0.46, 0.8, "served"],
  ["B345/S02457", 0.61, 0.47, 0.3, "served"], ["B34568/S247", 0.56, 0.50, 0.5, "served"],
  ["B24567/S0135678", 0.99, 0.47, 1.4, "near"], ["B2348/S25678", 0.97, 0.54, 1.2, "near"],
  ["B2456/S35", 0.54, 0.44, 1.7, "near"], ["B234678/S1578", 0.52, 0.47, 1.7, "near"],
  ["B234567/S01247", 0.61, 0.46, 6.9, "missed"], ["B13458/S358", 0.53, 0.44, 12, "missed"],
  ["B24678/S1348", 0.51, 0.42, 13, "missed"], ["B238/S1356", 0.47, 0.41, 14, "missed"],
  ["B3468/S2378", 0.47, 0.43, 3.8, "missed"], ["B2378/S1348", 0.47, 0.42, 16, "missed"],
  ["B1234/S48", 0.46, 0.40, 16, "missed"], ["B38/S013467", 0.44, 0.46, 5.3, "missed"],
  ["B2478/S1467", 0.42, 0.41, 20, "missed"], ["B2367/S3", 0.41, 0.46, 4.7, "missed"],
  ["B2458/S578", 0.38, 0.47, 4.9, "missed"], ["B358/S02378", 0.35, 0.44, 21, "missed"],
  ["B2568/S05", 0.29, 0.41, 29, "missed"], ["B25/S078", 0.27, 0.41, 38, "missed"],
  ["B25/S678", 0.25, 0.42, 26, "missed"],
  ["B358/S035678", 0.99, 0.27, 9.1, "off"], ["B2356/S025678", 0.98, 0.26, 4.8, "off"],
  ["B0145678/S045678", 0.97, 0.00, 36, "off"], ["B347/S0125678", 0.97, 0.14, 16, "off"],
  ["B024578/S014567", 0.90, 0.00, 23, "off"], ["B038/S034578", 0.77, 0.03, 16, "off"],
  ["B05678/S45678", 0.75, 0.00, 28, "off"], ["B02347/S034578", 0.64, 0.03, 56, "off"],
  ["B01458/S68", 0.36, 0.36, 42, "off"],
].map(([rule, live, clock, more, group]) => ({ rule, live, clock, more, group }));
const CLASS_GROUPS = {
  served: "on the square-root clock, and served (within 1%)",
  near: "on the square-root clock, and near (within 2%)",
  missed: "on the square-root clock, and not served",
  off: "off the square-root clock",
};
// as the record writes them: one decimal below 10%, whole numbers above
const pct = v => (v < 10 ? v.toFixed(1) : String(v)) + "%";
const ringDot = (x, y, colour) =>
  `<circle cx="${x.toFixed(1)}" cy="${y.toFixed(1)}" r="5" style="fill: ${colour}; stroke: var(--paper); stroke-width: 2"/>`;
const ringSquare = (x, y, colour) =>
  `<rect x="${(x - 5).toFixed(1)}" y="${(y - 5).toFixed(1)}" width="10" height="10" style="fill: ${colour}; stroke: var(--paper); stroke-width: 2"/>`;

function wideTip(w) {
  return `${w.rule}: ${w.live.toFixed(2)} of its grid live at the end, its walls thinning as time to the power ` +
    `${w.clock.toFixed(2)}. The still world's table has ${pct(w.more)} more surprise than its own: ${CLASS_GROUPS[w.group]}.`;
}

function drawWide() {
  const svg = $("su-wide"), W = chartWidth(svg), narrow = W < 560, H = narrow ? 300 : 340;
  const L = narrow ? 56 : 66, R = narrow ? 10 : 24, T = 14, B = 42;
  sizeChart(svg, W, H);
  const F = frame({ W, H, L, R, T, B,
                    x: { min: 0.2, max: 1, ticks: [0.2, 0.4, 0.6, 0.8, 1], fmt: v => v.toFixed(1),
                         label: narrow ? "share of the grid live" : "share of the grid live at the end of the run" },
                    y: { min: 0.12, max: 80, log: true, ticks: narrow ? [0.2, 1, 5, 20] : [0.2, 0.5, 1, 2, 5, 10, 20, 50],
                         fmt: v => v + "%", label: narrow ? "more surprise" : "more surprise than the world's own" } });
  let s = F.markup;
  // the registered bar for served, and the record's "near"; half the grid live, where the edge runs
  for (const [v, text] of [[1, narrow ? "1%: served" : "1%: the bar for served"], [2, "2%: near"]]) {
    const y = F.sy(v);
    s += `<line x1="${L}" x2="${W - R}" y1="${y.toFixed(1)}" y2="${y.toFixed(1)}" style="stroke: var(--muted); stroke-width: 1.2" stroke-dasharray="4 3"/>`;
    s += `<text x="${L + 6}" y="${(y - 5).toFixed(1)}" ${FONT} style="fill: var(--muted)">${text}</text>`;
  }
  const xh = F.sx(0.5);
  s += `<line x1="${xh.toFixed(1)}" x2="${xh.toFixed(1)}" y1="${T}" y2="${H - B}" style="stroke: var(--muted); stroke-width: 1" stroke-dasharray="2 3"/>`;
  s += `<text x="${(xh - 6).toFixed(1)}" y="${H - B - 7}" text-anchor="end" ${FONT} style="fill: var(--muted)">${narrow ? "half live" : "half the grid live"}</text>`;
  const pts = CLASS_WORLDS.map(w => ({ w, x: F.sx(w.live), y: F.sy(w.more) }));
  for (const p of pts) s += p.w.group === "off" ? ringSquare(p.x, p.y, "var(--gold)") : ringDot(p.x, p.y, "var(--cell)");
  // each kind is named beside one of its worlds, where the chart is empty
  const on = pts.find(p => p.w.rule === "B34568/S247"), off = pts.find(p => p.w.rule === "B02347/S034578");
  s += `<text x="${(on.x + 10).toFixed(1)}" y="${(on.y + 4).toFixed(1)}" ${FONT} style="fill: var(--ink)">on the clock</text>`;
  s += `<text x="${(off.x + 10).toFixed(1)}" y="${(off.y + 4).toFixed(1)}" ${FONT} style="fill: var(--ink)">off the clock</text>`;
  s += `<circle id="su-wide-ring" cx="0" cy="0" r="9" style="fill: none; stroke: var(--ink); stroke-width: 1.5" opacity="0"/>`;
  svg.innerHTML = s;
  const ring = svg.querySelector("#su-wide-ring");
  svg.onpointermove = ev => {
    const r = svg.getBoundingClientRect(), px = pointerX(svg, ev, W), py = ((ev.clientY - r.top) / r.height) * H;
    let best = pts[0];
    for (const p of pts) if ((p.x - px) ** 2 + (p.y - py) ** 2 < (best.x - px) ** 2 + (best.y - py) ** 2) best = p;
    ring.setAttribute("cx", best.x.toFixed(1)); ring.setAttribute("cy", best.y.toFixed(1)); ring.setAttribute("opacity", "1");
    $("su-wide-tip").textContent = wideTip(best.w);
  };
  svg.onpointerdown = svg.onpointermove;  // a tap reads a world too
  svg.onpointerleave = () => ring.setAttribute("opacity", "0");
}

// three columns, the clock and the record's heading under the rule, so that the table fits a phone
const SHORT_GROUPS = { served: "served", near: "near", missed: "not served", off: "off the clock" };
numbersTable("su-wide-table", ["World, its clock, and where the record puts it", "Live at the end", "More surprise"],
  CLASS_WORLDS.map(w => [`${w.rule.replace("/", "/<wbr>")}<br>clock ${w.clock.toFixed(2)}: ${SHORT_GROUPS[w.group]}`,
                         w.live.toFixed(2), pct(w.more)]));

// ---- Every registered prediction, study by study: the table of studies in lattice-lab docs/scale-up-ladder.md
// (lines 323 to 340; the looks, which registered nothing, are left out). what: the study's question, after its
// heading in docs/scale-up-plan.md (lines 135, 3575, 383 and 384, 540, 607, 1179, 1451, 1676, 1899, 2323, 2502, 3049).
const STUDIES = [
  { step: "0, 1", folder: "scale-up-linear", what: "the instrument, on the parity rules", held: 296, failed: 0, untested: 0 },
  { step: "2", folder: "scale-up-tie-break", what: "the birth tie-break", held: 15, failed: 0, untested: 0 },
  { step: "3", folder: "scale-up-sizes", what: "the laws of small grids at sides 512 and 1,024", held: 62, failed: 0, untested: 0 },
  { step: "3", folder: "scale-up-sizes-large", narrow: "3 large", what: "the laws of small grids at sides 2,048 and 4,096", held: 62, failed: 0, untested: 0 },
  { step: "3b", folder: "scale-up-gap", what: "whether the large grids agree with each other", held: 9, failed: 0, untested: 0 },
  { step: "4", folder: "scale-up-closure", what: "a world of patches, zoomed out", held: 43, failed: 2, untested: 0 },
  { step: "4c", folder: "scale-up-territories", what: "which rules hold territories", held: 10, failed: 0, untested: 0 },
  { step: "4d, 4e", folder: "scale-up-closure-territories", what: "a world of territories, zoomed out", held: 73, failed: 8, untested: 8 },
  { step: "4f", folder: "scale-up-class", what: "how wide the class is", held: 54, failed: 55, untested: 19 },
  { step: "4g", folder: "scale-up-rung", what: "one more rung", held: 22, failed: 0, untested: 0 },
  { step: "4h, 4i", folder: "scale-up-memory", what: "the rule that remembers", held: 74, failed: 0, untested: 0 },
  { step: "4j", folder: "scale-up-class-memory", what: "the class again, with the rule that remembers", held: 222, failed: 1, untested: 0 },
  { step: "4l", folder: "scale-up-ruler", what: "the ruler", held: 105, failed: 0, untested: 0 },
];
const total = r => r.held + r.failed + r.untested;

function tallyTip(r) {
  const n = total(r), head = `Step ${r.step}, ${r.folder}, ${r.what}: ${n} predictions`;
  if (r.held === n) return `${head}, all held.`;
  const parts = [`${r.held} held`, `${r.failed} failed`];
  if (r.untested) parts.push(`${r.untested} not tested`);
  return `${head}: ${parts.join(", ")}.`;
}

function drawTally() {
  const svg = $("su-tally"), W = chartWidth(svg), narrow = W < 560;
  const rowH = narrow ? 22 : 24, bar = 14, T = 6, B = 42, H = T + STUDIES.length * rowH + B;
  const L = narrow ? 58 : 200, R = narrow ? 74 : 122, ticks = [0, 100, 200, 300];
  sizeChart(svg, W, H);
  const F = frame({ W, H, L, R, T, B,
                    x: { min: 0, max: 300, ticks, label: narrow ? "predictions" : "predictions, each registered before its study's runs" },
                    y: { min: 0, max: STUDIES.length, ticks: [] } });
  let s = "";
  for (const t of ticks) s += `<line x1="${F.sx(t).toFixed(1)}" x2="${F.sx(t).toFixed(1)}" y1="${T}" y2="${H - B}" style="stroke: var(--line); stroke-width: 1"/>`;
  s += F.markup;
  const per = F.sx(1) - F.sx(0), gap = 1.5;
  STUDIES.forEach((r, i) => {
    const yc = T + (i + 0.5) * rowH, y0 = yc - bar / 2, ty = (yc + 4).toFixed(1);
    if (narrow) {
      s += `<text x="${L - 8}" y="${ty}" text-anchor="end" ${FONT} style="fill: var(--ink)">${r.narrow || r.step}</text>`;
    } else {
      s += `<text x="4" y="${ty}" ${FONT} style="fill: var(--ink)">${r.step}</text>`;
      s += `<text x="${L - 10}" y="${ty}" text-anchor="end" ${FONT} style="fill: var(--muted)">${r.folder.replace("scale-up-", "")}</text>`;
    }
    // held, failed, not tested, in that order along the bar, a small gap between them
    let x = L;
    for (const key of ["held", "failed", "untested"]) {
      if (!r[key]) continue;
      if (x > L) x += gap;
      const w = Math.max(2, r[key] * per);
      s += key === "untested"
        ? `<rect x="${(x + 0.75).toFixed(1)}" y="${(y0 + 0.75).toFixed(1)}" width="${Math.max(0.5, w - 1.5).toFixed(1)}" height="${bar - 1.5}" style="fill: none; stroke: var(--muted); stroke-width: 1.5" stroke-dasharray="3 2"/>`
        : `<rect x="${x.toFixed(1)}" y="${y0.toFixed(1)}" width="${w.toFixed(1)}" height="${bar}" rx="1.5" style="fill: var(${key === "held" ? "--cell" : "--gold"})"/>`;
      x += w;
    }
    // the count at the bar's end, on the panel's colour so that a gridline does not run through it
    const text = `${r.held} of ${total(r)}${narrow ? "" : " held"}`;
    s += `<rect x="${(x + 3).toFixed(1)}" y="${(yc - 7).toFixed(1)}" width="${(text.length * 6.6 + 6).toFixed(1)}" height="14" style="fill: var(--panel)"/>`;
    s += `<text x="${(x + 6).toFixed(1)}" y="${ty}" ${FONT} style="fill: var(--ink)">${text}</text>`;
  });
  s += `<rect id="su-tally-cursor" x="0" y="${T}" width="${W}" height="${rowH}" style="fill: var(--ink)" opacity="0"/>`;
  svg.innerHTML = s;
  const cursor = svg.querySelector("#su-tally-cursor");
  svg.onpointermove = ev => {
    const r = svg.getBoundingClientRect(), y = ((ev.clientY - r.top) / r.height) * H;
    const i = Math.max(0, Math.min(STUDIES.length - 1, Math.floor((y - T) / rowH)));
    cursor.setAttribute("y", (T + i * rowH).toFixed(1)); cursor.setAttribute("opacity", "0.06");
    $("su-tally-tip").textContent = tallyTip(STUDIES[i]);
  };
  svg.onpointerdown = svg.onpointermove;  // a tap reads a study too
  svg.onpointerleave = () => cursor.setAttribute("opacity", "0");
}

// the sums are the record's own total row (docs/scale-up-ladder.md line 340): 1,140, 1,047, 66 and 27
const sum = key => STUDIES.reduce((a, r) => a + r[key], 0);
numbersTable("su-tally-table", ["Step and folder", "Held, of all", "Failed", "Not tested"],
  STUDIES.map(r => [`${r.step} ${r.folder.replace("scale-up-", "")}`, `${r.held} of ${total(r)}`, String(r.failed), String(r.untested)])
    .concat([["13 registered", `${sum("held").toLocaleString("en-GB")} of ${STUDIES.reduce((a, r) => a + total(r), 0).toLocaleString("en-GB")}`,
              String(sum("failed")), String(sum("untested"))]]));

drawWide();
drawTally();
onRedraw(() => { drawWide(); drawTally(); });
