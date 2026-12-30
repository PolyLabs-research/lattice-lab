"""The filter's top candidates, bounded for both kinds of error: prints RESULT lines.

    python examples/qec-efficiency/candidates_check.py > candidates-results.txt

candidates-predictions.md fixes it. Each code is built from its entry in the census's frontier,
and the circuit is the one in which a single fault flips the named pair of terms together.
"""

from __future__ import annotations

import json
from pathlib import Path

import circuit_bb as cb
import hooks
import orders

HERE = Path(__file__).resolve().parent
FRONTIER = HERE.parent / "qec-census-4" / "dashboards" / "data" / "frontier.json"
CANDIDATES = (
    ("C1", "[[372,10,24]]", "2x93", ("B", 1, 2)),
    ("C2", "[[378,12,22]]", "7x27", ("B", 0, 1)),
    ("C3", "[[384,12,24]]", "12x16", ("A", 0, 1)),
)
SEEDS_SECONDS, HUNT = 120.0, 90.0


def main() -> None:
    entries = json.loads(FRONTIER.read_text())
    for name, label, torus, pair in CANDIDATES:
        entry = next(e for e in entries if e["code"] == label and e["torus"] == torus)
        code = cb.bicycle(entry["l"], entry["m"], json.loads(entry["A"]), json.loads(entry["B"]),
                          name=f"{entry['id']}@{torus}")  # fmt: skip
        assert code.n == entry["n"] and code.k == entry["k"] and hooks.numbered_as_assumed(code)
        circuit_code, index, _ = hooks.circuit_of(code, pair)
        bounds = {}
        for basis in ("Z", "X"):
            sets = orders.seeds(circuit_code, basis, SEEDS_SECONDS, seed=0, slack=2)
            least = min(len(s) for s in sets)
            small = [s for s in sets if len(s) == least][:150]
            used = small + [s for s in sets if len(s) > least][:80]
            row = orders.bound(circuit_code, index, basis, used, seed=0, hunt=HUNT)
            bounds[basis] = row["bound"]
            print(f"# {label} on {torus}, pair {hooks.label(pair)}, basis {basis}: at most "
                  f"{row['bound']} (seeded {row['seeded']} from {row['seeds']} seeds of smallest "
                  f"size {least}, from nothing {row['unseeded']})", flush=True)  # fmt: skip
        print(f"RESULT {name} {min(bounds.values())}", flush=True)


if __name__ == "__main__":
    main()
