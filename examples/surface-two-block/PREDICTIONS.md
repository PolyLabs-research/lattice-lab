# The census's codes on the hyperbolic surfaces' own symmetries: predictions

Written 2026-12-25 before any of these codes was built or measured. A look, not a registered study:
the file is hashed and dated on this machine and nobody else can check when.

**What I had read first.** The torus census's results in this repository (its best codes at each
size, below). Lin and Pryadko's paper on these codes over any group, which lists the best ones up
to 200 qubits for groups that do not commute. A 2026 preprint ("Bicycle Race", arXiv:2610.13880)
which reports, as the search summary put it, that such groups give the best codes as the size
grows. I had not seen any code over the groups used here.

**The construction.** The census's codes are built from the torus's group of shifts: two elements A
and B of its group ring, three terms each, with checks [A | B] and [B^T | A^T]. That works because
shifts commute. On a closed hyperbolic surface the symmetries (turn about a cell, turn about a
corner) do not commute, and the same recipe still gives a code if A multiplies from the left and B
from the right: left and right multiplication always commute. With G the surface's group of turns,
the code has 2|G| qubits and checks of weight 6, as the census's have. This is Lin and Pryadko's
"two-block group algebra" code; what is new here is only which groups.

**The surfaces and their sizes**, with the torus census's best at the same number of qubits:

| Surface | Turns |G| | Qubits | Torus census, best by k d^2/n | Torus census, most stored |
| --- | --- | --- | --- | --- |
| 12 hexagons | 72 | 144 | [[144,12,12]], 12.0 | 16, at distance 4 |
| 30 squares | 120 | 240 | [[240,8,18]], 10.8 | 16, at distance 12 |
| 20 hexagons | 120 | 240 | the same | the same |
| 40 squares | 160 | 320 | no torus of this size has any code | |
| 56 triangles | 168 | 336 | [[336,10,22]], 14.4 | 24, at distance 8 |
| 32 hexagons | 192 | 384 | [[384,12,24]], 18.0 | 32, at distance 6 |

**Predictions.**

- **T1 (the method).** Fed the torus's own group and the gross code's two polynomials, the same
  programs give [[144, 12, 12]], with the same distance for both kinds of error.
- **T2.** The 40-square surface (160 turns) has no code of this kind that stores anything, like the
  torus of its size. Reason: 160 has only the primes 2 and 5, and I expect every three-term element
  to be invertible there. Confidence 80%.
- **T3 (the main one).** On none of the four sizes that have a torus code (144, 240, 336, 384
  qubits) do I find a code over the surface's group with a higher k d^2/n than the torus census's
  best at that size. Confidence 60%: the preprint points the other way.
- **T4.** But they store more. At 240 qubits some code over a surface's group stores more than 16
  qubits at distance 6 or more, which no torus code of that size does. Confidence 70%.
- **T5.** The two kinds of error no longer have the same distance: for at least one code measured
  exactly both ways, they differ. On the torus they are always equal. Confidence 70%.

**How it is judged.** A distance counts only if exact: the lightest undetected error found, and an
exhaustive search showing nothing lighter (the census's `search.c`, from every qubit). A code whose
distance is only bounded from above is reported as such and cannot win T3. The search over pairs
(A, B) is exhaustive up to the equivalences I can prove if that is affordable, and a stated random
sample otherwise; T3 is then a statement about what was searched.
