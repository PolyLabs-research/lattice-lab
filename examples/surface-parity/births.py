"""Births under the parity rule on every surface, from LatticeLife's own counts.

On the torus every generation has an even number of births. The law that takes its place, proved in
LAWS.md: births are odd exactly when an odd number of the live cells have an odd number of
neighbours. So they are always even just where every cell has an even number of neighbours.

    python examples/surface-parity/births.py      # prints one line per lattice and surface
"""

from __future__ import annotations

import json
import sys
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import engine  # noqa: E402
from latticelife.core.closed_hyperbolic import closed_sizes  # noqa: E402
from latticelife.core.lattice import LatticeGrid  # noqa: E402
from latticelife.core.lifeform import Lifeform  # noqa: E402

SHEETS = ("torus", "plane", "cylinder", "mobius", "klein", "sphere", "projective", "double-torus")
SIZES = ((12, 12), (16, 10), (24, 7), (15, 15), (20, 6), (40, 13))
SEEDS, STEPS = range(1, 6), 60


def run(lattice: str, surface: str, w: int, h: int) -> dict:
    adjacency = engine.neighbours(lattice, surface, w, h)
    rule = engine.parity_rule(adjacency)
    odd = (adjacency >= 0).sum(axis=1) % 2 == 1
    shape, _, mode = lattice.partition("-")
    odd_births = broken = generations = 0
    for seed in SEEDS:
        rng = np.random.default_rng(seed)
        grid = LatticeGrid(
            [Lifeform(1, rule)], shape, w, h, True, mode or "edge+vertex", surface=surface
        )
        grid.occupancy[:] = rng.random(grid.n_cells) < 0.5
        for _ in range(STEPS):
            before = grid.occupancy != 0
            grid.step(rng)
            births = int(((grid.occupancy != 0) & ~before).sum())
            generations += 1
            odd_births += births % 2
            broken += births % 2 != int((before & odd).sum()) % 2
    return {
        "lattice": lattice,
        "surface": surface,
        "w": w,
        "h": h,
        "generations": generations,
        "odd_births": odd_births,
        "law_broken": broken,
        "cells_with_odd_count": int(odd.sum()),
    }


def main() -> None:
    rows = []
    for lattice in engine.LATTICES:
        shape, _, mode = lattice.partition("-")
        for surface in (*SHEETS, "hyperbolic", "closed-hyperbolic"):
            sizes = SIZES
            if surface == "closed-hyperbolic":
                sizes = [(n, 1) for n in closed_sizes(shape, mode or "edge+vertex", 1100)]
            here = []
            for w, h in sizes:
                try:
                    here.append(run(lattice, surface, w, h))
                except ValueError:
                    continue
            if not here:
                print(f"{lattice:21s} {surface:18s} impossible")
                continue
            rows += here
            total = {
                k: sum(r[k] for r in here) for k in ("generations", "odd_births", "law_broken")
            }
            even = all(r["cells_with_odd_count"] == 0 for r in here)
            print(
                f"{lattice:21s} {surface:18s} sheets {len(here):2d}  generations "
                f"{total['generations']:5d}  with odd births {total['odd_births']:5d}  "
                f"law broken {total['law_broken']}  every cell even: {even}"
            )
    (HERE / "births.json").write_text(json.dumps(rows, indent=1) + "\n")


if __name__ == "__main__":
    main()
