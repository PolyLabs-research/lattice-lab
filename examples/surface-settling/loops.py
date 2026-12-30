"""Does a rule boil on a closed hyperbolic surface because of the curvature, or of short loops?

A look made after the runs of measure.py, which had picked closed surfaces by their number of cells
alone. `plane_like_steps` says how many steps out such a surface is like the endless hyperbolic
plane; beyond that it has loops the plane does not. Every closed surface of 200 to 20,000 cells is
tried here, ten soups each at density 0.5 (0.3 for Life), 2,000 generations.

"Boiling" here only means that more than half the cells changed in the last 200 generations. That
is quick to see but not proof of unrest: B123/S012 on edge triangles counts as boiling on every
surface, though it settles (records.jsonl), because its resting state blinks. For the other rules
of measure.py, at the sizes it ran, quiet.py found cells with no period of up to 180 wherever this
says boiling.

    python examples/surface-settling/loops.py       # writes loops.json
"""

from __future__ import annotations

import json
from pathlib import Path

import numpy as np
from latticelife.core.closed_hyperbolic import closed_sizes, plane_like_steps
from latticelife.core.rules import Rule
from latticelife.experiments.harness import single_species_session
from measure import RULES, VERTEX, config_for

HERE = Path(__file__).resolve().parent
STEPS, WINDOW = 2000, 200


def look(shape, mode, rule, cells, seed, density) -> tuple[float, float]:
    """(share of cells that change at all, share alive), over the last 200 generations."""
    session = single_species_session(
        config_for(mode),
        Rule.from_bs_string(rule),
        shape,
        f"{cells}x1",
        density,
        seed,
        "closed-hyperbolic",
    )
    ever = np.zeros(cells, dtype=bool)
    alive = 0.0
    for t in range(STEPS):
        before = session.grid.occupancy != 0
        session.step()
        if t >= STEPS - WINDOW:
            now = session.grid.occupancy != 0
            ever |= now != before
            alive += now.mean() / WINDOW
    return float(ever.mean()), float(alive)


def main() -> None:
    rows = []
    for shape, mode, rule in [*RULES, ("square", VERTEX, "B3/S23")]:
        sizes = [n for n in closed_sizes(shape, mode, 20000) if n >= 200]
        if shape == "hexagon" and rule != "B2/S34":
            sizes = sizes[::3]
        for cells in sizes:
            density = 0.3 if rule == "B3/S23" else 0.5
            runs = [look(shape, mode, rule, cells, seed, density) for seed in range(1, 11)]
            rows.append(
                {
                    "shape": shape,
                    "mode": mode,
                    "rule": rule,
                    "cells": cells,
                    "plane_like_steps": plane_like_steps(shape, cells, mode),
                    "boiling": sum(changing > 0.5 for changing, _ in runs),
                    "changing": float(np.mean([r[0] for r in runs])),
                    "alive": float(np.mean([r[1] for r in runs])),
                }
            )
            r = rows[-1]
            print(
                f"{shape} {mode} {rule:30s} {cells:6d} cells, like the plane",
                f"{r['plane_like_steps']} steps: boiling {r['boiling']:2d} of 10,",
                f"alive {r['alive']:.3f}",
                flush=True,
            )
            (HERE / "loops.json").write_text(json.dumps(rows, indent=1) + "\n")


if __name__ == "__main__":
    main()
