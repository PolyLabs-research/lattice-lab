"""Settling times on every surface: the runs that PREDICTIONS.md describes.

    python examples/surface-settling/measure.py            # everything, one process, resumable
    python examples/surface-settling/measure.py --life     # the Life rules on the hyperbolic plane

Each record is LatticeLife's sweep record; one that is not on a torus names its surface. A run
stopped at any point keeps what it finished, and a second start does only the rest.
"""

from __future__ import annotations

import argparse
import sys
import time
from dataclasses import replace
from pathlib import Path

from latticelife.config import DEFAULT_CONFIG_PATH, load_config
from latticelife.core.closed_hyperbolic import closed_sizes
from latticelife.core.rules import Rule
from latticelife.core.surfaces import shape_can_make
from latticelife.experiments.sweeps import run_sweep

HERE = Path(__file__).resolve().parent
RECORDS = HERE / "records.jsonl"
LIFE = HERE / "life-records.jsonl"

EDGE, VERTEX = "edge", "edge+vertex"
RULES = [
    ("hexagon", VERTEX, "B2/S34"),
    ("hexagon", VERTEX, "B1/S126"),
    ("hexagon", VERTEX, "B134/S01345"),
    ("square", VERTEX, "B3567/S248"),
    ("square", VERTEX, "B358/S034"),
    ("triangle", EDGE, "B123/S012"),
    ("triangle", EDGE, "B23/S013"),
    ("triangle", VERTEX, "B2,5,7,8,10/S0,2,7,8,9,10,11"),
    ("triangle", VERTEX, "B3,7,8,9/S0,5,6,9,12"),
]
SHEETS = ("torus", "plane", "cylinder", "mobius", "klein", "double-torus", "sphere", "projective")
SIZES = (16, 32, 64, 128)
SEEDS = range(1, 201)
STEPS = 2000
LIFE_RULES = ("B3/S23", "B34/S23", "B35/S345", "B345/S23")


def sheets(shape: str) -> list[str]:
    return [s for s in SHEETS if shape_can_make(shape, s)]


def nearest_closed(shape: str, mode: str, cells: int) -> int:
    """The closed hyperbolic size nearest `cells` (in ratio)."""
    sizes = closed_sizes(shape, mode, 4 * cells)
    return min(sizes, key=lambda n: max(n / cells, cells / n))


def config_for(mode: str):
    config = load_config(DEFAULT_CONFIG_PATH)
    return replace(config, grid=replace(config.grid, triangle_mode=mode))


def plan() -> list[tuple]:
    """(shape, mode, rule, surface, grid) in the order they are run: small sheets first."""
    jobs = []
    for size in SIZES:
        for shape, mode, rule in RULES:
            for surface in sheets(shape):
                # A hexagon Mobius strip needs an odd width (AMENDMENTS.md).
                odd = shape == "hexagon" and surface == "mobius"
                grid = f"{size + 1}x{size}" if odd else size
                jobs.append((shape, mode, rule, surface, grid))
            jobs.append((shape, mode, rule, "hyperbolic", size))
            jobs.append(
                (
                    shape,
                    mode,
                    rule,
                    "closed-hyperbolic",
                    f"{nearest_closed(shape, mode, size * size)}x1",
                )
            )
    return jobs


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--life", action="store_true")
    args = parser.parse_args()
    began = time.time()
    if args.life:
        cells = min(n for n in closed_sizes("square", VERTEX, 20000) if n >= 2500)
        for text in LIFE_RULES:
            for surface, grid in (
                ("closed-hyperbolic", f"{cells}x1"),
                ("hyperbolic", f"{cells}x1"),
                ("torus", 50),
            ):
                for _ in run_sweep(
                    config_for(VERTEX),
                    Rule.from_bs_string(text),
                    "square",
                    [grid],
                    [0.3],
                    range(1, 6),
                    STEPS,
                    str(LIFE),
                    surface=surface,
                ):
                    pass
        return
    for i, (shape, mode, rule, surface, grid) in enumerate(jobs := plan(), 1):
        done = 0
        for _ in run_sweep(
            config_for(mode),
            Rule.from_bs_string(rule),
            shape,
            [grid],
            [0.5],
            SEEDS,
            STEPS,
            str(RECORDS),
            surface=surface,
        ):
            done += 1
        if done:
            print(
                f"{i}/{len(jobs)} {time.time() - began:7.0f}s",
                *(shape, mode, rule, surface, grid),
                file=sys.stderr,
                flush=True,
            )


if __name__ == "__main__":
    main()
