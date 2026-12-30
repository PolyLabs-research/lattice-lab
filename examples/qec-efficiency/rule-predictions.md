# A count for the circuit's undercut, tested: predictions

study: rule
written: 2026-12-26
seen: orders-results.txt (the scan: for six torus codes, the search's bounds for all 36 namings, which cover the three pairs of A terms) and swap-results.txt (the swapped circuit of [[384,12,24]] with the pair B2, B3: the search gave 22 for bit flips, the count 23). The count itself (hooks.py) for all six pairs of the gross code, [[294,10,20]] and [[384,12,24]], with its fault sets written down and checked: 18 of 18 held. Not seen: any search of a pair of B terms but that one; any search or count for [[72,12,6]], [[90,8,10]], [[108,8,10]], [[240,8,18]], [[288,8,22]] or [[336,10,22]].
searched: yes: Cheng, Guo and Pan (arXiv:2611.08247) certify circuit distances by an exact method; I found no published count of this kind, and did not search further than the works already read for this study.
runs: run_rule.py -> rule-results.txt

**The count** (hooks.py). In the paper's circuit one fault on an X-type check's helper, just before its last two visits,
flips both of those qubits, unseen in that cycle. They are two qubits of one block a fixed step apart: the difference of
the two terms visited last. For a pair of terms, the count is the smallest, over the code's own small operators, of the
operator's size less the most disjoint pairs of its qubits in that block that lie one step apart. It claims to be an
upper limit on the circuit's distance for bit flips.

**The six pairs of a code.** Three pairs of A terms, reached by naming the terms so that the pair is A1 and A3 (order
6 x the index of (i, other, j) in orders.py's list of permutations). Three pairs of B terms, reached by the same circuit
for the code written with (B, A), which is the same code with its two blocks exchanged.

**The run**, fixed here (pod/rule_points.py). The twelve torus codes of the catalogue: [[72,12,6]], [[90,8,10]],
[[108,8,10]], [[144,12,12]], [[240,8,18]], [[288,8,22]], [[288,12,18]], [[294,10,20]], [[310,10,22]], [[336,10,22]],
[[360,12,24]], [[384,12,24]]. For each: its small operators for bit flips, orders.seeds(code, "Z", seconds=120, seed=0,
slack=2), at most 150 of the smallest size and 80 of the larger, the first as returned. For each of its six pairs: the
count; the count's fault set written down and checked (hooks.prove); and the search's bit-flip bound for that pair's
circuit, orders.bound(circuit code, order, "Z", the same operators, seed=0, patience=30, passes=2, hunt=90).

A group is one code with one pair: 72 in all. The 19 already searched (the three pairs of A terms of the six scanned codes,
and B2, B3 of [[384,12,24]]) are run again but not scored in R1 and R2: the **fresh groups** are the other 53.

### D4 derived
claim: the count is a true upper limit: in every group its fault set, written down in the circuit's error model, trips no detector, changes something stored and has the counted size
type: exact
test: rule_proofs_failed = 0
data: all 72 groups: how many fail hooks.prove
checked_on_seen: 18 of 18 groups of the gross code, [[294,10,20]] and [[384,12,24]] held on this machine before sealing
new: implicit (hook errors of this kind are the known reason circuits undercut codes; the count only adds them up)
if_fails: fix - the reading of which faults go unseen is wrong for some naming, and the count is not a limit there

### R1 guess p=65
claim: the count is usually all there is: in at least 6 of every 10 fresh groups the search finds nothing smaller than the count
type: rate
test: rule_exact_share >= 0.6
data: the 53 fresh groups: the share in which the search's bit-flip bound equals the count
fresh: no search of 52 of these groups' circuits had been made, and of the six unscanned codes not even the count
null: the same share when each code's six counts are passed round its six pairs (pair k is given the count of pair k + 1, in the order A1A2, A1A3, A2A3, B1B2, B1B3, B2B3, the last given the first's), which keeps each code's set of figures and breaks their tie to the pairs
null_value: 0.4
new: open
if_fails: amend - other faults undercut the codes as often as this one does, and the count is a first cut only

### R2 guess p=75
claim: where the search does find something smaller, it is not much smaller: the count is never more than 2 above the search's bound in a fresh group
type: count
test: rule_worst_excess <= 2
data: the 53 fresh groups: the largest value of the count less the search's bit-flip bound
fresh: as R1; the largest excess seen so far is 2 ([[294,10,20]], A1A3)
new: open
if_fails: amend - the count can be far above what a search finds, so it cannot stand in for one

### R3 guess p=55
claim: the count picks the pair: for at least 9 of the 12 codes, the pair with the highest count (the first, if several tie) has the highest search bound of the code's six
type: rate
test: best_pair_share >= 0.75
data: the 12 codes, all six pairs each (the 19 searched before among them): the share of codes where the count's first choice is among the search's best
fresh: for six of the codes nothing had been searched or counted; for the other six the pairs of B terms had not been searched (but one)
null: the chance a pair drawn at random does as well: the mean over the codes of the share of their six pairs that have the highest search bound
null_value: 0.5
new: open
if_fails: amend - the count's ranking of a code's pairs is no guide to which circuit to build
