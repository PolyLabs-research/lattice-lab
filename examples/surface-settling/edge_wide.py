"""Longer edges than EDGE.md's: does the exponential go on? A check made after the verdict.

EDGE.md's runs stop at 28 cells and fit a factor e per 5.7 cells. A second program, written
independently, found the growth slower than that on wider cylinders. This repeats it with
LatticeLife: cylinders W x 16, seeds 1 to 30, a cap of 400,000 generations.

    python examples/surface-settling/edge_wide.py      # appends to edge-wide-records.jsonl
"""

from __future__ import annotations

import json
import math
from collections import defaultdict
from pathlib import Path

import numpy as np
from edge import RECORDS as NARROW
from edge import RULE
from judge import settling
from latticelife.core.rules import Rule
from latticelife.experiments.sweeps import run_sweep
from measure import VERTEX, config_for

HERE = Path(__file__).resolve().parent
RECORDS = HERE / "edge-wide-records.jsonl"
WIDTHS, CAP, SEEDS = (32, 40, 48, 56, 64), 400_000, range(1, 31)


def medians(path: Path) -> dict[int, tuple[float, int, int]]:
    times = defaultdict(list)
    for line in path.open():
        r = json.loads(line)
        w, h = (r["grid"],) * 2 if isinstance(r["grid"], int) else map(int, r["grid"].split("x"))
        if r.get("surface") == "cylinder" and h == 16:
            times[w].append(settling(r))
    return {w: (float(np.median(t)), int(np.isinf(t).sum()), len(t)) for w, t in times.items()}


def main() -> None:
    for w in WIDTHS:
        for _ in run_sweep(
            config_for(VERTEX),
            Rule.from_bs_string(RULE),
            "triangle",
            [f"{w}x16"],
            [0.5],
            SEEDS,
            CAP,
            str(RECORDS),
            surface="cylinder",
        ):
            pass
    narrow, wide = medians(NARROW), medians(RECORDS)
    slope, start = np.polyfit(sorted(narrow), [math.log(narrow[w][0]) for w in sorted(narrow)], 1)
    print("width  median   unsettled   the exponential fitted to 8..28 says")
    for w, (median, open_, n) in sorted({**narrow, **wide}.items()):
        print(f"{w:5d} {median:8.0f}   {open_} of {n}   {math.exp(start + slope * w):12.0f}")
    use = sorted(
        w for w in {**narrow, **wide} if w >= 24 and math.isfinite({**narrow, **wide}[w][0])
    )
    power = np.polyfit(np.log(use), [math.log({**narrow, **wide}[w][0]) for w in use], 1)[0]
    print(f"power of the width that fits {use}: {power:.1f}")


if __name__ == "__main__":
    main()
