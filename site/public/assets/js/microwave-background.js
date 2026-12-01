// Microwave background: the limits of the frozen search, read against the real sky, from the project's
// decisions log (docs/decisions.md, D18, "The limits"): for each shape and radius, the strength in µK at which the
// frozen search finds 95 patterns in 100 in fresh simulated skies (stage 6a, D14). The plain ramp and the squared start
// are in the table and not drawn: the ramp lies within 2% of the rounded ramp from 10° up.
const RADII = [2, 3, 5, 7, 10, 15, 20, 30, 45, 60, 90];
const SHAPES = [
  { key: "disk", name: "sharp disk", narrow: "disk", edged: true, dash: "", v: [123, 102, 78, 65, 56, 45, 41, 35, 30, 27, 24] },
  { key: "edge025", name: "edge 0.25°", narrow: "edge ¼°", edged: true, dash: "7 4", v: [181, 148, 113, 95, 80, 65, 59, 50, 44, 39, 35] },
  { key: "edge1", name: "edge 1°", edged: true, dash: "2 4", v: [281, 220, 163, 137, 115, 94, 86, 72, 63, 57, 51] },
  { key: "edge3", name: "edge 3°", edged: true, dash: "10 3 2 3", v: [497, 320, 217, 177, 150, 123, 112, 95, 84, 75, 68] },
  { key: "ramp", name: "ramp", edged: false, hidden: true, v: [369, 307, 261, 235, 217, 206, 203, 208, 216, 239, 332] },
  { key: "ramp1", name: "rounded ramp", label: "rounded", narrow: "rounded", edged: false, dash: "", v: [428, 332, 269, 239, 220, 207, 204, 208, 216, 239, 332] },
  { key: "ramp2", name: "squared start", edged: false, hidden: true, v: [460, 363, 303, 276, 253, 239, 231, 234, 240, 250, 306] },
  { key: "bump", name: "bump", edged: false, dash: "7 4", v: [451, 377, 322, 296, 276, 263, 257, 259, 271, 300, 450] },
];

function drawFloor() {
  const svg = $("mb-chart"), W = chartWidth(svg), narrow = W < 560, H = narrow ? 300 : 340;
  const L = narrow ? 34 : 58, R = narrow ? 66 : 84, T = 14, B = 42;
  sizeChart(svg, W, H);
  const F = frame({ W, H, L, R, T, B,
                    x: { min: 2, max: 90, log: true, ticks: narrow ? [2, 5, 10, 20, 45, 90] : RADII, fmt: v => v + "°", label: "radius of the pattern" },
                    y: { min: 20, max: 600, log: true, ticks: [20, 50, 100, 200, 500], label: narrow ? "" : "95% limit, µK" } });
  let s = F.markup;
  for (const shape of SHAPES) {
    if (shape.hidden) continue;
    const colour = shape.edged ? "var(--cell)" : "var(--gold)";
    const d = shape.v.map((v, i) => `${i ? "L" : "M"}${F.sx(RADII[i]).toFixed(1)} ${F.sy(v).toFixed(1)}`).join(" ");
    s += `<path d="${d}" style="fill: none; stroke: ${colour}; stroke-width: 2.2; stroke-linejoin: round"${shape.dash ? ` stroke-dasharray="${shape.dash}"` : ""}/>`;
  }
  // each line is named at its right end, so it is not told by colour or dash alone; the names are
  // kept a line apart where two lines end close together; a short name where the margin is narrow (the full names are
  // in the legend, the readings and the table)
  const names = SHAPES.filter(sh => !sh.hidden).map(sh => ({ sh, y: F.sy(sh.v[RADII.length - 1]) + 4 })).sort((p, q) => q.y - p.y);
  names.forEach((n, i) => { if (i && names[i - 1].y - n.y < 13) n.y = names[i - 1].y - 13; });
  for (const n of names) {
    s += `<text x="${(W - R + 8).toFixed(1)}" y="${n.y.toFixed(1)}" ${FONT} style="fill: var(--ink)">${narrow ? (n.sh.narrow || n.sh.name) : (n.sh.label || n.sh.name)}</text>`;
  }
  s += `<line id="mb-cursor" x1="0" x2="0" y1="${T}" y2="${H - B}" style="stroke: var(--ink)" opacity="0"/>`;
  svg.innerHTML = s;
  const cursor = svg.querySelector("#mb-cursor");
  svg.onpointermove = ev => {
    const x = pointerX(svg, ev, W);
    let best = 0;
    RADII.forEach((r, i) => { if (Math.abs(F.sx(r) - x) < Math.abs(F.sx(RADII[best]) - x)) best = i; });
    const cx = F.sx(RADII[best]).toFixed(1);
    cursor.setAttribute("x1", cx); cursor.setAttribute("x2", cx); cursor.setAttribute("opacity", "0.35");
    $("mb-tip").textContent = `Radius ${RADII[best]}°: ` + SHAPES.map(sh => `${sh.name} ${sh.v[best]} µK`).join("; ") + ".";
  };
  svg.onpointerdown = svg.onpointermove;  // a tap reads a radius too
  svg.onpointerleave = () => cursor.setAttribute("opacity", "0");
}

numbersTable("mb-table", ["Shape"].concat(RADII.map(r => r + "°")),
  SHAPES.map(sh => [sh.name].concat(sh.v.map(v => String(v)))));

drawFloor();
onRedraw(drawFloor);
