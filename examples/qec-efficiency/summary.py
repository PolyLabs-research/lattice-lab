# ruff: noqa: E501
"""The tables of README.md, from the counts on file. A look: it runs no simulation.

    python examples/qec-efficiency/summary.py > summary.txt

Reads simple-rates.jsonl (the sealed run), followup-rates.jsonl (the sealed follow-up) and
frontier-rates.jsonl (the wider look). A rate is per stored qubit, 1 - (1 - P)^(1/k) with the
block's P taken as (failures + 0.5) / (shots + 1); for BP-OSD it is the lower of the two scalings.
"""

from __future__ import annotations

import json
from pathlib import Path

import catalogue

HERE = Path(__file__).resolve().parent
TORIC = (4, 6, 8, 10, 12, 16, 20)


def load() -> dict[tuple, dict]:
    rows = {}
    for name in ("simple-rates.jsonl", "followup-rates.jsonl", "frontier-rates.jsonl"):
        for line in (HERE / name).open():
            row = json.loads(line)
            key = tuple(row["key"])
            if key[5] in ("rate", "share") and (
                key not in rows or row["shots"] > rows[key]["shots"]
            ):
                rows[key] = row
    return rows


ROWS = load()


def per_qubit(row: dict) -> float:
    block = (row["failures"] + 0.5) / (row["shots"] + 1)
    return 1 - (1 - block) ** (1 / row["k"])


def best(name: str, p: float, kind: str = "rate") -> dict | None:
    """The code's row at p with seed 1: for BP-OSD the scaling with the lower rate."""
    found = [
        row
        for key, row in ROWS.items()
        if key[0] == name and key[1] == p and key[4] == 1 and key[5] == kind
    ]  # noqa: E501
    if not found:
        return None
    if kind == "share":
        return min(found, key=lambda row: row["lost"] / row["shots"])
    return min(found, key=per_qubit)


def shown(row: dict | None) -> str:
    if row is None:
        return "-"
    if row["failures"] == 0:
        bound = 1 - (1 - 3 / row["shots"]) ** (1 / row["k"])
        return f"below {bound:.0e}"
    if row["failures"] >= 0.98 * row["shots"]:
        return "all fail"  # the formula says nothing once nearly every block fails
    few = "*" if row["failures"] < 20 else ""
    return f"{per_qubit(row):.1e}{few}"


def toric_match(target: float, p: float, kind: str = "rate") -> str:
    """The smallest toric code on file that does at least as well as the target at p."""
    for side in TORIC:
        row = best(f"toric-{side}", p, kind)
        if row is None:
            continue
        value = row["lost"] / row["shots"] / row["k"] if kind == "share" else per_qubit(row)
        if row["failures"] >= 20 and value <= target:
            return f"side {side} ({side * side} qubits per stored qubit)"
    return "none on file with 20 failures"


def main() -> None:
    print(
        "A. Every code: qubits per stored qubit, then the rate per stored qubit at each noise level."
    )
    print(
        "   (* fewer than 20 failed blocks; 'below' = no failure in the shots taken; - = not run)"
    )
    names = ["toric-4", "toric-6", "toric-8", "toric-10", "toric-12", "toric-16", "toric-20",
             "hyperbolic-30", "hyperbolic-90", "hyperbolic-330", "hyperbolic-900", "hyperbolic-3720",
             "hyperbolic-hexagon-324", "bicycle-72-12-6", "bicycle-90-8-10", "bicycle-108-8-10",
             "bicycle-144-12-12", "bicycle-288-12-18", "bicycle-294-10-20", "bicycle-310-10-22",
             "bicycle-360-12-24", "bicycle-384-12-24", "two-block-336-10-14", "two-block-384-14-16"]  # fmt: skip
    noise = (0.01, 0.02, 0.03, 0.04, 0.05, 0.06)
    print(
        f"   {'code':24s} {'[[n,k,d]]':>15s} {'cost':>6s}  "
        + "  ".join(f"{f'p={p}':>11s}" for p in noise)
    )
    for name in names:
        code = catalogue.get(name)
        cells = "  ".join(f"{shown(best(name, p)):>11s}" for p in noise)
        print(
            f"   {name:24s} {f'[[{code.n},{code.k},{code.d}]]':>15s} {code.n / code.k:6.1f}  {cells}"
        )

    print(
        "\nB. The plain torus code that does as well as the gross code [[144,12,12]] (12 qubits per stored qubit)."
    )
    for p in (0.02, 0.03, 0.05):
        gross = best("bicycle-144-12-12", p)
        print(
            f"   p={p}: the gross code {per_qubit(gross):.1e}; matched by toric {toric_match(per_qubit(gross), p)}"
        )
    gross = best("bicycle-144-12-12", 0.04, "share")
    block = (gross["failures"] + 0.5) / (gross["shots"] + 1)
    usual = 1 - (1 - block) ** (1 / 12)
    share = gross["lost"] / gross["shots"] / 12
    print(
        f"   p=0.04, the usual count: the gross code {usual:.1e}; matched by toric "
        f"{toric_match(usual, 0.04, 'share')}  (a toric block's rate and share differ by under 3%)"
    )
    print(
        f"   p=0.04, the share of stored qubits corrupted: the gross code {share:.1e}; matched by toric "
        f"{toric_match(share, 0.04, 'share')}"
    )

    print(
        "\nC. The largest hyperbolic surface code [[7440,746,12]] (10.0 qubits per stored qubit) against the torus."
    )
    for p in (0.01, 0.02, 0.03):
        big = best("hyperbolic-3720", p)
        print(
            f"   p={p}: {per_qubit(big):.1e}; matched by toric {toric_match(per_qubit(big), p)}; "
            f"the gross code {shown(best('bicycle-144-12-12', p))}"
        )

    print(
        "\nD. The two 384-qubit codes: the torus's [[384,12,24]] and the hyperbolic symmetries' [[384,14,16]]."
    )
    for p in (0.03, 0.04, 0.05):
        a, b = best("bicycle-384-12-24", p), best("two-block-384-14-16", p)
        print(
            f"   p={p}: torus {per_qubit(a):.2e} ({a['failures']}/{a['shots']}); hyperbolic symmetries "
            f"{per_qubit(b):.2e} ({b['failures']}/{b['shots']}); ratio {per_qubit(b) / per_qubit(a):.2f}"
        )

    print("\nE. Whole blocks: the share of blocks that fail (what published thresholds count).")
    print(
        f"   {'p':>6s} "
        + " ".join(
            f"{name:>16s}" for name in ("hyperbolic-330", "hyperbolic-900", "hyperbolic-3720")
        )
    )
    for p in (0.01, 0.015, 0.02, 0.025, 0.03, 0.035, 0.04):
        cells = []
        for name in ("hyperbolic-330", "hyperbolic-900", "hyperbolic-3720"):
            row = best(name, p)
            cells.append(f"{(row['failures'] + 0.5) / (row['shots'] + 1):16.5f}")
        print(f"   {p:6.3f} " + " ".join(cells))

    print("\nF. Working out one correction: seconds per block, and per stored qubit.")
    for name, p in (("toric-12", 0.03), ("hyperbolic-3720", 0.03), ("bicycle-144-12-12", 0.03),
                    ("bicycle-384-12-24", 0.03), ("toric-12", 0.05), ("bicycle-144-12-12", 0.05),
                    ("bicycle-384-12-24", 0.05)):  # fmt: skip
        row = best(name, p)
        print(
            f"   {name:20s} p={p}: {row['seconds_per_shot']:.1e} s per block, "
            f"{row['seconds_per_shot'] / row['k']:.1e} s per stored qubit "
            f"({'matching' if row['key'][2] == 'matching' else 'BP-OSD'})"
        )

    circuit()


def circuit() -> None:
    """Table G: the circuit-noise run (circuit-rates.jsonl), added up as run_circuit.py does."""
    import math

    import run_circuit as rc

    if not rc.RATES.exists():
        return
    rc.ROWS.clear()
    rc.ROWS.extend(rc.load())
    codes = sorted({row["code"] for row in rc.ROWS}, key=lambda c: (rc.is_surface(c), c))
    cost = {}
    for code in codes:
        first = next(row for row in rc.ROWS if row["code"] == code)
        cost[code] = (first["n"] + first["checks"]) / first["k"]
    print("\nG. Circuit noise at p = 0.005, 12 cycles: qubits per stored qubit (helpers counted), failed blocks,")
    print("   the rate per cycle and stored qubit with its sampling error, decoding seconds a shot, and the")
    print("   smallest toric code on file that does at least as well.")
    toric = [c for c in codes if c.startswith("toric")]
    for code in sorted(codes, key=lambda c: (rc.is_surface(c), cost[c])):
        failed = sum(row["failures"] for row in rc.ROWS if row["code"] == code)
        shots = sum(row["shots"] for row in rc.ROWS if row["code"] == code)
        spread = rc.rate(code) / math.sqrt(max(failed, 1))
        match = ""
        if not rc.is_surface(code):
            sides = sorted(toric, key=lambda c: cost[c])
            found = next((c for c in sides if rc.rate(c) <= rc.rate(code)), None)
            match = f"  {found} at {cost[found]:.0f}: {cost[found] / cost[code]:.1f} times" if found else "  none"
            # the side between two sizes on file at which a toric code would have this rate, the
            # logarithm of the rate taken as straight in the side; its cost is 2 x side^2
            for small, large in zip(sides, sides[1:], strict=False):
                hi, lo = rc.rate(small), rc.rate(large)
                if lo <= rc.rate(code) <= hi:
                    a, b = int(small.split("-")[1]), int(large.split("-")[1])
                    side = a + (b - a) * math.log(hi / rc.rate(code)) / math.log(hi / lo)
                    match += f"; between sizes: side {side:.1f}, {2 * side * side:.0f}: {2 * side * side / cost[code]:.1f} times"
        print(f"   {code:22s} {cost[code]:6.1f}  {failed:7d} of {shots:8d}  {rc.rate(code):.2e} +- {spread:.0e}"
              f"  {rc.seconds(code):8.2e} s{match}")


if __name__ == "__main__":
    main()
