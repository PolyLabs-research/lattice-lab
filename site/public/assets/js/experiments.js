// Keep the original demos in their own documents. Only these reviewed, local HTML
// files are embedded. The standalone copies remain usable without the viewer.
(() => {
  const stage = document.querySelector('.experiment-stage');
  const choices = [...stage.querySelectorAll('[data-panel]')];
  const link = stage.querySelector('.full-version');
  const guidance = stage.querySelector('.experiment-help');
  const panel = stage.querySelector('.experiment-panel');
  const styles = document.getElementById('experiment-style');
  const readers = [...document.querySelectorAll('.research-fold')];
  const expand = document.getElementById('expand-studies');
  const files = new Map();
  let current;

  function syncTheme(entry) {
    const doc = entry.frame.contentDocument;
    doc.documentElement.dataset.theme = document.documentElement.dataset.theme || 'dark';
    entry.frame.contentWindow.dispatchEvent(new Event('resize'));
  }
  new MutationObserver(() => {
    for (const entry of files.values()) if (entry.ready) syncTheme(entry);
  }).observe(document.documentElement, { attributes: true, attributeFilter: ['data-theme'] });

  function display(entry) {
    if (!entry.ready || entry.frame.hidden) return;
    const doc = entry.frame.contentDocument;
    const block = doc.querySelector(current.dataset.panel);
    if (!block) return;
    doc.querySelector('.is-experiment')?.classList.remove('is-experiment');
    block.classList.add('is-experiment');
    entry.frame.title = current.textContent;
    doc.documentElement.dataset.view = current.dataset.view;
    // The original diagram and weight matrix share one live inspector.
    const inspector = doc.getElementById('inspector');
    if (inspector && current.dataset.view !== 'motion') {
      const holder = current.dataset.view === 'matrix' ? '#matrix-key' : '.stage';
      block.querySelector(holder).append(inspector);
    }
    syncTheme(entry);
    entry.fit();
    entry.frame.style.visibility = 'visible';
    panel.removeAttribute('aria-busy');
    panel.querySelector('p').hidden = true;
  }

  function createDemo(url) {
    const frame = document.createElement('iframe');
    const entry = { frame, ready: false };
    frame.title = current.textContent;
    frame.style.visibility = 'hidden';
    frame.addEventListener('load', () => {
      const doc = frame.contentDocument;
      if (!doc?.querySelector('main')) return;
      doc.documentElement.classList.add('embedded-lab');
      const fonts = doc.createElement('link');
      fonts.rel = 'stylesheet';
      fonts.href = document.querySelector('link[href$="fonts/fonts.css"]').href;
      doc.head.append(fonts);
      const css = doc.createElement('link');
      css.rel = 'stylesheet';
      css.href = styles.href;
      css.onload = () => {
        entry.fit = () => {
          if (!frame.hidden) frame.style.height = Math.ceil(doc.body.getBoundingClientRect().height) + 2 + 'px';
        };
        entry.observer = new ResizeObserver(entry.fit);
        entry.observer.observe(doc.body);
        // Network inspector and other controls stay in the same document across views.
        doc.querySelectorAll('a[href]').forEach(a => { a.target = '_top'; });
        entry.ready = true;
        display(entry);
      };
      doc.head.append(css);
    }, {once: true});
    frame.src = url;
    panel.append(frame);
    return entry;
  }

  function show(button) {
    current = button;
    const url = button.dataset.demo;
    for (const choice of choices) choice.setAttribute('aria-pressed', choice === button);
    link.href = url + (button.dataset.anchor || '');
    guidance.textContent = button.dataset.help;
    for (const [key, entry] of files) entry.frame.hidden = key !== url;
    if (!files.has(url)) files.set(url, createDemo(url));
    const entry = files.get(url);
    if (!entry.ready) {
      panel.setAttribute('aria-busy', 'true');
      panel.querySelector('p').hidden = false;
    }
    display(entry);
  }

  choices.forEach(button => button.addEventListener('click', () => show(button)));
  stage.hidden = false;
  const linkedChoice = () => choices.find(button => button.id && button.id === location.hash.slice(1));
  show(linkedChoice() || choices[0]);

  function updateExpand() {
    expand.textContent = readers.every(d => d.open) ? 'Collapse all' : 'Expand all';
  }
  expand.hidden = false;
  expand.addEventListener('click', () => {
    const open = readers.some(d => !d.open);
    readers.forEach(d => { d.open = open; });
  });
  readers.forEach(d => d.addEventListener('toggle', () => {
    updateExpand();
    if (d.open && d.querySelector('.chart-box')) window.dispatchEvent(new Event('resize'));
  }));

  // Result cells on /research and previously shared section links must land on
  // the actual content even when a disclosure or an iframe changes height.
  function reveal() {
    const target = document.getElementById(location.hash.slice(1));
    if (!target) return;
    const choice = linkedChoice();
    if (choice && choice !== current) show(choice);
    for (let node = target.parentElement; node; node = node.parentElement) {
      if (node.tagName === 'DETAILS') node.open = true;
    }
    requestAnimationFrame(() => (choice ? stage : target).scrollIntoView());
  }
  window.addEventListener('hashchange', reveal);
  window.addEventListener('load', reveal);
  reveal();
})();
