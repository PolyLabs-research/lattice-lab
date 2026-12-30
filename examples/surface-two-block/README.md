# The census's codes on hyperbolic surfaces' own symmetries

**Exploratory study, 25 December 2026.** An AI model wrote and ran this study without public
preregistration. Independent review remains open. The predictions in [PREDICTIONS.md](PREDICTIONS.md) were written, and hashed on this machine,
before any of these codes was built.

The census's codes are built from the torus's shifts. This builds the same kind of code from the
turns of a closed hyperbolic surface, which do not commute (`twoblock.py` says how, and why it is
still a code). It is Lin and Pryadko's two-block group algebra code; only the choice of groups is
from here. Checks have weight 6, as in the census.

## Answer

**No. On its own symmetries the hyperbolic surface does worse than the torus at every size where
the two can be compared.** Of the 4,249 pairs in `codes.jsonl`, 3,875 store at least one qubit.

| Surface | Turns | Qubits | Best score here | Torus census's best |
| --- | --- | --- | --- | --- |
| 12 hexagons | 72 | 144 | 4.0: [[144,16,6]] and [[144,4,12]] | 12.0: [[144,12,12]] |
| 30 squares, and 20 hexagons (one group) | 120 | 240 | 4.3: [[240,4,16]] | 10.8: [[240,8,18]] |
| 40 squares | 160 | 320 | no code stores anything | no code either |
| 56 triangles | 168 | 336 | 5.8 found ([[336,10,14]]); at most 9.5 | 14.4: [[336,10,22]] |
| 32 hexagons | 192 | 384 | 9.3: [[384,14,16]] | 18.0: [[384,12,24]] |

The score is k d^2 / n. "At most 9.5": one family of codes storing 8 qubits has a distance between 16
and 20 that the search did not settle in the time given; everything else in the column is exact.
The ceilings do not depend on any search: each code's distance is bounded from above by an
undetected error actually found and checked, and even at those bounds no code reaches the torus's
score.

## The predictions

| | Said | Outcome |
| --- | --- | --- |
| T1 | the same programs, fed the torus's group, give back the gross code | held: [[144,12,12]], both distances 12 |
| T2 | the 40-square surface has no such code | held: none of its 12,561 three-term elements is singular |
| T3 | no code here beats the torus census's best at its size | held, at all four sizes |
| T4 | at 240 qubits some code stores more than 16 qubits at distance 6 or more | **failed**: the 51 codes that store more than 16 have distance 4 at most; at 16 the best is 6, against the torus's 12 |
| T5 | the two kinds of error can have different distances | held: 136 codes on the 56-triangle surface have 6 and 8. On the other three groups none of those measured differ |

## Two things noticed, not tested

- **The torus's best codes live on long thin tori:** 2 x 60, 3 x 56 and 4 x 48, whose shifts take up
  to 168 steps to come round. No turn of these surfaces takes more than 7. Whether that is why they
  do worse was not tested.
- **Odd numbers of stored qubits** occur on the 56-triangle surface (3, 5, 7, 9, 11). On a torus the
  number is always even.

## What this does not show

- Only these five groups: the turns of LatticeLife's closed hyperbolic surfaces with at most 400
  qubits. Other groups that do not commute may do better; a 2026 preprint (arXiv:2610.13880)
  reports that some do at larger sizes.
- Only checks of weight 6, and only codes of this two-block kind.
- Distance is not performance: no noise was simulated.

## How it was checked

- The method on a known code (T1).
- That turned and shifted copies of a pair give the same code: the argument is in `twoblock.py`;
  on 1,550 codes from other members of the classes none stored a different number of qubits, and
  on 12 of them both distances were measured again and were the same.
- Every undetected error the two distance programs report is checked again from the definition,
  with none of their own data.
- The two codes that store more than the search program can label (152 and 176 qubits) were
  settled by hand: both have distance 2.

## Reproduction

From the repository root, use `uv sync --locked --group qec-sim`. The search also needs a C compiler.
The two commands resume from the existing tables. To repeat the full search, use a separate
checkout and move its copies of `codes.jsonl` and `settled.jsonl` aside first.

```sh
uv run --no-sync python examples/surface-two-block/run.py
uv run --no-sync python examples/surface-two-block/deepen.py 30 2
```

The original search took about 25 minutes on one core. Time limits can change which distances
are settled. The [efficiency study](../qec-efficiency/) uses the saved codes for noise tests.
