"""Settle the distances that matter, after run.py: possible record codes, and the best at each k.

    python examples/surface-two-block/deepen.py [seconds per search] [codes tried per k]

run.py leaves most codes of distance above 8 with only a quick upper bound on each of their two
distances. A code's distance is the smaller of the two, so its upper bound is the smaller of the two
bounds. This settles, exactly:

- every code whose upper bound would still give it a higher k d^2 / n than the torus census's best
  at its number of qubits, and
- for each group and each number of stored qubits k, codes in falling order of upper bound, until
  one's exact distance is at least the next one's upper bound: then it is the best at that k.
  At most a few are tried at each k (the second argument), so a k whose best codes have large
  distances may be left with bounds.

A search that runs out of time leaves bounds, which are reported as bounds.
"""

from __future__ import annotations

import json
import sys
import time
from collections import defaultdict
from pathlib import Path

import twoblock as tb
from run import SURFACES, settle

HERE = Path(__file__).resolve().parent
OUT = HERE / "settled.jsonl"
# The torus census's best k d^2 / n at the same number of qubits (dashboards/data/frontier.json).
TORUS_BEST = {144: 12.0, 240: 10.8, 336: 10 * 22**2 / 336, 384: 18.0}


def key(row: dict) -> tuple:
    return row["group"], tuple(row["a"]), tuple(row["b"])


def upper(row: dict) -> int:
    return min(row[kind]["upper"] for kind in "ZX")


def main() -> None:
    limit = float(sys.argv[1]) if len(sys.argv) > 1 else 60.0
    tries = int(sys.argv[2]) if len(sys.argv) > 2 else 3
    rows = [r for r in map(json.loads, (HERE / "codes.jsonl").open()) if "Z" in r]
    settled = {}
    if OUT.exists():
        settled = {key(r): r for r in map(json.loads, OUT.open())}
    groups = {tb.surface_group(*s).name: tb.surface_group(*s) for s in SURFACES}
    began = time.time()

    def finish(row: dict) -> dict:
        """Both distances of one code, exact where the search ends in time."""
        if key(row) in settled and settled[key(row)]["limit"] >= limit:
            return settled[key(row)]
        c = tb.code(groups[row["group"]], row["a"], row["b"])
        new = dict(row, limit=limit)
        for kind in "ZX":
            if row[kind]["status"] != "exact":
                new[kind] = settle(c, kind, row[kind]["upper"], limit)
        settled[key(row)] = new
        with OUT.open("a") as out:
            out.write(json.dumps(new) + "\n")
        return new

    def distance(row: dict) -> int | None:
        return min(row["Z"]["d"], row["X"]["d"]) if row["Z"]["d"] and row["X"]["d"] else None

    by = defaultdict(list)
    for row in rows:
        by[row["group"], row["k"]].append(row)
    for (group, k), codes in sorted(by.items()):
        n = codes[0]["n"]
        codes.sort(key=upper, reverse=True)
        best = 0
        for tried, row in enumerate(codes):
            beats = k * upper(row) ** 2 / n > TORUS_BEST.get(n, 0)
            if (upper(row) <= best or tried >= tries) and not beats:
                break
            done = finish(row)
            d = distance(done)
            if d is None:  # out of time: what is known is a range
                low = min(done[kind]["lower"] for kind in "ZX")
                print(
                    f"{group} k={k}: bounds {low} to {upper(row)} after {limit:.0f} s", flush=True
                )
                continue
            best = max(best, d)
        print(
            f"{group} n={n} k={k}: best exact distance {best or None}, score "
            f"{k * best * best / n:.2f} (torus best {TORUS_BEST.get(n)})  "
            f"[{time.time() - began:.0f} s]",
            flush=True,
        )


if __name__ == "__main__":
    main()
