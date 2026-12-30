# The parity rule's period on nine surfaces: predictions made on paper

Written before any period or transient was computed on a surface other than a torus. `predict.py`
turns these notes into numbers. Each claim is marked **proved**, **sketched** (every step is there
but not every step was written out with care, or one step rests on algebra checked by machine) or
**guessed**.

The rule here is the true parity rule: a cell becomes the parity of its live neighbours, however many
neighbours it has. Where a cell has more than the lattice's usual number (squares: 12 at the double
torus's two curved corners and inside the hyperbolic patch; edge+vertex triangles: 18 and 15) the
rule string has to name the odd counts up to that number. B1357/S1357 taken literally is not
linear there, and nothing below applies to it.

"Period" is the longest over all states. For a linear map A over GF(2) it is the least P with
A^(t + P) = A^t for large t: an odd part, the least common multiple of the orders of the nonzero
eigenvalues, times a power of 2, the least one at or above the largest Jordan block of a nonzero
eigenvalue. The longest transient is the largest Jordan block of the eigenvalue 0. Write c(x) = x + 1/x,
and P90(n) for rule 90's period on a ring of n cells: 2^a R(m) when n = 2^a m with m odd, 1 when
m = 1. A row of n cells with open ends has period P90(2(n + 1)) (section 2).

## 1. Four tools

**Covers (proved).** Let a group K act on a surface so that no motion but standing still
fixes a cell or makes a cell meet two copies of one neighbour. The states of the quotient are the
states of the cover that K leaves alone, so the quotient's period divides the cover's. When K has two
members, s and standing still, 1 + s maps the cover's states onto a subspace of the quotient's and
kills exactly the quotient's. So the cover's rule has two layers, each the quotient's or part of it,
and

    P(quotient) divides P(cover) divides 2 P(quotient);

the transient of the cover is between the quotient's and twice it. For a K of order 2^k the odd parts
are equal in the same way. Consequences for every lattice, wherever both sizes exist:

- P(cylinder w x h) divides P(cylinder 2w x h) divides 2 P(cylinder w x h);
- the same for a Klein bottle w x h and the torus 2w x h; for a Mobius strip w x h and the cylinder
  2w x h; for a projective plane w x h and the sphere 2w x h;
- the same for the double torus (w divisible by 4, or even on squares) and the surface it folds
  onto when its two halves are laid on each other (section 7).

**A zero line (proved).** Take a line of cells that a mirror of the lattice leaves in place, and a state that is
0 on it and the same on both sides of it. A cell of the line has its neighbours off the line in mirrored pairs, which
cancel in characteristic 2, so the line stays 0 and the state stays the same on both sides. So an open side can be
replaced by a mirror when the missing cells that matter form ONE line of cells that the mirror fixes. Which sides that is true of:

| Side | Squares | Hexagons | Edge triangles | Edge+vertex triangles |
| --- | --- | --- | --- | --- |
| top and bottom | yes | no: zigzag rim, even columns see two layers beyond | no: a mirror line runs along sides, not through cells | no, likewise |
| left and right | yes | yes | yes | no: cells see two columns beyond |

**What a mirror leaves in place (proved).** Let s be a symmetry of any surface with s^2 = 1, and Fix the
cells it does not move. A cell of Fix has its other neighbours in pairs {c, s c}. On states with
f = f after s these cancel, so the rule on Fix alone (each cell the parity of its neighbours IN Fix) is a
quotient of a restriction of the rule. Hence **P(rule on Fix) divides P(surface)**. This is how rule 90
gets into surfaces that sit in no torus. For x -> -x the cells left in place are columns, and a column
is rule 90 on a row (or a ring), except for edge triangles, where it falls into pairs (period 2).
For triangles x -> -x is about the middle of a cell. Checked on the adjacency arrays: what is
left is exactly the paths and rings used below.

**A corner term that sees itself as nothing (proved).** Let A = Q + sum of u_i u_i^T with Q symmetric,
and suppose u_i^T Q^j u_k = 0 for all i, j, k. Then A^N = Q^N + sum over i + j = N - 1 of
Q^i (sum u u^T) Q^j, A and Q have the same eigenvalues with the same multiplicities, and
P(Q | W^perp) divides P(A) divides 2 P(Q), where W is spanned by the Q^j u_i. The condition holds
whenever all the u_i lie in the states S that some symmetry of Q without fixed cells leaves alone,
because S is its own orthogonal complement.

## 2. Squares: torus, plane, cylinder (proved, exact)

A = (1 + X)(1 + Y) + 1, with X and Y the row and column rule 90. A ring of n = 2^a m gives X the
eigenvalues c(alpha), alpha^m = 1, with blocks of depth 2^a at alpha != 1 and max(1, 2^(a-1)) at
alpha = 1 (there c = e^2 / (1 + e)). A row of h cells with open ends, h + 1 = 2^b n, has the
characteristic polynomial F(z), z F(z) = that of c on a ring of 2(h + 1), and it is also the minimal one,
so depth 2^(b+1) at beta != 1 and 2^b - 1 at beta = 1. **The open row is the ring of 2(h + 1) but for one block one
smaller; when h is even the root 1 is missing altogether.**

At a pair of roots the eigenvalue is lambda = c + c' + c c' and the nilpotent part is
D = (1 + c') N1 + (1 + c) N2 + N1 N2 with N1^p = N2^q = 0. D^(2^k) = 0 exactly when p <= 2^k or c' = 1,
and q <= 2^k or c = 1, and min(p, q) <= 2^k. If lambda = 0 both 1 + c and 1 + c' are units and D dies after exactly
max(p, q) steps when p, q are powers of 2 (after the least power of 2 >= max(p, q) when one is 2^b - 1 and
neither is 1). The period is the least common multiple over the pairs, the transient the largest
depth at lambda = 0. For w = 2^a m the 2-part on the w x h torus, m and n >= 3, is max(2^a, 2^b).

So the plane w x h divides the torus 2(w + 1) x 2(h + 1) and the cylinder w x h divides the torus
w x 2(h + 1), nearly always with equality. Where it fails:

- **cylinder w x 2: period 2 and transient 0 for every w** (A = (1 + X) J + 1 with J^2 = 0);
- a cylinder with h even lacks the eigenvalues of rule 90 along the ring.

## 3. Klein bottle

**Squares (proved, exact).** States: f on the 2w x h torus with x^w f = f upside down. Upside down swaps
beta and 1/beta, so at beta != 1 the whole local algebra of the 2w x h torus acts faithfully. At
beta = 1 with h even it still does (the states of a ring of 2^b cells are free over c(y) and the reversal,
which has no fixed row). With h odd, at beta = 1 the bottle behaves as the w x h torus. Hence:

- h even: period and transient are the 2w x h torus's;
- h odd >= 5: the period is the 2w x h torus's;
- **h = 3: the period is the w x 3 torus's, not twice it.** There 1 + c(beta) = 0, so the doubling at
  beta != 1 has nothing to act on.

The published factor 2 at odd n x n, n = 5 to 15, comes out; 3 x 3 is predicted to have period 1.

**Hexagons (proved):** lambda = c_b (c_a + c_b) in half-row coordinates, so a nonzero eigenvalue needs
beta != 1: **the period is the 2w x h torus's at every size, odd widths included.**

**Triangles, both kinds (proved):** each motion upside down swaps up and down cells, so the bottle's states
are arbitrary functions on the torus's up cells. The rule's square is multiplication by one element F of
the group ring, F = 1 + X^2 + X Y for edge and X^2 + X^3 Y + Y^2 for edge+vertex (X = c(x), Y = c(y), x along
columns, y along rows). It acts faithfully, and the period is twice F's (the rule itself is never a scalar).
**The period is the 2w x h torus's.**

Rectangular tori (proved, and checked on real tori): the hexagon's and the triangles' periods follow
from their D's: hexagon D = N2^2 + c_a N2 + c_b N1 + N1 N2 on the ring pair (w, 2h); triangles as
expanded from F on (w, h).

## 4. Mobius strip

**Squares (proved, exact).** With h + 1 = 2^b n and w = 2^a m the join says x^w = the reversal of the open row,
and that reversal is 1 + (N2 / c_b)^(2^b) at beta != 1 and 1 + sum of N2^(2^b - 2^j), 1 <= j < b, at
beta = 1. So the local algebra is that of the 2w x 2(h + 1) torus with one relation between
the highest halves of N1 and N2. Same eigenvalues as the cylinder; the 2-part is read off case by case
(`_mobius_two_part`). It is the cylinder 2w x h's or half of it.

**Edge triangles, h >= 2 (proved):** as for the Klein bottle, the square of the rule on up cells decides, and
a mirror column holds a pair of period 2: **the period is that of the cylinder 2w x h.**

**Hexagons, edge+vertex triangles:** no law, but the cylinder 2w x h's period or half of it, and
P90(2(h + 1)) divides it (proved).

## 5. Sphere

The sphere is the w x 2h torus divided by a half turn about a corner of a cell (for triangles with h odd the
torus is a skew one, rolled up by (w, 0) and (2, 2h)). No cell is fixed. Let Q be the torus's rule on states
the half turn leaves alone. Checked on the arrays at every size up to 16 x 8:

    squares:                A = Q + four terms u u^T, u = the two cells round a curved corner
    edge triangles:         A = Q exactly
    edge+vertex triangles:  A = Q + four terms u u^T, u = the three cells round a curved corner

**Edge triangles (proved):** the half turn swaps up and down, so as in section 3 **the period is that of the
covering torus**: w x 2h for h even, the skew torus for h odd.

**Squares.** The mirror x -> -x has no fixed cell and leaves every u alone, and the states it leaves alone
carry the whole algebra of the w x 2h torus. So (**proved**) the eigenvalues are the torus's, and
**the period is the w x 2h torus's or twice it**, the transient at most twice the torus's. Which one
(**sketched**): let 2^k be the 2-part of the torus's period. The period stays exactly when

    (D + D')^(2^k - 1) (r1 + r1' + r1 r1') (r2 + r2' + r2 r2') = 0

in the product of the local algebras of every two pairs of roots with the same nonzero eigenvalue, where
1 + r1 and 1 + r2 are the shifts half way round. (The four u's are 1 and these shifts of a generator, whence
the two factors.) A pair with itself gives 0 when m, n >= 3. So with w = 2^a m, h = 2^b n:

- m, n >= 3: doubled exactly when two different pairs (c_a, c_b), (c_a', c_b') have one eigenvalue
  lambda != 0 and c_b != c_b' (if a > b + 1), c_a != c_a' (if a < b + 1), or either (if a = b + 1 > 1). For
  a = 1, b = 0 the pair must have c_b != c_b' with neither c_a, c_a' zero, or the other way round. In
  particular it is doubled for w = 2h, h odd, and usually whenever m and n share a factor;
- m = 1, n >= 5: doubled exactly when a >= b + 2 and b >= 1. m = 1, n = 3: when a >= b + 2, a >= 3.
  **8 x 5 is not doubled, 8 x 10 is;**
- n = 1, m >= 5: when b >= a >= 2; n = 1, m = 3: when b >= a and b >= 2;
- m = n = 1: every state dies.

**Edge+vertex triangles, h even (odd part proved).** x -> -x now fixes two columns, each an open row of h
cells once the corner cells' meeting with themselves is left out. Layers: the torus's rule on states the
mirror makes, rule 90 on two open rows of h cells, the torus's rule again. Hence

    odd part = lcm(odd part of the w x 2h torus's period, R(odd part of h + 1)),

P90(2(h + 1)) divides the period and the period divides 4 lcm(torus, P90(2(h + 1))). **When w and h are powers
of 2 the torus dies but the sphere does not: its period is exactly 2 R(h + 1)**, for instance 6 on 8 x 4.
That the 2-part is otherwise twice the least common multiple's is a guess, no more.

With h odd no mirror passes through the curved corners at every width, and no law is expected.

## 6. Projective plane

It is the 2w x 2h torus divided by four motions, or the sphere 2w x h by two. Checked: A = Q + two terms
u u^T on squares (two cells) and edge+vertex triangles (three), A = Q on edge triangles.

**Edge triangles (proved):** the period is the 2w x 2h torus's, except on 2 x 2 (four cells all touching: period
2, not 4). For w a power of 2 this used that the two motions send row 0 to rows that cannot cancel.

**Squares (sketched, exact).** At each pair of roots Q carries the 2w x 2h torus's algebra, with N1 or N2 cut
to half depth when h or w is odd and the other root is 1. The u's lie in the states of the sheet's
half turn; there u = r1 + r2 + r1 r2 times a generator. The doubling criterion is as in section 5 with corner
term r1 r1' (r2 + r2') + r2 r2' (r1 + r1') + r1 r1' r2 r2'. Result, w = 2^a m, h = 2^b n, m, n >= 3:

- doubled when two pairs of roots have one eigenvalue lambda != 0 and c_b != c_b' (a > b), c_a != c_a' (a < b),
  or c_a + c_a' != c_b + c_b' (a = b); if the smaller of a, b is 0, with the smaller one's c's (both for a = b = 0) nonzero;
- n = 3, b = 0, a >= 1: the flat period is half the 2w x 6 torus's 2-part, doubled when a = 1 or 3 | m;
- m = 1: doubled when a > b >= 1 (n >= 5), a >= b + 2 (n = 3). All of it with w and h exchanged as well.

So exchanging w and h does not change the period (**proved**: it is a symmetry of the surface).

**Edge+vertex triangles (odd part proved):** one mirror column of h cells: odd part lcm(odd part of the 2w x 2h
torus's period, R(odd part of h + 1)); for w, h powers of 2 the period is exactly 2 R(h + 1).

On n x n sheets with n from 3 to 32 this predicts the 2n x 2n torus's period at n = 3, 4, 5, 7, 8, 11, 16, 19, 23, 25, 29, 32
and twice it at the others (at powers of 2 every state dies).

## 7. Double torus

**Equal halves of width s** (squares: w even; others: w divisible by 4). Swapping the two tori is a symmetry
that fixes no cell. On states that are the same on both, the rule is, checked on the arrays:

    hexagons, edge triangles:          the s x h torus's rule exactly
    squares, edge+vertex triangles:    that rule + two terms q q^T, q = the 4 or 6 cells round a door end

So for hexagons and edge triangles it IS a double cover for the rule, though the surface is branched: **the
period is the s x h torus's or twice it** (proved). For the other two, both q's are left alone by the mirror in the
door's line, which fixes no cell of the torus (h even) or is dealt with by the same cancellation (h odd), so
the corner tool applies: **the odd part is the s x h torus's and the period is 1, 2 or 4 times it** (proved).
It dies when the torus does (s and h powers of 2 on squares and edge+vertex triangles).

Guesses: twice for hexagons and edge triangles; on squares 4 times when two different pairs (c_a, c_b) share a nonzero
eigenvalue, else 2 times. (For s, h odd and no such coincidence the factor 2 is sketched: the
mirror through the door's middle forces the second-order term to cancel.) On squares, when the door is an odd number
of columns wide, the mirror column through it is a ring of 2h cells, so P90(2h) divides the period.

**Unequal halves:** no common shift, no law. Proved divisors: P90(h) for squares and hexagons (states the same along
rows; for squares P90(2h) if the door's width is odd, and P90(s), P90(w - s) if h is odd), 2 for edge triangles, and
P90(2h) for edge+vertex triangles (at equal halves too).

## 8. Open sheets of hexagons and triangles

One row of hexagons or edge triangles is rule 90 on a row or ring, and so is one column of hexagons or edge+vertex
triangles; one ring of edge+vertex triangles is c + c^2 on that ring (all exact, proved). Otherwise the rows give a
small matrix with z = c(x) in it, and the end condition is not periodic in the height.

**Edge triangles.** One period of the strip is a chain of 2h cells with links z, 1, z, ..., z. With t a parameter,

    z = c(t^h) / c(t^(h+1)),   the rule's eigenvalue = c(t) / c(t^(h+1)).

For z = 1 this gives t^(2h+1) = 1; for z = 0 the eigenvalues are 0 and 1. So, sketched but exact:

- **cylinder w = 2^a, h >= 3: the period is exactly w, whatever h is**; h = 2: 2^(1 + max(0, a - 3));
- **plane w = 2^a - 1, a >= 2, h >= 3: exactly 2^(a+1)**, so 3 x 3 has period 8; h = 2: 2^(1 + max(0, a - 2));
- **cylinder w = 3 * 2^a, h >= 3: exactly 2^a R(2h + 1)**; plane w = 3 * 2^a - 1 likewise with 2^(a+1) but for
  h even at a = 1, where it is 2 R(2h + 1). The plane 2 x h is a row of 2h cells;
- two rows, any w = 2^a m: the squares of the eigenvalues solve Y^2 + Y + c_a^4 = 0, 2-part 2^(1 + max(0, a - 2));
- any other: 2^a divides the cylinder's period (h >= 3), R(2h + 1) too if 3 | w; no law for the rest.

**Hexagons.** The plane w x h divides the cylinder 2(w + 1) x h (left and right are mirrors). P90(2(h + 1)) divides the
period on cylinders, on Mobius strips and on planes of odd width. For w = 2^a the cylinder's odd part is exactly
R(odd part of h + 1) and its period divides 2^(a-1) P90(2(h + 1)). Two rows: eigenvalues solve X^2 + c_a X + 1 + c_a^2 = 0,
cylinder 2-part 2^a, plane 2^(a+1), w or w + 1 = 2^a m (sketched, exact). Three rows or more: no law.

**Edge+vertex triangles.** As hexagons, but with no embedding of the plane, and no two-row law derived.

## 9. Hyperbolic

**The patch:** no shifts and mostly edge. No law. It depends on w x h alone. One cell dies, two swap (period 2), three: period 1,
transient 1 where corner touching counts (a triangle of cells) and 3 where it does not (a row of three).

**Closed hyperbolic surfaces** (`core/closed_hyperbolic.py`): the shifts do not commute, so there is no list of roots of
unity. But the covers tool needs no commuting. The surface of remainders by 2M covers that by M, and for M even the
covering group is made of motions 1 + M X whose square is 1 + 2 M X + M^2 X^2 = 1: a group of order 2^k in which every
motion undoes itself. Therefore (**proved**, given that the cover is one of the listed surfaces): **both have the
same odd part, and the larger period is the smaller's times a power of 2 that is at most the least one >= k + 1.** For instance
hexagons 32, 128, 1024, 8192, 65536 (at most 4, 4, 8 ... each step, see `closed_hyperbolic_pairs`), squares 40, 1280,
81920, triangles 168, 10752.

## 10. Births

For any graph and any state f, with A symmetric and zero on the diagonal, f . A f = 2 (live joined pairs) = 0 mod 2. So

- **survivors are always even in number, on every surface and lattice** (a live cell with an odd count survives);
- **births = the number of live cells that have an odd number of neighbours, modulo 2.**
  Proof: births = sum of (1 - f)(A f) = 1 . A f + 0 = sum over cells of degree(i) f(i). []

Births are even in every generation of every run exactly when every cell has an even number of neighbours; if one cell's
number is odd, that cell alone makes an odd number of births at once.

| Lattice | Always even | Not |
| --- | --- | --- |
| square | torus, Klein, sphere (6 at the corners), projective, double torus (12) | plane, cylinder, Mobius with h >= 2, hyperbolic patch |
| hexagon | torus, Klein, double torus | plane, cylinder, Mobius with h >= 2, hyperbolic patch |
| triangle, edge | none | all, the torus too: every cell has 3 |
| triangle, edge+vertex | torus, Klein, double torus (18) | sphere and projective plane, plane, cylinder, Mobius with h >= 2, patch |

- Cylinders and Mobius strips one cell high keep it on every lattice (2 or 4 neighbours). So do a few tiny sheets: the plane 1 x 1,
  3 x 2 edge triangles (a ring of six), 3 x 1 edge+vertex triangles, and patches of 1 cell, or 3 cells where corners count.
- Edge triangles on the five closed surfaces: births = live cells mod 2, so **the parity of the population never changes**.
- Edge+vertex triangles on the sphere: births = live cells among the twelve at the four curved corners (9 neighbours each), mod 2; on
  the projective plane the six at its two.
- Closed hyperbolic surfaces: even for squares (12) and hexagons (6), not for triangles (3 or 15).

## 11. What was checked by machine, and what was not

No power of any surface's adjacency matrix was taken except the torus's.

- `check_torus.py`: the period formulas for all four lattices against runs from single cells on 748 tori of up to 330 cells with period
  up to 9000: none wrong. The square's transients exact at all 360; on the others the bound held, with equality at all 192
  hexagon and 109 edge tori and at 72 of 87 edge+vertex ones. Known values at 199, 222 and 398 came out.
- `check_twisted.py`: the skew torus formula against 29 skew tori, none wrong.
- `identities.py`, `identities2.py`: the adjacency identities of sections 5 to 7, the mirror columns, all degrees.
- `check_algebra.py`: the doubling criteria of sections 5 and 6 (1,455 cases) and the Mobius table (8,800 cases) against explicit
  arithmetic in the local algebras derived here. This tests the reading of the algebra, not that the algebra is the surface's.
- `consistent.py`: about 6,000 relations among the predictions themselves.
- `births.py`: the births and survivors statements on one step from 400 random states per pair.

Not checked: any prediction for a period or a transient away from the torus; the eigenvalue formulas of section 8.
