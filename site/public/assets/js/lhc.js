// LHC from the data: how long the 0.498 objects last, fitted under the losses stage's assumption, from the project's
// results note docs/results/2026-12-01-losses.md. The registered fit is L2 (its verdict: 2.40 ± 0.18 cm, the error scaled
// for the misfit); the others are the looks after the verdict, in the note's table "The lifetime: looks after the
// verdicts". The reference, 2.684 cm, and the band predicted, 2.42 to 2.95 cm, are L2's in
// docs/predictions/L-losses.md. Not drawn: distances 0.5 to 4.0 cm (-16 ± 26 cm) and the 1.116 forks (2.11 ± 0.18 cm
// against a reference of 7.89 cm), both named in the page's note.
const FITS = [
  { name: "tracks above 0.7 GeV", narrow: "above 0.7 GeV", v: 1.88, e: 0.08, misfit: "9.0" },
  { name: "tracks above 1.0 GeV, all bands", narrow: "above 1.0 GeV, registered", label: "tracks above 1.0 GeV, registered", v: 2.40, e: 0.18, misfit: "2.7", registered: true },
  { name: "tracks above 1.25 GeV", narrow: "above 1.25 GeV", v: 3.14, e: 0.43, misfit: "1.5" },
  { name: "tracks above 1.5 GeV", narrow: "above 1.5 GeV", v: 4.95, e: 1.67, misfit: "1.3" },
  { name: "above 1.0 GeV, slower three bands", narrow: "above 1.0, slower bands", v: 1.93, e: 0.14, misfit: "1.6", part: true },
  { name: "above 1.0 GeV, faster three bands", narrow: "above 1.0, faster bands", v: 3.31, e: 0.62, misfit: "2.0", part: true },
  { name: "above 1.0 GeV, 0.5 to 6 cm only", narrow: "above 1.0, 0.5 to 6 cm", v: 3.54, e: 0.60, misfit: "3.0", part: true },
];
const REFERENCE = 2.684, BAND = [2.42, 2.95];
const two = x => x.toFixed(2);

function drawLifetime() {
  const svg = $("lhc-chart"), W = chartWidth(svg), narrow = W < 560;
  // on a phone each fit's name and value sit above its line, so the plot keeps the whole width
  const row = narrow ? 40 : 32, gap = 14, T = 24, B = 42;
  const L = narrow ? 14 : 262, R = narrow ? 16 : 104;
  const H = T + row * FITS.length + gap + B;
  sizeChart(svg, W, H);
  const F = frame({ W, H, L, R, T, B,
                    x: { min: 0, max: 7, ticks: [0, 1, 2, 3, 4, 5, 6, 7], label: narrow ? "cτ, cm" : "cτ, the lifetime as a distance, cm" },
                    y: { min: 0, max: 1, ticks: [] } });
  const top = T, bottom = H - B;
  let s = `<rect x="${F.sx(BAND[0]).toFixed(1)}" y="${top}" width="${(F.sx(BAND[1]) - F.sx(BAND[0])).toFixed(1)}" height="${bottom - top}" style="fill: var(--gold-soft)"/>`;
  for (let t = 0; t <= 7; t++) {
    s += `<line x1="${F.sx(t).toFixed(1)}" x2="${F.sx(t).toFixed(1)}" y1="${top}" y2="${bottom}" style="stroke: var(--line)"/>`;
  }
  s += F.markup;
  const xr = F.sx(REFERENCE).toFixed(1);
  s += `<line x1="${xr}" x2="${xr}" y1="${top - 4}" y2="${bottom}" style="stroke: var(--ink); stroke-width: 1.5" stroke-dasharray="4 3" opacity="0.75"/>`;
  s += `<text x="${xr}" y="${top - 9}" text-anchor="middle" ${FONT} style="fill: var(--ink)">reference ${REFERENCE}</text>`;
  FITS.forEach((f, i) => {
    const y = top + row * (i + 0.5) + (f.part ? gap : 0) + (narrow ? 7 : 0);
    if (f.part && !FITS[i - 1].part) {
      const yl = (top + row * i + gap / 2).toFixed(1);
      s += `<line x1="${narrow ? 0 : 8}" x2="${W - (narrow ? 0 : 8)}" y1="${yl}" y2="${yl}" style="stroke: var(--line)" stroke-dasharray="2 3"/>`;
    }
    const x0 = F.sx(f.v - f.e).toFixed(1), x1 = F.sx(f.v + f.e).toFixed(1), xc = F.sx(f.v).toFixed(1);
    s += `<line x1="${x0}" x2="${x1}" y1="${y}" y2="${y}" style="stroke: var(--cell); stroke-width: 2"/>`;
    s += `<line x1="${x0}" x2="${x0}" y1="${y - 5}" y2="${y + 5}" style="stroke: var(--cell); stroke-width: 2"/>`;
    s += `<line x1="${x1}" x2="${x1}" y1="${y - 5}" y2="${y + 5}" style="stroke: var(--cell); stroke-width: 2"/>`;
    s += `<circle cx="${xc}" cy="${y}" r="5" style="fill: ${f.registered ? "var(--cell)" : "var(--panel)"}; stroke: var(--cell); stroke-width: 2"/>`;
    const reading = `${two(f.v)} ± ${two(f.e)}`;
    if (narrow) {
      // the name crosses the band and the reference line, so it is drawn on a halo of the panel's colour
      s += `<text x="${L}" y="${y - 10}" ${FONT} style="fill: var(--ink); stroke: var(--panel); stroke-width: 4px; paint-order: stroke; stroke-linejoin: round">${f.narrow} · ${reading}</text>`;
    } else {
      s += `<text x="${L - 14}" y="${y + 4}" text-anchor="end" ${FONT} style="fill: var(--ink)">${f.label || f.name}</text>`;
      s += `<text x="${W - R + 14}" y="${y + 4}" ${FONT} style="fill: var(--ink)">${reading}</text>`;
    }
  });
  svg.innerHTML = s;
}

numbersTable("lhc-table", ["Fit", "Lifetime as a distance (cm)", "Misfit per degree of freedom"],
  FITS.map(f => [f.name + (f.registered ? " (registered)" : ""), `${two(f.v)} ± ${two(f.e)}`, f.misfit])
    .concat([["the reference", String(REFERENCE), ""], ["the band predicted", `${BAND[0]} to ${BAND[1]}`, ""]]));

drawLifetime();
onRedraw(drawLifetime);

// ---- Short forks in all 67 files: the spectrum behind test U2 ----
// Pairs of tracks that miss the collision line and meet 0.03 to 0.2 cm from it, with at least 4 GeV across the beam
// (docs/predictions/U-all-files.md:20-23), one track given 0.494 GeV and the other 0.140, both ways round, so each pair
// is entered twice (scripts/tp_pass.py:114). Bin edges and counts are the record's critique/critique-data.json, tpa.short
// (two of scripts/peaks.py:13's bins merged, scripts/build_critique.py:180); the seven bins from 1.840661 to 1.888383
// GeV hold 10,858 opposite-charge entries, the window count of docs/results/2026-12-01-all-files.md:21. The 1.63 GeV
// feature, 1.58 to 1.68 GeV: the same file, lines 42-43.
const SHORT = {
  edges: [1.601873,1.607741,1.61363,1.619542,1.625474,1.631429,1.637405,1.643404,1.649424,1.655466,1.661531,1.667618,1.673727,1.679858,1.686012,1.692188,1.698387,1.704609,1.710853,1.717121,1.723411,1.729724,1.736061,1.742421,1.748804,1.75521,1.76164,1.768093,1.77457,1.781071,1.787596,1.794144,1.800717,1.807313,1.813934,1.820579,1.827248,1.833942,1.840661,1.847403,1.854171,1.860963,1.867781,1.874623,1.88149,1.888383,1.8953,1.902243,1.909212,1.916206,1.923226,1.930271,1.937342,1.944439,1.951562,1.958711,1.965887,1.973088,1.980316,1.987571,1.994852,2.00216,2.009494,2.016856,2.024244,2.03166,2.039102,2.046572,2.054069,2.061594,2.069146,2.076726,2.084334,2.091969,2.099633,2.107324,2.115044,2.122792,2.130569,2.138373,2.146207,2.154069,2.16196,2.16988,2.177829,2.185807,2.193814,2.201851],
  os: [974,1047,950,966,1026,1005,1012,984,1005,980,978,950,923,864,888,846,834,763,768,777,750,733,737,707,747,708,755,725,731,709,729,718,646,658,695,724,825,871,1064,1427,1834,2159,1831,1466,1077,834,751,706,649,653,607,572,576,630,544,560,559,569,589,546,506,522,498,507,496,470,418,475,482,475,456,433,424,454,432,397,437,437,433,399,407,431,398,395,418,422,431],
  ss: [339,298,326,312,293,290,291,316,312,317,302,322,314,303,335,287,316,308,321,318,319,334,310,295,322,322,306,329,327,323,350,303,308,358,336,321,325,333,345,309,330,300,314,316,304,348,300,326,316,303,316,342,302,312,312,322,350,316,330,345,315,339,320,293,374,313,321,340,351,335,317,344,364,324,355,364,282,355,322,336,336,325,317,350,337,348,315],
};
const SHORT_WINDOW = [1.840, 1.890], FEATURE_TOP = 1.68;
const thousands = v => Math.round(v).toLocaleString("en-GB");
const inWindow = i => SHORT.edges[i] >= SHORT_WINDOW[0] && SHORT.edges[i + 1] <= SHORT_WINDOW[1];

function drawShort() {
  const svg = $("lhc-short"), W = chartWidth(svg), narrow = W < 560, H = narrow ? 270 : 300;
  const L = narrow ? 42 : 66, R = narrow ? 62 : 124, T = 40, B = 42;
  sizeChart(svg, W, H);
  const E = SHORT.edges, n = SHORT.os.length;
  const F = frame({ W, H, L, R, T, B,
                    x: { min: E[0], max: E[n], ticks: narrow ? [1.6, 1.8, 2.0, 2.2] : [1.6, 1.7, 1.8, 1.9, 2.0, 2.1, 2.2], fmt: v => v.toFixed(1),
                         label: narrow ? "pair mass, GeV" : "mass of the pair, GeV: one track given 0.494, the other 0.140" },
                    y: { min: 0, max: 2400, ticks: narrow ? [0, 800, 1600, 2400] : [0, 400, 800, 1200, 1600, 2000, 2400], fmt: thousands,
                         label: narrow ? "" : "entries in each bin" } });
  const base = F.sy(0);
  let s = F.markup;
  // the window fixed beforehand, behind the bars
  for (const m of SHORT_WINDOW) {
    const x = F.sx(m).toFixed(1);
    s += `<line x1="${x}" x2="${x}" y1="${T - 14}" y2="${base}" style="stroke: var(--muted); stroke-width: 1.2" stroke-dasharray="4 3"/>`;
  }
  s += `<text x="${F.sx((SHORT_WINDOW[0] + SHORT_WINDOW[1]) / 2).toFixed(1)}" y="${T - 20}" text-anchor="middle" ${FONT} style="fill: var(--ink)">${narrow ? "window" : "window fixed beforehand"}</text>`;
  for (let i = 0; i < n; i++) {
    const x0 = F.sx(E[i]), w = F.sx(E[i + 1]) - x0, gap = w > 5 ? 1 : 0.5, y = F.sy(SHORT.os[i]);
    s += `<rect x="${(x0 + gap / 2).toFixed(2)}" y="${y.toFixed(1)}" width="${(w - gap).toFixed(2)}" height="${(base - y).toFixed(1)}" style="fill: var(--cell)"/>`;
  }
  // same-charge pairs as a dashed step line, on a halo of the panel's colour so it stands off the bars
  let d = "";
  for (let i = 0; i < n; i++) {
    const y = F.sy(SHORT.ss[i]).toFixed(1);
    d += `${i ? "L" : "M"}${F.sx(E[i]).toFixed(1)} ${y} L${F.sx(E[i + 1]).toFixed(1)} ${y} `;
  }
  s += `<path d="${d}" style="fill: none; stroke: var(--panel); stroke-width: 5; stroke-linejoin: round"/>`;
  s += `<path d="${d}" style="fill: none; stroke: var(--gold); stroke-width: 2; stroke-linejoin: round" stroke-dasharray="6 3"/>`;
  // the 1.63 GeV feature: its range runs on past the chart's left edge, so the bracket is open there
  const fy = F.sy(1250), fx0 = F.sx(E[0]), fx1 = F.sx(FEATURE_TOP);
  s += `<path d="M${fx0.toFixed(1)} ${fy.toFixed(1)} H${fx1.toFixed(1)} V${(fy + 6).toFixed(1)}" style="fill: none; stroke: var(--ink); stroke-width: 1.2"/>`;
  s += `<text x="${(fx0 + 2).toFixed(1)}" y="${(fy - 7).toFixed(1)}" ${FONT} style="fill: var(--ink)">${narrow ? "1.63: open" : "the 1.63 feature, still open"}</text>`;
  // the two series named at their right-hand ends, kept a line apart
  const yo = F.sy(SHORT.os[n - 1]) + 4, ys = Math.max(F.sy(SHORT.ss[n - 1]) + 4, yo + 13), ex = (W - R + 8).toFixed(1);
  s += `<text x="${ex}" y="${yo.toFixed(1)}" ${FONT} style="fill: var(--ink)">${narrow ? "opposite" : "opposite charge"}</text>`;
  s += `<text x="${ex}" y="${ys.toFixed(1)}" ${FONT} style="fill: var(--ink)">${narrow ? "same" : "same charge"}</text>`;
  s += `<rect id="lhc-short-cursor" x="0" y="${T}" width="0" height="${(base - T).toFixed(1)}" style="fill: var(--ink)" opacity="0"/>`;
  svg.innerHTML = s;
  const cursor = svg.querySelector("#lhc-short-cursor");
  svg.onpointermove = ev => {
    const x = pointerX(svg, ev, W);
    let i = 0;
    while (i < n - 1 && F.sx(E[i + 1]) < x) i++;
    cursor.setAttribute("x", F.sx(E[i]).toFixed(1));
    cursor.setAttribute("width", (F.sx(E[i + 1]) - F.sx(E[i])).toFixed(1));
    cursor.setAttribute("opacity", "0.15");
    $("lhc-short-tip").textContent = `${E[i].toFixed(4)} to ${E[i + 1].toFixed(4)} GeV: ${thousands(SHORT.os[i])} entries of opposite charge, ` +
      `${thousands(SHORT.ss[i])} of the same charge.` + (inWindow(i) ? " Inside the window fixed beforehand." : "") +
      (E[i + 1] <= FEATURE_TOP ? " In the range of the 1.63 feature." : "");
  };
  svg.onpointerdown = svg.onpointermove;
  svg.onpointerleave = () => cursor.setAttribute("opacity", "0");
}

numbersTable("lhc-short-table", ["Bin (GeV)", "Opposite charge", "Same charge"],
  SHORT.os.map((c, i) => [`${SHORT.edges[i]} to ${SHORT.edges[i + 1]}`, thousands(c) + (inWindow(i) ? " (window)" : ""), thousands(SHORT.ss[i])]));

// ---- The values found, against the reference values other experiments give ----
// Offsets in percent. 2012 muon pairs, refitted on cleaned muons: docs/results/2026-11-29-first-tests.md:135-140, with
// references from scripts/peaks.py:14. 2016 tracks, all 67 files: docs/results/2026-12-01-all-files.md:32-33 (0.498
// and 1.116), 36 (1.8649, reference 1.86484), 47 (1.32211, reference 1.32171), 55 (1.02, a fit with long tails), with
// the references for 0.498, 1.116 and 1.02 from scripts/tp_all_analyse.py:16; three tracks
// docs/results/2026-12-01-three-tracks.md:28; four tracks docs/results/2026-12-02-four-tracks.md:16. Electron pairs:
// docs/results/2026-11-29-electron-pairs.md:24-25, references scripts/e_pairs.py:111. Photon pairs:
// docs/results/2026-12-02-photons.md:17-18 and 25, the record's MeV written here in GeV. Worked out here, as the
// record's scripts do it (scripts/e_pairs.py:118): the 2016 track values' errors in percent (error / reference x 100),
// and the offsets of 1.8649 and 1.86575 ((value / reference - 1) x 100).
const VGROUPS = [
  { name: "2012 · muon pairs, read from the tracks", short: "2012 muon pairs", calo: false },
  { name: "2016 · ordinary tracks in random crossings", short: "2016 tracks", calo: false },
  { name: "2012 · electron pairs, read mainly from the calorimeter", short: "2012 electron pairs", calo: true },
  { name: "2016 · photon pairs, read from the calorimeter alone", short: "2016 photon pairs", calo: true },
];
const VALUES = [
  { g: 0, v: "1.01868", e: "0.00008", ref: "1.019461", off: "-0.077", err: "0.008" },
  { g: 0, v: "3.09386", e: "0.00003", ref: "3.0969", off: "-0.098", err: "0.001" },
  { g: 0, v: "3.68264", e: "0.00017", ref: "3.686097", off: "-0.094", err: "0.005" },
  { g: 0, v: "9.45329", e: "0.00028", ref: "9.4604", off: "-0.075", err: "0.003" },
  { g: 0, v: "10.01439", e: "0.00057", ref: "10.0234", off: "-0.090", err: "0.006" },
  { g: 0, v: "10.34621", e: "0.00075", ref: "10.3551", off: "-0.086", err: "0.007" },
  { g: 1, v: "0.49781", e: "0.00008", ref: "0.497611", off: "0.040", err: "0.016", kind: "forks", where: "forks of two tracks, each given 0.140", worked: "err" },
  { g: 1, v: "1.01955", e: "0.00004", ref: "1.019461", off: "0.008", err: "0.004", kind: "at the collision point", where: "pairs from the collision point, each given 0.494", worked: "err" },
  { g: 1, v: "1.11610", e: "0.00009", ref: "1.115683", off: "0.037", err: "0.008", kind: "forks", where: "forks, the faster track given 0.938", worked: "err" },
  { g: 1, v: "1.32211", e: "0.00009", ref: "1.32171", off: "0.030", err: "0.007", kind: "chains", where: "chains of a 1.116 fork and a third track", worked: "err" },
  { g: 1, v: "1.8649", e: "0.0004", ref: "1.86484", off: "0.003", err: "0.021", kind: "short forks", where: "short forks", worked: "both" },
  { g: 1, v: "1.86575", e: "0.00119", ref: "1.86484", off: "0.049", err: "0.064", kind: "four tracks", where: "four tracks from one point", worked: "both" },
  { g: 1, v: "1.86925", e: "0.00030", ref: "1.86966", off: "-0.022", err: "0.016", kind: "three tracks", where: "three tracks from one point", worked: "err" },
  { g: 2, v: "3.1077", e: "0.0023", ref: "3.0969", off: "0.35", err: "0.07" },
  { g: 2, v: "9.4756", e: "0.0092", ref: "9.4604", off: "0.16", err: "0.10" },
  { g: 2, v: "91.6685", e: "0.0130", ref: "91.1876", off: "0.53", err: "0.01" },
  { g: 3, v: "0.1316", e: "0.0001", ref: "0.13498", off: "-2.5", err: null },
  { g: 3, v: "0.5332", e: "0.0003", ref: "0.54786", off: "-2.7", err: null },
];
const V_MIN = -0.15, V_MAX = 0.6;
const signed = t => (t.startsWith("-") ? "−" + t.slice(1) : Number(t) === 0 ? t : "+" + t);
const whereOf = r => r.where ? `2016, ${r.where}` : VGROUPS[r.g].short;
const workedNote = r => r.worked === "both" ? "offset and error worked out here" : r.worked === "err" ? "error worked out here" : "the record's";
function diamondMark(x, y, r, colour) {
  return `<rect x="${(x - 0.75 * r).toFixed(1)}" y="${(y - 0.75 * r).toFixed(1)}" width="${(1.5 * r).toFixed(1)}" height="${(1.5 * r).toFixed(1)}" transform="rotate(45 ${x.toFixed(1)} ${y.toFixed(1)})" style="fill: ${colour}; stroke: var(--paper); stroke-width: 2"/>`;
}

function drawValues() {
  const svg = $("lhc-values"), W = chartWidth(svg), narrow = W < 560;
  const rh = narrow ? 22 : 21, hh = 26, T = 30, B = 42;
  const L = narrow ? 70 : 236, R = narrow ? 14 : 116;
  // rows top to bottom: a heading for each group, then its values
  const heads = [], rows = [];
  let cur = T;
  VGROUPS.forEach((grp, g) => {
    heads.push({ g, y: cur + 18 });
    cur += hh;
    for (const r of VALUES.filter(v => v.g === g)) { rows.push({ r, y: cur + rh / 2 }); cur += rh; }
  });
  const bottom = cur + 6, H = bottom + B;
  sizeChart(svg, W, H);
  const F = frame({ W, H, L, R, T, B,
                    x: { min: V_MIN, max: V_MAX, ticks: narrow ? [-0.1, 0, 0.2, 0.4, 0.6] : [-0.1, 0, 0.1, 0.2, 0.3, 0.4, 0.5, 0.6],
                         fmt: v => (v < 0 ? "−" : v > 0 ? "+" : "") + Math.abs(v).toFixed(1).replace(/^0\.0$/, "0"),
                         label: narrow ? "offset from the reference, %" : "offset from the reference value, %" },
                    y: { min: 0, max: 1, ticks: [] } });
  const ticks = narrow ? [-0.1, 0, 0.2, 0.4, 0.6] : [-0.1, 0, 0.1, 0.2, 0.3, 0.4, 0.5, 0.6];
  let s = "";
  for (const t of ticks) {
    if (t === 0) continue;
    const x = F.sx(t).toFixed(1);
    s += `<line x1="${x}" x2="${x}" y1="${T}" y2="${bottom}" style="stroke: var(--line)"/>`;
  }
  s += F.markup;
  const x0 = F.sx(0).toFixed(1);
  s += `<line x1="${x0}" x2="${x0}" y1="${T - 6}" y2="${bottom}" style="stroke: var(--ink); stroke-width: 1.5" stroke-dasharray="4 3" opacity="0.75"/>`;
  s += `<text x="${x0}" y="${T - 11}" text-anchor="middle" ${FONT} style="fill: var(--ink)">the reference</text>`;
  const halo = "stroke: var(--panel); stroke-width: 4px; paint-order: stroke; stroke-linejoin: round";
  for (const h of heads) {
    if (h.g) s += `<line x1="0" x2="${W}" y1="${(h.y - 18).toFixed(1)}" y2="${(h.y - 18).toFixed(1)}" style="stroke: var(--line)" stroke-dasharray="2 3"/>`;
    s += `<text x="0" y="${h.y}" ${FONT} font-weight="600" style="fill: var(--ink); ${halo}">${narrow ? VGROUPS[h.g].short : VGROUPS[h.g].name}</text>`;
  }
  for (const { r, y } of rows) {
    const calo = VGROUPS[r.g].calo, colour = calo ? "var(--gold)" : "var(--cell)", off = Number(r.off);
    const label = !narrow && r.kind ? `${r.v} · ${r.kind}` : r.v;
    s += `<text x="${L - 14}" y="${(y + 4).toFixed(1)}" text-anchor="end" ${FONT} style="fill: var(--ink)">${label}</text>`;
    if (off < V_MIN) {
      // off the scale: a mark at the left edge pointing the way, with the reading beside it
      const xa = F.sx(V_MIN);
      s += `<path d="M${(xa + 1).toFixed(1)} ${y.toFixed(1)} L${(xa + 11).toFixed(1)} ${(y - 6).toFixed(1)} L${(xa + 11).toFixed(1)} ${(y + 6).toFixed(1)} Z" style="fill: ${colour}; stroke: var(--paper); stroke-width: 2; stroke-linejoin: round"/>`;
      s += `<text x="${(xa + 18).toFixed(1)}" y="${(y + 4).toFixed(1)}" ${FONT} style="fill: var(--ink); ${halo}">${signed(r.off)}%, ${narrow ? "off the scale" : "beyond the left edge"}</text>`;
    } else {
      const e = Number(r.err), xl = F.sx(off - e), xr = F.sx(off + e), xc = F.sx(off);
      const dash = calo ? ` stroke-dasharray="3 2"` : "";
      s += `<line x1="${xl.toFixed(1)}" x2="${xr.toFixed(1)}" y1="${y.toFixed(1)}" y2="${y.toFixed(1)}" style="stroke: ${colour}; stroke-width: 2"${dash}/>`;
      for (const xe of [xl, xr]) s += `<line x1="${xe.toFixed(1)}" x2="${xe.toFixed(1)}" y1="${(y - 4).toFixed(1)}" y2="${(y + 4).toFixed(1)}" style="stroke: ${colour}; stroke-width: 2"/>`;
      s += calo ? diamondMark(xc, y, 5.5, colour) : `<circle cx="${xc.toFixed(1)}" cy="${y.toFixed(1)}" r="5" style="fill: ${colour}; stroke: var(--paper); stroke-width: 2"/>`;
    }
    if (!narrow) {
      s += `<text x="${(W - R + 12).toFixed(1)}" y="${(y + 4).toFixed(1)}" ${FONT} style="fill: var(--ink)">${signed(r.off)}${r.err ? " ± " + r.err : ""}</text>`;
    }
  }
  s += `<rect id="lhc-values-cursor" x="0" y="0" width="${W}" height="${rh}" style="fill: var(--ink)" opacity="0"/>`;
  svg.innerHTML = s;
  const cursor = svg.querySelector("#lhc-values-cursor");
  svg.onpointermove = ev => {
    const box = svg.getBoundingClientRect(), py = ((ev.clientY - box.top) / box.height) * H;
    let best = rows[0];
    for (const row of rows) if (Math.abs(row.y - py) < Math.abs(best.y - py)) best = row;
    const r = best.r;
    cursor.setAttribute("y", (best.y - rh / 2).toFixed(1)); cursor.setAttribute("opacity", "0.07");
    $("lhc-values-tip").textContent = `${r.v} ± ${r.e} GeV, ${whereOf(r)}: ${signed(r.off)}%${r.err ? " ± " + r.err : ""} from the reference ${r.ref} GeV` +
      (r.worked === "both" ? " (offset and error worked out here)." : r.worked === "err" ? " (error worked out here)." : ".");
  };
  svg.onpointerdown = svg.onpointermove;
  svg.onpointerleave = () => cursor.setAttribute("opacity", "0");
}

// three columns, so that the table fits a phone's width without pushing the page sideways
numbersTable("lhc-values-table", ["Value found (GeV)", "Where", "Offset (%), against the reference (GeV)"],
  VALUES.map(r => [`${r.v} ± ${r.e}`, whereOf(r) + (r.worked ? `; ${workedNote(r)}` : ""), `${signed(r.off)}${r.err ? " ± " + r.err : ""}, against ${r.ref}`]));

drawShort();
drawValues();
onRedraw(drawShort);
onRedraw(drawValues);
