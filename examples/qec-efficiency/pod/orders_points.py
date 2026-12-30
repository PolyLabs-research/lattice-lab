# ruff: noqa: E501
"""The scan of the 36 orders of the gates, side by side on a rented machine.

    python pod/orders_points.py --list                       # the lots of the first two phases
    python pod/orders_points.py --selftest                   # every code builds; a tiny lot of each kind
    python pod/orders_points.py --workers 30 --until EPOCH   # seeds, the scan, the second search

orders-predictions.md fixes the run. Three phases, each lot its own process (`--one`), started by
this script and never by another lot:

1. seeds: for each code and kind of error, the code's own small operators (orders.seeds, 300 s),
   cut to at most 150 of the smallest size and 80 of the larger: pod/orders-shards/seeds--*.json.
2. scan: for each code, order and kind, orders.bound with seed 0 and a hunt of 120 s.
3. again: for each code, order 0 and the three orders with the highest scan bounds, orders.bound
   with seed 1 and a hunt of 480 s.

Every lot's line of JSON ends up in orders-rates.jsonl, which run_orders.py reads.
"""

from __future__ import annotations

import argparse
import json
import os
import subprocess
import sys
import time
from pathlib import Path

HERE = Path(__file__).resolve().parent.parent
SHARDS = Path(__file__).resolve().parent / "orders-shards"
RATES = HERE / "orders-rates.jsonl"
sys.path.insert(0, str(HERE))

CODES = ("bicycle-384-12-24", "two-block-384-14-16", "bicycle-360-12-24", "bicycle-310-10-22",
         "bicycle-294-10-20", "bicycle-288-12-18", "bicycle-144-12-12")  # fmt: skip
SEEDS_SECONDS, SMALLEST, LARGER = 300.0, 150, 80
SCAN = {"seed": 0, "hunt": 120.0}
AGAIN = {"seed": 1, "hunt": 480.0}
VERSIONS = {"numpy": "2.5.5", "scipy": "1.18.1", "stim": "1.16.0", "pymatching": "2.4.0",
            "ldpc": "2.4.1", "sinter": "1.16.0"}  # fmt: skip


def seeds_file(code: str, basis: str) -> Path:
    return SHARDS / f"seeds--{code}--{basis}.json"


def shard_of(lot: tuple) -> Path:
    return SHARDS / ("--".join(str(part) for part in lot) + ".json")


def first_lots() -> tuple[list[tuple], list[tuple]]:
    """The lots of phases 1 and 2. The scan takes the codes in turn so that all advance together."""
    seeds = [("seeds", code, basis) for code in CODES for basis in ("Z", "X")]
    scan = [("scan", code, index, basis) for index in range(36) for code in CODES for basis in ("Z", "X")]
    return seeds, scan


def scan_bounds() -> dict[str, dict[int, int]]:
    """Each code's scan bound of each order: the smaller of its two kinds'."""
    out: dict[str, dict[int, int]] = {code: {} for code in CODES}
    for code in CODES:
        for index in range(36):
            both = [shard_of(("scan", code, index, basis)) for basis in ("Z", "X")]
            if all(path.exists() for path in both):
                out[code][index] = min(json.loads(path.read_text())["bound"] for path in both)
    return out


def chosen(bounds: dict[int, int]) -> list[int]:
    """Order 0 and the three orders with the highest scan bounds (ties: the lowest index first;
    if order 0 is among them the next one is added)."""
    ranked = sorted(bounds, key=lambda index: (-bounds[index], index))
    best = [index for index in ranked if index != 0][:3]
    return [0, *best]


def again_lots() -> list[tuple]:
    out = []
    for code, bounds in scan_bounds().items():
        if len(bounds) == 36:
            out += [("again", code, index, basis) for index in chosen(bounds) for basis in ("Z", "X")]
    return out


def one(lot: tuple) -> None:
    """One lot, in this process."""
    import catalogue
    import orders

    kind, name = lot[0], lot[1]
    code = catalogue.get(name)
    began = time.time()
    if kind == "seeds":
        basis = lot[2]
        found = orders.seeds(code, basis, SEEDS_SECONDS, seed=0, slack=2)
        least = min(len(s) for s in found)
        small = [s for s in found if len(s) == least][:SMALLEST]
        large = [s for s in found if len(s) > least][:LARGER]
        row = {"kind": "seeds", "code": name, "basis": basis, "found": len(found), "least": least,
               "smallest_used": len(small), "larger_used": len(large), "sets": small + large}  # fmt: skip
        out = seeds_file(name, basis)
    else:
        index, basis = int(lot[2]), lot[3]
        sets = json.loads(seeds_file(name, basis).read_text())["sets"]
        settings = SCAN if kind == "scan" else AGAIN
        row = orders.bound(code, index, basis, sets, settings["seed"], patience=30, passes=2,
                           hunt=settings["hunt"])  # fmt: skip
        row["kind"] = kind
        out = shard_of(lot)
    row["wall_seconds"] = time.time() - began
    part = out.with_suffix(".part")
    part.write_text(json.dumps(row) + "\n")
    os.replace(part, out)


def gather() -> int:
    rows = []
    for shard in sorted(SHARDS.glob("*.json")):
        row = json.loads(shard.read_text())
        if row["kind"] == "seeds":
            row = {key: value for key, value in row.items() if key != "sets"}  # the sets stay in the shard
        rows.append(json.dumps(row))
    RATES.write_text("".join(row + "\n" for row in rows))
    return len(rows)


def run(lots: list[tuple], workers: int, until: float, began: float) -> int:
    """Do the lots that are not done, `workers` at a time; start none after `until`."""
    todo = [lot for lot in lots if not (seeds_file(lot[1], lot[2]) if lot[0] == "seeds" else shard_of(lot)).exists()]
    waiting, running, count = list(reversed(todo)), {}, 0
    while waiting or running:
        while waiting and len(running) < workers and time.time() < until:
            lot = waiting.pop()
            command = [sys.executable, "-u", __file__, "--one", *(str(part) for part in lot)]
            running[subprocess.Popen(command)] = (lot, time.time())
        if not running:
            break
        time.sleep(1.0)
        for process in [p for p in running if p.poll() is not None]:
            lot, started = running.pop(process)
            count += 1
            print(f"{time.time() - began:7.0f} s  {count:4d} of {len(todo)}  {time.time() - started:6.0f} s  "
                  f"exit {process.returncode}  " + " ".join(str(part) for part in lot), flush=True)  # fmt: skip
    return len(waiting)


def selftest() -> None:
    import importlib.metadata

    import catalogue
    import circuit_bb as cb
    import orders

    for package, wanted in VERSIONS.items():
        found = importlib.metadata.version(package)
        if found != wanted:
            raise SystemExit(f"{package} is {found}, not the {wanted} of the lab's machine")
    for name in CODES:
        code = catalogue.get(name)
        assert cb.terms_commute(code), name
        assert orders.shifts(code).shape[1] == code.n, name
    for index in range(36):
        orders.order(index)
    small = catalogue.get("bicycle-72-12-6")
    sets = orders.seeds(small, "Z", 3.0)
    row = orders.bound(small, 5, "Z", sets[:10], hunt=2.0)
    assert 1 <= row["bound"] <= 6, row
    assert chosen({i: (7 if i in (0, 4, 9, 20) else 5) for i in range(36)}) == [0, 4, 9, 20]
    assert chosen({i: (7 if i in (3, 4, 9, 20) else 5) for i in range(36)}) == [0, 3, 4, 9]
    seeds, scan = first_lots()
    print(f"selftest passed: {len(seeds)} + {len(scan)} lots and the second search; a small code's order 5 "
          f"is bounded at {row['bound']}")


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__.strip().splitlines()[0])
    parser.add_argument("--workers", type=int, default=0)
    parser.add_argument("--until", type=float, default=float("inf"), help="start no lot after this time")
    parser.add_argument("--list", action="store_true")
    parser.add_argument("--selftest", action="store_true")
    parser.add_argument("--one", nargs="+", metavar="PART")
    args = parser.parse_args()
    SHARDS.mkdir(exist_ok=True)
    if args.one:
        one(tuple(args.one))
        return
    if args.selftest:
        selftest()
        return
    seeds, scan = first_lots()
    if args.list:
        print(f"{len(seeds)} lots of seeds, {len(scan)} of the scan, then 8 a code of the second search")
        for lot in (*seeds, *scan[:16]):
            print(" ", *lot)
        return
    if args.workers < 1:
        raise SystemExit("--workers N")
    began = time.time()
    for name, lots in (("seeds", seeds), ("scan", scan)):
        print(f"--- {name}: {len(lots)} lots", flush=True)
        left = run(lots, args.workers, args.until, began)
        if left:
            print(f"the time is up: {left} lots of {name} not started", flush=True)
            break
    else:
        lots = again_lots()
        print(f"--- again: {len(lots)} lots", flush=True)
        left = run(lots, args.workers, args.until, began)
        if left:
            print(f"the time is up: {left} lots of the second search not started", flush=True)
    print(f"{gather()} lots on file, {time.time() - began:.0f} s", flush=True)


if __name__ == "__main__":
    main()
