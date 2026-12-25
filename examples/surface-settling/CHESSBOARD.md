# Which closed hexagon surfaces boil under B2/S34: a prediction

Written 2026-12-25 with the results of `loops.py` seen for the 11 sizes from 220 to 1,344 cells, and
not looked at for the 26 larger ones, which were still being run.

**What was seen.** Of the 11, eight can be coloured like a chessboard (no two neighbouring cells
alike) and there 74 of 80 soups were still going at generation 2,000; the other three cannot, and there none
of 30 was. In a soup that goes on, all live cells are on one colour by about
generation 40, and from then on on the other colour every other generation.

**Why.** If all live cells are white, each has only black neighbours, all dead, and dies (B2/S34 needs
3 or 4 to survive), and a black cell with exactly 2 live white neighbours is born: so all live
cells are black in the next generation. On the chessboard this is a world of its own that never
mixes with the rest. On a surface without the colouring the two halves run into each other.

**Prediction C1.** Of the 26 surfaces from 1,920 to 19,584 cells, soups boil (at least 5 of 10) on
every one with the colouring and on none without it.

**Prediction C2.** B2/S34 on the hyperbolic patch dies all the same, since its edge drains it (known:
it settles within 20 generations), so no claim is made about the endless plane.
