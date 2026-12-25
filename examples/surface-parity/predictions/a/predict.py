"""Predictions for the parity rule on every surface, made on paper before anything was measured.

`predict(lattice, surface, w, h)` says what the derivations in notes.md give for a sheet of w x h
cells. Nothing here builds a surface or runs a rule. The numbers come from eigenvalues of the torus
and of a row of cells, written with roots of unity in a field of characteristic 2.

What the keys mean ("the period" is the longest any starting state has, which is the period of the
rule as a linear map; "the transient" the longest wait before the cycle):

    period                      the period, outright
    same_period_as_torus        (W, H): equal to the period of the ordinary W x H torus
    divides_period_of_torus     (W, H)
    multiple_of_period_of_torus (W, H)
    multiple_of, divides        whole numbers the period is a multiple of, or divides
    period_one_of               a list; the period is one of these numbers
    guess_period                a guess, not claimed by any proof
    same_or_half_of             (surface, W, H): the period is that surface's, or half of it
    transient, transient_at_most, transient_at_least
    none                        why no simple law is expected
    impossible                  the lattice cannot make the surface
    needs_full_parity           True where some cells have more neighbours than the usual rule
                                string can name; the claim is about the true parity rule, odd
                                counts all the way up (12 on squares, 18 on edge+vertex triangles)
    status                      proved, proof-sketch, conjecture, no-law-expected or
                                surface-impossible: the standing of the main claim
    confidence                  how likely the whole entry is to survive a correct measurement
    why                         which section of notes.md

Only the standard library is used. Large sizes can need factors of 2^s - 1 that are out of reach;
then `divides` is given in place of `period`, with the bound itself as `guess_period`.
"""

from __future__ import annotations

import math
import random
from dataclasses import dataclass
from functools import cache

LATTICES = ("square", "hexagon", "triangle-edge", "triangle-edge+vertex")

# --- whole numbers ------------------------------------------------------------------------------


def two_part(n: int) -> int:
    return n & -n


def odd_part(n: int) -> int:
    return n // two_part(n)


def next_power_of_two(n: int) -> int:
    return 1 << max(0, n - 1).bit_length()


def order_of_two(m: int) -> int:
    """The least j >= 1 with 2^j = 1 modulo the odd number m."""
    j, power = 1, 2 % m
    while power != 1 % m:
        j, power = j + 1, power * 2 % m
    return j


def suborder(m: int) -> int:
    """The least j >= 1 with 2^j = +1 or -1 modulo the odd number m."""
    j, power = 1, 2 % m
    while power not in (1 % m, (m - 1) % m):
        j, power = j + 1, power * 2 % m
    return j


def _is_prime(n: int) -> bool:
    if n < 2:
        return False
    small = (2, 3, 5, 7, 11, 13, 17, 19, 23, 29, 31, 37)
    for p in small:
        if n % p == 0:
            return n == p
    d, s = n - 1, 0
    while d % 2 == 0:
        d, s = d // 2, s + 1
    for a in small:
        x = pow(a, d, n)
        if x in (1, n - 1):
            continue
        for _ in range(s - 1):
            x = x * x % n
            if x == n - 1:
                break
        else:
            return False
    return True


def _split(n: int, effort: int) -> int | None:
    """A proper factor of the composite n by Pollard's rho, or None when it takes too long."""
    rng = random.Random(n)
    for _ in range(4):
        y, c = rng.randrange(1, n), rng.randrange(1, n)
        x, g, r, q, done = y, 1, 1, 1, 0
        while g == 1 and done < effort:
            x = y
            for _ in range(r):
                y = (y * y + c) % n
            k = 0
            while k < r and g == 1:
                start = y
                for _ in range(min(128, r - k)):
                    y = (y * y + c) % n
                    q = q * abs(x - y) % n
                g = math.gcd(q, n)
                k += 128
            r, done = 2 * r, done + r
        if g == n:
            g = 1
            while g == 1:
                start = (start * start + c) % n
                g = math.gcd(abs(x - start), n)
        if 1 < g < n:
            return g
    return None


@cache
def factors_of_mersenne(s: int, effort: int = 200_000) -> tuple[frozenset[int], bool]:
    """The primes of 2^s - 1 that were found, and whether that is all of them."""
    todo, primes, complete = [2**s - 1], set(), True
    for d in range(1, s):  # 2^d - 1 divides it for every d that divides s: split along those
        if s % d == 0:
            todo = [
                piece for n in todo for piece in (math.gcd(n, 2**d - 1), n // math.gcd(n, 2**d - 1))
            ]
    while todo:
        n = todo.pop()
        for p in range(3, 2000, 2):
            while n % p == 0:
                primes.add(p)
                n //= p
        if n == 1:
            continue
        if _is_prime(n):
            primes.add(n)
            continue
        found = _split(n, effort)
        if found is None:
            complete = False
        else:
            todo += [found, n // found]
    return frozenset(primes), complete


# --- a field of characteristic 2 ----------------------------------------------------------------


def _times(a: int, b: int) -> int:
    product = 0
    while b:
        low = b & -b
        product ^= a * low
        b ^= low
    return product


def _remainder(a: int, f: int) -> int:
    n = f.bit_length()
    while a.bit_length() >= n:
        a ^= f << (a.bit_length() - n)
    return a


def _polynomial_gcd(a: int, b: int) -> int:
    while b:
        a, b = b, _remainder(a, b)
    return a


def _irreducible(degree: int) -> int:
    """The first irreducible polynomial of the degree, over the field of two elements."""
    if degree == 1:
        return 0b11
    primes = [p for p in range(2, degree + 1) if degree % p == 0 and _is_prime(p)]
    for low in range(1, 1 << min(degree, 24), 2):
        f = (1 << degree) | low
        powers, x = {0: 2}, 2
        for j in range(1, degree + 1):
            x = _remainder(_times(x, x), f)
            powers[j] = x
        if x != _remainder(2, f):
            continue
        if all(_polynomial_gcd(f, powers[degree // p] ^ 2) == 1 for p in primes):
            return f
    raise ArithmeticError(f"no irreducible polynomial of degree {degree} found")


class Field:
    """The field of 2^degree elements, each a whole number whose bits are its coefficients."""

    def __init__(self, degree: int) -> None:
        self.degree, self.modulus = degree, _irreducible(degree)

    def mul(self, a: int, b: int) -> int:
        return _remainder(_times(a, b), self.modulus)

    def power(self, a: int, n: int) -> int:
        result = 1
        while n:
            if n & 1:
                result = self.mul(result, a)
            a, n = self.mul(a, a), n >> 1
        return result

    def roots(self, m: int) -> list[int]:
        """z^0, z^1, ..., z^(m - 1) for a z of order exactly m (m odd, dividing 2^degree - 1)."""
        if m == 1:
            return [1]
        rng = random.Random(m)
        primes = [p for p in range(3, m + 1, 2) if m % p == 0 and _is_prime(p)]
        while True:
            z = self.power(rng.randrange(1, 1 << self.degree), (2**self.degree - 1) // m)
            if z and all(self.power(z, m // p) != 1 for p in primes):
                break
        out = [1]
        for _ in range(m - 1):
            out.append(self.mul(out[-1], z))
        return out


@cache
def field(degree: int) -> Field:
    return Field(degree)


@cache
def cosines(m: int, degree: int) -> tuple[int, ...]:
    """c(a) = a + 1/a for the m-th roots of unity a other than 1, one of each pair a, 1/a. They are
    all different and none is 0."""
    z = field(degree).roots(m)
    return tuple(z[i] ^ z[m - i] for i in range(1, (m + 1) // 2))


# --- periods from eigenvalues -------------------------------------------------------------------


@dataclass(frozen=True)
class Period:
    """`two` times the odd part. The odd part divides `odd`, and is `odd` when `exact`. `dies` says
    that every state dies out, which has period 1 but is not the only way to have it."""

    two: int
    odd: int
    exact: bool = True
    dies: bool = False

    @property
    def value(self) -> int:
        return self.two * self.odd

    def times(self, k: int) -> Period:
        return Period(self.two * k, self.odd, self.exact)

    def halved(self) -> Period:
        return Period(self.two // 2, self.odd, self.exact)


def _group_order(values: set[int], degree: int, s: int) -> tuple[int, bool]:
    """The order of the group the non-zero `values`, all in the field of 2^s elements, generate."""
    values = {v for v in values if v not in (0, 1)}
    if not values:
        return 1, True
    f, order = field(degree), 2**s - 1
    primes, complete = factors_of_mersenne(s)
    for p in sorted(primes):
        while order % p == 0 and all(f.power(v, order // p) == 1 for v in values):
            order //= p
    return order, complete


@dataclass(frozen=True)
class Axis:
    """One direction of a square lattice's sheet: the rule 90 of a row of cells, x -> sum of the two
    beside it, as its eigenvalues. They are 0, `zero` deep (0 when it is not one), and c(a) for the
    roots of unity a of odd order m, each `other` deep (notes.md, section 2)."""

    m: int
    zero: int
    other: int


def ring(n: int) -> Axis:
    """n cells in a circle."""
    return Axis(odd_part(n), max(1, two_part(n) // 2), two_part(n))


def row(n: int) -> Axis:
    """n cells in a line with two ends. It is a ring of 2 (n + 1) but for the depth at 0."""
    b = two_part(n + 1)
    return Axis(odd_part(n + 1), b - 1, 2 * b)


def _degree(*orders: int) -> tuple[int, int]:
    """(degree of a field with the roots, degree of one with their c's)."""
    return (
        math.lcm(*(order_of_two(m) for m in orders)),
        math.lcm(*(suborder(m) for m in orders)),
    )


@cache
def square_product(across: Axis, down: Axis) -> Period:
    """The period of 1 + T = (1 + X)(1 + Y), X and Y the two directions' rule 90."""
    degree, s = _degree(across.m, down.m)
    f, values, two = field(degree), set(), 1
    xs = [(0, across.zero)] * (across.zero > 0)
    xs += [(c, across.other) for c in cosines(across.m, degree)]
    ys = [(0, down.zero)] * (down.zero > 0) + [(d, down.other) for d in cosines(down.m, degree)]
    for c, i in xs:
        for d, j in ys:
            value = f.mul(c ^ 1, d ^ 1) ^ 1
            if value == 0:
                continue
            values.add(value)
            if c == 1 and d == 1:
                depth = min(i, j)
            else:
                depth = i if c == 1 else j if d == 1 else max(i, j)
            two = max(two, next_power_of_two(depth))
    odd, exact = _group_order(values, degree, s)
    return Period(two, odd, exact, dies=not values)


def _sum_depth(i: int, j: int) -> int:
    """The least t with (u + v)^t = 0 when u^i = v^j = 0 and nothing else, in characteristic 2."""
    if min(i, j) == 0:
        return 0
    t = max(i, j)
    # C(t, k) is odd exactly when k's bits are among t's.
    while any(t & k == k for k in range(max(0, t - j + 1), min(i, t + 1))):
        t += 1
    return t


@cache
def _dead_pair(m: int, k: int) -> bool:
    """Whether the square rule has eigenvalue 0 at two roots of unity, both other than 1, of orders
    dividing m and k: whether (1 + c(a)) (1 + c(b)) = 1."""
    if min(m, k) == 1:
        return False
    degree, _ = _degree(m, k)
    f, ds = field(degree), {d ^ 1 for d in cosines(k, degree)}
    return any(c != 1 and f.power(c ^ 1, 2**degree - 2) in ds for c in cosines(m, degree))


def square_transient(across: Axis, down: Axis) -> int:
    depth = _sum_depth(across.zero, down.zero)
    if _dead_pair(across.m, down.m):
        depth = max(depth, _sum_depth(across.other, down.other))
    return depth


# The rules as sums of steps (x, y): the hexagon's own rule with y in half heights of a cell, and
# the squares of the two triangle rules, which keep the up and the down cells apart.
_HEXAGON = ((0, 2), (0, -2), (1, 1), (-1, -1), (1, -1), (-1, 1))
_EDGE = ((0, 0), (2, 0), (-2, 0), (1, 1), (-1, -1), (1, -1), (-1, 1))
_VERTEX = ((2, 0), (-2, 0), (0, 2), (0, -2)) + tuple(
    (x, y) for x in (-3, -1, 1, 3) for y in (-1, 1)
)


@cache
def steps_period(steps: tuple[tuple[int, int], ...], w: int, h: int, shear: int = 0) -> Period:
    """The period of a sum of steps on the torus where (w, 0) and (shear, h) are no step at all.
    `shear` is 0, or 2 with w a multiple of 4 and h twice an odd number (the sphere of triangles
    with an odd number of rows).

    At a pair of roots of unity (a, b) the rule is its value there plus something that dies when
    squared often enough. Its q-th power, q a power of 2, is the sum of the steps times q, so it is
    a plain number there as soon as the coefficients of all the steps that q has not brought to
    nothing add up to 0."""
    a2 = two_part(w)
    if shear:
        half = h // 2
        order = half * odd_part(w)
        degree = order_of_two(order) if order > 1 else 1
        s = suborder(order) if order > 1 else 1
        f = field(degree)
        z = f.roots(order)
        # b any root of the order, a = b^-half; locally y = x^-k t with t^2 = 1, k half = 1 mod a2
        pairs = [(-half * i % order, i) for i in range((order + 2) // 2)]
        k = pow(half, -1, a2)

        def value(pair, step):
            return z[(pair[0] * step[0] + pair[1] * step[1]) % order]

        def place(step, q):
            return (q * (step[0] - k * step[1]) % a2, q * step[1] % 2)

        depth = a2
    else:
        m, n, b2 = odd_part(w), odd_part(h), two_part(h)
        degree, s = _degree(m, n)
        f = field(degree)
        za, zb = f.roots(m), f.roots(n)
        pairs = [(i, j) for i in range((m + 1) // 2) for j in range((n + 1) // 2)]

        def value(pair, step):
            return f.mul(za[pair[0] * step[0] % m], zb[pair[1] * step[1] % n])

        def place(step, q):
            return (q * step[0] % a2, q * step[1] % b2)

        depth = max(a2, b2)
    values, two = set(), 1
    for pair in pairs:
        coefficients = [value(pair, step) for step in steps]
        total = 0
        for c in coefficients:
            total ^= c
        if total == 0:
            continue
        values.add(total)
        q = 1
        while q < depth:
            sums: dict[tuple[int, int], int] = {}
            for c, step in zip(coefficients, steps, strict=True):
                at = place(step, q)
                sums[at] = sums.get(at, 0) ^ c
            if not any(c for at, c in sums.items() if at != (0, 0)):
                break
            q *= 2
        two = max(two, q)
    if not values:
        return Period(1, 1, dies=True)
    odd, exact = _group_order(values, degree, s)
    return Period(two, odd, exact)


def torus_period(lattice: str, w: int, h: int, shear: int = 0) -> Period:
    """The period on the w x h torus (`shear`: see `steps_period`; triangles only)."""
    if lattice == "square":
        return square_product(ring(w), ring(h))
    if lattice == "hexagon":
        return steps_period(_HEXAGON, w, 2 * h)
    if lattice == "triangle-edge":
        # The square of the rule. The rule itself always takes twice as long: an odd number of
        # steps leaves nothing on the kind of cell it started from.
        return steps_period(_EDGE, w, h, shear).times(2)
    # Here too, unless all dies: where the square is a plain number the rule itself is not one,
    # for it still sends something from up cells to down cells (section 1).
    square = steps_period(_VERTEX, w, h, shear)
    return square if square.dies else square.times(2)


def torus_transient_bound(lattice: str, w: int, h: int) -> int:
    """At least the transient on the w x h torus; exact on squares."""
    if lattice == "square":
        return square_transient(ring(w), ring(h))
    if lattice == "hexagon":
        return max(two_part(w), 2 * two_part(h))
    return 2 * max(two_part(w), two_part(h))


def row_period(n: int) -> Period:
    """Rule 90 on n cells in a line, both ends open."""
    return square_product(row(n), ring(1))


def ring_period(n: int) -> Period:
    """Rule 90 on n cells in a circle."""
    return square_product(ring(n), ring(1))


# --- the square sphere and projective plane: does the period double? ------------------------------


def _same_value_pairs(m: int, k: int):
    """All pairs of different eigenvalue places ((c, d), (c', d')) of the square torus with odd
    parts m and k where the rule has the same eigenvalue, not 0."""
    degree, _ = _degree(m, k)
    f = field(degree)
    places: dict[int, list[tuple[int, int]]] = {}
    for c in (0, *cosines(m, degree)):
        for d in (0, *cosines(k, degree)):
            value = f.mul(c ^ 1, d ^ 1) ^ 1
            if value:
                places.setdefault(value, []).append((c, d))
    for group in places.values():
        for i, one in enumerate(group):
            for other in group[:i]:
                yield f, one, other


@cache
def square_sphere_doubles(w: int, h: int) -> bool:
    """Whether the w x h sphere of squares has twice the period of the w x 2h torus rather than
    the same (notes.md, section 6)."""
    a, b, m, k = two_part(w), two_part(2 * h), odd_part(w), odd_part(h)
    if m == k == 1:
        return False
    if m == 1:
        return a >= 2 * b and (a >= 8 if k == 3 else b >= 4)
    if k == 1:
        return b >= 2 * a and (b >= 8 if m == 3 else a >= 4)
    for _, (c, d), (c2, d2) in _same_value_pairs(m, k):
        if a > b:
            good = d != d2
        elif a < b:
            good = c != c2
        elif a >= 4:
            good = True
        else:
            good = (d != d2 and c and c2) or (c != c2 and d and d2)
        if good:
            return True
    return False


@cache
def square_projective_factor(w: int, h: int) -> int:
    """Twice the ratio of the w x h projective plane's period to the 2w x 2h torus's, squares: 1,
    2 or 4 (notes.md, section 7)."""
    a, b, m, k = two_part(2 * w), two_part(2 * h), odd_part(w), odd_part(h)
    if m == k == 1:
        return 2
    if m == 1 or k == 1:
        if k == 1:  # the two directions play the same part
            a, b, m, k = b, a, k, m
        if k == 3:
            return 4 if a >= 4 * b else 2
        return 4 if a >= 2 * b and b >= 4 else 2
    for f, (c, d), (c2, d2) in _same_value_pairs(m, k):
        if a > b:
            good = d != d2 and (b >= 4 or (d and d2))
        elif a < b:
            good = c != c2 and (a >= 4 or (c and c2))
        else:
            good = f.mul(c, d) != f.mul(c2, d2) and (a >= 4 or (c and d and c2 and d2))
        if good:
            return 4
    if h == 3 and a >= 8 and m % 3:
        return 1
    if w == 3 and b >= 8 and k % 3:
        return 1
    return 2


# --- the answers ----------------------------------------------------------------------------------


def _state(out: dict, p: Period, key: str = "period") -> dict:
    """Puts a period into the answer: outright, or as a bound where 2^s - 1 was not factored."""
    if p.exact:
        out[key] = p.value
    else:
        out["divides"] = p.value
        out["guess_period"] = p.value
    return out


def _least(p: Period) -> int:
    """A number the period is certainly a multiple of."""
    return p.value if p.exact else p.two


def _claim(status: str, confidence: float, why: str, **rest) -> dict:
    return {"status": status, "confidence": confidence, "why": why, **rest}


def _mobius_transient(w: int, h: int) -> int:
    """Section 5."""
    a, b = two_part(w), two_part(h + 1)
    if _dead_pair(odd_part(w), odd_part(h + 1)):
        return 2 * max(a, b)
    if b == 1:
        return 0
    if b == 2:
        return max(1, a // 2)
    if a == b:
        return a - 1
    if a > b:
        return a
    return b if a >= 4 else b - 1


def _klein_transient(w: int, h: int) -> int:
    """Section 4."""
    a, b = two_part(w), two_part(h)
    if _dead_pair(odd_part(w), odd_part(h)):
        return max(2 * a, b)
    return max(1, a // 2) if b == 1 else max(a, b // 2)


def _square(surface: str, w: int, h: int) -> dict:
    if surface == "plane":
        out = _claim("proved", 0.97, "2", transient=square_transient(row(w), row(h)))
        out["divides_period_of_torus"] = (2 * (w + 1), 2 * (h + 1))
        return _state(out, square_product(row(w), row(h)))
    if surface == "cylinder":
        p = square_product(ring(w), row(h))
        out = _claim("proved", 0.97, "2", transient=square_transient(ring(w), row(h)))
        if h % 2 and not (h == 1 and w % 2 and w > 3):
            out["same_period_as_torus"] = (w, 2 * (h + 1))
        else:
            out["divides_period_of_torus"] = (w, 2 * (h + 1))
        return _state(out, p)
    if surface == "mobius":
        p = square_product(ring(2 * w), row(h))
        if odd_part(w) > 1 and (h == 1 or (h == 5 and w % 4 == 0)):
            p = p.halved()
        out = _claim("proved", 0.93, "5", transient=_mobius_transient(w, h))
        out["divides_period_of_torus"] = (2 * w, 2 * (h + 1))
        return _state(out, p)
    if surface == "klein":
        same = (w, 3) if h == 3 else (2 * w, h)
        out = _claim("proved", 0.96, "4", transient=_klein_transient(w, h))
        out["same_period_as_torus"] = same
        return _state(out, torus_period("square", *same))
    if surface == "sphere":
        cover = torus_period("square", w, 2 * h)
        doubles = square_sphere_doubles(w, h)
        t = torus_transient_bound("square", w, 2 * h)
        out = _claim("proof-sketch", 0.88, "6", multiple_of_period_of_torus=(w, 2 * h))
        if cover.exact and not cover.dies:
            out["period_one_of"] = [cover.value, 2 * cover.value]  # this much is proved
        out |= {"transient_at_least": t, "transient_at_most": 2 * t}
        if odd_part(w) == odd_part(h) == 1:
            # section 6, last paragraph
            if min(two_part(w), two_part(2 * h)) == 4:
                out["transient"] = out["transient_at_most"] = t
            else:
                out["transient_at_least"] = t + 1
        if not doubles:
            out["same_period_as_torus"] = (w, 2 * h)
        return _state(out, cover.times(2) if doubles else cover)
    if surface == "projective":
        cover = torus_period("square", 2 * w, 2 * h)
        factor = square_projective_factor(w, h)
        t = torus_transient_bound("square", 2 * w, 2 * h)
        out = _claim("proof-sketch", 0.8, "7")
        out |= {"transient_at_least": (t + 1) // 2, "transient_at_most": 2 * t}
        if cover.exact and not cover.dies:
            out["period_one_of"] = [cover.value * k // 2 for k in (1, 2, 4)]  # this much is proved
        if factor == 2:
            out["same_period_as_torus"] = (2 * w, 2 * h)
        elif factor == 1:
            out["divides_period_of_torus"] = (2 * w, 2 * h)
        else:
            out["multiple_of_period_of_torus"] = (2 * w, 2 * h)
        p = cover.halved() if factor == 1 else cover.times(factor // 2)
        return _state(out, p)
    raise ValueError(surface)


def _hexagon(surface: str, w: int, h: int) -> dict:
    if surface == "klein":
        p = torus_period("hexagon", 2 * w, h)
        out = _claim("proved", 0.97, "4", same_period_as_torus=(2 * w, h))
        out["transient_at_most"] = torus_transient_bound("hexagon", 2 * w, h)
        return _state(out, p)
    return _open_strip("hexagon", surface, w, h)


def _triangle(lattice: str, surface: str, w: int, h: int) -> dict:
    edge = lattice == "triangle-edge"
    if surface == "klein":
        out = _claim("proved", 0.96, "4", same_period_as_torus=(2 * w, h))
        out["transient_at_most"] = torus_transient_bound(lattice, 2 * w, h)
        return _state(out, torus_period(lattice, 2 * w, h))
    if surface == "sphere" and edge:
        p = torus_period(lattice, w, 2 * h, shear=0 if h % 2 == 0 else 2)
        out = _claim("proved", 0.94, "8", transient_at_most=2 * max(two_part(w), two_part(2 * h)))
        if h % 2 == 0:
            out["same_period_as_torus"] = (w, 2 * h)
        else:
            out["divides_period_of_torus"] = (w, w * h)
        return _state(out, p)
    if surface == "projective" and edge:
        p = torus_period(lattice, 2 * w, 2 * h)
        out = _claim("proved", 0.93, "8")
        out["transient_at_most"] = torus_transient_bound(lattice, 2 * w, 2 * h)
        if (w, h) in ((2, 2), (6, 2)):
            p = p.halved()
            out["divides_period_of_torus"] = (2 * w, 2 * h)
        else:
            out["same_period_as_torus"] = (2 * w, 2 * h)
        return _state(out, p)
    if surface in ("sphere", "projective"):
        if h % 2:
            return _claim(
                "no-law-expected",
                0.8,
                "9",
                none="with an odd number of rows the folds at the top and the bottom are not in "
                "line, so no mirror image is left to undo what the curved corners change",
            )
        cover = (w, 2 * h) if surface == "sphere" else (2 * w, 2 * h)
        torus, column = torus_period(lattice, *cover), row_period(h)
        if odd_part(w) == odd_part(h) == 1:
            out = _claim("proved", 0.93, "9")
            out["note"] = "the torus dies at this size; this is rule 90 on a column of h cells"
            return _state(out, column)
        both = Period(
            max(torus.two, column.two),
            math.lcm(torus.odd, column.odd),
            torus.exact and column.exact,
        )
        scale = (1, 2, 4) if surface == "sphere" else (0.5, 1, 2, 4)
        out = _claim("proved", 0.9, "9")
        out["transient_at_most"] = 2 * torus_transient_bound(lattice, *cover)
        if both.exact:
            out["period_one_of"] = [int(both.value * k) for k in scale]
            out["multiple_of"] = out["period_one_of"][0]
        else:
            out["divides"] = both.value * 4
        out["guess_period"] = 2 * both.value
        return out
    return _open_strip(lattice, surface, w, h)


def _strip_bound(w: int, h: int) -> int | None:
    """A number the period on the cylinder of w x h hexagons or triangles divides: with the
    dependence on the column taken out by a root of unity, the rule is a 2h x 2h matrix over the
    field of 2^s elements whose characteristic polynomial is a square (section 3)."""
    s = suborder(odd_part(w))
    if s * h * h > 40_000:
        return None
    odd = math.lcm(*(2 ** (s * j) - 1 for j in range(1, h + 1)))
    return next_power_of_two(h * two_part(w)) * odd


def _open_strip(lattice: str, surface: str, w: int, h: int) -> dict:
    """The plane, the cylinder and the Mobius strip of hexagons or triangles (section 3)."""
    edge = lattice == "triangle-edge"
    vertex = lattice == "triangle-edge+vertex"
    steps_apart = ((1, 0), (-1, 0), (2, 0), (-2, 0))
    exact = None
    if surface == "plane" and w == 1:
        if edge:
            # Up and down cells in one column touch in pairs, and an odd one out touches nothing.
            return _claim("proved", 0.99, "3", period=2 if h > 1 else 1, transient=h % 2)
        exact = row_period(h)
    elif h == 1 and surface == "plane" and not vertex:
        exact = row_period(w)
    elif h == 1 and surface != "plane":
        exact = steps_period(steps_apart, w, 1) if vertex else ring_period(w)
    if exact is not None:
        return _state(_claim("proved", 0.97, "3"), exact)

    out = _claim(
        "no-law-expected",
        0.85,
        "3",
        none="the open edge is not a line the rule can be reflected in, and the eigenvalues solve "
        "an equation that mixes the width and the height",
    )
    if surface == "plane" and vertex:
        # Edge+vertex cells reach two columns away, so one empty column does not hide a mirror
        # image and the sheet does not sit in a cylinder as the other two lattices' do.
        return out
    cylinder = 2 * (w + 1) if surface == "plane" else 2 * w if surface == "mobius" else w
    bound = _strip_bound(cylinder, h)
    if bound:
        out["divides"] = bound
    known = 1
    if surface == "mobius":
        out["same_or_half_of"] = ("cylinder", 2 * w, h)
    # States that repeat along the strip. On the plane they are the row's own eigenvectors.
    still = surface != "plane" or w % 2 == 1
    thirds = (w + 1) % 3 == 0 if surface == "plane" else w % 3 == 0
    column = Period(2, 1) if edge else row_period(h)
    if still:
        p = column
        if surface == "mobius" and w % 2 == 0:
            p = Period(max(1, p.two // 2), p.odd, p.exact)
        known = math.lcm(known, _least(p))
    if edge and thirds:
        p = row_period(2 * h)
        if surface == "mobius":
            p = Period(max(1, p.two // 2), p.odd, p.exact)
        known = math.lcm(known, _least(p))
    out["multiple_of"] = known
    return out


def _double_torus(lattice: str, w: int, h: int) -> dict:
    corners = lattice in ("square", "triangle-edge+vertex")
    split = w // 2 if lattice == "square" else 2 * (w // 4)
    other = w - split
    # On the mirror-symmetric states all of the torus's period is there, except perhaps a factor 2
    # on edge+vertex triangles where the square of the rule has an odd period (section 10).
    unsure = lattice == "triangle-edge+vertex"
    if split == other:
        torus = torus_period(lattice, split, h)
        t = torus_transient_bound(lattice, split, h)
        scale = 4 if corners else 2
        out = _claim("proved", 0.93, "10", transient_at_most=scale * t)
        if torus.value == 1:
            out["period"] = 1
        elif torus.exact:
            unsure = unsure and torus.two == 2
            out["multiple_of"] = torus.value // (2 if unsure else 1)
            if not unsure:
                out["multiple_of_period_of_torus"] = (split, h)
            out["period_one_of"] = [out["multiple_of"] * 2**k for k in range(4)]
            out["period_one_of"] = [p for p in out["period_one_of"] if p <= scale * torus.value]
            out["guess_period"] = 2 * torus.value
        else:
            out["multiple_of_period_of_torus"] = (split, h)
            out["divides"] = out["guess_period"] = scale * torus.value
    else:
        width = math.gcd(split, other)
        torus = torus_period(lattice, width, h)
        out = _claim(
            "no-law-expected",
            0.85,
            "10",
            none="the two tori have different widths, so nothing swaps them and there is no torus "
            "underneath; only the divisor below is left",
            multiple_of=max(1, _least(torus) // (2 if unsure and torus.two == 2 else 1)),
        )
    if corners:
        out["needs_full_parity"] = True
    return out


def predict(lattice: str, surface: str, w: int, h: int) -> dict:
    """What the derivations say about w x h cells of `lattice` joined into `surface`."""
    if lattice not in LATTICES:
        raise ValueError(f"unknown lattice {lattice!r}")
    if surface == "torus":
        out = _claim("proved", 0.99, "1", same_period_as_torus=(w, h))
        t = torus_transient_bound(lattice, w, h)
        out["transient" if lattice == "square" else "transient_at_most"] = t
        return _state(out, torus_period(lattice, w, h))
    if surface == "hyperbolic":
        if w * h <= 2:
            return _claim("proved", 0.99, "11", period=w * h, transient=2 - w * h)
        return _claim(
            "no-law-expected",
            0.9,
            "11",
            none="most cells are at the edge, no two cells need be alike, and no shift or mirror "
            "image relates the patch to a torus",
        )
    if surface == "double-torus":
        return _double_torus(lattice, w, h)
    if lattice == "hexagon" and surface in ("sphere", "projective"):
        return _claim(
            "surface-impossible", 1.0, "0", impossible="a hexagon sheet has no corner to fold about"
        )
    if lattice == "square":
        return _square(surface, w, h)
    if lattice == "hexagon":
        return _hexagon(surface, w, h)
    if lattice.startswith("triangle"):
        return _triangle(lattice, surface, w, h)
    raise ValueError(surface)


# --- the law that replaces "births are always even" -------------------------------------------


def births_always_even(lattice: str, surface: str, w: int, h: int) -> bool:
    """Whether every generation has an even number of births from every state, which is whether
    every cell has an even number of neighbours (section 12). For the double torus of squares or of
    edge+vertex triangles this is about the true parity rule, not B1357 or B1,3,...,11."""
    if surface == "hyperbolic":
        ring_of_three = lattice in ("square", "triangle-edge+vertex") and w * h == 3
        return w * h == 1 or ring_of_three
    if surface == "plane":
        # A single cell, and two scraps in which the cells happen to form a ring.
        scraps = (("triangle-edge", 3, 2), ("triangle-edge+vertex", 3, 1))
        return w * h == 1 or (lattice, w, h) in scraps
    if surface in ("cylinder", "mobius"):
        return h == 1
    if lattice == "triangle-edge":
        return False
    if lattice == "triangle-edge+vertex":
        return surface in ("torus", "klein", "double-torus")
    return True


def births_even_from(lattice: str, surface: str, h: int) -> int | None:
    """The generation from which births are always even on a cylinder or Mobius strip h cells high,
    or None if they never settle to that. Births of generation t are those that lead from state t
    to state t + 1, so 0 means always."""
    if surface not in ("cylinder", "mobius"):
        raise ValueError("cylinder or mobius")
    if h == 1:
        return 0
    if lattice == "triangle-edge" or odd_part(h + 1) != 1:
        return None
    return (h + 1) // 2 - 1


# --- closed hyperbolic surfaces -----------------------------------------------------------------

# Numbers of cells of LatticeLife's closed hyperbolic surfaces whose moduli double from one to the
# next, starting from an even one. Each is then a cover of the one before it whose group has 2^k
# elements, so all the periods in a row are one odd number times powers of 2 (section 11).
CLOSED_TOWERS: dict[str, tuple[tuple[int, ...], ...]] = {
    "square": ((40, 1280, 81920), (900, 14400)),
    "triangle": ((168, 10752),),
    "hexagon": (
        (32, 128, 1024, 8192, 65536),
        (144, 576, 2304, 18432),
        (480, 1920, 7680, 61440),
        (1344, 5376, 21504),
        (2640, 21120, 84480),
        (3888, 15552, 62208),
        (4368, 34944),
        (8640, 34560),
        (19584, 78336),
        (24192, 96768),
    ),
}


if __name__ == "__main__":
    import sys

    if len(sys.argv) != 5:
        raise SystemExit("usage: predict.py LATTICE SURFACE WIDTH HEIGHT")
    print(predict(sys.argv[1], sys.argv[2], int(sys.argv[3]), int(sys.argv[4])))
