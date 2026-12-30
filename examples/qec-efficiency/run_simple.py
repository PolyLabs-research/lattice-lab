"""The simple-noise run that efficiency-predictions.md seals: prints RESULT and CONTROL lines.

    python examples/qec-efficiency/run_simple.py > simple-results.txt      # resumable

Every point's counts go to simple-rates.jsonl as they finish, and a second start reads them back.
RUN-PLAN.md fixes the decoder settings, shots and seeds.
"""

from __future__ import annotations

import json
import math
import statistics
import sys
from pathlib import Path

import capacity
import catalogue

HERE = Path(__file__).resolve().parent
RATES = HERE / "simple-rates.jsonl"
SCALINGS = (0.5, 0.625)
STOP = {"matching": (400, 2_000_000), "bposd": (200, 200_000)}
TORIC_GRID = (0.07, 0.08, 0.09, 0.10, 0.11, 0.12)
HYPERBOLIC_GRID = (0.01, 0.015, 0.02, 0.025, 0.03, 0.035, 0.04, 0.045, 0.05, 0.06)
PUBLISHED = ("bicycle-72-12-6", "bicycle-90-8-10", "bicycle-108-8-10", "bicycle-144-12-12",
             "bicycle-288-12-18", "bicycle-360-12-24")  # fmt: skip
CENSUS = ("bicycle-294-10-20", "bicycle-310-10-22", "bicycle-384-12-24")

_done: dict[tuple, dict] = {}


def _load() -> None:
    if RATES.exists():
        for line in RATES.open():
            row = json.loads(line)
            _done[tuple(row["key"])] = row


def point(name: str, p: float, decoder: str, scaling: float | None, seed: int, role: str = "rate",
          shots: int | None = None) -> dict:  # fmt: skip
    """One (code, noise, decoder, seed): counts and decoding time, from the file or a fresh run."""
    key = (name, p, decoder, scaling, seed, role)
    if key not in _done:
        chosen = "matching" if decoder == "matching" else capacity.settings(
            "bposd", ms_scaling_factor=scaling)  # fmt: skip
        most_failures, most_shots = STOP[decoder]
        found = capacity.failures(
            catalogue.get(name), p, shots=shots or most_shots, decoder=chosen, seed=seed,
            max_failures=None if shots else most_failures,
        )
        row = {
            "key": list(key),
            "shots": found["shots"],
            "failures": found["either_failures"],
            "x": found["x_failures"],
            "z": found["z_failures"],
            "seconds_per_shot": found["seconds_per_shot"],
            "k": found["k"],
            "n": found["n"],
        }
        _done[key] = row
        with RATES.open("a") as out:
            out.write(json.dumps(row) + "\n")
        print(f"# {name} p={p} {decoder} {scaling} seed {seed} {role}: {row['failures']} of "
              f"{row['shots']}", file=sys.stderr, flush=True)  # fmt: skip
    return _done[key]


def rate_of(row: dict) -> float:
    """Per stored qubit, with the block's rate taken as (failures + 0.5) / (shots + 1)."""
    block = (row["failures"] + 0.5) / (row["shots"] + 1)
    return 1 - (1 - block) ** (1 / row["k"])


def rate(name: str, p: float, seed: int = 1) -> tuple[float, float | None]:
    """A code's rate at p, and for BP-OSD the scaling that gave it (the lower of the two)."""
    if catalogue.get(name).family in ("toric", "hyperbolic"):
        return rate_of(point(name, p, "matching", None, seed)), None
    both = [(rate_of(point(name, p, "bposd", s, seed)), s) for s in SCALINGS]
    return min(both)


def crossing(small: str, large: str, grid) -> float:
    """Where the larger code stops failing less often than the smaller (as the sealed file says)."""
    logs = [math.log(rate(large, p)[0] / rate(small, p)[0]) for p in grid]
    if logs[0] >= 0:
        return grid[0]
    points = list(zip(grid, logs, strict=True))
    for (p0, r0), (p1, r1) in zip(points, points[1:], strict=False):
        if r0 < 0 <= r1:
            return p0 + (p1 - p0) * (-r0) / (r1 - r0)
    return grid[-1] + 0.01  # better everywhere on the grid: above it


def overhead_ratio(reference_rate: float, reference_cost: float, p: float) -> float:
    """Qubits per stored qubit of the smallest toric code that fails no more often than the
    reference, over the reference's own."""
    sides = (6, 8, 10, 12, 16, 20)
    for side in sides:
        if rate(f"toric-{side}", p)[0] <= reference_rate:
            return side * side / reference_cost
    return sides[-1] ** 2 / reference_cost


def main() -> None:
    _load()
    toric = crossing("toric-8", "toric-16", TORIC_GRID)
    print(f"RESULT D1 {abs(toric - 0.103):.5f}   # toric crossing {toric:.4f}")
    hyperbolic = crossing("hyperbolic-330", "hyperbolic-900", HYPERBOLIC_GRID)
    print(f"RESULT G1 {hyperbolic:.5f}")
    print(f"CONTROL G1 {toric:.5f}")

    gross, gross_scaling = rate("bicycle-144-12-12", 0.05)
    big = rate("bicycle-384-12-24", 0.05)[0]
    print(f"RESULT G2 {big / gross:.5f}")
    print(f"CONTROL G2 {rate('bicycle-108-8-10', 0.05)[0] / rate('bicycle-90-8-10', 0.05)[0]:.5f}")

    print(f"RESULT G3 {overhead_ratio(gross, 12, 0.05):.4f}")
    second = rate_of(point("toric-12", 0.05, "matching", None, 2))
    print(f"CONTROL G3 {overhead_ratio(second, 144, 0.05):.4f}")

    print(f"RESULT G4 {rate('two-block-384-14-16', 0.05)[0] / big:.5f}")
    print(f"CONTROL G4 {rate('bicycle-360-12-24', 0.05)[0] / big:.5f}")

    times: dict[str, list[float]] = {"gross1": [], "toric": [], "gross2": []}
    for round_ in range(3):
        role = f"timing-{round_}"
        times["gross1"].append(point("bicycle-144-12-12", 0.05, "bposd", gross_scaling, 1, role,
                                     20000)["seconds_per_shot"])  # fmt: skip
        times["toric"].append(point("toric-12", 0.05, "matching", None, 1, role,
                                    20000)["seconds_per_shot"])  # fmt: skip
        times["gross2"].append(point("bicycle-144-12-12", 0.05, "bposd", gross_scaling, 2, role,
                                     20000)["seconds_per_shot"])  # fmt: skip
    median = {key: statistics.median(values) for key, values in times.items()}
    print(f"RESULT G5 {median['gross1'] / median['toric']:.4f}")
    print(f"CONTROL G5 {median['gross1'] / median['gross2']:.4f}")

    best_census = min(rate(name, 0.06)[0] for name in CENSUS)
    best_published = min(rate(name, 0.06)[0] for name in PUBLISHED)
    print(f"RESULT G6 {best_census / best_published:.5f}")
    again = min(rate_of(point("bicycle-360-12-24", 0.06, "bposd", s, 2)) for s in SCALINGS)
    print(f"CONTROL G6 {again / rate('bicycle-360-12-24', 0.06)[0]:.5f}")

    print(f"RESULT G7 {rate('hyperbolic-900', 0.01)[0] / rate('toric-4', 0.01)[0]:.5f}")
    second = rate_of(point("toric-4", 0.01, "matching", None, 2))
    print(f"CONTROL G7 {second / rate('toric-4', 0.01)[0]:.5f}")

    print("\n# every point: code, p, decoder, scaling, seed, role, failed blocks, shots, rate per"
          " stored qubit, decoding seconds per shot")  # fmt: skip
    for key, row in sorted(_done.items(), key=lambda item: str(item[0])):
        print("#", *key, row["failures"], row["shots"], f"{rate_of(row):.3e}",
              f"{row['seconds_per_shot']:.2e}")  # fmt: skip


if __name__ == "__main__":
    main()
