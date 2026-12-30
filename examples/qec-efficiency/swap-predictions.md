# The order of the gates, with the two polynomials' roles swapped: predictions

study: swap
written: 2026-12-26
seen: orders-results.txt (the scan of 36 orders: no order of [[384,12,24]] is bounded above 21) and a counting rule tried on it afterwards: for bit flips, the bound is the smallest over the code's own small operators of (size, less the most disjoint pairs of its qubits that one fault flips together); it gave the scan's usual bit-flip bound in 16 of 18 groups. The same count for pairs of B terms, which no order of the scan uses, gives 23 for [[384,12,24]] with the pair (B2, B3). Not seen: any search of a circuit in which the roles of A and B are swapped.
searched: yes: Cheng, Guo and Pan (arXiv:2611.08247) certify circuit distances over 8,496 seven-step orders for four published codes; nothing found on the census's codes.
runs: swap_check.py -> swap-results.txt

A bicycle code with the polynomials (A, B) and the one with (B, A) are the same code with its two blocks of qubits
exchanged. The paper's circuit, written for (B, A), is a circuit for the same code in which a single fault on a helper
flips two B terms together instead of two A terms. swap_check.py builds it with the terms named so that the pair is the
original (B2, B3), and bounds it with orders.py's two searches: seeds 120 s a kind of error, hunt 90 s, seed 0, one cycle.
The control is the catalogue's order 0 of the unswapped code, searched in the same run with the same settings.

### Q1 guess p=55
claim: swapping the roles lifts the census's best code: [[384,12,24]] with the pair (B2, B3) is bounded at 22 or more
type: rate
test: swap384_bound >= 22
data: bicycle-384-12-24 with A and B swapped, the terms named so that one fault flips the original B2 and B3 together; the smaller of its bit-flip and phase-flip bounds
fresh: no circuit with the roles swapped had been searched; only the counting rule's figure for bit flips (23) had been seen, and nothing for phase flips
null: the same search, in the same run, of the unswapped code in the catalogue's order, which the scan bounded at 21
null_value: 21
new: open
if_fails: drop - the counting rule's promise for the swapped circuit does not survive the search, for one kind of error or the other

### Q2 guess p=65
claim: the counting rule carries to a pair it was not fitted on: the search's bit-flip bound for the swapped circuit is within 1 of the rule's 23
type: count
test: rule_miss_384_swap <= 1
data: the bit-flip bound of the swapped circuit, less 23, in absolute value
fresh: the rule was tried only on pairs of A terms, where the scan's bounds were already known
new: open
if_fails: amend - the rule describes the pairs the paper's naming allows and not pairs of B terms
