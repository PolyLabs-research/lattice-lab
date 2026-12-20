// The four extracts are a self-contained illustration of the fictional matter.
(() => {
  const film = document.querySelector(".film video");
  const play = document.querySelector(".play-case");
  if (film.canPlayType("video/mp4")) {
    film.controls = false;
    play.hidden = false;
    play.addEventListener("click", () => {
      play.hidden = true;
      film.controls = true;
      film.focus();
      film.play().catch(() => { film.controls = true; });
    });
    film.addEventListener("ended", () => {
      film.controls = false;
      play.hidden = false;
      if (document.activeElement === film) play.focus({preventScroll:true});
    });
  }
  function showTranscript() {
    if (location.hash === "#transcript") document.getElementById("transcript").open = true;
  }
  showTranscript();
  window.addEventListener("hashchange", showTranscript);
  document.querySelector('a[href="#transcript"]').addEventListener("click", () => {
    document.getElementById("transcript").open = true;
  });

  const stage = document.querySelector(".case-stage");
  const choices = [...stage.querySelectorAll(".case-day button")];
  const toggle = stage.querySelector(".refine");
  function select(chosen) {
    for (const button of choices) {
      button.setAttribute("aria-pressed", String(button === chosen));
      document.getElementById(button.getAttribute("aria-controls")).hidden = button !== chosen;
    }
  }
  function filter(byName) {
    toggle.setAttribute("aria-pressed", String(byName));
    toggle.querySelector("span").textContent = byName ? "×" : "+";
    toggle.title = byName ? "Remove Maya Shah" : "Add Maya Shah";
    for (const button of stage.querySelectorAll("[data-outside]")) {
      button.hidden = byName;
      button.nextElementSibling.hidden = !byName;
    }
    stage.querySelector(".total").textContent = byName ? "5 matches · 2 shown" : "13 matches · 4 shown";
    select(byName ? choices[0] : choices[2]);
  }
  choices.forEach(button => button.addEventListener("click", () => select(button)));
  toggle.addEventListener("click", () => filter(toggle.getAttribute("aria-pressed") !== "true"));
  filter(true);
  stage.querySelector(".case-toolbar").hidden = false;
  stage.classList.add("ready");
})();
