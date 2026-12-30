"""The catalogue of codes compared for efficiency (examples/qec-efficiency/catalogue.py).

Every code is checked from the definitions; its matrices are compared with the paper and the
modules they come from, built here a second way; and each of the catalogue's own tests is shown to
fail when given something wrong."""

import ast
import dataclasses
import itertools
import json
import sys
from pathlib import Path

import numpy as np
import pytest

pytest.importorskip("stim")
pytest.importorskip("ldpc")
pytest.importorskip("pymatching")
pytest.importorskip("latticelife")

ROOT = Path(__file__).resolve().parent.parent
EXAMPLES = ROOT / "examples"
sys.path.insert(0, str(EXAMPLES / "qec-efficiency"))
sys.path.insert(0, str(EXAMPLES / "qec-distance"))

import catalogue  # noqa: E402
import find_witnesses  # noqa: E402

NAMES = catalogue.names()
SURFACE = [n for n in NAMES if catalogue.ENTRIES[n][0] in ("toric", "hyperbolic")]
BICYCLE = [n for n in NAMES if catalogue.ENTRIES[n][0] == "bicycle"]
TWO_BLOCK = [n for n in NAMES if catalogue.ENTRIES[n][0] == "two-block"]
PUBLISHED = [f"bicycle-{n}-{k}-{d}" for n, k, d in catalogue.PUBLISHED]
# Table 3 of Bravyi and others, arXiv:2308.07915v2, read from arxiv.org on 2026-12-25:
# [[n, k, d]]: (l, m, A, B), a term x^p y^q written (p, q).
PAPER = {
    (72, 12, 6): (6, 6, [(3, 0), (0, 1), (0, 2)], [(0, 3), (1, 0), (2, 0)]),
    (90, 8, 10): (15, 3, [(9, 0), (0, 1), (0, 2)], [(0, 0), (2, 0), (7, 0)]),
    (108, 8, 10): (9, 6, [(3, 0), (0, 1), (0, 2)], [(0, 3), (1, 0), (2, 0)]),
    (144, 12, 12): (12, 6, [(3, 0), (0, 1), (0, 2)], [(0, 3), (1, 0), (2, 0)]),
    (288, 12, 18): (12, 12, [(3, 0), (0, 2), (0, 7)], [(0, 3), (1, 0), (2, 0)]),
    (360, 12, 24): (30, 6, [(9, 0), (0, 1), (0, 2)], [(0, 3), (25, 0), (26, 0)]),  # d <= 24 there
}


def surface_module():
    return catalogue._module("qec_efficiency_surface_codes", catalogue.SURFACE_PY)


def two_block_module():
    return catalogue._module("qec_efficiency_two_block", catalogue.TWO_BLOCK_PY)


# --- what is in it ------------------------------------------------------------------------------


def test_the_names_and_what_they_state():
    assert NAMES == [
        *(f"toric-{side}" for side in (4, 6, 8, 10, 12, 16, 20)),
        *(f"hyperbolic-{cells}" for cells in (30, 90, 330, 900, 3720)),
        "hyperbolic-hexagon-324",
        *(f"bicycle-{n}" for n in ("72-12-6", "90-8-10", "108-8-10", "144-12-12", "288-12-18")),
        "bicycle-360-12-24",
        *(f"bicycle-{n}" for n in ("240-8-18", "288-8-22", "294-10-20", "310-10-22")),
        *(f"bicycle-{n}" for n in ("336-10-22", "384-12-24")),
        *(f"two-block-{n}" for n in ("384-14-16", "336-10-14", "240-4-16")),
    ]
    stated = {name: catalogue.ENTRIES[name][1] for name in NAMES}
    for side in catalogue.TORIC:
        assert stated[f"toric-{side}"] == (2 * side * side, 2, side)
    assert stated["hyperbolic-30"] == (60, 8, 4) and stated["hyperbolic-90"] == (180, 20, 5)
    assert stated["hyperbolic-330"] == (660, 68, 8) and stated["hyperbolic-900"] == (1800, 182, 10)
    assert stated["hyperbolic-3720"] == (7440, 746, 12)
    assert stated["hyperbolic-hexagon-324"] == (972, 164, 8)
    for name in BICYCLE + TWO_BLOCK:
        assert stated[name] == tuple(int(part) for part in name.split("-")[-3:])


@pytest.mark.parametrize("name", NAMES)
def test_every_code_passes_every_check(name):
    code = catalogue.get(name)
    n, k, d = catalogue.ENTRIES[name][1]
    assert (code.n, code.k, code.d, code.family) == (n, k, d, catalogue.ENTRIES[name][0])
    assert code.family in catalogue.FAMILIES and code.d_source
    found = catalogue.check(code)
    assert (found["n"], found["k"], found["d"]) == (n, k, d)
    assert found["witness"]["weight"] == d and found["witness"]["changes"]
    if code.family == "hyperbolic":  # loops, not what elimination would give: a few dozen qubits
        assert found["heaviest_operator"] <= 40
    for kind in "xz":  # the ordered lists are the checks
        order, matrix = code.meta[f"{kind}_order"], getattr(code, f"h{kind}")
        assert (catalogue._from_orders(order, n) == matrix).all()
        assert (matrix.sum(axis=1) == order.shape[1]).all()


@pytest.mark.parametrize("name", NAMES)
def test_the_stored_count_by_another_library(name):
    from ldpc import mod2
    from scipy import sparse

    code = catalogue.get(name)
    ranks = [mod2.rank(sparse.csr_matrix(h)) for h in (code.hx, code.hz)]
    assert code.n - sum(ranks) == code.k


def test_a_code_is_built_once_and_cannot_be_written_to():
    code = catalogue.get("bicycle-72-12-6")
    assert catalogue.get("bicycle-72-12-6") is code
    assert catalogue.logicals(code)[0] is catalogue.logicals(code)[0]
    for array in (code.hx, code.hz, *catalogue.logicals(code), code.meta["x_order"]):
        with pytest.raises(ValueError):
            array[0, 0] = 1
    assert code.hx.dtype == code.hz.dtype == np.uint8
    assert {code: 1}[code] == 1 and "hx" not in repr(code)
    with pytest.raises(KeyError):
        catalogue.get("bicycle-1-2-3")


# --- the bicycle codes against the paper and the repository -------------------------------------


def paper_matrices(ell, m, A, B):
    """H^X = [A | B] and H^Z = [B^T | A^T] as Bravyi and others define them: x = S_l (x) I_m and
    y = I_l (x) S_m, where row i of the shift S has its one in column i + 1."""

    def shift(size):
        return np.roll(np.eye(size, dtype=np.int64), 1, axis=1)

    x, y = (
        np.kron(shift(ell), np.eye(m, dtype=np.int64)),
        np.kron(np.eye(ell, dtype=np.int64), shift(m)),
    )

    def matrix(poly):
        terms = [np.linalg.matrix_power(x, p) @ np.linalg.matrix_power(y, q) for p, q in poly]
        return sum(terms) % 2

    a, b = matrix(A), matrix(B)
    return np.hstack([a, b]), np.hstack([b.T, a.T])


@pytest.mark.parametrize("name", PUBLISHED)
def test_the_published_codes_are_the_papers(name):
    code = catalogue.get(name)
    ell, m, A, B = PAPER[(code.n, code.k, code.d)]
    assert (code.meta["l"], code.meta["m"]) == (ell, m)
    assert list(code.meta["A"]) == A and list(code.meta["B"]) == B
    # bb.py's x is the paper's x transposed, so the catalogue's code is the paper's with every
    # position (i, j) of the torus renamed (-i, -j), in both blocks and for the checks.
    i, j = np.divmod(np.arange(ell * m), m)
    there = ((-i) % ell) * m + (-j) % m
    both = np.concatenate([there, ell * m + there])
    hx, hz = paper_matrices(ell, m, A, B)
    assert (code.hx == hx[np.ix_(there, both)]).all()
    assert (code.hz == hz[np.ix_(there, both)]).all()


def test_the_360_polynomials_are_the_registered_studys():
    source = (EXAMPLES / "qec-open-distance" / "study.py").read_text()
    codes = next(
        ast.literal_eval(node.value)
        for node in ast.parse(source).body
        if isinstance(node, ast.Assign) and getattr(node.targets[0], "id", "") == "CODES"
    )
    for key in ("l", "m", "A", "B"):
        assert codes["360"][key] == catalogue.PUBLISHED_360[key]
    assert not any(e["n"] == 360 for e in json.loads(catalogue.PUBLISHED_JSON.read_text())["codes"])


@pytest.mark.parametrize("name", BICYCLE)
def test_the_bicycle_codes_are_the_repositorys(name):
    import distance

    code = catalogue.get(name)
    ell, m, A, B = (code.meta[key] for key in ("l", "m", "A", "B"))
    hx, hz = distance.check_matrices(A, B, ell, m)
    assert (code.hx == hx).all() and (code.hz == hz).all()
    assert distance.bb.k_linalg(A, B, ell, m) == code.k
    assert distance.bb.k_characters(A, B, ell, m) == code.k  # no ranks: the torus's characters
    kind, support = catalogue.witness(code)
    assert distance.verify_witness(A, B, ell, m, kind, support.tolist())["logical"]
    # the terms, as the published circuits name them: A1 A2 A3 then B1 B2 B3 for an X-type check
    lm = ell * m
    i, j = np.divmod(np.arange(lm), m)
    for t, (p, q) in enumerate(A):
        assert (code.meta["x_order"][:, t] == ((i - p) % ell) * m + (j - q) % m).all()
        assert (code.meta["z_order"][:, 3 + t] == lm + ((i + p) % ell) * m + (j + q) % m).all()
    for t, (p, q) in enumerate(B):
        assert (code.meta["x_order"][:, 3 + t] == lm + ((i - p) % ell) * m + (j - q) % m).all()
        assert (code.meta["z_order"][:, t] == ((i + p) % ell) * m + (j + q) % m).all()


def test_which_census_entries_are_taken():
    taken = {
        (240, 8, 18): "2x60-k8",
        (288, 8, 22): "3x48-k8",
        (294, 10, 20): "3x49-k10",
        (310, 10, 22): "5x31-k10",
        (336, 10, 22): "3x56-k10",
        (384, 12, 24): "4x48-k12",
    }
    frontier = json.loads(catalogue.FRONTIER_JSON.read_text())
    for (n, k, d), entry_id in taken.items():
        entry = catalogue.census_entry(n, k, d)
        code = catalogue.get(f"bicycle-{n}-{k}-{d}")
        assert entry["id"] == entry_id == code.meta["entry"] and entry["primary"]
        assert f"{code.meta['l']}x{code.meta['m']}" == entry["torus"]
        same = [e for e in frontier if (e["n"], e["k"], e["d"]) == (n, k, d)]
        assert entry["score"] == max(e["score"] for e in same) == pytest.approx(k * d * d / n, 1e-4)
        assert [e["id"] for e in same if e["primary"]][0] == entry_id
    # the rule had a choice to make: two tori that the census counts apart hold a [[240,8,18]]
    assert sum(e["primary"] for e in frontier if e["code"] == "[[240,8,18]]") == 2


def test_the_census_360_is_the_published_code_again():
    entry = catalogue.census_entry(360, 12, 24)
    assert (entry["id"], entry["l"], entry["m"]) == ("6x30-k12", 6, 30)
    hx, hz, _, _ = catalogue.bicycle_matrices(json.loads(entry["A"]), json.loads(entry["B"]), 6, 30)
    published = catalogue.get("bicycle-360-12-24")
    # Position (p, q) of the published 30 x 6 torus goes to (-q, p) of the census's 6 x 30 torus.
    # The published left block lands in the census's right block moved by (4, 0), the right block
    # in its left block moved by (0, 25); the Z-type checks move by both.
    p, q = np.divmod(np.arange(180), 6)

    def moved(by):
        return ((-q + by[0]) % 6) * 30 + (p + by[1]) % 30

    qubits = np.concatenate([180 + moved((4, 0)), moved((0, 25))])
    assert sorted(qubits.tolist()) == list(range(360))
    assert (hx[np.ix_(moved((0, 0)), qubits)] == published.hx).all()
    assert (hz[np.ix_(moved((4, 25)), qubits)] == published.hz).all()


def test_the_witness_file_holds_the_registered_studies_errors():
    stored = json.loads(catalogue.WITNESSES_JSON.read_text())["witnesses"]
    assert sorted(stored) == sorted(PUBLISHED + TWO_BLOCK)
    for name in PUBLISHED:  # `published` also asserts that the study's search ended at this d
        assert find_witnesses.published(catalogue.get(name))["support"] == stored[name]["support"]
    for name in PUBLISHED + TWO_BLOCK:
        assert stored[name]["kind"] == "Z" and len(stored[name]["support"]) == catalogue.get(name).d


# --- the two-block codes from the definition ----------------------------------------------------


@pytest.mark.parametrize("name", TWO_BLOCK)
def test_the_two_block_codes_from_the_definition(name):
    code = catalogue.get(name)
    group = two_block_module().surface_group(code.meta["shape"], code.meta["cells"])
    order, times = group.order, group.times
    assert 2 * order == code.n and code.meta["turns"] == order and not group.commutes()
    y = np.arange(order)

    def left(a):  # (L(a) u)(x) is the sum of u(y) over the y with g y = x, g a term of a
        out = np.zeros((order, order), dtype=np.uint8)
        for g in a:
            out[times[g, y], y] ^= 1
        return out

    def right(b):  # (R(b) v)(x) is the sum of v(y) over the y with y h = x, h a term of b
        out = np.zeros((order, order), dtype=np.uint8)
        for h in b:
            out[times[y, h], y] ^= 1
        return out

    a, b = left(code.meta["a"]), right(code.meta["b"])
    assert (code.hx == np.hstack([a, b])).all() and (code.hz == np.hstack([b.T, a.T])).all()
    lines = catalogue.SETTLED_JSONL.read_text().splitlines()
    settled = [json.loads(line) for line in lines if line.strip()]
    best = max(
        min(e["Z"]["d"], e["X"]["d"])
        for e in settled
        if e["group"] == code.meta["group"] and e["k"] == code.k and e["Z"]["d"] and e["X"]["d"]
    )
    assert best == code.d


# --- the surface codes against the module they come from ----------------------------------------


@pytest.mark.parametrize("name", SURFACE)
def test_the_surface_codes_are_the_surface_modules(name):
    sc, code = surface_module(), catalogue.get(name)
    meta = code.meta
    c = sc.surface(meta["shape"], meta["width"], meta["height"], meta["surface"])
    at_corner, round_cell = sc._rows(c)
    assert catalogue._whole(code.hx) == at_corner and catalogue._whole(code.hz) == round_cell
    assert (meta["x_checks"], meta["z_checks"]) == ("corners", "cells")
    assert (
        (meta["corners"], meta["cells"])
        == (c.corners, c.n_cells)
        == (
            code.hx.shape[0],
            code.hz.shape[0],
        )
    )
    assert c.corners - c.qubits + c.n_cells == 2 - code.k  # Euler's count: k = 2 - (V - E + F)
    # its own count of k from two trees and from ranks, and its own search over every loop: the
    # distance again, which for the 3,720 squares its table has only from six corners and cells
    assert sc.check(c) == code.k
    found = sc.code(c)
    assert (found.n, found.k, found.d) == (code.n, code.k, code.d)
    assert (found.along_sides, found.across_sides) == (meta["along_sides"], meta["across_sides"])
    assert catalogue.witness(code)[0] == ("Z" if found.along_sides == code.d else "X")
    if code.family == "hyperbolic":
        (row,) = [
            r
            for r in json.loads(catalogue.SURFACE_JSON.read_text())
            if (r["shape"], r["surface"], r["width"]) == (meta["shape"], meta["surface"], c.n_cells)
        ]
        assert (row["n"], row["k"], row["d"]) == (code.n, code.k, code.d)


@pytest.mark.parametrize("name", ["toric-4", "toric-6", "hyperbolic-30", "hyperbolic-hexagon-324"])
def test_the_orders_go_round_cells_and_corners(name):
    code = catalogue.get(name)
    x_order, z_order, x_sides = (code.meta[key] for key in ("x_order", "z_order", "x_sides"))
    corners, degree = x_order.shape
    cells, sides = z_order.shape
    assert x_sides.shape == (corners, degree, 2)
    for v in range(corners):
        assert len(set(x_order[v].tolist())) == degree
        for i in range(degree):
            cell, side = x_sides[v, i]
            here = z_order[cell, side]
            assert here == x_order[v, i]  # the side of that cell that starts at the corner
            assert (
                code.hx[v, here] and code.hx[v, z_order[cell, side - 1]]
            )  # the one before ends there
            # and the one before, in the next cell round, is the qubit just passed
            next_cell, next_side = x_sides[v, (i + 1) % degree]
            assert z_order[next_cell, next_side - 1] == here
    for c in range(cells):  # round a cell, each side ends where the next one starts
        for s in range(sides):
            ends = np.flatnonzero(
                code.hx[:, z_order[c, s]] & code.hx[:, z_order[c, (s + 1) % sides]]
            )
            assert ends.size >= 1


@pytest.mark.parametrize("side", [4, 6])
def test_the_torus_as_it_is_drawn(side):
    code = catalogue.get(f"toric-{side}")
    z_order, x_sides = code.meta["z_order"], code.meta["x_sides"]
    for row in range(side):
        for column in range(side):
            cell = row * side + column
            above = ((row - 1) % side) * side + column
            right = row * side + (column + 1) % side
            assert z_order[cell, 0] == z_order[above, 2]  # my top is the bottom of the cell above
            assert z_order[cell, 1] == z_order[right, 3]  # my right is the left of the next cell
    # round a corner the sides run 0, 3, 2, 1: to the right of it, above, to the left, below
    assert ((x_sides[:, :, 1] - np.roll(x_sides[:, :, 1], -1, axis=1)) % 4 == 1).all()


# --- the stored qubits' operators ----------------------------------------------------------------


@pytest.mark.parametrize("name", ["toric-4", "toric-8", "hyperbolic-30", "hyperbolic-330"])
def test_loops_and_elimination_give_the_same_operators(name):
    code = catalogue.get(name)
    by_trees, by_algebra = catalogue._by_trees(code), catalogue._by_algebra(code)
    catalogue.assert_logicals(code, *by_trees)
    catalogue.assert_logicals(code, *by_algebra)
    for checks, kind in ((code.hx, 0), (code.hz, 1)):
        base = catalogue.rank(checks)
        assert catalogue.rank(np.vstack([checks, by_trees[kind]])) == base + code.k
        both = np.vstack([checks, by_trees[kind], by_algebra[kind]])
        assert catalogue.rank(both) == base + code.k  # the same space once the checks are taken out


@pytest.mark.parametrize("name", ["toric-4", "bicycle-72-12-6", "two-block-240-4-16"])
def test_wrong_operators_are_refused(name):
    code = catalogue.get(name)
    lx, lz = (np.array(m) for m in catalogue.logicals(code))
    catalogue.assert_logicals(code, lx, lz)
    shifted = lx.copy()
    shifted[0] ^= code.hx[0]  # an X-type check added: the same stored qubit's operator, still right
    catalogue.assert_logicals(code, shifted, lz)
    wrong = {
        "paired the wrong way": (lx, lz[::-1]),
        "one is only a check": (np.vstack([code.hx[:1], lx[1:]]), lz),
        "one is the same as another": (np.vstack([lx[1:2], lx[1:]]), lz),
        "one is missing": (lx[1:], lz[1:]),
        "one is seen by a check": (lx, np.vstack([np.eye(1, code.n, dtype=np.uint8), lz[1:]])),
    }
    for why, (bad_x, bad_z) in wrong.items():
        try:
            catalogue.assert_logicals(code, bad_x, bad_z)
        except AssertionError:
            continue
        pytest.fail(f"accepted although {why}")


# --- errors, and that the checks can fail --------------------------------------------------------


@pytest.mark.parametrize("name", ["toric-4", "bicycle-72-12-6", "hyperbolic-30"])
def test_wrong_errors_are_refused(name):
    code = catalogue.get(name)
    kind, support = catalogue.witness(code)
    assert catalogue.assert_error(code, kind, support)
    with pytest.raises(AssertionError, match="a check sees"):
        catalogue.assert_error(code, kind, support[:-1])
    with pytest.raises(AssertionError, match="a check sees"):
        catalogue.assert_error(code, "Z", [0])
    with pytest.raises(AssertionError, match="changes nothing"):  # a check is no error at all
        catalogue.assert_error(code, "Z", np.flatnonzero(code.hz[0]))
    with pytest.raises(AssertionError, match="changes nothing"):
        catalogue.assert_error(code, "X", np.flatnonzero(code.hx[0]))
    with pytest.raises(AssertionError):
        catalogue.assert_error(code, kind, [*support, support[0]])


def test_check_fails_on_a_wrong_code():
    toric = catalogue.get("toric-4")
    catalogue.check(dataclasses.replace(toric))  # a copy passes
    with pytest.raises(AssertionError, match="weight 4, not 5"):  # a lighter error is found
        catalogue.check(dataclasses.replace(toric, d=5))
    with pytest.raises(AssertionError, match="no error of weight 3"):  # and none that light
        catalogue.check(dataclasses.replace(toric, d=3))
    with pytest.raises(AssertionError):
        catalogue.check(dataclasses.replace(toric, k=3))
    broken = np.array(toric.hz)
    broken[0, np.flatnonzero(broken[0])[0]] = 0
    with pytest.raises(AssertionError, match="disagree"):
        catalogue.check(dataclasses.replace(toric, hz=broken))
    gross = catalogue.get("bicycle-144-12-12")
    with pytest.raises(AssertionError, match="weight 12, not 10"):
        catalogue.check(dataclasses.replace(gross, d=10))


def lightest_error(code, kind, most):
    """The least number of flips of this kind, up to `most`, that no check sees and that change
    what is stored, by trying every set of qubits. None when there is none that small."""
    lx, lz = catalogue.logicals(code)
    seeing, others = (code.hx, lx) if kind == "Z" else (code.hz, lz)
    assert seeing.shape[0] <= 64 and others.shape[0] <= 64

    def marks(matrix):  # for each qubit, the rows it lies in, as bits of one number
        bits = np.uint64(1) << np.arange(matrix.shape[0], dtype=np.uint64)
        return (matrix.T.astype(np.uint64) * bits).sum(axis=1, dtype=np.uint64)

    seen, changed = marks(seeing), marks(others)
    for weight in range(1, most + 1):
        sets = np.array(list(itertools.combinations(range(code.n), weight)))
        unseen = np.bitwise_xor.reduce(seen[sets], axis=1) == 0
        if (unseen & (np.bitwise_xor.reduce(changed[sets], axis=1) != 0)).any():
            return weight
    return None


def test_nothing_lighter_exists_on_the_two_smallest_surface_codes():
    toric, hyperbolic = catalogue.get("toric-4"), catalogue.get("hyperbolic-30")
    assert lightest_error(toric, "Z", 4) == lightest_error(toric, "X", 4) == 4
    assert lightest_error(hyperbolic, "Z", 4) == 4
    assert lightest_error(hyperbolic, "X", 4) is None  # loops from cell to cell need 6 there


def test_light_errors_are_put_right_by_the_decoders_the_codes_are_for():
    """The matrices and operators mean what the catalogue says: flips of one kind are seen by the
    other kind's checks, and what is left after a correction is tested against the operators of
    the flips' own kind."""
    import pymatching
    from ldpc import BpOsdDecoder

    def left_over(code, decode_with, most):
        wrong = 0
        lx, lz = catalogue.logicals(code)
        for checks, others in ((code.hz, lz), (code.hx, lx)):  # X flips, then Z flips
            decode = decode_with(checks)
            for weight in range(1, most + 1):
                for qubits in itertools.combinations(range(code.n), weight):
                    error = np.zeros(code.n, dtype=np.uint8)
                    error[list(qubits)] = 1
                    left = error ^ decode(checks @ error % 2)
                    wrong += bool((checks @ left % 2).any() or (others @ left % 2).any())
        return wrong

    def matching(checks):
        return pymatching.Matching(checks).decode

    def bp_osd(checks):
        return BpOsdDecoder(
            checks, error_rate=0.01, bp_method="minimum_sum", max_iter=50, osd_method="OSD_0"
        ).decode

    # matching finds a lightest correction, so anything under half the distance must come right
    assert left_over(catalogue.get("toric-6"), matching, 2) == 0
    assert left_over(catalogue.get("hyperbolic-30"), matching, 1) == 0
    assert left_over(catalogue.get("bicycle-72-12-6"), bp_osd, 1) == 0
    assert left_over(catalogue.get("two-block-240-4-16"), bp_osd, 1) == 0


# --- the arithmetic -------------------------------------------------------------------------------


def test_rank_and_kernel_on_random_matrices():
    from ldpc import mod2

    rng = np.random.default_rng(3)
    for rows, columns, density in (
        (1, 1, 0.5),
        (12, 30, 0.2),
        (30, 12, 0.3),
        (40, 70, 0.05),
        (25, 25, 0.5),
    ):
        for _ in range(20):
            matrix = (rng.random((rows, columns)) < density).astype(np.uint8)
            found = catalogue.rank(matrix)
            assert found == mod2.rank(matrix)
            kernel = catalogue._rows(catalogue._kernel(matrix), columns)
            assert kernel.shape[0] == columns - found
            assert not ((matrix.astype(np.int64) @ kernel.T.astype(np.int64)) & 1).any()
            assert catalogue.rank(kernel) == kernel.shape[0]
            assert (catalogue._rows(catalogue._whole(matrix), columns) == matrix).all()
