# The most efficient way to correct errors, under circuit noise: predictions

study: circuit
written: 2026-12-26
seen: everything of stage 1 (README.md). Of circuit noise: CIRCUIT-REVIEW.md and its logs, which hold, with d cycles for each code, the failures of 60 shots of each of eight bicycle and two-block codes (the seven of this run and two-block [[336,10,14]]) at p = 0.004 and 0.006 (large codes: 0 to 2 of 60 at 0.004, 23 to 39 of 60 at 0.006), the gross code at 0.003 and 0.004 and [[72,12,6]] at 0.003 to 0.005 in thousands of shots, and the surface builder's tables (torus with the 6-step round at p = 0.007 and above; torus with the 10-step round at 0.002 to 0.006; hyperbolic codes with noisy checks but no circuit; twelve timing rows at p = 0.002). One timing run of [[384,12,24]] at p = 0.005 with 12 cycles, 6 shots, whose failure count I masked before reading. Not seen: any failure count at p = 0.005 for a code larger than [[72,12,6]]; any failure rate with 12 cycles for a code whose distance is not 12; any rate of a torus code with the 6-step round below p = 0.007; any rate of a hyperbolic code under circuit noise beyond the timing rows.
searched: yes: the searches of stage 1 (VALIDATION.md: Bravyi and others 2024 for the bicycle codes under this noise; Breuckmann and others for hyperbolic codes with noisy checks). I found no published circuit-noise figure for the census's codes, for the two-block codes, or for these hyperbolic codes.
runs: run_circuit.py -> circuit-results.txt

Circuit noise, at one rate p = 0.005: after every CNOT one of the 15 two-qubit Paulis, each with probability p/15; a
waiting qubit suffers X, Y or Z, each p/3; a helper is prepared wrongly with probability p and read wrongly with
probability p. This is the noise of Bravyi and others, built by circuit_bb.py and circuit_surface.py, both checked in
CIRCUIT-REVIEW.md.

The run, fixed here. **Every code gets 12 cycles**, not its distance in cycles as the paper has it: with the paper's count
the 24-cycle codes take four times as long and three times the memory, and the machine and hours agreed do not hold them.
A rate per cycle here can be set beside the paper's only for the gross code, whose distance is 12.

- Bicycle and two-block codes: circuit_bb.memory(code, 12, 0.005, "both", extra_cycle=True), which counts a shot as failed
  when either kind of error changes anything stored; the paper's decoder (BP-OSD, min-sum, 10,000 iterations, combination
  sweep of order 7, the two kinds apart). 4,000 shots of each of [[288,12,18]], [[294,10,20]], [[310,10,22]],
  [[360,12,24]], [[384,12,24]] and the two-block [[384,14,16]], in 100 lots of 40 with seeds 5000 to 5099; the gross code
  [[144,12,12]] 6,000 shots in 40 lots of 150, seeds 5000 to 5039.
- Surface codes: circuit_surface.circuit_noise with the interleaved 6-step round, 12 rounds, matching; bit flips (basis Z)
  and phase flips (basis X) are separate experiments, and a block's failure is taken as 1 - (1 - P_Z)(1 - P_X), as if the
  two were independent. Toric codes of side 4, 6, 8, 10, 12, 16: 1,000,000 shots a basis in 10 lots, seeds 7000 to 7009.
  hyperbolic-330 and hyperbolic-900: 20,000 shots a basis in 4 lots, seeds 7000 to 7003.
- A block's failure P is (failures + 0.5) / (shots + 1) over every lot that finished. Its rate per cycle is
  1 - (1 - P)^(1/12), and the **rate** below is per cycle and per stored qubit: 1 - (1 - rate per cycle)^(1/k).
- Lots are taken in turn over the codes, so that all advance together. The machine is rented for five hours; no new lot
  starts in its last half hour. A line is worked out from the lots that finished, and is left open if a code it needs has
  under 1,500 shots (surface codes: under half their lots).
- "Odd lots" and "even lots" are a code's lots with odd and even seeds: two independent samples of it, for the controls.
- Qubits per stored qubit count one helper for each check: (n + checks) / k. The gross code's is 24.

### D2 derived
claim: the gross code at p = 0.005 fails per cycle within half of the paper's fitted curve, 0.0155
type: exact
test: gross_curve_miss <= 0.5
data: bicycle-144-12-12, the block's rate per cycle over all its lots, divided by 0.0155, less 1, in absolute value
checked_on_seen: the same builder and decoder gave 0.71 of the paper's curve at p = 0.003 (82 failures of 25,000) and 0.90 at 0.004 (134 of 4,000), with 12 cycles, which is this code's distance
new: known (Bravyi, Cross, Gambetta, Maslov, Rall and Yoder 2024, the curve fitted to their figure 3)
if_fails: fix - the builder, the decoder's use or my count of a failure is wrong at this noise, and nothing below can be believed

### H1 guess p=85
claim: more distance still buys fewer failures when the circuit is noisy: [[384,12,24]] has under half the gross code's rate
type: rate
test: rate_384_over_gross_circuit < 0.5
data: bicycle-384-12-24 and bicycle-144-12-12, all lots
fresh: no failure count of [[384,12,24]] under circuit noise had been seen by me except 0 of 60 at p = 0.004 with 24 cycles and a shortened decoder
null: the same ratio between the gross code's odd lots and its even lots, which keeps code, circuit and decoder and leaves only sampling
null_value: 1
new: implicit (the paper's curves put [[288,12,18]] at 0.29 of the gross code at this noise, with their own numbers of cycles)
if_fails: drop - the distance the census searches for does not show as protection at the one noise level where it can be counted

### H2 guess p=55
claim: one of the census's own finds does better than every published code it was run beside: the lowest rate among [[294,10,20]], [[310,10,22]] and [[384,12,24]] is under 0.8 of the lowest among [[144,12,12]], [[288,12,18]] and [[360,12,24]]
type: rate
test: best_census_over_best_published_circuit < 0.8
data: those six codes, all lots
fresh: none of their failure counts at p = 0.005 had been seen; at 0.004 the five large ones showed 0 or 1 failure of 60 and at 0.006 between 26 and 39 of 60, with their distances in cycles
null: the same ratio between the odd lots and the even lots of [[360,12,24]]
null_value: 1
new: open
if_fails: amend - under circuit noise, with the order of gates the paper chose for its own codes, the census's finds give no measurable gain over the published codes

### H3 guess p=65
claim: the code on the hyperbolic surface's symmetries falls behind the torus's under circuit noise: [[384,14,16]] has at least 1.5 times the rate of [[384,12,24]]
type: rate
test: rate_twoblock384_over_bicycle384_circuit >= 1.5
data: two-block-384-14-16 and bicycle-384-12-24, all lots
fresh: neither code's failure count at p = 0.005 had been seen; my bounds on their circuits' distances (at most 15 and at most 23) had
null: the same ratio between the odd lots and the even lots of [[384,12,24]]
null_value: 1
new: open
if_fails: amend - at the noise where they can be counted the two are equals under circuit noise too, with two more qubits stored in the same 384

### H4 guess p=75
claim: the saving over the plain code survives noisy circuits: to do as well as the gross code a toric code needs at least 8 times its qubits per stored qubit, helpers counted
type: rate
test: toric_overhead_ratio_circuit >= 8
data: bicycle-144-12-12 and toric codes of side 4, 6, 8, 10, 12, 16; the ratio is 2*L*L/24 for the smallest side L whose rate is at or below the gross code's (2*16*16/24 if none is)
fresh: no rate of a toric code with the 6-step round at p = 0.005 had been seen (the table I read began at 0.007), nor the gross code's at 0.005
null: the same procedure with toric-12's odd lots in the gross code's place and the toric codes' even lots to match it, its cost taken as 288, which keeps the procedure and removes the difference between the codes
null_value: 1
new: implicit (Bravyi and others: "more than 10X" fewer qubits than the surface code, claimed at p = 0.001)
if_fails: drop - at this noise the gross code's saving over the plain code is not there once the circuits are noisy

### H5 guess p=85
claim: at this noise the hyperbolic surface code is over its edge: the larger block, hyperbolic-900, fails more often per cycle than the smaller, hyperbolic-330
type: rate
test: hyperbolic_900_over_330_block_circuit > 1
data: hyperbolic-330 and hyperbolic-900, the block's rate per cycle (not divided among the stored qubits), all lots
fresh: no failure rate of a hyperbolic code under circuit noise had been seen but four timing rows at p = 0.002 (hyperbolic-900: 2 and 14 failures of 600)
null: the same ratio on the torus, toric-12 over toric-8, with the same round, decoder and noise, which keeps everything but the curvature
null_value: 0.5
new: implicit (with noisy checks and no circuit this family's sizes cross near 1.3% and the torus's near 2.9%; a circuit lowers both about fourfold)
if_fails: drop - the reading that the hyperbolic surface cannot store qubits at the noise of today's machines goes

### H6 guess p=85
claim: under circuit noise the efficient code costs thousands of times more to decode: one shot of the gross code takes at least 5,000 times as long as one shot of the toric code of side 12
type: rate
test: decode_time_gross_over_toric12_circuit >= 5000
data: mean seconds inside the decoder per shot over all lots, on the rented machine with its other lots running: the gross code (both kinds of error) over toric-12 (its two bases added)
fresh: neither time at p = 0.005 had been seen; the gross code took 0.7 s a shot at p = 0.004 and 2.5 s at 0.006, and toric-12 0.00002 s a basis at p = 0.002
null: the same ratio between the gross code's odd lots and its even lots
null_value: 1
new: implicit (the review's timings at other noise levels)
if_fails: amend - the decoding gap under circuit noise is hundreds of times, not thousands
