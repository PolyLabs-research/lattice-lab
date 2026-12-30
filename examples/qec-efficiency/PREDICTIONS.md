# The most efficient way to correct errors, among what we have: predictions

Written 2026-12-25 before any noise was simulated here. A look, not a registered study: the file is
hashed and dated on this machine and nobody else can check when. It follows
[../qec-noise/PLAN.md](../qec-noise/PLAN.md) and widens its field.

**The question.** So far codes have been compared by distance, which is protection on paper. What a
code costs in practice is the number of qubits needed to keep one stored qubit safe, at a given
level of noise, and the time it takes to work out each correction.

**The codes compared.**

- the plain surface code on the torus (the toric code), in several sizes;
- the plain surface code on closed hyperbolic surfaces of squares: [[60,8,4]], [[660,68,8]],
  [[1800,182,10]], [[7440,746,12]];
- the census's kind of code on the torus: the published [[144,12,12]] (the gross code) and
  [[288,12,18]], and the census's [[294,10,20]], [[310,10,22]], [[360,12,24]], [[384,12,24]];
- the best code found on a hyperbolic surface's own symmetries, [[384,14,16]].

**What is measured.**

- *Failure rate per stored qubit.* A block of k stored qubits fails when, after correction, any of
  them has been changed. Its failure rate P is turned into a rate per stored qubit,
  1 - (1 - P)^(1/k), so that codes storing different numbers can be compared.
- *Two kinds of noise.* (1) Each qubit suffers a bit flip with probability p and, separately, a phase
  flip with probability p, and the checks are read perfectly. (2) Noise at rate p on every gate,
  wait, preparation and reading of the circuit that reads the checks, repeated for d rounds. The
  second is the one that counts; the first is cheap.
- *Decoders.* Matching for the plain surface codes, where each error trips two checks. Belief
  propagation with ordered-statistics repair (BP-OSD) for every code.
- *Cost.* Qubits per stored qubit, n/k for the data alone and (n + checks)/k with the helper qubits;
  and decoding time per shot on this machine.

**Predictions.** Under the first kind of noise unless said otherwise.

- **F1 (the method).** For the toric code with matching, the curves for sides 8, 12 and 16 cross
  between p = 9.5% and 11%. The published value is 10.3%.
- **F2 (the method).** Under circuit noise, the pipeline's failure rate for the gross code at
  p = 0.3% is within a factor of 2 of the value Bravyi and others published, if it can be run here
  at all.
- **F3.** Hyperbolic surface codes need much cleaner qubits than the torus: their curves cross
  between p = 1.5% and 4.5%. Confidence 70%.
- **F4.** Among the census's kind of code, more distance means fewer failures: wherever both have
  at least 20 failures at a p of 7% or less, [[384,12,24]] fails less often per stored qubit than
  [[288,12,18]], which fails less often than [[144,12,12]]. Confidence 80%.
- **F5 (the main one).** To fail as rarely per stored qubit as the gross code does at p = 5%, a
  toric code needs at least 8 times as many qubits per stored qubit (the gross code uses 12).
  Confidence 70%.
- **F6.** The hyperbolic-symmetry code [[384,14,16]] fails more often per stored qubit than the
  torus's [[384,12,24]] at every p sampled. Confidence 85%.
- **F7 (speed).** Under circuit noise, working out one correction by matching for a toric code of
  distance 12 is at least 10 times faster than BP-OSD for the gross code. Confidence 80%.
- **F8 (what I expect the answer to be).** At the noise levels where everything can be compared, the
  fewest qubits per stored qubit for a given failure rate is a census-kind code on a torus, and
  among those one of the census's own finds does at least as well as the gross code. The price is
  the slowest decoding. Confidence 60%.
