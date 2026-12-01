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
