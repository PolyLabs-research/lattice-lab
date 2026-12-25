"""Score both theorists' predictions (predictions/a, predictions/b) against records.jsonl.

Every key a prediction holds is a claim of its own and is checked by itself; a guess is counted
apart from a claim. Periods of tori named by a claim come from the same engine.

    python examples/surface-parity/score.py       # prints the tally, writes scores.json
"""

from __future__ import annotations

import importlib.util
import json
import sys
from collections import Counter, defaultdict
from functools import cache
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import engine  # noqa: E402

FACTS = {}


def theorist(name: str):
    path = HERE / "predictions" / name / "predict.py"
    spec = importlib.util.spec_from_file_location("predict_" + name, path)
    module = importlib.util.module_from_spec(spec)
    sys.modules[spec.name] = module
    spec.loader.exec_module(module)
    return module.predict


@cache
def torus(lattice: str, w: int, h: int):
    return engine.torus(lattice, w, h).period


def period_on(lattice, surface, w, h=1):
    key = (lattice, surface, w, h)
    if key not in FACTS:
        found = engine.on_surface(lattice, surface, w, h)
        FACTS[key] = {"period": found.period, "exact": found.exact}
    return FACTS[key]["period"]


def odd(n: int) -> int:
    return n // (n & -n)


def claims(lattice, record, said):
    """(name, held) for every claim in a prediction."""
    p, t = record["period"], record["transient"]

    def tor(size):
        try:
            return torus(lattice, *size)
        except ValueError:
            return None

    checks = {
        "period": lambda v: p == v,
        "same_period_as_torus": lambda v: None if tor(v) is None else p == tor(v),
        "divides_period_of_torus": lambda v: None if tor(v) is None else tor(v) % p == 0,
        "multiple_of_period_of_torus": lambda v: None if tor(v) is None else p % tor(v) == 0,
        "same_period_as_square_torus": lambda v: p == torus("square", *v),
        "multiple_of": lambda v: p % v == 0,
        "divides": lambda v: v % p == 0,
        "odd_part": lambda v: odd(p) == v,
        "period_one_of": lambda v: p in v,
        "transient": lambda v: t == v,
        "transient_at_most": lambda v: t <= v,
        "transient_at_least": lambda v: t >= v,
        "same_or_half_of": lambda v: period_on(lattice, *v) in (p, 2 * p),
        "half_or_equal_to": lambda v: period_on(lattice, *v) in (p, 2 * p),
        "divides_period_of": lambda v: period_on(lattice, *v) % p == 0,
        "same_period_as": lambda v: period_on(lattice, *v) == p,
        "guess_period": lambda v: p == v,
    }
    for name, check in checks.items():
        if name in said and said[name] is not None:
            held = check(said[name])
            if held is not None:
                yield name, bool(held), said[name]
    if "times_torus" in said:
        base = tor(said.get("multiple_of_period_of_torus") or said.get("divides_period_of_torus"))
        if base:
            yield "times_torus", p in [k * base for k in said["times_torus"]], said["times_torus"]


def main() -> None:
    records = [json.loads(line) for line in (HERE / "records.jsonl").open()]
    for r in records:
        FACTS[r["lattice"], r["surface"], r["w"], r["h"]] = r
    result = {}
    for name in ("a", "b"):
        predict = theorist(name)
        tally, wrong, silent = defaultdict(Counter), [], Counter()
        for r in records:
            if r["surface"] in ("torus", "closed-hyperbolic") or not r["exact"]:
                continue
            said = predict(r["lattice"], r["surface"], r["w"], r["h"])
            any_claim = False
            for claim, held, value in claims(r["lattice"], r, said):
                any_claim = any_claim or not claim.startswith("guess")
                tally[r["lattice"], r["surface"], claim][held] += 1
                if not held:
                    wrong.append(
                        [
                            r["lattice"],
                            r["surface"],
                            r["w"],
                            r["h"],
                            claim,
                            value,
                            r["period"],
                            r["transient"],
                            said.get("status"),
                        ]
                    )
            silent[any_claim] += 1
        print(f"=== theorist {name}: sheets with a claim {silent[True]}, without {silent[False]}")
        for key in sorted(tally):
            held, failed = tally[key][True], tally[key][False]
            print(
                f"  {key[0]:21s} {key[1]:13s} {key[2]:29s} {held:4d} held"
                + (f"  {failed} FAILED" if failed else "")
            )
        firm = [w for w in wrong if not w[4].startswith("guess")]
        print(f"  firm claims failed: {len(firm)}")
        for w in firm[:30]:
            print("   ", w)
        result[name] = {
            "wrong": wrong,
            "tally": {
                "|".join(k): dict((str(a), b) for a, b in v.items()) for k, v in tally.items()
            },
        }
    inexact = [r for r in records if not r["exact"]]
    print("records", len(records), "period not settled exactly at", len(inexact))
    (HERE / "scores.json").write_text(json.dumps(result, indent=1) + "\n")


if __name__ == "__main__":
    main()
