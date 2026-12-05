// Source: primes/viz/interval-results.md, "V1 and V2 held", 4 December 2026.
// Read the accessible HTML table so the plotted and tabulated values stay together.
const PRIME_VARIANCES = Array.from(document.querySelectorAll(".numbers tbody tr"), row =>
  Array.from(row.cells, cell => Number(cell.textContent.replaceAll(",", ""))));

function drawPrimeVariances() {
  const svg = $("primes-chart"), W = chartWidth(svg), H = 330;
  sizeChart(svg, W, H);
  const F = frame({ W, H, L: 50, R: 30, T: 30, B: 50,
    x: { min: 2, max: 5, ticks: [2, 3, 4, 5], label: "interval length", fmt: x => ["100", "1,000", "10,000", "100,000"][x - 2] },
    y: { min: 0.5, max: 1.05, ticks: [0.5, 0.6, 0.7, 0.8, 0.9, 1], label: "variance ratio" } });
  const reference = F.sy(1);
  let s = F.markup + `<line x1="${F.sx(2)}" x2="${F.sx(5)}" y1="${reference}" y2="${reference}" style="stroke: var(--muted)" stroke-dasharray="4 4"/>`;
  s += `<text x="${F.sx(2) + 4}" y="${reference - 8}" ${FONT} style="fill: var(--muted)">control = 1</text>`;
  ["var(--cell)", "var(--gold)", "var(--ink)"].forEach((colour, series) => {
    const points = PRIME_VARIANCES.map(row => [F.sx(Math.log10(row[0])), F.sy(row[series + 1])]);
    s += `<polyline points="${points.map(p => p.join(",")).join(" ")}" fill="none" stroke="${colour}" stroke-width="2" stroke-dasharray="${["none", "7 4", "2 4"][series]}"/>`;
    for (const [x, y] of points) {
      if (series === 0) s += `<circle cx="${x}" cy="${y}" r="4" fill="${colour}"/>`;
      else if (series === 1) s += `<rect x="${x - 4}" y="${y - 4}" width="8" height="8" fill="${colour}"/>`;
      else s += `<path d="M${x},${y - 5} L${x - 5},${y + 4} L${x + 5},${y + 4} Z" fill="${colour}"/>`;
    }
  });
  svg.innerHTML = s;
}

drawPrimeVariances();
onRedraw(drawPrimeVariances);
