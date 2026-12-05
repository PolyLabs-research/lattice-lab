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
