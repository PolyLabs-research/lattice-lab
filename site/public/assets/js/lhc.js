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
