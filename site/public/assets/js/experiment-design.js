// Replay the three recorded replies from Golden Spectrum Experiment Design 0.3.0.
// The decision is computed over the remaining source counts, with exact pulses.
(() => {
  const el = id => document.getElementById(id);
  const experiment = el("experiment");
  const limits = experiment.querySelectorAll("[data-limit]");
  const checks = [
    {send: "A1", listen: ["A2", "A3"], reply: 2},
    {send: "A1", listen: ["A4", "A5"], reply: 2},
    {send: "B1", listen: ["B2"], reply: 0}
  ];
  let step = 0;
  let limit = 1;
  let stopped = false;

  function show() {
    const done = checks.slice(0, step);
    const spent = done.reduce((total, check) => total + 2 + check.listen.length, 0);
    const leftMax = 5 - done.filter(c => c.send === "A1").reduce((n, c) => n + c.reply, 0);
    const rightMin = done.some(c => c.send === "B1" && c.reply === 0) ? 2 : 1;
    const next = checks[step];
    const last = !next;
    const optional = step === 2 && limit >= 2;
    const rightCertain = rightMin > limit;
    const readouts = [
      "Pulse A1. A2 and A3 will respond only if they share its source.",
      "A2 and A3 responded. We haven’t tested A4 or A5 yet. Listen to them next.",
      "A4 and A5 responded too. All five share one source. Should we test B1 against B2?",
      "B2 recorded zero when B1 sent a pulse. The two right gauges have separate sources."
    ];
    experiment.dataset.step = step;
    el("credits").textContent = (11 - spent) + " credits left";
    el("left-count").textContent = leftMax === 1 ? "1 source" : "1–" + leftMax + " sources";
    el("right-count").textContent = rightMin === 2 ? "2 sources" : "1–2 sources";
    el("gauges").setAttribute("aria-label", "Five gauges point left from " + el("left-count").textContent +
      ". Two point right from " + el("right-count").textContent + ".");
    el("reading").textContent = stopped ? "Stopped after two checks. We didn’t test B2, so its response is unknown." : readouts[step];
    el("stop").hidden = !optional || stopped;
    el("undo").textContent = stopped ? "Resume" : "Undo check";
    el("pulse").textContent = last ? "Replay" :
      (stopped ? "Finish map" : "Pulse " + next.send + (step === 1 ? " again" : "")) +
      " · " + (2 + next.listen.length) + " credits";
    el("undo").disabled = !step;
    el("reset").disabled = !step && limit === 1;
    limits.forEach(b => b.setAttribute("aria-pressed", String(Number(b.dataset.limit) === limit)));

    let verdict = "Either direction is possible.";
    let reason = step ? "The first three on the left share one source. A4 and A5 could still be separate." :
      "Each distinct source gets one vote. Several gauges can copy the same mistake.";
    if (rightCertain) {
      verdict = "Go right.";
      reason = "For left to be correct, two separate sources would both have to be wrong. You allowed only one. Try allowing two.";
    } else if (last) {
      reason = "One faulty source could explain the five left votes. Two faulty sources could explain both right votes. Try allowing only one.";
    } else if (stopped) {
      verdict = "You saved 3 credits.";
      reason = "One fault could explain all five left votes. At most two could explain the right votes, however they’re wired.";
    } else if (optional) {
      verdict = "You can save 3 credits.";
      reason = "Either direction remains possible whatever B2 reports. Even two separate sources could both be wrong. Only pay if you need the wiring.";
    } else if (step === 2) {
      verdict = "The last test could decide it.";
      reason = "If the right gauges are separate, both can’t be wrong. If they share a source, it’s a tie. Try allowing two faults before you pay.";
    }
    el("verdict").textContent = verdict;
    el("reason").textContent = reason;
  }

  // Keep the decision and the current control together on short screens.
  function revealDecision() {
    const control = el("pulse").getBoundingClientRect();
    const bottom = el("reason").getBoundingClientRect().bottom;
    if (bottom > window.innerHeight) {
      const shift = Math.min(bottom - window.innerHeight + 12, control.top - 8);
      if (shift > 0) window.scrollBy(0, shift);
    }
  }
  el("pulse").addEventListener("click", () => {
    stopped = false;
    step = (step + 1) % (checks.length + 1);
    show();
    if (step >= 2) revealDecision();
    if (!step) experiment.scrollIntoView({block: "start"});
  });
  el("stop").addEventListener("click", () => {
    stopped = true;
    show();
    el("pulse").focus();
    revealDecision();
  });
  limits.forEach(b => b.addEventListener("click", () => {
    limit = Number(b.dataset.limit);
    if (limit === 1) stopped = false;
    show();
    revealDecision();
  }));
  el("undo").addEventListener("click", () => {
    if (stopped) stopped = false;
    else step = Math.max(0, step - 1);
    show();
    if (!step) el("pulse").focus();
  });
  el("reset").addEventListener("click", () => {
    step = 0;
    limit = 1;
    stopped = false;
    show();
    el("pulse").focus();
  });
  show();
  experiment.hidden = false;
})();
