"""The parity rule's period on every surface, from the width and the height alone.

`law(lattice, surface, w, h)` says what is known about w x h cells. LAWS.md gives each law in words
and PROOFS.md the proofs. No surface is built and no rule is run: the numbers come from roots of
unity in a field of characteristic 2. Of these keys, those that apply are there:

    period                the period, exactly
    same_period_as_torus  (W, H): it is the period of the ordinary W x H torus
    one_of                numbers of which the period is one
    multiple_of, divides  a number the period is a multiple of, or divides
    odd_part              the period's largest odd divisor
    transient             the longest wait before the cycle, exactly
    status                proved, sketched, fits the data only, or no law: the standing of `period`.
                          The bounds and the transient beside it are proved whatever it says
    why                   the reason in a few words

The rule counts all of a cell's neighbours, however many it has. Whether LatticeLife can join a size
is not checked. A closed hyperbolic surface is asked for as (number of cells) x 1. Past MOST_BITS
the numbers are not worked out: `same_period_as_torus` is still given where it holds, and the rest
says "no law" with the reason in `why`.

    python examples/surface-parity/laws.py square sphere 12 8
"""

from __future__ import annotations

import json
import sys
from collections import Counter, defaultdict
from functools import cache
from math import gcd, lcm
from pathlib import Path
from typing import NamedTuple

from sympy import ZZ
from sympy.polys.galoistools import gf_irreducible_p

PRIMES = Path(__file__).resolve().parent / "two_power_primes.json"
MOST_BITS = 260  # the largest field used has 2^260 elements; beyond it the numbers are left out
PROVED, SKETCHED, FITS, NONE = "proved", "sketched", "fits the data only", "no law"
VERTEX = "triangle-edge+vertex"


def two(n: int) -> int:
    """The largest power of 2 that divides n."""
    return n & -n


def odd(n: int) -> int:
    return n // two(n)


def power_from(n: int) -> int:
    """The least power of 2 that is at least n."""
    return 1 << max(0, n - 1).bit_length()


# --- a field of characteristic 2 -----------------------------------------------------------------


@cache
def degree(m: int, signs: bool = False) -> int:
    """The least k with 2^k = 1 modulo the odd number m, or (`signs`) with 2^k = 1 or -1. The field
    of 2^k elements holds the m-th roots of unity a, or (`signs`) their cosines a + 1/a."""
    k = 1
    while pow(2, k, m) not in ((1 % m, m - 1) if signs else (1 % m,)):
        k += 1
    return k


class Field:
    """The field of 2^bits elements: whole numbers, bit i standing for x^i."""

    def __init__(self, bits: int):
        if bits > MOST_BITS:
            raise OverflowError("the numbers are too large to work out at this size")
        self.bits = bits
        digits = ([int(bit) for bit in f"1{i:0{bits}b}"] for i in range(1, 2**bits, 2))
        found = next(f for f in digits if gf_irreducible_p(f, 2, ZZ))
        self.modulus = int("".join(map(str, found)), 2)

    def times(self, a: int, b: int) -> int:
        out = 0
        while b:
            if b & 1:
                out ^= a
            a, b = a << 1, b >> 1
            if a >> self.bits:
                a ^= self.modulus
        return out

    def power(self, a: int, n: int) -> int:
        out = 1
        while n:
            if n & 1:
                out = self.times(out, a)
            a, n = self.times(a, a), n >> 1
        return out

    def roots(self, m: int) -> list[int]:
        """1, z, z^2, ..., z^(m - 1) for some z of order m."""
        start, out = 0, []
        while len(out) < m:
            start, out = start + 1, [1]
            z = self.power(start, (2**self.bits - 1) // m)
            while (following := self.times(out[-1], z)) != 1:
                out.append(following)
        return out

    def cosines(self, m: int) -> list[int]:
        """c(a) = a + 1/a for the m-th roots of unity a, one of each pair a, 1/a; c(1) = 0 first."""
        z = self.roots(m)
        return [z[i] ^ z[-i] for i in range(m // 2 + 1)]

    def halve(self, e: int) -> int:
        """A y with y^2 + y = e. There is one when e lies in the field of 2^(bits / 2)."""
        for k in range(self.bits):
            y, total, part, turn = 0, 0, e, 1 << k
            for _ in range(self.bits - 1):
                total, part, turn = total ^ part, self.times(part, part), self.times(turn, turn)
                y ^= self.times(total, turn)
            if self.times(y, y) ^ y == e:
                return y
        raise ArithmeticError("no such y")

    def order(self, values, bits: int) -> int:
        """The least n with v^n = 1 for all `values` but 0. They lie in the field of 2^bits."""
        values = [v for v in set(values) if v > 1]
        n = 2**bits - 1 if values else 1
        for p in {p for d in range(2, bits + 1) if bits % d == 0 for p in _new_primes()[str(d)]}:
            while n % p == 0 and all(self.power(v, n // p) == 1 for v in values):
                n //= p
        return n


field = cache(Field)


@cache
def _new_primes() -> dict[str, list[int]]:
    """For each d the primes of 2^d - 1 that divide no smaller 2^e - 1."""
    return json.loads(PRIMES.read_text())["primes"]


# --- sheets with straight edges or none ----------------------------------------------------------


class Axis(NamedTuple):
    """One direction of a sheet: rule 90 along it has the eigenvalues c(a), a^m = 1, in chains
    `deep` long, but `rim` long at a = 1 (0: that one is missing)."""

    m: int
    deep: int
    rim: int


def ring(n: int) -> Axis:
    return Axis(odd(n), two(n), max(1, two(n) // 2))


def row(n: int) -> Axis:
    """n cells with two open ends: a ring of 2 (n + 1), but for chains one shorter at a = 1."""
    return Axis(odd(n + 1), 2 * two(n + 1), two(n + 1) - 1)


class Place(NamedTuple):
    """A pair of roots of unity (a, b). Near it c(x) = c + u and c(y) = d + v, u and v nilpotent."""

    turn: int  # a is this power of the root of order m
    c: int
    d: int
    value: int  # the rule's eigenvalue; on triangles that of the rule's square
    chain: int  # its longest chain
    across: int  # the least power of u that is 0
    down: int  # the same for v


def _expand(lattice: str, f: Field, c: int, d: int) -> tuple[int, dict[tuple[int, int], int]]:
    """The rule (its square on triangles) at c(x) = c + u, c(y) = d + v: its eigenvalue, and the
    coefficients {(i, j): of u^i v^j}. On hexagons y runs in half cells."""
    cc, cd, dd = f.times(c, c), f.times(c, d), f.times(d, d)
    if lattice == "square":  # c(x) + c(y) + c(x) c(y)
        return c ^ d ^ cd, {(1, 0): 1 ^ d, (0, 1): 1 ^ c, (1, 1): 1}
    if lattice == "hexagon":  # c(y)^2 + c(x) c(y)
        return dd ^ cd, {(0, 2): 1, (0, 1): c, (1, 0): d, (1, 1): 1}
    if lattice == "triangle-edge":  # 1 + c(x)^2 + c(x) c(y)
        return 1 ^ cc ^ cd, {(2, 0): 1, (0, 1): c, (1, 0): d, (1, 1): 1}
    # c(x)^2 + c(y)^2 + c(x)^3 c(y)
    terms = {(2, 0): 1 ^ cd, (0, 2): 1, (0, 1): f.times(cc, c), (1, 0): f.times(cc, d)}
    return cc ^ dd ^ f.times(cc, cd), terms | {(1, 1): cc, (2, 1): c, (3, 0): d, (3, 1): 1}


@cache
def places(lattice: str, x: Axis, y: Axis) -> list[Place]:
    f, out = field(lcm(degree(x.m), degree(y.m))), []
    for i, c in enumerate(f.cosines(x.m)):
        for d in f.cosines(y.m):
            across, down = x.deep if c else x.rim, y.deep if d else y.rim
            if not across or not down:
                continue
            value, terms = _expand(lattice, f, c, d)
            q = 1  # the q-th power of a sum is the sum of the q-th powers
            while any(k and i * q < across and j * q < down for (i, j), k in terms.items()):
                q *= 2
            if lattice == "square" and not value and min(across, down) == 1:
                q = max(across, down)
            out.append(Place(i, c, d, value, q, across, down))
    return out


class Flat(NamedTuple):
    period: int
    wait: int  # the transient; exact on squares only
    crossed: bool  # whether a place with a, b != 1 has eigenvalue 0


@cache
def flat(lattice: str, x: Axis, y: Axis) -> Flat:
    here = places(lattice, x, y)
    live, dead = [p for p in here if p.value], [p for p in here if not p.value]
    f, bits = field(lcm(degree(x.m), degree(y.m))), lcm(degree(x.m, True), degree(y.m, True))
    period = max((p.chain for p in live), default=1) * f.order([p.value for p in live], bits)
    if lattice.startswith("triangle") and live:
        period *= 2  # so far the square's; the rule itself takes up cells to down cells
    return Flat(period, max((p.chain for p in dead), default=0), any(p.c and p.d for p in dead))


def torus(lattice: str, w: int, h: int) -> Flat:
    return flat(lattice, ring(w), ring(2 * h if lattice == "hexagon" else h))


def rule90(axis: Axis) -> int:
    return flat("square", axis, ring(1)).period


def sheared(w: int, h: int) -> int:
    """Edge triangles on the torus rolled up by (w, 0) and (2, 2h), h odd and 4 | w. Its shifts x, y
    are z^(-h i), z^i times two shifts x', y' of order a power of 2, with (y'^h x')^2 = 1."""
    m, size, back = h * odd(w), two(w), pow(h, -1, two(w))
    steps = ((0, 0), (2, 0), (-2, 0), (1, 1), (-1, -1), (1, -1), (-1, 1))
    f = field(degree(m))
    z, values, longest = f.roots(m), [], 1
    for i in range(m // 2 + 1):
        q, sums = 1, {(1, 1): 1}
        while any(k for shift, k in sums.items() if shift != (0, 0)):
            sums = defaultdict(int)
            for x, y in steps:
                sums[q * (x - back * y) % size, q * y % 2] ^= z[i * (y - h * x) % m]
            q *= 2
        if sums[0, 0]:
            values.append(sums[0, 0])
            longest = max(longest, q // 2)
    return 2 * longest * f.order(values, degree(m, True))


# --- the laws -------------------------------------------------------------------------------------


def _say(status: str, why: str, **claims) -> dict:
    """The claims, but for those that are None and for "a multiple of 1"."""
    told = {k: v for k, v in claims.items() if v is not None and (k, v) != ("multiple_of", 1)}
    return told | {"status": status, "why": why}


def _as_torus(lattice: str, w: int, h: int, status: str, why: str, wait=lambda found: None) -> dict:
    """The claims for a sheet with the period of the w x h torus. `wait` makes the transient from
    what is `found` on that torus."""
    out = _say(status, why, same_period_as_torus=(w, h))
    try:
        found = torus(lattice, w, h)
    except OverflowError as large:
        return out | {"why": f"{why}; {large}"}
    return _say(status, why, period=found.period, transient=wait(found)) | out


def _klein(lattice: str, w: int, h: int) -> dict:
    if lattice != "square":
        return _as_torus(lattice, 2 * w, h, PROVED, "that of its double cover")
    a, b = two(w), two(h)

    def wait(found: Flat) -> int:
        if found.crossed:
            return max(2 * a, b)
        return max(1, a // 2) if b == 1 else max(a, b // 2)

    if h == 3:
        return _as_torus(lattice, w, h, PROVED, "three rows leave nothing to double", wait)
    return _as_torus(lattice, 2 * w, h, PROVED, "that of its double cover", wait)


def _open_squares(surface: str, w: int, h: int) -> dict:
    """The plane, the cylinder and the Mobius strip of squares."""
    if surface != "mobius":
        found = flat("square", row(w) if surface == "plane" else ring(w), row(h))
        why = "an open edge is a mirror"
        return _say(PROVED, why, period=found.period, transient=found.wait)
    found, a, b = flat("square", ring(2 * w), row(h)), two(w), two(h + 1)
    if found.crossed:
        wait = 2 * max(a, b)
    elif b <= 2:
        wait = 0 if b == 1 else max(1, a // 2)
    else:
        wait = a - 1 if a == b else a if a > b else b if a >= 4 else b - 1
    half = odd(w) > 1 and (h == 1 or (h == 5 and w % 4 == 0))
    why = f"{'half ' if half else ''}that of its double cover, the cylinder 2w x h"
    return _say(PROVED, why, period=found.period // (1 + half), transient=wait)


def _two_rows(lattice: str, m: int) -> int:
    """The odd part of the period on an open strip two rows high. The eigenvalues e solve
    e^2 + e = c^2 (edge triangles) or e^2 + c e = 1 + c^2 (hexagons), c = c(a), a^m = 1."""
    f, values = field(2 * degree(m)), []
    for c in f.cosines(m)[1:]:
        cc, unit = f.times(c, c), 1
        if lattice == "hexagon":
            cc, unit = f.times(1 ^ cc, f.power(cc, 2**f.bits - 2)), c
        values += [f.times(unit, f.halve(cc)), f.times(unit, f.halve(cc) ^ 1)]
    return f.order(values, 2 * degree(m, True))


def _open_strip(lattice: str, surface: str, w: int, h: int) -> dict:
    """The plane, the cylinder and the Mobius strip of hexagons or triangles."""
    plane, edge = surface == "plane", lattice == "triangle-edge"
    if h == 1 and lattice != VERTEX:
        return _say(PROVED, "one row is rule 90", period=rule90(row(w) if plane else ring(w)))
    if h == 1 and not plane:
        f = field(degree(odd(w)))
        values = [c ^ f.times(c, c) for c in f.cosines(odd(w))]
        period = (two(w) if any(values) else 1) * f.order(values, degree(odd(w), True))
        return _say(PROVED, "a ring whose cells see two on either side", period=period)
    if h == 1 and w <= 2:
        return _say(PROVED, "one or two cells", period=w, transient=2 - w)
    if w == 1 and plane and not edge:
        return _say(PROVED, "one column is rule 90", period=rule90(row(h)))

    m, deep, rim = row(w) if plane else ring(2 * w if surface == "mobius" else w)
    if lattice == "hexagon" and h == 2:
        return _say(PROVED, "two rows: a quadratic", period=deep * _two_rows(lattice, m))
    column = rule90(row(h)) if w % 2 or not plane else 1
    if edge:
        # The longest chain at a = 1, where the strip has the eigenvalues 0 and 1 only.
        still = 2 * power_from(-(-rim // 4) if h == 2 else rim) if rim else 1
        if m == 1:
            return _say(PROVED, "a power of 2, whatever the height", period=still)
        if h == 2:
            longest = max(still, 2 * power_from(-(-deep // 4)))
            return _say(PROVED, "two rows: a quadratic", period=longest * _two_rows(lattice, m))
        if m == 3:
            period = max(still, deep if h % 2 else 2) * rule90(ring(2 * h + 1))
            return _say(PROVED, "rule 90 on zigzags of 2h cells", period=period)
        column = lcm(still, rule90(row(2 * h)) if m % 3 == 0 else 1)
    why = "an open edge that is no mirror; the bounds are proved"
    if plane and lattice == VERTEX:
        return _say(NONE, why, multiple_of=column)
    if m == 1:
        whole, top = rule90(row(h)), deep if lattice == "hexagon" else deep // 2
        bounds = {"multiple_of": column, "divides": deep // 2 * whole, "odd_part": odd(whole)}
        if (plane and h % 2) or (surface == "mobius" and h == 2):
            return _say(NONE, why, **bounds)
        why = "a column's rule 90, and a power of 2 from the width"
        return _say(FITS, why, period=lcm(top, whole) if whole > 1 else 1, **bounds)
    top = lcm(*(2 ** (degree(m, True) * j) - 1 for j in range(1, h + 1)))
    return _say(NONE, why, multiple_of=column, divides=power_from(h * deep) * top)


def _twins(here: list[Place]):
    """The pairs of places that share an eigenvalue other than 0."""
    groups = defaultdict(list)
    for p in here:
        groups[p.value].append(p)
    groups.pop(0, None)
    return ((p, q) for group in groups.values() for i, p in enumerate(group) for q in group[:i])


def _corners(sphere: bool, wide: int, h: int) -> int:
    """Squares: twice what the curved corners multiply the period of the torus wide x 2h by."""
    a, b, m, n = two(wide), two(2 * h), odd(wide), odd(h)
    if m == n == 1:
        return 2
    if m == 1 or n == 1:
        a, b, n = (a, b, n) if m == 1 else (b, a, m)  # the two directions play the same part
        if n == 3:
            return 4 if a >= (max(8, 2 * b) if sphere else 4 * b) else 2
        return 4 if a >= 2 * b and b >= 4 else 2

    def meet(p: Place, q: Place) -> bool:
        c_moves, d_moves, c_live, d_live = p.c != q.c, p.d != q.d, p.c and q.c, p.d and q.d
        if a > b:
            return d_moves and (sphere or b > 2 or d_live)
        if a < b:
            return c_moves and (sphere or a > 2 or c_live)
        if sphere:
            return a > 2 or (d_moves and c_live) or (c_moves and d_live)
        return p.c ^ p.d != q.c ^ q.d and (a > 2 or (c_live and d_live))

    if any(meet(p, q) for p, q in _twins(places("square", ring(wide), ring(2 * h)))):
        return 4
    halved = (h == 3 and a >= 8 and m % 3) or (wide == 6 and b >= 8 and n % 3)
    return 1 if halved and not sphere else 2


def _pillow(lattice: str, surface: str, w: int, h: int) -> dict:
    """The sphere and the projective plane."""
    sphere, powers, cover = surface == "sphere", odd(w) == odd(h) == 1, "that of the torus over it"
    wide = w if sphere else 2 * w
    if lattice == "hexagon":
        raise ValueError("hexagons have no corner to fold a sphere or a projective plane about")
    if lattice == "triangle-edge":
        if sphere and h % 2:
            return _say(PROVED, "a torus rolled up by (w, 0) and (2, 2h)", period=sheared(w, h))
        if not sphere and (w, h) in ((2, 2), (6, 2)):
            return _say(PROVED, "half the torus 2w x 2h, here only", period=2)
        return _as_torus(lattice, wide, 2 * h, PROVED, cover)
    if lattice == "square" and powers:
        dead = _as_torus(lattice, wide, 2 * h, PROVED, "it dies, as the torus over it does")
        return dead | ({"transient": max(w // 2, h)} if sphere and min(w, 2 * h) == 4 else {})
    if lattice == VERTEX and h % 2:
        return _say(NONE, "the folds at the top and the bottom are not in line: no mirror")
    period = torus(lattice, wide, 2 * h).period
    if lattice == "square":
        times = _corners(sphere, wide, h)
        out = _as_torus(lattice, wide, 2 * h, PROVED, cover)
        if times != 2:
            why = f"{'half' if times == 1 else 'twice'} {cover}"
            out = _say(PROVED, why, period=period * times // 2)
        return out | {"one_of": [period * k // 2 for k in ((2, 4) if sphere else (1, 2, 4))]}
    period = lcm(period, rule90(row(h)))
    if powers:
        return _say(PROVED, "the torus dies; a mirror column runs rule 90", period=period)
    choice = [period * k // 2 for k in ((2, 4, 8) if sphere else (1, 2, 4, 8))]
    if odd(w) == 1:
        why = "the torus over it and a mirror column together"
        return _say(FITS, why, period=period, odd_part=odd(period), one_of=choice)
    return _say(NONE, "the power of 2 is not known", odd_part=odd(period), one_of=choice)


def door(s: int) -> int:
    """The width of LatticeLife's door between two tori, the first s wide (squares)."""
    return max(s // 3, min(4, s // 2))


def _doubled(lattice: str, s: int, h: int) -> tuple[int | None, str, str]:
    """The double torus's period over that of one half, the s x h torus: (factor, status, why)."""
    a, m, b, n, square = two(s), odd(s), two(h), odd(h), lattice == "square"
    cover = "its rule is a double cover of the half's"
    if n == 1 and (lattice == "hexagon" or (m == 1 and lattice != "triangle-edge")):
        return 1, PROVED, "it dies, as each half does"
    if lattice == "hexagon":
        return (1 if m == n == 3 and a > 2 * b else 2), PROVED, cover
    if lattice == "triangle-edge":
        return (1 if m == 3 and n == 1 and a != 2 * b else 2), PROVED, cover
    if square and h == 3:
        factor = 4 if m == 1 or a == 1 else 2 if m % 3 == 0 or a == 2 else 1
        return factor, PROVED, "three rows: chains of 1 become 4 long"
    if square and h == 4 and a > 1:
        return None, NONE, "2 or 4 times the half's; the door's width decides"
    if s == 8 and (not square or (b == 2 and h > 6)):
        return 2, FITS, "the door is half as wide as each half"

    here = [p for p in places(lattice, ring(s), ring(h)) if p.value]
    longest, often = max(p.chain for p in here), Counter(p.value for p in here)
    # A place with the longest chains and two nilpotent directions?
    crossing = any(
        p.across >= (4 if p.c == 1 or not square else 2) and b >= (2 if p.d else 4)
        for p in here
        if p.chain == longest
    )
    # Or one that shares its eigenvalue? With h odd the door does not touch the places b = 1; with s
    # odd, places alike in c(a) count as one, and places with a^door = 1 do not count together.
    shared = [
        (p, q)
        for p, q in _twins([p for p in here if p.d or b > 1])
        if max(p.chain, q.chain) == longest and not (a == 1 and p.c == q.c)
    ]
    meeting = any(
        not (a == 1 and p.turn * door(s) % m == q.turn * door(s) % m == 0)
        and not (square and a == 2 and p.value == 1 and h % 6)
        for p, q in shared
    )
    if not crossing and not meeting:
        proved = square and not shared and 1 in (a, b)
        return 2, PROVED if proved else FITS, "no place with the longest chains meets another"
    why = "a place with the longest chains has two directions, or meets another"
    if square and n % 3 == 0 and b == longest and m % 3:
        return 4, PROVED, why
    alone = any(often[p.value] == 1 < p.value and p.d and gcd(p.turn, m) == 1 for p in here)
    sketched = (n == 1 and m > 3 and b >= 4 * a > 4) or (
        min(a, b) > 1 and min(m, n) > 3 and (m % 3 or n % 3) and alone
    )
    return 4, SKETCHED if square and sketched else FITS, why


def _double_torus(lattice: str, w: int, h: int) -> dict:
    s = w // 2 if lattice == "square" else w // 4 * 2
    if 2 * s != w:
        why = "nothing swaps halves of two widths; the bound is proved"
        if lattice == "triangle-edge":
            return _say(NONE, why, multiple_of=2)
        rings = [2 * h if lattice == VERTEX or (lattice == "square" and door(s) % 2) else h]
        rings += [s, w - s] if lattice == "square" and h % 2 else []
        return _say(NONE, why, multiple_of=lcm(*(rule90(ring(k)) for k in rings)))
    half, (factor, status, why) = torus(lattice, s, h).period, _doubled(lattice, s, h)
    if status in (PROVED, SKETCHED):
        return _say(status, why, period=factor * half)
    choice = [half * k for k in ((2, 4) if lattice == "square" else (1, 2, 4))]
    period = factor and factor * half
    return _say(status, why, period=period, odd_part=odd(half), one_of=choice)


def _law(lattice: str, surface: str, w: int, h: int) -> dict:
    if surface == "torus":
        why = "roots of unity give every eigenvalue"
        return _as_torus(
            lattice, w, h, PROVED, why, lambda found: found.wait if lattice == "square" else None
        )
    if surface in ("plane", "cylinder", "mobius"):
        if lattice == "square":
            return _open_squares(surface, w, h)
        return _open_strip(lattice, surface, w, h)
    if surface == "klein":
        return _klein(lattice, w, h)
    if surface in ("sphere", "projective"):
        return _pillow(lattice, surface, w, h)
    if surface == "double-torus":
        return _double_torus(lattice, w, h)
    if surface == "hyperbolic" and w * h <= 3:
        wait = 2 - w * h if w * h < 3 else 1 if lattice in ("square", VERTEX) else 3
        return _say(PROVED, "one, two or three cells", period=1 + (w * h == 2), transient=wait)
    if surface in ("hyperbolic", "closed-hyperbolic"):
        return _say(NONE, "no shifts, or shifts that do not commute")
    raise ValueError(f"unknown surface {surface!r}")


def law(lattice: str, surface: str, w: int, h: int) -> dict:
    """What is known about the parity rule on w x h cells of `lattice` joined into `surface`."""
    if lattice not in ("square", "hexagon", "triangle-edge", VERTEX):
        raise ValueError(f"unknown lattice {lattice!r}")
    try:
        return _law(lattice, surface, w, h)
    except OverflowError as large:
        return _say(NONE, str(large))


if __name__ == "__main__":
    print(law(sys.argv[1], sys.argv[2], int(sys.argv[3]), int(sys.argv[4])))
