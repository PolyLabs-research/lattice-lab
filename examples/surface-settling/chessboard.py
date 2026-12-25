"""CHESSBOARD.md's prediction against loops.json.

python examples/surface-settling/chessboard.py
"""

from __future__ import annotations

import json
from pathlib import Path

import numpy as np
from latticelife.core.surfaces import surface_adjacency

HERE = Path(__file__).resolve().parent
SEEN = 1344  # the largest size seen in loops.py when the prediction was written
ALSO_SEEN = (4060, 15552)  # their outcome was on file from the main runs (AMENDMENTS.md)


def two_colours(adjacency: np.ndarray) -> bool:
    """Whether the cells can be coloured with two colours so that no two neighbours are alike."""
    colour = np.full(len(adjacency), -1)
    colour[0], front, now = 0, np.array([0]), 0
    while front.size:
        near = np.unique(adjacency[front])
        near = near[near >= 0]
        front = near[colour[near] < 0]
        now = 1 - now
        colour[front] = now
    cell, slot = np.nonzero(adjacency >= 0)
    return bool((colour[cell] != colour[adjacency[cell, slot]]).all())


def main() -> None:
    broken = {True: 0, False: 0}
    count = {True: 0, False: 0}
    for row in json.loads((HERE / "loops.json").read_text()):
        if row["rule"] != "B2/S34":
            continue
        adjacency = np.asarray(surface_adjacency("hexagon", row["cells"], 1, "closed-hyperbolic"))
        board, new = two_colours(adjacency), row["cells"] > SEEN and row["cells"] not in ALSO_SEEN
        count[new] += 1
        broken[new] += (row["boiling"] >= 5) != board or (not board and row["boiling"] > 0)
        print(f"{row['cells']:6d} cells  chessboard {board!s:5}  boiling {row['boiling']:2d} of 10")
    print(f"seen before: {count[False]} surfaces, {broken[False]} against the rule")
    print(
        f"C1: {count[True]} surfaces, {broken[True]} against it",
        "FAILED" if broken[True] else "held",
    )


if __name__ == "__main__":
    main()
