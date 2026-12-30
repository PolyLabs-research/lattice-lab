# The filter's top candidates, searched in full: predictions

study: candidates
written: 2026-12-26
seen: hook-filter.txt (the count for all six pairs of the 510 frontier codes: [[372,10,24]] on the 2 x 93 torus keeps 24 with the pair B2B3, [[378,12,22]] on 7 x 27 keeps 22 with B1B2, [[384,12,24]] on 12 x 16 keeps 23 with A1A2) and rule-results.txt (in 72 groups the search's bit-flip bound was the count in 53 and one less in 19, never above). For [[384,12,24]] on the 4 x 48 torus with B2B3 (count 23) the full search gave 22 for both kinds of error. Not seen: any search of these three circuits, for either kind of error; for phase flips there is no count at all.
searched: yes: as for the files before this one; nothing found on these codes' circuits.
runs: candidates_check.py -> candidates-results.txt

The count is a limit for bit flips only. A circuit's bound is the smaller of its bit-flip and phase-flip bounds, so a
candidate has to be searched for both before it is believed. candidates_check.py builds each code from its frontier entry,
takes the circuit in which a single fault flips the named pair (hooks.circuit_of), and bounds it with orders.py's two
searches for each kind of error: seeds 120 s, at most 150 of the smallest size and 80 of the larger, hunt 90 s, seed 0, one
cycle. For comparison, the published [[360,12,24]] is bounded at 21 by the scan in its best order (bit flips 21, phase
flips 22).

### C1 guess p=65
claim: [[372,10,24]] on the 2 x 93 torus, with the pair B2B3, is bounded at 23 or more by the full search
type: count
test: bound_372 >= 23
data: the frontier's [[372,10,24]] on 2 x 93 (A = 1 + y + y^14, B = 1 + y^23 + xy^42), the circuit of hooks.circuit_of for B2B3; the smaller of its two bounds
fresh: no search of this code's circuits had been made; only the count for bit flips (24)
new: open
if_fails: amend - the count's best candidate loses more to phase flips or to other faults than the count allows for

### C2 guess p=55
claim: [[378,12,22]] on the 7 x 27 torus, with the pair B1B2, is bounded at 21 or more
type: count
test: bound_378 >= 21
data: the frontier's [[378,12,22]] on 7 x 27 (A = 1 + y + xy^5, B = 1 + xy + x^2y^22), the circuit for B1B2; the smaller of its two bounds
fresh: as C1; the count for bit flips is 22
new: open
if_fails: amend - this code keeps less than its count under the full search

### C3 guess p=55
claim: [[384,12,24]] written on the 12 x 16 torus, with the pair A1A2, is bounded at 22 or more
type: count
test: bound_384_12x16 >= 22
data: the frontier's [[384,12,24]] on 12 x 16 (A = 1 + x + x^2y, B = 1 + xy^6 + x^8y^5), the circuit for A1A2; the smaller of its two bounds
fresh: as C1; the count for bit flips is 23; the same parameters on 4 x 48 gave 22 for both kinds
new: open
if_fails: amend - this way of writing the code is no better than the one already searched
