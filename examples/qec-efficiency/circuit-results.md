# circuit: results

marked: 2026-12-26 02:35 UTC
predictions: circuit-predictions.md sha256 65e0b97061fd48bbddb8b79a67a780c4c55c1e60bdbbbadcae4c30cb7ad33794
outputs: circuit-results.txt

## Marks (written by loop.py, do not edit)

### D2 derived
status: held
value: 0.10491   test: gross_curve_miss <= 0.5
cause:

### H1 guess p=85
status: held
value: 0.09442   test: rate_384_over_gross_circuit < 0.5   control 1.03416
cause:

### H2 guess p=55
status: failed
value: 0.9388   test: best_census_over_best_published_circuit < 0.8   control 1.27719
cause: unknown - the best of the census's codes and the best published one differ by less than the sampling error: 77 and 82 failed blocks of 4,000, a ratio of 0.94 give or take 0.15; the two halves of [[360,12,24]] alone differ by 1.28

### H3 guess p=65
status: failed
value: 1.19348   test: rate_twoblock384_over_bicycle384_circuit >= 1.5   control 1.1993
cause: world - under circuit noise at this level the gap is 1.19 give or take 0.18, not the 1.5 I guessed: per block the two-block code fails 1.39 times as often (107 against 77 of 4,000) and stores 14 qubits against 12

### H4 guess p=75
status: held
value: 8.33333   test: toric_overhead_ratio_circuit >= 8   control 1
cause:

### H5 guess p=85
status: held
value: 1.72711   test: hyperbolic_900_over_330_block_circuit > 1   control 0.21885
cause:

### H6 guess p=85
status: held
value: 10854.7   test: decode_time_gross_over_toric12_circuit >= 5000   control 1.00222
cause:

## Looks (optional; a look has no status)

### L1 look
claim: set between the toric sizes on file, the saving in qubits over the plain torus code is 5.4 times for the gross code, 6.3 for [[288,12,18]], 6.7 for [[360,12,24]], 6.4 for [[384,12,24]], 7.0 for the two-block [[384,14,16]] and 4.9 for [[294,10,20]] and [[310,10,22]]; H4's 8.3 is a step from side 8 to side 10, and the toric code of side 8 misses the gross code's rate by 1% (summary.txt table G)
promote: no - the same lots as H4; a finer comparison needs toric sizes between those run

### L2 look
claim: the census's [[294,10,20]] and [[310,10,22]] fail as often per stored qubit as the published [[288,12,18]] (3.1e-4 and 2.8e-4 against 2.8e-4) while costing more qubits; with the order of gates the paper chose for its own codes their extra distance does not show
promote: yes - to a study of the 36 sound orders of gates for the census's codes, not yet sealed

### L3 look
claim: at this noise the hyperbolic surface codes do not hold anything: 32,651 of 40,000 blocks of hyperbolic-330 and 37,716 of 40,000 of hyperbolic-900 fail within 12 cycles
promote: no - H5 says it

## Prose

Six guesses, four held; the derived line held (the gross code fails per cycle at 1.10 times the paper's curve), so the
circuit, the decoder and the count can be believed at this noise. Circuit noise at 0.5%, 12 cycles for every code, on a
rented 32-core machine: 776 lots in 2 hours 10 minutes, none failed, the result file worked out again here from the lots
and found the same.

Held. H1: more distance still buys fewer failures when the circuit is noisy: [[384,12,24]] fails a tenth as often per cycle
and stored qubit as the gross code. H4: the gross code's saving over the plain torus code is still there, 8.3 times by the
sealed procedure and 5.4 times set between sizes (L1): it held, but by the width of a step. H5: the hyperbolic surface
code is far over its edge at this noise; the larger block fails 1.7 times as often per cycle as the smaller, where on the
torus the larger fails a fifth as often. H6: one shot of the gross code takes 10,900 times as long to decode as one of the
toric code of side 12 (1.7 seconds against 0.16 thousandths).

Failed. H2: the census's best code, [[384,12,24]], and the best published one, [[360,12,24]], cannot be told apart (0.94,
give or take 0.15). The control shows how coarse 4,000 shots are here: two halves of one code differ by 1.28. H3: the code
on the hyperbolic surface's symmetries is 1.19 times worse per stored qubit than the torus code, not 1.5; the same
coarseness applies, so "equal" and "a fifth worse" are both open.

What the looks add: the saving is 5 to 7 times for every bicycle code, with the four larger codes level within the
sampling error, and the census's two mid-sized finds no better than the published code of their size (L2).
