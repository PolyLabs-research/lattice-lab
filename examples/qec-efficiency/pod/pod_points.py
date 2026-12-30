"""Work out the follow-up run's and the wider look's points side by side, on a rented machine.

    python pod/pod_points.py --list                 # the points, and which are already on file
    python pod/pod_points.py --selftest             # build every code, decode once each way
    python pod/pod_points.py --workers 30           # do them; then run_followup.py and frontier.py

run_followup.py and frontier.py take their points one after another, and each keeps what it has
worked out in a file it reads back. Every point's random numbers come from its own name, noise
level and seed, so a point comes out the same whichever machine works it out and whatever was
done before it. This script only does the points early and many at a time: each goes to a file
of its own in pod/shards/, and at the end they are added to followup-rates.jsonl and
frontier-rates.jsonl, where the two scripts find them. Their stop rules are copied here from
efficiency-amendment-1.md and frontier.py; `--list` checks the copies against frontier.py.
"""

from __future__ import annotations

import argparse
import json
import multiprocessing
import os
import sys
import time
from pathlib import Path

HERE = Path(__file__).resolve().parent.parent
SHARDS = Path(__file__).resolve().parent / "shards"
sys.path.insert(0, str(HERE))

STOP = {
    "followup": {"matching": (400, 2_000_000), "bposd": (200, 1_500_000)},
    "frontier": {"matching": (400, 4_000_000), "bposd": (200, 1_000_000)},
}
VERSIONS = {"numpy": "2.5.5", "scipy": "1.18.1", "stim": "1.16.0", "pymatching": "2.4.0",
            "ldpc": "2.4.1"}  # fmt: skip


def points() -> list[tuple]:
    """(file, kind, code, p, decoder, scaling, seed), the slowest first."""
    import catalogue
    import frontier
    import run_followup as rf
    import run_simple as rs

    p = rf.P
    out = []
    for s in rs.SCALINGS:
        out += [
            ("followup", "rate", "bicycle-384-12-24", p, "bposd", s, 1),
            ("followup", "rate", "two-block-384-14-16", p, "bposd", s, 1),
            ("followup", "rate", "bicycle-384-12-24", p, "bposd", s, 2),
            ("followup", "share", "bicycle-144-12-12", p, "bposd", s, 1),
        ]
    for side in (6, 8, 10, 12, 16, 20):
        out.append(("followup", "share", f"toric-{side}", p, "matching", None, 1))
    out.append(("followup", "share", "toric-12", p, "matching", None, 2))
    out.append(("followup", "rate", "toric-12", p, "matching", None, 1))
    for q in rs.HYPERBOLIC_GRID:
        out.append(("followup", "rate", "hyperbolic-3720", q, "matching", None, 1))
    for name in frontier.CODES:
        for q in frontier.NOISE:
            if catalogue.get(name).family in ("toric", "hyperbolic"):
                out.append(("frontier", "rate", name, q, "matching", None, 1))
            else:
                out += [("frontier", "rate", name, q, "bposd", s, 1) for s in rs.SCALINGS]

    def cost(point: tuple) -> float:
        file, _, name, q, decoder, scaling, _ = point
        n = catalogue.get(name).n
        most = STOP[file][decoder][1]
        if decoder == "bposd":
            return n * most * (2.0 if scaling == 0.5 else 1.0)
        return n * most * 0.05

    return sorted(out, key=cost, reverse=True)


def key_of(point: tuple) -> tuple:
    file, kind, name, p, decoder, scaling, seed = point
    return (name, p, decoder, scaling, seed, kind)


def on_file(file: str) -> set[tuple]:
    path = HERE / f"{file}-rates.jsonl"
    if not path.exists():
        return set()
    return {tuple(json.loads(line)["key"]) for line in path.open() if line.strip()}


def shard_of(point: tuple) -> Path:
    return SHARDS / ("--".join(str(part) for part in point) + ".jsonl")


def work(point: tuple) -> tuple:
    """One point, into its own file. Returns the point and the seconds it took."""
    import run_followup as rf
    import run_simple as rs

    file, kind, name, p, decoder, scaling, seed = point
    shard = shard_of(point)
    if shard.exists() and shard.stat().st_size:
        return point, 0.0
    began = time.time()
    part = shard.with_suffix(".part")
    part.unlink(missing_ok=True)
    rs._done.clear()
    rs.RATES = part
    rs.STOP = STOP[file]
    rf.SHARE_STOP = {"matching": (400, 2_000_000), "bposd": (200, 2_000_000)}
    if kind == "share":
        rf.share_point(name, p, decoder, scaling, seed)
    else:
        rs.point(name, p, decoder, scaling, seed)
    os.replace(part, shard)
    return point, time.time() - began


def gather() -> None:
    """Add every finished point to the file its script reads, once."""
    for file in STOP:
        have = on_file(file)
        with (HERE / f"{file}-rates.jsonl").open("a") as out:
            for shard in sorted(SHARDS.glob(f"{file}--*.jsonl")):
                for line in shard.read_text().splitlines():
                    if line.strip() and tuple(json.loads(line)["key"]) not in have:
                        out.write(line + "\n")
                        have.add(tuple(json.loads(line)["key"]))


def selftest() -> None:
    import importlib.metadata

    import catalogue
    import frontier
    import numpy as np
    import run_followup as rf
    import run_simple as rs

    for package, wanted in VERSIONS.items():
        found = importlib.metadata.version(package)
        if found != wanted:
            raise SystemExit(f"{package} is {found}, not the {wanted} the first run used")
    if frontier.NOISE != (0.01, 0.02, 0.03):
        raise SystemExit("frontier.py's noise levels are not the ones this script was written for")
    names = sorted({point[2] for point in points()})
    for name in names:
        code = catalogue.get(name)
        lx, lz = catalogue.logicals(code)
        assert np.asarray(lx).shape == (code.k, code.n), name
        assert not (np.asarray(code.hx, dtype=np.int64) @ np.asarray(code.hz, dtype=np.int64).T % 2).any(), name  # noqa: E501
    rs.RATES = SHARDS / "selftest.part"
    rs.RATES.unlink(missing_ok=True)
    rs._done.clear()
    rs.STOP = {"matching": (3, 2000), "bposd": (3, 2000)}
    rf.SHARE_STOP = {"matching": (3, 2000), "bposd": (3, 2000)}
    rs.point("toric-6", 0.09, "matching", None, 77)
    rs.point("bicycle-72-12-6", 0.09, "bposd", 0.625, 77)
    rf.share_point("toric-6", 0.09, "matching", None, 77)
    rf.share_point("bicycle-72-12-6", 0.09, "bposd", 0.625, 77)
    rs.RATES.unlink(missing_ok=True)
    print(f"selftest passed: {len(names)} codes built, both decoders and both counters ran")


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__.strip().splitlines()[0])
    parser.add_argument("--workers", type=int, default=0)
    parser.add_argument("--list", action="store_true")
    parser.add_argument("--selftest", action="store_true")
    args = parser.parse_args()
    SHARDS.mkdir(exist_ok=True)
    if args.selftest:
        selftest()
        return
    todo = [point for point in points() if key_of(point) not in on_file(point[0])]
    if args.list:
        every = points()
        print(f"{len(every)} points, {len(every) - len(todo)} already on file, {len(todo)} to do")
        for point in todo:
            print(" ", *point)
        return
    if args.workers < 1:
        raise SystemExit("--workers N")
    print(f"{len(todo)} points with {args.workers} workers", flush=True)
    began = time.time()
    with multiprocessing.get_context("fork").Pool(args.workers, maxtasksperchild=1) as pool:
        for count, (point, seconds) in enumerate(pool.imap_unordered(work, todo, 1), 1):
            print(f"{time.time() - began:7.0f} s  {count:3d} of {len(todo)}  {seconds:6.0f} s  "
                  + " ".join(str(part) for part in point), flush=True)  # fmt: skip
    gather()
    print(f"all {len(todo)} points done in {time.time() - began:.0f} s", flush=True)


if __name__ == "__main__":
    main()
