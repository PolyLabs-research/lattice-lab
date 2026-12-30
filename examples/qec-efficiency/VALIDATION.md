# Published numbers the simulators must reproduce

**Status: 2026-12-25. Collected by an AI model from the papers; nothing in this file was simulated
here.** It goes with [PREDICTIONS.md](PREDICTIONS.md): before any new number from this directory is
believed, the pipeline has to give the known ones below. The tables that a program can use are in
[published.json](published.json), and `tests/test_qec_efficiency_published.py` checks that those
numbers agree with each other (8 tests, all pass).

**How sure, in the last column of every table.**

- **paper**: I read it in the paper itself: the arXiv HTML, the TeX source from arXiv, or the
  authors' own published script.
- **figure**: read off the paper's own figure. *Ruled* means from the marker positions in the
  vector file with the grid lines as the ruler (good to a few percent; where the paper also prints
  the value, the two agree). *By eye* means off the picture.
- **second-hand**: read in another paper that quotes it, or in a page summary made by a fetching
  tool.
- **summary**: from a search summary only.

Section 7 lists what I ran and section 6 what I could not find.

## 0. Six ways a correct simulator will disagree with a published number

Each of these is a difference of definition, not a bug. Each is large enough to break a
"within a factor of 2" test.

1. **One kind of error or both.** Bravyi and others count a failure when the leftover error
   changes any stored qubit in any way, X or Z. A Stim memory experiment in one basis sees one kind
   only. Several later papers report one basis and still call the result the logical error rate.
2. **Per block, per cycle.** The published bicycle rates are for the whole block of k stored
   qubits, per syndrome cycle: 1 - (1 - P)^(1/d) after d cycles. They are not per stored qubit.
   PREDICTIONS.md's per-stored-qubit rate is this project's own measure.
3. **Which waits are noisy.** The bicycle cycle has 2n places where a data qubit waits, and each
   is noisy. A widely used public circuit builder has n. At these noise levels the failure rate goes
   as about the fifth or sixth power of the noise, so a tenth fewer faults is nearly a halving.
4. **The scaling factor in belief propagation.** On the gross code with perfect checks at p = 2%,
   changing the min-sum scaling factor from 0.5 to 0.625 raises the failure rate 8.5 times, with
   everything else the same (section 4). The installed `ldpc` defaults to 1.0.
5. **Which version.** arXiv:2308.07915 was revised in February 2024 "after fixing a bug in the
   simulation software". Version 2 and the Nature paper have the same table. I did not read
   version 1. Its abstract's threshold (0.8%) survives in the arXiv abstract of version 2; the
   Nature abstract says 0.7% and the body of both says "close to 0.007".
6. **Small tori, even sizes, and time that wraps round.** The 10.3% and 2.9% thresholds come from
   fits to large sizes. Even sizes fail slightly more often than odd ones, so curves for sides 8,
   12 and 16 should cross a little above 10.3%. The 2.93% figure is for a lattice that is periodic
   in time as well as in space.

## 1. The toric and surface code: thresholds

In every row p is the chance of one kind of flip on one qubit, unless the row says otherwise.

| Id | What | Value | Exact conditions | Source | How sure |
|---|---|---|---|---|---|
| T1 | Toric code, perfect checks, matching | **10.31% ± 0.01%** | L x L torus, 2L^2 qubits. Z flips only, each qubit with probability p. One decoding by minimum-weight matching, a tie broken at random. A sample fails if error plus correction wraps the torus in either direction, so the failure rate tends to 3/4 above threshold, not 1/2. 10^6 samples a point, sizes 2 to 42, p from 10.0% to 10.7%. Even sizes alone (22 to 42) fit 10.330% ± 0.002%, odd alone (21 to 37) 10.261% ± 0.003%. With a finite-size term both give 10.31%: the term for even L is +0.165 L^(-1/0.71), which lifts small even sizes. | [Wang, Harrington, Preskill, quant-ph/0207088](https://arxiv.org/abs/quant-ph/0207088), eqs. 41 to 46 | paper |
| T2 | Toric code, perfect checks, the best possible decoder | 10.93% ± 0.02% | The Nishimori point of the random-bond Ising model (Merz and Chalker). No matching decoder reaches it. | quoted in the same paper, eq. 48 | second-hand |
| T3 | Toric code, perfect checks, BP-OSD | **9.9% ± 0.2%** with combination sweep; **9.2% ± 0.2%** with order-0 repair; belief propagation alone has no threshold | Toric [[2d^2, 2, d]] for d = 9, 11, 13, 15. X flips only at rate p, decoded with H_Z. Min-sum, scaling factor 1 - 2^(-iteration), at most n iterations, repair called only when belief propagation has not converged. Combination sweep with search depth 60. Failure if the leftover error anticommutes with any logical Z. | [Roffe, White, Burton, Campbell, arXiv:2005.07016](https://arxiv.org/abs/2005.07016), Table III and appendix C | paper |
| T4 | Toric code, noisy checks, matching | **2.93% ± 0.02%** | L^3 lattice on a 3-torus: L rounds, and the last round joined to the first. Each qubit flips with probability p before each round and each check reads wrong with the same probability. Z only. Fails if the leftover loop wraps in any of the three directions (tends to 7/8). Sizes 9 to 16; even sizes alone fit 2.937%, odd 2.900%. | the same paper as T1, eqs. 51 and 52 | paper |
| T5 | Planar code, perfect checks, matching | 10.30% ± 0.01% | Odd d from 9 to 17, about 10^6 samples a point. | [Stephens, arXiv:1311.5003](https://arxiv.org/abs/1311.5003), eq. 6 | paper |
| T6 | Planar code, noisy checks, matching | 2.90% ± 0.01% | A Pauli error with probability p on every qubit, helpers included, each round; d rounds. | the same, eq. 8 | paper |
| T7 | Planar code, circuit noise, matching | **0.502%** (eight-step cycle), **0.672%** (six-step), **0.846%** (five-step), each ± 0.001% | Every one-qubit gate, waits included, fails with probability p into X, Y or Z at random. Every CNOT fails with probability p into one of the 15 two-qubit Paulis. Preparation and measurement give the wrong state or answer with probability p. d rounds, odd d from 9 to 17. Matching with weights that account for the pairs a CNOT fault trips. The six-step cycle prepares helpers in \|0> or \|+>, does four CNOTs and measures in Z or X: the gate set of the bicycle paper. The paper argues the toric code has the same threshold and does not test it. | the same, eqs. 10 to 15 | paper |
| T8 | The same with waits and readout a little cleaner | 0.576%, 0.749%, 0.905% | One-qubit faults at 4p/5, preparation and measurement at 2p/3. | the same, eqs. 16 to 21 | paper |
| T9 | Toric code, circuit noise, matching | about 0.60% | Curves for sizes 4 to 20 cross "at approximately p = 6.0 x 10^-3" in mean time to failure. I did not read the noise model closely. | [Fowler, Stephens, Groszkowski, arXiv:0803.0272](https://arxiv.org/abs/0803.0272), fig. 26 | paper |
| T10 | Surface code, circuit noise, matching with better weights | 1.1% to 1.4% | "Depending on the exact error model"; the 1.4% has waits a thousand times cleaner than CNOTs. | [Wang, Fowler, Hollenberg, arXiv:1009.3686](https://arxiv.org/abs/1009.3686), conclusion | paper |
| T11 | Rotated surface code, circuit noise, four decoders | matching 0.817(5)%, weighted union-find 0.795(1)%, belief-matching 0.940(3)%, belief-find 0.937(2)% | CNOT faults p/15 each, waits p/3 each, preparation and measurement flips at 2p/3, a perfect first and last round, L rounds. Gentler than T7's model. | [Higgott and others, arXiv:2203.04948](https://arxiv.org/abs/2203.04948), figs. 4 and 5, appendix D | paper |
| T12 | Rotated surface code, Stim's own circuit, BP-OSD | "close to 0.7%" for both BP-OSD and BP with localised repair | `surface_code:rotated_memory_z`, d rounds, one noise level p on every gate. The paper's stated default is min-sum, 30 iterations, scaling factor 0.625, parallel schedule; I did not confirm that the BP-OSD curve used it. | [Hillmann and others, arXiv:2406.18655](https://arxiv.org/abs/2406.18655), fig. 4 and methods | paper |
| T13 | Rotated surface code, correlated matching, two noise models | 0.5% to 0.7% (uniform six-step model), 0.3% to 0.5% (a superconducting-style model) | Stated as ranges. | [Gidney, Newman, Fowler, Broughton, arXiv:2108.10457](https://arxiv.org/abs/2108.10457), abstract and results | paper |

**For F1.** The target is T1. Sides 8, 12 and 16 are all even, so by T1's finite-size term the
three curves should cross above 10.31%, inside F1's window of 9.5% to 11%. I did not compute how
far above: the paper prints the correction's constants and not the slope it must be set against.
Count failures as T1 does (one kind of flip, either stored qubit). PyMatching breaks ties by a
fixed rule where T1 breaks them at random, which matters most at small even sizes.

**For BP-OSD on the torus.** T3 is the only published figure I found. It is 0.4 points below
matching, so a BP-OSD crossing near 9.9% is right and one at 10.3% would be suspicious.

## 2. Hyperbolic surface codes, five squares at a corner

The published family puts Z-type checks on the squares (weight 4) and X-type checks on the corners
(weight 5). That is `catalogue.py`'s convention too: `hx` rows are corners, `hz` rows are cells.
The two kinds of logical operator have different least weights, so the two kinds of error must be
decoded and reported apart.

| n | k | Least weight, logical Z | Least weight, logical X | Number of least-weight logical Z | Number of least-weight logical X |
|---|---|---|---|---|---|
| 60 | 8 | 4 | 6 | 30 | 90 |
| 160 | 18 | 6 | 8 | 320 | 500 |
| 360 | 38 | 8 | 8 | 5,670 | 90 |
| 1800 | 182 | 10 | 10 | 31,320 | 180 |

Source: [Breuckmann, Vuillot, Campbell, Krishna, Terhal,
arXiv:1703.00590](https://arxiv.org/abs/1703.00590),
Table 1 and Table B1. How sure: paper. The first paper,
[Breuckmann and Terhal, arXiv:1506.04029](https://arxiv.org/abs/1506.04029), Table I, lists a second
code with distance 10, [[1920, 194, 10]], whose shortest loops are 12 one way and 10 the other.
**The counts are a test for the catalogue**: a surface of 30 squares that is the published code has
exactly 30 loops of 4 sides that do not bound, and 90 of 6 the other way. The census's
[[660, 68, 8]] and [[7440, 746, 12]] are not in either paper.

| Id | What | Value | Exact conditions | Source | How sure |
|---|---|---|---|---|---|
| H1 | Perfect checks, matching: where the curves cross | **"around 2.5%"** in the second paper's words; the first paper itself says only **"between 1% and 5%"** | Each qubit suffers an X with probability p and a Z with probability p. Matching on the lattice and on its dual. The failure rate is for any stored qubit, both kinds counted: it tends to 1 - (1/2)^(2k). 4 x 10^4 samples a point. Codes with n = 60, 160, 360, 1800. The first three curves cross; the n = 1800 curve does not cross them, and the paper calls the data "somewhat inconclusive". | [arXiv:1506.04029](https://arxiv.org/abs/1506.04029), section IV-B and fig. 8; "2.5%" is [arXiv:1703.00590](https://arxiv.org/abs/1703.00590), section 2.2, citing it | paper |
| H2 | Noisy checks, matching: where the curves cross | **about 1.3%**; "the three largest codes seem to cross between 1.3% and 1.55%" | Z flips only. Each qubit flips with probability p before each round, each check reads wrong with probability q = p. T = d rounds, then one perfect round. Matching in the stack of T + 1 copies, every step of weight 1. Plotted: the rate per round, 1 - (1 - P)^(1/T), with P the chance that any stored qubit fails, against p, with the line rate = p drawn in. | [arXiv:1703.00590](https://arxiv.org/abs/1703.00590), abstract, section 2.2, fig. 8 | paper |
| H3 | Noisy checks: largest p at which the block fails with probability at most 10^-5 after d rounds | [[60, 8, 4]]: **1.5 x 10^-4**; [[160, 18, 6]]: **9.5 x 10^-4**; [[360, 38, 8]]: **1.5 x 10^-3** | As H2. | the same, eq. 5 | paper |
| H4 | The torus beside it, noisy checks, p = 1.5 x 10^-3 | 19 tori of side 3 (342 qubits), 3 rounds: any of 38 stored qubits fails with probability (6.8 ± 0.7) x 10^-3. Side 4 (608 qubits), 4 rounds: (9.3 ± 0.6) x 10^-3. Tilted torus of side 4 (304 qubits): (2.3 ± 0.1) x 10^-2. Tilted, side 6 (684 qubits), 6 rounds: (7.0 ± 0.2) x 10^-4. | As H2; the tilted torus has L^2 qubits and distance L. One torus alone is then 3.6 x 10^-4 at side 3 and 4.9 x 10^-4 at side 4 (my arithmetic, 1 - (1 - P)^(1/19)). | the same, section 3 | paper |
| H5 | Squares cut into l x l smaller squares, perfect checks | [[60, 8, 4]], [[640, 18, 12]] and [[3240, 38, 24]] cross "around 7.9%" | As H1 but one kind of error, I believe; not checked. | the same, fig. 6 | paper |

**For F3.** H1 is the target, and it is loose: the paper's own claim is a range of 1% to 5%, and
its largest code does not cross the others. F3's window of 1.5% to 4.5% sits inside that range.
H4 is the cheapest published number for the matching route with noisy checks: one small torus, a
few rounds.

No published failure rate for [[60, 8, 4]] or [[1800, 182, 10]] at a stated p was found beyond H3:
the curves are in figures that are pictures, which I did not measure. No circuit-noise result for
this family was found at all (section 6).

## 3. Bivariate bicycle codes under circuit noise

Source for everything in 3.1 to 3.5 unless said: [Bravyi, Cross, Gambetta, Maslov, Rall, Yoder,
arXiv:2308.07915](https://arxiv.org/abs/2308.07915) version 2, which is Nature 627, 778 (2024). I
read the HTML and the TeX source, and the authors' script at
[github.com/sbravyi/BivariateBicycleCodes](https://github.com/sbravyi/BivariateBicycleCodes).

### 3.1 The codes

x and y are shifts of the l x m torus with x^l = y^m = 1; H_X = [A | B], H_Z = [B^T | A^T]. **The
order in which the three terms are written matters**, because the circuit names them A1, A2, A3 and
B1, B2, B3.

| Code | l, m | A = A1 + A2 + A3 | B = B1 + B2 + B3 |
|---|---|---|---|
| [[72, 12, 6]] | 6, 6 | x^3 + y + y^2 | y^3 + x + x^2 |
| [[90, 8, 10]] | 15, 3 | x^9 + y + y^2 | 1 + x^2 + x^7 |
| [[108, 8, 10]] | 9, 6 | x^3 + y + y^2 | y^3 + x + x^2 |
| [[144, 12, 12]] | 12, 6 | x^3 + y + y^2 | y^3 + x + x^2 |
| [[288, 12, 18]] | 12, 12 | x^3 + y^2 + y^7 | y^3 + x + x^2 |
| [[360, 12, ≤ 24]] | 30, 6 | x^9 + y + y^2 | y^3 + x^25 + x^26 |
| [[756, 16, ≤ 34]] | 21, 18 | x^3 + y^10 + y^17 | y^5 + x^3 + x^19 |

How sure: paper (Table 3; the script has the same exponents for the first five).

The paper's shift matrix has its 1 in row i at column i + 1. `bb.py` puts row (i, j) of a monomial
x^p y^q at column (i - p, j - q), so its matrix for a monomial is the transpose of the paper's. The
two codes are the same code with every qubit and check at position (i, j) renamed (-i, -j), and
that renaming turns the paper's circuit into the same recipe read with `bb.py`'s matrices. I
argued this on paper and did not run it.

### 3.2 The syndrome cycle

Four registers of n/2 qubits: X-checks, left data, right data, Z-checks. "M(i)" is the column
where the matrix M has its 1 in row i; "M^T(i)" is the row where M has its 1 in column i. X-check
i acts on left qubits A1(i), A2(i), A3(i) and right qubits B1(i), B2(i), B3(i). Z-check i acts on
left qubits B1^T(i), B2^T(i), B3^T(i) and right qubits A1^T(i), A2^T(i), A3^T(i). Every line is
done for all i at once.

| Round | X-check i | Z-check i | Waiting data |
|---|---|---|---|
| 1 | prepared in \|+> | CNOT from right A1^T(i) onto the check | left block |
| 2 | CNOT from the check onto left A2(i) | CNOT from right A3^T(i) onto the check | none |
| 3 | CNOT from the check onto right B2(i) | CNOT from left B1^T(i) onto the check | none |
| 4 | CNOT from the check onto right B1(i) | CNOT from left B2^T(i) onto the check | none |
| 5 | CNOT from the check onto right B3(i) | CNOT from left B3^T(i) onto the check | none |
| 6 | CNOT from the check onto left A1(i) | CNOT from right A2^T(i) onto the check | none |
| 7 | CNOT from the check onto left A3(i) | measured in Z | right block |
| 8 | measured in X | prepared in \|0> | left and right blocks |

How sure: paper, four ways that agree: the paper's Table 5, its equation 9, the authors' script
(`sX = ['idle', 1, 4, 3, 5, 0, 2]`, `sZ = [3, 5, 0, 1, 2, 4, 'idle']` with a check's neighbours
numbered A1, A2, A3, B1, B2, B3 for X and B1^T, B2^T, B3^T, A1^T, A2^T, A3^T for Z), and the
independent Stim builder of section 3.6.

- X-checks are always the control and Z-checks always the target. A check qubit never waits.
- The Z-check's preparation in round 8 serves the next cycle, so the very first cycle needs the
  Z-checks prepared beforehand, and N cycles take 8N + 1 steps.
- Per cycle: 6n CNOTs, 2n waits, n preparations, n measurements. The paper counts 98n single
  faults per cycle: 15 x 6 + 3 x 2 + 1 + 1.
- The paper found 935 other orders of the same depth, and for [[144, 12, 12]] all 936 have circuit
  distance at most 10.

### 3.3 The noise

"The standard circuit-based depolarizing noise model". Every operation fails with probability p,
independently:

- a failed CNOT is the CNOT followed by one of the 15 non-identity Paulis on its two qubits, each
  equally likely;
- a failed preparation gives the orthogonal state;
- a failed measurement reports the wrong outcome;
- a failed wait applies X, Y or Z, each equally likely.

How sure: paper (section 6), and the script samples exactly this. The same model, in Stim's
words: a two-qubit depolarising channel of strength p after each CNOT, a one-qubit one of strength
p on each waiting data qubit, a flip of probability p after each preparation and before each
measurement.

### 3.4 The run and the decoder

- N = d cycles, starting from a perfect code state, then a noiseless reading of every check (the
  script appends two noiseless cycles).
- X-type and Z-type errors are decoded apart, each with its own matrix whose columns are the
  single faults, merged where they trip the same checks and have the same effect, with probabilities
  added. For [[144, 12, 12]] and 12 cycles the two matrices have 8,857 and 8,785 columns, at most
  6 entries in a column and 35 in a row.
- A trial fails if either decoding leaves a logical error: "any non-identity logical operator
  (there are 4^k - 1 choices)". The noise itself is sampled with all 15 CNOT Paulis and Y on
  waits, so the two decodings see correlated errors.
- Decoder, from the paper: "MIN-SUM belief propagation with the limit of 10,000 iterations and
  combination sweep version of OSD". From the script: `bp_method="ms"`, `max_iter=10000`,
  `ms_scaling_factor=0`, `osd_method="osd_cs"`, `osd_order=7`. **The order 7 and the scaling
  factor are in the script only.** A scaling factor of 0 meant, in the old `ldpc`, a factor that
  changes with the iteration. In the installed `ldpc` 2.4.1 it still does: one iteration on a
  7-bit example gave messages scaled by 0.5, which is 1 - 2^(-1) (I ran this; I checked the first
  iteration only).
- Reported: the rate per cycle for the block, p_L = 1 - (1 - P)^(1/N). "Pseudo-threshold" is the p
  where p_L = k p.
- All points but the lowest have at least 100 failures.

### 3.5 The published rates

| Code | Qubits with helpers | Circuit distance | Pseudo-threshold | Rate at p = 10^-3 | Rate at p = 10^-4 (extrapolated) | c0 | c1 | c2 |
|---|---|---|---|---|---|---|---|---|
| [[72, 12, 6]] | 144 | ≤ 6 | 0.0048 | 7 x 10^-5 | 7 x 10^-8 | 11.09 | 365.6 | -16088 |
| [[90, 8, 10]] | 180 | ≤ 8 | 0.0053 | 5 x 10^-6 | 4 x 10^-10 | 15.08 | 524.8 | -12670 |
| [[108, 8, 10]] | 216 | ≤ 8 | 0.0058 | 3 x 10^-6 | 1 x 10^-10 | 13.91 | 895 | -46137 |
| [[144, 12, 12]] | 288 | ≤ 10 | 0.0065 | 2 x 10^-7 | 8 x 10^-13 | 18.04 | 1337 | -96007 |
| [[288, 12, 18]] | 576 | ≤ 18 | 0.0069 | 2 x 10^-12 | 1 x 10^-22 | 32.04 | 3522 | -294482 |

The fit is **p_L = p^(d_circ / 2) exp(c0 + c1 p + c2 p^2)**, with d_circ the bound in the table.
How sure: paper (Table 1, Table 6, section 8). The circuit distances are upper bounds found with
BP-OSD; the paper conjectures 6 and 10 are exact and says 18 "is unlikely to be tight".

The measured points, per cycle for the block (how sure: figure, ruled; the four at p = 10^-3 that
the table also prints agree with it):

| p | [[72, 12, 6]] | [[90, 8, 10]] | [[108, 8, 10]] | [[144, 12, 12]] | [[288, 12, 18]] |
|---|---|---|---|---|---|
| 0.0002 | 8.3 x 10^-7 | | | | |
| 0.0005 | 7.8 x 10^-6 | 3.4 x 10^-7 | 1.0 x 10^-7 | | |
| 0.001 | 7.1 x 10^-5 | 5.1 x 10^-6 | 3.2 x 10^-6 | 2.4 x 10^-7 | |
| 0.002 | 9.2 x 10^-4 | 1.3 x 10^-4 | 6.7 x 10^-5 | 2.0 x 10^-5 | |
| 0.003 | 5.7 x 10^-3 | 1.3 x 10^-3 | 9.4 x 10^-4 | **4.0 x 10^-4** | |
| 0.0035 | | | | | 3.9 x 10^-5 |
| 0.004 | 1.5 x 10^-2 | 6.7 x 10^-3 | 5.4 x 10^-3 | 3.5 x 10^-3 | 2.7 x 10^-4 |
| 0.005 | 3.4 x 10^-2 | 2.3 x 10^-2 | 1.8 x 10^-2 | 1.4 x 10^-2 | 4.4 x 10^-3 |
| 0.006 | 6.8 x 10^-2 | 6.4 x 10^-2 | 5.8 x 10^-2 | 5.3 x 10^-2 | 3.2 x 10^-2 |

- The fit passes within a factor of 0.68 to 1.31 of every point (the test checks 1.5). At
  p = 0.003 it gives 3.9 x 10^-4 for the gross code.
- **The tabulated pseudo-threshold of [[72, 12, 6]] does not follow from the paper's own points.**
  At p = 0.005 its rate is 0.034, well under k p = 0.06, and the fit crosses k p at 0.0060. For
  [[90, 8, 10]] the fit crosses at 0.0056 against 0.0053 printed. The three larger codes agree
  (0.0058, 0.0064, 0.0069). I do not know the reason. Do not use the two small codes'
  pseudo-thresholds as targets.

**For F2.** The number to reproduce is the gross code at p = 0.003: **4.0 x 10^-4 per cycle**,
which is a block failure of 0.48% in a 12-cycle run (my arithmetic), with both kinds of error
counted, the 2n noisy waits of section 3.2, and the decoder of section 3.4. A pipeline that runs
one basis in Stim measures something else: see the next section before comparing.

### 3.6 The same codes simulated by others

| Id | What | Value | Exact conditions | Source | How sure |
|---|---|---|---|---|---|
| B1 | The five codes in one basis, a public Stim circuit | Gross code: **8.08 x 10^-5** per cycle at p = 0.003 (194 failures in 200,000), 4.33 x 10^-6 at 0.002, 7.4 x 10^-4 at 0.004, 3.96 x 10^-3 at 0.005. All five codes are in published.json with shots and failures. | Memory in the Z basis only. The same order of CNOTs. **n noisy waits per cycle, not 2n**: one on each data qubit where the paper has two (this is their public builder as it is now; I assume the paper's data came from it). d cycles, the first of which prepares the data with noise; then a noiseless reading. Min-sum, flooding, scaling factor 1.0, 1,000 iterations, combination sweep of order 10, over the whole history. | [Gong, Cammerer, Renes, arXiv:2403.18901](https://arxiv.org/abs/2403.18901), fig. 3 (the tables in the TeX source) and their [circuit builder](https://github.com/gongaa/SlidingWindowDecoder) | paper |
| B2 | The gross code again, by the group that built it | BP-OSD with combination sweep of order 10: about 2 x 10^-7 at p = 0.001, 2 x 10^-5 at 0.002, **3 x 10^-4 at 0.003**, 3 x 10^-3 at 0.004. Their new decoder (Relay-BP): 6 x 10^-5 at 0.003 decoding the two kinds apart, 6 x 10^-6 decoding them together. | "Logical error rate per cycle", d = 12 cycles and a noiseless last one, the noise of section 3.3, 10,000 iterations. I did not find in the text whether one basis or both is counted; the values match section 3.5, which counts both. | [Müller and others, arXiv:2506.01779](https://arxiv.org/abs/2506.01779), fig. 2 | figure, by eye |
| B3 | One idle cycle, with Relay-BP, extrapolated | Gross code: 10^(-8.8 ± 0.2) at p = 10^-3 and 10^(-14.8 ± 0.4) at 10^-4. [[288, 12, 18]]: 10^(-20.1 ± 0.5) and 10^(-38.3 ± 0.9). | An "idle" instruction of 8 time steps; fitted with circuit distance 10 and 18. | [Yoder and others, arXiv:2506.03094](https://arxiv.org/abs/2506.03094), Table 2 | paper |
| B4 | Circuit distance | ≤ 10 for the gross code and ≤ 18 for [[288, 12, 18]], again | Upper bounds from searching for low-weight failures. | the same, Table 4 | paper |

**B1 is 4 to 5 times below section 3.5 for the gross code** (2.4 to 6.9 times across all codes and
noise levels, set against the fitted curves). The authors write that their curves "match those in
Fig. 3 [of Bravyi and others]
quite well". Two differences that I can see would each lower B1: it counts one kind of error
where section 3.5 counts both (about a factor of 2 if the two kinds fail equally often), and it has
half the noisy waits (a tenth fewer faults in all, which at the fifth to sixth power is a factor
of 1.7 to 1.9). Together that is 3.4 to 3.8. **This is my explanation, and I did not test it.**
What it means for the pipeline: with 2n waits and one basis, expect roughly half of section 3.5;
with n waits and one basis, expect B1.

Between 3.5 and B3 the same code at the same noise differs by a factor of about 100 through the
decoder alone. Any statement about a code's failure rate here is a statement about a code and a
decoder.

## 4. Bicycle codes with perfect checks

| Id | What | Value | Exact conditions | Source | How sure |
|---|---|---|---|---|---|
| C1 | The five codes, bit flips only, BP-OSD | See the table below; all rows with shots and failures are in published.json. | Each data qubit flipped (X only) with probability p; checks read perfectly; one decoding. Min-sum, flooding, **100 iterations**, **scaling factor 0.5** for n up to 144 and 0.625 for n = 288 (the best of 0.5, 0.625, 0.8 and 1.0), then repair of order 0 or combination sweep of order 10. A block fails if the leftover flips change any stored qubit. Both repairs were run on the same samples. | [Gong, Cammerer, Renes, arXiv:2403.18901](https://arxiv.org/abs/2403.18901), fig. 4 (the tables in the TeX source) | paper |
| C2 | The same with the scaling factor at 0.625, gross code | 0.089, 0.0333, 0.01075, 0.00282, 7.18 x 10^-4 at p = 6% to 2% | In the source and not plotted. At p = 2% this is 8.5 times the rate with 0.5. | the same source | paper |
| C3 | Depolarising noise, order-0 repair | Pseudo-threshold "about 6%" for three codes, [[72, 12, 6]] and [[144, 12, 12]] among them | Each data qubit suffers X, Y or Z with probability p/3 each. No table; the curves are pictures, and I did not find the rule that defines the pseudo-threshold. | [deMarti iOlius and Etxezarreta Martinez, arXiv:2402.01532](https://arxiv.org/abs/2402.01532), section IV-A | paper |
| C4 | Depolarising noise, gross code, another convention | Pseudo-threshold 3.29% | Depolarising p split into two flips at 2p/3; a shot fails if either kind fails; min-sum, combination sweep of order 10; pseudo-threshold where the block rate equals p, not k p. **5,000 shots a point**: the authors call the value "indicative". | [arXiv:2609.06572](https://arxiv.org/abs/2609.06572), section 6 | paper |
| C5 | Depolarising noise at 6.5%, decoding X and Z together | 81 gross-code blocks: some block fails with probability 14.28% (95% interval 9.8% to 19.8%), so one block about 0.19%. 81 blocks of [[288, 12, 18]]: 2.80% (1.0% to 6.1%), one block about 0.035%. | Sum-product belief propagation on the four-valued error of each qubit, 100 iterations, combination sweep with depth 60. 20,000 samples a point. The per-block values are my arithmetic. A decoder that treats X and Z apart will do worse. | [arXiv:2612.10464](https://arxiv.org/abs/2612.10464), Table II | paper |

C1, the block failure rate with combination sweep of order 10 (order 0 in brackets):

| p | [[72, 12, 6]] | [[90, 8, 10]] | [[108, 8, 10]] | [[144, 12, 12]] | [[288, 12, 18]] |
|---|---|---|---|---|---|
| 6% | 0.252 (0.260) | 0.098 (0.143) | 0.060 (0.111) | 0.0805 (0.1345) | 0.0232 (0.0552) |
| 5% | 0.1475 (0.1496) | 0.0418 (0.0644) | 0.030 (0.0573) | 0.030 (0.0544) | 0.00392 (0.01428) |
| 4% | 0.0764 (0.0767) | 0.01445 (0.02415) | 0.00795 (0.01855) | 0.0079 (0.01535) | 3.47 x 10^-4 (1.95 x 10^-3) |
| 3% | 0.0362 (0.0364) | 0.00345 (0.00633) | 0.001595 (0.003715) | 0.00112 (0.002605) | 1.46 x 10^-5 (1.77 x 10^-4) |
| 2% | 0.0086 (0.0086) | 4.67 x 10^-4 (9.3 x 10^-4) | 1.32 x 10^-4 (3.49 x 10^-4) | 8.43 x 10^-5 (1.9 x 10^-4) | 8.82 x 10^-7 (2.06 x 10^-6) |
| 1% | 0.001006 (0.001006) | 9.87 x 10^-6 (2.18 x 10^-5) | 2.2 x 10^-6 (5.82 x 10^-6) | 8.8 x 10^-7 (2.06 x 10^-6) | |

- **This is the check for the simple-noise simulator**: the gross code at p = 4% should fail in
  0.79% of blocks (158 in 20,000), and at 5% in 3.0%, for X flips alone. PREDICTIONS.md's first
  kind of noise applies a Z flip as well; if the two are decoded apart and either may fail, the
  block rate is about twice these while they are small.
- Three rows of the source disagree with themselves, and are copied as printed: [[288, 12, 18]] at
  2% lists ten times the shots its rate and failures imply (and ten times the row beside it); the
  unplotted gross-code row at 1% with factor 0.625 prints a rate ten times its count; the circuit
  row of [[72, 12, 6]] at p = 0.001 prints a rate 11% above its count. The test names all three.
- The authors note that [[288, 12, 18]] at 2% is on an error floor of this decoder, which another
  decoder of theirs does not have (1.65 x 10^-7 on the same samples).

## 5. Where the field stands on efficiency

Qubits per stored qubit count the helpers unless said. Each line is a claim by its authors under
their own noise and decoder; none was checked here.

**Qubits per stored qubit.**

- *Surface code, in an experiment.* A distance-7 code on 101 qubits lost 0.143% ± 0.003% per
  cycle, and each step of 2 in distance divided the rate by 2.14 ± 0.02. At that pace 10^-6 per
  cycle needs distance 27 and 1,457 qubits for one stored qubit.
  [Google, arXiv:2408.13687](https://arxiv.org/abs/2408.13687). (paper)
- *Surface code, simulated, noise 10^-3.* The usual rule is about 0.1 (p / 0.01)^(d/2) per cycle:
  about 10^-10 at distance 17, which is 577 qubits per stored qubit (the rule as quoted in
  [arXiv:2506.03094](https://arxiv.org/abs/2506.03094), second-hand; the count is 2d^2 - 1).
- *Surface code against the gross code in one paper.* Twelve patches of distance 11 (2,892 qubits)
  lose 8.8 x 10^-7 per cycle at p = 10^-3, and the gross code (288 qubits) 2.4 x 10^-7: "more
  than 10X saving". At p = 0.003 the gross code (4.0 x 10^-4) sits between distance 11
  (6.7 x 10^-4) and distance 13 (2.1 x 10^-4, 4,044 qubits).
  [arXiv:2308.07915](https://arxiv.org/abs/2308.07915), fig. 2B. (figure, ruled)
- *The same comparison with a decoder that seeks the likeliest error (Tesseract).* The gross code
  is 14 to 19
  times more efficient than surface codes; correlated matching against BP-OSD "would have implied
  only a 10x improvement"; if the long connections are 10 times noisier the gain is about 4, or 2
  with the ordinary decoders.
  [Beni, Higgott, Shutty and others, arXiv:2503.10988](https://arxiv.org/abs/2503.10988). (paper,
  abstract)
- *Surface codes packed tighter.* Tying patches together with parity checks "nearly triple[s] the
  number of logical qubits per physical qubit" at very low failure rates, on a plain square grid at
  noise 10^-3. [Gidney and others, arXiv:2312.04522](https://arxiv.org/abs/2312.04522) (paper,
  abstract); used at a target of 10^-15 per stored qubit per cycle in
  [arXiv:2505.15917](https://arxiv.org/abs/2505.15917).
- *Bicycle codes as a computer.* 24 qubits per stored qubit for memory in the gross code and 48
  in [[288, 12, 18]] (data and check qubits alone; a module that also computes carries more),
  with the rates of B3; whole machines run "an order of magnitude larger
  logical circuits" than surface-code machines of the same size.
  [arXiv:2506.03094](https://arxiv.org/abs/2506.03094). (paper)
- *Hyperbolic surface codes, noisy checks only.* 360 data qubits hold 38 stored qubits to 10^-5
  over 8 rounds at p = 1.5 x 10^-3, where 342 to 684 torus qubits give 7 x 10^-4 to 2 x 10^-2
  (H3, H4). At a per-round rate of 10^-8 and p = 1.7 x 10^-3 the paper's approximate formula
  allows a stored share of 1/64 for the torus, 1/50 for the tilted torus, 3/100 for squares cut in
  four and 1/10 for the plain hyperbolic code. Data qubits only; no circuit.
  [arXiv:1703.00590](https://arxiv.org/abs/1703.00590), section 3. (paper)
- *Hyperbolic codes measured pair by pair.* "As few as 32 physical qubits per logical qubit" for
  under 10^-12 per stored qubit at noise 0.1%, against 600 to 2,000 for the flat version, where
  two-qubit measurements are native.
  [Higgott and Breuckmann, arXiv:2308.03750](https://arxiv.org/abs/2308.03750). (paper) An earlier
  family with three-qubit checks: 4.3 times fewer qubits than the surface code at circuit noise
  0.2%, threshold above 0.42%. [arXiv:2010.09626](https://arxiv.org/abs/2010.09626). (paper,
  abstract)
- *Movable atoms.* High-rate codes beat the surface code from a few hundred qubits at noise 10^-3,
  and by more than ten from under 3,000.
  [Xu and others, arXiv:2308.08648](https://arxiv.org/abs/2308.08648). (paper, abstract)

**How fast a correction is worked out.**

- *Matching.* Under one microsecond per round for distance 17 at noise 0.1%, both bases, one
  processor core ([PyMatching 2, arXiv:2303.15933](https://arxiv.org/abs/2303.15933)). A million
  rounds a second up to distance 33 ([arXiv:2305.08307](https://arxiv.org/abs/2305.08307)). On
  programmable hardware, 0.8 microseconds at distance 13
  ([arXiv:2502.14787](https://arxiv.org/abs/2502.14787)). (paper, abstracts)
- *Union-find and its relatives, on hardware.* 11.5 nanoseconds per round at distance 21 with
  noisy checks, 23.7 at distance 17 with circuit noise
  ([arXiv:2406.08491](https://arxiv.org/abs/2406.08491)). A million rounds a second up to 881
  qubits, or 1,057 on a chip of 0.06 mm^2 drawing 8 mW
  ([arXiv:2309.05558](https://arxiv.org/abs/2309.05558)). (paper, abstracts)
- *In an experiment.* 63 microseconds average delay at distance 5, cycles of 1.1 microseconds
  ([arXiv:2408.13687](https://arxiv.org/abs/2408.13687)). (paper)
- *BP-OSD on the gross code.* Not fast enough for real time, in its authors' words. A clustering
  decoder of matched accuracy (Ambiguity Clustering) takes 135 microseconds per round on a laptop
  processor at noise 0.3%
  and is 25 times faster than BP-OSD there, which puts BP-OSD near 3.4 milliseconds per round (my
  arithmetic). [arXiv:2406.14527](https://arxiv.org/abs/2406.14527). (paper) Another measurement:
  200 iterations and a combination sweep of order 10 on three cycles of the gross code, about 20
  milliseconds at worst on a desktop processor.
  [arXiv:2403.18901](https://arxiv.org/abs/2403.18901).
  (paper)
- *Relay-BP for bicycle codes, on hardware.* 24 nanoseconds per iteration for the gross
  code; "an average per cycle decoding time under 1 microsecond" while noise is below 3 x 10^-3;
  at p = 10^-3 about 20 iterations, so a 12-cycle window in 480 nanoseconds.
  [arXiv:2510.21600](https://arxiv.org/abs/2510.21600). (paper)

**For F7.** By these claims matching is about a microsecond per round and BP-OSD on the gross code
a few milliseconds per round, each on one ordinary core: three orders of magnitude, against the
factor of 10 predicted. I found no measurement of the two on one machine.

**From 2025 and 2026, what changes the picture.**

- The decoder is worth as much as the code. Belief propagation with memory, Relay-BP
  ([arXiv:2506.01779](https://arxiv.org/abs/2506.01779)) beats BP-OSD on the gross code by 10 to
  100 times and runs on hardware in real time. A neural decoder reports "about 10^-10 at physical
  error p = 0.1%" for the gross code, "up to about 17x below existing decoders"
  ([arXiv:2604.08358](https://arxiv.org/abs/2604.08358), abstract). So the published BP-OSD curves
  of section 3.5 understate these codes, and a comparison made with BP-OSD alone is unfair to them
  and to anything else that matching cannot decode.
- Speed is no longer the published objection to bicycle codes (the hardware decoder above). The
  open costs are the long connections and doing logic, not memory.
- A gross code under an outer code "reaches the teraquop regime", a failure rate near 10^-12 or
  below, at noise 10^-3 with less overhead than [[288, 12, 18]]
  ([arXiv:2605.21898](https://arxiv.org/abs/2605.21898), abstract).
- Hyperbolic surface codes got their first circuit-noise thresholds, for families with three
  faces at a corner, not this one: pseudo-thresholds of 0.24% to 0.49% for eight-sided faces, with
  union-find ([arXiv:2602.10423](https://arxiv.org/abs/2602.10423), paper).
- Codes with heavier checks claim better rates than the gross code: a weight-8 [[144, 16, 10]]
  ([arXiv:2609.06572](https://arxiv.org/abs/2609.06572)) and a weight-12 code storing 970 qubits in
  2,892 ([arXiv:2612.10464](https://arxiv.org/abs/2612.10464)). Both rest mostly on perfect-check
  noise.

## 6. What I could not find

- **Any circuit-noise result for hyperbolic surface codes with five squares at a corner**: no
  threshold, no failure rate, no syndrome circuit. The two founding papers stop at noisy checks.
- **Any BP-OSD result on those codes**, with any noise.
- **Tabulated failure rates for [[60, 8, 4]] or [[1800, 182, 10]]** at stated p. Only H3 and curves
  in picture figures, which I did not measure.
- **Any published rate for [[360, 12, 24]] or for a code of this census** under any noise.
- **A table of the bicycle codes under PREDICTIONS.md's exact first noise** (X and Z flips at p
  each, either may fail). C1 is X alone; C3 to C5 are depolarising.
- **The toric code under exactly the bicycle paper's noise.** T7's six-step planar figure (0.672%)
  is the nearest.
- **BP-OSD and matching timed on one machine** for the gross code and a torus of distance 12.
- **Version 1 of arXiv:2308.07915.** I did not read it and cannot say how far its numbers moved.
- **Whether B2 counts one basis or both**, in words.
- **The slope constant** that would turn T1's finite-size term into a predicted crossing point
  for sides 8, 12 and 16.
- A 2026 gross-code memory experiment on hardware: a search found none (summary).

## 7. What I ran, and what I did not check

The following checks used a temporary working directory.

- Downloaded each paper's HTML (ar5iv or arXiv) and read the passages quoted above. For
  arXiv:2403.18901 and arXiv:2308.07915 also the TeX source.
- Compared every number typed into published.json from arXiv:2403.18901 with the tables in its TeX
  source, by program: 16 tables, "slips: 0".
- Checked the bicycle paper's table and fit constants against its TeX source by search: all five
  rows of each found as typed.
- Turned the two vector figures of arXiv:2308.07915 into SVG and read the marker centres against
  the grid lines. The four points the paper also prints came out at 7.1 x 10^-5, 5.1 x 10^-6,
  3.2 x 10^-6 and 2.4 x 10^-7 against the printed 7, 5, 3 and 2.
- `pytest tests/test_qec_efficiency_published.py`, through the queue: "8 passed in 0.15s".
- One decode of a 7-bit code with `ldpc` 2.4.1 at scaling factors 0, 0.625 and 1.0, to learn what
  0 means (section 3.4).

Did not check:

- No circuit was built and no noise sampled. Whether this repository's pipeline gives any of these
  numbers is for the other files to show.
- The claim in 3.1 that `bb.py`'s transposed matrices give an equivalent circuit is an argument.
- The explanation in 3.6 of why B1 is lower than 3.5 is arithmetic on two differences I could
  see. There may be others.
- Section 5 quotes abstracts for most entries; I read the body only where a table or figure is
  cited.
- Papers from 2026 (C4, C5 and most of the last list) are preprints I had no way to weigh.
- B2 was read off a picture and may be out by a factor of 1.5.
