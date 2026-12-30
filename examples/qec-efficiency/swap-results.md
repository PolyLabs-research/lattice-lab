# swap: results

marked: 2026-12-26 14:12 UTC
predictions: swap-predictions.md sha256 0d269bbcead02d1c5ff42c0e352fcf529318f2a0d2139974d0811cafb49e4819
outputs: swap-results.txt

## Marks (written by loop.py, do not edit)

### Q1 guess p=55
status: held
value: 22   test: swap384_bound >= 22   control 21
cause:

### Q2 guess p=65
status: held
value: 1   test: rule_miss_384_swap <= 1
cause:

## Looks (optional; a look has no status)

### L1 look
claim: the counting rule that led here. For bit flips, the bound of an order is the smallest, over the code's own small operators, of the operator's size less the most disjoint pairs of its qubits that one fault flips together (two qubits of one block, one "hook-step" apart; the hook-step is the difference of the two terms the helper visits last). On the scan it gives the usual bit-flip bound in 16 of 18 groups (six torus codes, three pairs of A terms each); for phase flips it comes out too low in half the groups
promote: yes - Q2 here is its first test on a pair it was not fitted on; a registered test over more codes is the next step

### L2 look
claim: the same count for all 15 pairs of the six terms: best pair by code is gross 11, [[288,12,18]] 18, [[294,10,20]] 20, [[310,10,22]] 20, [[360,12,24]] 22 (a pair of one A and one B term), [[384,12,24]] 23 (B2 with B3). Pairs of one A and one B term need a circuit of another shape than the paper's
promote: no - a look that says where to search next

## Prose

Both guesses held. With the two polynomials' roles swapped, so that a single fault flips the original B2 and B3 together,
the census's [[384,12,24]] is bounded at 22 for bit flips and 22 for phase flips. The catalogue's order, searched in the same
run with the same settings, is bounded at 21 (bit flips 21, phase flips 23), as in the scan, where no order of 36 was above
21. So this is the first circuit found for that code that the search bounds above all of them, by one.

The counting rule said 23 for bit flips and the search found 22: within the 1 that Q2 allowed, and one too high. On the
scan the rule was exact in 16 of 18 groups; here it is a pair of B terms, in the other block, and something else trims one
more. The rule is a guide to where to search, not a replacement for the search.

What it does not show. These are upper limits from one cycle, and the search is known to be 2 too high on [[288,12,18]]
against a certified value, so the true distances of both circuits may be lower; the comparison is like for like, not
absolute. One step of bound is also too little to show in failure rates at the shot counts used so far. The run was made
on this machine: 12 minutes of one core.
