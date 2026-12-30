# orders: results

marked: 2026-12-26 12:55 UTC
predictions: orders-predictions.md sha256 56ad430bdaefb0bbf568edc2c433b47d1522a1d2c4f8d5da434f8964eb1892fc
outputs: orders-results.txt

## Marks (written by loop.py, do not edit)

### D3 derived
status: held
value: 0   test: gross_paper_bound_miss = 0
cause:

### P1 guess p=65
status: failed
value: 3   test: gross_orders_above_paper = 0
cause: world - the paper's order is not the best of the 36 for its own code: orders 8, 20 and 21 hold at 11 in both searches. This was already in print, which I had not found: Cheng, Guo and Pan (arXiv:2611.08247, November 2026) certify 10 for the standard order and 11 for the best seven-step one

### P2 guess p=65
status: failed
value: 0   test: gain_384 >= 2   control 0
cause: world - no order of [[384,12,24]] is bounded above the catalogue's 21: 30 of the 36 sit at 21, five at 20 and one at 16

### P3 guess p=75
status: held
value: 2   test: census_codes_with_gain >= 2   control 1
cause:

### P4 guess p=55
status: not severe
value: 1   test: census_gain_less_published_gain >= 1   the control also passes (1): scored as a design failure
cause: design - the control passed the test too

## Looks (optional; a look has no status)

### L1 look
claim: the bounds by code, order 0 and the range over the 36 orders: gross code 10 (8 to 11); [[288,12,18]] 18 (16 to 18); [[294,10,20]] 18 after the second search (16 to 19); [[310,10,22]] 18 (17 to 19); [[360,12,24]] 21 (18 to 21); [[384,12,24]] 21 (16 to 21); two-block [[384,14,16]] 13 (12 to 13). For every large code the catalogue's order is at or one below the best of the 36
promote: no - the sealed lines say it

### L2 look
claim: held against certified values in print (Cheng, Guo and Pan 2026), the search is right for the gross code (10 for the standard order, 11 for the best) and too high for [[288,12,18]]: they certify 16 for its standard order over 18 cycles, where this search gives 18 at one cycle and still 18 at two. So a bound here can be 2 too high, and the large codes' true distances may lie below the bounds of L1
promote: yes - to a run of their exact method (their program is public) on the census's codes, not yet sealed

### L3 look
claim: for the large codes the bound came from shrinking the code's own operators in most lots (the seeded search was the lower of the two in 42 to 51 of a code's 72 lots); for the gross code the hunt from nothing was never beaten. Neither search alone would have done
promote: no - about the tool

### L4 look
claim: for the five torus codes the bounds line up with stage 2's failure rates: [[384,12,24]] and [[360,12,24]], both bounded at 21, failed alike; [[288,12,18]], [[294,10,20]] and [[310,10,22]], bounded at 18 to 19, failed alike. The two-block [[384,14,16]] does not fit: bounded at 13, it failed like the codes at 21. At 0.5% noise the smallest fault set is not what sets the rate
promote: no - one noise level; lower noise is where the bound should tell

## Prose

Four guesses: one held, two failed, and one passed its test beside a control that passed it too, which counts as a
failure of design. The derived line held: for the gross code in the paper's naming the search finds the published 10.

The scan ran on a rented 32-core machine: seeds for 7 codes, 504 lots of the scan and 56 of the second search in 2 hours,
none failed; the result file was worked out again here from the lots and found the same.

Failed. P2, the one that mattered: renaming the terms does not lift the census's best code. No order of [[384,12,24]]
is bounded above 21, where the order used so far already is. P1: the paper's naming is not the best for the paper's own
code; three orders are bounded at 11. I had taken the authors' choice for the best; a paper of November 2026 had already
certified 11 as the best seven-step order, and I had not found it before sealing.

Held. P3: two of the census's three codes have an order one better than the catalogue's ([[294,10,20]] and
[[310,10,22]], 19 against 18). One of the two, [[294,10,20]], is within what two searches of one order differ by, so
this rests on [[310,10,22]].

Not severe. P4 compared the census's gain (1) with the published codes' (0), and the two searches of one order differ
by as much. Nothing follows from it.

What it means. The lever I recommended is not there, as far as this search can see: for every large code the order used
so far is at or within one of the best of the 36. The order matters a great deal for the small gross code (8 to 11) and
little for the large ones. And the search has a known blind spot (L2): its bounds are upper limits, right for the gross
code and 2 too high for [[288,12,18]], so "[[288,12,18]] is not undercut" is wrong, and the others may be lower too.
