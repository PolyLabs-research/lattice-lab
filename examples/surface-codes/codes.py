"""The surface code on any of LatticeLife's surfaces: how many qubits it stores, and its distance.

    python examples/surface-codes/codes.py      # prints the table, writes codes.json

**The code.** One qubit sits on every side of a cell (a side two cells share is one qubit). Every
cell is a check on the qubits round it, and every corner a check on the qubits that meet there. An
error no check sees is a closed loop: along the sides, or from cell to cell across them. A loop that
is the rim of a patch of cells (or all the sides at some corners) does nothing. Any other loop
changes what is stored, so the code's distance d is the length of the shortest such loop, of either
kind, and the number of stored qubits k is the number of independent ones.

**How it is computed.** No matrices are needed for the answer.

- k: take a spanning tree along the sides, then a spanning tree from cell to cell that crosses none
  of the first tree's sides. The sides in neither tree number exactly k.
- Which loops count: each left-over side closes one loop of the second tree. Give every side a mark
  for each of these k loops it lies on. A loop along the sides is the rim of a patch exactly when
  it crosses each of the k loops an even number of times, so the marks along it cancel.
- The shortest loop that counts, through a given corner: grow shortest paths from it; the loop is
  two of those paths and one more side, so it is enough to look at each side once.

`check` counts k again from the ranks of the two check matrices, and tests that the marks are what
they should be. On a tiny code `brute_force` finds the distance by trying every set of qubits.

A surface with an edge has checks at its edge cells and edge corners as everywhere else, and the
sides along the edge are qubits too.
"""

from __future__ import annotations

import json
import sys
import time
from collections import deque
from dataclasses import dataclass
from itertools import combinations
from pathlib import Path

import numpy as np
from latticelife.core.closed_hyperbolic import closed_sizes, plane_like_steps
from latticelife.core.surfaces import corner_labels, join, topology, validate_surface

HERE = Path(__file__).resolve().parent


@dataclass(frozen=True)
class Complex:
    """A surface as corners, sides and cells. `ends[e]` are the two corners of side e, `cells[e]`
    the two cells it lies between; `outside` stands for "no cell" along an edge of the surface."""

    corners: int
    n_cells: int
    ends: list[tuple[int, int]]
    cells: list[tuple[int, int]]

    @property
    def outside(self) -> int:
        return self.n_cells

    @property
    def has_edge(self) -> bool:
        return any(b == self.outside for _, b in self.cells)

    @property
    def qubits(self) -> int:
        return len(self.ends)

    def turned(self) -> Complex:
        """The same surface with corners and cells exchanged: loops from cell to cell become loops
        along sides. Where the surface has an edge, all of the outside is one corner of it."""
        return Complex(self.n_cells + self.has_edge, self.corners, self.cells, self.ends)


def surface(shape: str, width: int, height: int, name: str) -> Complex:
    gluing = join(shape, width, height, name)
    n, sides = gluing.across.shape
    across, back = np.asarray(gluing.across, dtype=np.int64), np.asarray(gluing.back)
    cell, side = np.indices((n, sides))
    own = cell * sides + side
    key = np.where(across >= 0, np.minimum(own, across * sides + back), own)
    names, first, index = np.unique(key, return_index=True, return_inverse=True)
    label = np.asarray(corner_labels(gluing))
    corner = np.searchsorted(np.unique(label), label)
    flat_cell, flat_side = cell.reshape(-1)[first], side.reshape(-1)[first]
    ends = list(
        zip(
            corner[flat_cell, flat_side].tolist(),
            corner[flat_cell, (flat_side + 1) % sides].tolist(),
            strict=True,
        )
    )
    other = across[flat_cell, flat_side]
    cells = list(zip(flat_cell.tolist(), np.where(other >= 0, other, n).tolist(), strict=True))
    found = Complex(int(corner.max()) + 1, n, ends, cells)
    counted = topology(gluing)
    assert (found.corners, found.qubits) == (counted.corners, counted.sides)
    del names, index
    return found


def _tree(nodes: int, links: list[tuple[int, int]], allowed, root: int = 0):
    """A spanning tree by shortest paths over the links that are `allowed`: (parent link of each
    node, or -1; distance; the links used)."""
    beside: list[list[tuple[int, int]]] = [[] for _ in range(nodes)]
    for e, (a, b) in enumerate(links):
        if allowed[e]:
            beside[a].append((b, e))
            beside[b].append((a, e))
    via, far, used = [-1] * nodes, [-1] * nodes, [False] * len(links)
    far[root] = 0
    queue = deque([root])
    while queue:
        a = queue.popleft()
        for b, e in beside[a]:
            if far[b] < 0:
                far[b], via[b] = far[a] + 1, e
                used[e] = True
                queue.append(b)
    return via, far, used


def marks(c: Complex) -> tuple[int, list[int]]:
    """(k, a whole number for every side whose bit i says whether the side lies on the i-th of the k
    loops that run from cell to cell): see the module docstring."""
    everything = [True] * c.qubits
    _, far, along = _tree(c.corners, c.ends, everything)
    assert min(far) >= 0, "the surface is in more than one piece"
    dual_nodes = c.n_cells + c.has_edge
    via, far, across = _tree(dual_nodes, c.cells, [not used for used in along])
    assert min(far) >= 0
    left = [e for e in range(c.qubits) if not along[e] and not across[e]]
    mark = [0] * c.qubits
    for i, e in enumerate(left):
        bit = 1 << i
        mark[e] ^= bit
        for node in c.cells[e]:  # up the second tree from both ends; the shared part cancels
            while via[node] >= 0:
                step = via[node]
                mark[step] ^= bit
                a, b = c.cells[step]
                node = a if b == node else b
    return len(left), mark


def shortest(c: Complex, mark: list[int], roots=None) -> int | None:
    """The length of the shortest loop along the sides that is not the rim of a patch (None when
    there is none), looking at loops through each of `roots` (every corner when not given)."""
    beside: list[list[tuple[int, int]]] = [[] for _ in range(c.corners)]
    for e, (a, b) in enumerate(c.ends):
        beside[a].append((b, e))
        beside[b].append((a, e))
    best = None
    for root in range(c.corners) if roots is None else roots:
        far, sign, via = [-1] * c.corners, [0] * c.corners, [-1] * c.corners
        far[root] = 0
        queue = deque([root])
        while queue:
            a = queue.popleft()
            if best is not None and 2 * far[a] >= best:
                break  # every loop still to come is at least as long
            for b, e in beside[a]:
                if far[b] < 0:
                    far[b], sign[b], via[b] = far[a] + 1, sign[a] ^ mark[e], e
                    queue.append(b)
                elif e != via[a] and sign[a] ^ sign[b] ^ mark[e]:
                    length = far[a] + far[b] + 1
                    if best is None or length < best:
                        best = length
    return best


@dataclass(frozen=True)
class Code:
    n: int
    k: int
    along_sides: int | None  # the shortest loop along the sides that counts
    across_sides: int | None  # and from cell to cell

    @property
    def d(self) -> int | None:
        both = [x for x in (self.along_sides, self.across_sides) if x is not None]
        return min(both) if both else None


def code(c: Complex, sample: int | None = None) -> Code:
    """The code on a surface. With `sample`, only loops through that many corners and cells are
    looked at, spread evenly: enough where every corner and every cell is like every other."""
    k, mark = marks(c)
    turned = c.turned()
    k_again, mark_turned = marks(turned)
    assert k == k_again
    if k == 0:
        return Code(c.qubits, 0, None, None)

    def some(count: int):
        return None if sample is None else range(0, count, max(1, count // sample))[:sample]

    return Code(
        c.qubits,
        k,
        shortest(c, mark, some(c.corners)),
        shortest(turned, mark_turned, some(c.n_cells)),
    )


# --- the same things the slow way, to check ---------------------------------------------------


def _rows(c: Complex) -> tuple[list[int], list[int]]:
    """The two check matrices as whole numbers, one bit per qubit: (corners, cells)."""
    at_corner, round_cell = [0] * c.corners, [0] * (c.n_cells + 1)
    for e, ((a, b), (f, g)) in enumerate(zip(c.ends, c.cells, strict=True)):
        at_corner[a] ^= 1 << e
        at_corner[b] ^= 1 << e
        round_cell[f] ^= 1 << e
        round_cell[g] ^= 1 << e
    return at_corner, round_cell[: c.n_cells]


def _reduced(rows: list[int]) -> dict[int, int]:
    """Rows in echelon form over the two-element field, by their leading bit."""
    lead: dict[int, int] = {}
    for row in rows:
        while row:
            top = row.bit_length() - 1
            if top not in lead:
                lead[top] = row
                break
            row ^= lead[top]
    return lead


def check(c: Complex) -> int:
    """k from the ranks of the check matrices; also that the marks do what they are for."""
    at_corner, round_cell = _rows(c)
    k = c.qubits - len(_reduced(at_corner)) - len(_reduced(round_cell))
    found, mark = marks(c)
    assert found == k, (found, k)
    for i in range(k):  # each marked loop is seen by no cell's check
        loop = sum(1 << e for e in range(c.qubits) if mark[e] >> i & 1)
        assert all(bin(loop & row).count("1") % 2 == 0 for row in round_cell)
    return k


def brute_force(c: Complex) -> int | None:
    """The distance of a tiny code, by trying every set of qubits, smallest first."""
    at_corner, round_cell = _rows(c)
    seen_by = {"cells": round_cell, "corners": at_corner}
    harmless = {"cells": _reduced(at_corner), "corners": _reduced(round_cell)}

    def is_harmless(v: int, basis: dict[int, int]) -> bool:
        while v:
            top = v.bit_length() - 1
            if top not in basis:
                return False
            v ^= basis[top]
        return True

    for weight in range(1, c.qubits + 1):
        for chosen in combinations(range(c.qubits), weight):
            v = sum(1 << e for e in chosen)
            for kind in ("cells", "corners"):
                unseen = all(bin(v & row).count("1") % 2 == 0 for row in seen_by[kind])
                if unseen and not is_harmless(v, harmless[kind]):
                    return weight
    return None


# --- the table ----------------------------------------------------------------------------------

SHEETS = ("plane", "cylinder", "mobius", "torus", "klein", "sphere", "projective", "double-torus")


def main() -> None:
    rows = []

    def add(shape, name, width, height, c, found, seconds, **more):
        euler = c.corners - c.qubits + c.n_cells
        row = {
            "shape": shape,
            "surface": name,
            "width": width,
            "height": height,
            "n": found.n,
            "k": found.k,
            "d": found.d,
            "along_sides": found.along_sides,
            "across_sides": found.across_sides,
            "euler": euler,
            "score": None if not found.k else found.k * found.d**2 / found.n,
            **more,
        }
        rows.append(row)
        print(
            f"{shape:8s} {name:17s} {width:5d} x {height:<3d} [[{found.n}, {found.k}, {found.d}]]"
            f"  along {found.along_sides}, across {found.across_sides}, Euler {euler},"
            f" score {row['score'] and round(row['score'], 2)}  ({seconds:.1f} s)",
            flush=True,
        )
        (HERE / "codes.json").write_text(json.dumps(rows, indent=1) + "\n")

    for shape, sizes in (
        ("square", ((4, 4), (6, 6), (8, 8), (12, 12), (16, 8), (24, 12))),
        ("hexagon", ((8, 8), (12, 12))),
        ("triangle", ((8, 8), (12, 12))),
    ):
        for name in SHEETS:
            for width, height in sizes:
                try:
                    validate_surface(shape, width, height, name)
                except ValueError:
                    continue
                began = time.time()
                c = surface(shape, width, height, name)
                found = code(c)
                if c.qubits <= 600:
                    assert check(c) == found.k
                add(shape, name, width, height, c, found, time.time() - began)
    for shape in ("square", "triangle", "hexagon"):
        for cells in closed_sizes(shape, at_most=5400 if shape == "hexagon" else 20000):
            began = time.time()
            c = surface(shape, cells, 1, "closed-hyperbolic")
            every = c.qubits <= 4000
            found = code(c, None if every else 6)
            if c.qubits <= 4000:
                assert check(c) == found.k
            add(
                shape,
                "closed-hyperbolic",
                cells,
                1,
                c,
                found,
                time.time() - began,
                every_loop=every,
                plane_like_steps=plane_like_steps(shape, cells),
            )
    for shape in ("square", "hexagon"):
        c = surface(shape, 30, 30, "hyperbolic")
        add(shape, "hyperbolic", 30, 30, c, code(c), 0.0)


if __name__ == "__main__":
    sys.exit(main())
