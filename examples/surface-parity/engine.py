"""
Exact periods of the parity rule on any surface, from the adjacency array alone.

Every cell becomes the parity of its live neighbours. That is linear over GF(2): one generation is
the 0/1 matrix A whose row i has ones at cell i's neighbours. The engines in xor-periods-algebra
and parity-lattices turn A into a polynomial by way of the torus's translations. A Klein bottle or
a sphere has too few of those, so this engine uses nothing but A, and works for any adjacency
array of LatticeLife's kind (one row per cell, padded with -1).

What is computed. `whole` gives the least t0 and P with A^(t0 + P) = A^t0. No orbit has a longer
transient than t0, every orbit's period divides P, and some starting pattern has both exactly.

How. Both are read off A's minimal polynomial m, the least one with m(A) = 0:

    m = x^t0 * p1^e1 * p2^e2 * ...      the p's irreducible, none of them x
    P = 2^k * lcm(order of x modulo p1, modulo p2, ...),   2^k the least power of 2 >= every e

1. For random patterns u and v the bits u . A^t v (t = 0, 1, 2, ...) obey a shortest linear
   recurrence. 2 N of them (N cells) settle it, by Berlekamp and Massey's method. Its polynomial
   always divides m. 64 pairs are run at once, one to each bit of a machine word, and the least
   common multiple of the 64 is taken.
2. That multiple is then applied to every cell on its own. If all N results are zero it is a
   multiple of m as well as a divisor, so it is m. If not, 64 more pairs are taken. So chance
   decides only how long the search takes, never the answer.
3. m is factored: repeated factors by derivatives, then degree by degree, then one by one.
4. The order of x modulo an irreducible p of degree d divides 2^d - 1, and is found by dividing
   out each prime of 2^d - 1 for as long as x to that power is still 1.

Step 4 needs the primes of 2^d - 1. `two_power_primes.json` lists them for d up to 1206. Beyond
that, or without the file, the easy ones are found by trial division. A composite left over is
divided out whole if it can be, and otherwise reported: the period given is then a certified
multiple of the true one, `exact` is False and `unfactored` says what is in doubt. On a surface
the table is enough for every sheet of up to 2,413 cells. Neighbours are neighbours both ways and
no cell is its own, so A's principal minors are squares (of Pfaffians), its characteristic
polynomial is a square or x times one, and no irreducible factor has degree above N / 2.

Polynomials over GF(2) are Python integers: bit i is the coefficient of x^i, adding is XOR.

The rule on a surface. A cell of the double torus or of the hyperbolic patch can have more
neighbours than the lattice's usual number, so the rule that takes the parity there has to name
the larger odd counts too: `parity_rule` gives it. With fewer than all of them (B1357/S1357 with
12 neighbours) the rule is not linear and nothing here applies to it.
"""

from __future__ import annotations

import json
import math
import random
from collections import Counter
from collections.abc import Iterable
from dataclasses import dataclass
from functools import cache
from pathlib import Path

import numpy as np
import sympy
from latticelife.core.rules import Rule
from latticelife.core.surfaces import surface_adjacency

TABLE = Path(__file__).resolve().parent / "two_power_primes.json"
# How many candidates k + 1, 2k + 1, 3k + 1, ... are tried as divisors where the table has no row.
TRIALS = 100_000

# This study's names for the four lattices, those of parity-lattices and "square": LatticeLife's
# shape and triangle mode (which squares and hexagons ignore).
LATTICES = {
    "square": ("square", "edge+vertex"),
    "hexagon": ("hexagon", "edge+vertex"),
    "triangle-edge": ("triangle", "edge"),
    "triangle-edge+vertex": ("triangle", "edge+vertex"),
}


@dataclass(frozen=True)
class Factor:
    """An irreducible factor of the minimal polynomial, other than x."""

    polynomial: int
    degree: int
    multiplicity: int
    order: int  # the least e with x^e = 1 modulo it (a multiple of that if `unfactored`)
    unfactored: tuple[int, ...] = ()


@dataclass(frozen=True)
class Whole:
    """The whole map: every orbit's transient is at most `transient`, and its period divides
    `period`."""

    cells: int
    transient: int  # the power of x in the minimal polynomial
    period: int
    # False if `period` is only known to be a multiple of the true one. The true one is then
    # `period` divided by a divisor of the product of `unfactored`, composite numbers whose
    # primes are all too large to have been found.
    exact: bool
    unfactored: tuple[int, ...]
    polynomial: int  # the minimal polynomial, bit i the coefficient of x^i
    factors: tuple[Factor, ...]  # by degree, then multiplicity, then order

    @property
    def dies(self) -> bool:
        """Whether every pattern dies out: the minimal polynomial is a power of x."""
        return not self.factors

    def table(self) -> list[tuple[int, int, int, int]]:
        """The factors other than x as (degree, multiplicity, order of x, how many such)."""
        kinds = Counter((f.degree, f.multiplicity, f.order) for f in self.factors)
        return [(*kind, count) for kind, count in sorted(kinds.items())]


# --- surfaces ----------------------------------------------------------------------------------


def neighbours(lattice: str, surface: str, width: int, height: int) -> np.ndarray:
    """LatticeLife's adjacency array for `lattice` (a key of LATTICES) joined into `surface`.
    Raises ValueError for the sizes LatticeLife refuses."""
    shape, mode = LATTICES[lattice]
    return surface_adjacency(shape, width, height, surface, mode)


def on_surface(lattice: str, surface: str, width: int, height: int) -> Whole:
    """The whole map of the parity rule on `width` x `height` cells joined into `surface`."""
    return whole(neighbours(lattice, surface, width, height))


def torus(lattice: str, width: int, height: int) -> Whole:
    """The same on a torus, rectangles included: what the laws elsewhere are stated against."""
    return on_surface(lattice, "torus", width, height)


def parity_rule(adjacency: np.ndarray) -> Rule:
    """The B/S rule that takes the parity here: birth and survival on every odd count that a cell
    of this adjacency can have."""
    odd = set(range(1, np.asarray(adjacency).shape[1] + 1, 2))
    return Rule(birth=odd, survive=set(odd))


# --- the map -----------------------------------------------------------------------------------


def _checked(adjacency: np.ndarray) -> np.ndarray:
    """The array with -1 replaced by N, the index of an extra row that is always zero."""
    a = np.asarray(adjacency)
    if a.ndim != 2 or a.shape[0] < 1 or a.shape[1] < 1 or a.dtype.kind not in "iu":
        raise ValueError("an adjacency array is (cells, neighbours) whole numbers")
    n = a.shape[0]
    if a.min() < -1 or a.max() >= n:
        raise ValueError(f"neighbours must be cells 0 to {n - 1}, or -1 for none")
    return np.where(a < 0, n, a.astype(np.int64))  # widened first: N may not fit a's own type


class _Map:
    """A applied to columns of bits: `state` has a row for each cell, one more that stays zero,
    and holds 64 columns to a word."""

    def __init__(self, adjacency: np.ndarray):
        self.columns = _checked(adjacency).T.copy()
        self.n = self.columns.shape[1]
        self.identity = (
            np.arange(self.n),
            np.arange(self.n) // 64,
            np.uint64(1) << (np.arange(self.n) % 64).astype(np.uint64),
        )

    def step(self, state: np.ndarray, new: np.ndarray, spare: np.ndarray) -> None:
        """Replace `state` by A times it, using two arrays of n rows to work in."""
        np.take(state, self.columns[0], axis=0, out=new, mode="clip")
        for column in self.columns[1:]:
            np.take(state, column, axis=0, out=spare, mode="clip")
            np.bitwise_xor(new, spare, out=new)
        state[:-1] = new

    def sequences(self, rng: np.random.Generator) -> np.ndarray:
        """The first 2 N terms of u . A^t v for 64 random pairs (u, v), a pair to each bit."""
        n = self.n
        u = rng.integers(0, 2**64, n, dtype=np.uint64)
        state = np.append(rng.integers(0, 2**64, n, dtype=np.uint64), np.uint64(0))
        new, spare = np.empty(n, dtype=np.uint64), np.empty(n, dtype=np.uint64)
        terms = np.empty(2 * n, dtype=np.uint64)
        for t in range(2 * n):
            terms[t] = np.bitwise_xor.reduce(u & state[:-1])
            self.step(state, new, spare)
        return terms

    def kills(self, polynomial: int) -> bool:
        """Whether polynomial(A) is zero, by applying it to every cell on its own (Horner)."""
        cells, words, bits = self.identity
        state = np.zeros((self.n + 1, (self.n + 63) // 64), dtype=np.uint64)
        state[cells, words] = bits
        new, spare = np.empty_like(state[:-1]), np.empty_like(state[:-1])
        for coefficient in bin(polynomial)[3:]:
            self.step(state, new, spare)
            if coefficient == "1":
                state[cells, words] ^= bits
        return not state.any()


def minimal_polynomial(adjacency: np.ndarray) -> int:
    """The polynomial of least degree that A satisfies (steps 1 and 2 of the module docstring)."""
    rule, rng, m = _Map(adjacency), np.random.default_rng(0), 1
    while True:
        terms = rule.sequences(rng)
        for pair in range(64):
            found = _recurrence((terms >> np.uint64(pair) & np.uint64(1)).tolist())
            if _mod(m, found):
                m = _multiply(m, _divide(found, _gcd(m, found)))
        if rule.kills(m):
            return m


def _recurrence(terms: list[int]) -> int:
    """The polynomial of the shortest linear recurrence that `terms` obey (Berlekamp-Massey)."""
    current, before, length, gap, recent = 1, 1, 0, 1, 0
    for t, term in enumerate(terms):
        recent = recent << 1 | term
        if (current & recent).bit_count() % 2 == 0:  # the recurrence so far gives this term
            gap += 1
        elif 2 * length <= t:
            current, before = current ^ before << gap, current
            length, gap = t + 1 - length, 1
        else:
            current ^= before << gap
            gap += 1
    # Bit i of `current` weighs the term i before; the polynomial has the newest term on top.
    return int(f"{current:0{length + 1}b}"[::-1], 2)


# --- polynomials over GF(2) --------------------------------------------------------------------


def _degree(a: int) -> int:
    return a.bit_length() - 1


def _multiply(a: int, b: int) -> int:
    product = 0
    while b:
        if b & 1:
            product ^= a
        a, b = a << 1, b >> 1
    return product


def _mod(a: int, b: int) -> int:
    size = b.bit_length()
    while (shift := a.bit_length() - size) >= 0:
        a ^= b << shift
    return a


def _divide(a: int, b: int) -> int:
    """a / b, for a multiple of b."""
    size, quotient = b.bit_length(), 0
    while (shift := a.bit_length() - size) >= 0:
        a ^= b << shift
        quotient |= 1 << shift
    if a:
        raise ArithmeticError("the division leaves a remainder")
    return quotient


def _gcd(a: int, b: int) -> int:
    while b:
        a, b = b, _mod(a, b)
    return a


def _square(a: int) -> int:
    """a^2: over GF(2) squaring only moves the coefficient of x^i to x^(2i)."""
    return int(bin(a)[2:], 4)


def _root(a: int) -> int:
    """The square root of a square."""
    return int(bin(a)[2:][::-1][::2][::-1], 2)


def _derivative(a: int) -> int:
    """The even coefficients of a / x: those of odd powers move down one, the rest vanish."""
    return a >> 1 & int("01" * (a.bit_length() // 2 + 1), 2)


def _by_multiplicity(f: int) -> list[tuple[int, int]]:
    """(part, multiplicity) pairs with f the product of part^multiplicity, no part having a
    repeated factor and no two parts sharing one. Factors of odd multiplicity show in the
    derivative; what is left when they are out is a square, so its root is taken."""
    found, scale = [], 1
    while f != 1:
        rest = _gcd(f, _derivative(f))
        distinct = _divide(f, rest)  # the factors of odd multiplicity, each once
        times = 1
        while distinct != 1:
            again = _gcd(distinct, rest)
            if again != distinct:
                found.append((_divide(distinct, again), times * scale))
            distinct, rest, times = again, _divide(rest, again), times + 1
        f, scale = _root(rest), 2 * scale
    return found


def _by_degree(f: int) -> list[tuple[int, int]]:
    """(part, d) pairs: the product of f's irreducible factors of degree d, for each d that
    occurs. f has no repeated factor and is not a multiple of x. x^(2^d) - x is the product of
    every irreducible polynomial whose degree divides d."""
    found, power, d = [], 2, 0
    while _degree(f) >= 2 * (d + 1):
        d += 1
        power = _mod(_square(power), f)
        part = _gcd(f, power ^ 2)
        if part != 1:
            found.append((part, d))
            f = _divide(f, part)
            power = _mod(power, f)
    if f != 1:
        found.append((f, _degree(f)))
    return found


def _split(f: int, d: int, rng: random.Random) -> list[int]:
    """f's irreducible factors, all of degree d. The trace a + a^2 + a^4 + ... (d terms) of a
    random a is 0 or 1 modulo each, about half the time either."""
    if _degree(f) == d:
        return [f]
    while True:
        a = trace = rng.getrandbits(_degree(f))
        for _ in range(d - 1):
            a = _mod(_square(a), f)
            trace ^= a
        part = _gcd(f, trace)
        if part not in (1, f):
            return _split(part, d, rng) + _split(_divide(f, part), d, rng)


def factor(polynomial: int) -> list[tuple[int, int]]:
    """The irreducible factors of a polynomial over GF(2) other than 0, with multiplicities, in
    increasing order."""
    if polynomial < 1:
        raise ValueError("only a polynomial other than zero has factors")
    zeros = _degree(polynomial & -polynomial)
    found = [(2, zeros)] if zeros else []
    rng = random.Random(0)
    for part, times in _by_multiplicity(polynomial >> zeros):
        for product, d in _by_degree(part):
            found += [(p, times) for p in _split(product, d, rng)]
    return sorted(found)


# --- orders ------------------------------------------------------------------------------------


@cache
def _listed() -> dict[int, tuple[int, ...]]:
    if not TABLE.exists():
        return {}
    return {int(k): tuple(v) for k, v in json.loads(TABLE.read_text())["primes"].items()}


@cache
def _new_primes(k: int) -> tuple[tuple[int, ...], tuple[int, ...]]:
    """The primes that divide 2^k - 1 but no 2^j - 1 with j < k, as far as they can be found, and
    what is left: composite numbers, none or one. All of them are 1 more than a multiple of k."""
    rest = 2**k - 1
    for p in sympy.primefactors(k):
        while (common := math.gcd(rest, 2 ** (k // p) - 1)) > 1:
            rest //= common
    primes = []
    for q in _listed().get(k, ()):
        if rest % q or not sympy.isprime(q):
            raise ValueError(f"{TABLE.name}: {q} is not a prime new to 2^{k} - 1")
        while rest % q == 0:
            rest //= q
        primes.append(q)
    for q in range(k + 1, k * TRIALS, k):  # no candidate that divides can be composite
        if rest == 1:
            break
        if rest % q == 0:
            while rest % q == 0:
                rest //= q
            primes.append(q)
    if rest > 1 and sympy.isprime(rest):
        primes.append(rest)
        rest = 1
    return tuple(primes), (() if rest == 1 else (rest,))


@cache
def two_power_primes(d: int) -> tuple[tuple[int, ...], tuple[int, ...]]:
    """The primes of 2^d - 1, and the composite numbers left where some were not found. (A prime
    over 2^64 is what passes sympy's isprime, a test with no known exception rather than a
    proof.)"""
    parts = [_new_primes(k) for k in sympy.divisors(d) if k > 1]
    return (
        tuple(sorted(q for primes, _ in parts for q in primes)),
        tuple(c for _, composites in parts for c in composites),
    )


def _power_of_x(exponent: int, modulus: int) -> int:
    a = 1
    for bit in bin(exponent)[2:]:
        a = _mod(_square(a) << (bit == "1"), modulus)
    return a


def order_of_x(p: int) -> tuple[int, tuple[int, ...]]:
    """The least e >= 1 with x^e = 1 modulo the irreducible polynomial p (not x), and no composite
    numbers; or a multiple of it, and the composite numbers that stand in the way."""
    d = _degree(p)
    primes, composites = two_power_primes(d)
    order, doubt = 2**d - 1, []
    for q in primes:
        while order % q == 0 and _power_of_x(order // q, p) == 1:
            order //= q
    for c in composites:
        if _power_of_x(order // c, p) == 1:
            order //= c
        else:
            doubt.append(c)
    return order, tuple(doubt)


def whole(adjacency: np.ndarray) -> Whole:
    """The least t0 and P with A^(t0 + P) = A^t0 for the parity rule on `adjacency`, and the
    factors of the minimal polynomial they come from (see the module docstring)."""
    m = minimal_polynomial(adjacency)
    transient, factors = 0, []
    for p, times in factor(m):
        if p == 2:
            transient = times
        else:
            order, doubt = order_of_x(p)
            factors.append(Factor(p, _degree(p), times, order, doubt))
    factors.sort(key=lambda f: (f.degree, f.multiplicity, f.order, f.polynomial))
    most = max((f.multiplicity for f in factors), default=1)
    unfactored = tuple(sorted({c for f in factors for c in f.unfactored}))
    return Whole(
        cells=len(adjacency),
        transient=transient,
        period=math.lcm(1, *(f.order for f in factors)) << (most - 1).bit_length(),
        exact=not unfactored,
        unfactored=unfactored,
        polynomial=m,
        factors=tuple(factors),
    )


# --- independent checks ------------------------------------------------------------------------


def confirm(adjacency: np.ndarray, result: Whole) -> bool:
    """Check a result by multiplying matrices, with no polynomial anywhere: A^(t0 + P) = A^t0,
    the same is false with t0 - 1 for t0, and false with P / q for P for every prime q of P. (For
    a composite in `unfactored` too, though its primes stay in doubt.) The primes are looked for
    among those of 2^d - 1 for the degrees d of the factors; a period with any other prime fails.
    Takes about log2(P) products of N x N matrices for each prime: seconds for a few hundred
    cells."""
    padded = _checked(adjacency)
    n = len(padded)
    a = np.zeros((n, n + 1), dtype=np.float32)
    np.add.at(a, (np.arange(n)[:, None], padded), 1)
    doublings = [a[:, :n] % 2]

    def power(exponent: int) -> np.ndarray:
        product = np.eye(n, dtype=np.float32)
        for i in range(exponent.bit_length()):
            if i == len(doublings):
                doublings.append(doublings[-1] @ doublings[-1] % 2)  # sums up to n are exact
            if exponent >> i & 1:
                product = product @ doublings[i] % 2
        return product

    late = power(result.transient)

    def repeats(period: int) -> bool:
        return np.array_equal(late @ power(period) % 2, late)

    if not repeats(result.period):
        return False
    if result.transient:
        earlier = result.transient - 1
        if np.array_equal(power(earlier + result.period), power(earlier)):
            return False
    known = {2}.union(*(two_power_primes(f.degree)[0] for f in result.factors))
    rest = result.period
    for q in sorted(known) + list(result.unfactored):
        if rest % q == 0:
            if repeats(result.period // q):
                return False
            while rest % q == 0:
                rest //= q
    return rest == 1


def orbit(adjacency: np.ndarray, state: np.ndarray, limit: int) -> tuple[int, int] | None:
    """(transient, period) of one starting pattern by running it: each cell counts its live
    neighbours and takes the count's parity. None if nothing repeats within `limit`
    generations."""
    padded = _checked(adjacency)
    state = np.append(np.asarray(state, dtype=np.uint8) & 1, np.uint8(0))
    seen = {}
    for t in range(limit + 1):
        key = np.packbits(state).tobytes()
        if key in seen:
            return seen[key], t - seen[key]
        seen[key] = t
        state[:-1] = state[padded].sum(axis=1) % 2
    return None


def longest_orbit(adjacency: np.ndarray, seeds: Iterable[int], limit: int = 100_000) -> dict:
    """Run a half-full random soup for each seed: the longest `transient` and `period` seen, the
    `lcm` of the periods, and how many soups were `unsettled` within `limit` generations. The
    transient and the lcm can fall short of `whole`'s but never pass them, and the lcm divides
    its period."""
    cells = len(adjacency)
    soups = [np.random.default_rng(seed).integers(0, 2, cells) for seed in seeds]
    ends = [orbit(adjacency, soup, limit) for soup in soups]
    settled = [end for end in ends if end is not None]
    return {
        "transient": max((t for t, _ in settled), default=None),
        "period": max((p for _, p in settled), default=None),
        "lcm": math.lcm(*(p for _, p in settled)) if settled else None,
        "unsettled": len(ends) - len(settled),
    }
