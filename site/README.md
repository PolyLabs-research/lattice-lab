# The website: polylabs-research.net

The static website in `public/` presents our products and services alongside the research
catalogue. Each research programme keeps its original address. Corpus Lens has a technical
programme at `/corpus-lens`, a fictional walkthrough at `/investigations` and a separate
research partner service at `/partner-search`. The walkthrough uses self-hosted video
with English captions and synthetic narration. Four fictional extracts illustrate the
two filters. Their counts reflect the prepared case. Demo requests use the site's
existing contact form at `/contact#investigations`. Keep private investigations out
of the site, its assets and the history of this public repository.

```
site/
  build_data.py     writes public/assets/data.js from lattice-lab's records and code
  build_pages.py    wraps each body in src/ in the shared head, header and footer, and writes
                    sitemap.xml and robots.txt; its PAGES table gives each page's title,
                    description and section. PRIMARY defines the main navigation, NAV names
                    the programmes and SUBNAV defines their additional links
  build_icons.py    draws the mark as favicon.ico, apple-touch-icon.png and assets/mark-512.png
  og-card.html      the picture a shared link shows; its head says how to render assets/og.png
  preview.py        serves public/ on this machine the way Firebase does
  check_site.py     checks the built site: links, anchors, results tables, private links
  REVIEW.md, review-state.json   the nightly review's procedure, and what it last checked
  src/*.html        the page bodies
  public/           what gets deployed
    index.html                       company home, products, 600-cell and latest findings
    products.html, investigations.html, partner-search.html, about.html, contact.html
                                     commercial services and company information
    research.html                    programme catalogue, results, experiment and methods
    lattice.html, model.html, parity.html, atlas.html, settling.html, scale-up.html,
    proofs.html, codes.html, census.html
                                     lattice-lab's section
    primes.html, tiny-alphazero.html, reckoner.html, protocell.html, microwave-background.html,
    grid-paths.html, lhc.html, research-loop.html, organisation.html, corpus-lens.html
                                     one page per programme
    prime-geometry.html              Geometry atlas and Primes, with interactive prime sums, cycle counts and proofs
    geometric-computation.html       interactive walks, memory and stopping on a cube
    golden-families.html            prime terms, exclusive divisors and proposed density law
    golden-spectrum.html            prime frequencies, interactive beats and Fibonacci examples
    geometric-ai.html               translation between networks and decoder checks
    quantum-geometry.html            cube probabilities, repeatable tests and the Bell limit
    protocell-chapter-2.html, protocell-chapter-3.html
                                     Protocell's later chapters, a second row under its page
    contact.html, 404.html
    sitemap.xml, robots.txt, favicon.ico, apple-touch-icon.png
    assets/site.css, assets/lib.js (shared maths, SHA-256, charts), assets/fonts/
    assets/js/<page>.js              each page's figures
    assets/img/                      screenshots, taken from the_organisation's docs/
    assets/og.png, assets/mark-512.png   the shared-link picture and the logo
  apps-script/      the contact form's backend (Google Apps Script)
  firebase.json     Firebase Hosting configuration
```

Until 14 November 2026 the home page was lattice-lab's; that page is now `lattice.html`, and every
other lattice-lab page kept its address.

## The design

The site is dark by default, with a light theme behind the switch in the header; the choice is
kept in the browser. `assets/site.css` holds both sets of colours at its top.

- **Two voices.** What we say is set in the text face, IBM Plex Sans. What a record says (dates,
  counts, verdicts, file names) is set in mono.
- **A verdict is a cell.** `<span class="badge ok">` draws a filled cell and its word, `bad` a
  crossed one, `gold` a half-filled one and `muted` a dotted one: held, did not hold, held with
  a caveat, open. The shapes differ as well as the colours, and the cyan and orange of the first
  two were chosen with a validator to stay apart for a red-green colour-blind reader.
- **The research catalogue is generated.** Each programme page has one table of results marked
  `class="stack"`, and each row's first badge says how it came out. `build_pages.py` draws one
  cell on the research page for each row (`RECORD_PAGES`, `record()`, `fill_record()`), counts them,
  and gives each row an id for its cell to link to. The overview and the per-programme strips
  both use the same source tables.
  `RECORD_WORDS_FOR` holds the words for a page whose table is not one of claims.
- **The research page runs the parity experiment** in the browser with `assets/js/research.js`
  and `lib.js`. The home page draws the 600-cell in `assets/js/index.js`. Both respect reduced motion.

The "Latest findings" list on the home page is written by hand, each entry with the record
it comes from. Add new entries at the top and preserve older entries.

The [Golden Spectrum note and independent checker](golden-spectrum/) cover the
reference counts, beat periods and finite comparison of two lists of close pairs.
The [follow-up](golden-spectrum/FAMILIES.md) adds a term transfer and an exclusive divisor census.
Run `python3 site/golden-spectrum/check.py` and `python3 site/golden-spectrum/families.py` from the repository root. The detector
and original series stay local. The Geometric AI programme uses the public
[research repository](https://github.com/PolyLabs-research/geometric-ai), including
its illustration in `figures/fourth-state.svg`.

## Interactive programmes

### The PolyLabs Experiments

The [collection](https://polylabs-research.net/experiments) links to public activities in
their original research pages. The catalogue in `site/experiment_series.py` separates
hands-on questions from comparisons that display saved results. Related exercises
belong under `FOLLOW_UPS`. Keep the question numbers and existing URLs stable.
The programme viewer recognises links to its labelled view buttons, including
`/geometric-ai#view-compare`. The independent collection uses `experiment-series.css`
and `experiment-series.js` to keep the programme viewer's own assets separate.

The [field guide](public/assets/experiments/field-guide.pdf) is the dated 30 December
2026 edition. Its three pages link to the original 16 activities and 10 comparisons.
The site catalogue can grow independently. The [first puzzle sheet](public/assets/experiments/seven-gauges.pdf)
leaves the last test open for discussion. Both handouts have QR codes.

For a new entry, include its first action, add a decorative diagram in
`site/series_illustrations.py` and check the destination in `site/check_series.cjs`.
The generator supplies the item list, card count and internal links. Rebuild with
`python3 site/build_pages.py` and run `python3 site/check_site.py`. With Playwright
and Chromium installed, run `node site/check_series.cjs` against the local preview
on port 8000 or supply the origin to check as the first argument. To update the
collection's share image from the three opening questions, run
`node site/render_series_card.cjs`. Set `CHROME_BIN` to use an installed browser.

### Seven gauges

The [Experiment Design challenge](https://polylabs-research.net/experiment-design) replays
the seven gauges from [Golden Spectrum Experiment Design 0.3.0](https://huggingface.co/spaces/Polylabs-research/golden-spectrum-experiment-design/tree/v0.3.0).
It has a separate address from the Golden Spectrum prime-frequency study. Its three
replies and prices come from page one of the [research note](public/assets/experiment-design/when-can-we-stop-measuring.pdf).
The fault limit is an assumption. Keep changes to it independent of the pulse history.
The site serves the challenge, PDF and share image locally. The full demo opens on request.

After rebuilding, run `node site/check_experiment_design.cjs` with the local preview
on port 8000. Pass another origin as the first argument to check a different deployment.
Run `node site/render_experiment_card.cjs` to refresh the 1200 × 630 preview from the
opening gauges. Both scripts use Playwright and Chromium. Set `CHROME_BIN` to select
an installed browser.

Geometry Atlas, Geometric AI and Protocell each have an `#experiment` and a
`#research` section. Edit the programme in `src/`. Each button names a local
demo and a panel in that document. Keep the full research record and existing
result IDs in the page so shared links still open the relevant section.

Geometry Atlas uses the explorers in `public/assets/geometry-atlas/`. The other
two demos in `public/assets/experiments/` come from the public
[Geometric AI guide](https://github.com/PolyLabs-research/geometric-ai/blob/main/docs/index.html)
and [Protocell network](https://github.com/PolyLabs-research/protocell/blob/main/docs/network.html).
Protocell uses local fonts and renders network labels as text nodes. Preserve
these changes when refreshing the demo. Check its panel
selectors, controls and full version over HTTP with `preview.py`. Refresh its
catalogue screenshot if the opening view changes.

## Research comparisons

The comparison figures in `src/` use an ordinary data table inside a disclosure.
Edit that table to update the chart. The shared renderer in `public/assets/js/comparison.js`
reads the values and labels from the table. Check the captions and the scale in
`data-max` when adding measurements. The LatticeLife glider runs locally in
`public/assets/js/lattice.js`. At generation 200 it should be back at the start on
the torus, still moving on the Klein bottle and stationary on the flat sheet.
At generation 400 it should also return on the Klein bottle.

## Prime gaps, sequences and non-integer bases

The 13 pages in `public/assets/studies/` run in the browser without a server-side calculation. They are byte-for-byte copies of the following releases.

- [Base 2.618 v1.0.0](https://github.com/PolyLabs-research/base-2618/tree/v1.0.0) supplies the six HTML files from the repository root. Keep their names together so their relative links work.
- [Golden Spectrum v0.27.0](https://github.com/tripptytrip/golden-spectrum/tree/v0.27.0) supplies the decoder, repair and geometry pages from GS14, GS15 and GS17. Each `prime-gaps/prime-*/viewer/standalone.html` uses the study folder name here, for example `prime-selection.html`.

The links appear on [Digit maps](src/digit-maps.html), [Emergent Mathematics](src/emergent-mathematics.html) and [Golden Spectrum](src/golden-spectrum.html). Run `sha256sum -c study-pages.sha256` inside `site/` to compare the hosted copies with those releases. When updating a study, verify it in the original repository and record the new tag and checksum here.

Run `node check_study_pages.cjs http://127.0.0.1:8000` with Playwright and Chromium installed and the preview running. It follows the links into each study and exercises a control at 390 and 1,240 pixels. Pass the live origin to run the same checks after deployment.

## The nightly review

Every night at about 2:40 UK time a scheduled Claude Code session checks the site against each
programme's record and, if anything has moved on, opens a pull request to bring the site up to
date. Nothing goes live until a person merges it and deploys. [REVIEW.md](REVIEW.md) is the
procedure it follows and the rules it keeps; `review-state.json` records the commit of each
repository the site was last checked against; `check_site.py` is the mechanical check every
change must pass (`python3 site/check_site.py`, after building the pages).

Primes currently has local research sources rather than a remote repository. Its separate
`local_sources` entry in `review-state.json` records the reviewed file hashes and date. The
hosted nightly review cannot read those files: it must report that gap rather than mark them
reviewed. The local-source procedure is in `REVIEW.md`.

## The other programmes' pages

The pages for Primes, Tiny AlphaZero, Reckoner, Protocell, Microwave background, the_organisation and
Corpus Lens are written by
hand from those projects' own records, and are not rebuilt from them. Each chart's numbers are in
its `assets/js/<page>.js`, with the record they come from named in a comment. Update a page when
its programme records something new, and update its tile in `src/research.html` and the
"Latest findings" list in `src/index.html`.

- Tiny AlphaZero, Reckoner and the_organisation are public, and their pages link into them on
  GitHub at `main`.
- Protocell, Microwave background and Corpus Lens are private: their pages describe them and link
  nowhere.
- Corpus Lens's rules keep its owner's documents, and anything measured on them, out of any demo.
  Its page uses only synthetic and public data, and its citation-gate demonstration runs on an
  invented page.
- None of the pages names a person, a pod, a machine's paths or an account's spend.
- Primes is based on the owner's local records. Do not invent a GitHub link for it. Its interval
  chart reads its accessible HTML table, whose values come from `primes/viz/interval-results.md`.
  The integer factorisation article has its own dated local-source entry. To regenerate its public
  timings CSV and figure, run `python3 site/build_factoring_evidence.py /path/to/factoring/accelerated`.
  Readers can recalculate the savings and intervals with the published CSV and Python script.
  The 60-bit ratio-screen note has a separate local-source entry. To rebuild its public figure,
  results JSON and downloadable timing bundle, run
  `python3 site/build_ratio_screen_evidence.py /path/to/length_sweep`.
  Add `--extension` to also build the 168-check comparison, including the two fresh samples
  of synthetic prime pairs and a standalone replay of their early recoveries and timing intervals.
  For the prime-base remainder strand, regenerate the public CSV, predictions, scores and
  reference table with `python3 site/build_prime_base_evidence.py /path/to/digit-maps`
  in an environment with NumPy.

  The 92-bit PARI follow-up uses `python3 site/build_pari92_evidence.py /path/to/midpoint92`.
  Its public ZIP contains the paired CPU clocks for the fresh recovery study, the matched
  call-order experiment and the identical-function controls. Extract the archive and run
  `python3 recalculate.py` with NumPy to check the measurements.

## Rebuilding

For geometric computation, the interactive examples follow the public
[geometric-computation release](https://github.com/PolyLabs-research/geometric-computation/tree/v0.2.0).
Run `python3 check.py` in that repository to reproduce the results. The site script computes the
cycles and memory states in the browser. The cube compares the two completions in `METHODS.md`.
The builder loads `public/assets/<page>.css` on that page when present.

[Quantum Geometry](https://github.com/PolyLabs-research/quantum-geometry) has its own page and
downloads. Run `python3 site/public/assets/quantum-geometry/quantum.py` to check the probabilities.
The matching HTML file contains the offline examples. When updating the release, compare
the page-specific CSS and JavaScript with the standalone file. The site also draws the
diagonal slice of the cube. Keep the original geometric computation downloads in place
for readers of v0.2.0. The old section links forward to the new page.

For the joint Geometry atlas and Primes note, run
`python3 site/public/assets/prime-geometry/check.py`. The standalone check reproduces the
five-pair table and compares the counting rules with direct enumeration. The browser figure
in `public/assets/js/prime-geometry.js` keeps the original walk separate from the pair-switch
example. Run `python3 site/public/assets/prime-geometry/short_returns.py` for the latter.
The two ring diagrams and the ZIP come from the
[Prime Geometry release](https://github.com/PolyLabs-research/prime-geometry/releases/tag/short-returns-2026-12-31).
Compare the ZIP with the published SHA256SUMS, extract it and run `lake build` inside
its `lean/` directory. With a local preview running, Playwright and Chromium installed,
`node site/check_prime_geometry.cjs` checks both rings against the sequences in the note.
Pass the live origin as the first argument to check the deployed page.

The same check compares both thirteen-pair walks at 1,301 with the original exchange
rule. The earlier ZIP and the spacing, partition, multiset and visit-ring figures
come from [Cycle periods](https://github.com/PolyLabs-research/prime-geometry/releases/tag/cycle-periods-2026-12-31).
The website ZIP matches the release asset byte for byte. Extract it and run
`python3 elimination_checks.py` for the general period checks. The folder
`lean/` includes the proofs and a guide to their scope.

The [growth release](https://github.com/PolyLabs-research/prime-geometry/releases/tag/growth-2026-12-31)
supplies `growth.svg` and `prime-geometry-growth.zip`. Compare the ZIP with the release
checksum. Extract it and run `python3 growth_checks.py`, then `lake build` and
`lake env leanchecker --fresh GrowthCheck` inside `lean/`. The browser test independently
reconstructs both candidate periods at all 141 widths in the six-twos chart.

The [shortest periods release](https://github.com/PolyLabs-research/prime-geometry/releases/tag/periods-2026-12-31)
supplies `periods.svg`, `losses.svg`, `losses.csv` and `prime-geometry-periods.zip`.
The build reads the exact period strings directly from the CSV. The browser check compares
the first 105 selections against that file. In the extracted ZIP run `python3 loss_checks.py` and
`python3 period_checks.py --full-nine`. In `lean/` run `lake build` and replay
`lake env leanchecker --fresh PeriodCheck` and `lake env leanchecker --fresh Visibility`.

The [odd rows and columns release](https://github.com/PolyLabs-research/prime-geometry/releases/tag/fold-2027-01-02)
supplies three diagrams and five CSVs for the direct comparison, row and column checks.
Verify `prime-geometry-fold.zip` against the published SHA256SUMS. Its SHA-256 is
`f707774eb8a5e7dd43c8a31ccfc594cb5bd347414ee725dc95653ed9527ebee9`.
Run `python3 direct_checks.py`, `python3 row_checks.py`, `python3 fold_checks.py` and
`python3 fold_odd_checks.py` from the extracted repository. See `analytic/README.md`
for the 582-result audit. The browser check compares the 32 even column weights
at each cutoff from 4 through 32 with independent divisor sums.

The [nested intervals release](https://github.com/PolyLabs-research/prime-geometry/releases/tag/nest-2027-01-02)
supplies the three figures `repeat-endpoints.svg`, `nest-class.svg`, `nest-shells.svg`
and the CSVs `repeat-endpoints.csv`, `nest-samples.csv`, `nest-costs.csv`. Verify
`prime-geometry-nest.zip` against the published SHA256SUMS. Its SHA-256 is
`b41e0dd56a1abcb4c8a0c999c934f910a6ec2abcd8bf622cc7a20ddcbd3ad1d8`.
From the extracted project run `python3 repeat_checks.py`, `python3 nest_class.py`,
`python3 nest_powers.py` and `python3 nest_checks.py`. The interactive subtotals use
the 12 rows of `nest-costs.csv`, rounded to two decimal places as percentages of
the target. Depths below the chosen cut are excluded. The 494-result Lean audit
includes the RH equivalence, with the bound itself still open.

The [endpoint release](https://github.com/PolyLabs-research/prime-geometry/releases/tag/class-2027-01-02)
supplies `class-endpoint.svg`, `class-endpoint.csv` and `prime-geometry-class.zip`.
Compare the ZIP with the release SHA256SUMS. Its SHA-256 is
`d5ee6424a117ee8d67abf2a42acc62fbf7d0c69bd42c698cb1168e770860f28f`.
From the extracted `prime-geometry` folder run `python3 class_checks.py` to
check the 13,792 rows of the scan and the signed contribution of class 17 at
both heights. The [study](https://github.com/PolyLabs-research/prime-geometry/blob/class-2027-01-02/CLASS.md#reproduce)
explains how to regenerate the CSV. The [Lean audit](https://github.com/PolyLabs-research/prime-geometry/blob/class-2027-01-02/analytic/README.md#what-a-bound-on-the-class-totals-requires)
covers 428 results. The bound on the class totals remains open.

The [half-period release](https://github.com/PolyLabs-research/prime-geometry/releases/tag/common-2027-01-02)
supplies `upper-pairs.svg`, `common-shifts.svg`, `upper-examples.csv`, `upper-spans.csv`,
`common-half.csv`, `common-trace.csv` and `prime-geometry-common.zip`. Match the
ZIP to the release SHA256SUMS. The 36 rows of `common-half.csv` contain 18
signed classes for each square root. The starting contribution is minus half
the sum of the small and large parts, in billionths. The [research note](https://github.com/PolyLabs-research/prime-geometry/blob/common-2027-01-02/COMMON.md)
explains the separate trace of 8,192 shifts and the [Lean audit](https://github.com/PolyLabs-research/prime-geometry/blob/common-2027-01-02/analytic/README.md)
covers 401 results.

The [first reversal release](https://github.com/PolyLabs-research/prime-geometry/releases/tag/reversal-2027-01-02)
supplies the front interval, mixed sum and reversal diagrams, four CSV files and
`prime-geometry-reversal.zip`. Check the ZIP against the release checksum.
The [scan guide](https://github.com/PolyLabs-research/prime-geometry/blob/reversal-2027-01-02/MIX.md#reproduce-the-examples)
explains the two sets of 4,097 values in `mix-trace.csv`. These are integer
enclosures in billionths. The [boundary scan](https://github.com/PolyLabs-research/prime-geometry/blob/reversal-2027-01-02/REVERSAL.md#reproduce)
measures the last step separately. That audit covered 352 results. See the
[proof guide](https://github.com/PolyLabs-research/prime-geometry/blob/reversal-2027-01-02/analytic/README.md).

The [smaller intervals release](https://github.com/PolyLabs-research/prime-geometry/releases/tag/shift-2027-01-01)
supplies `combined-cut.svg`, `shift-window.svg`, `shift-first-band.svg`,
`combined-scan.csv`, `shift-examples.csv` and `prime-geometry-shift.zip`.
Check the ZIP against the release checksum. The [combined cost guide](https://github.com/PolyLabs-research/prime-geometry/blob/shift-2027-01-01/COMBINED.md#reproduce)
reuses the scans through 131,072. The [smaller rows guide](https://github.com/PolyLabs-research/prime-geometry/blob/shift-2027-01-01/SHIFT.md#reproduce)
covers 19 groups at six selected heights and both diagrams of the move.
Follow the [proof map](https://github.com/PolyLabs-research/prime-geometry/blob/shift-2027-01-01/analytic/README.md#moving-early-groups-to-smaller-rows)
to replay the 270-result Lean audit.

The [stretch study](https://github.com/PolyLabs-research/prime-geometry/releases/tag/stretches-2027-01-01)
supplies `stretch-pairs.svg`, `stretch-total.svg`, the peak and exception CSVs
and `prime-geometry-stretches.zip`. Check the archive against the release checksum.
The [reproduction guide](https://github.com/PolyLabs-research/prime-geometry/blob/stretches-2027-01-01/STRETCHES.md#reproduce-and-verify)
covers both scan ranges through 131,072 and links to the 194-result Lean audit.
The browser check reconstructs all 677 heights at which the complete group
starting at 210 occurs. It compares separate and paired costs at each height
with independent sums over the bands and checks both diagrams.

The [neighbouring intervals release](https://github.com/PolyLabs-research/prime-geometry/releases/tag/neighbours-2027-01-01)
supplies `interval-overlap.svg`, `interval-window.svg`, `neighbour-peak.svg`,
`neighbour-signs.svg`, the three `neighbour-*.csv` tables and
`prime-geometry-neighbours.zip`. Check the ZIP against the release checksum.
Follow the [proof map](https://github.com/PolyLabs-research/prime-geometry/blob/neighbours-2027-01-01/analytic/README.md)
to audit the 172 results in the analytic package. From the extracted project root,
`python3 interval_overlap.py` checks the overlap formulas. The
[scan instructions](https://github.com/PolyLabs-research/prime-geometry/blob/neighbours-2027-01-01/NEIGHBOURS.md#reproduce-the-scan)
reproduce the separate check of 445,620 complete groups. The individual
estimate remains open beyond the finite scan.

The [first-pair release](https://github.com/PolyLabs-research/prime-geometry/releases/tag/first-pair-2027-01-01)
supplies the nine interval, staircase and reading diagrams, the first-pair and
dyadic-blocks CSV files and the full study ZIP. See the [proof map](https://github.com/PolyLabs-research/prime-geometry/blob/first-pair-2027-01-01/analytic/README.md)
for the 106-result audit and the [scan instructions](https://github.com/PolyLabs-research/prime-geometry/blob/first-pair-2027-01-01/FIRST-PAIR.md#reproduce-the-results)
for the separate finite checks. The calculator displays the actual primes at
square roots 2 through 100 with either left weight. Only double weight is
used in the RH equivalence. The [reading profiles](https://github.com/PolyLabs-research/prime-geometry/blob/first-pair-2027-01-01/HEIGHTS.md) are checked
in the separate Lean package under lean/.

The [two raises and two repeats release](https://github.com/PolyLabs-research/prime-geometry/releases/tag/paired-2027-01-01)
supplies `paired.svg`, `paired-widths.txt` and `prime-geometry-paired.zip`.
From the extracted folder run `python3 paired_figure.py` to check the five readings at 230,
`python3 paired_example.py` for the prime tests and `python3 paired_checks.py --jobs 6` for the
2,186 winning splits. In `lean/` run `lake build` and `lake env leanchecker --fresh Paired`,
then repeat the check for PairedOffsets, PairedSharp and PairedExample separately.
The [large-height argument](https://github.com/PolyLabs-research/prime-geometry/blob/paired-2027-01-01/PAIRED.md)
contains further estimates outside Lean.

The [two raises and one repeat release](https://github.com/PolyLabs-research/prime-geometry/releases/tag/double-2027-01-01)
supplies `double.svg`, `double-widths.txt` and `prime-geometry-double.zip`. Run
`python3 double_checks.py --example` for the 100 splits at 252 twos and `python3 double_checks.py --jobs 4`
for all 634 winning splits and 33,228,306 rival comparisons. Inside `lean/` run `lake build`,
`lake env leanchecker --fresh DoubleRaise` and `lake env leanchecker --fresh DoubleExample`.
These verify the four square centres and the comparison of 100 splits. The
[large-height argument](https://github.com/PolyLabs-research/prime-geometry/blob/double-2027-01-01/DOUBLE.md)
includes estimates outside Lean.

The [one raise and one repeat release](https://github.com/PolyLabs-research/prime-geometry/releases/tag/mixed-2027-01-01)
supplies `mixed.svg`, `mixed-widths.txt` and `prime-geometry-mixed.zip`. Extract the ZIP and run
`python3 mixed_checks.py --example` for the equal split at 189 twos. Run `python3 mixed_checks.py`
to include the geometry through height 18 and the 6,182,650 comparisons for 123 splits at six
additional budgets. Inside `lean/` run `lake build`, `lake env leanchecker --fresh Mixed` and
`lake env leanchecker --fresh MixedExample`. These check the square identities and a comparison
of 17 splits at 189. The [general argument](https://github.com/PolyLabs-research/prime-geometry/blob/mixed-2027-01-01/MIXED.md)
uses estimates outside Lean.

The [winning partitions release](https://github.com/PolyLabs-research/prime-geometry/releases/tag/centres-2027-01-01)
supplies `prime-geometry-centres.zip`. Extract it and run `python3 winning_checks.py --example 26 19`
for the partition shown at 26 twos. Run `python3 winning_checks.py --jobs 4` for all 113,209
leading candidates and `python3 centre_checks.py` for the comparisons within each group.
In `lean/` run `lake build`, then `lake env leanchecker --fresh CentrePrice`. Repeat the
second command with `FirstCutoff`, `Cutoff`, `Sparse`, `ThreeTypes`, `FiveTypes` and `TypeBudget`.
The [proof guide](https://github.com/PolyLabs-research/prime-geometry/blob/centres-2027-01-01/lean/README.md)
distinguishes these checks from the written arguments and the finite searches.

The [half-length release](https://github.com/PolyLabs-research/prime-geometry/releases/tag/half-2027-01-01)
adds three diagrams, `half.csv`, `displaced.csv` and `prime-geometry-half.zip`.
The new selector uses the 702 combined-period checks. The 190 winning periods
remain separate. Replay the package with `python3 half_checks.py --full --jobs 4`,
`python3 displaced_checks.py` and `python3 displaced_survey.py --jobs 4`.
From `lean/` run `lake build`, `lake env leanchecker --fresh DisplacedExample`
and `lake env leanchecker --fresh HalfLength`.

The [overlap release](https://github.com/PolyLabs-research/prime-geometry/releases/tag/range-2026-12-31)
adds `band.svg`, `core.svg`, `overlap.svg`, `range.svg`, `losses-extension.csv`,
`losses-range.csv` and `prime-geometry-range.zip`. The site builder merges the three tables into
`survey-190.csv`. The browser test checks both exact periods and overlap at all 190 budgets.
Extract the ZIP and run `python3 range_checks.py --jobs 4` and `python3 overlap_checks.py`.
In `lean/` run `lake build`, `lake env leanchecker --fresh OverlapBounds` and
`lake env leanchecker --fresh TwoPositions`.

The [repeating formulas release](https://github.com/PolyLabs-research/prime-geometry/releases/tag/quasi-2026-12-31)
supplies `quasi.svg` and `prime-geometry-quasi.zip`. Verify the checksum, extract the archive
and run `python3 quasi_checks.py`. In `lean/` run `lake build` and `lake env leanchecker --fresh QuasiCheck`.
The browser test checks all 2,200 slider positions against the independent visit recurrence.

```bash
uv run --no-sync python site/build_data.py     # after new records, pilots or proofs
uv run --no-sync python site/build_pages.py    # after editing site/src/ or the header/footer
```

Then commit `site/public/` and deploy. `build_data.py` reads only this repository. The state of
the m = 37 question on the site (the lattice page's card, the fourth pilot's row on the model page
and its account on the atlas page) is the `PILOT37` dictionary in `build_data.py`, edited by
hand. The rest of the m = 37 section, on the seventh pilot and rule 4850, is in
`src/atlas.html`.

Before deploying, check the pages locally:

```bash
python3 site/preview.py     # then open the address it prints
```

It prints two addresses: `http://localhost:8000` for a browser on the same machine, and the
machine's own address for a browser on another one. Over SSH the browser is on another machine,
where `localhost` would mean that machine and not this one.

`preview.py` serves `/census` from `census.html` and redirects `/census.html` to it, as Firebase's
`cleanUrls` does. The pages link to each other in that short form, so plain
`python3 -m http.server` would not follow the links.

## What search engines read

`build_pages.py` writes all of it, from the `PAGES` table:

- **A title and a description for each page.** The title names the subject in the words someone
  would search for, and the site's name follows it. A description over about 160 characters is
  cut off in a search result, and the builder says so when one is.
- **One address for each page.** Each page names its own address (`rel="canonical"`), without
  `.html`, and the links between pages use the same form, so no link goes through a redirect.
  Bodies in `src/` still write `census.html`; the builder shortens them, and `pageHref` in
  `lib.js` does the same for a link a script builds.
- **`sitemap.xml` and `robots.txt`**, listing every page but the 404 page.
- **What a shared link shows:** the Open Graph and Twitter tags, with `assets/og.png` as the
  picture. To change the picture, edit `og-card.html` and render it as its head says.
- **Structured data** (schema.org, as JSON-LD): the organisation and the site on the home page,
  and on every other page what the page is and its trail from the home page.

After the first deploy with these, add the site in
[Google Search Console](https://search.google.com/search-console) (a DNS TXT record at GoDaddy
proves the domain is yours) and give it `https://polylabs-research.net/sitemap.xml`. Bing's
Webmaster Tools can import the site from there.

A page's charts are drawn at the width of their box, and a table marked `class="stack"` becomes
a list of blocks on a phone. When adding a chart, give its box the class `fit`, draw it with
`chartWidth`, and give it a table of its numbers with `numbersTable` (all in `lib.js`). The
site's green and red are close to each other for a red-green colour-blind reader, so a chart
never tells two things apart by those colours alone: it uses a shape, a dash or a label as well.

lattice-lab is public, and the site links into it on GitHub at `main`: the footer on every page,
the lattice page, the model page's ledger and pilot table, the proofs page's library and the codes
page's sources. Moving or renaming a linked file on `main` breaks its link, so search `site/src/`
and `build_pages.py` for its path first. Kepler and LatticeLife are public and are linked too.

## The contact form

The contact form sends only over HTTPS on `polylabs-research.net` or `www.polylabs-research.net`.
All other hosts and local files show a test button. The link `contact.html#partner-search`
selects the free scope check. The selected topic goes at the start of the message body so
the existing delivery script can handle it without changes.

`contact.html` posts its form to a Google Apps Script web app, `apps-script/Code.gs`, which
emails each message to contact@polylabs-research.net with Reply-To set to the sender. It runs in
the Google Workspace account, not in the Cloud project, and costs nothing. It ignores forms with
the hidden `website` field filled in or sent within 3 seconds of the page opening, and sends at
most 30 emails an hour.

To set it up, or after changing `Code.gs`:

1. Signed in as contact@polylabs-research.net, open https://script.google.com, make a new
   project, and paste in `Code.gs` (replacing what is there).
2. **Deploy**, then **New deployment**, type **Web app**: execute as **Me**, access **Anyone**.
   Authorise it to send email as you.
3. Put the web app's address (`https://script.google.com/macros/s/…/exec`) in the form's
   `data-endpoint` in `src/contact.html`, rebuild the pages and deploy.

After a later change to `Code.gs`, use **Manage deployments** and edit the existing deployment
to a new version, so the address stays the same.

## Deploying on Google Cloud

### In use: Firebase Hosting

Firebase Hosting is Google Cloud's static hosting. It serves from a global CDN, issues the TLS
certificate for a custom domain itself, and is free at this site's size.

The site is hosted in the Google Cloud project `polylabs-512110` (billed to the Poly-Labs
account, which has a GBP 5 budget alert on this project). Its default address is
`https://polylabs-512110.web.app`. `site/.firebaserc` names the project, so no `--project` flag
is needed.

Deploy from `site/`, where `firebase.json` is:

```bash
npm install -g firebase-tools     # once
cd site
firebase hosting:channel:deploy preview --expires 1d   # optional: a private preview URL first
firebase deploy --only hosting
```

The CLI signs in with `firebase login`, or uses gcloud's application-default credentials if
`GOOGLE_CLOUD_QUOTA_PROJECT=polylabs-512110` is set. Earlier versions stay in the console's
release history, and one click rolls back.

The fonts (IBM Plex Sans, IBM Plex Mono, and STIX Two Text for formulas) are served from
`public/assets/fonts/`, not Google
Fonts, so a visit makes no third-party requests. The one exception is sending the contact form,
which posts to Google Apps Script.

#### The domain

`polylabs-research.net` and `www.polylabs-research.net` (a redirect to the bare domain) are
registered on the Firebase site. Their DNS is at GoDaddy: **My Products**, then **Domains**,
then **polylabs-research.net**, then **DNS**. The records Firebase needs:

| Type  | Name  | Value                          |
|-------|-------|--------------------------------|
| A     | `@`   | `199.36.158.100`               |
| TXT   | `@`   | `hosting-site=polylabs-512110` |
| CNAME | `www` | `polylabs-512110.web.app`      |

GoDaddy's two parked **A** records for `@` must be deleted, and its default `www` CNAME (to
`@`) replaced. Firebase then issues the certificate by itself, and the console's Hosting page
shows each domain as **Connected**.

### Alternative: a Cloud Storage bucket behind a load balancer

This route uses only core Google Cloud services. It costs more, about USD 18 a month for the
load balancer's forwarding rule, and needs more setup.

```bash
PROJECT=YOUR_PROJECT_ID
BUCKET=polylabs-research-site
gcloud config set project $PROJECT

gcloud storage buckets create gs://$BUCKET --location=US --uniform-bucket-level-access
gcloud storage buckets update gs://$BUCKET --web-main-page-suffix=index.html --web-error-page=404.html
gcloud storage buckets add-iam-policy-binding gs://$BUCKET --member=allUsers --role=roles/storage.objectViewer
gcloud storage rsync site/public gs://$BUCKET --recursive --delete-unmatched-destination-objects

gcloud compute backend-buckets create site-backend --gcs-bucket-name=$BUCKET --enable-cdn
gcloud compute url-maps create site-map --default-backend-bucket=site-backend
gcloud compute ssl-certificates create site-cert --global \
  --domains=polylabs-research.net,www.polylabs-research.net
gcloud compute target-https-proxies create site-proxy --url-map=site-map --ssl-certificates=site-cert
gcloud compute addresses create site-ip --global
gcloud compute forwarding-rules create site-https --global --target-https-proxy=site-proxy \
  --address=site-ip --ports=443
gcloud compute addresses describe site-ip --global --format='value(address)'   # the IP for DNS
```

In GoDaddy's DNS, point an **A** record for `@` and one for `www` at that IP. The certificate
becomes active once DNS resolves, which can take up to an hour or so. Plain `http://` needs a
second forwarding rule on port 80 with a redirect; Firebase does this by itself.

The bucket serves pages at their `.html` names, so build the pages for it with
`python site/build_pages.py --html-links`, which keeps `.html` on the links between pages. Each
page's canonical address, and the sitemap, would still name the short form, so change `url()` in
`build_pages.py` as well if the site ever moves to this route.
