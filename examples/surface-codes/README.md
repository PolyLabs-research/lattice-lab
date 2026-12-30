# Quantum codes on LatticeLife's surfaces: a first look

**Exploratory study, 25 December 2026.** An AI model wrote and ran this study without public
preregistration. Independent review remains open. The predictions in [PREDICTIONS.md](PREDICTIONS.md) were written before any of the code ran.

The census in this repository is of codes on the torus. This asks what the plainest code there is,
the surface code, stores on each of LatticeLife's other surfaces: one qubit on every side of a cell,
one check for every cell and one for every corner. `codes.py` gives [[n, k, d]]: n qubits, k of them
stored, d the fewest qubits an undetected error must touch. `codes.json` has every surface tried.

## What was found

- **Flat surfaces add nothing.** On L x L squares the torus is [[2L^2, 2, L]], the toric code, and
  the Klein bottle has the same numbers. The projective plane stores one qubit at the same
  distance. The double torus stores four, at the distance of one of its halves. The sphere, the
  plane and the hyperbolic patch store none, and the cylinder and Mobius strip one.
- **Closed hyperbolic surfaces store a fixed share of their qubits:** a tenth on squares, a sixth on
  hexagons, about a twenty-first on triangles. Their distance grows slowly, 14 at most up to
  39,600 qubits.
- **Two are published codes.** 30 squares give [[60, 8, 4]] and 900 give [[1800, 182, 10]], as in
  Breuckmann, Vuillot, Campbell, Krishna and Terhal, arXiv:1703.00590, table 1.
- **Against the census's torus codes.** By k d^2 / n the hyperbolic squares pass the gross code's 12
  only from 7,440 qubits ([[7440, 746, 12]], 14.4; [[29400, 2942, 14]], 19.6). The census has
  [[384, 12, 24]] at 18.0 with 384 qubits. At distance 12 they are close in qubits per stored
  qubit: 10 against the gross code's 12.
- **LatticeLife's choice of surface is not the best for codes.** Where several surfaces have one
  size it keeps the one most like the plane neighbour by neighbour, which is not the one with the
  longest shortest loop: its 8,610 squares give distance 7 only.

All five predictions held; the first is a theorem and tests only the program.

## How it was checked

- k two ways that share no code: trees, and the ranks of the two check matrices (every sheet of up
  to 600 qubits, every closed hyperbolic surface of up to 4,000, and two of 7,440 and 7,920).
- d against trying every set of qubits, on eleven codes of up to 24 qubits, one-sided and edged
  surfaces among them.
- On the larger closed surfaces only loops through six corners and six cells are looked at, since
  every corner and cell there is like every other. Four of them were run again with every loop
  (7,440, 7,920, 17,220 and 29,400 qubits): the same.

## What it does not show

Distance is not performance: no noise was simulated and no decoder run. These codes need wiring
that no flat chip has. Only the plain surface code was tried, not the two-polynomial codes of the
census carried over to these surfaces' own symmetry groups.

## Reproduction

From the repository root, run the following in a disposable checkout. The second command
regenerates all 123 rows of `codes.json` in place. The [efficiency study](../qec-efficiency/)
uses these surfaces to compare decoders under noise.

```sh
uv sync --locked --group qec-sim
uv run --no-sync python examples/surface-codes/codes.py
git diff --exit-code -- examples/surface-codes/codes.json
```
