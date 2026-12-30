# ruff: noqa: E501
"""The scan of the orders that orders-predictions.md seals: prints RESULT and CONTROL lines.

    python examples/qec-efficiency/run_orders.py > orders-results.txt

It runs no search: pod/orders_points.py does the lots and leaves them in orders-rates.jsonl. An
order's bound in a search is the smaller of its two kinds' (bit flips, phase flips). A code's
second-searched orders are order 0 and the three with the highest scan bounds; such an order's
final bound is the smaller of its scan bound and its second search's. Its gain is its final bound
less order 0's; a code's gain is the largest among its three; a code's wobble is the difference
between order 0's two searches. A line whose codes are not all searched twice is left open.
"""

from __future__ import annotations

import json
from pathlib import Path

HERE = Path(__file__).resolve().parent
RATES = HERE / "orders-rates.jsonl"
GROSS = "bicycle-144-12-12"
CENSUS = ("bicycle-294-10-20", "bicycle-310-10-22", "bicycle-384-12-24")
PUBLISHED = ("bicycle-288-12-18", "bicycle-360-12-24")
ROWS: list[dict] = []


def load() -> list[dict]:
    return [json.loads(line) for line in RATES.open() if line.strip()]


def bounds(code: str, kind: str) -> dict[int, int]:
    """Each order's bound in one search (`scan` or `again`), where both kinds of error are on file."""
    found: dict[int, dict[str, int]] = {}
    for row in ROWS:
        if row["kind"] == kind and row["code"] == code:
            found.setdefault(row["order"], {})[row["basis"]] = row["bound"]
    return {index: min(both.values()) for index, both in found.items() if len(both) == 2}


def final(code: str) -> dict[int, int]:
    scan, again = bounds(code, "scan"), bounds(code, "again")
    return {index: min(scan[index], again[index]) for index in again}


def done(code: str) -> bool:
    return len(bounds(code, "scan")) == 36 and len(bounds(code, "again")) == 4 and 0 in bounds(code, "again")


def gains(code: str) -> dict[int, int]:
    last = final(code)
    return {index: last[index] - last[0] for index in last if index != 0}


def gain(code: str) -> int:
    return max(gains(code).values())


def wobble(code: str) -> int:
    return abs(bounds(code, "scan")[0] - bounds(code, "again")[0])


def line(name: str, needs: tuple[str, ...], result, control) -> None:
    short = [code for code in needs if not done(code)]
    if short:
        print(f"# OPEN {name}: not searched twice: {', '.join(short)}")
        return
    print(f"RESULT {name} {result()}")
    if control is not None:
        print(f"CONTROL {name} {control()}")


def main() -> None:
    ROWS.extend(load())
    big = "bicycle-384-12-24"
    line("D3", (GROSS,), lambda: abs(final(GROSS)[0] - 10), None)
    line("P1", (GROSS,), lambda: sum(g > 0 for g in gains(GROSS).values()), None)
    line("P2", (big,), lambda: gain(big), lambda: wobble(big))
    line("P3", CENSUS, lambda: sum(gain(c) >= 1 for c in CENSUS), lambda: sum(wobble(c) >= 1 for c in CENSUS))
    line("P4", (*CENSUS, *PUBLISHED),
         lambda: max(gain(c) for c in CENSUS) - max(gain(c) for c in PUBLISHED),
         lambda: max(wobble(c) for c in CENSUS) - max(wobble(c) for c in PUBLISHED))  # fmt: skip

    codes = sorted({row["code"] for row in ROWS})
    print("\n# seeds: code, kind of error, operators found, their smallest size, used of the smallest and of the larger")
    for row in ROWS:
        if row["kind"] == "seeds":
            print(f"# {row['code']:22s} {row['basis']}  {row['found']:5d}  {row['least']:3d}  {row['smallest_used']:4d} {row['larger_used']:4d}")
    print("\n# the scan: for each code its 36 orders' bounds (the smaller of the two kinds'), order 0 first")
    for code in codes:
        scan = bounds(code, "scan")
        if scan:
            print(f"# {code:22s} " + " ".join(f"{scan.get(index, 0):2d}" for index in range(36)))
    print("\n# the scan by kind: code, order, naming, bit flips (seeded, from nothing), phase flips (seeded, from nothing)")
    table: dict[tuple, dict[str, dict]] = {}
    for row in ROWS:
        if row["kind"] == "scan":
            table.setdefault((row["code"], row["order"]), {})[row["basis"]] = row
    for (code, index), both in sorted(table.items()):
        if len(both) == 2:
            z, x = both["Z"], both["X"]
            print(f"# {code:22s} {index:2d} {z['naming']}  Z {z['bound']:2d} ({z['seeded']}, {z['unseeded']})  X {x['bound']:2d} ({x['seeded']}, {x['unseeded']})")
    print("\n# the second search: code, order, naming, scan bound, second bound, final bound, gain over order 0")
    for code in codes:
        if not bounds(code, "again"):
            continue
        scan, again, last = bounds(code, "scan"), bounds(code, "again"), final(code)
        names = {row["order"]: row["naming"] for row in ROWS if row["kind"] == "again" and row["code"] == code}
        for index in sorted(again):
            print(f"# {code:22s} {index:2d} {names[index]}  {scan[index]:2d}  {again[index]:2d}  {last[index]:2d}  "
                  + (f"{last[index] - last[0]:+d}" if 0 in last else "?"))


if __name__ == "__main__":
    main()
