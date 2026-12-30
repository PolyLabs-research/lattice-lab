"""Settling times against the length of the edge: the runs EDGE.md predicts, and their verdict.

python examples/surface-settling/edge.py      # one process, resumable; edge-records.jsonl
"""

from __future__ import annotations

import json
import math
from collections import defaultdict
from pathlib import Path

import numpy as np
from judge import settling, shift
from latticelife.core.rules import Rule
from latticelife.experiments.sweeps import run_sweep
from measure import VERTEX, config_for

HERE = Path(__file__).resolve().parent
RECORDS = HERE / "edge-records.jsonl"
RULE = "B2,5,7,8,10/S0,2,7,8,9,10,11"
WIDTHS, HEIGHTS = (8, 12, 16, 20, 24, 28), (24, 32)
CAP, SEEDS = 100_000, range(1, 61)


def misfit(x, y) -> float:
    line = np.polyfit(x, y, 1)
    return float(((np.polyval(line, x) - y) ** 2).sum())


def main() -> None:
    grids = [(w, 16) for w in WIDTHS] + [(16, h) for h in HEIGHTS]
    for w, h in grids:
        for surface in ("torus", "cylinder"):
            for _ in run_sweep(
                config_for(VERTEX),
                Rule.from_bs_string(RULE),
                "triangle",
                [f"{w}x{h}"],
                [0.5],
                SEEDS,
                CAP,
                str(RECORDS),
                surface=surface,
            ):
                pass
    times: dict = defaultdict(dict)
    for line in RECORDS.open():
        r = json.loads(line)
        w, h = (r["grid"],) * 2 if isinstance(r["grid"], int) else map(int, r["grid"].split("x"))
        times[r.get("surface", "torus"), w, h][r["seed"]] = settling(r)
    column = {k: np.array([v[s] for s in sorted(v)], dtype=float) for k, v in times.items()}
    for (surface, w, h), t in sorted(column.items()):
        print(
            f"{surface:9s} {w:2d} x {h:2d}  median {np.median(t):9.1f}  largest {t.max():9.0f}  "
            f"unsettled {int(np.isinf(t).sum())} of {len(t)}"
        )
    use = [w for w in WIDTHS if np.isfinite(np.median(column["cylinder", w, 16]))]
    y = np.log([np.median(column["cylinder", w, 16]) for w in use])
    straight, power = misfit(np.array(use, dtype=float), y), misfit(np.log(use), y)
    print(
        f"E1 widths {use}: squared error, exponential {straight:.4f}, power law {power:.4f};",
        "held" if straight < power else "FAILED",
        f"; e-folding length {1 / np.polyfit(use, y, 1)[0]:.1f} cells",
    )
    grows = {
        s: np.median(column[s, 24, 16]) / np.median(column[s, 12, 16])
        for s in ("cylinder", "torus")
    }
    print("E2", grows, "held" if grows["cylinder"] >= 5 and grows["torus"] < 2 else "FAILED")
    rng = np.random.default_rng(0)
    z = []
    for h in HEIGHTS:
        d, e = shift(column["cylinder", 16, 16], column["cylinder", 16, h], rng)
        z.append(d / e if e else math.inf)
    print("E3 z", z, "held" if max(map(abs, z)) < 2.8 else "FAILED")


if __name__ == "__main__":
    main()
