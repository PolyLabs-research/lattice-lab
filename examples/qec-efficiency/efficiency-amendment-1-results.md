# efficiency-amendment-1: results

marked: 2026-12-25 22:18 UTC
predictions: efficiency-amendment-1.md sha256 28ee9fda265efb9094032c1afc76ab4b1844d388e21c661a720c59a0174237eb
outputs: followup-results.txt

## Marks (written by loop.py, do not edit)

### G8 guess p=55
status: held
value: 1.74134   test: rate_twoblock384_over_bicycle384_at_004 >= 1.3   control 0.98953
cause:

### G9 guess p=85
status: held
value: 5.3333   test: toric_overhead_ratio_by_share >= 4   control 1.7778
cause:

### G10 guess p=95
status: held
value: 0.02752   test: hyperbolic_block_crossing <= 0.045   control 0.10636
cause:

## Looks (optional; a look has no status)

### L1 look
claim: at a fixed 10 qubits per stored qubit the hyperbolic surface code keeps improving with size (at p = 0.01: 1.1e-5, 2.3e-6, 7.4e-8 for 660, 1,800 and 7,440 qubits), and at p = 0.02 the largest has the gross code's rate per stored qubit (1.3e-5 against 1.4e-5) for fewer qubits and with the fast decoder (frontier.py, summary.txt tables A and C)
promote: no - simple noise is this family's kindest case (published: with noisy checks its threshold is 1.3% against the torus's 2.9%); the question belongs to the circuit-noise stage, as a sealed id there

### L2 look
claim: the share counter written for G9 and the first run's simulator agree: on 2,000,000 fresh shots each of toric-12 at p = 0.04 they count 0.195% and 0.200% failed blocks, one standard error apart; the 0.206% against 0.180% printed at the foot of followup-results.txt was chance
promote: no - a check of the tools

### L3 look
claim: at p = 0.03 the two 384-qubit codes cannot be told apart (3 and 4 failed blocks of 1,000,000)
promote: no - too few failures; a lower-noise comparison needs another method than counting

## Prose

All three follow-ups held, on data computed after they were sealed (a rented 32-core machine, 115 points in 14 minutes; its
self-test gave the same counts as the lab's machine, shot for shot).

G8. The tie that failed G4 does not last. At 4% noise the code on the hyperbolic surface's symmetries, [[384,14,16]], fails
1.74 times as often per stored qubit as the torus's [[384,12,24]] (200 failed blocks of 605,000 against 200 of 1,229,000);
two independent samples of the torus code differ by 1%. At 5% the ratio was 0.98 (1.23 by the independent check). So the
shorter distance begins to tell just below 5%, and the gap should widen as noise falls, though below 4% neither code fails
often enough to count (L3).

G9. Counting the share of stored qubits corrupted, instead of failed blocks, shrinks the gross code's saving over the plain
torus code but does not remove it: at 4% noise it is matched by the toric code of side 8, at 64 qubits per stored qubit
against its 12, a saving of 5.3 times. By the usual count the same data give side 12 and 12 times (summary.txt table B).
The control came out at 1.78, not 1: the second sample of toric-12 happened to be 6% lower than the first, so the
procedure stepped to the next size. That is the grain of the measure: sizes come in steps.

G10. Counted in whole blocks, the hyperbolic surface code does need cleaner qubits: the two largest cross at 2.75% noise,
the torus at 10.6%. This is G1's claim in the published measure, and it agrees with the published threshold of about 2.5%.
