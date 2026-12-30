# ruff: noqa: E501
"""The test of the count that rule-predictions.md seals: prints RESULT and CONTROL lines.

    python examples/qec-efficiency/run_rule.py > rule-results.txt

It runs nothing: pod/rule_points.py does the lots and leaves the twelve codes' rows in
rule-rates.jsonl. A group is one code with one pair of terms; a fresh group is one whose circuit
had not been searched before the predictions were sealed. A line is left open (`# OPEN`) until
all twelve codes are on file.
"""

from __future__ import annotations

import json
from pathlib import Path

HERE = Path(__file__).resolve().parent
RATES = HERE / "rule-rates.jsonl"
CODES = 12


def main() -> None:
    rows = [json.loads(line) for line in RATES.open() if line.strip()]
    if len(rows) < CODES:
        for name in ("D4", "R1", "R2", "R3"):
            print(f"# OPEN {name}: {len(rows)} of {CODES} codes on file")
    else:
        groups = [(row, group) for row in rows for group in row["groups"]]
        fresh = [group for _, group in groups if group["fresh"]]
        print(f"RESULT D4 {sum(not group['proof_holds'] for _, group in groups)}")
        print(f"RESULT R1 {sum(g['search'] == g['count'] for g in fresh) / len(fresh):.5f}")
        passed = 0
        for row in rows:
            six = row["groups"]
            for k, group in enumerate(six):
                if group["fresh"]:
                    passed += group["search"] == six[(k + 1) % 6]["count"]
        print(f"CONTROL R1 {passed / len(fresh):.5f}")
        print(f"RESULT R2 {max(g['count'] - g['search'] for g in fresh)}")
        right, chance = 0, 0.0
        for row in rows:
            six = row["groups"]
            top = max(g["search"] for g in six)
            first = max(six, key=lambda g: g["count"])  # the first of the highest counts
            right += first["search"] == top
            chance += sum(g["search"] == top for g in six) / 6
        print(f"RESULT R3 {right / len(rows):.5f}")
        print(f"CONTROL R3 {chance / len(rows):.5f}")

    print("\n# every group: code, its distance, pair, step, the count, its fault set (holds or not), the search"
          " (seeded, from nothing), fresh or searched before, and how the two compare")
    for row in sorted(rows, key=lambda r: (r["n"], r["code"])):
        for g in row["groups"]:
            how = "same" if g["search"] == g["count"] else (f"search {g['count'] - g['search']} lower" if g["search"] < g["count"] else f"search {g['search'] - g['count']} HIGHER: the count is the better limit")
            print(f"# {row['code']:20s} d={row['d']:2d}  {g['pair']}  step {tuple(g['step'])!s:9s}  count {g['count']:2d} "
                  f"({'holds' if g['proof_holds'] else 'FAILS'})  search {g['search']:2d} ({g['seeded']}, {g['unseeded']})  "
                  f"{'fresh' if g['fresh'] else 'before'}  {how}")
    print("\n# seeds: code, operators found, their smallest size (the code's distance if the hunt reached it), used")
    for row in sorted(rows, key=lambda r: (r["n"], r["code"])):
        print(f"# {row['code']:20s} found {row['found']:4d}  smallest {row['least']:2d} (d = {row['d']})  used {row['used']}")


if __name__ == "__main__":
    main()
