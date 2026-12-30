# The circuit-noise builders, checked

2026-12-25. Not a registered run: no prediction rests on anything here. The point was to find out
whether `circuit_bb.py` and `circuit_surface.py` can be trusted, and what the circuit-noise comparison
would cost. 110 jobs (`pod/circuit_jobs.txt`) ran on a rented 32-core machine, each in its own process,
30 at a time; every job's log is in `pod/review-2026-12-25/`. 99 finished, 9 ran out of their 25
minutes, 2 were killed by the machine (memory).

## 1. Their own tests pass on a clean machine

`tests/test_qec_efficiency_circuit_bb.py`: 64 passed. `tests/test_qec_efficiency_circuit_surface.py`:
91 passed. Both builders' circuits were also accepted by Stim for every code (`circuit_bb.py check`:
all 15 bicycle and two-block codes read their checks, with the paper's count of fault places).

## 2. The bicycle builder gives the published failure rates

Both kinds of error counted, d cycles and one noiseless, the paper's decoder (BP-OSD, 10,000 iterations,
combination sweep of order 7), as in Bravyi and others. Rates are per cycle, for the whole block.

| Code | p | Failed | Here | The paper's curve | Its plotted point | Here / curve |
|---|---|---|---|---|---|---|
| [[72,12,6]] | 0.003 | 1,758 of 64,000 | 4.63e-3 | 4.58e-3 | 5.69e-3 | 1.01 |
| [[72,12,6]] | 0.004 | 2,828 of 32,000 | 1.53e-2 | 1.40e-2 | 1.50e-2 | 1.09 |
| [[72,12,6]] | 0.005 | 6,772 of 32,000 | 3.89e-2 | 3.41e-2 | 3.36e-2 | 1.14 |
| gross [[144,12,12]] | 0.003 | 82 of 25,000 | 2.74e-4 | 3.86e-4 | 4.01e-4 | 0.71 |
| gross [[144,12,12]] | 0.004 | 134 of 4,000 | 2.84e-3 | 3.17e-3 | - | 0.90 |

The small code is within 15% of the paper. The gross code comes out 10% to 30% below it; a second
group's figure for the same code and decoder family (Müller and others: about 3e-4 at 0.003 and 3e-3 at
0.004, read off a plot) is where this one lands. The decoding library is newer than the paper's.

**A shorter decoder costs accuracy.** The gross code at p = 0.004, 4,000 shots each:

| Decoder | Failed | Seconds a shot |
|---|---|---|
| the paper's (10,000 iterations) | 134 | 0.59 |
| 1,000 iterations | 173 | 0.19 |
| 200 iterations | 196 | 0.18 |

So the comparison should use the paper's decoder, at about three times the time.

## 3. The surface-code builder crosses where the published thresholds are

| What | Here | Published |
|---|---|---|
| torus, noisy checks, bit flips: sizes 6 to 12 cross at | 3.04% to 3.14% | 2.93% (a lattice periodic in time as well) |
| hyperbolic squares, noisy checks, phase flips: sizes cross at | 1.14% to 1.27% | about 1.3% |
| torus, circuit noise, 6-step round: sizes 4 to 12 cross at | 0.68% to 0.77% | 0.67% (flat patches, the same round) |
| torus, circuit noise, one kind of check at a time (10 steps) | 0.48% to 0.55% | none found |

Beside Stim's own flat patch of distance 6 at p = 0.003, one stored qubit over 6 rounds fails 1.0e-3
(torus, 6-step round) against 2.0e-3 (Stim's patch): different shapes, the same size of number.

## 4. An upper bound on each circuit's distance

By hunting for small sets of faults that go unseen and change what is stored (7 minutes a basis, 6
cycles). A bound at or above the code's own distance says nothing; the hunts were short for the large
codes (26 to 82 tries).

| Code | Bound, Z | Bound, X | Says |
|---|---|---|---|
| gross [[144,12,12]] | 10 | 10 | the published 10 |
| two-block [[336,10,14]] | 13 | 12 | below its 14 |
| two-block [[384,14,16]] | 15 | 20 | below its 16 |
| [[310,10,22]] | 19 | 24 | below its 22 |
| [[360,12,24]] | 22 | 23 | below its 24 |
| [[384,12,24]] | 29 | 23 | below its 24 |
| [[288,12,18]], [[294,10,20]] | 22, 24 | 23, 23 | nothing yet (above their 18 and 20) |

The paper's order of gates was chosen for the paper's codes. For the others it is one of 36 sound
orders, and which is best for each is not known.

## 5. What one shot costs

d cycles and one noiseless, both kinds of error, the paper's decoder, with 30 jobs on the machine at
once. 60 shots each, so the failures are a first sight only.

| Code | Cycles | p = 0.004: failed, seconds a shot | p = 0.006: failed, seconds a shot | Memory |
|---|---|---|---|---|
| gross [[144,12,12]] | 12 | 2 of 60, 0.7 | 24 of 60, 2.5 | - |
| [[288,12,18]] | 18 | 0, 6.1 | 29, 19.4 | - |
| [[294,10,20]] | 20 | 0, 5.3 | 26, 20.9 | 1.4 GB |
| [[310,10,22]] | 22 | 0, 8.0 | did not finish (over 25) | 1.9 GB |
| two-block [[336,10,14]] | 14 | 2, 6.8 | 24, 15.8 | - |
| [[360,12,24]] | 24 | 0, 17.2 | did not finish | 3.0 GB |
| [[384,12,24]] | 24 | did not finish (200 iterations: 0, 23.5) | did not finish | 3.4 GB |
| two-block [[384,14,16]] | 16 | 0, 5.7 | did not finish (1,000 iterations: 23, 13.5) | 1.6 GB |

At 0.6% noise every code fails in about half its shots: that is at or over the edge for all of them.
At 0.4% the large codes fail in under one shot in 60. The level at which they can be told apart by
counting is about 0.5%. Matching on the surface codes is thousands of times cheaper: 2e-5 seconds a
shot for the torus of side 12, 4e-3 for the hyperbolic code of 7,440 qubits.

## 6. What was not settled

- The surface builder's own check of its circuits' distances was killed after the first code (memory).
- The two-block codes' circuits have no published figure to be held against. They are built by the
  same rule as the bicycle codes' and pass the same structural checks.
- The timing jobs of the two largest codes at 0.6% noise did not finish in 25 minutes.

## What the comparison would take

One noise level, 0.5%, where the large codes should fail in something like one shot in ten: 1,500 shots
of each of the eight codes above (5,000 of the gross code) is about 55 core-hours, going by the two
levels timed. A second level at
0.45% with 3,000 shots each is about 85 more. Both together are about five hours of the rented machine
used here, about $6; the surface codes add minutes. The predictions for it are not written yet.
