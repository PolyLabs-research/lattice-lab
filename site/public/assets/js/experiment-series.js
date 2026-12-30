// Filter the server-rendered collection. Keep the text search on this page.
(() => {
  const tools = document.querySelector(".series-tools");
  const filters = [...tools.querySelectorAll("[data-filter]")];
  const status = document.querySelector(".series-status");
  const search = document.getElementById("series-search");
  const surprise = document.getElementById("surprise");
  const runs = document.getElementById("runs");
  const comparisons = document.getElementById("comparisons");
  const items = [...document.querySelectorAll("[data-subject]")];
  const normalise = text => text.toLowerCase().replace(/[’']/g, "").replace(/[^\p{L}\p{N}]+/gu, " ").trim();
  const content = items.map(item => normalise([...item.querySelectorAll(".series-copy h3, .series-copy p, .series-meta, .series-resources a")]
    .map(node => node.textContent).join(" ") +
    " " + filters.find(f => f.dataset.filter === item.dataset.subject).textContent));
  let subject = "all";
  let choices = [];

  function update() {
    const terms = normalise(search.value).split(" ").filter(Boolean);
    choices = items.filter((item, i) => {
      const matches = terms.every(term => term.length <= 2 ?
        content[i].split(" ").includes(term) : content[i].includes(term));
      item.hidden = (subject !== "all" && item.dataset.subject !== subject) || !matches;
      return !item.hidden;
    });
    for (const button of filters) {
      button.setAttribute("aria-pressed", String(button.dataset.filter === subject));
    }
    const count = choices.filter(item => item.parentNode === runs).length;
    const other = choices.length - count;
    runs.hidden = count === 0;
    comparisons.hidden = other === 0;
    surprise.disabled = !choices.length;
    status.hidden = subject === "all" && !search.value.trim();
    status.firstElementChild.textContent = choices.length ?
      count + " experiment" + (count === 1 ? "" : "s") + " · " +
      other + " comparison" + (other === 1 ? "" : "s") :
      "No match. Try a different subject or search term.";
  }

  function changed() {
    update();
    // Back restores the selection without putting search text in URLs or analytics.
    if (location.protocol !== "file:") {
      history.replaceState({...history.state, collection: {subject, query: search.value}}, "");
    }
  }
  function restore() {
    const saved = history.state?.collection;
    if (saved && filters.some(button => button.dataset.filter === saved.subject)) {
      subject = saved.subject;
      search.value = saved.query;
    }
    update();
  }
  function reset() {
    search.value = "";
    subject = "all";
    changed();
  }
  tools.hidden = false;
  surprise.hidden = false;
  surprise.addEventListener("click", () => {
    const selected = choices[Math.floor(Math.random() * choices.length)];
    if (selected) selected.querySelector("h3 a").click();
  });
  filters.forEach(button => button.addEventListener("click", () => {
    subject = button.dataset.filter;
    changed();
  }));
  search.addEventListener("input", changed);
  document.getElementById("clear-series").addEventListener("click", () => {
    reset();
    search.focus();
  });
  // Both header links refer to the complete set, even after a narrow search.
  document.querySelectorAll('.series-intro a[href^="#"]').forEach(a => a.addEventListener("click", reset));
  window.addEventListener("pageshow", restore);
  restore();
})();
