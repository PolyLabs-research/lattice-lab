# How many qubits does error correction cost?

A code can save physical qubits and still be expensive to use. This study compares the number
of qubits needed to protect one logical qubit, the chance of a failure and the time taken by
the decoder to decide how to correct an error. It covers four code families under two noise
models, with simulations from 25–26 December 2026.

At a **0.5% circuit error probability** over 12 cycles, the gross code used **24 physical qubits
per logical qubit** and the size-eight toric code used **128**. Their estimated failure rates
were close, 0.00144 and 0.00145 per cycle per logical qubit. The gross code took about 1.7 seconds
to decode per shot on the test machine. The toric code took about 0.00007 seconds.
The [tables](summary.txt) compare individual codes and show how the choice of metric changes the result.

For the larger codes, 77 and 82 failures in two sets of 4,000 shots do **not** establish a winner.
The later gate-order searches give upper bounds on the number of faults needed to cause a logical
error. The best new candidates still need noise simulations.

**Evidence.** Seven locally recorded prediction files contain 28 scored guesses. Twenty-one
held, seven failed and four separate checks of derived results held. [See the failures](#what-failed-and-why)
and [replay the evidence](#to-run-it-again). This AI-assisted study awaits independent review.
The stored hashes verify file contents. The times in the local log have no independent timestamp.

## The question

Which known way of storing qubits loses the fewest of them for the qubits it spends? Three costs are
measured side by side, for four families of code, with one simulator and one way of counting:

- **how often a stored qubit is lost**, at a given level of noise;
- **how many qubits it takes** to store one;
- **how long it takes to work out a correction.**

| Family | What it is | Example | Qubits per stored qubit | Decoder |
|---|---|---|---|---|
| toric | the plain surface code on a torus | [[288,2,12]] | 16 to 400 | matching |
| hyperbolic | the plain surface code on a closed hyperbolic surface ([surface codes](../surface-codes/)) | [[7440,746,12]] | 6 to 10 | matching |
| bicycle | two-polynomial codes on a torus: the published ones and the census's finds | [[144,12,12]], the "gross" code | 6 to 32 | BP-OSD |
| two-block | the same construction on a hyperbolic surface's symmetry group ([two-block codes](../surface-two-block/)) | [[384,14,16]] | 27 to 34 | BP-OSD |

## Stage 1: simple noise

**Simple noise.** Every qubit suffers a bit flip with probability p and, independently, a phase flip with
probability p. The checks are read perfectly. A block fails when, after the decoder's correction, any
stored qubit has been changed.

**The rate per stored qubit** is 1 - (1 - P)^(1/k) for a block that stores k qubits and fails with
probability P. It is the usual count: a failed block counts once, however many of its stored qubits it
lost. The stricter count, the share of stored qubits corrupted, is measured too (finding 3).

**Decoders.** Matching (PyMatching) for the two surface-code families. BP-OSD (the `ldpc` package:
min-sum, 100 iterations, combination sweep of order 10, the better of two scaling factors) for the other
two. RUN-PLAN.md fixes the settings, shots and seeds.

**Tools.** `catalogue.py` builds 28 codes and their stored-qubit operators (116 tests). `capacity.py` is
the simulator; it was checked against published figures and against an independent sampler and failure
test of mine (VALIDATION.md). Predictions were sealed with `loop/loop.py` before each run and marked from
the runs' output.

### What was found

Table A of `summary.txt` has every code at every noise level. The figures below are rates per stored qubit.

**1. Codes of the census's kind store a qubit for about a twelfth of the plain code's qubits.** The gross
code [[144,12,12]] spends 12 qubits per stored qubit. The plain torus code that does as well is the one
of side 12, at 144, at 2%, 3% and 4% noise; at 5% it takes side 16, at 256 (sealed G3: 21 times). The
larger codes go further: at 3% noise [[384,12,24]] and [[360,12,24]], at 30 to 32 qubits per stored
qubit, lose about 3 to 7 in ten million, which the torus code reaches only at side 20, at 400.

| Code | Qubits per stored qubit | p = 2% | p = 3% | p = 5% |
|---|---|---|---|---|
| toric, side 12 | 144 | 7.4e-6 | 1.2e-4 | 5.0e-3 |
| toric, side 20 | 400 | below 4e-7 | 8.1e-7 * | - |
| gross code [[144,12,12]] | 12 | 1.4e-5 | 1.8e-4 | 4.6e-3 |
| [[384,12,24]] (census) | 32 | below 3e-7 | 2.9e-7 * | 3.2e-4 |
| hyperbolic [[7440,746,12]] | 10.0 | 1.3e-5 | 3.3e-4 | all blocks fail |

\* fewer than 20 failed blocks.

**2. More distance does buy fewer failures, and the census's best find leads the published codes, narrowly.**
At 5% noise [[384,12,24]] fails 14 times less often than the gross code (sealed G2). At 6% it fails 0.73
times as often as the best published code, [[360,12,24]] (sealed G6; the bar was 0.8 and sampling noise
is about 7%, so this is a lead, not a gap). At 5% the two are level.

**3. How failures are counted changes the saving by more than a factor of two.** A failed block loses
about half of what it stores: 6.0 of the gross code's 12 qubits, 1.06 of the toric code's 2. Counting the
share of stored qubits corrupted, the gross code at 4% noise is matched by the toric code of side 8, a
saving of 5.3 times, where the usual count gives 12 (sealed G9). Which count is right depends on the use:
if one lost qubit ruins the computation, the usual count; if qubits are used one at a time, the stricter.

**4. The hyperbolic surface stores cheaply and decodes fast, but only for clean qubits.** Counted in whole
blocks its sizes cross at 2.75% noise, the torus's at 10.6% (sealed G10; published: about 2.5% and
10.3%). Below that, it gets better with size at a fixed 10 qubits per stored qubit: at 1% noise 1.1e-5,
2.3e-6 and 7.4e-8 for 660, 1,800 and 7,440 qubits. At 2% the largest has the gross code's rate for fewer
qubits, with the fast decoder (a look, not a sealed result). Against that: it is one block of 7,440
qubits; a failed block of the 1,800-qubit code loses 15 to 60 of its 182 stored qubits at once; and
simple noise is its kindest case.

**5. The code on the hyperbolic surface's symmetries is the torus code's equal at 5% noise, and falls
behind below it.** [[384,14,16]] and [[384,12,24]] fail equally often per stored qubit at 5% (ratio 0.98;
1.23 by an independent check; I had guessed at least 2, sealed G4, failed). At 4% the ratio is 1.74
(sealed G8). At 3% neither fails often enough to count. The shorter distance tells as the noise falls,
which is where a real machine works, so the earlier answer stands: the torus's codes are the better ones.

**6. The efficient codes pay in decoding time.** Working out one correction for the gross code takes 21.5
times as long as for a toric code of the same distance (sealed G5: BP-OSD against matching, one machine,
interleaved). Per stored qubit the gap is 3.6 times, since the gross code's block holds 12 and the
toric code's 2. The hyperbolic surface
code is the cheapest to decode per stored qubit (table F of `summary.txt`; rough, timed on two machines).

## Stage 2: circuit noise

**The noise.** Every gate, every wait, every preparation and every reading goes wrong with probability
0.5% (the model of Bravyi and others; `circuit_bb.py` and `circuit_surface.py`, checked in
CIRCUIT-REVIEW.md). Every code is run for 12 cycles and a shot fails when anything stored is changed. The
rate is per cycle and per stored qubit. Qubits per stored qubit count one helper qubit for each check.
The bicycle and two-block codes are decoded by the paper's BP-OSD, the surface codes by matching.
`circuit-predictions.md` fixes the rest.

| Code | Qubits per stored qubit | Failed blocks | Rate | A toric code as good needs | Saving | Decoding, seconds a shot |
|---|---|---|---|---|---|---|
| gross [[144,12,12]] | 24 | 1,123 of 6,000 | 1.44e-3 | 129 (side 8.0) | 5.4 | 1.7 |
| [[288,12,18]] | 48 | 158 of 4,000 | 2.81e-4 | 305 (side 12.3) | 6.3 | 5.3 |
| two-block [[384,14,16]] | 54.9 | 107 of 4,000 | 1.62e-4 | 385 (side 13.9) | 7.0 | 13.8 |
| [[294,10,20]] (census) | 58.8 | 147 of 4,000 | 3.13e-4 | 290 (side 12.0) | 4.9 | 5.6 |
| [[360,12,24]] | 60 | 82 of 4,000 | 1.45e-4 | 403 (side 14.2) | 6.7 | 10.0 |
| [[310,10,22]] (census) | 62 | 133 of 4,000 | 2.83e-4 | 304 (side 12.3) | 4.9 | 6.2 |
| [[384,12,24]] (census) | 64 | 77 of 4,000 | 1.36e-4 | 413 (side 14.4) | 6.4 | 12.5 |
| toric, side 8 | 128 | 34,580 of 2,000,000 | 1.45e-3 | | | 0.00007 |
| toric, side 12 | 288 | 7,610 of 2,000,000 | 3.18e-4 | | | 0.00016 |
| toric, side 16 | 512 | 1,807 of 2,000,000 | 7.54e-5 | | | 0.00029 |
| hyperbolic [[1800,182,10]] | 18.8 | 37,716 of 40,000 | nearly every block fails | | | 0.005 |

"A toric code as good" is read between the sizes that were run (table G of `summary.txt`). A rate from
100 failed blocks is good to about one part in ten.

**7. The saving over the plain code survives noisy circuits, at about half its size.** The gross code
does what a toric code of side 8 does, at 24 qubits per stored qubit against 128: 5.4 times. The sealed
procedure, which takes the next size that is at least as good, gives 8.3 (H4, held; side 8 misses by 1%).
Every code of the two families saves between 4.9 and 7.0 times.

**8. Distance still pays.** [[384,12,24]] fails a tenth as often per cycle and stored qubit as the gross
code (H1, held).

**9. No large code stands out.** The census's [[384,12,24]] against the best published code,
[[360,12,24]]: 0.94, give or take 0.15 (H2, failed: I had guessed under 0.8). The code on the hyperbolic
surface's symmetries against the torus's: 1.19 times worse, give or take 0.18 (H3, failed: I had guessed
at least 1.5). And the census's [[294,10,20]] and [[310,10,22]] fail as often as the published
[[288,12,18]], which costs fewer qubits. All were run with the order of gates the paper chose for its own
codes; for the others it is one of 36 that work, and the best is not known.

**10. The larger hyperbolic surface code failed in 37,716 of 40,000 shots.** It fails 1.7 times as often
per cycle as the smaller, where on the torus the larger fails a fifth as often (H5, held).

**11. The decoding gap is four orders of magnitude.** One shot of the gross code takes 1.7 seconds to
decode, one of the toric code of side 12 takes 0.16 thousandths of a second: 10,900 times (H6, held).
A machine needs its corrections as fast as it reads its checks; this decoder is far from that.

## Stage 3: the order of the gates

**The question.** Under circuit noise the census's codes did no better than the published ones (finding
9). A circuit's faults can undercut a code: one fault in the middle of reading a check flips two or three
qubits at once, so fewer faults than the code's distance can change what is stored. How far depends on the
order in which a check's six qubits are visited. Every run above used one order. The paper's circuit
allows 36 for each code, by renaming the code's terms (`orders.py`). Is one of them better?

**The measure** is the size of the smallest set of faults found that trips no detector and changes
something stored, in a one-cycle experiment: an upper limit on the circuit's distance. It is searched two
ways and the smaller taken: by shrinking the code's own smallest operators with the decoder, and by the
paper's hunt from nothing. The orders with the highest bounds were searched a second time, harder.

| Code | The order used so far | Over the 36 orders | Best order's gain |
|---|---|---|---|
| gross [[144,12,12]] | 10 | 8 to 11 | +1 (three orders) |
| [[288,12,18]] | 18 | 16 to 18 | 0 |
| [[294,10,20]] (census) | 18 | 16 to 19, after the second search | +1 (one order, within the search's wobble) |
| [[310,10,22]] (census) | 18 | 17 to 19 | +1 (three orders) |
| [[360,12,24]] | 21 | 18 to 21 | 0 |
| [[384,12,24]] (census) | 21 | 16 to 21 | 0 |
| two-block [[384,14,16]] | 13 | 12 to 13 | 0 |

**12. Another order does not lift the census's codes.** No order of [[384,12,24]] is bounded above 21,
where the order used so far already is (P2, failed: I had guessed a gain of at least 2). For every large
code the order used so far is at or within one of the best of the 36.

**13. The bounds line up with how the torus codes failed in stage 2.** The best bounds are 21 for
[[384,12,24]] and [[360,12,24]], which failed alike, and 19 for [[294,10,20]] and [[310,10,22]], which
failed like [[288,12,18]] at 18. So the census's two mid-sized codes lose their extra distance to the
circuit: their 20 and 22 come down to 19 at best. The two-block code does not fit: bounded at 13, it
failed like the codes at 21. At 0.5% noise the smallest fault set is not all that sets the rate.

**14. The order matters most for the small code, and the paper's is not the best for it.** The gross
code's 36 orders run from 8 to 11; the paper's gives 10, three others 11 (P1, failed). This was already
in print: Cheng, Guo and Pan (arXiv:2611.08247, November 2026) certify exactly 10 for the standard order
and 11 for the best seven-step one. The search here found the same two numbers without knowing them.

**15. Swapping the two polynomials raises the search bound for the census’s best code.**
Grouped by which two terms a single fault flips together, the scan's table is almost wholly explained,
and a count predicts it: an operator's size less the most disjoint pairs of its qubits one fault-step
apart (bit flips: the scan's usual bound in 16 of 18 groups, with no circuit search). The same count for
pairs of B terms, which no order of the scan uses, promised 23 for [[384,12,24]]. With the roles of A and
B swapped the search gives 22 for both kinds of error, against 21 for the catalogue's order in the same
run (`swap-predictions.md`, both guesses held; `swap_check.py`).

**16. The count holds up, and it re-ranks the census.** Tested on 12 codes and all six pairs each (three
of A terms, three of B terms through the swapped circuit): every one of the 72 counted fault sets is a
real one in the circuit's error model (D4); the search found nothing smaller in 79% of the 53 groups not
searched before, against 41% for a scrambled control (R1), and never more than 1 smaller (R2); the count
picks the best pair for 9 of 12 codes (R3). All four lines held (`rule-predictions.md`, `hooks.py`).
For 222 of the 510 frontier codes of 100 qubits or more, the best pair gives a bound equal to the
code distance. For the others it falls 1 to 3 short. A poor pair can lower it by 11 (`hook-filter.txt`,
exploratory). By
k x kept^2 / n the published [[360,12,24]] (kept 21) falls from first to tenth, behind the census's
[[384,12,24]] (kept 23), [[372,10,24]] on the 2 x 93 torus (kept 24) and [[378,12,22]] on 7 x 27 (kept
22). How a code is written matters: the same parameters on another torus can keep 2 fewer.

**17. A longer search still gives high upper bounds for the top three candidates.** For both kinds of error, by the same search
that bounds the published [[360,12,24]] at 21: the census's [[372,10,24]] on the 2 x 93 torus is bounded
at 24, its whole distance; [[384,12,24]] on 12 x 16 at 23; [[378,12,22]] on 7 x 27 at 21
(`candidates-predictions.md`, all three held). These three candidate circuits have yet to be tested under noise.

**The search's blind spot.** The same paper certifies [[288,12,18]] at 16 with its standard order over 18
cycles. The search here says 18, at one cycle and at two. So its bounds can be 2 too high, and the table
above is a set of upper limits: right where it can be checked on the small code, too high on the one
large code that can be checked.

## What failed, and why

- **P2** (some order lifts [[384,12,24]] by at least 2): a wrong picture. None of the 36 does.
- **P1** (no order beats the paper's for the gross code): a wrong picture, and already answered in print.
- **P4** (the census's codes gain more than the published ones): the test could not tell the gain from
  the search's own wobble. Nothing follows from it.
- **H2** (a census code beats every published one under circuit noise): not settled. 77 and 82 failed
  blocks of 4,000 cannot separate two codes; two halves of one code differ by more.
- **H3** (the hyperbolic-symmetry code is at least 1.5 times worse under circuit noise): a wrong picture.
  The gap measured is 1.19.
- **G1** (hyperbolic sizes cross at or below 4.5%): badly put. The rate per stored qubit divides out the
  number stored, which grows with the surface, so the larger code is better at every noise level tried
  and nothing crosses. In whole blocks the claim holds (G10).
- **G4** (the hyperbolic-symmetry code fails at least twice as often at 5%): a wrong picture. At 5% noise
  these codes' failures are not set by their distances. Its follow-up is G8.

## The board (loop.py, unedited)

```
Studies: 7. Guesses scored: 28, held 21 (75%).
Brier 0.189 (0.25 = coin at 50%). Reliability by stated p:
  p=55: 6 of 8 held (75%)
  p=65: 4 of 7 held (57%)
  p=75: 5 of 6 held (83%)
  p=85: 5 of 6 held (83%)
  p=95: 1 of 1 held (100%)
Held guesses that are findings (new: open): 10; checks of known or implied results: 11.
Stakes of scored guesses: {'amend': 18, 'drop': 10}. Failures by cause: {'unknown': 1, 'world': 4, 'design': 2}.
Tests that could not tell chance from the claim (not severe): 1: orders/P4.
Derived lines: 4 checked, 0 failed. (No rate: these check code and transcription.)
Looks: 19 recorded, 8 promoted to new ids.
Calibration review: not due (28 scored, next at 40).
```

Eleven of the twenty-one held guesses check results that were known or implied. The ten findings are G6,
P3, Q1, Q2, R1 to R3 and C1 to C3. `loop/REVIEWS.md` has the review that twenty scored guesses call for.

## What this does not show

- **Circuit noise at one level only.** 0.5% is close to these codes' edge (about 0.7%) and five times the
  0.1% that machines aim for. Lower down the codes with more distance should pull further ahead, but there
  they fail too rarely to count.
- **12 cycles for every code**, where the paper runs as many cycles as the code's distance. Only the
  gross code's rate can be set beside the paper's: it is 1.10 times the paper's curve.
- **4,000 shots.** Enough to see a factor of two, not a fifth.
- **The best decoder.** BP-OSD is not the most accurate or the fastest known for the bicycle codes.
- **The best order of gates** for any code but the paper's own.
- **Realistic noise under simple noise.** Stage 1's sealed lines are at 4% to 6%; at 1% to 3% several
  cells rest on fewer than 20 failures or on none.
- **Wiring.** A torus code needs neighbours only. The bicycle codes need a few long connections, and the
  hyperbolic codes need many.
- **The surface codes' two kinds of error** were run apart and put together as if independent.

## What comes next

1. **Exact circuit distances for the census's codes.** The method of Cheng, Guo and Pan certifies a
   circuit's distance instead of bounding it, over all 8,496 seven-step orders and not only these 36, and
   their program is public. They find the standard order best for only one of four published codes, and
   an eight-step order that brings [[288,12,18]] back to 18. The same on the census's codes would say
   whether a better circuit exists for them.
2. **More shots where it is close.** Four times the shots for the three codes at 384 and 360 qubits would
   halve the error on H2 and H3: about $5 on the machine used here.
3. **A faster decoder.** Whether the four orders of magnitude are the code's or this decoder's.

## Files

| File | What |
|---|---|
| `efficiency-predictions.md`, `efficiency-results.md` | the first sealed file (D1, G1 to G7) and its marks |
| `efficiency-amendment-1.md`, `efficiency-amendment-1-results.md` | the follow-ups (G8 to G10) and their marks |
| `circuit-predictions.md`, `circuit-results.md` | the circuit-noise file (D2, H1 to H6) and its marks |
| `orders-predictions.md`, `orders-results.md` | the gate-order file (D3, P1 to P4) and its marks |
| `swap-predictions.md`, `swap-results.md`, `swap_check.py`, `swap-results.txt` | the swapped circuit (Q1, Q2), its marks, its run |
| `rule-predictions.md`, `rule-results.md`, `hooks.py`, `run_rule.py`, `rule-results.txt`, `rule-rates.jsonl` | the count (D4, R1 to R3), its marks, its tool and its test |
| `hook_filter.py`, `hook-filter.txt`, `filter-rates.jsonl` | a look: the census's frontier ranked by what the circuit leaves |
| `candidates-predictions.md`, `candidates-results.md`, `candidates_check.py`, `candidates-results.txt` | the filter's top three, searched in full (C1 to C3) |
| `loop/` | the sealing tool and its log of seals |
| `run_simple.py`, `simple-results.txt`, `simple-rates.jsonl` | the first sealed run and its counts |
| `run_followup.py`, `followup-results.txt`, `followup-rates.jsonl` | the follow-up run and its counts |
| `run_circuit.py`, `circuit-results.txt`, `circuit-rates.jsonl` | the circuit-noise run's adding-up and its 776 lots |
| `orders.py`, `run_orders.py`, `orders-results.txt`, `orders-rates.jsonl` | the 36 orders: the search, its adding-up and its 574 lots |
| `frontier.py`, `frontier.txt`, `frontier-rates.jsonl` | a look: every code at 1%, 2% and 3% noise |
| `per_qubit.py`, `per-qubit.txt` | a look: how many stored qubits a failed block loses |
| `summary.py`, `summary.txt` | the tables above, from the counts on file |
| `catalogue.py`, `capacity.py`, `VALIDATION.md`, `published.json` | the codes, the simulator, its checks |
| `pod/` | simulation workers, timed runs, hardware summaries and archived job records |
| `circuit_*.py`, `schedules.json`, `CIRCUIT-REVIEW.md` | the circuit-noise builders and their check |
| `PREDICTIONS.md` | the first, looser predictions (16:05), kept as written; superseded in form |

## To run it again

From the repository root with Python 3.12 or 3.13, install the locked dependencies using
[uv](https://docs.astral.sh/uv/). A C compiler is needed for the distance checks.

```sh
uv sync --locked --group qec-sim --group qec
uv run --no-sync python examples/qec-efficiency/summary.py
uv run --no-sync python examples/qec-efficiency/loop/loop.py board
uv run --no-sync python -m pytest -q tests/test_qec_efficiency_archive.py
uv run --no-sync python -m pytest -q tests/test_qec_efficiency_*.py
```

The archive tests recompute eight tables from the saved measurements, check every prediction
file against the log and score each one again against the recorded output. They also check the
two-block census totals and its score bounds. The full tests exercise the simulators against
small cases, reference data and independent calculations. Neither command rents a machine.

To repeat the longer simulations, use a disposable checkout. The workers under `pod/` describe
their arguments and output files. The simple-noise runners resume from the saved counts, so
move the relevant rates files aside there for a new run. The scheduled searches have time
limits. Different hardware may change the bounds found and the measured decoder times.
The [surface codes](../surface-codes/) and [two-block codes](../surface-two-block/) have their
own reproduction steps.

### Archive notes

The original calculations used the LatticeLife surface implementation at commit
[6244fec](https://github.com/PolyLabs-research/gameoflife_advanced/commit/6244fec78bb4758f2ecfd1aabebbb9a93238a5d0).
The follow-up and exploratory sweep ran on 32 cores. The circuit, gate-order and filter runs
recorded 776, 574 and 522 batches respectively. The [circuit review](CIRCUIT-REVIEW.md) records
all 110 preliminary jobs, including the 11 interrupted jobs.

The logs and `staged.sha256` files describe the original jobs. They include references to
machine setup scripts and a staged copy of LatticeLife. This archive omits infrastructure and
account-specific scripts. The manifests describe the files at run time, before later code
edits such as the multi-cycle option in `orders.py`. The public scoring tool uses relative
paths and defaults to this study directory. The registration log and results use relative file
names, and trailing whitespace was removed from reports. The seven sealed prediction files,
their hashes and the numerical measurements are unchanged.
