"""Every code of weight 6 over each surface's group: stored qubits and distances.

    python examples/surface-two-block/run.py           # resumable; writes codes.jsonl

One line per code (a pair of classes of three-term elements): k, a quick upper bound on each of the
two distances, and the exact value where the search settles it within its time. `deepen.py` then
spends longer on the codes that matter.
"""

from __future__ import annotations

import json
import sys
import time
from pathlib import Path

import twoblock as tb

HERE = Path(__file__).resolve().parent
OUT = HERE / "codes.jsonl"
SURFACES = (("hexagon", 12), ("square", 30), ("square", 40), ("triangle", 56), ("hexagon", 32))
SMALL, QUICK, LIMIT = 8, 300, 5.0


def settle(c: tb.Code, kind: str, upper: int | None, limit: float) -> dict:
    """The distance of one kind: searched up to the quick upper bound, which then stands when
    nothing lighter is found."""
    if upper is None:
        return {"d": None, "lower": None, "upper": None, "status": "not measured"}
    found = tb.exact(c, kind, bound=upper, time_limit=limit)
    if found["status"] == "complete":
        d = found["upper"] if found["upper"] is not None else upper
        return {"d": d, "lower": d, "upper": d, "status": "exact"}
    return {"d": None, "lower": found["lower"], "upper": upper, "status": "bounds"}


def main() -> None:
    done = set()
    if OUT.exists():
        done = {(r["group"], tuple(r["a"]), tuple(r["b"])) for r in map(json.loads, OUT.open())}
    began = time.time()
    with OUT.open("a") as out:
        for shape, cells in SURFACES:
            group = tb.surface_group(shape, cells)
            classes = tb.triples(group)
            left = [a for a in classes if tb.singular(group, a, "left")]
            right = [b for b in classes if tb.singular(group, b, "right")]
            for a in left:
                for b in right:
                    if (group.name, a, b) in done:
                        continue
                    c = tb.code(group, a, b)
                    row = {
                        "group": group.name,
                        "turns": group.order,
                        "n": c.n,
                        "a": list(a),
                        "b": list(b),
                        "k": c.k,
                    }
                    if c.k and c.k <= 128:
                        for kind in "ZX":
                            upper = tb.quick(c, kind, QUICK)
                            row[kind] = (
                                settle(c, kind, upper, LIMIT)
                                if upper is not None and upper <= SMALL
                                else {"d": None, "lower": None, "upper": upper, "status": "quick"}
                            )
                    out.write(json.dumps(row) + "\n")
                    out.flush()
            print(
                f"{group.name}: {len(left) * len(right)} pairs, {time.time() - began:.0f} s",
                file=sys.stderr,
                flush=True,
            )


if __name__ == "__main__":
    main()
