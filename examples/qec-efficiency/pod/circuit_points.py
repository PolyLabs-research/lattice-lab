# ruff: noqa: E501
"""The circuit-noise run's lots, side by side on a rented machine.

    python pod/circuit_points.py --list                      # the lots, in the order they are taken
    python pod/circuit_points.py --selftest                  # build every code and circuit, run a tiny lot
    python pod/circuit_points.py --workers 30 --until EPOCH  # do them; no new lot starts after EPOCH

circuit-predictions.md fixes the run: every code at p = 0.005 with 12 cycles, the bicycle and
two-block codes in lots of 40 shots (the gross code 150), the surface codes one basis at a time.
Each lot is one process (`--one`), started by this script and never by another lot; it writes one
line of JSON to pod/circuit-shards/. A lot's random numbers come from its seed alone, so it comes
out the same wherever and whenever it runs. At the end every lot's line is put in
circuit-rates.jsonl, which run_circuit.py reads.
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
SHARDS = Path(__file__).resolve().parent / "circuit-shards"
RATES = HERE / "circuit-rates.jsonl"
sys.path.insert(0, str(HERE))

P = 0.005
CYCLES = 12
LARGE = ("bicycle-384-12-24", "two-block-384-14-16", "bicycle-360-12-24", "bicycle-310-10-22",
         "bicycle-294-10-20", "bicycle-288-12-18")  # fmt: skip
GROSS = "bicycle-144-12-12"
TORIC = ("toric-4", "toric-6", "toric-8", "toric-10", "toric-12", "toric-16")
HYPERBOLIC = ("hyperbolic-330", "hyperbolic-900")
VERSIONS = {"numpy": "2.5.5", "scipy": "1.18.1", "stim": "1.16.0", "pymatching": "2.4.0",
            "ldpc": "2.4.1", "sinter": "1.16.0"}  # fmt: skip


def lots() -> list[tuple]:
    """(kind, code, basis, seed, shots), in the order they are taken: the surface codes, which
    take seconds, then the other codes in turn so that all advance together."""
    out = []
    for name in TORIC:
        for basis in ("Z", "X"):
            out += [("surface", name, basis, 7000 + i, 100_000) for i in range(10)]
    for name in HYPERBOLIC:
        for basis in ("Z", "X"):
            out += [("surface", name, basis, 7000 + i, 5_000) for i in range(4)]
    for i in range(100):
        out += [("bb", name, "both", 5000 + i, 40) for name in LARGE]
        if i < 40:
            out.append(("bb", GROSS, "both", 5000 + i, 150))
    return out


def shard_of(lot: tuple) -> Path:
    return SHARDS / ("--".join(str(part) for part in lot[:4]) + ".json")


def one(kind: str, name: str, basis: str, seed: int, shots: int, out: Path) -> None:
    """One lot, in this process: build the circuit and its decoder, sample, decode, count."""
    import catalogue

    code = catalogue.get(name)
    row = {"kind": kind, "code": name, "basis": basis, "seed": seed, "p": P, "cycles": CYCLES,
           "k": code.k, "n": code.n, "checks": int(code.hx.shape[0] + code.hz.shape[0])}  # fmt: skip
    began = time.time()
    if kind == "bb":
        import circuit_bb as cb

        circuit = cb.memory(code, CYCLES, P, "both", extra_cycle=True)
        found = cb.run(circuit, shots, cb.PAPER_DECODER, seed=seed)
        row.update(shots=found.shots, failures=found.failures, by_kind=list(found.by_kind),
                   decode_seconds=found.decode_seconds, sample_seconds=found.sample_seconds,
                   settled=found.settled, repaired=found.repaired)  # fmt: skip
    else:
        import circuit_surface as cs

        circuit = cs.circuit_noise(code, P, CYCLES, basis, "interleaved")
        found = cs.run(circuit, cs.Matching(circuit), shots, seed=seed)
        row.update(shots=found["shots"], failures=found["failures"],
                   decode_seconds=found["seconds_decoding"],
                   sample_seconds=found["seconds_sampling"])  # fmt: skip
    row["wall_seconds"] = time.time() - began
    part = out.with_suffix(".part")
    part.write_text(json.dumps(row) + "\n")
    os.replace(part, out)


def gather() -> int:
    rows = [shard.read_text().strip() for shard in sorted(SHARDS.glob("*.json"))]
    RATES.write_text("".join(row + "\n" for row in rows if row))
    return len(rows)


def selftest() -> None:
    import importlib.metadata
    import tempfile

    import catalogue
    import circuit_bb as cb
    import circuit_surface as cs

    for package, wanted in VERSIONS.items():
        found = importlib.metadata.version(package)
        if found != wanted:
            raise SystemExit(f"{package} is {found}, not the {wanted} the review used")
    for name in (*LARGE, GROSS):
        code = catalogue.get(name)
        assert cb.terms_commute(code), name
    assert cb.reads_the_checks(catalogue.get(GROSS)), "the gross code's cycle"
    for name in (*TORIC, *HYPERBOLIC):
        cs.schedule_for(catalogue.get(name), "interleaved")
    with tempfile.TemporaryDirectory() as folder:
        for lot in (("bb", "bicycle-72-12-6", "both", 1, 4), ("surface", "toric-4", "Z", 1, 2000)):
            out = Path(folder) / "lot.json"
            one(*lot, out)
            row = json.loads(out.read_text())
            assert row["shots"] == lot[4] and 0 <= row["failures"] <= lot[4], row
    seeds = {(lot[1], lot[2], lot[3]) for lot in lots()}
    assert len(seeds) == len(lots()), "two lots with one seed"
    print(f"selftest passed: {len(lots())} lots, every code and circuit built, a tiny lot of each kind ran")


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__.strip().splitlines()[0])
    parser.add_argument("--workers", type=int, default=0)
    parser.add_argument("--until", type=float, default=float("inf"), help="start no lot after this time")
    parser.add_argument("--list", action="store_true")
    parser.add_argument("--selftest", action="store_true")
    parser.add_argument("--one", nargs=5, metavar=("KIND", "CODE", "BASIS", "SEED", "SHOTS"))
    args = parser.parse_args()
    SHARDS.mkdir(exist_ok=True)
    if args.one:
        kind, name, basis, seed, shots = args.one
        lot = (kind, name, basis, int(seed), int(shots))
        one(*lot, shard_of(lot))
        return
    if args.selftest:
        selftest()
        return
    todo = [lot for lot in lots() if not shard_of(lot).exists()]
    if args.list:
        print(f"{len(lots())} lots, {len(lots()) - len(todo)} done, {len(todo)} to do")
        for lot in todo:
            print(" ", *lot)
        return
    if args.workers < 1:
        raise SystemExit("--workers N")
    print(f"{len(todo)} lots, {args.workers} at a time", flush=True)
    began = time.time()
    waiting, running, count, failed = list(reversed(todo)), {}, 0, 0
    while waiting or running:
        while waiting and len(running) < args.workers and time.time() < args.until:
            lot = waiting.pop()
            command = [sys.executable, "-u", __file__, "--one", *(str(part) for part in lot)]
            running[subprocess.Popen(command)] = (lot, time.time())
        if not running:
            break  # the time is up and nothing is running
        time.sleep(1.0)
        for process in [p for p in running if p.poll() is not None]:
            lot, started = running.pop(process)
            count += 1
            failed += process.returncode != 0
            print(f"{time.time() - began:7.0f} s  {count:4d} of {len(todo)}  {time.time() - started:6.0f} s  "
                  f"exit {process.returncode}  " + " ".join(str(part) for part in lot), flush=True)  # fmt: skip
    rows = gather()
    left = len(waiting)
    print(f"{rows} lots on file, {failed} failed, {left} not started, {time.time() - began:.0f} s", flush=True)


if __name__ == "__main__":
    main()
