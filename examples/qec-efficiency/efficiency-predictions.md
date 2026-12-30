# The most efficient way to correct errors, under simple noise: predictions

study: efficiency
written: 2026-12-25
seen: every code's n, k and distance; web-search summaries of published thresholds (toric 10.3% with perfect checks and 2.9% with noisy ones, hyperbolic squares 1.3% with noisy ones) and of decoder timings for the gross code. No failure rate, threshold, timing or circuit distance from this study's own simulators had been seen by the author: build agents had run validation and timing jobs before a restart, and their reports were unread when this was sealed.
searched: yes: web searches earlier in this session for hyperbolic surface-code thresholds (Breuckmann and Terhal 2016; Breuckmann and others 2017), bicycle codes (Bravyi and others 2024), two-block codes over other groups (Lin and Pryadko 2024; "Bicycle Race" 2026), decoders (BP-OSD, relay-BP, matching). I found no published comparison of all four families under one noise model and one normalisation.
runs: run_simple.py -> simple-results.txt

This replaces the format of PREDICTIONS.md (hashed 16:05, before any simulator existed) with the stricter one of
loop/PROTOCOL.md, and keeps its directions: F1 is D1, F3 is G1, F4 is G2, F5 is G3, F6 is G4, F8 is G3 with G6. F7 was about
circuit noise and is restated here for simple noise as G5. G7 is new. F2 and anything else about circuit noise will be
sealed in a file of its own before those runs.

Simple noise: every data qubit suffers a bit flip with probability p and, independently, a phase flip with probability p;
checks are read perfectly. A block fails when, after the decoder's correction, any stored qubit has been changed, by either
kind of flip. "Rate" below is the rate per stored qubit, 1 - (1 - P)^(1/k), with the block's P estimated as
(failures + 0.5) / (shots + 1). Toric and hyperbolic codes are decoded by matching, bicycle and two-block codes by BP-OSD.
A "crossing" of a smaller and a larger code of one family is the p at which the larger stops failing less often than the
smaller, by straight-line interpolation of the logarithm of the ratio of their rates between neighbouring grid points; it
is the lowest grid point if the larger is worse everywhere, and reported as above the grid if it is better everywhere.

### D1 derived
claim: the toric code's sizes 8 and 16 cross within 0.008 of the published threshold 0.103
type: exact
test: toric_crossing_miss <= 0.008
data: toric-8 and toric-16, matching, p in 0.07, 0.08, 0.09, 0.10, 0.11, 0.12
checked_on_seen: the published threshold for this decoder and noise is 0.1031, which is 0.0001 from 0.103
new: known (Dennis, Kitaev, Landahl and Preskill 2002; Wang, Harrington and Preskill 2003)
if_fails: fix - the simulator, the decoder's use or the failure test is wrong, and nothing else here can be believed

### G1 guess p=75
claim: hyperbolic surface codes need much cleaner qubits than the torus: their crossing is at or below 0.045
type: rate
test: hyperbolic_crossing <= 0.045
data: hyperbolic-330 and hyperbolic-900 (squares), matching, p in 0.01, 0.015, 0.02, 0.025, 0.03, 0.035, 0.04, 0.045, 0.05, 0.06
fresh: no failure rate of any hyperbolic code under any noise had been computed by me or shown to me
null: the same crossing measured in the same run, with the same program and decoder, on the torus (toric-8 and toric-16), which keeps everything but the curvature
null_value: 0.103
new: known (Breuckmann and Terhal 2016 give a threshold for this family with perfect checks; I recall about 0.025 and had not checked it)
if_fails: drop - the reading that the hyperbolic surface pays for its storage with a need for cleaner qubits goes

### G2 guess p=75
claim: among the census's kind of code more distance means far fewer failures: at p = 0.05 the [[384,12,24]] code's rate is under half the gross code's
type: rate
test: rate_384_over_144 < 0.5
data: bicycle-384-12-24 and bicycle-144-12-12, BP-OSD, p = 0.05, shots until the gross code has 100 failures
fresh: no failure rate of any bicycle code had been computed by me or shown to me
null: the same ratio in the same run for two published codes of equal distance 10, [[108,8,10]] over [[90,8,10]], which keeps the family and decoder and removes the difference in distance
null_value: 1
new: implicit (below threshold the failure rate falls with distance)
if_fails: amend - under BP-OSD at this noise the distance found by the census does not buy what it promises

### G3 guess p=65
claim: to fail as rarely per stored qubit as the gross code at p = 0.05, a toric code needs at least 8 times as many qubits per stored qubit
type: rate
test: toric_overhead_ratio >= 8
data: toric-6, 8, 10, 12, 16, 20 with matching and bicycle-144-12-12 with BP-OSD at p = 0.05; the ratio is L*L/12 for the smallest L whose rate is at or below the gross code's (20*20/12 if none is)
fresh: no failure rate of a toric or bicycle code had been computed by me or shown to me
null: the same procedure in the same run with toric-12 in the gross code's place, its rate taken from a second, independent sample, which keeps the procedure and removes the difference between the codes
null_value: 1
new: implicit (Bravyi and others report about ten times fewer qubits than the surface code, under circuit noise)
if_fails: drop - the saving over the plain code does not show under simple noise with these decoders

### G4 guess p=85
claim: the best code on a hyperbolic surface's own symmetries, [[384,14,16]], fails at least twice as often per stored qubit as the torus's [[384,12,24]] at p = 0.05
type: rate
test: rate_twoblock384_over_bicycle384 >= 2
data: twoblock-384-14-16 and bicycle-384-12-24, BP-OSD, p = 0.05
fresh: no failure rate of either code had been computed by me or shown to me
null: the same ratio in the same run for two torus codes of equal distance 24 and nearly equal size, [[360,12,24]] over [[384,12,24]]
null_value: 1
new: implicit (distance 16 against 24)
if_fails: amend - on paper the torus code is far ahead, under noise it is not

### G5 guess p=75
claim: working out one correction for the gross code by BP-OSD takes at least 10 times as long as for a toric code of the same distance by matching
type: rate
test: decode_time_gross_over_toric12 >= 10
data: mean decoding seconds per shot at p = 0.05, bicycle-144-12-12 with BP-OSD against toric-12 with matching, the same machine and run
fresh: no decoding time from this study's programs had been seen by me
null: the same ratio in the same run between two samples of the gross code with BP-OSD under different seeds, which keeps code and decoder and leaves only the noise of timing
null_value: 1
new: implicit (matching is nearly linear in size; the ordered-statistics repair is cubic)
if_fails: drop - the reading that the efficient codes pay with slow decoding goes, at least for simple noise

### G6 guess p=55
claim: one of the census's own finds does better than every published code: at p = 0.06 the lowest rate among [[294,10,20]], [[310,10,22]] and [[384,12,24]] is under 0.8 of the lowest among [[72,12,6]], [[90,8,10]], [[108,8,10]], [[144,12,12]], [[288,12,18]] and [[360,12,24]]
type: rate
test: best_census_over_best_published < 0.8
data: those nine codes, BP-OSD, p = 0.06
fresh: no failure rate of any of them had been computed by me or shown to me
null: the same ratio in the same run between two independent samples of [[360,12,24]]
null_value: 1
new: open
if_fails: amend - under simple noise the census's finds give no measurable gain over the published codes

### G7 guess p=85
claim: at low noise the hyperbolic surface is the more efficient plain code: at p = 0.01 the [[1800,182,10]] code, at 9.9 qubits per stored qubit, fails under half as often per stored qubit as the toric code of side 4, at 16
type: rate
test: rate_hyperbolic900_over_toric4 < 0.5
data: hyperbolic-900 and toric-4, matching, p = 0.01
fresh: no failure rate of either had been computed by me or shown to me
null: the same ratio in the same run between two independent samples of toric-4
null_value: 1
new: implicit (Breuckmann and others: these codes keep a constant share stored while their distance grows)
if_fails: drop - the hyperbolic surface's one advantage, storing a tenth of its qubits, is not worth having even at low noise
