"""The codes compared for efficiency, each built from its definition and checked.

    python examples/qec-efficiency/catalogue.py     # the table, with every check run on every code

Everything else in this directory takes its codes from here, so that a name means one thing: the
same qubits in the same order, the same checks, the same stored qubits.

    code = get("bicycle-144-12-12")   # a Code: hx, hz, k, d, where d comes from, and meta
    lx, lz = logicals(code)           # the stored qubits' X-type and Z-type operators, in pairs
    kind, qubits = witness(code)      # one undetected error of weight d that matters
    check(code)                       # every claim made about the code, tested from the definitions

**What a Code holds.** A column of `hx` or `hz` is a qubit. A row of `hx` is an X-type check: it
detects Z flips (phase flips) on an odd number of its qubits. A row of `hz` is a Z-type check and
detects X flips (bit flips). `k` is the number of stored qubits, n - rank hx - rank hz, counted
here from the ranks each time a code is loaded. `d` is the fewest qubits an undetected error that
changes what is stored must touch. It is not computed here: it is taken from the place `d_source`
names, and `check` tests only that an error of that weight exists, which shows that d is no larger.

**The four families.**

- *toric* and *hyperbolic*: the plain surface code on one of LatticeLife's closed surfaces, as
  examples/surface-codes/codes.py builds it. One qubit sits on every side of a cell. Every corner is
  an X-type check on the sides that meet there, and every cell a Z-type check on the sides round
  it. Qubits, corners and cells are numbered as that module's `surface` numbers them, so row i of
  `hx` is corner i and row j of `hz` is cell j.
- *bicycle*: the census's kind of code, from two polynomials A and B on the l x m torus, in the
  convention of examples/qec-bb/bb.py: H_X = [A | B] and H_Z = [B^T | A^T], the left block's qubits
  first, position (i, j) of a block at index i m + j. bb.py's x is the transpose of the x in
  Bravyi and others' paper, so a published code here is the paper's with every position (i, j)
  renamed (-i, -j): the same code, and the same terms meet the same checks (tested).
- *two-block*: the same kind of code over the turns of a closed hyperbolic surface, which do not
  commute, as examples/surface-two-block/twoblock.py builds it.

**What `meta` holds for a circuit.** `meta["x_order"]` and `meta["z_order"]` are whole-number
arrays with one row for each check of that kind, listing the check's qubits in an order that means
something:

- surface codes: `z_order[c][s]` is the qubit on side s of cell c, in the surface's own order of
  sides (clockwise as LatticeLife draws a cell; on a sheet of squares side 0 is the top, 1 the
  right, 2 the bottom, 3 the left). `x_order[v]` goes round corner v the other way, from cell to
  cell, and `x_sides[v][i]` is the (cell, side) whose side that qubit is: the side of that cell
  that starts at the corner. `x_checks` and `z_checks` say that the X-type checks are the corners
  and the Z-type checks the cells. `along_sides` is the shortest loop along the sides that changes
  what is stored (Z flips) and `across_sides` the shortest from cell to cell (X flips): on a
  hyperbolic surface the two can differ, and d is the smaller.
- bicycle and two-block codes: `x_order[r]` is the qubit each term reaches from check r, the three
  terms of A (or a) in the left block and then the three of B (or b) in the right, in the order the
  source writes the terms. `z_order[r]` is the three terms of B in the left block and then the
  three of A in the right. These are the six neighbours A1 A2 A3 B1 B2 B3 that the published
  circuits for these codes are written in.

**What is checked.** Loading a code asserts that every X-type check agrees with every Z-type check
(hx hz^T = 0 over the two-element field), that the ordered lists in `meta` rebuild the two
matrices, and that n, k (from the ranks) and d (from the source) are the ones this file states.
`logicals` asserts on every new answer that it is a full set of correctly paired operators.
`check` does all of that again and tests the witness. None of these tests trusts how the thing it
tests was made: each is a product of matrices or a rank. They are assert statements, so this file
refuses to load under `python -O`, which would strip them.
"""

from __future__ import annotations

import functools
import importlib.util
import json
import sys
import time
from collections import deque
from dataclasses import dataclass, field
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
EXAMPLES = HERE.parent
PUBLISHED_JSON = EXAMPLES / "qec-bb" / "codes.json"
FRONTIER_JSON = EXAMPLES / "qec-census-4" / "dashboards" / "data" / "frontier.json"
SURFACE_PY = EXAMPLES / "surface-codes" / "codes.py"
SURFACE_JSON = EXAMPLES / "surface-codes" / "codes.json"
TWO_BLOCK_PY = EXAMPLES / "surface-two-block" / "twoblock.py"
SETTLED_JSONL = EXAMPLES / "surface-two-block" / "settled.jsonl"
WITNESSES_JSON = HERE / "witnesses.json"

FAMILIES = ("toric", "hyperbolic", "bicycle", "two-block")

if not __debug__:
    raise RuntimeError("the catalogue's checks are assert statements: do not run it with python -O")

# --- what the catalogue holds ---------------------------------------------------------------------

TORIC = (4, 6, 8, 10, 12, 16, 20)  # L: L x L squares on the torus, [[2 L^2, 2, L]]
# (shape, cells, n, k, d) of each closed hyperbolic surface.
HYPERBOLIC = (
    ("square", 30, 60, 8, 4),
    ("square", 90, 180, 20, 5),
    ("square", 330, 660, 68, 8),
    ("square", 900, 1800, 182, 10),
    ("square", 3720, 7440, 746, 12),
    ("hexagon", 324, 972, 164, 8),
)
# (n, k, d) of the published bicycle codes, and of the census's own.
PUBLISHED = ((72, 12, 6), (90, 8, 10), (108, 8, 10), (144, 12, 12), (288, 12, 18), (360, 12, 24))
CENSUS = ((240, 8, 18), (288, 8, 22), (294, 10, 20), (310, 10, 22), (336, 10, 22), (384, 12, 24))
# (shape, cells, n, k, d) of the two-block codes: the group is the surface's turns.
TWO_BLOCK = (
    ("hexagon", 32, 384, 14, 16),
    ("triangle", 56, 336, 10, 14),
    ("square", 30, 240, 4, 16),
)
# Bravyi and others' [[360,12,<=24]] is missing from qec-bb/codes.json. These are its polynomials
# as examples/qec-open-distance/study.py has them (the paper's Table 3), and that registered study
# is where d = 24 comes from. The census's own [[360,12,24]], on the 6 x 30 torus, is this code
# again: sending position (p, q) of the 30 x 6 torus to (-q, p) of the 6 x 30 one, with the two
# blocks exchanged and each moved along, carries one onto the other (tested).
PUBLISHED_360 = {
    "l": 30,
    "m": 6,
    "A": [[9, 0], [0, 1], [0, 2]],
    "B": [[0, 3], [25, 0], [26, 0]],
    "source": "Bravyi et al., Nature 627, 778 (2024), arXiv:2308.07915, as d <= 24; d = 24 by "
    "this repository's registered study examples/qec-open-distance (H1)",
}


@dataclass(frozen=True, eq=False)
class Code:
    """One code. Two Codes are equal only when they are the same object, so a Code can be a key."""

    name: str  # e.g. "bicycle-144-12-12", "toric-12", "hyperbolic-900"
    family: str  # one of FAMILIES
    hx: np.ndarray = field(repr=False)  # (checks, n) uint8, the X-type checks (they detect Z flips)
    hz: np.ndarray = field(repr=False)  # (checks, n) uint8, the Z-type checks (they detect X flips)
    k: int  # stored qubits, from the ranks
    d: int | None  # distance where exactly known
    d_source: str  # where d comes from
    meta: dict = field(repr=False)  # family-specific: the module docstring says what

    @property
    def n(self) -> int:
        return self.hx.shape[1]


# --- arithmetic over the two-element field --------------------------------------------------------


def _whole(matrix: np.ndarray) -> list[int]:
    """Each row as a whole number, bit q for column q, so that adding two rows is one XOR."""
    packed = np.packbits(np.asarray(matrix, dtype=np.uint8), axis=1, bitorder="little")
    return [int.from_bytes(row.tobytes(), "little") for row in packed]


def _rows(numbers: list[int], n: int) -> np.ndarray:
    """The other way: whole numbers back to rows of n zeros and ones."""
    out = np.zeros((len(numbers), n), dtype=np.uint8)
    for i, number in enumerate(numbers):
        packed = np.frombuffer(number.to_bytes((n + 7) // 8, "little"), dtype=np.uint8)
        out[i] = np.unpackbits(packed, bitorder="little")[:n]
    return out


def _add(lead: dict[int, int], row: int) -> bool:
    """Reduce a row against those kept by their leading bit, and keep what is left of it. True
    when something was left: the row was not a sum of the rows kept before."""
    while row:
        top = row.bit_length() - 1
        if top not in lead:
            lead[top] = row
            return True
        row ^= lead[top]
    return False


def rank(matrix: np.ndarray) -> int:
    """The rank of a matrix of zeros and ones over the two-element field."""
    lead: dict[int, int] = {}
    return sum(_add(lead, row) for row in _whole(matrix))


def _kernel(matrix: np.ndarray) -> list[int]:
    """A basis of the vectors that every row of the matrix meets evenly. Each column is carried
    with the set of columns that made it; a column reduced to nothing gives a set that sums to
    nothing, which is such a vector, and there are n - rank of them."""
    lead: dict[int, tuple[int, int]] = {}
    basis = []
    for q, column in enumerate(_whole(np.asarray(matrix).T)):
        made = 1 << q
        while column:
            top = column.bit_length() - 1
            if top not in lead:
                lead[top] = (column, made)
                break
            column, made = column ^ lead[top][0], made ^ lead[top][1]
        else:
            basis.append(made)
    return basis


def _shared(a: np.ndarray, b: np.ndarray):
    """a b^T as a sparse matrix of counts: how many qubits row i of a shares with row j of b."""
    from scipy import sparse

    a, b = (sparse.csr_matrix(np.asarray(m)).astype(np.int32) for m in (a, b))
    return a @ b.T


def _all_even(a: np.ndarray, b: np.ndarray) -> bool:
    """Whether every row of a shares an even number of qubits with every row of b."""
    return not (_shared(a, b).data & 1).any()


def _from_orders(order: np.ndarray, n: int) -> np.ndarray:
    """The matrix whose row r has a one at each qubit listed in order[r]. A qubit listed twice
    cancels, as a repeated term of a polynomial does."""
    out = np.zeros((order.shape[0], n), dtype=np.uint8)
    np.bitwise_xor.at(out, (np.arange(order.shape[0])[:, None], order), 1)
    return out


def _frozen(array: np.ndarray) -> np.ndarray:
    array = np.ascontiguousarray(array)
    array.setflags(write=False)
    return array


def _module(name: str, path: Path):
    """Another example's module, loaded from its file under a name of its own: the examples are
    not a package, and two of them are called codes.py."""
    if name not in sys.modules:
        spec = importlib.util.spec_from_file_location(name, path)
        module = importlib.util.module_from_spec(spec)
        sys.modules[name] = module
        try:
            spec.loader.exec_module(module)
        except BaseException:
            del sys.modules[name]
            raise
    return sys.modules[name]


# --- the surface codes ----------------------------------------------------------------------------


def _surface_code(shape: str, width: int, height: int, surface: str):
    """(hx, hz, meta) of the surface code on a closed two-sided surface of LatticeLife."""
    from latticelife.core.surfaces import corner_labels, join

    complex_ = _module("qec_efficiency_surface_codes", SURFACE_PY).surface(
        shape, width, height, surface
    )
    gluing = join(shape, width, height, surface)
    n_cells, sides = gluing.across.shape
    across = np.asarray(gluing.across, dtype=np.int64)
    back = np.asarray(gluing.back, dtype=np.int64)
    assert (across >= 0).all() and not np.asarray(gluing.mirrored).any(), "not closed and two-sided"

    # The incidence: each side's two corners and two cells, from surface-codes.
    n = complex_.qubits
    ends, cells = np.array(complex_.ends), np.array(complex_.cells)
    hx = np.zeros((complex_.corners, n), dtype=np.uint8)
    hz = np.zeros((n_cells, n), dtype=np.uint8)
    for matrix, pairs in ((hx, ends), (hz, cells)):
        for one in (0, 1):  # one end at a time, so a side with both ends in one place cancels
            matrix[pairs[:, one], np.arange(n)] ^= 1

    # The same numbering again, kept by (cell, side) this time: `qubit` is the side's qubit, and
    # `corner` the corner the side starts at. surface-codes numbers a side by the smaller of its
    # two (cell, side) names, and a corner by the smallest (cell, corner) that meets there.
    own = np.arange(n_cells * sides).reshape(n_cells, sides)
    names = np.minimum(own, across * sides + back).reshape(-1)
    qubit = np.unique(names, return_inverse=True)[1].reshape(n_cells, sides)
    firsts, corner = np.unique(np.asarray(corner_labels(gluing)).reshape(-1), return_inverse=True)
    corner = corner.reshape(n_cells, sides)

    # Round each corner. Side s of cell c starts at corner s of c. Over that side lies the cell
    # across[c, s], which has it as its side back[c, s], run the other way: so the corner is where
    # that cell's next side starts. Going on like this comes back to the start.
    start_cell, start_side = np.divmod(firsts, sides)
    c, s = start_cell, start_side
    x_order, x_sides = [], []
    while True:
        assert (corner[c, s] == np.arange(firsts.size)).all()
        x_order.append(qubit[c, s])
        x_sides.append(np.stack([c, s], axis=1))
        c, s = across[c, s], (back[c, s] + 1) % sides
        home = (c == start_cell) & (s == start_side)
        if home.all():
            break
        assert not home.any() and len(x_order) < 64, "corners with different numbers of cells"
    x_order, z_order = np.stack(x_order, axis=1), qubit

    # The ordered lists are the checks: no side is lost, none counted twice.
    assert (_from_orders(x_order, n) == hx).all() and (_from_orders(z_order, n) == hz).all()
    assert (hx.sum(axis=1) == x_order.shape[1]).all() and (hz.sum(axis=1) == sides).all()
    meta = {
        "shape": shape,
        "surface": surface,
        "width": width,
        "height": height,
        "cells": n_cells,
        "corners": complex_.corners,
        "x_checks": "corners",
        "z_checks": "cells",
        "x_order": _frozen(x_order),
        "z_order": _frozen(z_order),
        "x_sides": _frozen(np.stack(x_sides, axis=1)),
    }
    return hx, hz, meta


def _build_toric(side: int):
    hx, hz, meta = _surface_code("square", side, side, "torus")
    source = f"the toric code: the shortest loop round a {side} x {side} torus has {side} sides"
    return hx, hz, side, source, {**meta, "along_sides": side, "across_sides": side}


def _build_hyperbolic(shape: str, cells: int):
    hx, hz, meta = _surface_code(shape, cells, 1, "closed-hyperbolic")
    rows = [
        row
        for row in json.loads(SURFACE_JSON.read_text())
        if (row["shape"], row["surface"], row["width"]) == (shape, "closed-hyperbolic", cells)
    ]
    assert len(rows) == 1, f"{len(rows)} rows for {cells} {shape}s in {SURFACE_JSON.name}"
    row = rows[0]
    assert row["n"] == hx.shape[1], (row["n"], hx.shape[1])
    how = (
        "every loop looked at"
        if row["every_loop"]
        else "only loops through six corners and six cells looked at there; every loop, in "
        "tests/test_qec_efficiency_catalogue.py, gives the same"
    )
    source = (
        f"examples/surface-codes/codes.json: the shortest loop that is not the rim of a patch "
        f"({row['along_sides']} along the sides, {row['across_sides']} from cell to cell; {how})"
    )
    lengths = {key: row[key] for key in ("along_sides", "across_sides")}
    return hx, hz, row["d"], source, {**meta, **lengths}


# --- the bicycle codes ----------------------------------------------------------------------------


def _reached(poly, ell: int, m: int, sign: int) -> np.ndarray:
    """For each position (i, j) of the l x m torus, numbered i m + j, the positions
    (i - sign p, j - sign q) of the terms x^p y^q, one column for each term."""
    i, j = np.divmod(np.arange(ell * m), m)
    return np.stack([((i - sign * p) % ell) * m + (j - sign * q) % m for p, q in poly], axis=1)


def bicycle_matrices(
    A, B, ell: int, m: int
) -> tuple[np.ndarray, np.ndarray, np.ndarray, np.ndarray]:
    """(hx, hz, x_order, z_order) of the bicycle code of A and B on the l x m torus, in bb.py's
    convention: row (i, j) of multiplication by x^p y^q has its one at (i - p, j - q), and of its
    transpose at (i + p, j + q)."""
    lm = ell * m
    x_order = np.hstack([_reached(A, ell, m, 1), lm + _reached(B, ell, m, 1)])
    z_order = np.hstack([_reached(B, ell, m, -1), lm + _reached(A, ell, m, -1)])
    return _from_orders(x_order, 2 * lm), _from_orders(z_order, 2 * lm), x_order, z_order


def _bicycle(entry: dict, d: int, source: str, more: dict):
    ell, m = entry["l"], entry["m"]
    A, B = (tuple((int(p), int(q)) for p, q in entry[key]) for key in ("A", "B"))
    hx, hz, x_order, z_order = bicycle_matrices(A, B, ell, m)
    meta = {
        "l": ell,
        "m": m,
        "A": A,
        "B": B,
        "x_order": _frozen(x_order),
        "z_order": _frozen(z_order),
        **more,
    }
    return hx, hz, d, source, meta


def _build_published(n: int, k: int, d: int):
    if (n, k, d) == (360, 12, 24):
        entry = PUBLISHED_360
    else:
        entries = [
            e
            for e in json.loads(PUBLISHED_JSON.read_text())["codes"]
            if (e["n"], e["k"], e["d"]) == (n, k, d) and "A" in e
        ]
        assert len(entries) == 1, f"{len(entries)} published codes [[{n},{k},{d}]]"
        entry = entries[0]
    source = f"published: {entry['source']}"
    if entry is not PUBLISHED_360:
        source += "; examples/qec-distance's registered exhaustive search gave the same"
    return _bicycle(entry, d, source, {"from": "published"})


def census_entry(n: int, k: int, d: int) -> dict:
    """The census's entry for [[n, k, d]] in its frontier file. Several tori can hold a code with
    the same three numbers, and so the same score k d^2 / n. Of those with the highest score this
    takes the first, in the file's order, on a torus the census counts once (`primary`: tori whose
    shifts form the same group carry the same codes, and it marks one of each)."""
    entries = [
        e
        for e in json.loads(FRONTIER_JSON.read_text())
        if (e["n"], e["k"], e["d"]) == (n, k, d) and e["settled"] and e["A"]
    ]
    assert entries, f"no settled [[{n},{k},{d}]] in {FRONTIER_JSON.name}"
    best = max(e["score"] for e in entries)
    entries = [e for e in entries if e["score"] == best]
    return ([e for e in entries if e["primary"]] or entries)[0]


def _build_census(n: int, k: int, d: int):
    entry = census_entry(n, k, d)
    source = (
        f"the census (frontier.json, entry {entry['id']}): settled by {entry['settled_by']}; "
        f"its tier of checking there: {entry['tier']}"
    )
    more = {
        "from": "census",
        "entry": entry["id"],
        "witness": tuple(json.loads(entry["witness"])) if entry["witness"] else None,
    }
    polynomials = {"l": entry["l"], "m": entry["m"]}
    polynomials.update({key: json.loads(entry[key]) for key in ("A", "B")})
    return _bicycle(polynomials, entry["d"], source, more)


# --- the two-block codes --------------------------------------------------------------------------


def _build_two_block(shape: str, cells: int, k: int, d: int):
    two_block = _module("qec_efficiency_two_block", TWO_BLOCK_PY)
    name = f"{cells} {shape}s"
    lines = [json.loads(line) for line in SETTLED_JSONL.read_text().splitlines() if line.strip()]
    settled = [
        e
        for e in lines
        if e["group"] == name
        and e["k"] == k
        and all(e[kind]["status"] == "exact" and e[kind]["d"] == d for kind in "ZX")
    ]
    assert len(settled) == 1, f"{len(settled)} settled codes storing {k} at distance {d} on {name}"
    a, b = settled[0]["a"], settled[0]["b"]
    group = two_block.surface_group(shape, cells)
    assert group.name == name
    built = two_block.code(group, a, b)
    hx, hz = _rows(built.hx, built.n), _rows(built.hz, built.n)

    # The same checks term by term, straight from the group's table (twoblock.py's formula).
    order, times, inverse = group.order, group.times, group.inverse
    x = np.arange(order)
    x_order = np.stack(
        [times[inverse[g], x] for g in a] + [order + times[x, inverse[h]] for h in b], axis=1
    )
    z_order = np.stack([times[x, h] for h in b] + [order + times[g, x] for g in a], axis=1)
    assert (_from_orders(x_order, built.n) == hx).all()
    assert (_from_orders(z_order, built.n) == hz).all()
    meta = {
        "group": name,
        "shape": shape,
        "cells": cells,
        "turns": order,
        "a": tuple(a),
        "b": tuple(b),
        "x_order": _frozen(x_order),
        "z_order": _frozen(z_order),
    }
    source = (
        "examples/surface-two-block/settled.jsonl: exact for both kinds of error, by an "
        "exhaustive search from every qubit (examples/qec-distance/search.c)"
    )
    return hx, hz, d, source, meta


# --- the catalogue --------------------------------------------------------------------------------


def _entries() -> dict[str, tuple]:
    """name: (family, the stated (n, k, d), the builder, its arguments). Nothing is built yet."""
    out: dict[str, tuple] = {}
    for side in TORIC:
        out[f"toric-{side}"] = ("toric", (2 * side * side, 2, side), _build_toric, (side,))
    for shape, cells, n, k, d in HYPERBOLIC:
        name = f"hyperbolic-{cells}" if shape == "square" else f"hyperbolic-{shape}-{cells}"
        out[name] = ("hyperbolic", (n, k, d), _build_hyperbolic, (shape, cells))
    for builder, codes in ((_build_published, PUBLISHED), (_build_census, CENSUS)):
        for n, k, d in codes:
            out[f"bicycle-{n}-{k}-{d}"] = ("bicycle", (n, k, d), builder, (n, k, d))
    for shape, cells, n, k, d in TWO_BLOCK:
        out[f"two-block-{n}-{k}-{d}"] = ("two-block", (n, k, d), _build_two_block,
                                         (shape, cells, k, d))  # fmt: skip
    return out


ENTRIES = _entries()


def names() -> list[str]:
    """Every code's name, the surface codes first and each family smallest first."""
    return list(ENTRIES)


@functools.cache
def get(name: str) -> Code:
    """The code of that name, built on first use and kept. Its arrays cannot be written to."""
    if name not in ENTRIES:
        raise KeyError(f"no code called {name!r}: names() lists them")
    family, stated, builder, arguments = ENTRIES[name]
    hx, hz, d, d_source, meta = builder(*arguments)
    assert hx.shape[1] == hz.shape[1] and hx.dtype == hz.dtype == np.uint8
    assert _all_even(hx, hz), f"{name}: an X-type check and a Z-type check disagree"
    n = hx.shape[1]
    k = n - rank(hx) - rank(hz)
    assert (n, k, d) == stated, f"{name}: built [[{n},{k},{d}]], stated {list(stated)}"
    return Code(name, family, _frozen(hx), _frozen(hz), k, d, d_source, meta)


# --- the stored qubits' operators -----------------------------------------------------------------


def _independent(vectors: list[int], modulo: list[int]) -> list[int]:
    """Those of the vectors that are no sum of the rows of `modulo` and of the vectors before."""
    lead: dict[int, int] = {}
    for row in modulo:
        _add(lead, row)
    return [v for v in vectors if _add(lead, v)]


def _odd(a: int, b: int) -> bool:
    return (a & b).bit_count() & 1 == 1


def _paired(xs: list[int], zs: list[int]) -> tuple[list[int], list[int]]:
    """The same two spaces with new bases in which the i-th of one meets the j-th of the other
    oddly exactly when i = j. Take the first x and a z that meets it oddly; add x to every other
    x that meets z oddly, and z to every other z that meets x oddly; set the pair aside. What is
    left meets neither of the pair oddly, and adding its members to each other keeps that."""
    xs, zs, out_x, out_z = list(xs), list(zs), [], []
    while xs:
        x = xs.pop(0)
        partner = next((j for j, z in enumerate(zs) if _odd(x, z)), None)
        assert partner is not None, "an X-type operator that no Z-type operator answers"
        z = zs.pop(partner)
        xs = [u ^ x if _odd(u, z) else u for u in xs]
        zs = [w ^ z if _odd(w, x) else w for w in zs]
        out_x.append(x)
        out_z.append(z)
    assert not zs
    return out_x, out_z


def _by_algebra(code: Code) -> tuple[np.ndarray, np.ndarray]:
    """Any code's operators by elimination. X-type: the vectors no Z-type check sees, less the
    sums of X-type checks. Z-type: the same with the two kinds exchanged. Then paired."""
    xs = _independent(_kernel(code.hz), _whole(code.hx))
    zs = _independent(_kernel(code.hx), _whole(code.hz))
    xs, zs = _paired(xs, zs)
    return _rows(xs, code.n), _rows(zs, code.n)


def _ends(checks: np.ndarray) -> np.ndarray:
    """(n, 2): the two checks each qubit lies in, for a matrix where every qubit lies in two."""
    qubit, check = np.nonzero(checks.T)
    assert (np.bincount(qubit, minlength=checks.shape[1]) == 2).all()
    return check.reshape(-1, 2)


def _tree(nodes: int, links: np.ndarray, allowed) -> tuple[list[int], list[bool]]:
    """A spanning tree from node 0, by shortest paths over the allowed links: (the link each node
    was reached by, -1 for node 0; whether the tree uses each link)."""
    beside: list[list[tuple[int, int]]] = [[] for _ in range(nodes)]
    for e, (a, b) in enumerate(links.tolist()):
        if allowed[e]:
            beside[a].append((b, e))
            beside[b].append((a, e))
    via, seen, used = [-1] * nodes, [False] * nodes, [False] * len(links)
    seen[0] = True
    queue = deque([0])
    while queue:
        a = queue.popleft()
        for b, e in beside[a]:
            if not seen[b]:
                seen[b], via[b], used[e] = True, e, True
                queue.append(b)
    assert all(seen), "in more than one piece"
    return via, used


def _closed(link: int, links: list[list[int]], via: list[int]) -> set[int]:
    """The closed path a link makes with a tree: the link, and the tree's paths from its two ends
    back to node 0. Where the two paths run together they cancel."""
    on = {link}
    for node in links[link]:
        while via[node] >= 0:
            step = via[node]
            on ^= {step}
            a, b = links[step]
            node = a if b == node else b
    return on


def _by_trees(code: Code) -> tuple[np.ndarray, np.ndarray]:
    """A surface code's operators as short loops, k of each kind, already in pairs.

    Take a spanning tree along the sides, and then a spanning tree from cell to cell that crosses
    none of the first tree's sides. The sides in neither tree number k. Each closes one loop along
    the sides with the first tree, which no corner's check sees: a Z-type operator. It closes one
    loop from cell to cell with the second tree, which no cell's check sees: an X-type operator.
    The two trees share no side, so the i-th loop of one kind and the j-th of the other share
    exactly the left-over side when i = j and nothing otherwise.

    Elimination would give operators too, but on thousands of qubits each would touch thousands
    of them. These touch a few dozen, which keeps a simulation's record of what each error
    changes small."""
    n = code.n
    ends, cells = _ends(code.hx), _ends(code.hz)
    via, along = _tree(code.hx.shape[0], ends, [True] * n)
    via_cells, across = _tree(code.hz.shape[0], cells, [not used for used in along])
    left = [q for q in range(n) if not along[q] and not across[q]]
    lx = np.zeros((len(left), n), dtype=np.uint8)
    lz = np.zeros((len(left), n), dtype=np.uint8)
    ends, cells = ends.tolist(), cells.tolist()
    for i, q in enumerate(left):
        lz[i, sorted(_closed(q, ends, via))] = 1
        lx[i, sorted(_closed(q, cells, via_cells))] = 1
    return lx, lz


def assert_logicals(code: Code, lx: np.ndarray, lz: np.ndarray) -> None:
    """That lx and lz are a full set of the code's stored-qubit operators, correctly paired.

    Tested: no Z-type check sees a row of lx, no X-type check sees a row of lz, and row i of lx
    meets row j of lz oddly exactly when i = j. That is enough. A sum of rows of lz that was a sum
    of Z-type checks would meet every row of lx evenly, since no Z-type check sees those; but it
    meets oddly each row of lx whose partner is in the sum. So the k rows of lz are independent
    even after the Z-type checks are taken out, and that space has exactly k = n - rank hx -
    rank hz dimensions: they are all of it. The same holds for lx."""
    assert lx.shape == lz.shape == (code.k, code.n), (lx.shape, lz.shape, code.k, code.n)
    assert _all_even(code.hz, lx), "a Z-type check sees an X-type operator"
    assert _all_even(code.hx, lz), "an X-type check sees a Z-type operator"
    pairing = _shared(lx, lz).toarray() & 1
    assert (pairing == np.eye(code.k, dtype=pairing.dtype)).all(), "operators wrongly paired"


@functools.cache
def logicals(code: Code) -> tuple[np.ndarray, np.ndarray]:
    """(lx, lz), k x n uint8 each: the X-type and Z-type operators of the k stored qubits. Row i
    of lx and row j of lz share an odd number of qubits exactly when i = j (they anticommute), and
    no check sees either. An X flip pattern e that no check sees changes stored qubit i exactly
    when it meets row i of lz oddly, and a Z flip pattern when it meets row i of lx oddly."""
    lx, lz = _by_trees(code) if code.family in ("toric", "hyperbolic") else _by_algebra(code)
    assert_logicals(code, lx, lz)
    return _frozen(lx), _frozen(lz)


# --- an undetected error of weight d --------------------------------------------------------------


def _short_loop(nodes: int, links: np.ndarray, marks: list[int], most: int) -> list[int] | None:
    """A closed path of at most `most` links that is not a sum of the other kind's checks, or None.

    `marks[e]` has bit i set when link e lies on the i-th operator of the other kind, so a closed
    path counts exactly when the marks along it do not cancel. From each node in turn, shortest
    paths are grown; a link between two nodes already reached closes a path made of it and their
    two shortest paths, and the marks from the root to each node are carried along."""
    beside: list[list[tuple[int, int]]] = [[] for _ in range(nodes)]
    links = links.tolist()
    for e, (a, b) in enumerate(links):
        beside[a].append((b, e))
        beside[b].append((a, e))
    for root in range(nodes):
        far, sign, via = [-1] * nodes, [0] * nodes, [-1] * nodes
        far[root] = 0
        queue = deque([root])
        while queue:
            a = queue.popleft()
            if 2 * far[a] > most:
                break  # every closed path still to come has more than `most` links
            for b, e in beside[a]:
                if far[b] < 0:
                    far[b], sign[b], via[b] = far[a] + 1, sign[a] ^ marks[e], e
                    queue.append(b)
                elif e != via[a] and sign[a] ^ sign[b] ^ marks[e] and far[a] + far[b] < most:
                    return sorted(_closed(e, links, via))
    return None


@functools.cache
def _witnesses() -> dict:
    return json.loads(WITNESSES_JSON.read_text())["witnesses"]


@functools.cache
def witness(code: Code) -> tuple[str, np.ndarray] | None:
    """One undetected error of weight d that changes what is stored: (its kind, its qubits), or
    None when the catalogue has none to show. Kind "Z" is a pattern of Z flips, which no X-type
    check sees and which is no product of Z-type checks; kind "X" the same with the kinds
    exchanged. It shows that the distance is at most d, and nothing more.

    For a surface code it is a shortest loop, found here. For the census's codes it is the one the
    census recorded, a pattern of Z flips. For the published and the two-block codes it is in
    witnesses.json, which find_witnesses.py makes. Wherever it comes from, `check` tests it from
    the definition (`assert_error`)."""
    if code.d is None:
        return None
    if code.family in ("toric", "hyperbolic"):
        lx, lz = logicals(code)
        for kind, checks, others in (("Z", code.hx, lx), ("X", code.hz, lz)):
            marks = [0] * code.n
            for i, row in enumerate(others):
                for q in np.flatnonzero(row).tolist():
                    marks[q] |= 1 << i
            loop = _short_loop(checks.shape[0], _ends(checks), marks, code.d)
            if loop is not None:
                return kind, _frozen(np.array(loop, dtype=np.int64))
        return None
    if code.meta.get("witness"):
        kind, support = "Z", code.meta["witness"]
    elif WITNESSES_JSON.exists() and code.name in _witnesses():
        kind, support = (_witnesses()[code.name][key] for key in ("kind", "support"))
    else:
        return None
    return kind, _frozen(np.array(sorted(support), dtype=np.int64))


def assert_error(code: Code, kind: str, qubits) -> list[int]:
    """That flips of this kind on these qubits are an error no check sees which changes what is
    stored; returns the stored qubits it changes.

    Tested: no check of the other kind (the kind that detects these flips) meets the qubits
    oddly, and some stored qubit's operator of the other kind does. No check of the error's own
    kind sees that operator, so a product of such checks would meet it evenly: the error is not
    one, and it changes that stored qubit."""
    assert kind in ("Z", "X"), kind
    qubits = [int(q) for q in qubits]
    assert len(set(qubits)) == len(qubits) and all(0 <= q < code.n for q in qubits)
    lx, lz = logicals(code)
    seeing, others = (code.hx, lx) if kind == "Z" else (code.hz, lz)
    assert not (seeing[:, qubits].sum(axis=1, dtype=np.int64) & 1).any(), "a check sees the error"
    changed = np.flatnonzero(others[:, qubits].sum(axis=1, dtype=np.int64) & 1).tolist()
    assert changed, "the error changes nothing stored"
    return changed


# --- every claim, tested --------------------------------------------------------------------------


def check(code: Code) -> dict:
    """Test everything the catalogue says about a code, from the definitions, and return what was
    found. Raises AssertionError at the first thing that is not so.

    - Every X-type check agrees with every Z-type check: hx hz^T = 0.
    - k is n - rank hx - rank hz, the ranks counted again here.
    - `logicals(code)` is a full set of correctly paired operators (`assert_logicals`).
    - Where d is stated, `witness(code)` is an error on exactly d qubits that no check sees and
      that changes what is stored (`assert_error`). So the distance is at most d. That it is no
      less rests on d_source."""
    n = code.n
    assert code.hx.shape[1] == code.hz.shape[1] == n
    assert _all_even(code.hx, code.hz), "an X-type check and a Z-type check disagree"
    rank_x, rank_z = rank(code.hx), rank(code.hz)
    assert code.k == n - rank_x - rank_z, (code.k, n, rank_x, rank_z)
    lx, lz = logicals(code)
    assert_logicals(code, lx, lz)
    found = {
        "name": code.name,
        "n": n,
        "k": code.k,
        "d": code.d,
        "x_checks": code.hx.shape[0],
        "z_checks": code.hz.shape[0],
        "rank_x": rank_x,
        "rank_z": rank_z,
        "heaviest_operator": int(max(lx.sum(axis=1).max(), lz.sum(axis=1).max())),
        "witness": None,
    }
    if code.d is not None:
        shown = witness(code)
        assert shown is not None, f"{code.name}: no error of weight {code.d} to show"
        kind, support = shown
        assert len(support) == code.d, f"{code.name}: weight {len(support)}, not {code.d}"
        changed = assert_error(code, kind, support)
        found["witness"] = {"kind": kind, "weight": len(support), "changes": changed}
    return found


def main() -> None:
    print(
        f"{'name':24s} {'family':10s} {'[[n, k, d]]':17s} {'checks':>11s} {'weights':>7s} "
        f"{'n/k':>6s} {'(n+checks)/k':>12s}  {'error shown':13s} {'seconds':>7s}"
    )
    for name in names():
        began = time.time()
        code = get(name)
        found = check(code)
        checks = found["x_checks"] + found["z_checks"]
        weights = f"{int(code.hx.sum(axis=1).max())},{int(code.hz.sum(axis=1).max())}"
        shown = found["witness"]
        print(
            f"{name:24s} {code.family:10s} {f'[[{code.n}, {code.k}, {code.d}]]':17s} "
            f"{found['x_checks']:5d}+{found['z_checks']:<5d} {weights:>7s} "
            f"{code.n / code.k:6.1f} {(code.n + checks) / code.k:12.1f}  "
            f"{shown['kind'] + ', weight ' + str(shown['weight']):13s} {time.time() - began:7.1f}",
            flush=True,
        )
    print("\nEvery check passed. Where each distance comes from:")
    for name in names():
        print(f"  {name}: {get(name).d_source}")


if __name__ == "__main__":
    sys.exit(main())
