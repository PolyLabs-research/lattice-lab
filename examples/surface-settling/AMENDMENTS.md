# Changes made after PREDICTIONS.md was written

1. **2026-12-24, before any hexagon Mobius strip had been run.** A hexagon Mobius strip needs an odd
   width, so L x L with L = 16 to 128 does not exist there. Those runs use (L + 1) x L. They have up
   to 6% more cells than the cylinder they are compared with (0.8% at L = 128), and they are not
   paired with it soup by soup. The decision rule for P2 is unchanged.
2. **2026-12-24, same time.** The text gives |z| < 3.5 for P2's nine tests, but its own rule (1%
   over nine tests) gives 3.26. The judge uses the rule, which is stricter.
3. **2026-12-24, after the unsettled soups had been counted, before any median had been looked at.**
   Many soups never repeated as a whole grid by the cap though they had come to rest: a few small
   oscillators were left whose joint cycle is longer than the cap (`activity.py`). Their settling
   time is measured cell by cell instead (`quiet.py`), the same number where the whole grid repeats.
   A soup with cells still changing irregularly has no settling time, and a pair of rule and
   surface with more than one such soup in twenty fails any prediction about its times. After ten
   such soups in a row the rest of that rule, surface and size were not measured (5,389 soups that
   never repeated as a whole grid) and count as unsettled.

# Corrections made after the results were checked

2026-12-25. Two independent replications with programs of their own, and a critic, went over the
results (all the same AI model as the author; no person has checked them). What they changed:

4. **CHESSBOARD.md counts 26 new surfaces; 24 were.** Two of the 26 (4,060 and 15,552 cells) had
   been run with 200 soups each in the main runs, and their outcome was on file. The rule was
   written after 13 surfaces had been seen, and predicted the other 24. It was written while the
   runs on those were going, not before they began.
5. **CHESSBOARD.md says "by about generation 40".** That came from eight soups. The median is about
   25 generations on 220 cells and 50 to 60 on 13,000 to 20,000.
6. **CHESSBOARD.md's C2 was no prediction:** the outcome was known, as it says itself.
7. **The scripts were edited after they were hashed.** judge.py: soups with no settling time are
   left out of the shape of the fluctuations (it had crashed on them), after the runs and before it
   had printed any verdict. measure.py, quiet.py, activity.py: line lengths and formatting only.
8. **EDGE.md's E1 held as it was written, on cylinders up to 28 wide, but the exponential law it was
   meant to show does not go on.** See `edge_wide.py` and the README.
