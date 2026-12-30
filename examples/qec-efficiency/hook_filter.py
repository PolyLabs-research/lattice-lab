# ruff: noqa: E501
"""A look, with no status: the census's frontier ranked by what the circuit leaves of each code.

    python examples/qec-efficiency/hook_filter.py > hook-filter.txt

Reads filter-rates.jsonl (pod/rule_points.py): for every frontier code of 100 qubits or more, the
count of hooks.py for its six pairs of terms. A code's "kept" figure is the best of the six: an
upper limit on the bit-flip distance of the best circuit of the paper's shape for it. The census
ranks codes by k d^2 / n; here the same with kept in place of d. Kept is a limit from one kind of
fault, so a code can be worse than its figure, never better by this mechanism.
"""

from __future__ import annotations

import json
from collections import Counter
from pathlib import Path

HERE = Path(__file__).resolve().parent
RATES = HERE / "filter-rates.jsonl"


def main() -> None:
    rows = [json.loads(line) for line in RATES.open() if line.strip()]
    ok = [row for row in rows if row["least"] == row["d"]]
    print(f"{len(rows)} frontier codes of 100 qubits or more; for {len(ok)} the hunt for small operators reached the code's distance")
    print(f"(the other {len(rows) - len(ok)} are left out below: their counts rest on operators larger than the smallest)")
    print(f"fault sets written down for each code's best pair: {sum(row['best_proof_holds'] for row in rows)} of {len(rows)} hold\n")

    loss = Counter(row["d"] - row["best"] for row in ok)
    print("A. How much of its distance the best pair leaves (distance less kept): codes")
    for lost in sorted(loss):
        print(f"   {lost:2d} lost: {loss[lost]:4d}")
    worst = Counter(row["d"] - min(row["counts"].values()) for row in ok)
    print("   and with the worst of the six pairs: " + ", ".join(f"{lost} lost: {worst[lost]}" for lost in sorted(worst)))

    def kept_score(row: dict) -> float:
        return row["k"] * row["best"] ** 2 / row["n"]

    print("\nB. The frontier by k x kept^2 / n (the census's score with kept for d), the best presentation of each code first")
    print(f"   {'code':16s} {'torus':7s} {'d':>3s} {'kept':>4s} {'pair':5s} {'score':>6s} {'kept score':>10s}  {'six counts':32s} best mixed  A; B")
    seen = set()
    for row in sorted(ok, key=lambda r: (-kept_score(r), r["n"])):
        key = (row["code"], row["torus"])
        if key in seen:
            continue
        seen.add(key)
        if len(seen) > 45:
            break
        six = " ".join(f"{row['counts'][name]:2d}" for name in ("A1A2", "A1A3", "A2A3", "B1B2", "B1B3", "B2B3"))
        print(f"   {row['code']:16s} {row['torus']:7s} {row['d']:3d} {row['best']:4d} {row['best_pair']:5s} {row['score']:6.2f} "
              f"{kept_score(row):10.2f}  {six:32s} {max(row['mixed'].values()):3d}        {row['A_text']}; {row['B_text']}")

    print("\nC. Codes that keep their whole distance with some pair (kept = d), 200 qubits or more, by the census's score")
    full = sorted((row for row in ok if row["best"] == row["d"] and row["n"] >= 200), key=lambda r: -r["score"])
    for row in full[:30]:
        print(f"   {row['code']:16s} {row['torus']:7s} score {row['score']:6.2f}  pair {row['best_pair']}  {row['A_text']}; {row['B_text']}")
    print(f"   ({len(full)} in all)")

    print("\nD. The same code written on different tori: does the presentation change what is kept?")
    by_code: dict[str, list[dict]] = {}
    for row in ok:
        by_code.setdefault(row["code"], []).append(row)
    differ = [(code, sorted({r["best"] for r in found})) for code, found in by_code.items() if len({r["best"] for r in found}) > 1]
    print(f"   {sum(len(found) > 1 for found in by_code.values())} sets of parameters have more than one entry; in {len(differ)} of them kept differs")
    for code, values in sorted(differ, key=lambda item: -(item[1][-1] - item[1][0]))[:15]:
        print(f"   {code:16s} kept from {values[0]} to {values[-1]}")


if __name__ == "__main__":
    main()
