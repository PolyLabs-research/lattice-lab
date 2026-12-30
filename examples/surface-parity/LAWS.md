# The parity rule on every surface: the laws

Every cell becomes the parity of its live neighbours. On a sheet of w x h cells that is a square 0/1
matrix M, and the question is how long its longest cycle is (the **period**) and how long the
longest wait before a cycle is (the **transient**). `laws.py` turns this page into numbers from w
and h alone. [PROOFS.md](PROOFS.md) holds the proofs. `engine.py` measures the same numbers from the
adjacency array and knows nothing of either page.

Where this stands, in short:

- The laws agree with all 4,332 measured sheets (sides up to 16; up to 32 x 16 on the double torus).
  That is no test of them: they were corrected and extended with those sheets in view, above all on
  the double torus. The only independent evidence is the theorists' frozen score, 20,659 of 20,666
  firm claims (`scores.json`). `laws.py` gives an exact period for 2,912 of the sheets (proved for
  2,690, sketched for 6, a fit for 216) and bounds for many of the rest. No claim is broken.
- "Fits the data only" means what it says: read off these sheets, and not tested on any other.

**Who has reviewed what.** The laws, the proofs and the reviews are all the work of an AI
model. **No person has checked any of it, and no proof assistant.**

- Two theorists wrote down the laws for the plane, cylinder, Mobius strip, Klein bottle, sphere and
  projective plane without seeing each other's notes (`predictions/a`, `predictions/b`). They knew
  of no measurement off the torus but some of n x n Klein bottles of squares. Where both claim
  something there they agree but for one sheet. The arguments for the double torus were found by two
  others **after** the measurements, with the data in view.
- Two referees, also an AI model, then rebuilt the arguments. The first read the tori, the open
  sheets of squares, the Klein bottle and the births. The second read the sphere, the projective
  plane, the double torus and the strips of hexagons and edge triangles. Neither found a false law.
  Between them they mended one false example and several gaps, proved most of what was marked
  "sketched", and moved two claims from "proved" to "sketched".
- Not refereed: strips of edge+vertex triangles, the hyperbolic surfaces, and the exact transients
  given for a few spheres. PROOFS.md itself was written after the referees were done. It was then
  read once more as a whole, by the same AI model, with the four steps marked "added", which the
  referees had not seen. That reading added three short arguments of its own, marked "added last"
  (one of them for those spheres), which have been read by nobody.

## The rule

The rule counts all of a cell's neighbours, however many it has. On squares and on edge+vertex
triangles B1357/S1357 is too short a name for it: at the two ends of the double torus's door a
square has 12 neighbours and a triangle 18, so every odd count up to 11 or 17 has to be named
(`engine.parity_rule` does it). With fewer the rule is not linear and nothing here applies.

## Words

- **Eigenvalues and chains.** Over a large enough field of characteristic 2 the states split by the
  eigenvalue t of M. At t = 0 states die out, and that part alone makes the transient. At t not 0,
  M = t + N with N nilpotent, and (t + N)^q = t^q + N^q for q a power of 2. So the period is an odd
  number (the least e with t^e = 1 for every t) times a power of 2 (the least one that is at least
  the longest **chain**, the least k with N^k = 0 at every t not 0). PROOFS.md calls the length of a
  chain its index.
- **Places.** a and b are roots of unity of odd order, a^w = 1 along the rows and b^h = 1 along the
  columns. c(a) = a + 1/a. A place is a pair (a, b), taken up to a -> 1/a and b -> 1/b.
- **A and m, B and n.** The width is A x m and the height B x n, with A and B powers of 2 and m and
  n odd.
- **T(W, H)** is the period of the ordinary W x H torus. **R(k)** is rule 90's period on a ring of k
  cells, and **row(h) = R(2h + 2)** its period on h cells in a line with open ends.

## The table

"Claimed" is the number of measured sheets for which `laws.py` gives the period exactly, out of all
measured. "First exception" is the smallest sheet at which the plain statement fails.

| Surface | Lattice | The law | Standing | First exception | Claimed |
| --- | --- | --- | --- | --- | --- |
| Torus | all four | T(w, h), from the places | proved | none | 392 of 392 |
| Plane | squares | rule 90 on a row, times rule 90 on a row. It is T(2w + 2, 2h + 2) at most sizes and always divides it | proved | less than that torus's: 2 x 4 | 256 of 256 |
| | hexagons | One row or column: rule 90. h = 2: a quadratic. w > 1 and w + 1 a power of 2, h even: lcm(2w + 2, row(h)). Otherwise bounds | proved; the third fits only; no law | no law from 2 x 3 on | 67 of 256 |
| | edge triangles | w + 1 = 2^k, w > 1, h > 2: exactly 2(w + 1), whatever h. w + 1 = 3 x 2^k, h > 2: 2^(k + 1) times the odd part of R(2h + 1), but half that at w = 5 with h even. h = 1: rule 90. w = 1, h > 1: 2. h = 2: a quadratic. Otherwise bounds | proved; else no law | no law from 4 x 3 on | 130 of 256 |
| | edge+vertex | one column: row(h). 2 x 1: 2. A multiple of row(h) if w is odd | proved; else no law | no law from 3 x 1 and 2 x 2 on | 17 of 256 |
| Cylinder | squares | rule 90 on a ring, times rule 90 on a row. It is T(w, 2h + 2) at most sizes and always divides it | proved | 5 x 1; 5 x 2 (**h = 2 has period 2 for every w**) | 224 of 224 |
| | hexagons | h = 1: R(w). h = 2: a quadratic. **w a power of 2: lcm(w, row(h))**, or 1 when h + 1 is a power of 2. Otherwise bounds | proved; the third fits only; no law | no law from 6 x 3 on | 56 of 112 |
| | edge triangles | **w = 2^k, h > 2: exactly w.** w = 3 x 2^k, h > 2: 2^k times the odd part of R(2h + 1). h = 1: R(w). h = 2: a quadratic. Otherwise bounds | proved; else no law | no law from 10 x 3 on | 84 of 112 |
| | edge+vertex | h = 1: a ring. w a power of 2: lcm(w/2, row(h)), or 1 when h + 1 is a power of 2. Otherwise bounds | proved; fits only; no law | no law from 6 x 2 on | 36 of 96 |
| Mobius strip | squares | that of the cylinder 2w x h | proved | half of it when w is not a power of 2 and h = 1 (3 x 1), or h = 5 and 4 divides w (12 x 5) | 224 of 224 |
| | hexagons | that of the cylinder 2w x h, or half. h = 1 and h = 2 exactly | proved | which of the two is open from 3 x 3 on | 14 of 112 |
| | edge triangles | that of the cylinder 2w x h, for h > 1 | proved | h = 1: R(w) | 64 of 120 |
| | edge+vertex | that of the cylinder 2w x h, or half. h = 1: a ring. w a power of 2, h > 2: lcm(w, row(h)) | proved; fits only | open from 6 x 2 on | 20 of 96 |
| Klein bottle | squares | T(2w, h) | proved | **h = 3: T(w, 3)**, half as long unless w is a power of 2 (3 x 3) | 196 of 196 |
| | the other three | T(2w, h) | proved | none | 302 of 302 |
| Sphere | squares | T(w, 2h), or twice it: twice when two places share an eigenvalue and differ in the right direction | proved | twice first at 6 x 3 | 105 of 105 |
| | hexagons | cannot be joined | | | |
| | edge triangles | h even: T(w, 2h). h odd: the torus rolled up by (w, 0) and (2, 2h) | proved | none | 64 of 64 |
| | edge+vertex, h even | L = lcm(T(w, 2h), row(h)), 2L or 4L. **L = row(h) when w and h are powers of 2**, where the torus dies. L when only w is one | proved; "L when only w is" fits only | 2L at 12 x 6 and 12 x 8 | 16 of 24 |
| | edge+vertex, h odd | none | no law | | 0 of 21 |
| Projective plane | squares | T(2w, 2h), twice it or half it, by the same test | proved, but 3 x 3 and 5 x 5 are settled by the records | twice first at 3 x 4; half first at 20 x 3, not measured | 196 of 196 |
| | hexagons | cannot be joined | | | |
| | edge triangles | T(2w, 2h) | proved | **2 x 2 and 6 x 2: half, period 2** | 64 of 64 |
| | edge+vertex | with L = lcm(T(2w, 2h), row(h)): L/2, L, 2L or 4L. L = row(h) when w and h are powers of 2. L when only w is one | proved; "L when only w is" fits only | 2L at 10 x 4, 10 x 12, 12 x 4, 12 x 6, 12 x 8, 12 x 16, 14 x 6 | 14 of 42 |
| Double torus, both halves s = w/2 wide | squares | 2 or 4 times T(s, h) if h > 3 and not both sides are powers of 2; it dies if both are. Which: [below](#the-door) | "2 or 4" proved; which: proved, sketched or fits only | h = 3 can give 1 (first at 40 x 3, not measured) | 178 of 182 |
| | hexagons | 2 T(s, h); it dies when h is a power of 2 | proved | **T(s, h) when s = 3A, h = 3B, A > 2B**: 24 x 3 | 98 of 98 |
| | edge triangles | 2 T(s, h) | proved | **T(s, h) when s = 3A, h = B, A not 2B**: 12 x 2 | 56 of 56 |
| | edge+vertex | 1, 2 or 4 times T(s, h). It dies when s and h are powers of 2 | "1, 2 or 4" proved; which, fits only | | 35 of 35 |
| Double torus, two widths | all four | a multiple of R(h) (squares, hexagons), R(2h) (edge+vertex; squares when the door is odd), R(s) and R(w - s) (squares, h odd), or 2 (edge) | no law; the bounds are proved | in general not a multiple of either half's period (on edge+vertex triangles always of one of the two so far) | 0 of 328 |
| Hyperbolic patch | all four | 1, 2 and 3 cells: periods 1, 2 and 1 | proved; else no law | no law from 4 cells on | 4 of 64 |
| Closed hyperbolic | all three shapes | none for the period. From remainders modulo M to 2M, M even, the odd part stays the same | the second is proved, given that one covers the other | | 0 of 43 |

**Transients.** Exact and proved on squares: torus, plane, cylinder, Mobius strip and Klein bottle.
For instance the n x n plane with n + 1 a power of 2 **and n > 1** dies in n + 1 generations (one
cell dies in 1), and the 2^k x 2^k Klein bottle in 2^k. On the sphere of squares the transient is
between that of T(w, 2h) and twice it; `laws.py` states it only for w and h powers of 2 with w = 4
or h = 2, where it is max(w/2, h) [7.4] (proved, but not refereed; 6 sheets). Elsewhere the
theorists have upper bounds, which all held and are not repeated.

## The ideas, one by one

Numbers in brackets are sections of PROOFS.md.

**Tori [2].** The shifts x (one column) and y (one row) commute, so at a place they are x = a(1 +
e), y = b(1 + f) with e and f nilpotent: e^A = 0, f^B = 0. The rules are

    squares                   1 + T = (1 + c(x)) (1 + c(y))
    hexagons                  T = c(z)^2 + c(x) c(z),  z half a cell's height, z^(2h) = 1
    edge triangles            T^2 = 1 + c(x)^2 + c(x) c(y)
    edge+vertex triangles     T^2 = c(x)^2 + c(y)^2 + c(x)^3 c(y).

The constant term at a place is the eigenvalue, and the chain is read off the others term by term.
`laws.py` does this and nothing else for every torus. On triangles T's period is twice that of T^2
unless everything dies. On the torus that is so because T takes up cells to down cells (edge) or
because its up-to-down part never vanishes where something lives (edge+vertex). **The Klein bottle,
the sphere and the projective plane each need an argument of their own** [4.3, 8, 9], because there
T is not linear over the shifts, or the two kinds of cells are joined to each other.

**Free double covers [1.5].** Let s permute the cells of a surface, with s^2 = 1, moving every cell
and keeping neighbours neighbours, so that no cell meets two copies of one neighbour **and none is
sent to a neighbour of itself**. The surface S below has for its states those of the cover that s
leaves alone, and the cover's states are two layers of these. Hence

    P(cover) is P(S) or 2 P(S),    t(S) <= t(cover) <= 2 t(S).

(Without the last condition a cell of S would be its own neighbour, which is not counted. That is
what goes wrong at the corners of a sphere.) This covers the Klein bottle (torus 2w x h), the Mobius
strip (cylinder 2w x h) and the projective plane (sphere 2w x h).

**Klein bottle [4].** Its states are those of the 2w x h torus with f(x + w, y) = f(x, -y). If b is
not 1, that ties two different places together and loses nothing. At b = 1 nothing is lost for even
h either: a ring of rows is two copies of what rule 90 generates there, and the flip exchanges them.
For odd h the bottle is only w round at b = 1. For h > 3 some living place with b not 1 still has
the longest chains. For h = 3 all of them have 1 + c(b) = 0, the rule there is the number 1, and
only the ring of w is left.

**Mobius strip of squares [5].** The same with the row's flip, which is a polynomial in the row's
rule 90. Going through the places one by one shows that half is lost in two cases only: h = 1, where
the strip *is* a ring of w, and h = 5 with 4 dividing w and w not a power of 2.

**The mirror at an open edge [1.2, 3].** Add an empty line beyond an open edge and the mirror image
beyond that. Neighbours of the line cancel in mirrored pairs, so it stays empty, *if the missing
cells form one line of cells that the mirror leaves in place*. That is so for all sides on squares
and for left and right on hexagons and edge triangles. So a row of h cells is a ring of 2(h + 1),
but for one chain, at b = 1, that is one shorter. For even h that place is missing, which is why the
cylinder with h = 2 has period 2 for every w.

**Strips of edge triangles [10].** The top side is no such line. Taking out the dependence on the
column leaves a chain of 2h places with the links c, 1, c, 1, ..., c. At c = 0 it falls into pairs,
which is why widths 2^k give a power of 2 whatever the height; how large a power is read off the
orders of the roots of its polynomial near c = 0. At c = 1 it is rule 90 on 2h cells, which is where
2h + 1 comes from. For two rows the eigenvalue solves e^2 + e = c^2. All of this is proved now. For
other widths the eigenvalues are not roots of unity and we found no law.

**Strips of hexagons and of edge+vertex triangles [11].** Two rows of hexagons are proved: e^2 + c
e = 1 + c^2. For any height the cells that a left-right mirror keeps carry rule 90 on a column, so
row(h) divides the period on cylinders, Mobius strips and planes of odd width. When the ring is a
power of 2 wide the odd part is a column's (proved). *The power of 2 is only a fit*: the larger of
the column's and the ring's width (hexagons) or half that (edge+vertex). It holds on all 107
measured sheets of this kind that are more than two rows high (or, on edge+vertex cylinders, more
than one). It fails on hexagon planes with h odd (3 x 5, 3 x 9, 3 x 13, 7 x 11) and on edge+vertex
Mobius strips with h = 2, where no claim is made.

**Edge triangles on the sphere and the projective plane [8].** A half turn about a corner of a cell
takes no triangle to a neighbour of itself or a neighbour to another. So these are plain double
covers: the sphere has the period of T(w, 2h), or for odd h, where the lower fold sits one column
over, that of the torus rolled up by (w, 0) and (2, 2h). On the projective plane two motions are
left over, and something is lost at two sizes, 2 x 2 and 6 x 2.

**Squares there: once or twice [7.1].** Round a curved corner two cells p, q and their images meet.
The plain fold would count p once for itself and q twice; the sphere counts p not at all and q once.
So M is the fold's rule plus v v^t for each corner, v = p + q. The mirror image c -> w - 1 - c moves
every cell and turns each v into itself, so on states that are their own mirror image the corners
change nothing, and those carry all of T(w, 2h). So P is T(w, 2h) or twice it, and on the projective
plane half, once or twice T(2w, 2h).

**Which of these [7.2, 7.3].** To first order the corners add the element (T + T')^(q-1) (1 + P
P')(1 + Q Q') at two places that share an eigenvalue, P and Q being the shifts half way round. It
can be multiplied out in every case. With A the power of 2 in w (2w on the projective plane) and B
that in 2h, and w, h not powers of 2, the period doubles exactly when **two different places (a, b),
(a', b') share an eigenvalue t not 0** and

| | sphere | projective plane |
| --- | --- | --- |
| A > B | c(b) differs from c(b') | the same, and b, b' not 1 if B = 2 |
| A < B | c(a) differs from c(a') | the same, and a, a' not 1 if A = 2 |
| A = B > 2 | always | c(a) + c(b) differs from c(a') + c(b') |
| A = B = 2 | c(b) differs, a and a' not 1; or c(a) differs, b and b' not 1 | the same sums differ, none of the four is 1 |

If w is a power of 2, h is not, n is h's odd part: the sphere doubles when A >= 2B and B >= 4
(n > 3), or A >= 2B and A >= 8 (n = 3); the projective plane when A >= 2B and B >= 4 (n > 3), or
A >= 4B (n = 3). With w and h exchanged the same holds. The projective plane has *half* of T(2w, 2h)
exactly when h = 3, 4 divides w, 3 does not and w is not a power of 2 (or the same with w and h
exchanged). That case first occurs at 20 x 3, beyond the measured sheets, so it is proved
but **untested**. That 3 x 3 and 5 x 5 are not halved comes from the records, not from the argument.
A consequence: for n even and not a power of 2 the n x n sphere and the n x n projective plane have
4 T(n, n).

**Edge+vertex triangles there [9].** Three cells meet at each curved corner, and the mirror through
the corners **keeps two columns** (one on the projective plane). They carry rule 90 on h cells with
open ends, beside two copies of the torus's rule. So the odd part is that of L = lcm(T(w, 2h),
row(h)) and the period is L, 2L or 4L, on the projective plane L/2 to 4L with 2w for w. That is how
h + 1, which nothing on a torus knows, gets in. If w and h are powers of 2 the torus dies, and the
period is row(h) exactly: 6 at 8 x 4, 14 at 8 x 8, 30 at 16 x 16. In the data the power of 2 is only
ever L's or twice that. *That it is L's when only w is a power of 2 is a fit.* With h odd no mirror
keeps all four corners, and there is no law.

## The door

The double torus is two tori side by side, s and w - s columns wide, joined through a door: along
one line between two rows, for the length of the door, the cells above in one half meet the cells
below in the other. On squares the door is max(s/3 rounded down, min(4, s/2 rounded down)) columns
wide, on the other lattices that rounded down to an even number. At each of its two ends the surface
has a point with twice the full angle round it.

**Two halves of one width [12].** Here A, m, B and n belong to the half, s = A x m and h = B x n.
Let T be the rule on one half, and e = 1 + (swap the halves), e^2 = 0. Then

    M = T + W + e (W + H),     W = v v^t + v' v'^t.

v and v' are the 4 (6) cells of one half round the two ends of the door, H joins the pairs that
touch in T only through the door. On hexagons and edge triangles neighbours meet at sides, no side
is at an end, and W = 0. The mirror in the door's line makes every product with two W's, and nothing
or one H between them, vanish. So with G = 1/(z + T) the inverse of z + M is exactly

    1/(z + M) = G + G W G + e [ G (W + H) G + G W G H G + G H G W G ].

**The criterion: the longest chain of the double torus at an eigenvalue t is the order of the pole
of this at z = t.** With q the half's own power of 2 at t, the middle terms reach 2q at most and the
last two 3q. So the period is 1, 2 or 4 times the half's, 1 or 2 times where W = 0. (An earlier
version of this page put the same thing through the powers of M and cut them to one eigenvalue too
early.) An equivalent calculation agrees with all 371 measured double tori with equal halves. It is
a calculation on a half and not a formula, so `laws.py` does not use it. What follows is what it
comes to.

**Hexagons: twice, unless s = 3A and h = 3B with A > 2B [14].** The door is never a multiple of m,
so a place with a not 1 meets its mirror image through the door and doubles. If m = n = 3 only a = 1
lives. The door is then A columns wide, for these states *all* of the width, and the two halves are
one torus A x 2h.

**Edge triangles: twice, unless s = 3A and h = B with A not 2B [15].** The same on the square of the
rule.

**Squares: 2 or 4 for h > 3 [13].** At least 2 by comparing a longest place (a, b) with (1/a, b), or
with itself where a = 1: that covers every longest place there can be. Then:

- *h = 3* [13.3]. c(b) = 1 at b not 1, so the rule is the number 1 on all those states, and the door
  makes **chains of 1 become 4 long**. States the same down the columns keep rule 90's chains,
  unless 3 divides s. So the factor is 4 if s is odd or a power of 2; otherwise 2 if 3 divides s or
  A = 2; otherwise 1. Proved. *This is where the paper predictions went wrong*: squares 8 x 3, 16 x
  3 and 32 x 3 (theorist A), and hexagons 12 x 3 (both). The factor 1 first appears at 40 x 3 and is
  untested.
- *One side odd, and no place with the longest chains shares its eigenvalue with another* [13.4]: 2.
  Proved. (For s odd, places alike in c(a) count as one; for h odd, places with b = 1 do not count.)
  The two ends of the door give the same alternating form, and cancel.
- *3 divides h, 3 does not divide s, and B is the half's longest chain* [13.5]: 4. Proved.
- *Otherwise* 4 when (i) a place with the longest chains is nilpotent in both directions, or (ii) it
  shares its eigenvalue with another place. **This is a pattern that fits, with a reason but no
  proof.** Two families in it are **sketched**: h = B >= 4A, A > 1 and s neither A nor 3A (20 x 8,
  20 x 16, 28 x 8, 28 x 16); and both sides even, neither a power of 2 or 3 times one, 3 not
  dividing both, and some eigenvalue other than 1 belonging to one place only (20 x 14, 28 x 10).
  They were called proved here before. The referee found no derivation written down and could not
  rebuild one.
- *Exceptions to the pattern, read off the data.* s = 8 with h twice an odd number above 3: 2, not 4
  (16 x 10, 16 x 14). A = 2: the eigenvalue 1 does not count unless 6 divides h (12 x 5 on). h = 4
  with s even and not a power of 2: 2 at the four measured sheets (12 x 4, 20 x 4, 24 x 4 and 28
  x 4), but it depends on the door's width, so no claim. For s odd, two places with a^door =
  a'^door = 1 do not count (30 x 5, 30 x 10 and 30 x 13).

**Edge+vertex triangles: 1, 2 or 4 [16].** Which follows the same pattern (with chains of at least 4
needed in the x direction, and 2 always at s = 8). It fits all 29 sheets that live, and only fits:
four of the 29, those at s = 8, were put in from the data.

**Two halves of two widths [16].** Nothing swaps them, and there is no law. States constant along
the rows still follow the torus, so on squares and hexagons R(h) divides the period. The columns and
rows that a mirror of the door keeps give the other multiples in the table.

**Where the finders disagreed.** They worked apart, and where both give a number it is the same one:
on every measured sheet, and for squares on all 1,789 half sizes up to 64 x 64 where both do and the
roots of unity lie in a field of at most 2^24 elements (formulas only). They differ in what they
call proved and in how far they go. For s a power of 2 and h even on squares one says 4 and the
other makes no claim at s = 8 when 4 divides h > 16; `laws.py` says 4, as a fit. For h = 4 and s
even one gives 2 or 4 by the door, the other nothing; left open. Only one of them has the pattern
for edge+vertex triangles; kept, as a fit.

## What replaces "births are always even"

On the torus every generation of the parity rule on squares has an even number of births. The law
behind it holds on **any** graph and any surface:

> **births = the number of live cells that have an odd number of neighbours (modulo 2).**

*Proof.* Let x be the state (0s and 1s) and M the adjacency matrix. A dead cell is born when its
live neighbours are odd in number, so modulo 2

    births = sum over i of (1 - x_i) (M x)_i = sum over i of (M x)_i  +  x^t M x.

The last term counts each pair of live neighbours twice, so it is 0. The first counts each live cell
once for each of its neighbours. []

The middle step also shows that **the number of survivors is always even**. So births are always
even, from every start, exactly where every cell has an even number of neighbours:

| | squares | hexagons | edge triangles | edge+vertex triangles |
| --- | --- | --- | --- | --- |
| torus, Klein bottle | yes (8) | yes (6) | no (3) | yes (12) |
| double torus | yes (8, 12 at the door's ends) | yes (6) | no (3) | yes (12, 18 at the door's ends) |
| sphere, projective plane | yes (8, 6 at the curved corners) | cannot be joined | no (3) | no (9 at the curved corners) |
| plane, cylinder, Mobius strip | no (3 or 5 at an edge) | no (3 or 5) | no (3) | no (7 or 9; on a plane also 5) |
| hyperbolic patch | no | no | no | no |
| closed hyperbolic | yes (12) | yes (6) | no (3) | no (15) |

Cylinders and Mobius strips one cell high are rings and keep it on every lattice; so do a few
scraps, such as a single cell. Where it fails it fails in a definite way:

- *Edge triangles on a surface without an edge*: every cell has 3 neighbours, so births have the
  parity of the population, and since survivors are even so has the next population. **The parity of
  the population never changes.**
- *Cylinders and Mobius strips of the other three, h > 1*: births have the parity of the live cells
  in the top and bottom rows. If h + 1 = 2^k they are always even from generation 2^(k-1) - 1 on,
  counting the start as 0 (h = 3: all but the first; h = 7: from the fourth). For other h > 1 they
  never settle to that.
- *Edge+vertex triangles*: the parity of the live cells among the 12 round the sphere's curved
  corners, or the 6 on the projective plane.

`births.py` counts births in LatticeLife itself: 56,400 generations over every pair above, and the
law was never broken.

## What was checked, and what was not

Checked:

- Every claim of `laws.py` against every sheet in `records.jsonl`
  (`tests/test_surface_parity_laws.py`, under a second): none broken.
- The counts below come from scripts that are not kept in this repository, so a reader cannot repeat
  them as they stand.
- Its torus formula against `engine.py` on tori up to 40 x 40 with at most 700 cells, drawn at
  random on all four lattices: no difference in some 13,000 draws.
- Its laws for the plane, cylinder, Mobius strip, Klein bottle, sphere and projective plane against
  both theorists' frozen code on random sizes up to 48 x 40, formula against formula: no difference
  in some 3,700 periods each. This compares paper with paper; no such sheet was measured.
- By the referees, at small sizes or as polynomials with no sheet behind them: the chains of the
  squares' planes, cylinders, Mobius strips and Klein bottles eigenvalue by eigenvalue against all
  900 records, the cover of 550 Klein bottles
  and Mobius strips for one step, the door's matrices of 151 double tori, and the rows of the
  doubling tables for w a power of 2.
- At the last reading, again as polynomials with no sheet behind them: both doubling tables whole,
  against the element of [7.2, 7.3] multiplied out at 557 sizes; the halving with h = 3 at 12
  widths; and the transients of [7.4]. No difference.
- The settling of births on cylinders and Mobius strips: by the authors from random states, and by
  the first referee, who followed the two end rows on 810 strips up to 16 x 16.

Not checked:

- **No period or transient was measured above 16 cells a side off the torus** (32 x 16 on the double
  torus). Those sizes are held out for a registered test. Statements about them are predictions,
  above all: squares 40 x 3 and 56 x 3 on the double torus (factor 1); hexagons 48 x 3 and 48 x 6
  (factor 1) against 48 x 12 (factor 2); edge triangles 48 x 2 and 48 x 8 (factor 1) against 48 x 4
  (factor 2); squares 20 x 3 on the projective plane (half); hexagon cylinders 32 wide.
- The proofs, by a person or a proof assistant. The likeliest places for a slip are the longest
  arguments: the doubling tables [7], the chains at a = 1 on strips of edge triangles [10.3], and
  the door [13.2, 13.4, 14, 15].
- Closed hyperbolic doubling is nearly untested. The records hold six pairs (squares 40 and 1,280;
  hexagons 32, 128 and 1,024; 144, 576 and 2,304; 480 and 1,920). All six agree, but in every one
  the odd part is 1.
