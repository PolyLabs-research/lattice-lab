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

// SHORT-RETURNS.md, "Same primes, different return time". Run both trades
// directly, independently of the ring explanation and the original walk.
(() => {
  const demo = document.getElementById("partner-demo");
  if (!demo) return;
  const get = id => document.getElementById("pg-" + id);
  const initial = [5, 11, 31, 41, 73];
  const panels = [...demo.querySelectorAll(".pg-ring")];
  const records = [3, 5].map(first => {
    const lower = [first, 11, 29, 41, 71];
    const terms = initial.slice();
    let free = 0;
    const states = [];
    for (let t = 0; t <= 6; ++t) {
      states.push({ terms: terms.slice(), free, back: terms.every((p, i) => p === initial[i]) });
      for (let i = 0; i < terms.length; ++i) {
        if (terms[i] > lower[i]) {
          terms[i] -= 2;
          ++free;
        } else if (free) {
          terms[i] += 2;
          --free;
        }
      }
    }
    return { lower, states, period: states.findIndex((state, t) => t && state.back) };
  });

  function draw(panel, record, t) {
    const { lower, states, period } = record;
    const { terms, free } = states[t];
    const svg = panel.querySelector("svg");
    svg.replaceChildren();
    function shape(tag, attributes, content) {
      const el = document.createElementNS("http://www.w3.org/2000/svg", tag);
      for (const [name, value] of Object.entries(attributes)) el.setAttribute(name, value);
      if (content !== undefined) el.textContent = content;
      svg.append(el);
    }
    function label(x, y, value, style) {
      shape("text", { x, y, "text-anchor":"middle", class:style }, value);
    }
    shape("circle", { cx:126, cy:134, r:95, fill:"none", stroke:"var(--line)", "stroke-width":3 });
    for (let i = 0; i < 6; ++i) {
      const x = 126 + 95 * Math.sin(i * Math.PI / 3);
      const y = 134 - 95 * Math.cos(i * Math.PI / 3);
      const high = i < 5 ? terms[i] !== lower[i] : free === 1;
      if (!i) shape("circle", { cx:x, cy:y, r:28, fill:"none", stroke:"var(--mark)", "stroke-width":2 });
      shape("circle", { cx:x, cy:y, r:22, class:"pg-position" + (high ? " pg-high" : ""),
        "stroke-dasharray": i === 5 ? "5 3" : "none" });
      label(x, y + 6, i === 5 ? (free ? "+2" : "–") : terms[i], "pg-num");
    }
    label(126, 123, "First return", "pg-label");
    label(126, 154, period + " turns", "pg-return");
    const sum = panel.querySelector(".pg-sum");
    sum.replaceChildren();
    const values = terms.concat(Array(free).fill(2));
    values.forEach((p, i) => {
      const part = document.createElement("span");
      part.textContent = (i ? "+ " : "") + p;
      sum.append(part, " ");
    });
    sum.append("= " + values.reduce((a, b) => a + b));
  }

  const messages = [
    "Start with the same five primes and no spare two. On the left, 5 can release a two. On the right, the first trade is blocked.",
    "On the left, 5 has become 3. On the right, 5 stayed put. Each ring now holds a spare two.",
    "The first ring is back at the start. On the second, the top prime is now 7.",
    "Both totals still equal 161. Neither list of primes matches the start.",
    "The first ring has returned twice. The second still has two turns to go.",
    "Look at the second ring. One more turn puts both high choices back in their starting places.",
    "Both lists are back at the start. The first has returned three times and the second just once."
  ];
  let t = 0;
  function show(step) {
    t = step;
    panels.forEach((panel, i) => draw(panel, records[i], t));
    get("step").textContent = "Turn " + t + " of 6";
    get("observation").textContent = messages[t];
    get("prev").disabled = !t;
    get("reset").disabled = !t;
    get("next").disabled = t === 6;
  }
  get("prev").addEventListener("click", () => show(Math.max(0, t - 1)));
  get("next").addEventListener("click", () => show(Math.min(6, t + 1)));
  get("reset").addEventListener("click", () => show(0));
  show(0);
  document.getElementById("partner-still").hidden = true;
  demo.hidden = false;
})();

// Compare both arrangements of 1,301 with the same clock. Compute each
// exchange directly so a shorter period is visible without assuming it.
(() => {
  const demo = document.getElementById("pg-race");
  const slider = document.getElementById("pg-time");
  const lower = [11, 17, 29, 41, 59, 71, 101, 107, 137, 149, 179, 191, 197];
  const starts = ["0100110011010", "0010110011010"];
  const panels = Array.from(demo.querySelectorAll(".pg-path"));

  function walk(start) {
    const bits = Array.from(start, Number);
    const states = [];
    let free = 0;
    for (let t = 0; t <= Number(slider.max); ++t) {
      const terms = bits.map((high, i) => lower[i] + 2 * high).concat(Array(free).fill(2));
      states.push({
        bits: bits.slice(),
        home: bits.join("") === start,
        sum: terms.join(" + ") + " = " + terms.reduce((a, b) => a + b)
      });
      for (let j = 0; j < bits.length; ++j) {
        if (bits[j]) {
          bits[j] = 0;
          ++free;
        } else if (free) {
          bits[j] = 1;
          --free;
        }
      }
    }
    return states;
  }

  const paths = starts.map(walk);
  function display(t) {
    slider.value = t;
    document.getElementById("pg-time-label").textContent = "Turn " + t + " of " + slider.max;
    for (const button of demo.querySelectorAll("[data-turn]")) {
      button.setAttribute("aria-pressed", String(Number(button.dataset.turn) === t));
    }
    const status = [];
    panels.forEach((panel, i) => {
      const state = paths[i][t];
      panel.querySelector(".pg-primes").replaceChildren(...state.bits.map(bit => {
        const place = document.createElement("span");
        place.textContent = bit;
        if (bit) place.className = "high";
        return place;
      }));
      panel.querySelector(".pg-total").textContent = state.sum;
      if (state.home) status.push(i);
    });
    const message = !t ? "Both sums start with six high primes and no free twos."
      : status.length === 2 ? "Both are back. The second walk has now returned twice."
      : status.length ? "Only the sum starting with 17 + 31 is back. The other is halfway round."
      : "Neither walk is at its starting choices.";
    document.getElementById("pg-compare-result").textContent = "Turn " + t + ". " + message;
  }
  for (const button of demo.querySelectorAll("[data-turn]")) {
    button.addEventListener("click", () => display(Number(button.dataset.turn)));
  }
  slider.addEventListener("input", () => display(slider.valueAsNumber));
  display(slider.valueAsNumber);
  demo.hidden = false;
})();

// Exact periods of the two possible winners from ten pairs onwards.
// See GROWTH.md and SixMaximum.lean in the growth release.
(() => {
  const get = id => document.getElementById(id);
  const range = get('pg-width'), plot = get('pg-plot');
  if (!range || !plot) return;
  const format = n => n.toLocaleString('en-GB');
  function gcd(a, b) {
    while (b) [a, b] = [b, a % b];
    return a;
  }
  function periods(n) {
    const align = gcd(n - 5, 4), stride = gcd(n, 72);
    const raw = n * (n - 1) * (n - 9) + 72;
    const cubic = raw / (align * stride);
    const quadratic = ((n + 1) ** 2 - 8) / (gcd(n - 3, 4) * gcd(n, 7));
    return {n, raw, align, stride, cubic, quadratic, longest: Math.max(cubic, quadratic)};
  }
  const points = Array.from({length: 141}, (_, i) => periods(10 + i));
  const buttons = get('pg-growth').querySelectorAll('[data-width]');
  function draw() {
    const w = Math.max(plot.clientWidth, 245), h = w < 460 ? 229 : 287;
    const left = 43, right = w - 17;
    const x = n => left + (n - 10) * (right - left) / 140;
    const y = v => h - 30 - (Math.log10(v) - 1) * (h - 45) / 5.3;
    plot.setAttribute('viewBox', '0 0 ' + w + ' ' + h);
    plot.replaceChildren();
    function mark(tag, attrs, text) {
      const node = document.createElementNS(plot.namespaceURI, tag);
      for (const [k, v] of Object.entries(attrs)) node.setAttribute(k, v);
      if (text) node.textContent = text;
      plot.append(node);
      return node;
    }
    for (const [i, name] of ['10','100','1k','10k','100k','1m'].entries()) {
      const level = y(10 ** (i + 1));
      mark('line', {x1:left, x2:right, y1:level, y2:level, stroke:'var(--line)'});
      mark('text', {x:left-7, y:level+4, 'text-anchor':'end'}, name);
    }
    for (const n of (w < 460 ? [10, 45, 80, 115, 150] : [10, 30, 50, 70, 90, 110, 130, 150])) {
      mark('text', {x:x(n), y:h-8, 'text-anchor':'middle'}, String(n));
    }
    for (const p of points) {
      if (p.cubic > p.quadratic) {
        mark('circle', {cx:x(p.n), cy:y(p.longest), r:w < 460 ? 2 : 2.8, fill:'var(--cell)'});
      } else {
        mark('path', {d:'M' + x(p.n) + ' ' + y(p.longest) + 'm0 -5l5 5-5 5-5 -5Z', fill:'var(--gold)'});
      }
    }
    const rule = mark('line', {y1:7, y2:h-30, stroke:'var(--muted)', 'stroke-dasharray':'3 3'});
    const ring = mark('circle', {r:7, fill:'none', stroke:'var(--ink)', 'stroke-width':1.6});
    function show() {
      const p = points[Number(range.value) - 10];
      for (const key of ['cubic', 'quadratic', 'longest']) get('pg-' + key).textContent = format(p[key]);
      get('pg-winner').textContent = p.cubic > p.quadratic ? '3 + 2 + 1' : '5 + 1';
      get('pg-at').textContent = 'At ' + p.n + ' pairs';
      get('pg-why').textContent = 'For 3 + 2 + 1, alignment divides ' + format(p.raw) +
        ' by ' + p.align + '. Counting whole turns divides the result by ' + p.stride + '.';
      for (const btn of buttons) btn.setAttribute('aria-pressed', btn.dataset.width === range.value);
      rule.setAttribute('x1', x(p.n));
      rule.setAttribute('x2', x(p.n));
      ring.setAttribute('cx', x(p.n));
      ring.setAttribute('cy', y(p.longest));
      range.setAttribute('aria-valuetext', p.n + ' pairs');
    }
    range.oninput = show;
    plot.onclick = event => {
      const px = event.clientX - plot.getBoundingClientRect().left;
      range.value = Math.round(10 + 140 * (px - left) / (right - left));
      show();
    };
    show();
  }
  for (const btn of buttons) btn.addEventListener('click', () => {
    range.value = btn.dataset.width;
    range.dispatchEvent(new Event('input'));
  });
  get('pg-explore').hidden = false;
  draw();
  get('pg-still').hidden = true;
  new ResizeObserver(draw).observe(plot.parentElement);
})();

// Seven twos. Compare the two cubics at three different widths.
// The slider spans one complete period of the winning formulas.
(() => {
  const get = id => document.getElementById(id);
  const range = get('pg-seven-n');
  if (!range) return;
  const rows = get('pg-seven').querySelectorAll('.pg-seven-row');
  const buttons = get('pg-seven').querySelectorAll('[data-seven]');
  const format = n => n.toLocaleString('en-GB');
  function gcd(a, b) {
    while (b) [a, b] = [b, a % b];
    return a;
  }
  function winner(n) {
    const a = gcd(n * gcd(n, 10), 2*n + 80);
    const b = gcd(n + 1, 4) * gcd(n, 110);
    const raw = a < b ? n**3 - 9*n**2 + 2*n + 80 : n**3 - 14*n**2 + 31*n + 110;
    const divisor = Math.min(a, b);
    return {n, name: a < b ? '4 + 2 + 1' : '3 + 2 + 1 + 1', first: a < b, divisor, turns: raw / divisor};
  }
  function render() {
    const n = Number(range.value);
    const results = [n, n+1100, n+2200].map(winner);
    get('pg-seven-label').textContent = format(n);
    range.setAttribute('aria-valuetext', format(n) + ' pairs');
    for (const btn of buttons) btn.setAttribute('aria-pressed', btn.dataset.seven === range.value);
    rows.forEach((row, i) => {
      const w = results[i];
      row.classList.toggle('pg-seven-b', !w.first);
      row.querySelector('.pg-seven-width').textContent = format(w.n);
      row.querySelector('.pg-seven-name').textContent = w.name;
      row.querySelector('.pg-seven-divisor').textContent = format(w.divisor);
      row.querySelector('.pg-seven-turns').textContent = format(w.turns);
    });
    const [a, b] = results;
    const change = a.divisor === b.divisor
      ? 'The divisor stays at ' + a.divisor + ' for all three. Try 44 pairs to see it change.'
      : 'The divisor changes from ' + a.divisor + ' to ' + b.divisor + ' and back to ' + a.divisor + '.';
    get('pg-seven-caption').textContent = a.name + ' wins all three times. ' + change;
  }
  for (const btn of buttons) btn.addEventListener('click', () => {
    range.value = btn.dataset.seven;
    render();
  });
  range.addEventListener('input', render);
  render();
  get('pg-seven-demo').hidden = false;
})();

// The release CSV supplies the exact integers as decimal strings at build time.
(() => {
  const survey = document.getElementById("pg-survey");
  if (!survey) return;
  const rows = JSON.parse(survey.dataset.periods);
  const slider = document.getElementById("pg-budget");
  const grid = document.getElementById("pg-map");
  const examples = survey.querySelectorAll("[data-example]");
  const fmt = s => s.replace(/\B(?=(\d{3})+(?!\d))/g, ",");
  const special = {
    2: "The single part 2 wins ties against 1 + 1. At other pair counts the repeat of 1 wins outright.",
    5: "The partitions 3 + 2 and 2 + 1 + 1 + 1 never win. At 15 pairs the partition 2 + 2 + 1 wins a three-way divisor tie.",
    7: "The partition repeats after 1,100 pairs. Its divisor needs the full 2,200.",
    9: "Two candidates need an extra factor of seven. Both lose at every width where that factor matters.",
    10: "Only 4 + 3 + 2 + 1 reaches degree four. Six differences of squares predict the repeat of 720 pairs.",
    11: "Start with 4 + 3 + 2 + 1. Increase the four to five or add a second one. Each candidate can win where its divisor changes.",
    26: "One candidate needs 243 instead of 81 to track powers of three. A rival always beats it where the extra factor matters.",
    27: "As at 26, one candidate changes on the extra step from 81 to 243. The winner stays the same with the same divisor.",
    43: "An extra factor of five changes one divisor from 25,000 to 125,000. The rival at 55,000 takes over.",
    44: "A divisor of 75,000 becomes 375,000. A rival at 109,760 takes over, so the extra factor of five matters."
  };
  function staircase(n) {
    const k = Math.floor((Math.sqrt(8*n+1)-1)/2);
    const base = k*(k+1)/2, r = n-base;
    return {k, base, r, shared: k-r};
  }
  const buttons = rows.map(([count, , , factor], index) => {
    const button = document.createElement("button");
    const n = index + 1;
    button.type = "button";
    button.textContent = n;
    const {r, shared} = staircase(n);
    button.style.setProperty("--place", r+1);
    const kind = factor !== "1" ? "short" : count === "1" ? "triangle" : shared === 2 ? "extra" : "full";
    button.dataset.kind = kind;
    const description = {short:"shorter repeat", triangle:"triangular", extra:"two shared positions", full:"full period"};
    button.setAttribute("aria-label", n + (n === 1 ? " two, " : " twos, ") + description[kind]);
    button.addEventListener("click", () => show(n));
    button.addEventListener("keydown", event => {
      const step = {ArrowLeft:-1, ArrowUp:-1, ArrowRight:1, ArrowDown:1}[event.key];
      if (!step) return;
      event.preventDefault();
      if (buttons[index+step]) {
        show(n+step);
        buttons[index+step].focus();
      }
    });
    grid.append(button);
    return button;
  });
  function show(n) {
    const [count, joint, winning, factor] = rows[n-1];
    slider.value = n;
    const set = (id, v) => { document.getElementById("pg-" + id).textContent = v; };
    set("budget-label", n);
    set("candidates", n + (n === 1 ? " two" : " twos") + " · " + fmt(count) + (count === "1" ? " candidate" : " candidates"));
    set("outcome", factor === "1" ? "Full period" : "Shorter by a factor of " + factor);
    // ALL-WINNERS.md classifies the six exceptional entries in winning-widths.txt.
    const excluded = n === 5 ? 2 : n === 9 ? 1 : 0;
    set("win-count", fmt(String(Number(count) - excluded)) + " of " + fmt(count) + " can win");
    set("win-detail", [2, 5, 9].includes(n) ?
      "One winner needs a tie on the divisor. The polynomial decides it." :
      count === "1" ? "The only leading partition wins for all sufficiently large pair counts." :
      "Each has infinitely many pair counts where its divisor beats every rival’s.");
    survey.classList.toggle("pg-short", factor !== "1");
    // Avoid printing a long, identical number twice. Keep groups of three digits intact.
    const sameLong = joint === winning && joint.length > 30;
    document.getElementById("pg-combined").hidden = sameLong;
    set("period-caption", sameLong ? "Both periods · " + winning.length + " digits" : "Winning formula");
    function setPeriod(id, value) {
      const parts = fmt(value).split(",");
      const el = document.getElementById("pg-" + id);
      el.replaceChildren(parts[0]);
      for (const part of parts.slice(1)) el.append(",", document.createElement("wbr"), part);
    }
    setPeriod("joint", joint);
    setPeriod("winning", winning);
    const {k, base, r, shared} = staircase(n);
    set("geometry", r === 0 ? "Staircase height " + k + ". One centre." :
      "Height " + k + " · " + base + " + " + r + " = " + n + ". Neighbouring centres share " +
      shared + (shared === 1 ? " position." : " positions."));
    set("reason", special[n] || (count === "1" ? "Triangular budget. Only one partition reaches the highest degree, so its divisor sets the repeat." :
      count === "2" ? "One more than a triangular number. Both leading partitions can win where their divisors change." :
      "Every prime power needed by the candidates together still matters to the winning formula at some width."));
    buttons.forEach((button, i) => {
      button.tabIndex = i === n-1 ? 0 : -1;
      button.setAttribute("aria-pressed", String(i === n-1));
    });
    examples.forEach(button => button.setAttribute("aria-pressed", String(Number(button.dataset.example) === n)));
  }
  examples.forEach(button => button.addEventListener("click", () => show(Number(button.dataset.example))));
  slider.addEventListener("input", () => show(Number(slider.value)));
  show(Number(slider.value));
  survey.hidden = false;
})();

// The half-length check concerns the joint period, independently of who wins.
(() => {
  const area = document.getElementById("pg-half-data");
  if (!area) return;
  const rows = JSON.parse(area.dataset.half);
  const buttons = area.querySelectorAll("[data-half-budget]");
  const get = id => document.getElementById("pg-half-" + id);
  const slider = get("budget");
  const count = n => n.toLocaleString("en-GB");

  function show() {
    const n = Number(slider.value);
    const [k, required, total, removed] = rows[n-1];
    get("label").textContent = n;
    get("run").textContent = required + " of " + (k+1) + " positions";
    get("track").replaceChildren(...Array.from({length:k+1}, (_, i) => {
      const cell = document.createElement("span");
      if (i < required) cell.className = "pg-needed";
      return cell;
    }));
    get("kept").textContent = count(total-removed) + " of " + count(total);
    get("fill").style.width = (100*(total-removed)/total) + "%";
    get("summary").textContent = (removed ? count(removed) + " set aside." : "All qualify.") +
      " Combined period unchanged.";
    buttons.forEach(b => b.setAttribute("aria-pressed", Number(b.dataset.halfBudget) === n));
  }
  buttons.forEach(button => button.addEventListener("click", () => {
    slider.value = button.dataset.halfBudget;
    show();
  }));
  slider.addEventListener("input", show);
  show();
  area.hidden = false;
})();

// MIXED.md, budget 189. The two centre rules supply the offsets.
// Use integer products throughout, since even the pair count has 54 digits.
(() => {
  const get = id => document.getElementById('pg-' + id);
  const area = get('split-demo');
  if (!area) return;
  const n = BigInt(get('split-width').textContent);
  const slider = get('split');
  const buttons = area.querySelectorAll('[data-split]');
  function gcd(a, b) {
    while (b) [a, b] = [b, a % b];
    return a;
  }
  function show() {
    const a = Number(slider.value);
    const xs = Array.from({length:19}, (_, i) => i < a ? 359-i*i : 361-(i+1)**2);
    const terms = xs.map(x => n - BigInt(x));
    // Each product omits the first term or a neighbouring pair.
    // At the change in rule the gap in part sizes is two.
    let divisor = terms.slice(1).reduce((x, y) => x*y, 1n);
    for (let i = 0; i < 18; ++i) {
      let product = (i+1 === a) ? 2n : 1n;
      terms.forEach((term, j) => { if (j !== i && j !== i+1) product *= term; });
      divisor = gcd(divisor, product);
    }
    get('raise').textContent = a;
    get('repeat').textContent = 18-a;
    get('split-divisor').textContent = divisor.toLocaleString('en-GB');
    const hits = {11:[], 23:[]};
    get('split-track').replaceChildren(...xs.map((x, i) => {
      const cell = document.createElement('span');
      cell.title = 'Offset ' + x + ' at position ' + i;
      if (i === a) cell.classList.add('pg-boundary');
      for (const q of [11,23]) {
        if (terms[i] % BigInt(q) !== 0n) continue;
        hits[q].push(x);
        cell.classList.add('pg-mark-' + q);
        cell.textContent = q === 11 ? '●' : '◆';
      }
      return cell;
    }));
    for (const q of [11,23]) get('hit-' + q).textContent = hits[q].length;
    const describe = q => hits[q].join(' and ') || 'none';
    get('split-offsets').textContent = 'Offsets leaving remainder 3 modulo 11 — ' +
      describe(11) + '. Offsets leaving remainder 4 modulo 23 — ' + describe(23) + '.';
    get('split-reason').textContent = a === 9 ?
      'One hit at each prime. Neither factor survives. This is the winning split.' :
      'The hits at ' + describe(a < 9 ? 23 : 11) + ' are separated. A factor of ' +
      (a < 9 ? '23' : '11') + ' stays in the divisor.';
    slider.setAttribute('aria-valuetext', 'Raise ' + a + ', repeat ' + (18-a));
    buttons.forEach(b => b.setAttribute('aria-pressed', Number(b.dataset.split) === a));
  }
  buttons.forEach(b => b.addEventListener('click', () => {
    slider.value = b.dataset.split;
    show();
  }));
  slider.addEventListener('input', show);
  show();
  area.hidden = false;
})();

// DOUBLE.md. Evaluate all 100 full divisors at one certified pair count.
(() => {
  const get = id => document.getElementById('pg-double-' + id);
  const demo = get('demo');
  if (!demo) return;
  const n = BigInt(get('width').textContent);
  const grid = get('grid');
  const filters = demo.querySelectorAll('[data-avoid]');
  const marks = {1:'★', 5:'●', 7:'◆', 35:'■'};
  const description = {
    1:'Neither 5 nor 7 divides this number.',
    5:'5 divides this number, but 7 does not.',
    7:'7 divides this number, but 5 does not.',
    35:'Both 5 and 7 divide this number.'
  };

  function gcd(a, b) {
    while (b) [a, b] = [b, a % b];
    return a;
  }

  function divisor(a, b, d) {
    // At position i each active raise contributes twice its size minus one.
    const terms = Array.from({length:22}, (_, i) => {
      const offset = 441 - i*i + (i < a ? 2*a-1 : 0) + (i < b ? 2*b-1 : 0) + 2*Math.min(d, 21-i);
      return n - BigInt(offset);
    });
    // Start by omitting the first term. Each extension either keeps the
    // new term or omits the last pair, weighted by the gap in part sizes.
    let value = 1n, product = 1n;
    for (let i = 1; i <= 21; ++i) {
      const gap = 1 + Number(i === a) + Number(i === b);
      value = gcd(value * terms[i], BigInt(gap) * product);
      product *= terms[i-1];
    }
    return value;
  }

  const splits = [];
  for (let a = 1; a <= 10; ++a) {
    for (let b = a; a+b < 21; ++b) {
      const d = 21-a-b;
      const value = divisor(a, b, d);
      splits.push({a, b, d, value, factor:Number(gcd(value, 35n))});
    }
  }
  splits.sort((x, y) => x.value < y.value ? -1 : x.value > y.value ? 1 : 0);

  let selected = 0, avoid = 1;
  function inspect(index) {
    buttons[selected].setAttribute('aria-pressed', 'false');
    buttons[selected].tabIndex = -1;
    selected = index;
    const button = buttons[index];
    button.setAttribute('aria-pressed', 'true');
    button.tabIndex = 0;
    const {a, b, d, value, factor} = splits[index];
    get('a').textContent = a;
    get('b').textContent = b;
    get('d').textContent = d;
    get('value').textContent = value.toLocaleString('en-GB');
    const result = avoid === 1 ? '' : button.hasAttribute('data-rejected') ? 'Excluded. ' : 'Kept. ';
    get('reason').textContent = result + description[factor];
  }

  const buttons = splits.map(({a, b, d, factor}, i) => {
    const button = document.createElement('button');
    button.type = 'button';
    button.dataset.factor = factor;
    button.title = 'Raises ' + a + ' and ' + b + ', repeat ' + d;
    button.tabIndex = -1;
    button.setAttribute('aria-pressed', 'false');
    button.addEventListener('click', () => inspect(i));
    button.addEventListener('keydown', event => {
      const next = {ArrowLeft:i-1, ArrowRight:i+1, ArrowUp:i-10, ArrowDown:i+10,
        Home:0, End:buttons.length-1}[event.key];
      if (next === undefined) return;
      event.preventDefault();
      if (buttons[next]) {
        inspect(next);
        buttons[next].focus();
      }
    });
    grid.append(button);
    return button;
  });

  function filter(test) {
    avoid = test;
    let kept = 0;
    buttons.forEach((button, i) => {
      const {value, factor} = splits[i];
      const rejected = gcd(value, BigInt(test)) !== 1n;
      if (!rejected) ++kept;
      button.toggleAttribute('data-rejected', rejected);
      button.textContent = rejected ? '×' : marks[factor];
      button.setAttribute('aria-label', button.title + (rejected ? '. Excluded.' : '. Kept.'));
    });
    filters.forEach(btn => btn.setAttribute('aria-pressed', Number(btn.dataset.avoid) === test));
    get('count').textContent = kept + ' of 100 kept';
    inspect(buttons[selected].hasAttribute('data-rejected') ?
      buttons.findIndex(btn => !btn.hasAttribute('data-rejected')) : selected);
  }
  filters.forEach(btn => btn.addEventListener('click', () => filter(Number(btn.dataset.avoid))));
  filter(1);
  demo.hidden = false;
})();

// PAIRED.md. Each bit marks a position where a rival differs from the target.
(() => {
  const get = id => document.getElementById('pg-paired-' + id);
  const demo = get('demo');
  if (!demo) return;
  const k = 20;
  const positions = Array.from({length:k}, (_, i) => i);
  // On top of k² − i² each active raise adds twice its cost minus one,
  // and each repeat adds twice its size capped at the remaining height.
  const raises = list => positions.map(i => list.reduce((sum, a) => sum + (i < a ? 2*a-1 : 0), 0));
  const repeats = list => positions.map(i => list.reduce((sum, d) => sum + 2*Math.min(k-i, d), 0));
  const upper = raises([4,6]), lower = repeats([6,4]);
  const target = positions.map(i => upper[i] + lower[i]);
  function difference(h, v) {
    let mask = 0;
    for (let i = 0; i < k; ++i) {
      if (h[i] + v[i] !== target[i]) mask |= 1 << i;
    }
    return mask;
  }

  // Partition each possible cost total once. Combine complementary totals
  // to include every leading partition, even those with extra raises or repeats.
  const lists = [[[]]];
  for (let total = 1; total <= k; ++total) {
    const row = [];
    for (let a = 1; a <= total; ++a) {
      for (const rest of lists[total-a]) {
        if (!rest.length || rest[0] <= a) row.push([a, ...rest]);
      }
    }
    lists.push(row);
  }
  const rivals = [];
  for (let total = 0; total <= k; ++total) {
    const lows = lists[k-total].map(repeats);
    for (const h of lists[total].map(raises)) {
      for (const v of lows) rivals.push(difference(h,v));
    }
  }
  const shown = [
    [[1,3,6],[6,4]], [[5,5],[6,4]], [[4,7],[5,4]], [[4,6],[5,5]], [[4,6],[6,3,1]]
  ].map(([h,v], j) => ({row:j+1, mask:difference(raises(h), repeats(v))}));

  const grid = get('grid');
  const buttons = positions.map(i => {
    const b = document.createElement('button');
    b.type = 'button';
    const label = document.createElement('span');
    label.textContent = i;
    const value = document.createElement('strong');
    value.textContent = k*k - i*i + target[i];
    b.setAttribute('aria-label', 'Position ' + i + ', offset ' + value.textContent);
    b.append(label, value);
    b.addEventListener('click', () => select(selected ^ (1 << i)));
    b.addEventListener('keydown', event => {
      const columns = getComputedStyle(grid).gridTemplateColumns.split(' ').length;
      const next = {ArrowLeft:i-1, ArrowRight:i+1, ArrowUp:i-columns, ArrowDown:i+columns,
        Home:0, End:k-1}[event.key];
      if (next === undefined) return;
      event.preventDefault();
      if (buttons[next]) buttons[next].focus();
    });
    b.addEventListener('focus', () => buttons.forEach(btn => { btn.tabIndex = btn === b ? 0 : -1; }));
    b.tabIndex = i === 0 ? 0 : -1;
    grid.append(b);
    return b;
  });

  let selected = 0;
  function select(mask) {
    selected = mask;
    let count = 0;
    buttons.forEach((b, i) => {
      const read = Boolean(mask & (1 << i));
      if (read) ++count;
      b.setAttribute('aria-pressed', read);
    });
    // The target itself is always present.
    const left = rivals.reduce((n, diff) => n + Number(!(diff & mask)), -1);
    const rows = shown.filter(r => !(r.mask & mask)).map(r => r.row);
    get('count').textContent = count;
    get('left').textContent = left.toLocaleString('en-GB');
    let hint;
    if (!count) hint = 'All five rows in the diagram below still match. Choose any position to start.';
    else if (!left) hint = count === 5 ? 'Only the target remains. Five is the minimum here.' :
      'Only the target remains. Can you do it with five readings?';
    else if (!rows.length) hint = 'You ruled out all five rows below. Other rivals still match.';
    else if (rows.length === 1) hint = 'Row ' + rows[0] + ' in the diagram below still matches. Where does it change?';
    else hint = 'Rows ' + rows.join(', ') + ' in the diagram below still match.';
    get('hint').textContent = hint;
    get('left').toggleAttribute('data-solved', left === 0);
  }
  const four = (1 << 3) | (1 << 4) | (1 << 6) | (1 << 15);
  get('clear').addEventListener('click', () => select(0));
  get('four').addEventListener('click', () => select(four));
  get('five').addEventListener('click', () => select(four | (1 << 19)));
  select(four);
  demo.hidden = false;
})();

// Prime logs in adjacent intervals. Use the unrounded lengths for the main term.
(() => {
  const el = id => document.getElementById(id);
  const demo = el('pg-first-demo');
  const slider = el('pg-first-m');
  const primes = [];
  for (let p = 2; p <= Number(slider.max) ** 2 / 3; ++p) {
    if (!primes.some(q => q * q <= p && p % q === 0)) primes.push(p);
  }
  const format = x => (x < 0 ? '−' : '') + Math.abs(x).toFixed(3);
  const presets = demo.querySelectorAll('[data-root]');
  let weight = 2;
  function show() {
    const m = Number(slider.value);
    const n = m * m;
    const a = Math.floor(n / 5), b = Math.floor(n / 4), c = Math.floor(n / 3);
    function band(id, label, lo, hi) {
      const list = primes.filter(p => lo < p && p <= hi);
      el('pg-first-' + id).textContent = label + ' · (' + lo + ', ' + hi + ']';
      el('pg-' + id + '-list').textContent = list.length ? list.join('  ') : 'No primes';
      return list.reduce((sum, p) => sum + Math.log(p), 0);
    }
    const left = band('left', 'Add × ' + weight, a, b);
    const right = band('right', 'Subtract × 1', b, c);
    const total = weight * left - right;
    const main = weight === 2 ? n / 60 : -n / 30;
    el('pg-first-label').textContent = m;
    el('pg-first-height').textContent = m + '² = ' + n;
    el('pg-first-base').textContent = weight === 2 ? 'N / 60' : '−N / 30';
    el('pg-first-sum').textContent = format(total);
    el('pg-first-main').textContent = format(main);
    el('pg-first-error').textContent = format(total - main);
    el('pg-first-rule').textContent = weight === 2
      ? 'This is the comparison in the Lean criterion. The boxes show the integer endpoints.'
      : 'With equal weights the left length minus the right is −N/30. Switch back to Double left for the RH criterion.';
    el('pg-twice').setAttribute('aria-pressed', weight === 2);
    el('pg-equal').setAttribute('aria-pressed', weight === 1);
    for (const button of presets) button.setAttribute('aria-pressed', Number(button.dataset.root) === m);
  }
  for (const button of presets) button.addEventListener('click', () => {
    slider.value = button.dataset.root;
    show();
  });
  el('pg-twice').addEventListener('click', () => { weight = 2; show(); });
  el('pg-equal').addEventListener('click', () => { weight = 1; show(); });
  slider.addEventListener('input', show);
  show();
  el('pg-first-picture').hidden = true;
  demo.hidden = false;
})();

// Each group has integer lengths, so use an integer multiple of each centred
// prefix to decide where the sign changes. Only the log sums need floating point.
{
function primeDensityGroup(m, start) {
  const n = m*m, end = 2*start;
  const floor = Math.floor;
  const k = 5*(floor(Math.log(m))+1)-1;
  const coefficients = Array(end).fill(0);
  for (let r = 1; r <= k; ++r) {
    const correction = r === 1 ? 1 : -coefficients[r];
    for (let d = r; d < end; d += r)
      coefficients[d] += d/r % 2 ? correction : -correction;
  }
  const isPrime = p => {
    for (let i = 2; i*i <= p; ++i) if (p % i === 0) return false;
    return p > 1;
  };
  const bands = [];
  let drift = 0, length = 0;
  for (let q = start; q < end; ++q) {
    let weight = 0, sum = 0;
    for (let d = floor(q/5)+1; 3*d <= q; ++d)
      weight += coefficients[d] * (4*d <= q ? 2 : -1);
    const bottom = floor(n/(q+1)), top = floor(n/q), size = top-bottom;
    for (let p = bottom+1; p <= top; ++p) if (isPrime(p)) sum += Math.log(p);
    bands.push({weight, size, density:sum/size});
    length += size;
    drift += weight*size;
  }
  return {bands, length, drift};
}

// The largest normalised local reading in the tagged scan. Compute the 210
// bands directly so the slider can stop after any of the 209 differences.
(() => {
  const el = id => document.getElementById(id);
  const demo = el('pg-neighbour-demo');
  if (!demo) return;
  const start = 210;
  const {bands, length, drift} = primeDensityGroup(602, start);
  const svg = el('pg-neighbour-bars');
  function line(x1, y1, x2, y2, kind) {
    const mark = document.createElementNS('http://www.w3.org/2000/svg','line');
    for (const [key, value] of Object.entries({x1, y1, x2, y2, class:kind}))
      mark.setAttribute(key, value);
    svg.appendChild(mark);
    return mark;
  }
  line(0, 96, 836, 96, 'pg-nb-zero');
  line(396, 0, 396, 192, 'pg-nb-split');
  let prefix = 0, gross = 0, signed = 0;
  const changes = bands.slice(0,-1).map(({weight, size, density}, i) => {
    prefix += (weight*length-drift)*size;
    const delta = prefix*(density-bands[i+1].density)/length;
    gross += Math.abs(delta);
    signed += delta;
    const x = 4*i+2;
    const mark = line(x, 96, x, 96-delta/355, delta < 0 ? 'pg-nb-minus' : 'pg-nb-plus');
    return {mark, gross, signed, delta};
  });
  const slider = el('pg-neighbour-count');
  const presets = demo.querySelectorAll('[data-terms]');
  const format = x => x.toLocaleString('en-GB', {maximumFractionDigits:1}).replace('-', '−');
  function update() {
    const count = Number(slider.value), q = start+count-1;
    const {gross, signed, delta} = changes[count-1];
    el('pg-neighbour-label').textContent = count;
    el('pg-nb-gross').textContent = format(gross);
    el('pg-nb-signed').textContent = format(signed);
    el('pg-nb-last').textContent = format(delta);
    el('pg-nb-note').textContent = 'Last comparison • bands ' + q + ' and ' + (q+1) +
      '. Blue rises above zero. Orange falls below it. Faded lines are excluded.';
    for (const button of presets) button.setAttribute('aria-pressed', Number(button.dataset.terms) === count);
    changes.forEach(({mark}, i) => mark.setAttribute('opacity', i < count ? '1' : '0.14'));
  }
  for (const button of presets) button.addEventListener('click', () => {
    slider.value = button.dataset.terms;
    update();
  });
  slider.addEventListener('input', update);
  update();
  el('pg-nb-picture').hidden = true;
  demo.hidden = false;
})();

// In this window L = 7, so 105 is early and 210 and (from m = 840)
// 420 are late. A zero prefix ends a stretch without taking a pairing slot.
(() => {
  const el = id => document.getElementById('pg-stretch-' + id);
  const demo = el('demo');
  if (!demo) return;
  function stretches(m, start) {
    const {bands, drift, length} = primeDensityGroup(m, start);
    const runs = [];
    let prefix = 0, sign = 0;
    for (let i = 0; i < bands.length-1; ++i) {
      const {weight, size, density} = bands[i];
      prefix += (weight*length-drift)*size;
      const next = Math.sign(prefix);
      if (next && sign !== next) runs.push({q:start+i, value:0});
      sign = next;
      if (sign) runs[runs.length-1].value += prefix*(density-bands[i+1].density)/length;
    }
    return runs;
  }
  const slider = el('m');
  const presets = demo.querySelectorAll('[data-stretch-m]');
  const modes = demo.querySelectorAll('[data-stretch-mode]');
  const format = x => x.toLocaleString('en-GB', {maximumFractionDigits:1}).replace('-', '−');
  let paired = false;
  function cost(runs) {
    let sum = 0;
    for (let i = 0; i < runs.length; i += paired ? 2 : 1)
      sum += Math.abs(runs[i].value + (paired && i+1 < runs.length ? runs[i+1].value : 0));
    return sum;
  }
  function ratio(id, value) {
    const label = el(id);
    label.textContent = value.toFixed(6);
    label.parentElement.classList.toggle('pg-st-over', value > 1);
    label.parentElement.querySelector('.pg-st-track div').style.width = (100*value/1.5) + '%';
  }
  function update() {
    const m = Number(slider.value);
    const early = Math.abs(primeDensityGroup(m, 105).bands.reduce(
      (sum, b) => sum + b.weight*b.size*(b.density-1), 0));
    const runs = stretches(m, 210);
    const local = cost(runs);
    const costs = [early, local];
    if (m >= 840) costs.push(cost(stretches(m, 420)));
    const total = costs.reduce((x, y) => x+y, 0);
    el('root').textContent = m;
    el('end').textContent = runs[1].q-1;
    el('split').textContent = runs[1].q;
    for (const [i, name] of ['first', 'second'].entries())
      el(name).textContent = (runs[i].value > 0 ? '+' : '') + format(runs[i].value);
    ratio('local', local/(m*Math.log(m)));
    ratio('total', total/(m*Math.log(m)**2));
    el('note').textContent = 'At ' + m + '² the ' + costs.length + ' complete groups cost ' +
      costs.map(format).join(' + ') + ', about ' + format(total) + ' in total.';
    for (const button of presets) button.setAttribute('aria-pressed', Number(button.dataset.stretchM) === m);
    for (const button of modes) button.setAttribute('aria-pressed', (button.dataset.stretchMode === 'paired') === paired);
  }
  for (const button of presets) button.addEventListener('click', () => {
    slider.value = button.dataset.stretchM;
    update();
  });
  for (const button of modes) button.addEventListener('click', () => {
    paired = button.dataset.stretchMode === 'paired';
    update();
  });
  slider.addEventListener('input', update);
  update();
  demo.hidden = false;
})();
}

// The first shifted band has quotient 360 and a combined weight of +4.
(() => {
  const el = name => document.getElementById('pg-shift-' + name);
  const slider = el('count'), bars = el('bars');
  const presets = el('demo').querySelectorAll('[data-shift-count]');
  const first = Math.floor(2766 ** 2 / 361) + 1;
  const format = x => x.toFixed(2).replace('-', '−');
  const rows = Array.from({length: Number(slider.max)}, (_, i) => {
    const j = first + i;
    let prime = true;
    for (let p = 2; p*p <= j; ++p) {
      if (j % p === 0) { prime = false; break; }
    }
    const value = 4 * ((prime ? Math.log(j) : 0) - 1);
    const bar = document.createElementNS(bars.namespaceURI, 'rect');
    bar.setAttribute('x', i * 10 + 1.5);
    bar.setAttribute('width', 7);
    bar.setAttribute('height', Math.abs(value) * 3);
    bar.setAttribute('y', 110 - Math.max(value, 0) * 3);
    bar.setAttribute('class', prime ? 'pg-shift-prime' : 'pg-shift-other');
    bars.appendChild(bar);
    return {j, prime, value, bar};
  });
  function draw() {
    const n = Number(slider.value);
    let signed = 0, absolute = 0;
    rows.forEach(({value, bar}, i) => {
      bar.setAttribute('opacity', i < n ? '1' : '0.18');
      if (i < n) { signed += value; absolute += Math.abs(value); }
    });
    const row = rows[n - 1];
    const info = row.j.toLocaleString('en-GB') + (row.prime ? ' is prime. Add ' : ' is composite. Subtract ') +
      format(Math.abs(row.value)) + '.';
    el('current').textContent = info;
    el('label').textContent = n;
    slider.setAttribute('aria-valuetext', n + ' rows. ' + info);
    el('signed').textContent = format(signed);
    el('absolute').textContent = format(absolute);
    for (const button of presets) button.setAttribute('aria-pressed', Number(button.dataset.shiftCount) === n);
  }
  for (const button of presets) button.addEventListener('click', () => {
    slider.value = button.dataset.shiftCount;
    draw();
  });
  slider.addEventListener('input', draw);
  draw();
  el('picture').hidden = true;
  el('demo').hidden = false;
})();

// The static comparison remains visible when offline or reading a downloaded page.
(async () => {
  const el = id => document.getElementById('pg-rev-' + id);
  if (!el('demo') || location.protocol === 'file:') return;
  const examples = [...el('demo').querySelectorAll('[data-rev-m]')];
  const scans = new Map(examples.map(button => [button.dataset.revM, []]));
  const slider = el('shift');
  const last = Number(slider.max);
  try {
    const response = await fetch(el('data').href);
    if (!response.ok) return;
    const lines = (await response.text()).trim().split(/\r?\n/);
    for (const line of lines.slice(1)) {
      const [m, x, lower, upper] = line.split(',');
      const scan = scans.get(m);
      const lo = Number(lower), hi = Number(upper);
      if (!scan || scan.length !== Number(x) || !(lo <= hi && lo * hi > 0)) return;
      // Both endpoints certify the sign. Plot their midpoint in millions,
      // converting from the billionths recorded in the downloadable trace.
      scan.push((lo + hi) / 2e15);
    }
    for (const scan of scans.values()) {
      if (scan.length !== last + 1 || !scan.some(v => v * scan[0] < 0)) return;
    }
  } catch {
    return;
  }

  const format = v => (v < 0 ? '−' : v > 0 ? '+' : '') + Math.abs(v).toFixed(2) + ' M';
  let values, first;
  const bars = Array.from({ length: 7 }, () => {
    const button = document.createElement('button');
    button.type = 'button';
    button.append(document.createElement('span'), document.createTextNode(''));
    button.addEventListener('click', () => show(Number(button.value)));
    el('bars').append(button);
    return button;
  });

  function show(x) {
    const value = values[x];
    slider.value = x;
    slider.setAttribute('aria-valuetext', 'Shift ' + x + ', sum ' + format(value));
    el('label').textContent = x.toLocaleString('en-GB');
    el('start').disabled = el('prev').disabled = x === 0;
    el('next').disabled = x === last;
    el('total').textContent = format(value);
    el('change').textContent = format(value - values[0]);
    const sign = value > 0 ? 'positive' : 'negative';
    el('note').textContent = x === first
      ? 'Shift ' + first + ' is the first reversal. The sum is now ' + sign + '.'
      : 'The sum at shift ' + x + ' is ' + sign + '. ' +
        (x < first ? 'Move forward to find the first reversal.' : 'The first reversal was at shift ' + first + '.');

    const cursor = Math.max(2, Math.min(998, 1000 * x / last));
    el('cursor').setAttribute('x1', cursor);
    el('cursor').setAttribute('x2', cursor);
    const start = Math.min(last + 1 - bars.length, Math.floor(x / bars.length) * bars.length);
    const peak = Math.max(...values.slice(start, start + bars.length).map(Math.abs));
    const scale = Math.ceil(peak / 10) * 10;
    el('scale').textContent = '±' + scale.toLocaleString('en-GB') + ' M';
    bars.forEach((button, i) => {
      const n = start + i, v = values[n];
      button.value = n;
      button.lastChild.textContent = n;
      button.setAttribute('aria-pressed', n === x);
      button.title = 'Shift ' + n + ', sum ' + format(v);
      button.setAttribute('aria-label', button.title);
      button.style.setProperty('--height', Math.abs(v) / scale * 50 + '%');
      button.style.setProperty('--top', 50 - Math.max(0, v) / scale * 50 + '%');
    });
  }

  function select(example) {
    for (const button of examples) button.setAttribute('aria-pressed', button === example);
    values = scans.get(example.dataset.revM);
    first = values.findIndex(v => v * values[0] < 0);
    const changes = values.filter((v, i) => i && v * values[i - 1] < 0).length;
    el('count').textContent = changes + ' sign changes in 4,096 shifts';
    el('initial').textContent = format(values[0]);
    el('curve').setAttribute('points', values.map((v, i) =>
      (1000 * i / last).toFixed(2) + ',' + (100 - 100 * v / 7000).toFixed(2)).join(' '));
    show(0);
  }

  for (const button of examples) button.addEventListener('click', () => select(button));
  slider.addEventListener('input', () => show(Number(slider.value)));
  el('start').addEventListener('click', () => show(0));
  el('prev').addEventListener('click', () => show(Number(slider.value) - 1));
  el('next').addEventListener('click', () => show(Number(slider.value) + 1));
  el('flip').addEventListener('click', () => show(first));
  select(examples[0]);
  el('picture').hidden = true;
  el('demo').hidden = false;
})();

// Keep both static plots available. The small table drives the starting-point explorer.
(async () => {
  const el = id => document.getElementById('pg-common-' + id);
  if (!el('demo') || location.protocol === 'file:') return;
  const examples = [...el('demo').querySelectorAll('[data-common-m]')];
  const heights = new Map(examples.map(button => [button.dataset.commonM, []]));
  const slider = el('count'), last = Number(slider.max);
  try {
    const response = await fetch(el('data').href);
    if (!response.ok) return;
    const lines = (await response.text()).trim().split(/\r?\n/);
    if (lines[0] !== 'm,k,large_lo,large_hi,small_lo,small_hi') return;
    for (const line of lines.slice(1)) {
      const [m, k, ...bounds] = line.split(',');
      const values = heights.get(m);
      if (!values || values.length !== Number(k) || bounds.length !== 4) return;
      const [a, b, c, d] = bounds.map(Number);
      if (!(a <= b && c <= d)) return;
      // The raw endpoints are billionths. Take both row sets' signed midpoint,
      // then multiply by −½ to recover this class's share of the original sum.
      const target = Number(m) * Math.log(Number(m)) ** 2;
      const percent = -(a + b + c + d) / 4e9 / target * 100;
      if (!(Math.abs(percent) <= 7)) return;
      values.push(percent);
    }
    for (const values of heights.values()) if (values.length !== last) return;
  } catch {
    return;
  }

  const signed = value => (value < 0 ? '−' : value > 0 ? '+' : '') + Math.abs(value).toFixed(4) + '%';
  let values;
  const bars = Array.from({length: last}, () => el('bars').appendChild(document.createElement('span')));
  function show(count) {
    slider.value = count;
    el('label').textContent = count;
    el('first').disabled = el('prev').disabled = count === 1;
    el('all').disabled = el('next').disabled = count === last;
    el('class').textContent = 'Class ' + (count - 1);
    el('value').textContent = signed(values[count - 1]);
    const active = values.slice(0, count);
    const total = signed(active.reduce((s, v) => s + v, 0));
    el('total').textContent = total;
    el('cost').textContent = active.reduce((s, v) => s + Math.abs(v), 0).toFixed(3) + '%';
    slider.setAttribute('aria-valuetext', count + ' of ' + last + ' classes, signed sum ' + total);
    bars.forEach((bar, k) => {
      bar.classList.toggle('current', k === count - 1);
      bar.classList.toggle('excluded', k >= count);
    });
  }

  function select(example) {
    for (const button of examples) button.setAttribute('aria-pressed', button === example);
    values = heights.get(example.dataset.commonM);
    bars.forEach((bar, k) => {
      const v = values[k];
      bar.title = 'Class ' + k + ', ' + signed(v);
      bar.classList.toggle('negative', v < 0);
      bar.style.setProperty('--top', 50 - Math.max(0, v) / 7 * 50 + '%');
      bar.style.setProperty('--height', Math.abs(v) / 7 * 50 + '%');
    });
    show(Number(slider.value));
  }

  for (const button of examples) button.addEventListener('click', () => select(button));
  slider.addEventListener('input', () => show(Number(slider.value)));
  el('first').addEventListener('click', () => show(1));
  el('prev').addEventListener('click', () => show(Number(slider.value) - 1));
  el('next').addEventListener('click', () => show(Number(slider.value) + 1));
  el('all').addEventListener('click', () => show(last));
  select(examples[0]);
  el('demo').hidden = false;
})();

// Scan the nonzero widths above the cut. Keep the saved figure if the scan is unavailable.
(async () => {
  const el = id => document.getElementById('pg-endpoint-' + id);
  const demo = el('demo');
  if (!demo || location.protocol === 'file:') return;
  const examples = [...demo.querySelectorAll('[data-endpoint-m]')];
  const scans = new Map(examples.map(button => [button.dataset.endpointM, []]));
  const slider = el('index');
  const singleton = 2 ** 17;
  try {
    const response = await fetch(el('data').href);
    if (!response.ok) return;
    const lines = (await response.text()).trim().split(/\r?\n/);
    if (lines[0] !== 'm,u,coeff,V,theta_lo,theta_hi,alt_lo,alt_hi,half_lo,half_hi') return;
    for (const line of lines.slice(1)) {
      const [m, u, weight, , ...bounds] = line.split(',');
      const rows = scans.get(m);
      const width = Number(u), c = Number(weight);
      if (!rows || bounds.length !== 6 || !Number.isInteger(width) || width <= 0 ||
          (rows.length && width <= rows[rows.length-1].width) || !Number.isInteger(c) || !c) return;
      const [a, b, d, e, f, g] = bounds.map(Number);
      if (!(a <= b && d <= e && f <= g)) return;
      // Midpoints in billionths. Apply −½ to the signed half-period.
      const scale = 100 / (2e9 * Number(m) * Math.log(Number(m)) ** 2);
      const terms = [-c * (a+b) / 2 * scale, c * (d+e) * scale, -(f+g) / 2 * scale];
      if (!terms.every(v => Math.abs(v) <= 13) || Math.abs(terms[0] + terms[1] - terms[2]) > 1e-6) return;
      rows.push({width, terms});
    }
    if (scans.get('69694507').length !== 6411 || scans.get('87931248').length !== 7381) return;
    for (const rows of scans.values()) if (!rows.some(row => row.width === singleton)) return;
  } catch {
    return;
  }

  const format = new Intl.NumberFormat('en-US');
  const signed = v => (v < 0 ? '−' : v > 0 ? '+' : '') + Math.abs(v).toFixed(4) + '%';
  let rows, single, largest;
  function show(index) {
    slider.value = index + 1;
    const {width, terms} = rows[index];
    const label = 'Class ' + Math.log2(width & -width);
    el('width').textContent = format.format(width);
    el('class').textContent = label;
    el('position').textContent = format.format(index + 1) + ' of ' + format.format(rows.length) + ' widths';
    slider.setAttribute('aria-valuetext', 'Width ' + format.format(width) + ', ' + label);
    ['end', 'alt', 'total'].forEach((key, i) => {
      const value = terms[i], output = el(key);
      output.textContent = signed(value);
      const bar = output.previousElementSibling;
      bar.style.setProperty('--from', (50 + Math.min(0, value) * 50 / 13) + '%');
      bar.style.setProperty('--size', Math.abs(value) * 50 / 13 + '%');
    });
  }

  function select(example) {
    for (const button of examples) button.setAttribute('aria-pressed', button === example);
    rows = scans.get(example.dataset.endpointM);
    slider.max = rows.length;
    single = rows.findIndex(row => row.width === singleton);
    largest = rows.reduce((best, row, i) =>
      Math.abs(row.terms[2]) > Math.abs(rows[best].terms[2]) ? i : best, 0);
    show(single);
  }
  for (const button of examples) button.addEventListener('click', () => select(button));
  slider.addEventListener('input', () => show(Number(slider.value) - 1));
  el('single').addEventListener('click', () => show(single));
  el('largest').addEventListener('click', () => show(largest));
  select(examples[0]);
  demo.hidden = false;
})();

// Each row retains the common term and the shells at or beyond the selected cut.
(async () => {
  const demo = document.getElementById('pg-nest-demo');
  if (!demo || location.protocol === 'file:') return;
  const bars = [...demo.querySelectorAll('.pg-nest-plot div')];
  const fields = ['separate', 'grouped', 'depth', 'terminal'];
  const data = new Map();
  try {
    const response = await fetch(document.getElementById('pg-nest-data').href);
    if (!response.ok) return;
    const [head, ...rows] = (await response.text()).trim().split(/\r?\n/);
    const cols = head.split(',');
    if (!head.startsWith('m,powers,cut,') || rows.length !== 12) return;
    for (const row of rows) {
      const values = row.split(',');
      const [m, powers, cut] = values;
      if (!['69694507', '87931248'].includes(m) || !['0','1'].includes(powers) ||
          !['6','7','8'].includes(cut) || values.length !== cols.length) return;
      const unit = 1e9 * Number(m) * Math.log(Number(m)) ** 2;
      const percentages = fields.map(field => {
        const lo = Number(values[cols.indexOf(field + '_lo')]);
        const hi = Number(values[cols.indexOf(field + '_hi')]);
        if (!(0 <= lo && lo <= hi && hi < 3*unit) ||
            (100*lo/unit).toFixed(2) !== (100*hi/unit).toFixed(2)) throw Error('Invalid subtotal');
        return 50*(lo + hi)/unit;
      });
      data.set([m,powers,cut].join(','), percentages);
    }
    if (data.size !== 12) return;
  } catch {
    // The release figure and the downloads remain available without the CSV.
    return;
  }

  const controls = [...demo.querySelectorAll('.seg')];
  function render() {
    const [m, kind, cut] = controls.map((group, i) =>
      group.querySelector('[aria-pressed="true"]').getAttribute('data-nest-' + ['m','kind','cut'][i]));
    const values = data.get([m,kind,cut].join(','));
    values.forEach((v, i) => {
      bars[i].style.setProperty('--size', (v / 3) + '%');
      bars[i].querySelector('strong').textContent = v.toFixed(2) + '%';
    });
    const part = cut === '8' ? 'depth 8' : 'depths ' + cut + ' to 8';
    document.getElementById('pg-nest-text').textContent =
      'For ' + part + ' plus the common term, keeping the signs within each class lowers the estimate by ' +
      (100*(1-values[3]/values[0])).toFixed(1) + '%.';
  }
  for (const group of controls) {
    const buttons = [...group.querySelectorAll('button')];
    for (const button of buttons) button.addEventListener('click', () => {
      buttons.forEach(b => b.setAttribute('aria-pressed', String(b === button)));
      render();
    });
  }
  render();
  demo.hidden = false;
})();

// On even columns an odd d cancels against 2d when both fit.
(() => {
  const demo = document.querySelector('#pg-fold-demo');
  if (!demo) return;
  const select = name => demo.querySelector('#pg-fold-' + name);
  const slider = select('d');
  const mu = [0, 1];
  for (let d = 2; d <= Number(slider.max); ++d) {
    mu[d] = 0;
    for (let j = 1; j < d; ++j) if (d % j === 0) mu[d] -= mu[j];
  }
  const signed = v => v < 0 ? '−' + (-v) : v > 0 ? '+' + v : '0';
  const mark = (parent, label, weight) => {
    const node = document.createElement('span');
    node.textContent = label;
    node.dataset.weight = weight;
    if (weight) node.className = weight > 0 ? 'pg-fold-plus' : 'pg-fold-minus';
    parent.append(node);
    return node;
  };
  function render() {
    const D = Number(slider.value);
    select('value').value = D;
    select('toggle').textContent = D === 16 ? 'Try 22' : 'Reset to 16';
    const rules = select('rules');
    const grid = select('grid');
    rules.replaceChildren();
    grid.replaceChildren();
    const survivors = [];
    for (let d = 1; d <= D; d += 2) {
      if (2*d <= D || !mu[d]) continue;
      survivors.push(d);
      mark(rules, signed(mu[d]) + ' every ' + 2*d, mu[d]);
    }
    // Fix the window so readers can follow column 22 across the cutoff.
    let zeros = 0;
    for (let k = 2; k <= 64; k += 2) {
      const v = survivors.reduce((sum,d) => sum + (k % (2*d) ? 0 : mu[d]), 0);
      if (!v) zeros++;
      const cell = mark(grid, k, v);
      const total = document.createElement('strong');
      total.textContent = signed(v);
      cell.append(total);
    }
    const reason = D < 11 ? 'Neither 11 nor 22 is included.' : D < 22
      ? '11 contributes −1 at column 22. Its partner is missing.'
      : '11 and 22 now cancel at column 22 and every multiple of 22.';
    select('result').textContent = reason + ' At this cutoff, ' + zeros +
      ' of these 32 even columns have total weight zero.';
  }
  select('toggle').addEventListener('click', () => {
    slider.value = slider.value === '16' ? '22' : '16';
    render();
  });
  slider.addEventListener('input', render);
  render();
  demo.hidden = false;
})();
