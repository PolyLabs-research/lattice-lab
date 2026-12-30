"""The period engine that needs no torus (examples/surface-parity/engine.py): it agrees with the
two torus engines, with stepping the matrix power by power, with running LatticeLife itself on
small sheets of the surfaces, and it says so when a period is only known up to a factor."""

import dataclasses
import importlib.util
import random
import sys
from collections import Counter
from pathlib import Path

import numpy as np
import pytest
import sympy
from latticelife.core.lattice import LatticeGrid
from latticelife.core.lifeform import Lifeform
from latticelife.core.rules import Rule
from latticelife.core.surfaces import SURFACES

EXAMPLES = Path(__file__).resolve().parent.parent / "examples"


def _load(name: str, path: Path):
    if name in sys.modules:
        return sys.modules[name]
    spec = importlib.util.spec_from_file_location(name, path)
    module = importlib.util.module_from_spec(spec)
    sys.modules[name] = module
    spec.loader.exec_module(module)
    return module


engine = _load("surface_parity_engine", EXAMPLES / "surface-parity" / "engine.py")
algebra = _load("algebra", EXAMPLES / "xor-periods-algebra" / "algebra.py")
lattices = _load("lattices", EXAMPLES / "parity-lattices" / "lattices.py")


def _matrix(adjacency):
    """The adjacency array as a 0/1 matrix, written out cell by cell."""
    a = np.zeros((len(adjacency), len(adjacency)), dtype=np.int64)
    for i, row in enumerate(adjacency):
        for j in row:
            if j >= 0:
                a[i, j] ^= 1
    return a


def _adjacency(matrix):
    rows = [np.flatnonzero(row).tolist() for row in matrix]
    width = max(1, *map(len, rows))
    return np.array([row + [-1] * (width - len(row)) for row in rows])


def _by_stepping(a, limit):
    """(t0, P) from the powers of the matrix, one after another; None past `limit` of them."""
    power, seen = np.eye(len(a), dtype=np.int64), {}
    for t in range(limit + 1):
        key = np.packbits(power.astype(np.uint8)).tobytes()
        if key in seen:
            return seen[key], t - seen[key]
        seen[key] = t
        power = a @ power % 2
    return None


# --- tori --------------------------------------------------------------------------------------


@pytest.mark.parametrize("n", [3, 4, 5, 9, 12, 17, 19, 23, 24, 37, 48])
def test_square_tori_agree_with_the_polynomial_engine(n):
    old, new = algebra.torus_period(n), engine.torus("square", n, n)
    assert (new.transient, new.period, new.dies) == (old["transient"], old["period"], old["dies"])
    assert new.exact and new.cells == n * n


@pytest.mark.parametrize("lattice", ["hexagon", "triangle-edge", "triangle-edge+vertex"])
@pytest.mark.parametrize("n", [6, 8, 10, 12, 18, 22, 24])
def test_other_tori_agree_with_the_group_ring_engine(lattice, n):
    old, new = lattices.period(lattice, n), engine.torus(lattice, n, n)
    assert (new.transient, new.period, new.dies) == (old["transient"], old["period"], old["dies"])
    assert new.exact


@pytest.mark.parametrize("width,height", [(3, 11), (6, 10), (12, 5), (9, 14)])
def test_a_rectangle_is_its_single_cells_orbit(width, height):
    """On squares the torus's translations take any cell to any other, so one cell shows all."""
    adjacency = engine.neighbours("square", "torus", width, height)
    assert len(adjacency) == width * height
    cell = np.arange(width * height) == 0
    result = engine.torus("square", width, height)
    just_enough = result.transient + result.period
    assert engine.orbit(adjacency, cell, just_enough) == (result.transient, result.period)
    assert engine.orbit(adjacency, cell, just_enough - 1) is None
    assert engine.torus("square", height, width) == result


# --- the other surfaces, on small sheets --------------------------------------------------------

# At most 6 cells a side. That leaves out the double torus and the edge+vertex sphere, whose
# smallest sheets are 8 cells wide or more.
SHEETS = [(6, 6), (5, 4), (4, 6), (6, 3), (3, 3), (5, 5), (4, 1)]


def _sheets():
    for lattice in engine.LATTICES:
        for surface in SURFACES:
            for width, height in SHEETS:
                try:
                    engine.neighbours(lattice, surface, width, height)
                except ValueError:
                    continue
                yield lattice, surface, width, height


def test_the_small_sheets_cover_every_surface_that_has_one():
    covered = {(lattice, surface) for lattice, surface, _, _ in _sheets()}
    missing = {(lattice, s) for lattice in engine.LATTICES for s in SURFACES} - covered
    assert missing == {(lattice, "double-torus") for lattice in engine.LATTICES} | {
        ("hexagon", "sphere"),
        ("hexagon", "projective"),
        ("triangle-edge+vertex", "sphere"),
    }


@pytest.mark.parametrize("lattice,surface,width,height", list(_sheets()))
def test_small_sheets_agree_with_stepping_and_with_latticelife(lattice, surface, width, height):
    adjacency = engine.neighbours(lattice, surface, width, height)
    a, result = _matrix(adjacency), engine.whole(adjacency)
    assert result.exact and engine.confirm(adjacency, result)
    stepped = _by_stepping(a, 500)
    if stepped is None:
        assert result.transient + result.period > 500
    else:
        assert stepped == (result.transient, result.period)

    shape, mode = engine.LATTICES[lattice]
    life = Lifeform(1, engine.parity_rule(adjacency))
    grid = LatticeGrid([life], shape, width, height, False, mode, surface=surface)
    rng = np.random.default_rng(width * height)
    grid.occupancy = rng.integers(0, 2, len(a)).astype(np.int8)
    for _ in range(8):
        expected = a @ grid.occupancy % 2
        grid.step(rng)
        assert np.array_equal(grid.occupancy, expected)


def test_the_rule_has_to_name_every_odd_count():
    named = {"square": "1357", "hexagon": "135", "triangle-edge": "13"}
    for lattice, counts in named.items():
        rule = engine.parity_rule(engine.neighbours(lattice, "torus", 8, 8))
        assert rule == Rule.from_bs_string(f"B{counts}/S{counts}")
    twelve = "1,3,5,7,9,11"
    for lattice, surface in (("triangle-edge+vertex", "torus"), ("square", "hyperbolic")):
        rule = engine.parity_rule(engine.neighbours(lattice, surface, 6, 6))
        assert rule == Rule.from_bs_string(f"B{twelve}/S{twelve}")


def test_the_matrix_is_the_rule_where_a_cell_has_18_neighbours():
    rng = np.random.default_rng(1)
    a = np.triu(rng.random((40, 40)) < 0.2, 1)
    a[0, 1:19] = True
    a[0, 19:] = False
    a = (a | a.T).astype(np.int64)
    adjacency = _adjacency(a)
    assert a[0].sum() == 18

    def after(rule, start):
        grid = LatticeGrid([Lifeform(1, rule)], "square", 40, 1, False, adjacency=adjacency)
        grid.occupancy = start.astype(np.int8)
        grid.step(rng)
        return grid.occupancy

    soups = [rng.integers(0, 2, 40) for _ in range(20)]
    # nine of cell 0's neighbours alive: the parity rule makes a birth, B1357 does not
    soups.append(((np.arange(40) >= 1) & (np.arange(40) <= 9)).astype(np.int64))
    for soup in soups:
        assert np.array_equal(after(engine.parity_rule(adjacency), soup), a @ soup % 2)
    assert after(Rule.from_bs_string("B1357/S1357"), soups[-1])[0] == 0
    assert (a @ soups[-1] % 2)[0] == 1


# --- any map at all ----------------------------------------------------------------------------


def test_random_maps_agree_with_stepping():
    rng = np.random.default_rng(0)
    multiplicities, transients = set(), set()
    for _ in range(400):
        n = int(rng.integers(1, 11))
        a = (rng.random((n, n)) < rng.choice([0.1, 0.2, 0.35, 0.5])).astype(np.int64)
        result = engine.whole(_adjacency(a))
        assert (result.transient, result.period) == _by_stepping(a, 10_000)
        assert result.exact and engine.confirm(_adjacency(a), result)
        multiplicities |= {f.multiplicity for f in result.factors}
        transients.add(result.transient)
    assert multiplicities >= {1, 2, 3, 4, 5} and transients >= {0, 1, 2, 3, 4, 5}


def test_an_unlucky_search_is_caught(monkeypatch):
    """The random pairs decide how long the search takes, never the answer: a first round that
    shows nothing, or only part of the polynomial, is refused and another is made."""
    adjacency = engine.neighbours("square", "torus", 7, 9)
    m = engine.minimal_polynomial(adjacency)
    rule = engine._Map(adjacency)
    assert rule.kills(m) and rule.kills(engine._multiply(m, 0b111))
    for p, _ in engine.factor(m):
        assert not rule.kills(engine._divide(m, p))

    honest, rounds = engine._Map.sequences, []

    def unlucky(self, rng):
        rounds.append(len(rounds))
        terms = honest(self, rng)
        return terms & np.uint64(min(len(rounds) - 1, 1))  # no pair, then one pair a round

    monkeypatch.setattr(engine._Map, "sequences", unlucky)
    assert engine.minimal_polynomial(adjacency) == m
    assert len(rounds) > 1


@pytest.mark.parametrize("cells", [63, 64, 65, 128, 130])
def test_the_certificate_looks_at_every_cell(cells):
    """On a torus one cell speaks for all, so a certificate that missed some would pass there. Here
    only two cells, joined to each other, do anything. x is right for all the others."""
    for i in range(cells):
        j = (i + 1) % cells
        adjacency = np.full((cells, 1), -1)
        adjacency[i], adjacency[j] = j, i
        rule = engine._Map(adjacency)
        assert not rule.kills(0b10) and not rule.kills(0b101)  # x misses the two, x^2 + 1 the rest
        assert rule.kills(0b1010)
    result = engine.whole(adjacency)
    assert (result.transient, result.period, result.polynomial) == (1, 2, 0b1010)


def test_a_thousand_cells_with_no_symmetry():
    rng = np.random.default_rng(2)
    a = np.zeros((1000, 1000), dtype=np.int64)
    for _ in range(4):
        a[np.arange(1000), rng.permutation(1000)] = 1
    a |= a.T
    np.fill_diagonal(a, 0)
    adjacency = _adjacency(a)
    result = engine.whole(adjacency)
    # links both ways and no cell its own neighbour: no factor's degree is above half the cells
    assert result.exact and max(f.degree for f in result.factors) <= 500
    product = 1 << result.transient
    for f in result.factors:
        for _ in range(f.multiplicity):
            product = engine._multiply(product, f.polynomial)
    assert product == result.polynomial
    degrees = sum(d * m * count for d, m, _, count in result.table())
    assert degrees + result.transient == result.polynomial.bit_length() - 1 <= 1000


def test_soups_never_pass_the_whole_map():
    adjacency = engine.neighbours("square", "torus", 11, 11)
    result = engine.whole(adjacency)
    seen = engine.longest_orbit(adjacency, range(5), 5_000)
    assert seen["unsettled"] == 0
    assert seen["transient"] <= result.transient and seen["lcm"] == result.period
    short = engine.longest_orbit(adjacency, [0], result.period - 1)
    assert short == {"transient": None, "period": None, "lcm": None, "unsettled": 1}


def test_confirm_refuses_every_near_miss():
    adjacency = engine.neighbours("triangle-edge", "torus", 12, 10)
    result = engine.whole(adjacency)
    assert result.transient > 0 and engine.confirm(adjacency, result)
    wrong = [("transient", result.transient + step) for step in (-1, 1)]
    wrong += [("period", result.period * q) for q in (2, 3, 7)]
    wrong += [("period", result.period // q) for q in sympy.primefactors(result.period)]
    for field, value in wrong:
        assert not engine.confirm(adjacency, dataclasses.replace(result, **{field: value}))


def test_what_is_not_an_adjacency_array_is_refused():
    for bad in ([[0, 2], [1, 0]], [[-2], [0]], [0, 1], [[0.5], [1.0]], np.empty((0, 3), int)):
        with pytest.raises(ValueError):
            engine.whole(np.array(bad))


@pytest.mark.parametrize("cells", [127, 128, 129])
def test_an_array_of_small_whole_numbers_is_taken(cells):
    """-1 is replaced by the number of cells, which from 128 on is more than int8 holds. Here the
    first 100 cells form a ring that hands its pattern on, and the rest only copy cell 0."""
    ring = [[(i + 1) % 100 if i < 100 else 0, -1] for i in range(cells)]
    result = engine.whole(np.array(ring, dtype=np.int8))
    assert (result.transient, result.period) == (1, 100) and result.cells == cells


# --- polynomials and orders --------------------------------------------------------------------


def test_factoring_agrees_with_sympy():
    x, rng = sympy.symbols("x"), random.Random(3)
    for _ in range(60):
        f = 1
        for _ in range(rng.randint(1, 4)):
            g = rng.getrandbits(8) | 1 << rng.randint(1, 8)
            for _ in range(rng.randint(1, 6)):
                f = engine._multiply(f, g)
        whole = sympy.Poly([int(c) for c in bin(f)[2:]], x, modulus=2)
        expected = [
            (int("".join(str(c % 2) for c in p.all_coeffs()), 2), times)
            for p, times in whole.factor_list()[1]
        ]
        assert engine.factor(f) == sorted(expected)


def test_orders_agree_with_stepping():
    checked = 0
    for p in range(3, 1 << 10, 2):
        if engine.factor(p) != [(p, 1)]:
            continue
        power, e = engine._mod(2, p), 1
        while power != 1:
            power, e = engine._mod(power << 1, p), e + 1
        assert engine.order_of_x(p) == (e, ())
        checked += 1
    # the irreducible polynomials of degrees 1 to 9, x left out
    assert checked == 1 + 1 + 2 + 3 + 6 + 9 + 18 + 30 + 56


def test_the_factors_of_x_to_the_n_minus_1():
    """For odd n the roots of x^n - 1 are the elements whose order divides n: phi(e) of each
    order e, in irreducible factors whose degree is the order of 2 modulo e."""
    for n in range(3, 130, 2):
        orders = Counter()
        for p, times in engine.factor(1 << n | 1):
            order, _ = engine.order_of_x(p)
            degree = p.bit_length() - 1
            assert times == 1 and degree == (sympy.n_order(2, order) if order > 1 else 1)
            orders[order] += degree
        assert orders == {e: sympy.totient(e) for e in sympy.divisors(n)}


def test_the_table_is_complete():
    for d in range(1, 1207):
        primes, composites = engine.two_power_primes(d)
        rest = 2**d - 1
        for q in primes:
            assert rest % q == 0
            while rest % q == 0:
                rest //= q
        assert rest == 1 and composites == ()


@pytest.fixture
def no_table(monkeypatch, tmp_path):
    def forget():
        for remembered in (engine._listed, engine._new_primes, engine.two_power_primes):
            remembered.cache_clear()

    forget()
    monkeypatch.setattr(engine, "TABLE", tmp_path / "none.json")
    monkeypatch.setattr(engine, "TRIALS", 1_000)
    yield
    forget()


def _companion(polynomial):
    """A map whose minimal polynomial is the given one: cell i copies cell i + 1, and the last
    takes the parity of the cells the polynomial names."""
    d = polynomial.bit_length() - 1
    rows = [[i + 1] for i in range(d - 1)] + [[i for i in range(d) if polynomial >> i & 1]]
    width = max(map(len, rows))
    return np.array([row + [-1] * (width - len(row)) for row in rows])


# Irreducible polynomials of degrees 67 and 37, x having the largest order possible modulo each.
LARGE, SMALL = 1 << 67 | 0b100111, 1 << 37 | 0b111111


def test_a_period_that_cannot_be_settled_is_flagged(no_table):
    """2^67 - 1 is 193707721 times 761838257287, and neither is within reach of the trials."""
    adjacency = _companion(LARGE)
    result = engine.whole(adjacency)
    assert result.polynomial == LARGE and result.table() == [(67, 1, 2**67 - 1, 1)]
    assert not result.exact and result.unfactored == (193707721 * 761838257287,)
    assert result.period == 2**67 - 1 and engine.confirm(adjacency, result)


def test_the_table_settles_it():
    adjacency = _companion(LARGE)
    result = engine.whole(adjacency)
    assert result.exact and result.unfactored == () and result.period == 2**67 - 1
    assert engine.confirm(adjacency, result)


def _times_a_cube_root_of_1(p):
    """The product of p(w x) and p(w^2 x) for w^3 = 1: its roots are p's times w and w^2. With
    p = a + b + c by exponents modulo 3 that is a^2 + b^2 + c^2 + ab + bc + ca."""
    a, b, c = (sum(p & 1 << i for i in range(r, p.bit_length(), 3)) for r in range(3))
    multiply = engine._multiply
    squares = multiply(a, a) ^ multiply(b, b) ^ multiply(c, c)
    return squares ^ multiply(a, b) ^ multiply(b, c) ^ multiply(c, a)


@pytest.mark.parametrize("table", [True, False])
def test_a_composite_that_plays_no_part_is_divided_out_whole(table, request):
    """Of the primes new to 2^134 - 1, 7327657 and 6713103182899, neither divides the order."""
    if not table:
        request.getfixturevalue("no_table")
    p = _times_a_cube_root_of_1(LARGE)
    assert engine.factor(p) == [(p, 1)] and p.bit_length() == 135
    assert engine.two_power_primes(134)[1] == (
        () if table else (193707721 * 761838257287, 7327657 * 6713103182899)
    )
    order, doubt = engine.order_of_x(p)
    assert order == 3 * (2**67 - 1)
    assert doubt == (() if table else (193707721 * 761838257287,))


def test_without_the_table_what_trials_can_reach_is_exact(no_table):
    """2^37 - 1 is 223, the sixth number tried, times a prime."""
    result = engine.whole(_companion(SMALL))
    assert result.exact and result.period == 2**37 - 1
    assert engine.torus("square", 23, 23).period == algebra.torus_period(23)["period"]


def test_a_wrong_table_is_noticed(no_table, tmp_path):
    """2047 is 23 times 89, and 29 does not divide it."""
    for wrong in (2047, 29):
        engine.TABLE.write_text(f'{{"primes": {{"11": [{wrong}]}}}}')
        engine._listed.cache_clear()
        with pytest.raises(ValueError):
            engine.two_power_primes(11)
