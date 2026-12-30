# The parity rule on every surface: derivations made before any measurement

Theorist A. `predict.py` beside this file turns what follows into numbers. No period and no
transient on any surface other than a torus was computed, simulated or looked up. What was checked
by machine is listed at the end; everything else is argument.

Marks: **[P]** proved here, **[S]** argued step by step but long enough to hold a slip, **[C]**
conjectured. All arithmetic is modulo 2.

## 0. Words, and three tools

T is the parity rule: x -> A x, A the adjacency matrix. The **period** P is the longest any state
has. For a linear map that is the period of T itself: the least p with T^(t+p) = T^t for large t.
The **transient** is the longest wait. A single soup can fall short of either. To measure them take
the least common multiple (and the largest wait) over starts at every kind of cell, or over several
soups.

v(n) is the power of 2 in n, n' the odd part of n. c(z) = z + 1/z. So c(z)^2 = c(z^2). P90ring(n),
P90row(n): rule 90's period on n cells in a circle, or in a line with two open ends.

**Tool 1, eigenvalues. [P]** Over a large enough field the states split by eigenvalue t of T. Where
t = 0 T dies out, and that part alone makes the transient. Elsewhere T = t + n with n nilpotent,
and (t + n)^q = t^q + n^q for q a power of 2. So P = (the least q with n^q = 0 at every t != 0)
times (the odd number lcm ord(t)).

**Tool 2, a mirror image or a deck motion of order 2. [P]** Let s permute the cells, s^2 = 1, move
every cell, and commute with T. Let V be all states and V^s those that s leaves alone. Then V^s =
(1 + s)V and V / V^s is a second copy of V^s with the same T. So T on V and on V^s have the same
eigenvalues; P(V) is P(V^s) or twice it; and transient(V^s) <= transient(V) <= 2 transient(V^s). If
s leaves some cells alone, then between the two copies of (1 + s)V sits a third piece: the states
of the fixed cells, with the rule "count only fixed neighbours", because all the others come in
mirror pairs and cancel.

When s is the deck motion of a double cover on which cells keep distinct neighbours, V^s is the
surface below. **So for a free double cover, P(cover) is P(base) or 2 P(base), always.** With a
group of 2^k motions acting freely, the odd parts of the periods agree and the 2-parts differ by at
most 2^k.

**Tool 3, which of the two. [P]** Take a surface covered by a W x H torus, squares say. Cells are
monomials x^i y^j with x^W = y^H = 1. The states of the surface are v + s v + ... A polynomial f(T)
kills them all exactly when f(T) j = 0 for every j in the ideal J made by the elements (1 + s +
...) v / v. At a pair of roots of unity (a, b), a^W' = b^H' = 1, the ring is F[e1, e2] /
(e1^(2^v(W)), e2^(2^v(H))) with x = a(1 + e1), y = b(1 + e2). If J contains a unit there, nothing
is lost there, and the surface sees the torus's full 2-part from that pair.

Hexagons cannot make the sphere or the projective plane.

## 1. Tori W x H

- **Squares. [P]** 1 + T = (1 + c(x))(1 + c(y)).
- **Hexagons. [P]** With z half a cell's height (z^(2H) = 1): T = c(z)^2 + c(x) c(z), on the
  monomials x^i z^k with i = k modulo 2.
- **Triangles. [P]** With X = c(x), Y = c(y): T^2 = 1 + X^2 + XY (edge), and T^2 = X^2 + Y^2 + X^3
  Y (edge+vertex). T itself has period twice that of T^2, unless all dies: T links up cells with
  down cells, so it is never a plain number where T^2 is one. For edge+vertex: its two off-diagonal
  entries (1+c+c^2) y^(+-1) + (1+c) y^(-+1) both vanish only where T^2's eigenvalue is 0.

The period follows from tool 1 by looking at each pair (a, b); `steps_period` does that for any
torus. The eigenvalues use only c(a) and c(b), so the odd part divides 2^s - 1, s = lcm(sord W',
sord H').

## 2. Squares on the plane and the cylinder **[P]**

Both are products of rows and circles: 1 + T = (1 + X)(1 + Y), X the row's or circle's own rule 90.
So all there is to know is X's minimal polynomial.

- Circle of n = 2^a n': 0 with multiplicity max(1, 2^(a-1)); each c(w), w^n' = 1, w != 1, with 2^a.
- Row of n cells, n + 1 = 2^b N: 0 with multiplicity 2^b - 1 (so not at all when n is even); each
  c(w), w^N = 1, w != 1, with 2^(b+1). (Its characteristic polynomial is (z^(n+1) + z^-(n+1)) / (z
  + 1/z) in t = z + 1/z, and a row's matrix has no smaller polynomial.)

The row is the circle of 2(n + 1) but for the multiplicity at 0: 2^b - 1 in place of 2^b. That is
the reflection argument: a zero line at each open edge, mirror images beyond.

At eigenvalues c, d with multiplicities i, j the 2-part is the next power of two from: max(i, j);
only i if c = 1; only j if d = 1; min(i, j) if both. (1 + c = 0 kills the other factor.)

**Statements.**
- Plane: P divides P(torus 2(w+1) x 2(h+1)). Cylinder: P divides P(torus w x 2(h+1)).
- Cylinder, h odd: equal to it, except h = 1 with w odd and w > 3, where the strip is a ring and P
  is half.
- Cylinder, h even: no eigenvalue c(a) survives from the constant column, so P can fall short. The
  sharpest case is h = 2: **P = 2 for every w**. And w x 4: P = 2^k ord of the group made by 1 +
  u(1 + c(a)), u of order 3.
- Plane and cylinder with h even, Mobius strip with h even: **no transient at all** unless w' and
  (h + 1)' have roots with (1 + c)(1 + d) = 1. n x n cylinders with n even: transient 0 for all n
  <= 24.
- Plane w x h dies exactly when w + 1 and h + 1 are both powers of 2. The 3 x 3 sheet takes 4
  generations, 7 x 7 takes 8, 15 x 15 takes 16: n + 1 for n x n.

Transients: at eigenvalue 0 the wait is the least t with (u + v)^t = 0 given u^i = v^j = 0, that is
C(t, k) even for all k < i with t - k < j. If i and j are powers of 2 that is max(i, j). Eigenvalue
0 occurs at (1, 1), and at pairs (a, b), neither 1, with (1 + c(a))(1 + c(b)) = 1.

## 3. Hexagons and triangles with an open edge

**Where reflection fails. [P]** A mirror line helps only if cells lie on it: they hold zeros, their
neighbours off the line come in pairs, and the zeros stay. For hexagons and edge triangles that is
true of the left and right sides (one empty column, period 2(w + 1)), so **their w x h plane sits
inside the cylinder 2(w + 1) x h**. It is false of the top and bottom sides on both: a triangle's
top side lies between cells, a hexagon sheet's top row is a zigzag. For edge+vertex triangles it is
false of all four sides, because a cell reaches two columns away.

**What the strip is instead. [P]** Take out the dependence on the column (a factor a per column, c
= c(a)). What is left is a chain of 2h places.
- Hexagons: heights 0..2h-1, with neighbours one place away (weight c) and two places away (weight
  1). With Y the chain's rule 90 this is Y^2 + cY + E_first + E_last. The two end terms are the
  failure. The eigenvalues solve c(p^(h+1)) c(m^(1/2)) = c(m^(h+1)) c(p^(1/2)) with c(p^(1/2))
  c(m^(1/2)) = c: height and width are mixed and the solutions are not roots of unity.
- Edge triangles: a chain with alternate weights c, 1, c, 1, ..., c, whose eigenvalues solve c
  U_h(Y) + U_(h-1)(Y) = 0. The same trouble.

So **no law in the size is expected for h >= 2**. What still holds:
- **[P]** P divides 2^k lcm(2^(js) - 1, j = 1..h), s = sord(W'), 2^k the power of two from h
  2^v(W), W the covering cylinder's width: the chain has a mirror image, so its polynomial is a
  square of one of degree h.
- **[P]** Hexagon and edge+vertex cylinders, and Mobius strips of odd width: P is a multiple of
  P90row(h), from states alike in every other column. (Even-width Mobius strips: of at least half.)
  Hexagon planes: the same when w is odd.
- **[P]** Edge triangles, w a multiple of 6 on the cylinder (3 divides w + 1 on the plane): c = 1
  makes all weights 1, so P is a multiple of P90row(2h). On the Mobius strip, of at least half.
- **[P]** P(cylinder 2w x h) is P(Mobius w x h) or twice it, on every lattice.
- **[P]** Exact when the sheet is one cell high: cylinders and Mobius strips w x 1 have P90ring(w),
  edge+vertex the ring rule c + c^2; hexagon and edge planes w x 1 have P90row(w); planes 1 x h
  have P90row(h), except edge triangles, where cells pair off: period 2, or 1 if h = 1.

## 4. The Klein bottle **[P]**

Its double cover is the torus 2w x h, by (x, row r) -> (x + w, row h-1-r). Tool 3 gives, for
squares and triangles, J = (x^w + y, 1 + y^2). At b != 1 J is everything. At b = 1 write E =
e1^(2^v(w)): J = (E + e2, e2^2).

- **Hexagons.** J = (.., 1 + z^2), and where z^2 = 1 the eigenvalue c(z)^2 + c(x)c(z) is 0. So all
  of the period lives where nothing is lost: **P = P(torus 2w x h), always.**
- **Squares: P = P(torus 2w x h) for every size but h = 3. For h = 3, P = P(torus w x 3)**, half of
  it unless w is a power of 2. (Three rows: at b != 1, c(b) = 1 and T is a plain number; at b = 1,
  h odd, the states are those of the w-ring.) For even h the pair b = 1 still gives the full
  2^(v(w)+1), since c(x)^(2^v(w)) (E + e2) = c(a) E e2 != 0.
- **Both triangle rules: P = P(torus 2w x h), always.** At b = 1 the terms u^(2q) e2 and e2^(2q+1)
  vanish for the same q as without J. The two shapes (w', h') = (5, 3) for edge and (3, 5), (7, 3)
  for edge+vertex, which have no unit pair with a, b != 1, come out equal as well.

For n x n squares: 2 P(torus n x n), n not a power of 2 and n != 3 (n = 5..15 was known). For n x n
triangles: twice as well when n is not a power of 2, and equal when it is. For n x n hexagons, n
even: **equal to the torus's**, not twice, because the longest 2-part there comes from the height.

Transients, squares (exact): max(2^(v(w)+1), 2^v(h)) if some a, b != 1 have (1+c(a))(1+c(b)) = 1.
If not: max(2^v(w), 2^v(h)/2) for even h, max(1, 2^v(w)/2) for odd h. So a 2^k x 2^k Klein bottle
dies in exactly 2^k generations, against 2^(k-1) on the torus. Other lattices: at most the torus's.

## 5. The Mobius strip of squares **[P]**

Double cover: the cylinder 2w x h. The row's flip is a polynomial in the row's own rule 90: with Y
= c(z) it is z^(h+1). Hence J = (x^w + z^(h+1)), and with u, y the local variables J = (u^(2^v(w))
+ y^(2^v(h+1))).

**P(Mobius w x h) = P(cylinder 2w x h), except** when w is not a power of 2 and
- h = 1: half (it is the w-ring), or
- h = 5 and 4 divides w: half. (Six = 2 * 3: at eigenvalue 0 the row has the single vector
  1,0,1,0,1, which is its own mirror image, so that part only sees a ring of w and not of 2w; and
  at the eigenvalue 1, 1 + Y is nilpotent and hides the width.)

Transients, with A = 2^v(w), B = 2^v(h+1): 2 max(A, B) if a pair as in section 4 exists for w',
(h+1)'. Else 0 if h is even; max(1, A/2) if B = 2; A - 1 if A = B; A if A > B >= 4; B if B > A >=
4; B - 1 if B > A and A <= 2.

## 6. The sphere of squares

**Shape. [P]** The sphere is the torus w x 2h modulo a half turn, but for the four curved corners.
There a cell a, its image and the two images of its neighbour b meet. The quotient would count a
once for itself and b twice, so 1 and 0 modulo 2; the sphere counts 0 and 1. So A = A_quotient +
the sum over the four corners of v v^t, v = a + b: a change of rank 4.

**The period is that of the torus w x 2h, or twice it. [P]** The mirror image S: column c -> w-1-c
moves every cell and keeps every corner. On states that are their own mirror image v . x = 0, so
the corners change nothing, and those states are the torus's states even in both directions. Rule
90 on such a circle keeps its minimal polynomial, so P there is all of P(torus w x 2h). Now tool 2.

**Which. [S]** Write states as a + S b, d = 1 + S, d^2 = 0. Then A = M + dN, M the rule on even
states and N = F(1+Y) + (1+X)G + FG, F and G marking the end columns and rows. The part without FG
belongs to the plain quotient, whose period tool 3 shows to be the torus's, so only C = FG counts,
the sum of e_p e_p^t over the four corners. With q the 2-part of P(torus), P doubles exactly when
the sum over i < q of n^i C n^(q-1-i) is not 0 at some eigenvalue t != 0. The states are F[X, Y] e
for one corner e, and the corners are e, Pe, Re, PRe with P = x^(w/2), R = y^h. So that sum is the
element

    D^(q-1) (1 + P P*)(1 + R R*),    D = T(x, y) + T(x*, y*)

in two copies of the ring, at pairs of places (a, b), (a*, b*) with the same eigenvalue.
Multiplying by (1 + PP*)(1 + RR*) is the same as setting P = P*, R = R*. Then, with A = 2^v(w) and
B = 2^v(2h), D^(q/2) = p (c(b) + c(b*))^(q/2) + r (c(a) + c(a*))^(q/2) + ..., with p present if A
>= B and r if B >= A.

So for w' > 1 and h' > 1 the period **doubles exactly when two different places share an eigenvalue
t != 0** and
- A > B: c(b) != c(b*); A < B: c(a) != c(a*); A = B >= 4: any two;
- A = B = 2: c(b) != c(b*) with a, a* != 1, or c(a) != c(a*) with b, b* != 1.

If w' and h' have a common factor there always are two: (z, 1) and (1, z), or (z, z) and (z^2, 1).
If one of them divides by 3 there mostly are as well. **So n x n spheres, n even and not a power of
2, have 2 P(torus n x 2n) = 4 P(torus n x n).**

When w' = 1: it doubles if A >= 2B and B >= 4 (h' >= 5), or if A >= 2B and A >= 8 (h' = 3). When h'
= 1: the same with the two directions exchanged. When both are 1 it dies.

Transient t0 = that of torus w x 2h: between t0 and 2 t0 **[P]**. For w and h powers of 2: exactly
t0 = max(w/2, h) if w = 4 or h = 2, and more than t0 otherwise **[S]**.

## 7. The projective plane of squares

Double cover: the sphere 2w x h. So P is P(sphere 2w x h) or half, and one of Q/2, Q, 2Q with Q =
P(torus 2w x 2h) **[P]**. On the sheet itself A = M + (1 + PR) N, with the same M and N as in
section 6, now for the whole sheet, and PR its half turn. Then the same calculation with one factor
(1 + PR) more **[S]**. With A = 2^v(2w), B = 2^v(2h), w', h' > 1, it is 2Q when two places share t
!= 0 and
- A > B: c(b) != c(b*), and b, b* != 1 if B = 2; A < B: the same the other way round;
- A = B: c(a)c(b) != c(a*)c(b*), and none of the four is 1 if A = 2.

It is Q/2 when h = 3, 4 divides w, w' > 1 and 3 does not divide w (and with w, h exchanged),
otherwise Q. For w' = 1: 2Q if h' >= 5, A >= 2B, B >= 4, or if h' = 3, A >= 4B; else Q.

**n x n: 4 P(torus n x n) for n even, not a power of 2. For odd n, 2 P(torus n x n), or 4 times**
when two such places exist; that is so whenever 3 divides n > 3, and at n = 13 and 17.

## 8. Edge triangles on the sphere and the projective plane **[P]**

A cell at a curved corner still meets three different cells at its sides. So these are plain
quotients, of the torus w x 2h (sphere, h even), of the torus <(w, 0), (2, 2h)> (sphere, h odd: the
lower fold sits one column over), and of 2w x 2h (projective plane).

- **Sphere: P equals that torus's.** J = (1 + y, 1 + x^2) is everything except at a = b = 1, and
  there the same powers vanish. The sheared torus is inside the torus w x wh.
- **Projective plane: P = P(torus 2w x 2h), except 2 x 2 and 6 x 2, where P = 2 and not 4.** n x n:
  2 P(torus n x n), also when n is a power of 2.

## 9. Edge+vertex triangles on the sphere and the projective plane

At a curved corner three cells a, b, c meet, each touching the other two once: a change v v^t, v =
a + b + c, for each corner.

**h even, sphere. [P]** S: column c -> -c is a mirror image that leaves columns 0 and w/2 alone.
The differences (1 + S)x are 0 there and even around, so v . x = 0, and they are the torus's. The
fixed columns are the third piece of tool 2: the cell at the top of column 0 has no neighbour above
it in its own column, so each is a row of h cells under rule 90 with open ends. So, with L =
lcm(P(torus w x 2h), P90row(h)):

**P is L, 2L or 4L.** The odd part is lcm of the torus's and of rule 90's on h + 1 cells: the
curved corners bring in the number h + 1, which nothing on the torus knows.

**If w and h are powers of 2, P = P90row(h) exactly**: the torus dies and only the columns are
left. w x 4: 6; w x 8: 14; w x 16: 30; whatever w is (8, 16, 32, ...).

**Projective plane [P]:** one of L/2, L, 2L, 4L with L made from the torus 2w x 2h and the same
column; for powers of 2, P90row(h) again. The guess in `predict.py` is 2L for both **[C]**, weakly
held.

**h odd. No law expected.** The lower folds sit one column over, no mirror image keeps all four,
and a change of rank 4 moves the eigenvalues.

## 10. The double torus

If both tori have the same width m = w/2 (4 must divide w for hexagons and triangles), exchanging
them is a free motion of order 2, and the surface is a double cover of the torus m x h branched at
the two ends of the door.

- **Hexagons and edge triangles: P is P(torus m x h) or twice it [P].** Neighbours are met at
  sides, and no side is at a branch point, so tool 2 applies as it stands. In characteristic 2 the
  torus is both a part and a quotient. Twice is the guess **[C]**. For hexagons with half the
  door's length odd it is nearly proved: the sides that cross the door add up to c(s2) + c(s3) over
  the two slanting directions, which must not be 0 at an eigenvalue with the longest 2-part.
- **Squares and edge+vertex triangles: P is 1, 2 or 4 times P(torus m x h) [P], for the true parity
  rule.** Around a branch point 8 squares (12 triangles) all touch one another. States alike on
  both tori follow the torus plus v v^t at each end, v all the cells round it (4, or 6). The mirror
  image in the door's line halves v, so on its even states nothing changes; those carry the torus's
  period. Use tool 2 for each of the two motions. (Edge+vertex 28 x 6 alone could be half: the
  square of the rule has an odd period on 14 x 6.)
- Where the torus m x h dies, the double torus dies, on every lattice **[P]**.

**A catch.** A square next to a branch point has 12 neighbours, an edge+vertex triangle 18.
B1357/S1357 says nothing of 9 or 11, so it is **not** the parity rule there and is not linear. The
claims need B1357911/S1357911 on squares, and odd counts to 17 on edge+vertex triangles. With the
usual rule string no law is expected.

**Unequal tori:** nothing exchanges them. States repeating every g columns, g the common divisor of
the widths, still run as on the torus g x h, so P is a multiple of that. On squares with w odd that
is P90ring(h). Beyond that no law is expected.

## 11. The hyperbolic patch, and closed hyperbolic surfaces

The patch: A is symmetric and that is all. No law expected. One cell: 1. Two cells: 2.

Closed ones: no abelian group, but the covers remain. Between moduli M and 2M with M even the group
of the cover has 2^k elements, so by tool 2 **the odd part of the period is the same all the way up
each doubling chain [P]**. Squares 40, 1280, 81920; squares 900, 14400; triangles 168, 10752 (each
neighbourhood); hexagons 32, 128, 1024, 8192, 65536; 144, 576, 2304, 18432; and the others in
`CLOSED_TOWERS`. The rule must count all odd numbers up to 12 on squares, 15 on edge+vertex
triangles. This does not say what the odd part is.

## 12. What replaces "births are always even" **[P]**

**On any graph, for any rule born on exactly the odd counts, whatever its survival set:**

    births of a generation = the number of live cells with an odd number of neighbours   (mod 2).

*Proof.* A dead cell is born when its live neighbours are odd in number, so births = sum over i of
(1 - x_i)(A x)_i mod 2 = sum_i (A x)_i - x^t A x. The second term counts every pair of adjacent
live cells twice. The first counts each live cell once for each of its neighbours. []

With survival on exactly the odd counts too, deaths = the number of live cells (mod 2), by the same
sum, and hence births = the next generation's population (mod 2).

**Always even, from every state, exactly when no cell has an odd number of neighbours:**

| | squares | hexagons | edge | edge+vertex |
| --- | --- | --- | --- | --- |
| torus, Klein bottle | yes (8) | yes (6) | no (3) | yes (12) |
| sphere | yes (8; 6 at corners) | - | no (3) | **no**: 12 cells have 9 |
| projective plane | yes (8; 6) | - | no (3) | **no**: 6 cells have 9 |
| double torus | yes (8; 12), true parity only | yes (6) | no (3) | yes (12; 18), true parity only |
| plane, cylinder, Mobius | no: 3 or 5 at edges | no: 3 or 5 | no: 2 at edges | no: 7 or 9 |
| hyperbolic patch | no | no | no | no |
| closed hyperbolic | yes (12) | yes (6) | no (3) | no (15) |

One cell high, cylinders and Mobius strips are rings and keep the law on every lattice (2 or 4
neighbours). So do a few scraps: a single cell, three hyperbolic squares or edge+vertex triangles,
edge planes 3 x 2, edge+vertex planes 3 x 1.

**Sharper, where it fails.**
- Edge triangles without an edge: births = population = next population (mod 2). The parity of the
  population never changes, and every generation has an even number of births or every one an odd
  number, as the start decides.
- Cylinders and Mobius strips, h >= 2, squares, hexagons and edge+vertex triangles: births = live
  cells in the top and bottom rows (mod 2). **If h + 1 = 2^b, births are always even from
  generation 2^(b-1) - 1 on** (h = 3: all but the first; h = 7: from the fourth). For any other h >
  1 they never settle to that. (The two end rows under rule 90 on h cells: e_1 + e_h dies exactly
  when h + 1 is a power of 2.)
- Edge+vertex triangles on the sphere: births = live cells among the 12 round the curved corners;
  on the projective plane, among the 6.

B1357/S1357 on the double torus of squares: the law fails (births were even in 121 of 160 random
states), since the cells with 9 or 11 live
neighbours are left out.

## What was checked by machine, and what was not

Checked:
- Torus formulas against stepping single cells: 708 tori of all four kinds up to 20 x 20 (squares)
  and 24 x 24, periods up to 3,000, all equal; square transients equal, the others within the
  bound. 45 sheared tori, all equal. The published n x n laws for n = 3 to 80, all four lattices.
- One-step matrix identities, never iterated, on all small sizes: every cover, quotient and corner
  term used in sections 2 to 10; A = M + (1+S)N on the sphere and A = M + (1+PR)N on the projective
  plane; the mirror images; the fixed columns; the chains of section 3. No failure.
- The number of neighbours of every cell against the table of section 12, and the births and deaths
  identities by one generation from random states.
- Two parts of the argument against each other: the projective formula is the same for w x h and h
  x w, and is the sphere's formula at 2w x h or half of it, at all 1,444 sizes from 3 to 40.

Two slips were found by these checks and mended: the edge+vertex plane does not sit in a cylinder,
and T's period is twice T^2's also when the latter is odd.

Not checked: any period or transient off the torus. Sections 6 and 7 are the longest arguments and
the likeliest to hold a slip, in the choice between the two or three proved possibilities. Small
sheets, where the stencil barely fits, were only covered by the matrix identities.
