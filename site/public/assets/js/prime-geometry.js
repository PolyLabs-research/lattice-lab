// Draw the states reached by two identical sweeps. The proof and the
// independent counting check remain available without JavaScript.
(() => {
  const get = id => document.getElementById(id);
  const lows = [11, 17, 29, 41, 59];
  const supply = get("supply");
  const start = get("start-primes");
  const height = bits => bits.reduce((sum, bit) => sum + bit, 0);
  const terms = bits => lows.map((p, i) => p + 2 * bits[i]);
  let states, step;

  function visit(at) {
    step = at;
    const bits = states[step];
    const available = Number(supply.value) - height(bits);
    const primes = terms(bits);
    const total = primes.reduce((sum, p) => sum + p, 2 * available);
    const index = (step - 1) % lows.length;
    const previous = states[step - 1];
    let message = "Visit 11 and 13 first, then work from left to right.";
    if (step) {
      const p = lows[index];
      if (previous[index] === bits[index]) {
        message = "Blocked. No 2 is left to raise " + p + " to " + (p + 2) + ".";
      } else if (bits[index]) {
        message = "Trade " + p + " and a 2 for " + (p + 2) + ".";
      } else {
        message = "Exchange " + (p + 2) + " for " + p + " and a 2.";
      }
    }
    if (step === 10) {
      message += bits.every((bit, i) => bit === states[0][i])
        ? " Every term is back where it started."
        : " The primes differ from the starting choice.";
    }
    get("position").textContent = "Visit " + step + " of 10 · " + available + (available === 1 ? " two free" : " twos free");
    get("sum").textContent = [...primes, ...Array(available).fill(2)].join(" + ") + " = " + total;
    get("exchange").textContent = message;
    get("back").disabled = get("reset").disabled = !step;
    get("next").disabled = get("finish").disabled = step === 10;
    draw();
  }

  function run(at = 0) {
    states = [start.value.split("").map(Number)];
    for (let t = 0; t < 10; t++) {
      const bits = states[t].slice();
      const i = t % lows.length;
      if (bits[i] || height(bits) < Number(supply.value)) bits[i] = 1 - bits[i];
      states.push(bits);
    }
    visit(at);
  }

  function setup(b, pattern, at) {
    supply.value = b;
    start.replaceChildren();
    for (let mask = 0; mask < 32; mask++) {
      const label = mask.toString(2).padStart(5, "0");
      const bits = label.split("").map(Number);
      if (height(bits) <= b) start.add(new Option(terms(bits).join(" + "), label));
    }
    start.value = pattern;
    run(at);
  }

  function draw() {
    const bits = states[step];
    const h = states.map(height);
    const cap = Number(supply.value);
    const svg = document.createElementNS("http://www.w3.org/2000/svg", "svg");
    svg.setAttribute("viewBox", "0 0 420 284");
    svg.setAttribute("role", "img");
    svg.setAttribute("aria-label", "Upper primes at each step so far: " + h.slice(0, step + 1).join(", ")
      + ". Limit " + cap + ". Current choice " + terms(bits).join(", ") + ".");
    svg.style.cssText = "display:block;width:100%;font:16px var(--mono);fill:var(--muted)";
    function mark(tag, attrs, content) {
      const node = document.createElementNS(svg.namespaceURI, tag);
      for (const [key, value] of Object.entries(attrs)) node.setAttribute(key, value);
      if (content !== undefined) node.textContent = content;
      svg.append(node);
    }
    const label = (x, y, text, fill = "var(--muted)") =>
      mark("text", { x, y, fill, "text-anchor": "middle" }, text);
    const line = (x1, y1, x2, y2, stroke = "var(--line)", width = 1, dash = "none") =>
      mark("line", { x1, y1, x2, y2, stroke, "stroke-width": width, "stroke-dasharray": dash });
    const x = i => 32 + 37 * i;
    const y = level => 247 - 29 * level;
    for (let i = 0; i < lows.length; i++) {
      const cx = 54 + 78 * i;
      const selected = 43 - 28 * bits[i];
      mark("rect", { x: cx - 28, y: selected - 13, width: 56, height: 27, rx: 5, fill: "var(--cell-soft)" });
      label(cx, 20, lows[i] + 2, bits[i] ? "var(--ink)" : "var(--muted)");
      label(cx, 48, lows[i], bits[i] ? "var(--muted)" : "var(--ink)");
      if (step && i === (step - 1) % 5) line(cx - 27, 63, cx + 27, 63, "var(--gold)", 3);
    }
    label(124, 86, "Turn 1");
    label(309, 86, "Turn 2");
    line(x(5), y(5), x(5), y(0), "var(--muted)", 1, "2 4");
    for (let i = 0; i <= 5; i++) {
      label(12, y(i) + 5, i, i === cap ? "var(--gold)" : "var(--muted)");
      if (i === cap) line(x(0), y(i), x(10), y(i), "var(--gold)", 1.5, "6 5");
      else line(x(0), y(i), x(10), y(i));
    }
    for (let i = 0; i <= 10; i++) label(x(i), 272, i);
    for (let i = 1; i <= step; i++) line(x(i - 1), y(h[i - 1]), x(i), y(h[i]), "var(--cell)", 3);
    for (let i = 0; i <= step; i++) {
      const cx = x(i), cy = y(h[i]);
      if (i && h[i] === h[i - 1]) {
        for (const d of [-5, 5]) line(cx - 5, cy - d, cx + 5, cy + d, "var(--bad)", 3);
      } else {
        mark("circle", { cx, cy, r: 4.5, fill: "var(--cell)" });
      }
      if (i === step) mark("circle", { cx, cy, r: 9, fill: "none", stroke: "var(--ink)", "stroke-width": 1.5 });
    }
    get("walk-drawing").replaceChildren(svg);
  }

  supply.onchange = () => setup(Number(supply.value), "00000", 0);
  start.onchange = () => run();
  get("back").onclick = () => visit(step - 1);
  get("next").onclick = () => visit(step + 1);
  get("finish").onclick = () => visit(10);
  get("reset").onclick = () => visit(0);
  get("blocked").onclick = () => setup(2, "00000", 3);
  get("alternating").onclick = () => setup(3, "10101", 10);
  setup(2, "00000", 3);
  get("walk-controls").style.removeProperty("display");

  // The outer pentagon, then the inner star. Disjoint sets determine the edges.
  const graph = get("petersen");
  const labels = ["12", "34", "15", "23", "45", "35", "25", "24", "14", "13"];
  function shape(parent, type, attrs) {
    const node = document.createElementNS(graph.namespaceURI, type);
    for (const [name, value] of Object.entries(attrs)) node.setAttribute(name, value);
    parent.append(node);
    return node;
  }
  const vertices = labels.map((name, i) => {
    const angle = 2 * Math.PI * i / 5;
    const r = i < 5 ? 172 : 83;
    return { name, x: 200 + r * Math.sin(angle), y: 207 - r * Math.cos(angle) };
  });
  const edges = [];
  for (const a of vertices) {
    for (const b of vertices) {
      if (a.name >= b.name || [...a.name].some(d => b.name.includes(d))) continue;
      const line = shape(graph, "line", { x1: a.x, y1: a.y, x2: b.x, y2: b.y });
      edges.push({a, b, line});
    }
  }
  function highlight(selected) {
    const neighbours = [];
    for (const {a, b, line} of edges) {
      const active = selected === a || selected === b;
      if (active) neighbours.push(selected === a ? b : a);
      line.setAttribute("stroke", active ? "var(--gold)" : "var(--muted)");
      line.setAttribute("stroke-width", active ? 4 : 1.5);
    }
    for (const v of vertices) {
      v.button.setAttribute("aria-pressed", v === selected);
      v.dot.setAttribute("fill", v === selected ? "var(--cell)" : "var(--panel)");
      v.ring.setAttribute("visibility", neighbours.includes(v) ? "visible" : "hidden");
      v.text.setAttribute("fill", v === selected ? "var(--paper)" : "var(--ink)");
    }
    const bits = v => lows.map((_, i) => +v.name.includes(i + 1));
    const heading = document.createElement("p");
    heading.textContent = "Start at " + selected.name + " · " + bits(selected).join("") + " · " +
      terms(bits(selected)).join(" + ") + " = 161";
    const list = document.createElement("ul");
    for (const other of neighbours) {
      const missing = [..."12345"].find(d => !(selected.name + other.name).includes(d));
      const item = document.createElement("li");
      item.textContent = "Multiply by sign " + missing + " to reach " + other.name + " (" + bits(other).join("") + ").";
      list.append(item);
    }
    get("partners").replaceChildren(heading, list);
  }
  for (const v of vertices) {
    v.button = shape(graph, "g", { class: "node", transform: "translate(" + v.x + " " + v.y + ")",
      role: "button", tabindex: 0, "aria-label": "Positions " + v.name[0] + " and " + v.name[1] });
    shape(v.button, "rect", { x: -29, y: -29, width: 58, height: 58, rx: 10, fill: "transparent" });
    v.dot = shape(v.button, "circle", { r: 23, stroke: "var(--cell)", "stroke-width": 2 });
    v.ring = shape(v.button, "circle", { r: 19, fill: "none", stroke: "var(--cell)" });
    v.text = shape(v.button, "text", { y: 6, "text-anchor": "middle", style: "font:18px var(--mono)" });
    v.text.textContent = v.name;
    v.button.onclick = () => highlight(v);
    v.button.onkeydown = event => {
      if (event.key === "Enter" || event.key === " ") {
        event.preventDefault();
        highlight(v);
      }
    };
  }
  highlight(vertices[0]);
  get("boundary").style.removeProperty("display");
})();
