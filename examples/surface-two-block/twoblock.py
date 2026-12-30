"""The census's kind of code over any group: here, the turns of a closed hyperbolic surface.

A bivariate bicycle code takes two elements a and b of the group ring of the torus's shifts, with
checks H_X = [A | B] and H_Z = [B^T | A^T] (examples/qec-bb). It is a code because shifts commute.
Over a group G whose elements do not commute, let a multiply from the left and b from the right:

    H_X = [L(a) | R(b)],    H_Z = [R(b)^T | L(a)^T],    2|G| qubits,

where (L(a) u)(x) is the sum of u(y) over the y with g y = x for a term g of a, and (R(b) v)(x) the
sum of v(y) over the y with y h = x for a term h of b. Left and right multiplication always commute,
so H_X H_Z^T = L(a) R(b) + R(b) L(a) = 0. This is Lin and Pryadko's two-block group algebra code
(Phys. Rev. A 109, 022407); on a commutative group it is the census's code.

**The group of a surface.** A closed hyperbolic surface from LatticeLife is so regular that its
turns (about a cell, about a corner, about the middle of a side) carry any side of any cell to any
other in exactly one way. So the group has one element for every side of every cell: the element
that carries the first side of the first cell there. `surface_group` builds its multiplication
table from the list of joined sides alone and checks that it is a group.

**Which pairs are the same code.** For any g and g' of G, a and g a g' give the same code up to the
order of the qubits and of the checks, whatever b is, and likewise b and g b g' (`pairs` has the
argument). So a three-term a can be taken to contain the identity and is needed only up to turning
it round by any element. That leaves few enough to try them all.

Distances come from the census's own two programs, which take any code: `search.c` (exact, by an
exhaustive search from every qubit) and `isd.c` (a quick upper bound).
"""

from __future__ import annotations

import atexit
import functools
import importlib.util
import shutil
import subprocess
import sys
import tempfile
import time
from collections import Counter
from dataclasses import dataclass
from itertools import combinations
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
SEARCH_C = HERE.parent / "qec-distance" / "search.c"
ISD_C = HERE.parent / "qec-census-4b" / "isd.c"


def _load(name: str, path: Path):
    spec = importlib.util.spec_from_file_location(name, path)
    module = importlib.util.module_from_spec(spec)
    sys.modules[name] = module
    sys.path.insert(0, str(path.parent))
    spec.loader.exec_module(module)
    return module


bb = _load("bb", HERE.parent / "qec-bb" / "bb.py")
rank = bb.rank_gf2


# --- groups -------------------------------------------------------------------------------------


@dataclass(frozen=True)
class Group:
    """A finite group by its table: `times[h, g]` is h g. Element 0 is the identity."""

    name: str
    times: np.ndarray
    inverse: np.ndarray

    @property
    def order(self) -> int:
        return self.times.shape[0]

    def element_orders(self) -> dict[int, int]:
        """How many elements have each order."""
        n = self.order
        power, found = np.arange(n), np.zeros(n, dtype=np.int64)
        for step in range(1, n + 1):
            found[(power == 0) & (found == 0)] = step
            if found.all():
                break
            power = self.times[power, np.arange(n)]
        return dict(sorted(Counter(found.tolist()).items()))

    def commutes(self) -> bool:
        return bool((self.times == self.times.T).all())


def _checked(name: str, times: np.ndarray) -> Group:
    n = times.shape[0]
    assert (times[0] == np.arange(n)).all() and (times[:, 0] == np.arange(n)).all()
    assert (np.sort(times, axis=1) == np.arange(n)).all()
    assert (np.sort(times, axis=0) == np.arange(n)[:, None]).all()
    rng = np.random.default_rng(0)
    f, g, h = rng.integers(0, n, size=(3, 20000))
    assert (times[times[f, g], h] == times[f, times[g, h]]).all(), "not associative"
    inverse = np.argmax(times == 0, axis=1)
    return Group(name, times, inverse)


def torus_group(ell: int, m: int) -> Group:
    """The shifts of the l x m torus: element i m + j is x^i y^j."""
    i, j = np.divmod(np.arange(ell * m), m)
    times = ((i[:, None] + i[None, :]) % ell) * m + (j[:, None] + j[None, :]) % m
    return _checked(f"torus {ell}x{m}", times)


def surface_group(shape: str, cells: int) -> Group:
    """The turns of LatticeLife's closed hyperbolic surface of that many cells."""
    from latticelife.core.surfaces import join

    gluing = join(shape, cells, 1, "closed-hyperbolic")
    n_cells, sides = gluing.across.shape
    n = n_cells * sides
    cell, side = np.divmod(np.arange(n), sides)
    # Walking: on to the next side of the same cell, or over the side into the cell beyond.
    onward = cell * sides + (side + 1) % sides
    over = np.asarray(gluing.across, dtype=np.int64)[cell, side] * sides + gluing.back[cell, side]
    assert (over[over] == np.arange(n)).all()
    # Every side as a walk from side 0; then h g is that walk begun from h's side.
    parent, step, seen, order = np.full(n, -1), np.zeros(n, dtype=np.int8), np.zeros(n, bool), [0]
    seen[0] = True
    for d in order:
        for which, move in enumerate((onward, over)):
            if not seen[move[d]]:
                seen[move[d]], parent[move[d]], step[move[d]] = True, d, which
                order.append(int(move[d]))
    assert seen.all(), "the surface is in more than one piece"
    times = np.empty((n, n), dtype=np.int64)
    times[:, 0] = np.arange(n)
    for d in order[1:]:
        times[:, d] = (onward, over)[step[d]][times[:, parent[d]]]
    # That this is a group of symmetries: carrying side 0 to any side respects every walk.
    assert (times[:, onward] == onward[times]).all() and (times[:, over] == over[times]).all()
    return _checked(f"{cells} {shape}s", times)


# --- codes --------------------------------------------------------------------------------------


@dataclass(frozen=True)
class Code:
    """Checks as whole numbers, one bit per qubit (left block first)."""

    n: int
    hx: list[int]
    hz: list[int]

    @functools.cached_property
    def k(self) -> int:
        return self.n - rank(self.hx) - rank(self.hz)


def code(group: Group, a, b) -> Code:
    """The code of a (from the left) and b (from the right), each a list of group elements."""
    n, times, inverse = group.order, group.times, group.inverse
    hx, hz = [], []
    for x in range(n):
        row = 0
        for g in a:
            row ^= 1 << int(times[inverse[g], x])
        for h in b:
            row ^= 1 << (n + int(times[x, inverse[h]]))
        hx.append(row)
        row = 0
        for h in b:
            row ^= 1 << int(times[x, h])
        for g in a:
            row ^= 1 << (n + int(times[g, x]))
        hz.append(row)
    found = Code(2 * n, hx, hz)
    assert all(bin(p & q).count("1") % 2 == 0 for p in hx[:8] for q in hz), "checks do not commute"
    return found


def triples(group: Group) -> dict[tuple, list[tuple]]:
    """Every three-term element holding the identity, sorted into the classes that give the same
    code: {the class's name: its members}. The name is the smallest member.

    Why a and g a g' give the same code. L(g a) = L(g) L(a), and L(g) is a reordering that commutes
    with R(b). So [L(g a) | R(b)] is L(g) [L(a) | R(b) L(g)^-1]: the same checks in another order,
    with the right block's qubits reordered by L(g)^-1; and [R(b)^T | L(g a)^T] is
    [R(b)^T | L(a)^T L(g)^-1], the same reordering of the right block. Likewise L(a g) = L(a) L(g)
    reorders the left block in both. So every g a g' holding the identity is a turned copy
    g (a t^-1) g^-1 of a divided by one of its own terms t, and the class is those."""
    n, times, inverse = group.order, group.times, group.inverse
    turned = times[times, inverse[:, None]]  # turned[g, x] = g x g^-1
    classes: dict[tuple, list[tuple]] = {}
    name_of: dict[tuple, tuple] = {}
    for u, v in combinations(range(1, n), 2):
        if (0, u, v) in name_of:
            continue
        members = set()
        for t in (0, u, v):
            divided = times[[0, u, v], inverse[t]]
            for row in np.sort(turned[:, divided], axis=1):
                members.add(tuple(row.tolist()))
        name = min(members)
        for member in members:
            name_of[member] = name
        classes[name] = sorted(members)
    return classes


def singular(group: Group, a, side: str) -> int:
    """How many independent vectors multiplication by a (from the `side`) sends to nothing."""
    n, times, inverse = group.order, group.times, group.inverse
    rows = []
    for x in range(n):
        row = 0
        for g in a:
            y = times[inverse[g], x] if side == "left" else times[x, inverse[g]]
            row ^= 1 << int(y)
        rows.append(row)
    return n - rank(rows)


# --- distances, by the census's two programs ----------------------------------------------------


@functools.cache
def _binary(source: Path) -> str:
    directory = Path(tempfile.mkdtemp(prefix="two-block-"))
    atexit.register(shutil.rmtree, directory, True)
    binary = directory / source.stem
    subprocess.run(["cc", "-O2", "-o", str(binary), str(source)], check=True, capture_output=True)
    return str(binary)


def _reduced(rows: list[int]) -> dict[int, int]:
    lead: dict[int, int] = {}
    for row in rows:
        while row:
            top = row.bit_length() - 1
            if top not in lead:
                lead[top] = row
                break
            row ^= lead[top]
    return lead


def _kernel(rows: list[int], n: int) -> list[int]:
    """A basis of the vectors every row meets evenly."""
    pivots: dict[int, int] = {}  # row echelon, each row carried with the combination that made it
    basis = []
    for column in range(n):
        v, made = sum((row >> column & 1) << i for i, row in enumerate(rows)), 1 << column
        while v:
            top = v.bit_length() - 1
            if top not in pivots:
                pivots[top] = (v, made)
                break
            v, made = v ^ pivots[top][0], made ^ pivots[top][1]
        else:
            basis.append(made)
    return basis


def logicals(checks: list[int], harmless: list[int], n: int) -> list[int]:
    """The errors of the other kind that test whether an undetected error matters: a basis of the
    vectors every row of `harmless` meets evenly, modulo the rows of `checks`."""
    lead = _reduced(checks)
    kept = []
    for v in _kernel(harmless, n):
        while v:
            top = v.bit_length() - 1
            if top not in lead:
                lead[top] = v
                kept.append(v)
                break
            v ^= lead[top]
    return kept


def _input(checks, labels, n, header) -> str:
    lines = [header]
    for row in checks:
        support = [t for t in range(n) if row >> t & 1]
        lines.append(" ".join(map(str, [len(support), *support])))
    for t in range(n):
        x = sum((v >> t & 1) << j for j, v in enumerate(labels))
        lines.append(f"{x & (2**64 - 1):x} {x >> 64:x}")
    return "\n".join(lines) + "\n"


def _is_error(checks, harmless, support) -> bool:
    """An undetected error that matters: every check meets it evenly, and it is no sum of the
    harmless rows. Checked here from the definition, with none of the programs' labels."""
    v = sum(1 << q for q in support)
    if len(set(support)) != len(support) or any(bin(v & row).count("1") % 2 for row in checks):
        return False
    lead = _reduced(harmless)
    while v:
        top = v.bit_length() - 1
        if top not in lead:
            return True
        v ^= lead[top]
    return False


def sides(c: Code, kind: str) -> tuple[list[int], list[int]]:
    """(the checks that see errors of this kind, the errors of this kind that do nothing)."""
    return (c.hx, c.hz) if kind == "Z" else (c.hz, c.hx)


def exact(c: Code, kind: str, bound: int = 20, time_limit: float = 60.0) -> dict:
    """The least weight of an undetected error of this kind that matters, by search.c from every
    qubit, its bound raised one at a time (examples/qec-distance/distance.py says why that is
    exact). Returns d when settled, else the bounds reached: lower (nothing lighter exists) and
    upper (the lightest found, if any)."""
    checks, harmless = sides(c, kind)
    labels = logicals(checks, harmless, c.n)
    assert len(labels) == c.k
    if not labels:
        return {"d": None, "lower": None, "upper": None, "status": "stores nothing"}
    if len(labels) > 128:
        return {"d": None, "lower": None, "upper": None, "status": "more than 128 stored"}
    header = f"{c.n} {len(checks)} {len(labels)} 2 {bound} {c.n}\n" + " ".join(map(str, range(c.n)))
    began = time.time()
    proc = subprocess.Popen([_binary(SEARCH_C)], stdin=subprocess.PIPE, stdout=subprocess.PIPE,
                            stderr=subprocess.PIPE, text=True)  # fmt: skip
    try:
        stdout, stderr = proc.communicate(_input(checks, labels, c.n, header), timeout=time_limit)
        status = "complete"
    except subprocess.TimeoutExpired:
        proc.kill()
        stdout, stderr = proc.communicate()
        status = "time limit"
    if status == "complete" and proc.returncode:
        raise RuntimeError(f"search.c failed: {stderr.strip()}")
    witness, passed = None, 1
    for words in map(str.split, stdout.splitlines()):
        if words[:1] == ["best"] and len(words) == int(words[1]) + 2:
            witness = [int(q) for q in words[2:]]
        elif words[:1] == ["pass"]:
            passed = int(words[1])
    if witness is not None and not _is_error(checks, harmless, witness):
        raise RuntimeError("search.c gave something that is not an undetected error")
    upper = len(witness) if witness else None
    settled = status == "complete" and upper is not None
    return {
        "d": upper if settled else None,
        "lower": upper if settled else passed,
        "upper": upper,
        "status": status,
        "witness": witness,
        "seconds": round(time.time() - began, 2),
    }


def quick(c: Code, kind: str, iterations: int = 2000, seed: int = 0) -> int | None:
    """An upper bound on the same, from isd.c: the lightest such error it meets."""
    checks, harmless = sides(c, kind)
    labels = logicals(checks, harmless, c.n)
    if not labels or len(labels) > 128:
        return None
    header = f"{c.n} {len(checks)} {len(labels)} {seed} {iterations} 1"
    out = subprocess.run([_binary(ISD_C)], input=_input(checks, labels, c.n, header),
                         capture_output=True, text=True, check=True).stdout  # fmt: skip
    best = None
    for words in map(str.split, out.splitlines()):
        if words[:1] == ["best"] and len(words) == int(words[1]) + 2:
            best = [int(q) for q in words[2:]]
    if best is None:
        return None
    if not _is_error(checks, harmless, best):
        raise RuntimeError("isd.c gave something that is not an undetected error")
    return len(best)
