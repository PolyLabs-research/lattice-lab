"""What the parity rule's period should be on each surface, written down before anyone looked.

`predict(lattice, surface, w, h)` returns a dict. Everything in it comes from the derivations in
notes.md: no adjacency array is built here and no rule is ever run. Numbers come from closed
formulas in the sines and cosines of the lattice, that is, in c(a) = a + 1/a for roots of unity a in
a field of characteristic 2.

"Period" is the longest period of any state, which for a linear rule is the least common multiple
of them all; "transient" is the longest transient of any state. The rule is the true parity rule,
whatever the number of neighbours: where a cell has more neighbours than the lattice's usual number
(the double torus at its two curved corners, the hyperbolic patch) every odd count has to be named.

Keys that may appear, besides those asked for (period, same_period_as_torus,
divides_period_of_torus, multiple_of_period_of_torus, transient, transient_at_most, none, status,
confidence, guess_period):

    multiple_of        an integer that divides the period
    divides            an integer that the period divides
    odd_part           the period's largest odd divisor
    times_torus        with a torus named: the period is one of these multiples of that torus's
    guess_times_torus  which of them is guessed
    half_or_equal_to   (surface, W, H): the period is that surface's, or half of it
    divides_period_of  (surface, W, H): the period divides that surface's
    same_period_as     (surface, W, H)
    same_period_as_square_torus  (W, H) of a torus of squares, when it is another lattice's law
    same_odd_part_as   ("closed-hyperbolic", cells), with times_that: the period is that surface's
                       times a power of 2 that divides times_that
    note               a sentence on what the claim rests on

Sizes the code refuses raise ValueError. Python's standard library only.
"""

from __future__ import annotations

from collections import defaultdict
from functools import cache
from math import gcd, lcm
from random import Random

# Above this many bits of field the integers are left out and only the relations are returned:
# they would need numbers of that many bits factored.
MOST_BITS = 130


# --- whole numbers ------------------------------------------------


def split_two(n: int) -> tuple[int, int]:
    """n = 2^a m with m odd, as (a, m)."""
    a = (n & -n).bit_length() - 1
    return a, n >> a


def _suborder(m: int) -> int:
    """The least j >= 1 with 2^j = 1 or -1 modulo the odd number m."""
    if m <= 3:
        return 1
    j, x = 1, 2 % m
    while x not in (1, m - 1):
        j, x = j + 1, 2 * x % m
    return j


def _order_of_two(m: int) -> int:
    j, x = 1, 2 % m
    while m > 1 and x != 1:
        j, x = j + 1, 2 * x % m
    return j


def _is_prime(n: int) -> bool:
    small = (2, 3, 5, 7, 11, 13, 17, 19, 23, 29, 31, 37)
    if n < 2 or any(n % p == 0 for p in small):
        return n in small
    s, d = split_two(n - 1)
    for base in small:
        x = pow(base, d, n)
        if x in (1, n - 1):
            continue
        for _ in range(s - 1):
            x = x * x % n
            if x == n - 1:
                break
        else:
            return False
    return True


def _factor(n: int, found: dict[int, int]) -> None:
    """Add n's prime factors to `found`: trial division, then Pollard's rho."""
    p = 3
    while p < 2000 and p * p <= n:
        while n % p == 0:
            found[p] += 1
            n //= p
        p += 2
    todo = [n] if n > 1 else []
    rng = Random(1)
    while todo:
        n = todo.pop()
        if _is_prime(n):
            found[n] += 1
            continue
        divisor = n
        while divisor == n:
            c, x = rng.randrange(1, n), rng.randrange(2, n)
            y, divisor = x, 1
            while divisor == 1:
                product = 1
                for _ in range(128):
                    x = (x * x + c) % n
                    y = (y * y + c) % n
                    y = (y * y + c) % n
                    product = product * (x - y) % n or product
                divisor = gcd(product, n)
        todo += [divisor, n // divisor]


@cache
def _factors_of_two_power_less_one(s: int) -> tuple[tuple[int, int], ...]:
    """The factorisation of 2^s - 1, through that of its cyclotomic parts."""
    parts: dict[int, int] = {}
    for d in range(1, s + 1):
        if s % d == 0:
            value = 2**d - 1
            for e, part in parts.items():
                if d % e == 0:
                    value //= part
            parts[d] = value
    found: dict[int, int] = defaultdict(int)
    for part in parts.values():
        _factor(part, found)
    return tuple(sorted(found.items()))


# --- the field ------------------------------------------------


class Field:
    """GF(2^bits), its members whole numbers whose binary digits are a polynomial's."""

    def __init__(self, bits: int) -> None:
        self.bits = bits
        rng = Random(bits)
        tail = 1
        while not self._irreducible((1 << bits) | tail):
            tail = rng.randrange(1, 1 << min(bits, 24), 2) if bits > 4 else tail + 2
        self.modulus = (1 << bits) | tail

    def _irreducible(self, f: int) -> bool:
        """Rabin's test."""
        self.modulus = f
        bits = self.bits
        if bits == 1:
            return f == 0b11
        for q in {p for p in range(2, bits + 1) if bits % p == 0 and _is_prime(p)}:
            x = 2
            for _ in range(bits // q):
                x = self.times(x, x)
            a, b = f, x ^ 2
            while b:
                while a and a.bit_length() >= b.bit_length():
                    a ^= b << (a.bit_length() - b.bit_length())
                a, b = b, a
            if a != 1:
                return False
        x = 2
        for _ in range(bits):
            x = self.times(x, x)
        return x == 2

    def times(self, a: int, b: int) -> int:
        out = 0
        while b:
            if b & 1:
                out ^= a
            b >>= 1
            a <<= 1
            if a >> self.bits:
                a ^= self.modulus
        return out

    def power(self, a: int, n: int) -> int:
        out = 1
        while n:
            if n & 1:
                out = self.times(out, a)
            a = self.times(a, a)
            n >>= 1
        return out

    def root(self, m: int) -> int:
        """A primitive m-th root of unity."""
        whole = (1 << self.bits) - 1
        primes = [p for p in range(3, m + 1, 2) if m % p == 0 and _is_prime(p)]
        candidate = 2
        while True:
            z = self.power(candidate, whole // m)
            if all(self.power(z, m // p) != 1 for p in primes) and (m == 1 or z != 1):
                return z
            candidate += 1


@cache
def _field(bits: int) -> Field:
    return Field(bits)


@cache
def _cosines(m: int, bits: int) -> tuple[int, ...]:
    """c(a) = a + 1/a for the m-th roots of unity a, one of each pair {a, 1/a}; c(1) = 0 first."""
    field = _field(bits)
    z = field.root(m)
    powers = [1]
    for _ in range(m - 1):
        powers.append(field.times(powers[-1], z))
    return tuple(powers[j] ^ powers[-j % m] for j in range(m // 2 + 1))


def _group_order(field: Field, bits: int, values: list[int]) -> int:
    """The least common multiple of the orders of the nonzero `values`, all of them in
    GF(2^bits), a subfield of `field`."""
    whole = (1 << bits) - 1
    values = sorted({v for v in values if v not in (0, 1)})
    out = 1
    for p, e in _factors_of_two_power_less_one(bits):
        best = 0
        for v in values:
            x, k = field.power(v, whole // p**e), 0
            while x != 1:
                x, k = field.power(x, p), k + 1
            best = max(best, k)
            if best == e:
                break
        out *= p**best
    return out


def _setting(m: int, n: int) -> tuple[Field, int, tuple[int, ...], tuple[int, ...]] | None:
    """A field with the m-th and n-th roots of unity, the bits of the subfield that holds their
    cosines, and those cosines. None when it would take too large a field."""
    cosine_bits = lcm(_suborder(m), _suborder(n))
    if cosine_bits > MOST_BITS:
        return None
    bits = lcm(_order_of_two(m), _order_of_two(n))
    return _field(bits), cosine_bits, _cosines(m, bits), _cosines(n, bits)


def rule90_cycle(n: int) -> int | None:
    """Rule 90's period on a ring of n cells: 2^a times the order of the group its cosines
    generate, or 1 (it dies) when n is a power of 2."""
    a, m = split_two(n)
    if m == 1:
        return 1
    s = _suborder(m)
    if s > MOST_BITS:
        return None
    bits = _order_of_two(m)
    return 2**a * _group_order(_field(bits), s, list(_cosines(m, bits)))


def rule90_path(n: int) -> int | None:
    """Rule 90's period on a row of n cells with open ends: that on a ring of 2 (n + 1)."""
    return rule90_cycle(2 * (n + 1))


# --- squares: products of two axes ------------------------------------------------

# An axis is (m, depth at a root other than 1, depth at the root 1). At a root a the cosine
# c(x) is c(a) plus something whose depth-th power is 0, and no lower power is. Depth 0: the root is
# not there at all.
Axis = tuple[int, int, int]


def ring_axis(n: int) -> Axis:
    a, m = split_two(n)
    return m, 2**a, max(1, 2**a // 2)


def open_axis(n: int) -> Axis:
    b, m = split_two(n + 1)
    return m, 2 ** (b + 1), 2**b - 1


def _least_power_of_two(n: int) -> int:
    return 1 if n <= 1 else 1 << (n - 1).bit_length()


def _square_two_part(ca: int, cb: int, p: int, q: int) -> int:
    """The least 2^k with D^(2^k) = 0, D = (1 + cb) N1 + (1 + ca) N2 + N1 N2, N1^p = N2^q = 0."""
    need = min(p, q)
    if cb != 1:
        need = max(need, p)
    if ca != 1:
        need = max(need, q)
    return _least_power_of_two(need)


def _square_depth(p: int, q: int) -> int:
    """The least t with D^t = 0 where the eigenvalue is 0 (then 1 + ca and 1 + cb are units)."""
    if min(p, q) == 1:
        return max(p, q)
    return _least_power_of_two(max(p, q))


def _square_pairs(m: int, n: int):
    setting = _setting(m, n)
    if setting is None:
        return None
    field, bits, cas, cbs = setting
    pairs = [(ca, cb, ca ^ cb ^ field.times(ca, cb)) for ca in cas for cb in cbs]
    return field, bits, pairs


def _square_law(m: int, n: int, depths) -> tuple[int, int] | None:
    """Period and transient from the depths (p, q) that `depths(ca, cb)` gives at each pair of
    roots (None: the pair is not there)."""
    found = _square_pairs(m, n)
    if found is None:
        return None
    field, bits, pairs = found
    values, two, transient = [], 1, 0
    for ca, cb, value in pairs:
        here = depths(ca, cb)
        if here is None or not here[0] or not here[1]:
            continue
        if value:
            values.append(value)
            two = max(two, _square_two_part(ca, cb, *here))
        else:
            transient = max(transient, _square_depth(*here))
    return two * _group_order(field, bits, values), transient


def square_product(across: Axis, down: Axis) -> tuple[int, int] | None:
    (m, p, p1), (n, q, q1) = across, down
    return _square_law(m, n, lambda ca, cb: (p if ca else p1, q if cb else q1))


def _by_eigenvalue(m: int, n: int) -> dict[int, list[tuple[int, int]]]:
    groups = defaultdict(list)
    for ca, cb, value in _square_pairs(m, n)[2]:
        if value:
            groups[value].append((ca, cb))
    return groups


def _some_pair(groups, wanted) -> bool:
    """Whether two pairs of roots with one eigenvalue satisfy `wanted`."""
    return any(
        wanted(one, two)
        for group in groups.values()
        for i, one in enumerate(group)
        for two in group[i + 1 :]
    )


def sphere_doubles(w: int, h: int) -> bool:
    """Whether the four curved corners double the period of the w x 2h torus (notes, section 5)."""
    (a, m), (b, n) = split_two(w), split_two(h)
    if m == n == 1:
        return False
    if m == 1:
        p, q = 2 ** (a - 1), 2 ** (b + 1)
        return p >= q and (p if n == 3 else q) >= 4
    if n == 1:
        p, q = 2**a, 2**b
        return q >= p and (q if m == 3 else p) >= 4
    groups = _by_eigenvalue(m, n)
    if a > b + 1:
        return _some_pair(groups, lambda x, y: x[1] != y[1])
    if a < b + 1:
        return _some_pair(groups, lambda x, y: x[0] != y[0])
    if a > 1:
        return _some_pair(groups, lambda x, y: x != y)
    return _some_pair(
        groups,
        lambda x, y: (x[1] != y[1] and x[0] and y[0]) or (x[0] != y[0] and x[1] and y[1]),
    )


def _projective_depths(a: int, b: int):
    def depths(ca: int, cb: int) -> tuple[int, int]:
        p = 2 ** (a + 1) if ca else 2**a
        q = 2 ** (b + 1) if cb else 2**b
        no_a, no_b = not ca and a == 0, not cb and b == 0
        return (max(1, p // 2) if no_b else p), (max(1, q // 2) if no_a else q)

    return depths


def projective_doubles(w: int, h: int) -> bool:
    """Whether the two curved corners double the period of the flat rule on the projective plane
    (notes, section 6)."""
    (a, m), (b, n) = split_two(w), split_two(h)
    if m == n == 1:
        return False
    if m == 1:
        return a >= b + 2 if n == 3 else a >= b + 1 and b >= 1
    if n == 1:
        return b >= a + 2 if m == 3 else b >= a + 1 and a >= 1
    if n == 3 and b == 0 and a >= 1:
        return a == 1 or m % 3 == 0
    if m == 3 and a == 0 and b >= 1:
        return b == 1 or n % 3 == 0
    groups = _by_eigenvalue(m, n)
    if a > b:
        return _some_pair(groups, lambda x, y: x[1] != y[1] and (b > 0 or (x[1] and y[1])))
    if a < b:
        return _some_pair(groups, lambda x, y: x[0] != y[0] and (a > 0 or (x[0] and y[0])))
    return _some_pair(
        groups,
        lambda x, y: x[0] ^ y[0] != x[1] ^ y[1] and (a > 0 or all((*x, *y))),
    )


def _mobius_two_part(ca: int, cb: int, a: int, b: int) -> int:
    """The least 2^k with D^(2^k) = 0 on a Mobius strip of squares, h + 1 = 2^b n, w = 2^a m, at an
    eigenvalue that is not 0 (notes, section 4). `first` and `second` are the powers of N1 and N2
    that the join makes one and the same up to a unit."""
    alone_a, alone_b = cb == 1, ca == 1  # N1, or N2, is missing from D's linear part
    if not cb:  # a root 1 down the strip: at most 2^b - 1 rows deep
        if b == 0:
            return 1  # not there
        if b == 1:
            return 2**a
        first, second = 2**a, 2 ** (b - 1)
    elif not ca:
        if a == 0:
            return 2 ** (b + 1)
        first, second = 2 ** (a - 1), 2**b
    else:
        first, second = 2**a, 2**b
    t = 1
    while True:
        if t >= 2 * max(first, second):
            return t
        if first == second == t:
            if ca and cb and ca == cb:
                return t
        elif first > second and t >= second:
            if alone_a and (t >= 2 * second or t == first):
                return t
        elif second > first and t >= first and alone_b and (t >= 2 * first or t == second):
            return t
        t *= 2


def mobius_period(w: int, h: int) -> int | None:
    (a, m), (b, n) = split_two(w), split_two(h + 1)
    found = _square_pairs(m, n)
    if found is None:
        return None
    field, bits, pairs = found
    values, two = [], 1
    for ca, cb, value in pairs:
        if value and (cb or b):
            values.append(value)
            two = max(two, _mobius_two_part(ca, cb, a, b))
    return two * _group_order(field, bits, values)


# --- hexagons and triangles: tori ------------------------------------------------

# D, the part of the rule (of its square, for triangles) that is nilpotent at a pair of roots, as
# {(power of N1, power of N2): coefficient}, and the eigenvalue. x runs along the columns; y along
# half rows for hexagons and rows for triangles.


def _parts(lattice: str, field: Field, u: int, v: int) -> tuple[int, dict[tuple[int, int], int]]:
    times = field.times
    uu = times(u, u)
    if lattice == "hexagon":  # c(y)^2 + c(x) c(y)
        return times(v, u ^ v), {(0, 2): 1, (0, 1): u, (1, 0): v, (1, 1): 1}
    if lattice == "triangle-edge":  # 1 + c(x)^2 + c(x) c(y)
        return 1 ^ uu ^ times(u, v), {(2, 0): 1, (0, 1): u, (1, 0): v, (1, 1): 1}
    # c(x)^2 + c(x)^3 c(y) + c(y)^2
    value = uu ^ times(times(uu, u), v) ^ times(v, v)
    return value, {
        (2, 0): 1 ^ times(u, v),
        (0, 2): 1,
        (0, 1): times(uu, u),
        (1, 0): times(uu, v),
        (1, 1): uu,
        (2, 1): u,
        (3, 0): v,
        (3, 1): 1,
    }


@cache
def torus(lattice: str, w: int, h: int) -> tuple[int, int] | None:
    """(period, a bound on the transient) on the w x h torus. The square's transient is exact."""
    if lattice == "square":
        return square_product(ring_axis(w), ring_axis(h))
    m, p, p1 = ring_axis(w)
    n, q, q1 = ring_axis(2 * h if lattice == "hexagon" else h)
    setting = _setting(m, n)
    if setting is None:
        return None
    field, bits, cas, cbs = setting
    values, two, dies = [], 1, 0
    for u in cas:
        for v in cbs:
            value, parts = _parts(lattice, field, u, v)
            deep, wide = (p if u else p1), (q if v else q1)
            t = 1
            while any(c and i * t < deep and j * t < wide for (i, j), c in parts.items()):
                t *= 2
            if value:
                values.append(value)
                two = max(two, t)
            else:
                dies = max(dies, t)
    period = two * _group_order(field, bits, values)
    if lattice != "hexagon":  # those were the rule's square
        period, dies = 2 * period if values else 1, 2 * dies
    return period, dies


def twisted_triangle_torus(w: int, h: int) -> int | None:
    """The period of the edge rule on triangles rolled up by (w, 0) and (2, 2h), h odd: the torus
    that covers a sphere of an odd number of rows. There x^w = 1 and y^(2h) = x^(-2)."""
    a, m = split_two(w)
    roots = m * h
    if _order_of_two(roots) > 2 * MOST_BITS or _suborder(roots) > MOST_BITS:
        return None
    field, bits = _field(_order_of_two(roots)), _suborder(roots)
    z = field.root(roots)
    powers = [1]
    for _ in range(roots - 1):
        powers.append(field.times(powers[-1], z))
    # x = z^(h i) has x^m = 1; y = z^k has y^h = 1/x when k = -i modulo m.
    back = pow(h, -1, 2**a)
    values, two = [], 1
    for k in range(roots):
        i = -k % m
        x, y = h * i % roots, k
        for step in range(a + 1):
            t = 2**step
            left = 2 ** (a - step)  # the order of X = x2^t, and Y = y2^t is X^(-1 / h)
            terms: dict[tuple[int, int], int] = defaultdict(int)
            other = 0  # the part of order 2 of y2, which goes at the first squaring
            for sx in (1, -1):
                key = (2 * sx % left, 0)
                terms[key] ^= powers[2 * sx * x * t % roots]
                for sy in (1, -1):
                    other = 1 if step == 0 else 0
                    key = ((sx - sy * back) % left, other)
                    terms[key] ^= powers[(sx * x + sy * y) * t % roots]
            terms[0, 0] ^= 1
            if step == 0:
                value = 1
                for sx in (1, -1):
                    value ^= powers[2 * sx * x % roots]
                    for sy in (1, -1):
                        value ^= powers[(sx * x + sy * y) % roots]
            if all(key == (0, 0) or not c for key, c in terms.items()):
                break
        if value:
            values.append(value)
            two = max(two, t)
    return 2 * two * _group_order(field, bits, values)


# --- open strips two rows high ------------------------------------------------


def _quadratic_orders(field: Field, bits: int, middle_last: list[tuple[int, int]]) -> int:
    """The least common multiple of the orders of the nonzero roots of the polynomials
    X^2 + middle X + last over GF(2^bits), roots that may lie in GF(2^(2 bits))."""
    whole = (1 << (2 * bits)) - 1

    def times(a, b, middle, last):
        top = field.times(a[1], b[1])
        return (
            field.times(a[0], b[0]) ^ field.times(top, last),
            field.times(a[0], b[1]) ^ field.times(a[1], b[0]) ^ field.times(top, middle),
        )

    def power(a, n, middle, last):
        out = (1, 0)
        while n:
            if n & 1:
                out = times(out, a, middle, last)
            a = times(a, a, middle, last)
            n >>= 1
        return out

    out = 1
    factors = _factors_of_two_power_less_one(2 * bits)
    for middle, last in middle_last:
        if not last:
            out = lcm(out, _group_order(field, bits, [middle]) if middle else 1)
            continue
        for p, e in factors:
            if out % p**e == 0:
                continue
            # Squared once, so that a double root (middle = 0) counts by its odd order alone.
            x, k = power((0, 1), 2 * (whole // p**e), middle, last), 0
            while x != (1, 0):
                x, k = power(x, p, middle, last), k + 1
            out = lcm(out, p**k)
    return out


def _two_rows(lattice: str, m: int) -> int | None:
    """The odd part of the period on an open strip two rows high, over the m-th roots of unity
    (the root 1 adds nothing to it)."""
    if 2 * _suborder(m) > MOST_BITS:
        return None
    bits = _order_of_two(m)
    field, s = _field(bits), _suborder(m)
    forms = []
    for c in _cosines(m, bits)[1:]:
        cc = field.times(c, c)
        forms.append((c, 1 ^ cc) if lattice == "hexagon" else (1, field.times(cc, cc)))
    return _quadratic_orders(field, s, forms)


# --- the predictions ------------------------------------------------

LATTICES = ("square", "hexagon", "triangle-edge", "triangle-edge+vertex")
SURFACES = (
    "plane",
    "cylinder",
    "mobius",
    "torus",
    "klein",
    "sphere",
    "projective",
    "double-torus",
    "hyperbolic",
)
_LEAST = {
    "cylinder": ((3, 1), (4, 1), (4, 1), (6, 1)),
    "mobius": ((3, 1), (3, 1), (2, 1), (5, 1)),
    "torus": ((3, 3), (4, 3), (4, 2), (6, 4)),
    "klein": ((3, 3), (3, 3), (2, 2), (6, 4)),
    "sphere": ((4, 2), None, (4, 1), (8, 2)),
    "projective": ((3, 3), None, (2, 2), (6, 4)),
    "double-torus": ((8, 3), (8, 3), (8, 2), (16, 4)),
}


def valid(lattice: str, surface: str, w: int, h: int) -> bool:
    """Whether the sheet can be joined at this size (the rules in docs/surfaces.md)."""
    if lattice not in LATTICES or surface not in SURFACES:
        raise ValueError(f"unknown lattice or surface: {lattice}, {surface}")
    if w < 1 or h < 1:
        return False
    if surface in ("plane", "hyperbolic"):
        return True
    least = _LEAST[surface][LATTICES.index(lattice)]
    if least is None or w < least[0] or h < least[1]:
        return False
    if lattice == "square":
        return surface != "sphere" or w % 2 == 0
    if lattice == "hexagon":
        return surface == "klein" or w % 2 == (surface == "mobius")
    if surface == "cylinder":
        return w % 2 == 0
    if surface == "mobius":
        return (w + h) % 2 == 0
    if surface == "sphere":
        return w % 4 == 0
    return w % 2 == 0 and h % 2 == 0


def double_torus_halves(lattice: str, w: int) -> tuple[int, int, int]:
    """The widths of the two tori and of the door between them."""
    if lattice == "square":
        s = w // 2
        return s, w - s, max(s // 3, min(4, s // 2))
    s = 2 * (w // 4)
    return s, w - s, 2 * (max(s // 3, min(4, s // 2)) // 2)


def _known(status: str, confidence: float, **claims) -> dict:
    return {k: v for k, v in claims.items() if v is not None} | {
        "status": status,
        "confidence": confidence,
    }


def _number(claims: dict, period: int | None) -> dict:
    if period is not None:
        claims["period"] = period
    return claims


def predict(lattice: str, surface: str, w: int, h: int) -> dict:
    """What notes.md claims for the parity rule on this surface at this size."""
    if surface == "closed-hyperbolic":
        return _closed_hyperbolic(lattice, w * h)
    if not valid(lattice, surface, w, h):
        raise ValueError(f"{w} x {h} {lattice} cannot be joined into {surface}")
    if surface == "hyperbolic":
        return _hyperbolic(lattice, w * h)
    if lattice == "square":
        return _square(surface, w, h)
    if surface in ("plane", "cylinder", "mobius"):
        return _open_sheet(lattice, surface, w, h)
    return _closed(lattice, surface, w, h)


def _hyperbolic(lattice: str, cells: int) -> dict:
    if cells <= 2:
        return _known("proved", 0.99, period=cells, transient=2 - cells)
    if cells == 3:
        whole = lattice in ("square", "triangle-edge+vertex")  # all three meet at a corner
        return _known("proved", 0.97, period=1, transient=1 if whole else 3)
    return _known(
        "no-law-expected",
        0.8,
        none="a patch cut out of a tiling with no commuting shifts: nothing to diagonalise by",
        note="depends on w x h alone, so sheets with as many cells give one and the same number",
    )


def _square(surface: str, w: int, h: int) -> dict:
    if surface in ("torus", "plane", "cylinder"):
        across = open_axis(w) if surface == "plane" else ring_axis(w)
        down = ring_axis(h) if surface == "torus" else open_axis(h)
        found = square_product(across, down)
        cover = (
            2 * (w + 1) if surface == "plane" else w,
            h if surface == "torus" else 2 * (h + 1),
        )
        claims = _known("proved", 0.97, divides_period_of_torus=cover)
        whole = torus("square", *cover)
        if found and whole:
            claims |= {"period": found[0], "transient": found[1]}
            if found[0] == whole[0]:
                claims["same_period_as_torus"] = cover
        return claims
    if surface == "mobius":
        claims = _known(
            "proved",
            0.9,
            half_or_equal_to=("cylinder", 2 * w, h),
            divides_period_of_torus=(2 * w, 2 * (h + 1)),
        )
        cover = square_product(ring_axis(2 * w), open_axis(h))
        if cover:
            claims["transient_at_most"] = cover[1]
        return _number(claims, mobius_period(w, h))
    if surface == "klein":
        claims = _known("proved", 0.97, divides_period_of_torus=(2 * w, h))
        (n, q, q1), (m, p, p1), (_, r, r1) = ring_axis(h), ring_axis(2 * w), ring_axis(w)
        if h % 2:
            found = _square_law(
                m, n, lambda ca, cb: ((p if ca else p1) if cb else (r if ca else r1), 1)
            )
        else:
            found = square_product((m, p, p1), (n, q, q1))
        if h % 2 and h != 3 and split_two(w)[1] > 1 or h % 2 == 0:
            claims["same_period_as_torus"] = (2 * w, h)
        elif h == 3:
            claims["same_period_as_torus"] = (w, h)
        if found:
            claims |= {"period": found[0], "transient": found[1]}
        return claims
    if surface == "sphere":
        cover = (w, 2 * h)
        claims = _known("proof-sketch", 0.85, multiple_of_period_of_torus=cover, times_torus=(1, 2))
        flat = torus("square", *cover)
        if flat:
            twice = 2 if sphere_doubles(w, h) else 1
            claims |= {"guess_times_torus": twice, "transient_at_most": 2 * flat[1]}
            _number(claims, twice * flat[0])
        return claims
    if surface == "projective":
        (a, m), (b, n) = split_two(w), split_two(h)
        claims = _known("proof-sketch", 0.8, divides_period_of=("sphere", 2 * w, h))
        flat = _square_law(m, n, _projective_depths(a, b))
        whole = torus("square", 2 * w, 2 * h)
        if flat and whole:
            twice = 2 if projective_doubles(w, h) else 1
            claims["transient_at_most"] = 2 * whole[1]
            _number(claims, twice * flat[0])
            if flat[0] == whole[0]:
                claims |= {
                    "multiple_of_period_of_torus": (2 * w, 2 * h),
                    "times_torus": (1, 2),
                    "guess_times_torus": twice,
                }
        return claims
    return _square_double_torus(w, h)


def _lcm_known(*numbers: int | None) -> int:
    return lcm(*(n for n in numbers if n))


def _square_double_torus(w: int, h: int) -> dict:
    s, other, door = double_torus_halves("square", w)
    floor = _lcm_known(
        rule90_cycle(2 * h if door % 2 else h),
        rule90_cycle(s) if h % 2 else 1,
        rule90_cycle(other) if h % 2 else 1,
    )
    if s != other:
        return _known(
            "no-law-expected",
            0.7,
            none="tori of two widths joined through a door share no shift along the rows",
            multiple_of=floor,
            note="that multiple_of divides the period is proved",
        )
    claims = _known(
        "conjecture",
        0.45,
        multiple_of_period_of_torus=(s, h),
        times_torus=(1, 2, 4),
        note="that the period is 1, 2 or 4 times the torus's is proved; which it is, is a guess",
    )
    flat = torus("square", s, h)
    if flat is None:
        return claims
    claims |= {"multiple_of": lcm(floor, flat[0]), "transient_at_most": 4 * flat[1]}
    claims["odd_part"] = split_two(flat[0])[1]
    m, n = split_two(s)[1], split_two(h)[1]
    if m == n == 1:
        claims |= {"period": 1, "guess_times_torus": 1, "status": "proved", "confidence": 0.95}
    else:
        times = 4 if _some_pair(_by_eigenvalue(m, n), lambda x, y: x != y) else 2
        claims |= {"guess_times_torus": times, "guess_period": times * flat[0]}
    return claims


def _open_sheet(lattice: str, surface: str, w: int, h: int) -> dict:
    """The plane, the cylinder and the Mobius strip of hexagons or triangles."""
    a, m = split_two(w + 1 if surface == "plane" else w)
    edge = lattice == "triangle-edge"
    if h == 1:
        if lattice == "triangle-edge+vertex":
            return _strip_one_high(surface, w)
        return _known(
            "proved",
            0.97,
            period=rule90_path(w) if surface == "plane" else rule90_cycle(w),
            note="one row is rule 90",
        )
    if surface == "plane" and w == 1:
        if edge:
            return _known("proved", 0.97, period=2, transient=h % 2)
        return _known("proved", 0.97, period=rule90_path(h), note="one column is rule 90")

    if edge and surface == "mobius":
        claims = dict(_open_sheet(lattice, "cylinder", 2 * w, h))
        return claims | {"same_period_as": ("cylinder", 2 * w, h)}
    if edge:
        return _edge_strip(surface, w, h, a, m)

    column = rule90_path(h)
    none = "the zigzag or two-cell-deep rim is no mirror: the strip sits in no torus"
    claims = _known("no-law-expected", 0.75, none=none)
    if surface != "plane" or w % 2:
        claims |= {"multiple_of": column, "note": "that multiple_of divides the period is proved"}
    if surface == "mobius":
        claims["half_or_equal_to"] = ("cylinder", 2 * w, h)
    if lattice == "hexagon" and surface == "plane":
        claims["divides_period_of"] = ("cylinder", 2 * (w + 1), h)
    if lattice == "hexagon" and h == 2 and surface != "mobius":
        odd = _two_rows(lattice, m)
        depth = a + 1 if surface == "plane" and (m > 1 or a > 1) else a
        if odd:
            claims |= {"period": 2**depth * odd, "status": "proof-sketch", "confidence": 0.85}
            claims.pop("none")
    elif m == 1 and surface == "cylinder" and column:
        claims |= {"divides": 2 ** (a - 1) * column, "odd_part": split_two(column)[1]}
        claims |= {"status": "proved", "confidence": 0.95}
        claims.pop("none")
    elif m == 1 and lattice == "hexagon" and surface == "plane" and column:
        claims |= {"divides": 2**a * column, "odd_part": split_two(column)[1]}
        claims |= {"status": "proved", "confidence": 0.95}
        claims.pop("none")
    return claims


def _strip_one_high(surface: str, w: int) -> dict:
    """One row of edge+vertex triangles: each cell sees the two on either side of it."""
    if surface == "plane":
        if w <= 2:
            return _known("proved", 0.97, period=w, transient=2 - w)
        return _known(
            "no-law-expected", 0.7, none="a row with open ends whose cells see two cells away"
        )
    a, m = split_two(w)
    s = _suborder(m)
    if s > MOST_BITS:
        return _known("proof-sketch", 0.5, none="too large a field to put a number to")
    bits = _order_of_two(m)
    field = _field(bits)
    values = [c ^ field.times(c, c) for c in _cosines(m, bits)]
    two = 2**a if any(values) else 1
    return _known("proved", 0.95, period=two * _group_order(field, s, values))


def _edge_strip(surface: str, w: int, h: int, a: int, m: int) -> dict:
    """Edge triangles on a plane or a cylinder at least two rows high. `depth`: at a root other
    than 1 the cosine's nilpotent part vanishes at the power 2^depth; at the root 1, at
    `rim`."""
    plane = surface == "plane"
    depth = a + 1 if plane else a
    rim = 2**a - 1 if plane else 2 ** (a - 1)
    # The 2-part from the root 1 along the rows, where the rows' own eigenvalues are 0 and 1.
    if rim == 0:
        at_one = 1
    elif h == 2:
        at_one = 2 * _least_power_of_two(-(-rim // 4))
    else:
        at_one = 2 * _least_power_of_two(rim)
    if m == 1:
        return _known("proof-sketch", 0.88, period=at_one)
    if h == 2:
        odd = _two_rows("triangle-edge", m)
        if odd:
            two = max(at_one, 2 * _least_power_of_two(-(-(2**depth) // 4)))
            return _known("proof-sketch", 0.85, period=two * odd)
    if m == 3:
        row = rule90_cycle(2 * h + 1)
        if row:
            at_three = 2**depth if h % 2 else 2 ** max(1, depth - 1)
            return _known("proof-sketch", 0.85, period=max(at_one, at_three) * row)
    claims = _known(
        "no-law-expected",
        0.7,
        none="the open rows' condition mixes sin(h t) and sin((h + 1) t): no roots of unity",
        multiple_of=_lcm_known(at_one, rule90_path(2 * h) if m % 3 == 0 else 1),
        note="that multiple_of divides the period is proved",
    )
    if plane:
        claims["divides_period_of"] = ("cylinder", 2 * (w + 1), h)
    return claims


def _closed(lattice: str, surface: str, w: int, h: int) -> dict:
    """Closed flat or curved surfaces of hexagons or triangles."""
    if surface == "torus":
        found = torus(lattice, w, h)
        claims = _known("proved", 0.97, same_period_as_torus=(w, h))
        if found:
            claims |= {"period": found[0], "transient_at_most": found[1]}
        return claims
    if surface == "klein":
        return _as_torus(lattice, (2 * w, h), 0.95)
    if surface == "double-torus":
        return _double_torus(lattice, w, h)
    if lattice == "triangle-edge":
        if surface == "sphere" and h % 2:
            return _known(
                "proof-sketch",
                0.85,
                period=twisted_triangle_torus(w, h),
                note="the period of the torus rolled up by (w, 0) and (2, 2h), not by (0, 2h)",
            )
        if surface == "sphere":
            return _as_torus(lattice, (w, 2 * h), 0.95)
        if (w, h) == (2, 2):
            return _known("proved", 0.98, period=2, transient=0, note="four cells, all touching")
        return _as_torus(lattice, (2 * w, 2 * h), 0.9)
    return _pillow_of_twelve(surface, w, h)


def _as_torus(lattice: str, cover: tuple[int, int], confidence: float) -> dict:
    claims = _known("proved", confidence, same_period_as_torus=cover)
    found = torus(lattice, *cover)
    if found:
        claims |= {"period": found[0], "transient_at_most": found[1]}
    return claims


def _pillow_of_twelve(surface: str, w: int, h: int) -> dict:
    """The sphere and the projective plane of edge+vertex triangles."""
    if surface == "sphere" and h % 2:
        return _known(
            "no-law-expected",
            0.6,
            none="with an odd number of rows no mirror passes through the four curved corners",
        )
    cover = (w, 2 * h) if surface == "sphere" else (2 * w, 2 * h)
    flat, column = torus("triangle-edge+vertex", *cover), rule90_path(h)
    if flat is None or column is None:
        return _known("proof-sketch", 0.5, none="too large a field to put a number to")
    claims = _known(
        "proof-sketch",
        0.88,
        odd_part=split_two(lcm(flat[0], column))[1],
        multiple_of=column,
        note="odd_part and multiple_of are proved; guess_period's power of 2 is a guess",
    )
    if flat[0] == 1:
        return claims | {"period": column, "note": "the flat rule dies; a mirror line does not"}
    return claims | {
        "divides": 4 * lcm(flat[0], column),
        "guess_period": 2 * lcm(flat[0], column),
        "guess_confidence": 0.35,
    }


def _double_torus(lattice: str, w: int, h: int) -> dict:
    s, other, _ = double_torus_halves(lattice, w)
    twelve = lattice == "triangle-edge+vertex"
    floor = {"hexagon": rule90_cycle(h), "triangle-edge": 2}.get(lattice, rule90_cycle(2 * h))
    if s != other:
        return _known(
            "no-law-expected",
            0.7,
            none="tori of two widths joined through a door share no shift along the rows",
            multiple_of=floor,
            note="that multiple_of divides the period is proved",
        )
    flat = torus(lattice, s, h)
    times = (1, 2, 4) if twelve else (1, 2)
    claims = _known(
        "conjecture",
        0.4 if twelve else 0.65,
        multiple_of_period_of_torus=(s, h),
        times_torus=times,
        guess_times_torus=times[-1],
        note="that the period is one of times_torus times the torus's is proved; which, a guess",
    )
    if flat:
        dead = flat[0] == 1
        claims |= {
            "multiple_of": _lcm_known(floor, flat[0]),
            "transient_at_most": times[-1] * flat[1],
            "odd_part": split_two(flat[0])[1],
            "guess_period": 1 if dead else times[-1] * flat[0],
        }
        if dead:
            claims |= {"period": 1, "guess_times_torus": 1, "status": "proved", "confidence": 0.95}
    return claims


# --- closed hyperbolic surfaces ------------------------------------------------

# Numbers of cells of surfaces each of which covers the one before it by a group in which every
# motion undoes itself: remainders by M and then by 2 M, M even (notes, section 9).
_DOUBLINGS = {
    "square": ((40, 1280, 81920), (900, 14400)),
    "triangle": ((168, 10752),),
    "hexagon": (
        (32, 128, 1024, 8192, 65536),
        (144, 576, 2304, 18432),
        (480, 1920, 7680, 61440),
        (1344, 5376, 21504),
        (3888, 15552, 62208),
        (2640, 21120, 84480),
        (4368, 34944),
        (8640, 34560),
        (19584, 78336),
        (24192, 96768),
    ),
}


def closed_hyperbolic_pairs(lattice: str) -> list[dict]:
    """Pairs of closed hyperbolic surfaces whose periods must have one and the same odd part, the
    larger surface's period being the smaller's times a power of 2 that divides `times`."""
    out = []
    for chain in _DOUBLINGS[lattice.split("-")[0]]:
        for base, cover in zip(chain, chain[1:], strict=False):
            rank = (cover // base).bit_length() - 1
            out.append(
                _known("proved", 0.9, base=base, cover=cover, times=_least_power_of_two(rank + 1))
            )
    return out


def _closed_hyperbolic(lattice: str, cells: int) -> dict:
    """The number of cells is not checked: only certain numbers can be joined at all."""
    claims = _known(
        "no-law-expected",
        0.8,
        none="its shifts do not commute, so no list of roots of unity gives the eigenvalues",
    )
    for pair in closed_hyperbolic_pairs(lattice):
        if pair["cover"] == cells:
            claims["same_odd_part_as"] = ("closed-hyperbolic", pair["base"])
            claims["times_that"] = pair["times"]
            claims["note"] = "the period is that surface's times a power of 2 dividing times_that"
    return claims
