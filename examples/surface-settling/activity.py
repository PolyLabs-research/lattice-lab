"""What is still going on in a soup that never repeated? A look made after the runs, not predicted.

A grid that does not repeat within the cap is either still changing everywhere, or quiet but for
separate oscillators whose joint cycle is too long to see. So each cell's own last 720 generations
(of 4,000) are checked for a period of up to 180: a cell with one is "regular", a cell that never
changes is "still", and the rest are "irregular". On a surface with an edge the irregular cells
are also counted by their distance from it.

    python examples/surface-settling/activity.py       # writes activity.json
"""

from __future__ import annotations

import json
from collections import Counter
from pathlib import Path

import numpy as np
from latticelife.core.rules import Rule
from latticelife.core.surfaces import neighbour_count, surface_adjacency
from latticelife.experiments.harness import grid_dimensions, single_species_session
from measure import EDGE, VERTEX, config_for

HERE = Path(__file__).resolve().parent
STEPS, WINDOW, LONGEST = 4000, 720, 180
CASES = [
    ("triangle", VERTEX, "B2,5,7,8,10/S0,2,7,8,9,10,11", s, 64)
    for s in ("torus", "plane", "cylinder", "mobius", "klein")
] + [
    ("hexagon", VERTEX, "B134/S01345", "plane", 64),
    ("hexagon", VERTEX, "B134/S01345", "hyperbolic", 64),
    ("triangle", EDGE, "B23/S013", "hyperbolic", 128),
    ("hexagon", VERTEX, "B2/S34", "closed-hyperbolic", "4060x1"),
    ("hexagon", VERTEX, "B1/S126", "closed-hyperbolic", "15552x1"),
    ("square", VERTEX, "B3567/S248", "closed-hyperbolic", "3750x1"),
    ("square", VERTEX, "B358/S034", "closed-hyperbolic", "3750x1"),
    ("triangle", VERTEX, "B2,5,7,8,10/S0,2,7,8,9,10,11", "closed-hyperbolic", "4060x1"),
    ("triangle", VERTEX, "B3,7,8,9/S0,5,6,9,12", "closed-hyperbolic", "4060x1"),
    ("triangle", VERTEX, "B3,7,8,9/S0,5,6,9,12", "double-torus", 16),
]


def from_edge(adjacency: np.ndarray, full: int) -> np.ndarray:
    """Steps from each cell to the nearest one short of neighbours (-1 when there is none)."""
    n = len(adjacency)
    far = np.where((adjacency >= 0).sum(axis=1) < full, 0, -1)
    step = 0
    while (far == step).any():
        near = np.unique(adjacency[far == step])
        near = near[near >= 0]
        near = near[far[near] < 0]
        step += 1
        far[near] = step
    assert len(far) == n
    return far


def look(shape, mode, rule, surface, grid, seed) -> dict:
    session = single_species_session(
        config_for(mode), Rule.from_bs_string(rule), shape, grid, 0.5, seed, surface
    )
    history = np.zeros((WINDOW, session.grid.n_cells), dtype=bool)
    for t in range(1, STEPS + 1):
        session.step()
        if t > STEPS - WINDOW:
            history[t - STEPS + WINDOW - 1] = session.grid.occupancy != 0
    still = (history == history[0]).all(axis=0)
    regular = still.copy()
    for p in range(2, LONGEST + 1):
        regular |= (history[p:] == history[:-p]).all(axis=0)
    width, height = grid_dimensions(grid)
    adjacency = np.asarray(surface_adjacency(shape, width, height, surface, mode))
    far = from_edge(adjacency, neighbour_count(shape, mode, surface))
    return {
        "still": float(still.mean()),
        "regular": float((regular & ~still).mean()),
        "irregular": float((~regular).mean()),
        "alive": float(history[-1].mean()),
        "changing": float((history[1:] != history[:-1]).mean()),
        "irregular_by_distance": {int(d): c for d, c in sorted(Counter(far[~regular]).items())},
        "cells_by_distance": {int(d): c for d, c in sorted(Counter(far).items())},
    }


def main() -> None:
    out = []
    for case in CASES:
        runs = [look(*case, seed) for seed in range(1, 9)]
        row = dict(zip(("shape", "mode", "rule", "surface", "grid"), case, strict=True))
        out.append({**row, "runs": runs})
        mean = {
            k: np.mean([r[k] for r in runs])
            for k in ("still", "regular", "irregular", "changing", "alive")
        }
        near = sum(
            sum(c for d, c in r["irregular_by_distance"].items() if 0 <= d <= 3) for r in runs
        )
        total = sum(sum(r["irregular_by_distance"].values()) for r in runs)
        print(
            case,
            {k: round(float(v), 3) for k, v in mean.items()},
            "irregular soups",
            sum(r["irregular"] > 0 for r in runs),
            "of 8;",
            f"within 3 steps of the edge: {near}/{total}"
            if total and -1 not in runs[0]["cells_by_distance"]
            else "",
            flush=True,
        )
        (HERE / "activity.json").write_text(json.dumps(out, indent=1, default=int) + "\n")


if __name__ == "__main__":
    main()
