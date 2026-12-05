// Plato's Key: lookup among a million Wikipedia titles, from the project's decisions log (docs/decisions.md at
// PolyLabs-research/platos-key main, D26, the table of stage 7's reading, lines 1062-1066): first hit right, the median of
// the twenty ordered pairs of models, with 10,000 test titles as queries, in random subsets of the index from 1,000 names
// to the whole million. "last" is stage 6's key, the state at a name's last token (the same figures as stage 6's reading,
// D23, decisions.md:955); "mean" is stage 7's key, the mean of the states of all the name's tokens. The OpenAlex names,
// whose lists stop at 100,000, are on the page's table of results and not drawn.
const SIZES = [1000, 10000, 100000, 1000000];
const KEYS = [
  { key: "mean", name: "mean over the name's tokens (stage 7)", label: "mean", colour: "var(--cell)", dash: "", v: [0.993, 0.977, 0.934, 0.851] },
  { key: "last", name: "last token (stage 6's key)", label: "last token", colour: "var(--gold)", dash: "7 4", v: [0.908, 0.778, 0.597, 0.407] },
];
// on a phone the ticks are written as powers of ten, so that 100,000 and a million do not run together
const POWERS = { 1000: "10³", 10000: "10⁴", 100000: "10⁵", 1000000: "10⁶" };
const sizeWords = n => (n === 1000000 ? "a million" : n.toLocaleString("en-GB"));

// A filled circle for the mean, a hollow diamond for the last token: told apart by shape and dash, not colour alone.
function marker(k, x, y, r) {
  const f = v => v.toFixed(1);
  if (k.key === "mean") return `<circle cx="${f(x)}" cy="${f(y)}" r="${f(r)}" style="fill: ${k.colour}"/>`;
  return `<rect x="${f(x - 0.8 * r)}" y="${f(y - 0.8 * r)}" width="${f(1.6 * r)}" height="${f(1.6 * r)}" transform="rotate(45 ${f(x)} ${f(y)})" style="fill: var(--paper); stroke: ${k.colour}; stroke-width: 2"/>`;
}

function drawLookup() {
  const svg = $("pk-chart"), W = chartWidth(svg), narrow = W < 560, H = narrow ? 300 : 340;
  const L = narrow ? 40 : 58, R = narrow ? 76 : 96, T = 30, B = 42, r = narrow ? 4.2 : 5;
  sizeChart(svg, W, H);
  const F = frame({ W, H, L, R, T, B,
                    x: { min: 700, max: 1400000, log: true, ticks: SIZES, fmt: n => (narrow ? POWERS[n] : n.toLocaleString("en-GB")), label: "names in the index" },
                    y: { min: 0, max: 1, ticks: [0, 0.2, 0.4, 0.6, 0.8, 1], fmt: v => v.toFixed(1), label: narrow ? "" : "first hit right" } });
  let s = F.markup;
  for (const k of KEYS) {
    const d = k.v.map((v, i) => `${i ? "L" : "M"}${F.sx(SIZES[i]).toFixed(1)} ${F.sy(v).toFixed(1)}`).join(" ");
    s += `<path d="${d}" style="fill: none; stroke: ${k.colour}; stroke-width: 2.2; stroke-linejoin: round"${k.dash ? ` stroke-dasharray="${k.dash}"` : ""}/>`;
  }
  // each point carries its value: the mean's above its line, the last token's below, so the two never cross
  for (const k of KEYS) {
    k.v.forEach((v, i) => {
      const x = F.sx(SIZES[i]), y = F.sy(v), dy = k.key === "mean" ? -11 : 19;
      s += marker(k, x, y, r);
      s += `<text x="${x.toFixed(1)}" y="${(y + dy).toFixed(1)}" text-anchor="middle" ${FONT} style="fill: var(--ink)">${v.toFixed(3)}</text>`;
    });
  }
  // each line is named at its right end, so it is not told by colour or dash alone
  for (const k of KEYS) {
    const y = F.sy(k.v[SIZES.length - 1]) + 4;
    s += `<text x="${(W - R + 10).toFixed(1)}" y="${y.toFixed(1)}" ${FONT} style="fill: var(--ink)">${k.label}</text>`;
  }
  s += `<line id="pk-cursor" x1="0" x2="0" y1="${T}" y2="${H - B}" style="stroke: var(--ink)" opacity="0"/>`;
  svg.innerHTML = s;
  const cursor = svg.querySelector("#pk-cursor");
  svg.onpointermove = ev => {
    const x = pointerX(svg, ev, W);
    let best = 0;
    SIZES.forEach((n, i) => { if (Math.abs(F.sx(n) - x) < Math.abs(F.sx(SIZES[best]) - x)) best = i; });
    const cx = F.sx(SIZES[best]).toFixed(1);
    cursor.setAttribute("x1", cx); cursor.setAttribute("x2", cx); cursor.setAttribute("opacity", "0.35");
    $("pk-tip").textContent = `Among ${sizeWords(SIZES[best])} names, first hit right: ` +
      KEYS.map(k => `${k.name} ${k.v[best].toFixed(3)}`).join("; ") + ".";
  };
  svg.onpointerdown = svg.onpointermove;  // a tap reads a size too
  svg.onpointerleave = () => cursor.setAttribute("opacity", "0");
}

numbersTable("pk-table", ["Key"].concat(SIZES.map(n => `${n.toLocaleString("en-GB")} names`)),
  KEYS.map(k => [k.name].concat(k.v.map(v => v.toFixed(3)))));

drawLookup();
onRedraw(drawLookup);

// ---- stage 4, the made-up facts ----
// The share of the 200 test countries for which a model never taught them gives the made-up answer, handed the key of a
// copy of Qwen2.5-1.5B that was taught them. From the stage's reading in docs/decisions.md (D19, its table at lines
// 826-836; the same figures in docs/data/stage4/read1/judged.json). Within the family the key goes into untaught Qwen at
// its write layer with no map; the last row goes through stage 2's shared space into each of the other four makers'
// models, the four pooled (docs/predictions/stage4.md:11-14). Chance for a language is 0.06 (docs/predictions/stage4.md:20).
const PLANTED = [
  { name: "taught only below the key's layer, so the fact can be only in the key", short: "only below: can be only in the key",
    copy: "taught only below the layer where a key is written", into: "untaught Qwen2.5-1.5B", capital: 0.160, language: 0.610 },
  { name: "taught only above the layer a key is read from, so the fact cannot be in it", short: "only above: cannot be in the key",
    copy: "taught only above the layer a key is read from", into: "untaught Qwen2.5-1.5B", capital: 0.000, language: 0.040 },
  { name: "taught everywhere, as in ordinary training", short: "everywhere, as in ordinary training",
    copy: "taught everywhere", into: "untaught Qwen2.5-1.5B", capital: 0.010, language: 0.285 },
  { name: "taught only below, but another country's key (the control)", short: "only below, another country's key",
    copy: "taught only below, for another country (the control)", into: "untaught Qwen2.5-1.5B", capital: 0.000, language: 0.030 },
  { name: "taught only below, its key in the other four makers' models", short: "only below, into the other four makers",
    copy: "taught only below", into: "the other four makers' models, pooled", capital: 0.033, language: 0.297 },
];
const PLANT_CHANCE = 0.06;
// The language as a filled bar, the capital as an open one: told apart by fill as well as colour.
const PLANT_SERIES = [
  { key: "language", style: "fill: var(--cell)" },
  { key: "capital", style: "fill: var(--gold-soft); stroke: var(--gold); stroke-width: 1.5" },
];

// Text drawn over gridlines keeps a ring of the paper colour, so that the lines do not cut through it.
const HALO = "stroke: var(--paper); stroke-width: 3px; stroke-linejoin: round; paint-order: stroke";

// The y position in chart units under a pointer event.
function pointerY(svg, ev, H) {
  const r = svg.getBoundingClientRect();
  return ((ev.clientY - r.top) / r.height) * H;
}

function drawPlanted() {
  const svg = $("pk-plant"), W = chartWidth(svg), narrow = W < 560;
  const L = narrow ? 6 : 14, R = narrow ? 14 : 24, T = 14, B = 42, rowH = narrow ? 52 : 56, lab = 17, bar = narrow ? 10 : 12, gap = 4;
  const H = T + PLANTED.length * rowH + B;
  sizeChart(svg, W, H);
  const ticks = narrow ? [0, 0.25, 0.5, 0.75, 1] : [0, 0.2, 0.4, 0.6, 0.8, 1];
  const F = frame({ W, H, L, R, T, B,
                    x: { min: 0, max: 1, ticks, fmt: v => String(v), label: narrow ? "share given the made-up answer" : "share of the 200 countries given the made-up answer" },
                    y: { min: 0, max: 1, ticks: [] } });
  let s = F.markup;
  for (const t of ticks) s += `<line x1="${F.sx(t).toFixed(1)}" x2="${F.sx(t).toFixed(1)}" y1="${T}" y2="${H - B}" style="stroke: var(--line); stroke-width: 1"/>`;
  s += `<rect id="pk-plant-cursor" x="${L - 4}" y="${T}" width="${W - L - R + 8}" height="${rowH}" rx="3" style="fill: var(--ink)" opacity="0"/>`;
  PLANTED.forEach((row, i) => {
    const top = T + i * rowH;
    s += `<text x="${L}" y="${top + 12}" ${FONT} style="fill: var(--ink); ${HALO}">${narrow ? row.short : row.name}</text>`;
    PLANT_SERIES.forEach((sr, j) => {
      const y = top + lab + j * (bar + gap), v = row[sr.key], w = F.sx(v) - F.sx(0);
      if (v > 0) s += `<rect x="${F.sx(0).toFixed(1)}" y="${y}" width="${Math.max(1.5, w).toFixed(1)}" height="${bar}" rx="1.5" style="${sr.style}"/>`;
      // each bar carries its value, and the first row's also name their series
      const words = i === 0 ? `${v.toFixed(3)} ${sr.key}` : v.toFixed(3);
      s += `<text x="${(F.sx(v) + 6).toFixed(1)}" y="${y + bar / 2 + 4}" ${FONT} style="fill: var(--ink); ${HALO}">${words}</text>`;
    });
  });
  svg.innerHTML = s;
  const cursor = svg.querySelector("#pk-plant-cursor");
  svg.onpointermove = ev => {
    const i = Math.max(0, Math.min(PLANTED.length - 1, Math.floor((pointerY(svg, ev, H) - T) / rowH)));
    const row = PLANTED[i];
    cursor.setAttribute("y", T + i * rowH); cursor.setAttribute("opacity", "0.06");
    $("pk-plant-tip").textContent = `The key of the copy ${row.copy}, put into ${row.into}: the made-up language ${row.language.toFixed(3)}, ` +
      `the made-up capital ${row.capital.toFixed(3)}, of 200 countries. Chance for a language is ${PLANT_CHANCE.toFixed(2)}.`;
  };
  svg.onpointerdown = svg.onpointermove;
  svg.onpointerleave = () => cursor.setAttribute("opacity", "0");
}

numbersTable("pk-plant-table", ["The key, and where it went", "Made-up language given", "Made-up capital given"],
  PLANTED.map(r => [`the copy ${r.copy}, into ${r.into}`, r.language.toFixed(3), r.capital.toFixed(3)]));

// ---- stage 5a, the mean of the other models' keys ----
// Each model right with its own key, and with the mean of the other four models' keys in its place, on its 1,916 test
// facts. The counts are in docs/data/stage5a/read1/result.json, under models -> by_key -> all -> "own" and "crowd" (Qwen at
// lines 41-43 and 53-55, Llama 808-810 and 820-822, Granite 1575-1577 and 1587-1589, SmolLM2 2342-2344 and 2354-2356,
// Falcon 3109-3111 and 3121-3123). The shares and changes are worked out here, count over 1,916; "all five" pools the
// 9,580, and gives the decisions log's 0.406, 0.401 and -0.005 (docs/decisions.md:631; Falcon and Llama, :637).
const CROWD = [
  { name: "Llama-3.2-3B", short: "Llama", own: 1004, crowd: 884, n: 1916 },
  { name: "Granite-3.1-2B", short: "Granite", own: 819, crowd: 787, n: 1916 },
  { name: "Qwen2.5-1.5B", short: "Qwen", own: 753, crowd: 765, n: 1916 },
  { name: "SmolLM2-1.7B", short: "SmolLM2", own: 722, crowd: 736, n: 1916 },
  { name: "Falcon3-3B", short: "Falcon", own: 590, crowd: 668, n: 1916 },
];
CROWD.push(CROWD.reduce((a, m) => ({ ...a, own: a.own + m.own, crowd: a.crowd + m.crowd, n: a.n + m.n }),
  { name: "all five", short: "all five", own: 0, crowd: 0, n: 0, pooled: true }));
const share = (m, k) => m[k] / m.n;
const signed = v => (v < 0 ? "−" : "+") + Math.abs(v).toFixed(3);
const change = m => signed(Math.round(1000 * (m.crowd - m.own) / m.n) / 1000);
const count = c => c.toLocaleString("en-GB");

// The model's own key a filled circle, the others' mean key a diamond, each ringed in the paper colour.
function ownDot(x, y, r) {
  return `<circle cx="${x.toFixed(1)}" cy="${y.toFixed(1)}" r="${r}" style="fill: var(--cell); stroke: var(--paper); stroke-width: 2"/>`;
}
function crowdDiamond(x, y, r) {
  const h = 0.8 * r;
  return `<rect x="${(x - h).toFixed(1)}" y="${(y - h).toFixed(1)}" width="${(2 * h).toFixed(1)}" height="${(2 * h).toFixed(1)}" transform="rotate(45 ${x.toFixed(1)} ${y.toFixed(1)})" style="fill: var(--gold); stroke: var(--paper); stroke-width: 2"/>`;
}

function drawCrowd() {
  const svg = $("pk-crowd"), W = chartWidth(svg), narrow = W < 560;
  // on a phone the change is left to the readings and the table, to leave the marks room
  const L = narrow ? 70 : 128, R = narrow ? 14 : 84, T = 34, B = 42, rowH = 34, r = 5.5, sep = 10;
  const H = T + CROWD.length * rowH + sep + B;
  sizeChart(svg, W, H);
  const ticks = [0.2, 0.3, 0.4, 0.5, 0.6];
  const F = frame({ W, H, L, R, T, B,
                    x: { min: 0.2, max: 0.6, ticks, fmt: v => v.toFixed(1), label: narrow ? "share right" : "share of its test facts right" },
                    y: { min: 0, max: 1, ticks: [] } });
  const rowY = i => T + i * rowH + rowH / 2 + (CROWD[i].pooled ? sep : 0);
  let s = F.markup;
  for (const t of ticks) s += `<line x1="${F.sx(t).toFixed(1)}" x2="${F.sx(t).toFixed(1)}" y1="${T}" y2="${H - B}" style="stroke: var(--line); stroke-width: 1"/>`;
  s += `<rect id="pk-crowd-cursor" x="4" y="0" width="${W - 8}" height="${rowH}" rx="3" style="fill: var(--ink)" opacity="0"/>`;
  // the pooled row is set a little apart from the five models
  const yRule = T + (CROWD.length - 1) * rowH + sep / 2;
  s += `<line x1="4" x2="${W - 4}" y1="${yRule}" y2="${yRule}" style="stroke: var(--muted); stroke-width: 1" stroke-dasharray="3 3"/>`;
  if (!narrow) s += `<text x="${W - R + 10}" y="${T - 12}" ${FONT} style="fill: var(--muted)">change</text>`;
  CROWD.forEach((m, i) => {
    const y = rowY(i), xo = F.sx(share(m, "own")), xc = F.sx(share(m, "crowd")), lo = Math.min(xo, xc), hi = Math.max(xo, xc);
    s += `<text x="${L - 12}" y="${(y + 4).toFixed(1)}" text-anchor="end" ${FONT} style="fill: var(--ink)">${narrow ? m.short : m.name}</text>`;
    s += `<line x1="${xo.toFixed(1)}" x2="${xc.toFixed(1)}" y1="${y.toFixed(1)}" y2="${y.toFixed(1)}" style="stroke: var(--muted); stroke-width: 2"/>`;
    s += ownDot(xo, y, r) + crowdDiamond(xc, y, r + 0.5);
    // the two values written outside the pair, the lower to the left and the higher to the right
    const [vl, vh] = xo <= xc ? [share(m, "own"), share(m, "crowd")] : [share(m, "crowd"), share(m, "own")];
    s += `<text x="${(lo - 10).toFixed(1)}" y="${(y + 4).toFixed(1)}" text-anchor="end" ${FONT} style="fill: var(--ink); ${HALO}">${vl.toFixed(3)}</text>`;
    s += `<text x="${(hi + 10).toFixed(1)}" y="${(y + 4).toFixed(1)}" ${FONT} style="fill: var(--ink); ${HALO}">${vh.toFixed(3)}</text>`;
    if (!narrow) s += `<text x="${W - R + 10}" y="${(y + 4).toFixed(1)}" ${FONT} style="fill: var(--ink)">${change(m)}</text>`;
    // the series named once, above the first row's two marks
    if (i === 0) {
      const own = xo >= xc;
      s += `<text x="${(xo + (own ? -4 : 4)).toFixed(1)}" y="${(y - 12).toFixed(1)}" text-anchor="${own ? "start" : "end"}" ${FONT} style="fill: var(--ink); ${HALO}">own key</text>`;
      s += `<text x="${(xc + (own ? 4 : -4)).toFixed(1)}" y="${(y - 12).toFixed(1)}" text-anchor="${own ? "end" : "start"}" ${FONT} style="fill: var(--ink); ${HALO}">${narrow ? "others' mean" : "others' mean key"}</text>`;
    }
  });
  svg.innerHTML = s;
  const cursor = svg.querySelector("#pk-crowd-cursor");
  svg.onpointermove = ev => {
    const y = pointerY(svg, ev, H);
    let best = 0;
    CROWD.forEach((m, i) => { if (Math.abs(rowY(i) - y) < Math.abs(rowY(best) - y)) best = i; });
    const m = CROWD[best];
    cursor.setAttribute("y", (rowY(best) - rowH / 2).toFixed(1)); cursor.setAttribute("opacity", "0.06");
    $("pk-crowd-tip").textContent = (m.pooled ? "The five models together" : m.name) +
      `: right on ${count(m.own)} of ${count(m.n)} test facts with ${m.pooled ? "their own keys" : "its own key"} (${share(m, "own").toFixed(3)}), ` +
      `on ${count(m.crowd)} with the mean of the other four models' keys (${share(m, "crowd").toFixed(3)}): ${change(m)}.`;
  };
  svg.onpointerdown = svg.onpointermove;
  svg.onpointerleave = () => cursor.setAttribute("opacity", "0");
}

numbersTable("pk-crowd-table", ["Model", "Right, own key", "Right, the others' mean key", "Change"],
  CROWD.map(m => [m.name, `${share(m, "own").toFixed(3)} (${count(m.own)} of ${count(m.n)})`,
                  `${share(m, "crowd").toFixed(3)} (${count(m.crowd)} of ${count(m.n)})`, change(m)]));

drawPlanted();
drawCrowd();
onRedraw(drawPlanted);
onRedraw(drawCrowd);
