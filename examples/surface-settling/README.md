# How long a soup takes to settle, off the torus

On the torus a random soup's settling time grows as the logarithm of the size
([docs/settling-time.md](../../docs/settling-time.md)), because it is the largest of many local
times. This asks whether that holds on LatticeLife's other surfaces, for the nine rules whose times
on the torus are known.

**Status: exploratory.** Nothing here is registered. The predictions were written and hashed on this
machine before the runs they are about, with the exceptions listed in
[AMENDMENTS.md](AMENDMENTS.md), and nobody else can check that. Two replications with programs of
their own and a critic have been over the results, and corrected several. They were the same AI
model as the author; no person has checked any of it. Sheets with a side of 192 or more are left for
a registered test.

66,400 soups: nine rules, the torus and up to nine other surfaces, 16 to 128 cells a side (closed
hyperbolic surfaces: the nearest sizes there are), 200 seeds each, all started at density 0.5 and
followed for 2,000 generations at most. "Did not settle" below means not in that time.

## The short answer

On the Klein bottle, the sphere and the projective plane, yes, as far as sheets of 32 to 128 cells
can show: the times follow the torus's. (No law was fitted, and three sizes could not tell a
logarithm from a small power.) With an edge, the times of eight rules of nine close in on the
torus's as the sheet grows; the ninth did not settle from 64 cells a side up. On the hyperbolic
surfaces there is no common law.

## What was found

1. **On the Klein bottle, sphere and projective plane the times are the torus's, or very nearly.**
   From 32 cells a side up the medians agree within 1% on average, over 21 pairs of rule and surface,
   and none differs by the test laid down. A more sensitive test on new soups finds small delays:
   under B2,5,7,8,10/S0,2,7,8,9,10,11 on the sphere and the projective plane, and under B123/S012 on
   the sphere, by one or two generations in 34 to 44 at 32 cells a side, and for the first still by
   one in 40 at 64. (These three surfaces were set apart after the fourth, the double torus, had
   failed.)
2. **On the double torus two crowded corners can hold a soup up.** From 32 cells a side up three
   rules of nine settle later: the slowest takes 12% longer at 128, and 11 times as long on the
   smallest sheet (16). All three are on lattices where neighbours meet at corners, so that a few
   cells at the two curved corners have 12 or 18 neighbours, more than the rule names. On 64 x 64
   sheets the last cells to settle under the slowest rule lie within five steps of those corners in
   44 soups of 60, against 11 of 60 on the torus, and holding just the crowded cells dead takes that
   rule's delay away. On the smallest sheets part of the other two rules' delay is only that each
   half is a narrow torus.
3. **An edge mostly speeds settling up, and matters less as the sheet grows.** On the plane six
   rules of nine settle earlier than on the torus, by up to 31% at 32 cells a side and under 6% at
   128. One shows no difference, one settles later (28% at 32, 11% at 128), and one is finding 4.
   The cylinder and the Mobius strip go the same way, but less.
4. **Under one rule the edge is a world of its own.** With B2,5,7,8,10/S0,2,7,8,9,10,11 on triangles
   the inside freezes while a belt within three cells of the edge goes on changing. On sheets of 64
   and 128 cells a side with an edge no soup of 1,200 settled; on tori of 16 to 128 cells a side the
   median is 27 to 46 generations. The time the belt lasts grows steeply with the length of the edge
   and not with the height of the sheet:

   | Length of each edge | 8 | 16 | 24 | 28 | 32 | 40 | 48 | 56 | 64 |
   | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
   | Median time on a cylinder 16 high | 57 | 196 | 710 | 1,695 | 3,058 | 8,104 | 21,940 | 48,216 | 79,325 |
   | The exponential fitted up to 28 | 47 | 191 | 770 | 1,545 | 3,103 | 12,506 | 50,409 | 203,184 | 818,977 |

   Up to 28 cells that looks exponential, as had been predicted, with a factor e for every 5.7
   cells. It does not go on: at 64 cells the exponential is ten times too long. From 24 cells up a
   power of the length fits better (about the 4.8th). What the law is for long edges is open.
5. **On hyperbolic surfaces without an edge, the four rules whose neighbours meet at corners boil.**
   Their cells have 12 or 15 neighbours there instead of 8 or 12, so in truth they are other rules.
   They were still changing everywhere at generation 2,000, but for one of them on the smallest
   surface (364 triangles), where 176 of 200 soups settled. Conway's rule, started at density 0.3,
   goes on too, at a density of 0.267 to 0.268 whatever the size from 330 to 19,800 squares; it came
   to rest on 90 squares, and from starts of 5% or 60%. The rules that keep their neighbour count
   (hexagons 6, edge triangles 3) settle, but for the next.
6. **B2/S34 keeps going by playing on a chessboard.** On the hyperbolic plane four hexagons meet at
   each corner, so the cells can be coloured white and black with no two neighbours alike. In a soup
   that goes on, all live cells are on one colour within 10 to 95 generations, and from then on the
   whole population jumps to the other colour every generation. (Each live cell has only dead
   neighbours and dies; a cell of the other colour with exactly two live neighbours is born.) On a
   flat sheet three hexagons meet at a corner, and three cells cannot alternate two colours.
   - Of the 37 closed surfaces of 200 to 20,000 cells, 27 can be coloured so all over, and there 264
     soups of 270 were still going at generation 2,000. The other 10 cannot, and none of 100 was.
     The rule was written down after 13 of them had been seen and predicted the other 24.
   - Put twice over so that the colouring fits, each of the seven smallest that die goes on, in 10
     soups of 10, though around every cell nothing has changed (`covers.py`).
   - The colouring need not fit everywhere. An odd number of copies of such a surface strung round a
     ring still cannot be coloured, yet from seven copies up soups go on there too; on three they
     mostly die. So it seems to be the seam where the colours clash that drains the soup, as an edge
     does, and it wins only if there is enough of it.
   - On the smallest surfaces the going on is long, not endless: at 220 cells 9 soups of 50 were
     left after 20,000 generations.
7. **On a patch of the hyperbolic plane, most of it at the edge or next to it, each rule goes its
   own way.** One did not settle at any size (the rule of finding 4). Two take 12 and 11 times as
   long at 16,384 cells as at 256, far steeper than on the torus (medians, B134/S01345: 45 to 543
   generations; B3,7,8,9/S0,5,6,9,12: 36 to 387). The medians of the other six are 7 to 144
   generations, for four of them below the torus's at every size. Conway's rule comes to rest too,
   by generation 87 in five soups of five on 3,720 squares. No prediction had been made for the
   patch.

What a soup does on the endless hyperbolic plane has not been tested: every surface here is finite.

## The predictions

Seven of the eight made at the start failed.

| | Said | Outcome |
| --- | --- | --- |
| P1 | closed surfaces are the torus, all 30 pairs | **failed**: 27 hold; the double torus fails for three rules |
| P2 | the Mobius strip is the cylinder | **failed** by its own rule: eight rules of nine agree; under the ninth neither settles from 64 up, and at 16 the strip, whose one edge is twice as long, takes eight times as long |
| P3 | an edge does not change the growth | **failed**: one rule does not settle, and in five of the other 24 pairs the time grows faster from 32 to 128 than on the torus. The gap to the torus shrinks with size, so that may be a passing effect of small sheets |
| P4 | most large soups do not notice the seam | **failed**: 35% at 128, not 50 to 90%, and one rule of nine shows no rise |
| P5 | closed hyperbolic edge triangles: within a factor two of the torus | **failed**: B123/S012 takes 2.1 to 3.2 times as long; B23/S013 is within 6% |
| P6 | closed hyperbolic hexagons are another world for B2/S34 | held, for a reason that was not foreseen (finding 6) |
| P7 | the fluctuations have Gumbel's shape | **failed**: 0.14 on the Klein bottle, 0.16 on the sphere, 0.17 on the projective plane, not 0.22; only the double torus has 0.22. The torus itself gives 0.14 at these sizes, so this says nothing about the surfaces |
| P8 | Conway's rule dies on the hyperbolic plane because of its 12 neighbours, not the edge | **failed**: it is the edge |
| E1 | the belt's life grows exponentially with the edge | held as written, up to 28 cells; **wrong beyond** (finding 4) |
| E2, E3 | it grows at least fivefold from 12 to 24 cells; the height does not matter | held |
| C1 | which of 26 closed surfaces boil under B2/S34 | held on all; 24 of them were new |

## Files

`measure.py` makes `records.jsonl` (about three hours on one core) and, with `--life`,
`life-records.jsonl`. `quiet.py` times soups that came to rest without the whole grid repeating (the
same number as the sweep's on 300 soups of 300). `judge.py` gives the verdicts on P1 to P8
(`results.json`) and `show.py` prints its tables. `activity.py`, `edge.py`, `edge_wide.py`,
`loops.py`, `chessboard.py` and `covers.py` are the looks that followed. The replications' own
programs are not kept here; the two findings of theirs that changed the most, the edge beyond 28
cells and the rings, are repeated in `edge_wide.py` and `covers.py`.

They need a LatticeLife with `--surface` and the closed hyperbolic surfaces: the commit this
repository pins (6244fec) has both.
