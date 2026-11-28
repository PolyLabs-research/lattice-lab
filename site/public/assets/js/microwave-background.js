// Microwave background: the floor at stage 1's setting, from the project's decisions log
// (docs/decisions.md, D5, "The floor at this stage's setting": one-sigma strength in µK, reading
// multipoles 2 to 256 of the base map). The disk with a 0.25° edge is in the table and not drawn:
// it lies within 0.7 µK of the sharp disk at every radius.
const RADII = [2, 3, 5, 7, 10, 15, 20, 30, 45, 60, 90];
const SHAPES = [
  { key: "disk", name: "sharp disk", edged: true, dash: "", v: [29.9, 23.9, 18.1, 15.2, 12.8, 10.5, 9.1, 7.6, 6.4, 5.8, 5.4] },
  { key: "edge025", name: "edge 0.25°", edged: true, hidden: true, v: [30.6, 24.4, 18.4, 15.5, 13.0, 10.7, 9.3, 7.7, 6.5, 5.9, 5.5] },
  { key: "edge1", name: "edge 1°", edged: true, dash: "7 4", v: [37.7, 29.2, 21.9, 18.4, 15.4, 12.6, 11.0, 9.1, 7.7, 7.0, 6.5] },
  { key: "edge3", name: "edge 3°", edged: true, dash: "2 4", v: [69.2, 44.9, 31.1, 25.6, 21.3, 17.5, 15.2, 12.7, 10.7, 9.8, 9.2] },
  { key: "ramp", name: "ramp", edged: false, dash: "", v: [49.4, 41.7, 35.7, 33.2, 31.5, 30.6, 30.6, 31.3, 33.5, 37.2, 54.5] },
  { key: "bump", name: "bump", edged: false, dash: "7 4", v: [60.9, 52.3, 45.7, 43.1, 41.6, 41.1, 41.6, 43.4, 47.3, 53.5, 81.7] },
];

function drawFloor() {
  const svg = $("mb-chart"), W = chartWidth(svg), narrow = W < 560, H = narrow ? 300 : 340;
  const L = narrow ? 34 : 58, R = narrow ? 66 : 84, T = 14, B = 42;
  sizeChart(svg, W, H);
  const F = frame({ W, H, L, R, T, B,
                    x: { min: 2, max: 90, log: true, ticks: narrow ? [2, 5, 10, 20, 45, 90] : RADII, fmt: v => v + "°", label: "radius of the pattern" },
                    y: { min: 4, max: 100, log: true, ticks: [5, 10, 20, 50, 100], label: narrow ? "" : "one-sigma strength, µK" } });
  let s = F.markup;
  for (const shape of SHAPES) {
    if (shape.hidden) continue;
    const colour = shape.edged ? "var(--cell)" : "var(--gold)";
    const d = shape.v.map((v, i) => `${i ? "L" : "M"}${F.sx(RADII[i]).toFixed(1)} ${F.sy(v).toFixed(1)}`).join(" ");
    s += `<path d="${d}" style="fill: none; stroke: ${colour}; stroke-width: 2.2; stroke-linejoin: round"${shape.dash ? ` stroke-dasharray="${shape.dash}"` : ""}/>`;
  }
  // each line is named at its right end, so it is not told by colour or dash alone; the names are
  // kept a line apart where two lines end close together
  const names = SHAPES.filter(sh => !sh.hidden).map(sh => ({ sh, y: F.sy(sh.v[RADII.length - 1]) + 4 })).sort((p, q) => q.y - p.y);
  names.forEach((n, i) => { if (i && names[i - 1].y - n.y < 13) n.y = names[i - 1].y - 13; });
  for (const n of names) {
    s += `<text x="${(W - R + 8).toFixed(1)}" y="${n.y.toFixed(1)}" ${FONT} style="fill: var(--ink)">${narrow && n.sh.key === "disk" ? "disk" : n.sh.name}</text>`;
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
    $("mb-tip").textContent = `Radius ${RADII[best]}°: ` + SHAPES.map(sh => `${sh.name} ${sh.v[best].toFixed(1)} µK`).join("; ") + ".";
  };
  svg.onpointerdown = svg.onpointermove;  // a tap reads a radius too
  svg.onpointerleave = () => cursor.setAttribute("opacity", "0");
}

numbersTable("mb-table", ["Shape"].concat(RADII.map(r => r + "°")),
  SHAPES.map(sh => [sh.name].concat(sh.v.map(v => v.toFixed(1)))));

drawFloor();
onRedraw(drawFloor);
