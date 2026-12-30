# The order of the gates: how far each of a code's 36 orders can be undercut. Predictions

study: orders
written: 2026-12-26
seen: stages 1 and 2 (README.md), where the census's [[294,10,20]] and [[310,10,22]] failed as often under circuit noise as the published [[288,12,18]], and CIRCUIT-REVIEW.md's bounds from six cycles (gross code 10; [[310,10,22]] at most 19; the rest at or above their own distances). With this study's search (orders.py), short runs on this machine: the gross code in order 0 (10 for bit flips, 10 for phase flips) and in order 7 (11 and 10); [[384,12,24]] in order 0 (21 and 22); [[294,10,20]] in order 0 for bit flips (18); [[288,12,18]] in order 0 for bit flips by the hunt from nothing alone (18). Not seen: any other order of any code, and no order at all of [[310,10,22]], [[360,12,24]] or the two-block [[384,14,16]] with this search.
searched: yes: the searches of stage 1 (Bravyi and others 2024: the order of gates and the bound of 10 for the gross code, found the same way; no published bound for any order of the census's codes or of the two-block codes was found).
runs: run_orders.py -> orders-results.txt

The paper's circuit visits a check's six qubits in a fixed order of the terms A1, A2, A3, B1, B2, B3. Which of a code's
three A terms is called A1 is only the order its source writes them in, and the same for B: each of the 36 ways of naming
them gives a circuit of the paper's shape that reads the checks (orders.py; order 0 is the catalogue's naming, used by
every run so far).

**A bound** is the size of the smallest set of circuit faults found that trips no detector and changes something stored,
in a one-cycle experiment: an upper limit on the circuit's distance, never too low, perhaps too high. It is found two ways
and the smaller is taken: by shrinking the code's own smallest operators with the decoder (orders.bound's seeds), and by
the paper's hunt from nothing. An order's bound is the smaller of its bit-flip bound and its phase-flip bound.

The run, fixed here (pod/orders_points.py):

- Codes: the gross code [[144,12,12]], [[288,12,18]], [[294,10,20]], [[310,10,22]], [[360,12,24]], [[384,12,24]] and the
  two-block [[384,14,16]].
- Seeds, for each code and kind of error: orders.seeds(code, basis, seconds=300, seed=0, slack=2); used are at most 150 of
  the smallest size and at most 80 of the larger sizes, the first in the order orders.seeds returns them.
- The scan, for each code, each order 0 to 35 and each kind: orders.bound(code, order, basis, seeds, seed=0, patience=30,
  passes=2, hunt=120).
- The second search. For each code, order 0 and the three orders with the highest scan bounds (ties: the lowest index
  first; if order 0 is among them, the next one is added) are searched again with seed=1 and hunt=480. Such an order's
  **final bound** is the smaller of its two searches' bounds. An order's **gain** is its final bound less order 0's final
  bound, and a code's gain is the largest gain among its three.
- "The wobble" of a code is the difference between order 0's two searches' bounds, in absolute value: what two independent
  searches of one order give when nothing differs but the search.

### D3 derived
claim: for the gross code in the paper's own naming the search finds the published bound, 10
type: exact
test: gross_paper_bound_miss = 0
data: the gross code, order 0, final bound, less 10, in absolute value
checked_on_seen: this search gave 10 for bit flips and 10 for phase flips on this machine in under two minutes
new: known (Bravyi, Cross, Gambetta, Maslov, Rall and Yoder 2024: circuit distance at most 10)
if_fails: fix - the search or my reading of its two parts is wrong

### P1 guess p=65
claim: for the gross code no other naming beats the paper's: none of the three best orders has a final bound above order 0's
type: count
test: gross_orders_above_paper = 0
data: the gross code: how many of its three second-searched orders have a positive gain
fresh: of its 36 orders only 0 and 7 had been searched, each briefly; both gave 10
new: implicit (the paper's authors chose their order by computer search for this code)
if_fails: amend - even the paper's own code has a better order than the paper's among these 36

### P2 guess p=65
claim: the order of the gates is a lever for the census's best code: some order of [[384,12,24]] has a final bound at least 2 above order 0's
type: rate
test: gain_384 >= 2
data: bicycle-384-12-24: its gain
fresh: only its order 0 had been searched (21 and 22, briefly)
null: the wobble of [[384,12,24]]: two independent searches of its order 0, where nothing differs but the search
null_value: 0
new: open
if_fails: drop - renaming the terms does not lift the census's best code; its undercut is not a matter of these 36 orders

### P3 guess p=75
claim: at least two of the census's three codes have an order better than the catalogue's
type: rate
test: census_codes_with_gain >= 2
data: [[294,10,20]], [[310,10,22]], [[384,12,24]]: how many have a gain of 1 or more
fresh: of these codes only order 0 of two of them had been searched, and no other order
null: how many of the three have a wobble of 1 or more
null_value: 0
new: open
if_fails: amend - the catalogue's naming is already as good as any of the 36 for most of the census's codes

### P4 guess p=55
claim: the census's codes have more to gain than the paper's own large codes: the largest gain among [[294,10,20]], [[310,10,22]], [[384,12,24]] is at least 1 above the largest among [[288,12,18]] and [[360,12,24]]
type: rate
test: census_gain_less_published_gain >= 1
data: those five codes' gains
fresh: no order but order 0 of any of the five had been searched, and [[360,12,24]] and [[310,10,22]] not at all
null: the largest wobble among the three census codes less the largest among the two published ones
null_value: 0
new: open
if_fails: amend - the paper's naming is no more suited to its own large codes than the catalogue's is to the census's
