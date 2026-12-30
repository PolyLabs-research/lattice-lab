# The simple-noise run: what the sealed file left open

Written 2026-12-25 after `efficiency-predictions.md` was sealed and after the simulator was checked
(its 239 tests; an independent sampler and failure test of mine, which agreed with it at 0.739% on
400,000 shots each for the gross code at 4% bit flips; published figure 0.79%), and before any run
of `run_simple.py`. What I had seen by then: the builder's timing file, which holds seconds per
shot and, in fields I did not print, failure counts for four codes at p = 0.03 and 0.06; and the
checks above (gross code at 4% and 5%, [[72,12,6]] at 4%, toric-8 at 8%, hyperbolic-90 at 3%, bit
flips only).

- **Decoders.** Matching: PyMatching with equal weights. BP-OSD: min-sum, all messages at once, 100
  iterations, then a combination sweep of order 10, run twice with scaling factors 0.5 and 0.625
  (the two that the published work found best for these codes). A code's rate is the lower of its
  two; both are recorded. Every code of the bicycle and two-block families gets the same pair.
- **Shots.** Each point runs until 400 failed blocks (matching) or 200 (BP-OSD), or to 2,000,000
  shots (matching) or 200,000 (BP-OSD, each scaling).
- **Seeds.** 1 for every point; 2 for the second, independent samples the controls need.
- **Timing (G5).** Three rounds of 20,000 shots each of: the gross code with BP-OSD at its better
  scaling (seed 1), toric-12 with matching, the gross code again (seed 2), in that order, so that
  the machine's load falls on all alike. The measure is the ratio of the medians over the rounds of
  the seconds spent inside the decoder per shot.
- **After the sealed lines**, as a look with no status (`frontier.py`): every code at p = 0.01, 0.02
  and 0.03, to see which code gives the fewest failures at each cost in qubits.
