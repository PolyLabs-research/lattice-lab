# Quantum codes on LatticeLife's surfaces: predictions

Written 2026-12-25 before any code for this was run. A look, not a registered study: the file is
hashed and dated on this machine and nobody else can check when.

**The object.** A surface code: one qubit on every side of a cell, one check for every cell (the
sides round it) and one for every corner (the sides that meet there). It stores k qubits and has
distance d, the fewest qubits an undetected error must touch: the shorter of the shortest loop
along the sides that does not bound a patch of cells, and the shortest such loop from cell to cell.
n is the number of qubits.

**Predictions.**

- **S1.** k is 2 minus Euler's number on every surface without an edge: torus 2, Klein bottle 2,
  sphere 0, projective plane 1, double torus 4, closed hyperbolic surfaces of F squares F/5 + 2,
  of F hexagons F/2 + 2, of F triangles F/14 + 2. With an edge: plane 0, cylinder 1, Mobius strip 1,
  hyperbolic patch 0. Counted two ways that share no code (ranks of the check matrices; a tree and
  a tree between the cells), both agree. This is a theorem, so a miss means my code is wrong.
- **S2.** On L x L squares the torus has d = L exactly; the Klein bottle and the projective plane
  have L or L + 1. A double torus of two halves s x h has the smaller of s and h.
- **S3.** From memory of the literature (hyperbolic surface codes), unchecked when this was
  written: 30 squares give [[60, 8, 4]] and 900 squares [[1800, 182, 10]]. If LatticeLife's
  surfaces of those sizes are the same ones, the distances match.
- **S4.** On closed hyperbolic surfaces d grows only like the logarithm of the size: at most 14 on
  every surface of up to 19,800 squares.
- **S5.** The score lattice-lab's census uses, k d^2 / n, is 1 for every torus of squares. On closed
  hyperbolic squares it is above 1 at every size, but below the gross code's 12 (a torus code of
  144 qubits found before, and confirmed in the census) on every surface of fewer than 1,000
  qubits.
