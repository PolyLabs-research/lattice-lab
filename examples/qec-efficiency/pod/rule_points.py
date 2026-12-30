# ruff: noqa: E501
"""The count's test and the census filter, side by side on a rented machine.

    python pod/rule_points.py --list
    python pod/rule_points.py --selftest
    python pod/rule_points.py --workers 30 --until EPOCH

Two kinds of lot, each its own process (`--one`), started by this script and never by another lot:

- test CODE: rule-predictions.md's run for one of the catalogue's twelve torus codes: its small
  operators for bit flips, then for each of its six pairs the count, the count's fault set
  written down and checked, and the search's bound for that pair's circuit.
- filter ID: a look, with no status. One code of the census's frontier (frontier.json, n of 100
  or more): its small operators, the count for its six pairs with the best one's fault set
  checked, and the same count for the nine pairs of one A and one B term.

Each lot writes one line of JSON to pod/rule-shards/; at the end the test lots go to
rule-rates.jsonl (run_rule.py reads it) and the filter lots to filter-rates.jsonl
(hook_filter.py reads it).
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
SHARDS = Path(__file__).resolve().parent / "rule-shards"
FRONTIER = HERE.parent / "qec-census-4" / "dashboards" / "data" / "frontier.json"
sys.path.insert(0, str(HERE))

CODES = ("bicycle-384-12-24", "bicycle-360-12-24", "bicycle-336-10-22", "bicycle-310-10-22",
         "bicycle-294-10-20", "bicycle-288-8-22", "bicycle-288-12-18", "bicycle-240-8-18",
         "bicycle-144-12-12", "bicycle-108-8-10", "bicycle-90-8-10", "bicycle-72-12-6")  # fmt: skip
SEARCHED_BEFORE = {(code, pair) for code in ("bicycle-144-12-12", "bicycle-288-12-18", "bicycle-294-10-20",
                                             "bicycle-310-10-22", "bicycle-360-12-24", "bicycle-384-12-24")
                   for pair in ("A1A2", "A1A3", "A2A3")} | {("bicycle-384-12-24", "B2B3")}
TEST = {"seeds_seconds": 120.0, "hunt": 90.0}
FILTER = {"small": 60.0, "large": 120.0}  # seconds of seeds for a code under 200 qubits, and over
SMALLEST, LARGER = 150, 80
VERSIONS = {"numpy": "2.5.5", "scipy": "1.18.1", "stim": "1.16.0", "pymatching": "2.4.0",
            "ldpc": "2.4.1", "sinter": "1.16.0"}  # fmt: skip


def frontier() -> list[dict]:
    return [entry for entry in json.loads(FRONTIER.read_text()) if entry["n"] >= 100]


def lots() -> list[tuple]:
    """The test's twelve codes first, the largest first; then the frontier, the largest first."""
    filters = sorted(frontier(), key=lambda entry: (-entry["n"], entry["id"], entry["torus"]))
    return [("test", name) for name in CODES] + [("filter", str(i)) for i in range(len(filters))]


def frontier_entry(index: int) -> dict:
    return sorted(frontier(), key=lambda entry: (-entry["n"], entry["id"], entry["torus"]))[index]


def shard_of(lot: tuple) -> Path:
    return SHARDS / ("--".join(str(part) for part in lot) + ".json")


def small_operators(code, seconds: float) -> tuple[list, dict]:
    import orders

    found = orders.seeds(code, "Z", seconds, seed=0, slack=2)
    least = min(len(s) for s in found)
    used = [s for s in found if len(s) == least][:SMALLEST] + [s for s in found if len(s) > least][:LARGER]
    return used, {"found": len(found), "least": least, "used": len(used)}


def one(lot: tuple) -> None:
    import catalogue
    import circuit_bb as cb
    import hooks
    import orders

    began = time.time()
    if lot[0] == "test":
        code = catalogue.get(lot[1])
        assert hooks.numbered_as_assumed(code), lot
        used, about = small_operators(code, TEST["seeds_seconds"])
        groups = []
        for pair in hooks.PAIRS:
            found = hooks.count(code, used, pair)
            proof = hooks.prove(code, pair, found)
            circuit_code, index, renumber = hooks.circuit_of(code, pair)
            sets = [[renumber(q) for q in s] for s in used]
            search = orders.bound(circuit_code, index, "Z", sets, seed=0, patience=30, passes=2, hunt=TEST["hunt"])
            groups.append({"pair": found["pair"], "step": found["step"], "count": found["bound"],
                           "proof_holds": proof["holds"], "proof_size": proof["size"],
                           "pairs_missing": proof["pairs_missing"], "order": index,
                           "swapped": proof["swapped"], "search": search["bound"],
                           "seeded": search["seeded"], "unseeded": search["unseeded"],
                           "fresh": (code.name, found["pair"]) not in SEARCHED_BEFORE})  # fmt: skip
        row = {"kind": "test", "code": code.name, "n": code.n, "k": code.k, "d": code.d, **about, "groups": groups}
    else:
        entry = frontier_entry(int(lot[1]))
        A, B = json.loads(entry["A"]), json.loads(entry["B"])
        code = cb.bicycle(entry["l"], entry["m"], A, B, name=f"{entry['id']}@{entry['torus']}")
        assert code.n == entry["n"] and code.k == entry["k"], (code.n, code.k, entry["code"])
        assert hooks.numbered_as_assumed(code), lot
        used, about = small_operators(code, FILTER["small"] if code.n < 200 else FILTER["large"])
        counts = {hooks.label(pair): hooks.count(code, used, pair) for pair in hooks.PAIRS}
        best = max(counts, key=lambda name: counts[name]["bound"])
        pair = next(p for p in hooks.PAIRS if hooks.label(p) == best)
        proof = hooks.prove(code, pair, counts[best])
        row = {"kind": "filter", "index": int(lot[1]), "id": entry["id"], "code": entry["code"],
               "torus": entry["torus"], "n": entry["n"], "k": entry["k"], "d": entry["d"],
               "A_text": entry["A_text"], "B_text": entry["B_text"], "primary": entry["primary"],
               "score": entry["score"], "tier": entry["tier"], **about,
               "counts": {name: found["bound"] for name, found in counts.items()},
               "steps": {name: found["step"] for name, found in counts.items()},
               "best": counts[best]["bound"], "best_pair": best, "best_proof_holds": proof["holds"],
               "mixed": hooks.mixed(code, used)}  # fmt: skip
    row["wall_seconds"] = time.time() - began
    out = shard_of(lot)
    part = out.with_suffix(".part")
    part.write_text(json.dumps(row) + "\n")
    os.replace(part, out)


def gather() -> tuple[int, int]:
    rows = [json.loads(shard.read_text()) for shard in sorted(SHARDS.glob("*.json"))]
    tests = [row for row in rows if row["kind"] == "test"]
    filters = sorted((row for row in rows if row["kind"] == "filter"), key=lambda row: row["index"])
    (HERE / "rule-rates.jsonl").write_text("".join(json.dumps(row) + "\n" for row in tests))
    (HERE / "filter-rates.jsonl").write_text("".join(json.dumps(row) + "\n" for row in filters))
    return len(tests), len(filters)


def selftest() -> None:
    import importlib.metadata

    import catalogue
    import hooks
    import orders

    for package, wanted in VERSIONS.items():
        found = importlib.metadata.version(package)
        if found != wanted:
            raise SystemExit(f"{package} is {found}, not the {wanted} of the lab's machine")
    for name in CODES:
        assert hooks.numbered_as_assumed(catalogue.get(name)), name
    code = catalogue.get("bicycle-72-12-6")
    used = orders.seeds(code, "Z", 3.0)
    for pair in hooks.PAIRS:
        found = hooks.count(code, used, pair)
        assert hooks.prove(code, pair, found)["holds"], pair
    entries = frontier()
    assert len(entries) == len({(e["id"], e["torus"]) for e in entries}), "two frontier entries alike"
    # one lot of each kind from end to end, with seconds cut to nothing, into a folder of its own
    import tempfile

    global SHARDS
    kept = SHARDS, dict(TEST), dict(FILTER)
    with tempfile.TemporaryDirectory() as folder:
        SHARDS = Path(folder)
        TEST.update(seeds_seconds=3.0, hunt=2.0)
        FILTER.update(small=3.0, large=3.0)
        last = len(entries) - 1  # the smallest code of the frontier
        for lot in (("test", "bicycle-72-12-6"), ("filter", str(last))):
            one(lot)
            row = json.loads(shard_of(lot).read_text())
            assert row["kind"] == lot[0], row
        assert len(json.loads(shard_of(("test", "bicycle-72-12-6")).read_text())["groups"]) == 6
    SHARDS = kept[0]
    TEST.update(kept[1])
    FILTER.update(kept[2])
    print(f"selftest passed: {len(CODES)} codes for the test, {len(entries)} of the frontier for the filter; "
          "a small code's six counts all hold; one lot of each kind ran end to end")


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__.strip().splitlines()[0])
    parser.add_argument("--workers", type=int, default=0)
    parser.add_argument("--until", type=float, default=float("inf"), help="start no lot after this time")
    parser.add_argument("--list", action="store_true")
    parser.add_argument("--selftest", action="store_true")
    parser.add_argument("--only", choices=("test", "filter"), help="one kind of lot only")
    parser.add_argument("--most", type=int, default=0, help="at most this many filter lots")
    parser.add_argument("--one", nargs=2, metavar=("KIND", "WHICH"))
    args = parser.parse_args()
    SHARDS.mkdir(exist_ok=True)
    if args.one:
        one(tuple(args.one))
        return
    if args.selftest:
        selftest()
        return
    todo = [lot for lot in lots() if (not args.only or lot[0] == args.only) and not shard_of(lot).exists()]
    if args.most:
        todo = [lot for lot in todo if lot[0] == "test"] + [lot for lot in todo if lot[0] == "filter"][: args.most]
    if args.list:
        print(f"{len(lots())} lots, {len(todo)} to do")
        for lot in todo[:16]:
            print(" ", *lot)
        return
    if args.workers < 1:
        raise SystemExit("--workers N")
    print(f"{len(todo)} lots, {args.workers} at a time", flush=True)
    began = time.time()
    waiting, running, count = list(reversed(todo)), {}, 0
    while waiting or running:
        while waiting and len(running) < args.workers and time.time() < args.until:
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
    tests, filters = gather()
    print(f"{tests} test lots and {filters} filter lots on file, {len(waiting)} not started, {time.time() - began:.0f} s", flush=True)


if __name__ == "__main__":
    main()
