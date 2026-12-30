"""A look, with no status: every code's failure rate against its cost in qubits, at lower noise.

    python examples/qec-efficiency/frontier.py > frontier.txt     # resumable

run_simple.py answers the sealed questions at p = 0.05 and 0.06, where failures are easy to count.
This asks the wider one at p = 0.01, 0.02 and 0.03: for each cost in qubits per stored qubit, which
code fails least. The same simulator, decoders and settings; more shots, since failures are rarer.
A code with no failure in its shots is given as "below" the rate that three failures would be.
"""

from __future__ import annotations

from pathlib import Path

import catalogue
import run_simple as rs

HERE = Path(__file__).resolve().parent
NOISE = (0.01, 0.02, 0.03)
CODES = (
    "toric-4", "toric-6", "toric-8", "toric-10", "toric-12", "toric-16", "toric-20",
    "hyperbolic-30", "hyperbolic-90", "hyperbolic-330", "hyperbolic-900", "hyperbolic-3720",
    "hyperbolic-hexagon-324",
    "bicycle-72-12-6", "bicycle-90-8-10", "bicycle-108-8-10", "bicycle-144-12-12",
    "bicycle-288-12-18", "bicycle-360-12-24", "bicycle-294-10-20", "bicycle-310-10-22",
    "bicycle-384-12-24", "two-block-384-14-16", "two-block-336-10-14",
)  # fmt: skip


def main() -> None:
    rs.RATES = HERE / "frontier-rates.jsonl"
    rs.STOP = {"matching": (400, 4_000_000), "bposd": (200, 1_000_000)}
    rs._load()
    print("code, qubits per stored qubit (data only; with one helper per check), then for each p:"
          " rate per stored qubit (failed blocks / shots)")  # fmt: skip
    for name in CODES:
        code = catalogue.get(name)
        cost = code.n / code.k
        helpers = (code.n + code.hx.shape[0] + code.hz.shape[0]) / code.k
        cells = []
        for p in NOISE:
            if code.family in ("toric", "hyperbolic"):
                rows = [rs.point(name, p, "matching", None, 1)]
            else:
                rows = [rs.point(name, p, "bposd", s, 1) for s in rs.SCALINGS]
            row = min(rows, key=rs.rate_of)
            if row["failures"] == 0:
                bound = 1 - (1 - 3 / row["shots"]) ** (1 / row["k"])
                cells.append(f"p={p}: below {bound:.1e} (0/{row['shots']})")
            else:
                cells.append(f"p={p}: {rs.rate_of(row):.2e} ({row['failures']}/{row['shots']})")
        print(f"{name:24s} {cost:6.1f} {helpers:6.1f}   " + "   ".join(cells), flush=True)


if __name__ == "__main__":
    main()
