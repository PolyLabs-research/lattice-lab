# The most efficient way to correct errors, under simple noise: three follow-ups

study: efficiency-amendment-1
written: 2026-12-25
amends: efficiency-predictions.md sha256 489a088f52a2b07a67e9769998c45b8724c2c31873fe40342e0954ed7b4a7ad0
seen: all of simple-results.txt (every rate of the sealed run); per-qubit.txt (the share of stored qubits corrupted, for toric-12 and the gross code at p = 0.05 and 0.03, bicycle-384 at 0.06, the two-block code at 0.05, hyperbolic-330 and hyperbolic-900 at 0.06, 0.03 and 0.02); my independent check of G4 (138 and 96 failures of 30,000 at p = 0.05); the first rows of the frontier look (toric-4, toric-6 and toric-8 at p = 0.01, 0.02, 0.03 and toric-10 at 0.01). Not seen: any rate at p = 0.04 for a bicycle, two-block or toric code; any rate of hyperbolic-3720 (the frontier look will compute three of them while this run waits; I have not read those rows and this run does not use them).
searched: yes: the searches of the first file. Nothing new was searched for these three.
runs: run_followup.py -> followup-results.txt

Two of the first file's guesses failed and one of its held results depends on how a failure is counted. Each of the three
below follows one of those, as a new id on data not yet computed; the first marks stand.

Noise, decoders and settings are those of the first file and RUN-PLAN.md, with these additions, fixed here before the run.
BP-OSD points at p = 0.04 run until 200 failed blocks or 1,500,000 shots, each scaling, and the lower rate is taken.
Matching points run until 400 failed blocks or 2,000,000 shots. Seeds: 1, and 2 for the second samples the controls need.
The "share" of G9 is counted by a sampler of its own (run_followup.py), in batches of 1,000 shots, until 400 failed blocks
(matching) or 200 (BP-OSD) or 2,000,000 shots: over all shots, the number of stored qubits changed by either kind of flip,
divided by shots times k, the stored qubits being those of the basis that catalogue.logicals gives. A "block rate" in G10 is
(failures + 0.5) / (shots + 1) with no division by k, and a crossing is defined as in the first file, on block rates.

### G8 guess p=55
follows: G4
claim: the tie at p = 0.05 between the hyperbolic-symmetry code [[384,14,16]] and the torus code [[384,12,24]] does not last: at p = 0.04 the first fails at least 1.3 times as often per stored qubit
type: rate
test: rate_twoblock384_over_bicycle384_at_004 >= 1.3
data: two-block-384-14-16 and bicycle-384-12-24, BP-OSD, p = 0.04, seed 1
fresh: no rate of either code below p = 0.05 had been computed by me or shown to me
null: the same ratio in the same run between two independent samples of the torus code itself (seed 2 over seed 1), which keeps code, decoder and noise and leaves only sampling
null_value: 1
new: implicit (at low enough noise the failure rate is set by the distance, 16 against 24; whether that has begun by p = 0.04 is not implied)
if_fails: amend - as far down as these simulations reach, the code on the hyperbolic surface's symmetries is the torus code's equal, with two more qubits stored in the same 384

### G9 guess p=85
follows: G3
claim: the saving over the plain torus code survives a stricter count: counting the share of stored qubits corrupted, a toric code still needs at least 4 times the gross code's qubits per stored qubit to do as well at p = 0.04
type: rate
test: toric_overhead_ratio_by_share >= 4
data: bicycle-144-12-12 with BP-OSD (the lower share of the two scalings) and toric-6, 8, 10, 12, 16, 20 with matching at p = 0.04; the ratio is L*L/12 for the smallest L whose share is at or below the gross code's (20*20/12 if none is)
fresh: no share at p = 0.04 had been computed; the shares at p = 0.05 and 0.03 in per-qubit.txt and the toric rates at 0.03 in the frontier look had been seen, so the outcome can be roughly interpolated and this is close to a check
null: the same procedure in the same run with toric-12 in the gross code's place, its share taken from a second, independent sample (seed 2) and its cost 144, which keeps the procedure and removes the difference between the codes
null_value: 1
new: implicit (a failed block of the gross code loses about 6 of its 12 stored qubits, so its share is about 6 times the usual per-qubit rate, which costs the toric code a step or two of size)
if_fails: amend - the gross code's saving over the plain code under simple noise is mostly an effect of counting a failed block once however many stored qubits it loses

### G10 guess p=95
follows: G1
claim: counted in whole blocks, as the published thresholds are, the hyperbolic surface code does need much cleaner qubits than the torus: the block rates of hyperbolic-900 and hyperbolic-3720 cross at or below 0.045
type: rate
test: hyperbolic_block_crossing <= 0.045
data: hyperbolic-900 and hyperbolic-3720 (squares), matching, p in 0.01, 0.015, 0.02, 0.025, 0.03, 0.035, 0.04, 0.045, 0.05, 0.06; hyperbolic-900's counts are those of the first run
fresh: no rate of hyperbolic-3720 had been computed by me or shown to me; the block rates of hyperbolic-330 and hyperbolic-900 had been seen to cross near 0.02
null: the same crossing of block rates measured with the same program and decoder on the torus (toric-8 and toric-16, the first run's counts), which keeps everything but the curvature
null_value: 0.103
new: known (Breuckmann and Terhal 2016: a threshold near 0.025 for this family with perfect checks)
if_fails: drop - the reading that the hyperbolic surface pays for its storage with a need for cleaner qubits goes, in the published measure as well as in mine
