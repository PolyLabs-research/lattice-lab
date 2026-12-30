# efficiency: results

marked: 2026-12-25 19:29 UTC
predictions: efficiency-predictions.md sha256 489a088f52a2b07a67e9769998c45b8724c2c31873fe40342e0954ed7b4a7ad0
outputs: simple-results.txt

## Marks (written by loop.py, do not edit)

### D1 derived
status: held
value: 0.00313   test: toric_crossing_miss <= 0.008
cause:

### G1 guess p=75
status: failed
value: 0.07   test: hyperbolic_crossing <= 0.045   control 0.10613
cause: design - the rate per stored qubit divides out the number stored, which grows with the surface, so the larger code is better at every noise on the grid and nothing crosses; the published crossing is of whole blocks

### G2 guess p=75
status: held
value: 0.06962   test: rate_384_over_144 < 0.5   control 0.67293
cause:

### G3 guess p=65
status: held
value: 21.3333   test: toric_overhead_ratio >= 8   control 1
cause:

### G4 guess p=85
status: failed
value: 0.97809   test: rate_twoblock384_over_bicycle384 >= 2   control 1.01484
cause: world - at 5% noise the failures of these two codes are not set by their distances; an independent sampler and failure test gave 1.23 (138 and 96 failures of 30,000)

### G5 guess p=75
status: held
value: 21.5472   test: decode_time_gross_over_toric12 >= 10   control 1.0164
cause:

### G6 guess p=55
status: held
value: 0.72606   test: best_census_over_best_published < 0.8   control 0.96743
cause:

### G7 guess p=85
status: held
value: 0.00091   test: rate_hyperbolic900_over_toric4 < 0.5   control 0.9901
cause:

## Looks (optional; a look has no status)

### L1 look
claim: a failed block loses about half its stored qubits (toric-12 1.06 of 2, the gross code 6.0 of 12, bicycle-384 5.8 of 12, the two-block code 7.6 of 14, hyperbolic-900 15 to 59 of 182), so the share of stored qubits corrupted is about 6 times the rate per stored qubit for the bicycle codes and 10 to 17 times for the hyperbolic ones, and equal to it for the toric code (per_qubit.py, per-qubit.txt)
promote: yes - G9 in efficiency-amendment-1.md

### L2 look
claim: counted in whole blocks, hyperbolic-330 and hyperbolic-900 cross near p = 0.02 (at 0.02: 390 and 378 failed blocks of 20,000; at 0.03: 2,586 and 3,339), where the published work puts this family's threshold (per-qubit.txt)
promote: yes - G10 in efficiency-amendment-1.md

### L3 look
claim: an independent sampler and failure test (no list of stored-qubit operators) gives the two-block code 138 and the torus code 96 failed blocks of 30,000 at p = 0.05, a ratio of 1.23 per stored qubit against the sealed run's 0.98: G4's failure is not a fault of the simulator
promote: yes - G8 in efficiency-amendment-1.md

## Prose

Seven guesses, five held; the derived line held (the toric code's sizes cross at 10.6% noise, published 10.3%), so the
simulator, the decoders and the failure test can be believed.

Held. G2: more distance buys far fewer failures (the [[384,12,24]] code fails 14 times less often per stored qubit than the
gross code at 5% noise; two codes of equal distance differ by a third). G3: to do as well as the gross code at 5% the plain
torus code needs side 16, 21 times the qubits per stored qubit. G5: working out a correction for the gross code takes 21.5
times as long as for a torus code of the same distance. G6: the census's own [[384,12,24]] fails 0.73 times as often as the
best published code at 6% (narrowly under the 0.8 it had to beat; sampling noise is about 7%). G7: at 1% noise the
hyperbolic surface code [[1800,182,10]], at 9.9 qubits per stored qubit, fails a thousand times less often per stored
qubit than the toric code of side 4 at 16.

Failed. G1 was badly put: a rate per stored qubit divides out the number stored, which grows with the surface, so the larger
hyperbolic code is the better one at every noise level tried and nothing crosses. Restated in whole blocks it is G10 of
efficiency-amendment-1.md. G4 was a wrong picture: at 5% noise the two 384-qubit codes fail equally often, though their
distances are 16 and 24. Its follow-up is G8.

The looks L1 to L3 each became a sealed follow-up; their marks are in efficiency-amendment-1-results.md.
