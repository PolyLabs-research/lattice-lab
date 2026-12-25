# The edge that never rests: a prediction

Written 2026-12-24 after `activity.py` had shown that under B2,5,7,8,10/S0,2,7,8,9,10,11 (triangles,
edge+vertex neighbours) a sheet with an edge stays active in a belt within three cells of it, while
the inside freezes, and after the counts of unsettled soups had been seen (cylinders: none of 200
at 16 x 16, 149 at 32 x 32, all at 64 x 64). Before the runs described here.

**The idea.** The belt is a world with one dimension. If it is active at random and each stretch of it
can go quiet by chance, only to be woken by its neighbours, then all of it has to go quiet at
once, and the chance of that falls exponentially with its length.

**The runs** (`edge.py`): cylinders W x 16, W = 8, 12, 16, 20, 24, 28, both edges W long; the torus W x 16
as control; density 0.5, seeds 1 to 60, a cap of 100,000 generations.

**Predictions.**

- **E1.** On the cylinder the logarithm of the median settling time rises in a straight line with W:
  a straight line fits it better (smaller squared error) than a line in ln W, which would be a
  power law.
- **E2.** From W = 12 to W = 24 the cylinder's median grows at least fivefold; the torus's less than
  twofold.
- **E3.** At fixed W = 16 the median does not depend on the height once the edges are apart: 16 x 16,
  16 x 24 and 16 x 32 agree within their bootstrap errors (|z| < 2.8 for each of the two
  differences from 16 x 16).
