"""
Build the website's pages: each body in site/src/ wrapped in the shared head, header and footer.

    uv run python site/build_pages.py                # for Firebase Hosting, which is in use
    uv run python site/build_pages.py --html-links   # for a host without clean URLs

Writes site/public/<page>.html, sitemap.xml and robots.txt. The bodies' interactive parts are in
site/public/assets/js/. lattice-lab's pages compute from site/public/assets/data.js
(site/build_data.py); the other programmes' pages carry their few numbers in their own bodies and
scripts, each with its source.

Firebase serves /census.html at /census and redirects the longer address to it, so links between
pages are written without ".html" unless --html-links is given. Bodies in src/ name pages as
"census.html" either way; the builder rewrites them.
"""

from __future__ import annotations

import argparse
import csv
import hashlib
import html
import itertools
import json
import re
from html.parser import HTMLParser
from pathlib import Path

import experiment_series

SITE = Path(__file__).resolve().parent
SRC, OUT = SITE / "src", SITE / "public"

ORIGIN = "https://polylabs-research.net"
SITE_NAME = "PolyLabs Research"
# The picture a shared link shows (site/og-card.html, rendered at 1200 x 630).
CARD = f"{ORIGIN}/assets/og.png"
CARD_ALT = "PolyLabs Research. Independent research. Practical applications."
# Where each page's source, and so its history, is kept.
HISTORY = "https://github.com/PolyLabs-research/lattice-lab/commits/main/site/src"

# page: (title, description, section). The title is what a search result shows first, so it
# names the subject in the words someone would search for; the site's name is added after it. A
# description over about 160 characters is cut off in a search result. A section names either
# a company page or a programme. A programme can have its own row of navigation links.
PAGES = {
    "index": (
        "PolyLabs Research | Independent research and practical applications",
        "Explore Corpus Lens for investigations, UK research partner searches, GCSE tutoring "
        "with Studytutor and the evidence behind our independent research.",
        "home",
    ),
    "products": (
        "Products & services",
        "Investigate a payment with Corpus Lens, find a UK research partner or practise GCSE topics with Studytutor.",
        "products",
    ),
    "investigations": (
        "Corpus Lens | Document investigation and evidence timelines",
        "Who approved the £48,600 payment? Watch a 60-second fictional investigation, "
        "try the search and check the sources behind a disputed payment.",
        "products",
    ),
    "partner-search": (
        "Corpus Lens | UK research partner search",
        "Get a ranked shortlist of three UK research teams with sources and contact routes. "
        "Read a sample report and request a free scope check. £295 per agreed brief.",
        "products",
    ),
    "about": (
        "About us",
        "Meet PolyLabs Research Ltd, an independent UK company building research tools and learning products.",
        "about",
    ),
    "research": (
        "Research programmes",
        "Browse our experiments in mathematics, artificial intelligence, physics and artificial life. "
        "Explore the data, run demonstrations and check our results.",
        "research",
    ),
    "experiments": (
        "The PolyLabs Experiments",
        "Trace a shared mistake, recover a missing line or steer a cell. Try interactive experiments in maths, science and AI, then compare the research results.",
        "experiments",
    ),
    "lattice": (
        "lattice-lab: cellular automaton laws, proved in Lean",
        "Laws of cellular automata on finite lattices, found by experiment, tested by registered "
        "prediction and proved in Lean, with AI agents proposing and proving.",
        "lattice",
    ),
    "model": (
        "How a claim becomes a result: the research model",
        "How a claim becomes a result: experiment, law, registered test, Lean proof, and AI agents "
        "judged by machines. With a real ledger to check in your browser.",
        "lattice",
    ),
    "parity": (
        "Period laws of parity cellular automata",
        "Exact period laws of the parity rules on square, hexagonal and triangular tori: run them, "
        "and see where a registered law failed and was corrected.",
        "lattice",
    ),
    "atlas": (
        "An atlas of linear cellular automata periods",
        "Periods of 502 linear cellular automata, three registered rounds, the eigenvalues that "
        "decide them, and the cubes and ninth powers at m = 37.",
        "lattice",
    ),
    "settling": (
        "Settling time of Life-like cellular automata",
        "How long a random soup takes to settle: a logarithmic law replicated to tori of side "
        "1024, and fluctuations with one shape across lattices.",
        "lattice",
    ),
    "scale-up": (
        "Zooming out cellular automata: the scale-up ladder",
        "Can what a cellular automaton does on large grids be found from small ones? Worlds of "
        "competing species, zoomed out: 13 registered studies, 1,140 predictions.",
        "lattice",
    ),
    "proofs": (
        "Lean 4 proofs of cellular automaton laws",
        "The Lean 4 library behind lattice-lab's results on cellular automata: what is proved, by "
        "whom (AI agents included), and on which axioms.",
        "lattice",
    ),
    "codes": (
        "Bivariate bicycle quantum codes: k and d, reproduced",
        "Bivariate bicycle quantum codes in the ring of linear cellular automata: logical qubits "
        "read off the torus's characters, and published distances reproduced.",
        "lattice",
    ),
    "census": (
        "Census of bivariate bicycle codes up to 400 qubits",
        "Every weight-6 bivariate bicycle code up to 400 qubits: the best distance and the best "
        "k d²/n at each size, and what was registered before each stage ran.",
        "lattice",
    ),
    "primes": (
        "Primes: gap forecasts and certified analytic checks",
        "Prime tables, frozen gap forecasts, a failed correction, interval fluctuations and "
        "certified L-function benchmarks. What passed, and what remains open.",
        "primes",
    ),
    "cunningham-tables": (
        "Eight prime ranges in 64 KiB",
        "How exact allocation reduced table builds in a Cunningham divisor search across 15 bases.",
        "primes",
    ),
    "prime-discriminants": (
        "Two prime divisors that survive a square correction",
        "A proof for a cubic family, a 600-field confirmation and a replay of the small-prime search.",
        "primes",
    ),
    "prime-factorisation": (
        "Faster elliptic-curve factorisation for small semiprimes",
        "Width-specific arithmetic saved 28.5% of factoring CPU time on two held-out workloads of "
        "65–72-bit semiprimes. Read the method and download the measurements.",
        "primes",
    ),
    "prime-ratio-screen": (
        "How many ratio checks pay before elliptic-curve factorisation?",
        "Eight extra checks saved CPU at 60 bits. At 92 bits a 56 ns check matched 876 early "
        "recoveries on 16.8 million products. Complete timings and controls.",
        "primes",
    ),
    "digit-maps": (
        "Bases and digit maps",
        "Rounding in prime-base multiplication tables leaves a mod-9 strand. Read the measurements, "
        "explore digit maps across 999 bases and check the results for Kaprekar cycles.",
        "primes",
    ),
    "golden-families": (
        "Golden families and their prime divisors",
        "Compare exclusive prime divisors through one billion and check how 15 prime terms from one golden sequence divide terms in another.",
        "primes",
    ),
    "golden-spectrum": (
        "Golden Spectrum · Primes in a golden rotation",
        "Explore two waves from the prime 521. See how a detector recovered 24 frequencies and how two pairs of primes connect to the Fibonacci number 1,597.",
        "primes",
    ),
    "experiment-design": (
        "Golden Spectrum Experiment Design | Would you trust the majority?",
        "Five gauges point left and two point right. Trace their sources, change the fault limit and decide whether one more measurement is worth paying for.",
        "research",
    ),
    "emergent-mathematics": (
        "Emergent Mathematics | Geometry from yes and no answers",
        "Rebuild a missing line, hide a clue, count dimensions and try addition modulo three. "
        "Explore what can be recovered from relationships alone.",
        "emergent-mathematics",
    ),
    "geometric-ai": (
        "Geometric AI",
        "Can three matches translate the fourth between two neural networks? See what the networks learned and what still went wrong in a live decoder.",
        "geometric-ai",
    ),
    "tiny-alphazero": (
        "Tiny AlphaZero: a 6.5M-parameter chess network",
        "A 6.5M-parameter chess network in 32 completed "
        "rounds. Compare two training runs at 44, 88 and 132 million samples against Stockfish.",
        "tiny-alphazero",
    ),
    "reckoner": (
        "Reckoner: a small model learning algebra by search",
        "A 5M-parameter model learning algebra by search against a checker, one readable rewrite "
        "at a time: the par game, the first campaign and its errata.",
        "reckoner",
    ),
    "protocell": (
        "Protocell: an evolved cell that manages light",
        "A simulated cell whose wall and brain are one network, evolved to manage light: the "
        "worlds, cells that beat the first simple rules, and the rule read from them.",
        "protocell",
    ),
    "protocell-chapter-2": (
        "Protocell chapter 2: a second system, wired six ways",
        "A second system that senses the cell's own reserve and damage, wired to the evolved "
        "swimmer six ways: the systems integrate, but the wiring does not rank as expected.",
        "protocell",
    ),
    "protocell-chapter-3": (
        "Protocell chapter 3: growing two systems and controlling the senses",
        "Compare ten evolved cells with a sensory valve. See how controlling the light signal "
        "changes fitness in four worlds.",
        "protocell",
    ),
    "microwave-background": (
        "Microwave background: testing a search for round imprints",
        "A search for round imprints in the Planck microwave background, built on simulated "
        "skies first: which methods could see one, tested before the real sky is read.",
        "microwave-background",
    ),
    "grid-paths": (
        "Grid paths: what decides a best-path world's limit",
        "An open problem in a best-path grid world: the limit measured in over 130 simulated "
        "worlds, 253 predictions, and a hazard rule held in 53 kinds.",
        "grid-paths",
    ),
    "lhc": (
        "LHC from the data: muons and vertices in CMS open data",
        "Public CMS collision data read from the data up: what is seen, what is tested and what is "
        "taken on trust, with predictions written before each look.",
        "lhc",
    ),
    "research-loop": (
        "Research loop and Kepler: finding the law in your data",
        "Fit every candidate law to an experiment, record each prediction before the run that "
        "tests it, and say when none fits: the research loop and Kepler.",
        "research-loop",
    ),
    "platos-key": (
        "Plato's Key: moving internal states between small language models",
        "Can one small language model use another's internal state? Five models, 54 predictions "
        "written first, and a lookup that finds one name among a million.",
        "platos-key",
    ),
    "geometry-atlas": (
        "Geometry atlas: the slowest vibration of shapes built from mirrors",
        "Datasets for every area of mathematics grounded in shapes built from mirrors, a theorem "
        "on their slowest vibration, and the exponent law, proved for 373 shapes.",
        "geometry-atlas",
    ),
    "prime-geometry": (
        "Prime intervals, the Riemann hypothesis and the geometry of prime sums",
        "See how smaller prime intervals can test the Riemann hypothesis, why cancellation matters and which bounds remain open. Explore the data and replay the Lean proofs.",
        "geometry-atlas",
    ),
    "geometric-computation": (
        "Geometric computation",
        "Which two switches tell you whether a walk visits all 400 sites? Try interactive diagrams of adaptive observation, memory and stopping on a cube.",
        "geometry-atlas",
    ),
    "quantum-geometry": (
        "Quantum Geometry",
        "How far can three switches imitate a qubit? Try the cube, repeat a measurement and see where the singlet prediction exceeds the local Bell bound.",
        "quantum-geometry",
    ),
    "organisation": (
        "the_organisation: a company of AI agents",
        "An open-source company of AI agents with gates between phases and a person who pays and "
        "signs: the checks agents cannot talk past, and its one real run.",
        "organisation",
    ),
    "corpus-lens": (
        "Corpus Lens: an agent that must quote its page",
        "Document investigation where an AI agent may record a finding only with a quote the "
        "server finds on a real page. Try the citation gate in your browser.",
        "corpus-lens",
    ),
    "contact": (
        "Contact",
        "Request a Corpus Lens demo, scope a UK partner search or ask about our products, experiments and results.",
        "contact",
    ),
    "404": ("Not found", "This page does not exist.", ""),
}

PRIMARY = [
    ("products", "Products & services"),
    ("research", "Research"),
    ("experiments", "Experiments"),
    ("about", "About"),
    ("contact", "Contact"),
]

# Research catalogue and programme names for breadcrumbs.
NAV = [
    ("lattice", "lattice-lab"),
    ("primes", "Primes"),
    ("emergent-mathematics", "Emergent Mathematics"),
    ("geometric-ai", "Geometric AI"),
    ("tiny-alphazero", "Tiny AlphaZero"),
    ("reckoner", "Reckoner"),
    ("protocell", "Protocell"),
    ("microwave-background", "Microwave background"),
    ("grid-paths", "Grid paths"),
    ("lhc", "LHC"),
    ("research-loop", "Research loop"),
    ("platos-key", "Plato's Key"),
    ("geometry-atlas", "Geometry atlas"),
    ("quantum-geometry", "Quantum Geometry"),
    ("organisation", "the_organisation"),
    ("corpus-lens", "Corpus Lens"),
]

# A programme's own pages, shown as a second row on each of them.
SUBNAV = {
    "geometry-atlas": [
        ("geometry-atlas", "Programme"),
        ("prime-geometry", "Prime geometry"),
        ("geometric-computation", "Geometric computation"),
    ],
    "primes": [
        ("primes", "Programme"),
        ("golden-spectrum", "Golden Spectrum"),
        ("golden-families", "Golden families"),
        ("prime-geometry", "Prime geometry"),
        ("geometric-computation", "Geometric computation"),
        ("prime-factorisation", "Integer factorisation"),
        ("prime-ratio-screen", "60-bit ratio checks"),
        ("cunningham-tables", "Cunningham tables"),
        ("prime-discriminants", "Cubic discriminants"),
        ("digit-maps", "Bases and digit maps"),
    ],
    "lattice": [
        ("lattice", "Overview"),
        ("model", "The model"),
        ("parity", "Parity laws"),
        ("atlas", "Linear atlas"),
        ("settling", "Settling time"),
        ("scale-up", "Zooming out"),
        ("proofs", "Proofs"),
        ("codes", "Quantum codes"),
        ("census", "Code census"),
    ],
    "protocell": [
        ("protocell", "Chapter 1"),
        ("protocell-chapter-2", "Chapter 2"),
        ("protocell-chapter-3", "Chapter 3"),
    ],
}

MARK = """<svg class="brand-mark" viewBox="0 0 26 26" aria-hidden="true">
        <rect x="1" y="1" width="7" height="7" rx="1" style="fill: var(--cell)"/>
        <rect x="9.5" y="1" width="7" height="7" rx="1" style="fill: var(--cell-soft)"/>
        <rect x="18" y="1" width="7" height="7" rx="1" style="fill: var(--cell)"/>
        <rect x="1" y="9.5" width="7" height="7" rx="1" style="fill: var(--cell-soft)"/>
        <rect x="9.5" y="9.5" width="7" height="7" rx="1" style="fill: var(--gold)"/>
        <rect x="18" y="9.5" width="7" height="7" rx="1" style="fill: var(--cell-soft)"/>
        <rect x="1" y="18" width="7" height="7" rx="1" style="fill: var(--cell)"/>
        <rect x="9.5" y="18" width="7" height="7" rx="1" style="fill: var(--cell-soft)"/>
        <rect x="18" y="18" width="7" height="7" rx="1" style="fill: var(--cell)"/>
      </svg>"""

HEAD = """<!doctype html>
<html lang="en-GB">
<head>
<meta charset="utf-8">
{base}<meta name="viewport" content="width=device-width, initial-scale=1, viewport-fit=cover">
<title>{title}</title>
<meta name="description" content="{description}">
{indexing}
<meta property="og:site_name" content="PolyLabs Research">
<meta property="og:title" content="{og_title}">
<meta property="og:description" content="{description}">
<meta property="og:type" content="website">
<meta property="og:locale" content="en_GB">
<meta property="og:image" content="{card}">
<meta property="og:image:width" content="1200">
<meta property="og:image:height" content="630">
<meta property="og:image:alt" content="{card_alt}">
<meta name="twitter:card" content="summary_large_image">
<meta name="theme-color" content="#0b1113">
<script>try{{if(localStorage.getItem("theme")==="light")document.documentElement.dataset.theme="light"}}catch(e){{}}</script>
<link rel="icon" href="favicon.ico" sizes="48x48">
<link rel="icon" href="assets/mark.svg" type="image/svg+xml">
<link rel="apple-touch-icon" href="apple-touch-icon.png">
{preloads}
<link rel="stylesheet" href="assets/fonts/fonts.css">
<link rel="stylesheet" href="assets/site.css{shell_revision}">{page_style}
{structured}
</head>
<body>
<a class="skip" href="#main">Skip to the content</a>
<header class="site-head gutter">
  <div class="bar">
    <a class="brand" href="index.html">
      {mark}
      <span class="brand-name">PolyLabs Research</span>
    </a>
    <button class="menu-toggle" type="button" aria-expanded="false" aria-controls="navigation" hidden>Menu</button>
    <nav class="nav primary-nav" id="navigation" aria-label="Main">
{nav}
    </nav>
{toggle}
  </div>
{subnav}</header>
"""

# The header's switch between the dark theme, which is the site's own, and a light one.
ICON = 'viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" aria-hidden="true"'
TOGGLE = f"""    <button class="theme-toggle" type="button" aria-label="Switch to the light theme">
      <svg class="moon" {ICON} stroke-linejoin="round">
        <path d="M20 14.5A8 8 0 0 1 9.5 4a8 8 0 1 0 10.5 10.5z"/>
      </svg>
      <svg class="sun" {ICON} stroke-linecap="round">
        <circle cx="12" cy="12" r="4"/>
        <path d="M12 2.5v2.2M12 19.3v2.2M2.5 12h2.2M19.3 12h2.2"/>
        <path d="M5.3 5.3l1.5 1.5M17.2 17.2l1.5 1.5M5.3 18.7l1.5-1.5M17.2 6.8l1.5-1.5"/>
      </svg>
    </button>"""

# The fonts every page's first screen is set in, fetched before the stylesheet asks for them.
PRELOADS = "\n".join(
    f'<link rel="preload" href="assets/fonts/{font}.woff2" as="font" type="font/woff2" crossorigin>'
    for font in (
        "ibm-plex-sans-normal-400-latin",
        "ibm-plex-sans-normal-600-latin",
        "ibm-plex-mono-normal-400-latin",
    )
)

SUBNAV_ROW = """  <div class="bar sub">
    <nav class="nav subnav" aria-label="{label}">
{links}
    </nav>
  </div>
"""

# Research methods, followed by any programme-specific notes.
FOOT_RESEARCH = """<p>Explore the <a href="research.html#record">research record</a> to see the checks
      behind each result, including the predictions that failed.</p>"""

FOOT_SECTION = {
    "lattice": """<p>Experiments run on
      <a href="https://github.com/PolyLabs-research/gameoflife_advanced">LatticeLife</a>; laws are
      fitted by <a href="https://github.com/PolyLabs-research/kepler">Kepler</a>; both are open
      source. The studies, with their ledgers and records, and the Lean library are in
      <a href="https://github.com/PolyLabs-research/lattice-lab">lattice-lab</a>, which is open
      source too.</p>
    <p>The agents in the pilots are Claude Code sessions, each started fresh with no context but a
      problem card; the seventh pilot's second round ran over the API. Their proofs count because
      Lean accepts them, not because they say so.</p>""",
}

FOOT = """<footer class="site-foot gutter">
  <div class="bar">
{notes}    <div class="links">
      <a href="products.html">Products &amp; services</a>
      <a href="research.html#method">How we work</a>
      <a href="https://github.com/PolyLabs-research">GitHub</a>
      <a href="contact.html">Contact</a>
      <a href="mailto:contact@polylabs-research.net">contact@polylabs-research.net</a>
    </div>
    <p><strong>PolyLabs Research Ltd</strong> · Registered in England and Wales, company 17530882<br>
      Registered office at 82a James Carter Road, Mildenhall, Bury St. Edmunds, IP28 7DE</p>
    <p class="colophon">No tracking. Fonts served locally.{history}</p>
  </div>
</footer>
{scripts}
</body>
</html>
"""


def nav_links(items: list[tuple[str, str]], page: str, section: str, indent: str) -> str:
    """The links of one navigation row, the current page marked, and its programme too."""
    out = []
    for key, label in items:
        mark = ""
        if key == page:
            mark = ' aria-current="page"'
        elif key == section:
            mark = ' aria-current="true"'
        out.append(f'{indent}<a href="{key}.html"{mark}>{html.escape(label)}</a>')
    return "\n".join(out)


def url(page: str) -> str:
    """A page's one address, as Firebase serves it."""
    return f"{ORIGIN}/" if page == "index" else f"{ORIGIN}/{page}"


def structured(page: str) -> str:
    """What the page is, for search engines (schema.org, as JSON-LD)."""
    title, description, section = PAGES[page]
    org, site = f"{ORIGIN}/#organisation", f"{ORIGIN}/#website"
    if page == "index":
        graph = [
            {
                "@type": "Organization",
                "@id": org,
                "name": SITE_NAME,
                "legalName": "PolyLabs Research Ltd",
                "url": f"{ORIGIN}/",
                "logo": f"{ORIGIN}/assets/mark-512.png",
                "email": "contact@polylabs-research.net",
                "sameAs": ["https://github.com/PolyLabs-research"],
            },
            {
                "@type": "WebSite",
                "@id": site,
                "name": SITE_NAME,
                "url": f"{ORIGIN}/",
                "description": description,
                "inLanguage": "en-GB",
                "publisher": {"@id": org},
            },
        ]
    else:
        # Home, then the section and its page.
        crumbs = [(SITE_NAME, "index")]
        if section in dict(NAV):
            crumbs.extend([("Research", "research"), (dict(NAV)[section], section)])
        elif section in dict(PRIMARY):
            crumbs.append((dict(PRIMARY)[section], section))
        if page != section:
            crumbs.append((dict(SUBNAV.get(section, [])).get(page, title), page))
        graph = [
            {
                "@type": "WebPage",
                "@id": url(page),
                "url": url(page),
                "name": title,
                "description": description,
                "inLanguage": "en-GB",
                "isPartOf": {"@id": site},
            },
            {
                "@type": "BreadcrumbList",
                "itemListElement": [
                    {"@type": "ListItem", "position": i, "name": name, "item": url(key)}
                    for i, (name, key) in enumerate(crumbs, 1)
                ],
            },
        ]
    if page == "experiments":
        graph[0]["@type"] = "CollectionPage"
        graph[0]["mainEntity"] = experiment_series.item_list(ORIGIN)
    if page == "investigations":
        media = f"{ORIGIN}/assets/investigations"
        graph[0]["video"] = {
            "@type": "VideoObject",
            "name": "Who approved the £48,600 payment? A Corpus Lens investigation",
            "description": description,
            "thumbnailUrl": f"{media}/case.png",
            "contentUrl": f"{media}/Corpus-Lens-K204.mp4",
            "dateCreated": "2026-12-20",
            "duration": "PT1M",
            "inLanguage": "en-GB",
        }
    data = {"@context": "https://schema.org", "@graph": graph}
    return json.dumps(data, ensure_ascii=False).replace("</", "<\\/")


# The programmes whose pages hold a table of results, in the order the research catalogue shows them. The
# research catalogue draws one cell for each row of each table, so it cannot say more than the pages do.
RECORD_PAGES = [
    "lattice", "primes", "emergent-mathematics", "geometric-ai", "tiny-alphazero", "reckoner", "protocell", "microwave-background", "grid-paths", "lhc",
    "research-loop", "platos-key", "geometry-atlas", "quantum-geometry", "organisation", "corpus-lens",
]
# A programme's further pages whose tables of results join its own on the research catalogue, after it.
RECORD_MORE = {"protocell": ["protocell-chapter-2", "protocell-chapter-3"], "primes": ["digit-maps", "golden-spectrum", "golden-families"]}
# A row's first badge says how it came out: held, did not hold, held with a caveat, or open.
VERDICTS = {"ok": "h", "bad": "m", "gold": "q", "muted": "o"}
# The words for a count of each kind, where a page's table is not one of claims that held or not.
RECORD_WORDS = {
    "noun": "results",
    "h": "held",
    "m": "did not hold",
    "q": "with a caveat",
    "o": "open or null",
}
RECORD_WORDS_FOR = {
    "organisation": {
        "noun": "ways of running it",
        "h": "complete",
        "q": "run in part",
        "o": "not yet run for real",
    },
    "microwave-background": {"noun": "stages", "o": "a look, or not yet run"},
    "research-loop": {"noun": "runs", "h": "passed", "m": "failed"},
    "lhc": {"noun": "stages", "m": "mostly did not hold", "q": "held in part", "o": "no result yet"},
    "corpus-lens": {"noun": "checks", "o": "not yet run"},
    "platos-key": {"o": "not yet run"},
}


class ResultRows(HTMLParser):
    """The rows of a page's table of results: its headings, each cell's text, each row's badges."""

    def __init__(self) -> None:
        super().__init__()
        self.heads: list[str] = []
        self.rows: list[dict] = []
        self.inside = self.in_body = False
        self.text: list[str] | None = None
        self.badge: list[str] | None = None
        self.row: dict | None = None

    def handle_starttag(self, tag: str, attrs: list) -> None:
        classes = (dict(attrs).get("class") or "").split()
        if tag == "table":
            self.inside = "stack" in classes and not self.rows
        if not self.inside:
            return
        if tag == "tbody":
            self.in_body = True
        elif tag == "tr" and self.in_body:
            self.row = {"cells": [], "badges": []}
        elif tag in ("td", "th"):
            self.text = []
        elif tag == "span" and "badge" in classes and self.row is not None:
            kind = next((c for c in classes if c in VERDICTS), "muted")
            self.badge = [kind, ""]

    def handle_endtag(self, tag: str) -> None:
        if not self.inside:
            return
        if tag == "table":
            self.inside = self.in_body = False
        elif tag == "span" and self.badge is not None and self.row is not None:
            self.row["badges"].append((self.badge[0], " ".join(self.badge[1].split())))
            self.badge = None
        elif tag in ("td", "th") and self.text is not None:
            text = " ".join("".join(self.text).split())
            if self.row is not None:
                self.row["cells"].append(text)
            elif tag == "th":
                self.heads.append(text)
            self.text = None
        elif tag == "tr" and self.row is not None:
            if self.row["badges"]:
                self.rows.append(self.row)
            self.row = None

    def handle_data(self, data: str) -> None:
        if self.text is not None:
            self.text.append(data)
        if self.badge is not None:
            self.badge[1] += data


def record(page: str) -> list[dict]:
    """A programme's results, as its page lists them: the claim, how it came out, and the rest."""
    parser = ResultRows()
    parser.feed((SRC / f"{page}.html").read_text())
    # A table that begins with the round or the stage names its claim in the second column.
    labelled = parser.heads[:1] in (["Round"], ["Stage"])
    results = []
    for row in parser.rows:
        cells, (kind, label) = row["cells"], row["badges"][0]
        claim = f"{cells[0]}: {cells[1]}" if labelled else cells[0]
        results.append(
            {
                "verdict": VERDICTS[kind],
                "kind": kind,
                "label": label,
                "claim": claim,
                "outcome": cells[-1].removeprefix(label).strip(),
            }
        )
    return results


def number_rows(body: str) -> str:
    """Give each row of a page's table of results an id, for the research catalogue's cells to link to."""
    start = body.find('<table class="stack">')
    if start < 0:
        return body
    first, end = body.index("<tbody>", start), body.index("</table>", start)
    count = itertools.count(1)
    rows = re.sub(r"<tr>", lambda _: f'<tr id="result-{next(count)}">', body[first:end])
    return body[:first] + rows + body[end:]


def tally(page: str, results: list[dict]) -> str:
    """A programme's results counted by how they came out, in that page's words."""
    words = RECORD_WORDS | RECORD_WORDS_FOR.get(page, {})
    counts = {v: sum(r["verdict"] == v for r in results) for v in "hmqo"}
    parts = ", ".join(f"{counts[v]} {words[v]}" for v in "hmqo" if counts[v])
    return f"{len(results)} {words['noun']}: {parts}"


def fill_record(body: str) -> str:
    """The research catalogue's cells and counts, written from the programme pages' own tables."""
    totals = dict.fromkeys("hmqo", 0)
    for page in RECORD_PAGES:
        results, cells = [], []
        for source in [page] + RECORD_MORE.get(page, []):
            for i, r in enumerate(record(source), 1):
                results.append(r)
                totals[r["verdict"]] += 1
                cells.append(
                    f'<a class="c {r["verdict"]}" href="{source}.html#result-{i}" tabindex="-1"'
                    f' data-kind="{r["kind"]}" data-label="{html.escape(r["label"])}"'
                    f' data-claim="{html.escape(r["claim"])}"'
                    f' data-outcome="{html.escape(r["outcome"])}"></a>'
                )
        counted = tally(page, results)
        head, _, rest = counted.partition(":")
        body = body.replace(f"<!--strip:{page}-->", "".join(cells))
        body = body.replace(f"<!--tally:{page}-->", f"<b>{head}</b>:{rest}")
        body = body.replace(f"<!--label:{page}-->", html.escape(counted))
    for verdict, count in totals.items():
        body = body.replace(f"<!--total:{verdict}-->", str(count))
    body = body.replace("<!--total:all-->", str(sum(totals.values())))
    matrix = "".join(f'<i class="{kind}"></i>' * count for kind, count in totals.items())
    body = body.replace("<!--matrix-->", matrix)
    if "<!--" in body:
        raise ValueError("the research catalogue has a marker the builder did not fill")
    return body


def clean_links(document: str) -> str:
    """Links between pages without ".html", the form Firebase serves and does not redirect."""
    pages = "|".join(re.escape(page) for page in PAGES)

    def clean(match: re.Match) -> str:
        page, rest = match.group(1), match.group(2) or ""
        return f'href="{"./" if page == "index" else page}{rest}"'

    return re.sub(rf'href="({pages})\.html(#[^"]*)?"', clean, document)


def build(page: str, html_links: bool = False) -> str:
    title, description, section = PAGES[page]
    active = "research" if section in dict(NAV) else section
    nav = nav_links(PRIMARY, page, active, "      ")
    subnav = ""
    if section in SUBNAV:
        label = dict(NAV)[section]
        items = [(key, label if name == "Programme" else name) for key, name in SUBNAV[section]]
        links = nav_links(items, page, "", "      ")
        subnav = SUBNAV_ROW.format(label=f"{label} pages", links=links)
    body = (SRC / f"{page}.html").read_text().replace("<main class=", '<main id="main" class=', 1)
    if page in RECORD_PAGES or any(page in more for more in RECORD_MORE.values()):
        body = number_rows(body)
    if page == "prime-geometry":
        # Keep exact decimal strings even when a period exceeds 100 digits.
        geometry = OUT / "assets/prime-geometry"
        rows = []
        for filename in ("losses.csv", "losses-extension.csv", "losses-range.csv"):
            with (geometry / filename).open(newline="") as stream:
                rows.extend(csv.DictReader(stream))
        if [int(r["budget"]) for r in rows] != list(range(1, 191)):
            raise ValueError("Expected the 190 budgets in order")
        with (geometry / "survey-190.csv").open("w", newline="") as stream:
            writer = csv.DictWriter(stream, fieldnames=list(rows[0]), lineterminator="\n")
            writer.writeheader()
            writer.writerows(rows)
        survey = [[r[k] for k in ("candidates", "joint", "period", "removed")] for r in rows]
        body = body.replace("SURVEY_ROWS", html.escape(json.dumps(survey, separators=(",", ":"))))
        with (geometry / "half.csv").open(newline="") as stream:
            half = list(csv.DictReader(stream))
        if [int(r["budget"]) for r in half] != list(range(1, 703)):
            raise ValueError("Expected the 702 half-length checks in order")
        counts = [[int(r[k]) for k in ("height", "minimum_run", "candidates", "discarded")] for r in half]
        body = body.replace("HALF_ROWS", json.dumps(counts, separators=(",", ":")))
    if page == "research":
        body = fill_record(body)
    if page == "experiments":
        body = experiment_series.render(body)
    # The 404 page is served at whatever path was missed, such as /proofs/nope, so its relative
    # links must resolve from the root on Firebase. Local copies use relative links.
    missing = page == "404"
    base = '<base href="/">\n' if missing and not html_links else ""
    if missing:
        indexing = '<meta name="robots" content="noindex">'
    else:
        indexing = (
            f'<link rel="canonical" href="{url(page)}">\n'
            f'<meta property="og:url" content="{url(page)}">'
        )
    # The site caches CSS and JS for an hour. Keep the interactive figures in step
    # with the markup when readers come back to a new release.
    shell_revision = "?v=" + hashlib.sha256(
        (OUT / "assets/site.css").read_bytes() + (OUT / "assets/lib.js").read_bytes()
    ).hexdigest()[:12]
    revision = shell_revision
    # experiments.js and experiments.css already drive the embedded programme demos.
    asset_key = "experiment-series" if page == "experiments" else page
    style = OUT / "assets" / f"{asset_key}.css"
    script = OUT / "assets" / "js" / f"{asset_key}.js"
    if style.is_file() or script.is_file():
        content = b"".join(asset.read_bytes() for asset in (style, script) if asset.is_file())
        revision = "?v=" + hashlib.sha256(content).hexdigest()[:12]
    # Load the shared experiment viewer only on pages that use it.
    viewer = 'class="experiment-stage"' in body
    if viewer:
        assets = (OUT / "assets/experiments.css", OUT / "assets/js/experiments.js")
        version = hashlib.sha256(b"".join(f.read_bytes() for f in assets)).hexdigest()[:12]
    comparison = 'class="figure comparison"' in body
    if comparison:
        assets = (OUT / "assets/comparison.css", OUT / "assets/js/comparison.js")
        compare_version = hashlib.sha256(b"".join(f.read_bytes() for f in assets)).hexdigest()[:12]
    card, card_alt = CARD, CARD_ALT
    if page == "investigations":
        card = f"{ORIGIN}/assets/investigations/share.png"
        card_alt = "Corpus Lens. Who approved the £48,600 payment? A fictional investigation in 60 seconds."
    elif page == "experiment-design":
        card = f"{ORIGIN}/assets/experiment-design/seven-gauges.png"
        card_alt = "Would you trust the majority? Five gauges point left and two point right. Their sources are unknown."
    elif page == "experiments":
        card = f"{ORIGIN}/assets/experiments/series.png"
        card_alt = "The PolyLabs Experiments. Seven gauges, a missing line and a pair of waves."
    head = HEAD.format(
        title=html.escape(title if page == "index" else f"{title} · {SITE_NAME}"),
        og_title=html.escape(title),
        description=html.escape(description),
        indexing=indexing,
        card=card,
        card_alt=html.escape(card_alt),
        preloads=PRELOADS,
        shell_revision=shell_revision,
        page_style=(
            f'\n<link rel="stylesheet" href="assets/{asset_key}.css{revision}">'
            if style.is_file()
            else ""
        ) + (f'\n<link id="experiment-style" rel="stylesheet" href="assets/experiments.css?v={version}">' if viewer else "")
        + (f'\n<link rel="stylesheet" href="assets/comparison.css?v={compare_version}">' if comparison else ""),
        toggle=TOGGLE,
        structured=""
        if missing
        else f'<script type="application/ld+json">{structured(page)}</script>',
        base=base,
        mark=MARK,
        nav=nav,
        subnav=subnav,
    )
    # data.js holds lattice-lab's records, which only its own pages compute from.
    scripts = ['<script src="assets/data.js"></script>'] if section == "lattice" else []
    scripts.append(f'<script src="assets/lib.js{shell_revision}"></script>')
    if script.is_file():
        scripts.append(f'<script src="assets/js/{asset_key}.js{revision}"></script>')
    if viewer:
        scripts.append(f'<script src="assets/js/experiments.js?v={version}"></script>')
    if comparison:
        scripts.append(f'<script src="assets/js/comparison.js?v={compare_version}"></script>')
    notes = ""
    if active == "research":
        notes = f"    {FOOT_RESEARCH}\n"
        if section in FOOT_SECTION:
            notes += f"    {FOOT_SECTION[section]}\n"
    # The site is a folder of a public repository, so each page's history can be read there.
    history = (
        "" if missing else f' <a href="{HISTORY}/{page}.html">This page\'s history</a> is public.'
    )
    foot = FOOT.format(notes=notes, scripts="\n".join(scripts), history=history)
    document = head + body.rstrip() + "\n" + foot
    return document if html_links else clean_links(document)


def sitemap() -> str:
    """Every page a search engine should list, at its one address."""
    locs = "\n".join(f"  <url><loc>{url(page)}</loc></url>" for page in PAGES if page != "404")
    return (
        '<?xml version="1.0" encoding="UTF-8"?>\n'
        '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n'
        f"{locs}\n</urlset>\n"
    )


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__.strip().splitlines()[0])
    parser.add_argument(
        "--html-links",
        action="store_true",
        help='link pages as "census.html", for a host that does not serve clean URLs',
    )
    args = parser.parse_args()
    for page, (_, description, _) in PAGES.items():
        (OUT / f"{page}.html").write_text(build(page, args.html_links))
        print(f"wrote {OUT / page}.html")
        if len(description) > 160 and page != "404":
            print(f"  note: its description is {len(description)} characters; 160 are shown")
    (OUT / "sitemap.xml").write_text(sitemap())
    (OUT / "robots.txt").write_text(f"User-agent: *\nAllow: /\n\nSitemap: {ORIGIN}/sitemap.xml\n")
    print(f"wrote {OUT}/sitemap.xml and robots.txt")


if __name__ == "__main__":
    main()
