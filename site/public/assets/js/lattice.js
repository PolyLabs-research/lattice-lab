// Lattice lab: the parity rule from one cell, with its exact period against the registered law.
const heroCanvas = $("hero-canvas");
const hero = makeSim({
  canvas: heroCanvas,
  terms: window.SITE.rules.xor.terms,
  n: 31,
  onPeriod(res, ms) {
    const out = $("hero-period"), law = $("hero-law");
    if (!res) { out.textContent = "…"; law.textContent = ""; return; }
    out.textContent = res.dies ? "dies" : res.period.toLocaleString("en-US");
    const L = xorLaw(hero.n), agree = L.dies === res.dies && L.period === res.period;
    const formula = L.dies
      ? `n = 2<sup>${L.v}</sup>, so the torus dies`
      : `2<sup>${L.v}</sup> · (2<sup>${L.s}</sup> − 1) = ${L.period.toLocaleString("en-US")}`;
    law.innerHTML = `${formula} <span class="badge ${agree ? "ok" : "bad"}">${agree ? "agrees" : "differs"}</span> <span class="note">${ms} ms</span>`;
  },
});
function heroStart() { hero.reset(); for (let i = 0; i < Math.floor(hero.n / 2) - 1; i++) hero.step(); }
heroStart();
$("hero-n").addEventListener("input", e => {
  hero.n = Number(e.target.value);
  $("hero-n-out").textContent = hero.n;
  heroStart();
});
onRedraw(() => hero.draw());
if (!reducedMotion()) hero.play(true);
heroCanvas.addEventListener("click", () => hero.play(!hero.playing));

// The m = 37 card follows the fourth pilot's state.
const p37 = window.SITE.pilot37;
if (p37 && p37.status) {
  $("m37-status").textContent = p37.status;
  if (p37.card) $("m37-text").textContent = p37.card;
}

// ---- One registered test, drawn: the spread of the live fraction over the starts, against the side ----
// Fitted sides 32 to 256, 32 starts each, the spreads and the amplitudes of the laws a / side:
// examples/scale-up-compete/laws/results.json (sides 2-10; pair standoff starts 13-20, spreads 320-328, a 374;
// soup random starts 805-813, spreads 990-998, a 1044). Registered sides 512 and 1024: the predictions and
// accepted ranges in examples/scale-up-sizes/ledger.jsonl (pair 5, 14; soup 24, 35), the measurements and
// starts in its verdict (66); sides 2048 and 4096 the same in examples/scale-up-sizes-large/ledger.jsonl.
const SPREAD = {
  fitted: [32, 48, 64, 96, 128, 192, 256],
  registered: [512, 1024, 2048, 4096],
  starts: { 512: 32, 1024: 32, 2048: 16, 4096: 16 },
  worlds: [
    { name: "Life against HighLife", short: "pair", a: 0.536047, colour: "var(--cell)", soft: "var(--cell-soft)", dash: "", shift: -5,
      fitted: [0.018912, 0.010792, 0.00739, 0.004804, 0.00525, 0.002895, 0.001945],
      predicted: [0.00104697, 0.000523483, 0.000261742, 0.000130871],
      accept: [[0.000666824, 0.00164383], [0.000333411, 0.000821913], [0.000140193, 0.000488675], [7.00965e-05, 0.000244338]],
      measured: [0.00127318, 0.000489887, 0.000252459, 9.22092e-05] },
    { name: "the soup", short: "soup", a: 0.257311, colour: "var(--gold)", soft: "var(--gold-soft)", dash: "6 4", shift: 5,
      fitted: [0.009085, 0.005272, 0.003605, 0.002599, 0.002197, 0.00134, 0.000952],
      predicted: [0.000502561, 0.00025128, 0.00012564, 6.28201e-05],
      accept: [[0.00032149, 0.000785616], [0.000160745, 0.000392807], [6.75075e-05, 0.000233832], [3.37538e-05, 0.000116916]],
      measured: [0.000476872, 0.000245761, 0.000100453, 6.18619e-05] },
  ],
};
const ltSide = v => v.toLocaleString("en-GB");
function ltDot(x, y, r, colour) {
  return `<circle cx="${x.toFixed(1)}" cy="${y.toFixed(1)}" r="${r}" style="fill: ${colour}; stroke: var(--paper); stroke-width: 2"/>`;
}
function ltDiamond(x, y, r, fill, edge = "var(--paper)") {
  return `<rect x="${(x - 0.75 * r).toFixed(1)}" y="${(y - 0.75 * r).toFixed(1)}" width="${(1.5 * r).toFixed(1)}" height="${(1.5 * r).toFixed(1)}" transform="rotate(45 ${x.toFixed(1)} ${y.toFixed(1)})" style="fill: ${fill}; stroke: ${edge}; stroke-width: 2"/>`;
}

function drawSpread() {
  const svg = $("lt-spread"), W = chartWidth(svg), narrow = W < 560, H = narrow ? 300 : 330;
  const L = narrow ? 50 : 66, R = narrow ? 44 : 168, T = 14, B = 42;
  sizeChart(svg, W, H);
  const F = frame({ W, H, L, R, T, B,
                    x: { min: 24, max: 5400, log: true, ticks: narrow ? [32, 128, 512, 4096] : [32, 64, 128, 256, 512, 1024, 2048, 4096], fmt: ltSide, label: "side of the grid" },
                    y: { min: 2e-5, max: 0.03, log: true, ticks: [0.0001, 0.001, 0.01], fmt: String, label: narrow ? "" : "spread over the starts" } });
  let s = F.markup;
  // where the fitted sides end and the registered ones begin
  const cut = F.sx(Math.sqrt(256 * 512));
  s += `<line x1="${cut.toFixed(1)}" x2="${cut.toFixed(1)}" y1="${T}" y2="${H - B}" style="stroke: var(--muted); stroke-width: 1.2" stroke-dasharray="4 3"/>`;
  s += `<text x="${(cut - 6).toFixed(1)}" y="${T + 10}" ${FONT} text-anchor="end" style="fill: var(--muted)">fitted</text>`;
  s += `<text x="${(cut + 6).toFixed(1)}" y="${T + 10}" ${FONT} style="fill: var(--muted)">${narrow ? "registered" : "registered, then run"}</text>`;
  // the accepted ranges first, so that the lines and marks lie over them
  for (const w of SPREAD.worlds) {
    SPREAD.registered.forEach((n, i) => {
      const x = F.sx(n) + w.shift, [lo, hi] = w.accept[i];
      s += `<rect x="${(x - 3).toFixed(1)}" y="${F.sy(hi).toFixed(1)}" width="6" height="${(F.sy(lo) - F.sy(hi)).toFixed(1)}" rx="1.5" style="fill: ${w.soft}; stroke: ${w.colour}; stroke-width: 1"/>`;
    });
  }
  for (const w of SPREAD.worlds) {
    s += `<path d="M${F.sx(32).toFixed(1)} ${F.sy(w.a / 32).toFixed(1)} L${F.sx(4096).toFixed(1)} ${F.sy(w.a / 4096).toFixed(1)}" style="fill: none; stroke: ${w.colour}; stroke-width: 2"${w.dash ? ` stroke-dasharray="${w.dash}"` : ""}/>`;
  }
  for (const w of SPREAD.worlds) {
    const mark = (x, y) => (w.dash ? ltDiamond(x, y, 5.5, w.colour) : ltDot(x, y, 5, w.colour));
    SPREAD.fitted.forEach((n, i) => { s += mark(F.sx(n), F.sy(w.fitted[i])); });
    SPREAD.registered.forEach((n, i) => { s += mark(F.sx(n) + w.shift, F.sy(w.measured[i])); });
  }
  // each law named at its right-hand end
  const ex = F.sx(4096) + 14;
  for (const w of SPREAD.worlds) {
    s += `<text x="${ex.toFixed(1)}" y="${(F.sy(w.a / 4096) + 4).toFixed(1)}" ${FONT} style="fill: var(--ink)">${narrow ? w.short : w.name}</text>`;
  }
  s += `<line id="lt-spread-cursor" x1="0" x2="0" y1="${T + 18}" y2="${H - B}" style="stroke: var(--ink)" opacity="0"/>`;
  svg.innerHTML = s;
  const cursor = svg.querySelector("#lt-spread-cursor");
  const sides = SPREAD.fitted.concat(SPREAD.registered);
  svg.onpointermove = ev => {
    const x = pointerX(svg, ev, W);
    let n = sides[0];
    for (const v of sides) if (Math.abs(F.sx(v) - x) < Math.abs(F.sx(n) - x)) n = v;
    const cx = F.sx(n).toFixed(1);
    cursor.setAttribute("x1", cx); cursor.setAttribute("x2", cx); cursor.setAttribute("opacity", "0.35");
    const [pair, soup] = SPREAD.worlds;
    if (n <= 256) {
      const i = SPREAD.fitted.indexOf(n);
      $("lt-spread-tip").textContent = `Side ${ltSide(n)}, one of the sides the laws were fitted on (32 starts): ` +
        `the spread is ${pair.fitted[i]} for Life against HighLife and ${soup.fitted[i]} for the soup.`;
    } else {
      const i = SPREAD.registered.indexOf(n);
      const one = w => `${w.name}, ${w.measured[i]} against a prediction of ${w.predicted[i]}, which would accept ${w.accept[i][0]} to ${w.accept[i][1]}`;
      $("lt-spread-tip").textContent = `Side ${ltSide(n)}, registered before it was run (${SPREAD.starts[n]} starts): ${one(pair)}; ${one(soup)}. Both held.`;
    }
  };
  svg.onpointerdown = svg.onpointermove;
  svg.onpointerleave = () => cursor.setAttribute("opacity", "0");
}
{
  const [pair, soup] = SPREAD.worlds;
  const range = (w, i) => `${w.predicted[i]}; ${w.accept[i][0]} to ${w.accept[i][1]}`;
  numbersTable("lt-spread-table",
    ["Side", "Starts", "Life against HighLife", "its prediction; range accepted", "The soup", "its prediction; range accepted"],
    SPREAD.fitted.map((n, i) => [ltSide(n), "32, fitted", String(pair.fitted[i]), "", String(soup.fitted[i]), ""])
      .concat(SPREAD.registered.map((n, i) => [ltSide(n), `${SPREAD.starts[n]}, registered`, String(pair.measured[i]), range(pair, i), String(soup.measured[i]), range(soup, i)]))
      .concat([["the laws", "", `${pair.a} / side`, "", `${soup.a} / side`, ""]]));
}

// ---- Every registered test, by the day its first prediction was written to its ledger ----
// One entry per row of the page's table of results, in its order: the time of the first prediction entry
// (line 2) of examples/<ledger>/ledger.jsonl, the line of work, how the row says it came out, and the test.
const LT_BANDS = ["Parity laws", "Settling time", "Linear atlas", "Agents, cubes and ninth powers", "Quantum codes", "Zooming out"];
const LT_OUTCOMES = { held: "held", part: "held, but a part failed", missed: "did not hold", running: "running" };
const LT_TESTS = [
  ["2026-10-17T11:14:10Z", 0, "held", "xor-periods", "The square parity law"],
  ["2026-10-17T14:04:32Z", 0, "missed", "parity-lattices", "The hexagon parity law, first form"],
  ["2026-10-17T14:17:38Z", 0, "held", "parity-lattices-hexagon", "The hexagon parity law, corrected"],
  ["2026-10-17T14:04:32Z", 0, "held", "parity-lattices", "The triangle parity laws"],
  ["2026-10-17T21:05:18Z", 0, "held", "kepler-rediscovery", "Kepler finds the hexagon law itself"],
  ["2026-10-17T15:40:02Z", 1, "held", "settling-time-replication", "B2/S34 settling time grows like log L"],
  ["2026-10-17T21:16:36Z", 2, "held", "linear-atlas", "Kepler's laws for 42 linear rules"],
  ["2026-10-17T22:04:24Z", 2, "missed", "linear-atlas-2", "Rules that do not split reach the full bound"],
  ["2026-10-18T10:51:53Z", 2, "missed", "linear-atlas-3", "The refined statement, as a fixed procedure"],
  ["2026-10-18T19:13:31Z", 3, "held", "llm-pilot", "The laws the agents proved, at sizes nobody had computed"],
  ["2026-10-19T06:39:51Z", 3, "held", "llm-pilot-37", "The fourth agent's mechanism for m = 37"],
  ["2026-10-19T16:35:59Z", 3, "held", "llm-pilot-25", "The fifth agent's mechanism for m = 25"],
  ["2026-10-19T16:35:59Z", 3, "missed", "llm-pilot-25", "Our expectation that the cube confinements left in the square family are chance"],
  ["2026-10-19T21:50:35Z", 3, "missed", "llm-pilot-37b", "The same expectation, with both pilots' mechanisms counted"],
  ["2026-10-19T21:50:35Z", 3, "held", "llm-pilot-37b", "The sixth agent's mechanism"],
  ["2026-10-20T08:32:52Z", 3, "held", "fable-units", "A criterion for when rule 90 is confined to the cubes at a prime"],
  ["2026-10-20T13:42:26Z", 3, "missed", "rule-4850", "That rule 4850's ninth powers at m = 37 are a coincidence"],
  ["2026-10-20T13:59:23Z", 3, "held", "llm-pilot-37c", "A mechanism, not chance, behind more ninth powers among radius-6 rules"],
  ["2026-10-20T18:23:56Z", 4, "held", "qec-bb", "A quantum code's logical qubits, read off the torus's characters"],
  ["2026-10-21T18:28:11Z", 4, "part", "qec-distance", "The 12 codes' published distances, computed blind"],
  ["2026-10-22T02:50:05Z", 4, "held", "qec-distance-2", "The distance tools, with the solver fault fixed"],
  ["2026-10-23T08:36:34Z", 4, "held", "qec-open-distance", "The open distances of [[360,12,≤24]] and [[756,16,≤34]]"],
  ["2026-10-24T13:03:40Z", 4, "missed", "qec-census-3b", "A census's predictions for every weight-6 code up to 300 qubits"],
  ["2026-10-30T12:35:10Z", 4, "held", "qec-census-3d", "The 154 classes that run left unfinished have d = 24"],
  ["2026-10-30T19:41:40Z", 4, "missed", "qec-census-4", "Laws refitted on the census, tested from 302 to 400 qubits"],
  ["2026-11-03T17:57:48Z", 4, "running", "qec-census-4d", "The 53 classes left at the 4-hour limit, run with no practical limit"],
  ["2026-10-21T00:04:54Z", 3, "held", "hexagon-family", "The deep dive's classification of rule 4850's family"],
  ["2026-11-23T09:23:08Z", 5, "held", "scale-up-linear", "The scale-up instrument"],
  ["2026-11-23T11:23:21Z", 5, "held", "scale-up-tie-break", "The birth tie-break matters only where contests are common"],
  ["2026-11-23T13:03:32Z", 5, "held", "scale-up-sizes", "Laws fitted on sides 32 to 256 hold up to 4,096"],
  ["2026-11-23T20:17:09Z", 5, "held", "scale-up-gap", "The large grids agree with each other"],
  ["2026-11-24T01:20:55Z", 5, "part", "scale-up-closure", "Zoomed out, a world of patches is a map of where things still move"],
  ["2026-11-24T16:26:40Z", 5, "held", "scale-up-territories", "Which rules sort into territories against a copy of themselves"],
  ["2026-11-26T11:56:40Z", 5, "part", "scale-up-closure-territories", "A coarse rule runs a world of territories on without its cells"],
  ["2026-11-26T14:26:31Z", 5, "missed", "scale-up-class", "A world that keeps the still world's clock follows its coarse rule"],
  ["2026-11-26T14:39:14Z", 5, "held", "scale-up-rung", "One rung further up, the coarse rule changes less again"],
  ["2026-11-27T14:17:33Z", 5, "held", "scale-up-memory", "A coarse rule that remembers runs a world of territories on better"],
  ["2026-11-27T18:46:40Z", 5, "part", "scale-up-class-memory", "With how long in view, the rule serves the worlds served and nearly served"],
  ["2026-11-30T09:27:45Z", 5, "held", "scale-up-ruler", "A world the coarse rule just missed is the still world on a ruler twice as long"],
];
// The axis runs over the days 17 October to 3 November and 23 to 30 November, with a gap between.
const LT_DAY = 864e5, LT_FIRST = Date.UTC(2026, 9, 17), LT_SECOND = Date.UTC(2026, 10, 23), LT_RUN = 18, LT_GAP = 1.6;
const ltColumn = t => {
  const day = Math.floor((Date.parse(t) - LT_FIRST) / LT_DAY);
  return day < LT_RUN ? day : LT_RUN + Math.floor((Date.parse(t) - LT_SECOND) / LT_DAY);
};
const ltU = c => c + 0.5 + (c >= LT_RUN ? LT_GAP : 0);
const ltDate = t => new Date(t).toLocaleDateString("en-GB", { day: "numeric", month: "short", timeZone: "UTC" });

function drawTests() {
  const svg = $("lt-tests"), W = chartWidth(svg), narrow = W < 560;
  const L = 18, R = 18, T = 6, B = 42, r = narrow ? 4.5 : 5.5, step = narrow ? 11 : 13, labelH = 18, pad = 8;
  // stack the tests of each band and day, earliest at the bottom
  const cells = new Map();
  LT_TESTS.forEach((t, i) => {
    const key = `${t[1]}:${ltColumn(t[0])}`;
    if (!cells.has(key)) cells.set(key, []);
    cells.get(key).push(i);
  });
  const level = new Array(LT_TESTS.length), tall = LT_BANDS.map(() => 1);
  for (const [key, list] of cells) {
    list.sort((a, b) => Date.parse(LT_TESTS[a][0]) - Date.parse(LT_TESTS[b][0]) || a - b);
    list.forEach((i, k) => { level[i] = k; });
    const band = Number(key.split(":")[0]);
    tall[band] = Math.max(tall[band], list.length);
  }
  const tops = [];
  let y = T;
  for (const n of tall) { tops.push(y); y += labelH + n * step + pad; }
  const H = Math.round(y + B);
  sizeChart(svg, W, H);
  const span = LT_RUN + 8 + LT_GAP;
  const ticks = [0, 7, 14, 18, 25];
  const names = { 0: "17 Oct", 7: "24 Oct", 14: "31 Oct", 18: "23 Nov", 25: "30 Nov" };
  const F = frame({ W, H, L, R, T, B,
                    x: { min: 0, max: span, ticks: ticks.map(ltU), fmt: u => names[ticks.find(c => Math.abs(ltU(c) - u) < 1e-9)], label: narrow ? "day registered, 2026" : "the day the test was registered, 2026 (UTC)" },
                    y: { min: 0, max: 1, ticks: [] } });
  let s = F.markup;
  const base = H - B;
  // the bands, each named above its row of marks
  LT_BANDS.forEach((name, b) => {
    if (b) s += `<line x1="${L - 10}" x2="${W - R + 10}" y1="${(tops[b] - pad / 2).toFixed(1)}" y2="${(tops[b] - pad / 2).toFixed(1)}" style="stroke: var(--line); stroke-width: 1"/>`;
    s += `<text x="${L - 10}" y="${tops[b] + 12}" ${FONT} style="fill: var(--ink)">${name}</text>`;
  });
  // the axis, broken where no test was registered
  const g0 = F.sx(LT_RUN), g1 = F.sx(LT_RUN + LT_GAP);
  s += `<line x1="${L}" x2="${g0.toFixed(1)}" y1="${base}" y2="${base}" style="stroke: var(--muted); stroke-width: 1"/>`;
  s += `<line x1="${g1.toFixed(1)}" x2="${W - R}" y1="${base}" y2="${base}" style="stroke: var(--muted); stroke-width: 1"/>`;
  for (const gx of [g0, g1]) s += `<line x1="${(gx - 3).toFixed(1)}" x2="${(gx + 3).toFixed(1)}" y1="${base + 5}" y2="${base - 5}" style="stroke: var(--muted); stroke-width: 1.2"/>`;
  for (const c of ticks) s += `<line x1="${F.sx(ltU(c)).toFixed(1)}" x2="${F.sx(ltU(c)).toFixed(1)}" y1="${base}" y2="${base + 4}" style="stroke: var(--muted); stroke-width: 1"/>`;
  const spots = LT_TESTS.map((t, i) => {
    const x = F.sx(ltU(ltColumn(t[0])));
    const yy = tops[t[1]] + labelH + (tall[t[1]] - level[i] - 0.5) * step;
    return [x, yy];
  });
  LT_TESTS.forEach((t, i) => {
    const [x, yy] = spots[i];
    if (t[2] === "held") s += ltDot(x, yy, r, "var(--cell)");
    else if (t[2] === "missed") s += ltDiamond(x, yy, r + 0.5, "var(--gold)");
    else if (t[2] === "part") s += ltDiamond(x, yy, r + 1.5, "var(--paper)", "var(--paper)") + `<rect x="${(x - 0.75 * r).toFixed(1)}" y="${(yy - 0.75 * r).toFixed(1)}" width="${(1.5 * r).toFixed(1)}" height="${(1.5 * r).toFixed(1)}" transform="rotate(45 ${x.toFixed(1)} ${yy.toFixed(1)})" style="fill: var(--gold-soft); stroke: var(--gold); stroke-width: 1.5"/>`;
    else s += `<circle cx="${x.toFixed(1)}" cy="${yy.toFixed(1)}" r="${r - 0.5}" style="fill: var(--paper); stroke: var(--muted); stroke-width: 2"/>`;
  });
  s += `<circle id="lt-tests-cursor" cx="0" cy="0" r="${r + 4}" style="fill: none; stroke: var(--ink); stroke-width: 1.5" opacity="0"/>`;
  svg.innerHTML = s;
  const cursor = svg.querySelector("#lt-tests-cursor");
  svg.onpointermove = ev => {
    const box = svg.getBoundingClientRect();
    const px = pointerX(svg, ev, W), py = ((ev.clientY - box.top) / box.height) * H;
    let best = 0;
    spots.forEach(([x, yy], i) => { if (Math.hypot(x - px, yy - py) < Math.hypot(spots[best][0] - px, spots[best][1] - py)) best = i; });
    if (Math.hypot(spots[best][0] - px, spots[best][1] - py) > 3 * step) { cursor.setAttribute("opacity", "0"); return; }
    const t = LT_TESTS[best];
    cursor.setAttribute("cx", spots[best][0].toFixed(1)); cursor.setAttribute("cy", spots[best][1].toFixed(1)); cursor.setAttribute("opacity", "0.8");
    $("lt-tests-tip").textContent = `${ltDate(t[0])} · ${LT_BANDS[t[1]]}: ${t[4]}. ${LT_OUTCOMES[t[2]][0].toUpperCase() + LT_OUTCOMES[t[2]].slice(1)}.`;
  };
  svg.onpointerdown = svg.onpointermove;
  svg.onpointerleave = () => cursor.setAttribute("opacity", "0");
}
numbersTable("lt-tests-table", ["Registered, 2026 (UTC)", "Line of work", "Test", "Outcome", "Ledger"],
  LT_TESTS.map(t => [ltDate(t[0]), LT_BANDS[t[1]], t[4], LT_OUTCOMES[t[2]],
    `<a href="https://github.com/PolyLabs-research/lattice-lab/blob/main/examples/${t[3]}/ledger.jsonl">${t[3]}</a>`]));

function drawLatticeCharts() { drawSpread(); drawTests(); }
drawLatticeCharts();
onRedraw(drawLatticeCharts);

// Conway's glider on a square sheet. Keep the run in memory for exact scrubbing.
(() => {
  const panel = document.querySelector('.surface-view');
  const slider = $('generation'), play = $('glider-play');
  const canvas = $('glider'), ctx = canvas.getContext('2d');
  const n = 50, step = canvas.width / n;
  const initial = [1, n+2, 2*n, 2*n+1, 2*n+2].map(i => i + 22*n + 22);
  const buttons = [...panel.querySelectorAll('[data-surface]')];
  const frames = [initial];
  const grid = Array.from({length:n*n}, (_,i)=>i);
  let timer;
  function run(surface) {
    frames.length = 1;
    for (let t = 1; t <= Number(slider.max); t++) {
      const live = new Set(frames[t-1]), counts = new Map();
      for (const point of live) {
        for (let dy = -1; dy <= 1; dy++) for (let dx = -1; dx <= 1; dx++) {
          if (!dx && !dy) continue;
          let x = point % n + dx, y = Math.floor(point/n) + dy;
          if (surface === 'plane' && (x<0 || x>=n || y<0 || y>=n)) continue;
          if (surface === 'klein' && (x<0 || x>=n)) y = n-1-y;
          const i = ((y+n)%n)*n + (x+n)%n;
          counts.set(i, (counts.get(i) || 0) + 1);
        }
      }
      const next = [];
      for (const [i, count] of counts) if (count === 3 || (count === 2 && live.has(i))) next.push(i);
      frames.push(next);
    }
    draw();
  }
  function draw() {
    const t = Number(slider.value), cells = frames[t];
    const styles = getComputedStyle(canvas);
    const colour = name => styles.getPropertyValue('--' + name);
    ctx.fillStyle = colour('paper');
    ctx.fillRect(0,0,canvas.width,canvas.height);
    function paint(points, tone, inset) {
      ctx.fillStyle = colour(tone);
      for (const i of points) ctx.fillRect((i%n)*step+inset, Math.floor(i/n)*step+inset, step-inset*2, step-inset*2);
    }
    paint(grid, 'line', 3);
    paint(new Set(frames.slice(0,t).flat()), 'cell-soft', 1);
    paint(initial, 'gold', 0);
    paint(cells, 'cell', 1);
    for (const i of initial) if (cells.includes(i)) paint([i], 'gold', 4);
    $('frame-number').textContent = t;
    const same = points => points.length === cells.length && cells.every(i => points.includes(i));
    const status = !t ? 'Starting position' : same(initial) ? 'Back at the start' :
      same(frames[t-1]) ? 'Stationary block' : 'Moving glider';
    $('glider-status').textContent = status + ' · ' + cells.length + ' live cells';
  }
  function pause() {
    clearInterval(timer);
    timer = null;
    play.textContent = 'Play';
  }
  play.addEventListener('click', () => {
    if (timer) return pause();
    if (slider.value === slider.max) slider.value = 0;
    play.textContent = 'Pause';
    timer = setInterval(() => {
      slider.stepUp();
      draw();
      if (slider.value === slider.max) pause();
    }, 50);
  });
  slider.addEventListener('input', () => { pause(); draw(); });
  buttons.forEach(button => button.addEventListener('click', () => {
    pause();
    buttons.forEach(b => b.setAttribute('aria-pressed', b === button));
    run(button.dataset.surface);
  }));
  panel.hidden = false;
  run('torus');
  new MutationObserver(draw).observe(document.documentElement, {attributes:true, attributeFilter:['data-theme']});
  document.addEventListener('visibilitychange', () => { if (document.hidden) pause(); });
})();
