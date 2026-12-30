"""The run that efficiency-amendment-1.md seals: prints RESULT and CONTROL lines for G8, G9, G10.

    python examples/qec-efficiency/run_followup.py > followup-results.txt      # resumable

G8 and G10 use the first run's simulator (capacity.py through run_simple.point); the first run's
counts are read back where the sealed file says they are used. G9 counts the share of stored
qubits corrupted with a sampler of its own, since capacity.py only counts failed blocks; that
sampler also reports failed blocks, and the last lines compare them with capacity.py's.
"""

from __future__ import annotations

import json
import math
import sys

import catalogue
import numpy as np
import pymatching
import run_simple as rs
from ldpc import BpOsdDecoder
from scipy import sparse

P = 0.04
SHARE_STOP = {"matching": (400, 2_000_000), "bposd": (200, 2_000_000)}
BATCH = 1000


def block_rate(row: dict) -> float:
    return (row["failures"] + 0.5) / (row["shots"] + 1)


def block_crossing(small: str, large: str, grid) -> float:
    """run_simple.crossing on whole-block rates: where the larger code stops failing less often."""
    logs = []
    for p in grid:
        big = block_rate(rs.point(large, p, "matching", None, 1))
        little = block_rate(rs.point(small, p, "matching", None, 1))
        logs.append(math.log(big / little))
    if logs[0] >= 0:
        return grid[0]
    points = list(zip(grid, logs, strict=True))
    for (p0, r0), (p1, r1) in zip(points, points[1:], strict=False):
        if r0 < 0 <= r1:
            return p0 + (p1 - p0) * (-r0) / (r1 - r0)
    return grid[-1] + 0.01


def _decoders(code, p: float, decoder: str, scaling):
    """For each kind of flip: (checks, stored-qubit operators, a batch decoder), all sparse."""
    lx, lz = catalogue.logicals(code)
    sides = []
    for checks, stored in ((code.hz, lz), (code.hx, lx)):
        matrix = sparse.csr_matrix(np.asarray(checks, dtype=np.uint8))
        ops = sparse.csr_matrix(np.asarray(stored, dtype=np.uint8))
        if decoder == "matching":
            decode = pymatching.Matching(matrix).decode_batch
        else:
            one = BpOsdDecoder(
                matrix, error_rate=p, bp_method="minimum_sum", ms_scaling_factor=scaling,
                max_iter=100, schedule="parallel", osd_method="OSD_CS", osd_order=10,
            )  # fmt: skip

            def decode(syndromes, one=one):
                return np.array([one.decode(s) for s in syndromes], dtype=np.uint8)

        sides.append((matrix, ops, decode))
    return sides


def share_point(name: str, p: float, decoder: str, scaling, seed: int) -> dict:
    """Failed blocks, stored qubits changed, and shots, from the file or a fresh run."""
    key = (name, p, decoder, scaling, seed, "share")
    if key not in rs._done:
        code = catalogue.get(name)
        sides = _decoders(code, p, decoder, scaling)
        rng = np.random.default_rng([seed, round(p * 1000), code.n, 9])
        most_failures, most_shots = SHARE_STOP[decoder]
        failed = lost = shots = 0
        while failed < most_failures and shots < most_shots:
            changed = np.zeros((BATCH, code.k), dtype=bool)
            for matrix, ops, decode in sides:
                errors = (rng.random((BATCH, code.n)) < p).astype(np.uint8)
                syndromes = (matrix @ errors.T).T % 2
                left = errors ^ np.asarray(decode(syndromes), dtype=np.uint8)
                if ((matrix @ left.T) % 2).any():
                    raise AssertionError(f"{name}: a correction does not match its checks")
                changed |= ((ops @ left.T).T % 2).astype(bool)
            failed += int(changed.any(axis=1).sum())
            lost += int(changed.sum())
            shots += BATCH
        row = {"key": list(key), "shots": shots, "failures": failed, "lost": lost,
               "k": code.k, "n": code.n}  # fmt: skip
        rs._done[key] = row
        with rs.RATES.open("a") as out:
            out.write(json.dumps(row) + "\n")
        print(f"# share {name} p={p} {decoder} {scaling} seed {seed}: {failed} blocks, {lost} "
              f"stored qubits, of {shots}", file=sys.stderr, flush=True)  # fmt: skip
    return rs._done[key]


def share(name: str, p: float, seed: int = 1) -> float:
    if catalogue.get(name).family in ("toric", "hyperbolic"):
        rows = [share_point(name, p, "matching", None, seed)]
    else:
        rows = [share_point(name, p, "bposd", s, seed) for s in rs.SCALINGS]
    return min(row["lost"] / row["shots"] / row["k"] for row in rows)


def overhead_by_share(reference: float, reference_cost: float, p: float) -> float:
    sides = (6, 8, 10, 12, 16, 20)
    for side in sides:
        if share(f"toric-{side}", p) <= reference:
            return side * side / reference_cost
    return sides[-1] ** 2 / reference_cost


def main() -> None:
    first = rs.RATES
    rs.RATES = rs.HERE / "followup-rates.jsonl"
    rs.STOP = {"matching": (400, 2_000_000), "bposd": (200, 1_500_000)}
    rs._load()
    for line in first.open():  # the first run's counts, read only
        row = json.loads(line)
        rs._done.setdefault(tuple(row["key"]), row)

    torus = rs.rate("bicycle-384-12-24", P)[0]
    print(f"RESULT G8 {rs.rate('two-block-384-14-16', P)[0] / torus:.5f}", flush=True)
    print(f"CONTROL G8 {rs.rate('bicycle-384-12-24', P, seed=2)[0] / torus:.5f}", flush=True)

    gross = share("bicycle-144-12-12", P)
    print(f"RESULT G9 {overhead_by_share(gross, 12, P):.4f}", flush=True)
    second = share("toric-12", P, seed=2)
    print(f"CONTROL G9 {overhead_by_share(second, 144, P):.4f}", flush=True)

    hyperbolic = block_crossing("hyperbolic-900", "hyperbolic-3720", rs.HYPERBOLIC_GRID)
    print(f"RESULT G10 {hyperbolic:.5f}", flush=True)
    print(f"CONTROL G10 {block_crossing('toric-8', 'toric-16', rs.TORIC_GRID):.5f}", flush=True)

    print("\n# every new point: code, p, decoder, scaling, seed, role, failed blocks, shots, then"
          " rate per stored qubit and seconds per shot, or the share of stored qubits corrupted")
    new = {tuple(json.loads(line)["key"]) for line in rs.RATES.open()}
    for key in sorted(new, key=str):
        row = rs._done[key]
        if key[5] == "share":
            tail = f"share {row['lost'] / row['shots'] / row['k']:.3e}"
        else:
            tail = f"{rs.rate_of(row):.3e} {row['seconds_per_shot']:.2e}"
        print("#", *key, row["failures"], row["shots"], tail)
    print("\n# the share sampler's failed blocks against capacity.py's, same code and noise")
    for name, scaling in (("toric-12", None),):
        mine = share_point(name, P, "matching", scaling, 1)
        theirs = rs.point(name, P, "matching", scaling, 1)
        print(f"# {name} p={P}: share sampler {mine['failures']}/{mine['shots']} = "
              f"{mine['failures'] / mine['shots']:.5f}; capacity.py {theirs['failures']}/"
              f"{theirs['shots']} = {theirs['failures'] / theirs['shots']:.5f}")


if __name__ == "__main__":
    main()
