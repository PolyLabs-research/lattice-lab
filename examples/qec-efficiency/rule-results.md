# rule: results

marked: 2026-12-26 16:21 UTC
predictions: rule-predictions.md sha256 41e55b827645539086e8372d1ea0143b88f43856f46c27f04805f45c1425e3c2
outputs: rule-results.txt

## Marks (written by loop.py, do not edit)

### D4 derived
status: held
value: 0   test: rule_proofs_failed = 0
cause:

### R1 guess p=65
status: held
value: 0.79245   test: rule_exact_share >= 0.6   control 0.41509
cause:

### R2 guess p=75
status: held
value: 1   test: rule_worst_excess <= 2
cause:

### R3 guess p=55
status: held
value: 0.75   test: best_pair_share >= 0.75   control 0.45833
cause:

## Looks (optional; a look has no status)

### L1 look
claim: the census's frontier through the count (hook_filter.py, hook-filter.txt; 510 codes of 100 qubits or more, the best pair's fault set written down and holding for all 510). With the best of its six pairs 222 codes keep their whole distance, 154 lose 1, 125 lose 2 and 9 lose 3; with the worst pair a code can lose up to 11. Ranked by k x kept^2 / n the published [[360,12,24]] (kept 21) falls from first to tenth, behind the census's [[384,12,24]] (kept 23, on either of two tori), [[372,10,24]] on the 2 x 93 torus (kept 24, all of it), [[378,12,22]] on 7 x 27 (kept 22, all of it), [[340,16,18]] and [[372,14,20]]
promote: yes - the top candidates need the full search for both kinds of error, then a run under noise against [[360,12,24]]; not yet sealed

### L2 look
claim: how a code is written matters: of 134 sets of parameters with more than one frontier entry, kept differs between the entries in 62, by up to 2 ([[378,12,22]] keeps 22 on the 7 x 27 torus and 20 on 3 x 63 and 9 x 21; [[372,10,24]] keeps 24 on 2 x 93 and 22 on 3 x 62 and 6 x 31)
promote: no - follows from L1's table; the census could record kept beside d

### L3 look
claim: in the test the search was never above the count (0 of 72 groups), and below it by exactly 1 in 19 groups; the count's fault sets were the search's own best in the other 53
promote: no - R1 and R2 say it

## Prose

All four lines held, on a rented 32-core machine (12 test lots and 510 filter lots in 57 minutes, none failed; the
result files were worked out again here from the lots and found the same).

D4. In all 72 groups the fault set the count describes, written down in the circuit's own error model, trips no
detector, changes something stored and has the counted size. So the count is a true upper limit on the bit-flip distance
of that circuit, for pairs of A terms and, through the swapped circuit, for pairs of B terms.

R1 and R2. In 42 of the 53 fresh groups (79%) the search found nothing smaller than the count; with each code's six counts
passed round its pairs the share is 41%. Where the search did better it was by 1, never more. So for bit flips the count,
or one less, is what the search gives: a two-hour scan can be replaced by a count that takes seconds once a code's small
operators are known.

R3. For 9 of the 12 codes the count's first choice of pair is among the search's best (a random pair: 46%). It held at
exactly the bar.

What it does not cover. Phase flips: the count is for bit flips, and the phase-flip bound is usually the higher of the
two but not always. Faults that span cycles: [[288,12,18]] is certified at 16 in print where count and search both say
18. And the count is for the paper's shape of circuit, where the helper's last two visits are to one block.
