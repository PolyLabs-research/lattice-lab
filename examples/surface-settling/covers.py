"""The sharpest test of the chessboard: the same surface twice over, with and without the colouring.

Take a closed hexagon surface without a chessboard colouring. Its **chessboard cover** has each cell
twice, once white and once black, and every step to a neighbour changes the colour. Around any
cell the two look exactly alike; only on the cover does the colouring fit. If the colouring is what
keeps B2/S34 going, soups that die on the surface go on on its cover.

But the colouring need not fit everywhere. `ring_cover` strings m copies of the surface round a
ring, m odd, so that the colours fit from copy to copy but for one place in the ring. Such a surface
has no chessboard colouring either, and the longer the ring the smaller the share that spoils it.

    python examples/surface-settling/covers.py       # writes covers.json
"""

from __future__ import annotations

import json
from pathlib import Path

import numpy as np
from chessboard import two_colours
from latticelife.core.surfaces import corner_labels, join, surface_adjacency

HERE = Path(__file__).resolve().parent
STEPS, SOUPS = 2000, 10


def going_on(adjacency: np.ndarray, seed: int) -> tuple[bool, float]:
    """B2/S34 stepped from the neighbour list alone: does most of the grid still change after 2,000
    generations, and what share of it is alive?"""
    alive = np.random.default_rng([seed, len(adjacency)]).random(len(adjacency)) < 0.5
    changed = np.zeros(len(adjacency), dtype=bool)
    for t in range(STEPS):
        count = alive[adjacency].sum(axis=1)
        after = np.where(alive, (count == 3) | (count == 4), count == 2)
        if t >= STEPS - 200:
            changed |= after != alive
        alive = after
    return bool(changed.mean() > 0.5), float(alive.mean())


def ring_cover(cells: int, m: int) -> np.ndarray:
    """m copies of a closed hexagon surface round a ring: stepping over a side moves on by a whole
    number of copies, w, that is odd for every side and adds up to 0 round every corner. So corners
    stay as they were, and with m odd a loop that spoils the colouring below still does."""
    gluing = join("hexagon", cells, 1, "closed-hyperbolic")
    across, back = (
        np.asarray(gluing.across, dtype=np.int64),
        np.asarray(gluing.back, dtype=np.int64),
    )
    label = np.asarray(corner_labels(gluing))
    cell, side = np.indices(across.shape)
    first = (cell < across) | ((cell == across) & (side < back))
    w = np.where(first, 1, -1)
    ends = np.stack([label, np.roll(label, -1, axis=1)], axis=-1)  # side k: corner k to k + 1
    corner = {int(v): i for i, v in enumerate(np.unique(label))}
    excess = [0] * len(corner)  # what w adds up to on the way round each corner
    links: list[list[tuple[int, int, int, int]]] = [[] for _ in corner]
    for c, k in zip(*np.nonzero(first), strict=True):
        a, b = corner[int(ends[c, k, 0])], corner[int(ends[c, k, 1])]
        excess[a] += 1
        excess[b] -= 1
        links[a].append((b, 1, c, k))
        links[b].append((a, -1, c, k))
    order, parent = [0], {0: None}  # push every excess down a tree of corners to its root
    for a in order:
        for b, sign, c, k in links[a]:
            if b not in parent:
                parent[b] = (a, -sign, c, k)
                order.append(b)
    for b in reversed(order[1:]):
        a, sign, c, k = parent[b]
        w[c, k] -= sign * excess[b]
        w[across[c, k], back[c, k]] += sign * excess[b]
        excess[a] += excess[b]
        excess[b] = 0
    assert not any(excess) and (w % 2 == 1).all()
    copies = [across + cells * ((s + w) % m) for s in range(m)]
    return np.concatenate(copies)


def main() -> None:
    loops = json.loads((HERE / "loops.json").read_text())
    rows = []
    for cells in sorted({r["cells"] for r in loops if r["rule"] == "B2/S34"}):
        base = np.asarray(
            surface_adjacency("hexagon", cells, 1, "closed-hyperbolic"), dtype=np.int64
        )
        if two_colours(base) or cells > 10_000:
            continue
        cover = np.concatenate([base + cells, base])
        assert two_colours(cover)
        row = {"cells": cells}
        for name, adjacency in (("surface", base), ("cover", cover)):
            runs = [going_on(adjacency, seed) for seed in range(1, SOUPS + 1)]
            row[name] = sum(on for on, _ in runs)
            row[name + "_alive"] = float(np.mean([a for _, a in runs]))
        rows.append(row)
        print(
            f"{cells:6d} cells: {row['surface']:2d} of {SOUPS} soups go on; its chessboard cover, "
            f"{2 * cells} cells: {row['cover']:2d} of {SOUPS}, alive {row['cover_alive']:.3f}",
            flush=True,
        )
    rings = []
    for cells in (816, 1012):
        for m in (3, 5, 7, 9, 15, 25):
            adjacency = ring_cover(cells, m)
            assert not two_colours(adjacency)
            assert all(len(set(row)) == 6 for row in adjacency.tolist())
            runs = [going_on(adjacency, seed) for seed in range(1, SOUPS + 1)]
            on, alive = sum(o for o, _ in runs), float(np.mean([a for _, a in runs]))
            rings.append({"cells": cells, "copies": m, "going_on": on, "alive": alive})
            print(
                f"ring of {m:2d} copies of {cells} cells, no colouring: {on:2d} of {SOUPS} go on, "
                f"alive {alive:.3f}",
                flush=True,
            )
    (HERE / "covers.json").write_text(
        json.dumps({"chessboard_covers": rows, "rings": rings}, indent=1) + "\n"
    )


if __name__ == "__main__":
    main()
