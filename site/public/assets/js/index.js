// The catalogue used to live on this page. Keep bookmarked research sections reachable.
if (["#record", "#method", "#record-title", "#method-title", "#judges-title", "#hero-cap", "#hero-canvas"].includes(location.hash)) {
  location.replace(pageHref("research.html") + location.hash);
}

(() => {
  const button = $("more-results");
  const more = [...$("findings").children].slice(3);
  if (!more.length) return;
  function reveal(expanded) {
    button.hidden = false;
    button.textContent = expanded ? "Show fewer findings" : "Show all findings";
    button.setAttribute("aria-expanded", String(expanded));
    more.forEach(item => { item.hidden = !expanded; });
  }
  button.addEventListener("click", () => reveal(more[0].hidden));
  reveal(false);
})();

// The 120 vertices of a regular 600-cell, joined along their 720 shortest edges.
(() => {
  const canvas = $("polytope"), button = $("motion");
  const ctx = canvas.getContext("2d");
  if (!ctx) return;
  const phi = (1 + Math.sqrt(5)) / 2;
  const points = [], edges = [], axes = [0, 1, 2, 3];
  for (const i of axes) {
    for (const s of [-1, 1]) points.push(axes.map(k => k === i ? s : 0));
  }
  for (let mask = 0; mask < 16; mask++) {
    points.push(axes.map(i => mask & (1 << i) ? .5 : -.5));
  }
  function permute(prefix, rest, parity) {
    if (rest.length) {
      rest.forEach((entry, i) => permute([...prefix, entry], rest.filter(n => n !== entry), parity ^ (i % 2)));
    } else if (!parity) {
      const coordinates = [0, .5, phi / 2, .5 / phi];
      for (let mask = 0; mask < 8; mask++) {
        points.push(prefix.map(i => coordinates[i] * (i && mask & (1 << (i - 1)) ? -1 : 1)));
      }
    }
  }
  permute([], axes, 0);
  for (let i = 0; i < points.length; i++) {
    for (let j = 0; j < i; j++) {
      const d2 = points[i].reduce((d, x, k) => d + (x - points[j][k]) ** 2, 0);
      if (Math.abs(d2 - 1 / (phi * phi)) < 1e-6) edges.push([i, j]);
    }
  }

  let width, height, scale, light;
  let spin = 0, yaw = .24, pitch = .17;
  const turn = (i, j, a) => {
    const c = Math.cos(a), s = Math.sin(a);
    return p => { [p[i], p[j]] = [p[i] * c - p[j] * s, p[j] * c + p[i] * s]; };
  };
  const focus = 7;
  const neighbours = new Set(edges.filter(edge => edge.includes(focus)).flat());
  function draw() {
    const rotations = [turn(0, 3, .38 + spin * .52), turn(1, 2, pitch),
      turn(0, 2, yaw + spin), turn(2, 3, .55), turn(0, 1, -.19 + spin * .12)];
    const vertices = points.map(point => {
      const p = point.slice();
      for (const rotate of rotations) rotate(p);
      const [x, y, z, w] = p;
      const size = scale / (1 - .49 * w - .18 * z);
      return { x: x * size, y: y * size, depth: .5 + .5 * (.78 * w + .62 * z) };
    });
    ctx.clearRect(-width / 2, -height / 2, width, height);
    const gold = light ? "#ab5a00" : "#ffbd56";
    const cyan = light ? "#046785" : "#71d8f5";
    const core = light ? "#003d5d" : "#cdffff";
    // A single vertex and the edges of its neighbourhood pick out the local geometry.
    const segments = edges.map(([i, j]) => ({
      a: vertices[i], b: vertices[j], near: neighbours.has(i) && neighbours.has(j),
      spoke: i === focus || j === focus, d: (vertices[i].depth + vertices[j].depth) / 2,
    }));
    segments.sort((a, b) => a.d - b.d);
    for (const {a, b, near, spoke, d} of segments) {
      ctx.beginPath();
      ctx.moveTo(a.x, a.y);
      ctx.lineTo(b.x, b.y);
      ctx.lineWidth = (spoke ? 1.1 : .42) + d * d * .98;
      ctx.strokeStyle = spoke ? gold : cyan;
      ctx.globalAlpha = spoke ? .42 + .52 * d : .045 + .71 * d ** 3 + (near ? .13 : 0);
      ctx.stroke();
    }
    vertices.forEach(({x, y, depth: d}, i) => {
      const warm = neighbours.has(i);
      const r = (warm ? 1.35 : .65) + 2.05 * d * d;
      ctx.fillStyle = warm ? gold : core;
      if (warm || d > .58) {
        const halo = ctx.createRadialGradient(x,y,0,x,y,5*r);
        halo.addColorStop(0, warm ? gold : cyan);
        halo.addColorStop(1, (warm ? gold : cyan) + "00");
        ctx.globalAlpha = light ? .15 : .34;
        ctx.fillStyle = halo;
        ctx.fillRect(x-5*r,y-5*r,10*r,10*r);
      }
      ctx.globalAlpha = warm ? 1 : .2 + .8 * d;
      ctx.fillStyle = warm ? gold : core;
      ctx.beginPath();
      ctx.arc(x, y, r, 0, Math.PI * 2);
      ctx.fill();
    });
    ctx.globalAlpha = 1;
  }
  function resize() {
    const rect = canvas.getBoundingClientRect();
    const ratio = Math.min(window.devicePixelRatio || 1, 2);
    width = rect.width;
    height = rect.height;
    canvas.width = width * ratio;
    canvas.height = height * ratio;
    ctx.setTransform(ratio, 0, 0, ratio, canvas.width / 2, canvas.height / 2);
    scale = Math.min(width, height) * .395;
    light = document.documentElement.dataset.theme === "light";
    draw();
  }

  let drag, running = !reducedMotion(), visible = false, frame, last;
  function tick(time) {
    if (time - last >= 33) {
      spin += Math.min(90, time - last) * .000093;
      last = time;
      draw();
    }
    frame = requestAnimationFrame(tick);
  }
  function sync() {
    cancelAnimationFrame(frame);
    button.classList.toggle("playing", running);
    button.setAttribute("aria-label", running ? "Pause rotation" : "Resume rotation");
    if (visible && running && !drag) {
      last = performance.now();
      frame = requestAnimationFrame(tick);
    }
  }
  button.hidden = false;
  button.addEventListener("click", () => { running = !running; sync(); });
  canvas.addEventListener("pointerdown", e => {
    if (!e.isPrimary) return;
    canvas.setPointerCapture(e.pointerId);
    drag = {x: e.clientX, y: e.clientY, yaw, pitch};
    sync();
  });
  canvas.addEventListener("pointermove", e => {
    if (!drag || !e.isPrimary) return;
    yaw = drag.yaw + (e.clientX - drag.x) * .008;
    pitch = drag.pitch + (e.clientY - drag.y) * .008;
    draw();
  });
  canvas.addEventListener("lostpointercapture", () => { drag = null; sync(); });
  canvas.addEventListener("keydown", e => {
    if (!["ArrowLeft", "ArrowRight", "ArrowUp", "ArrowDown"].includes(e.key)) return;
    e.preventDefault();
    if (e.key === "ArrowLeft" || e.key === "ArrowRight") yaw += e.key === "ArrowLeft" ? -.13 : .13;
    else pitch += e.key === "ArrowUp" ? -.13 : .13;
    draw();
  });
  new IntersectionObserver(([entry]) => { visible = entry.isIntersecting; sync(); }).observe(canvas);
  new ResizeObserver(resize).observe(canvas);
  onRedraw(resize);
  resize();
  sync();
})();
