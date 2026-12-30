"""The parity rule's exact period and transient on every surface, at small sizes.

    python examples/surface-parity/measure.py     # one process, resumable; writes records.jsonl

Every sheet up to 16 x 16 cells that LatticeLife accepts (up to 32 wide on the double torus, whose
sheet is two tori side by side), on all four lattices, the hyperbolic patch as squares of cells
only, and closed hyperbolic surfaces up to 4,100 cells. Larger sheets are left for a registered
test.
"""

from __future__ import annotations

import json
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import engine  # noqa: E402
from latticelife.core.closed_hyperbolic import closed_sizes  # noqa: E402

RECORDS = HERE / "records.jsonl"
SHEETS = (
    "torus",
    "plane",
    "cylinder",
    "mobius",
    "klein",
    "sphere",
    "projective",
    "double-torus",
)
SIDE = 16
CLOSED = 4100


def plan():
    for lattice in engine.LATTICES:
        for surface in SHEETS:
            for w in range(1, (2 * SIDE if surface == "double-torus" else SIDE) + 1):
                for h in range(1, SIDE + 1):
                    yield lattice, surface, w, h
        for side in range(1, SIDE + 1):
            yield lattice, "hyperbolic", side, side
        shape, _, mode = lattice.partition("-")
        for cells in closed_sizes(shape, mode or "edge+vertex", CLOSED):
            yield lattice, "closed-hyperbolic", cells, 1


def main() -> None:
    done = set()
    if RECORDS.exists():
        for line in RECORDS.open():
            r = json.loads(line)
            done.add((r["lattice"], r["surface"], r["w"], r["h"]))
    with RECORDS.open("a") as out:
        for job in plan():
            if job in done:
                continue
            lattice, surface, w, h = job
            try:
                adjacency = engine.neighbours(lattice, surface, w, h)
            except ValueError:
                continue
            found = engine.whole(adjacency)
            degree = (adjacency >= 0).sum(axis=1)
            out.write(
                json.dumps(
                    {
                        "lattice": lattice,
                        "surface": surface,
                        "w": w,
                        "h": h,
                        "cells": found.cells,
                        "transient": found.transient,
                        "period": found.period,
                        "exact": found.exact,
                        "dies": found.dies,
                        "odd_cells": int((degree % 2).sum()),
                        "table": [list(row) for row in found.table()],
                    }
                )
                + "\n"
            )
            out.flush()


if __name__ == "__main__":
    main()
