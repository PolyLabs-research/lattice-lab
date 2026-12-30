# ruff: noqa: E501
"""The circuit-noise run that circuit-predictions.md seals: prints RESULT and CONTROL lines.

    python examples/qec-efficiency/run_circuit.py > circuit-results.txt

It runs no simulation: pod/circuit_points.py does the lots and leaves them in circuit-rates.jsonl.
Here they are added up as the sealed file says. A block's failure P is (failures + 0.5) /
(shots + 1); a surface code's is 1 - (1 - P_Z)(1 - P_X); the rate per cycle is 1 - (1 - P)^(1/12)
and the rate, per cycle and per stored qubit, 1 - (1 - rate per cycle)^(1/k). A line whose codes
have too few shots is left open: it prints `# OPEN` and no RESULT.
"""

from __future__ import annotations

import json
from pathlib import Path

HERE = Path(__file__).resolve().parent
RATES = HERE / "circuit-rates.jsonl"
CYCLES = 12
PAPER_GROSS = 0.0155  # the paper's fitted curve for the gross code at p = 0.005, per cycle
GROSS = "bicycle-144-12-12"
CENSUS = ("bicycle-294-10-20", "bicycle-310-10-22", "bicycle-384-12-24")
PUBLISHED = (GROSS, "bicycle-288-12-18", "bicycle-360-12-24")
SIDES = (4, 6, 8, 10, 12, 16)
SURFACE_LOTS = {"toric": 10, "hyperbolic": 4}  # lots a basis in the plan
ENOUGH = 1500  # shots, for a bicycle or two-block code


def load() -> list[dict]:
    return [json.loads(line) for line in RATES.open() if line.strip()]


ROWS: list[dict] = []


def lots(code: str, basis: str, parity: int | None = None) -> list[dict]:
    return [row for row in ROWS if row["code"] == code and row["basis"] == basis
            and (parity is None or row["seed"] % 2 == parity)]  # fmt: skip


def block(code: str, basis: str, parity: int | None = None) -> float:
    found = lots(code, basis, parity)
    failures = sum(row["failures"] for row in found)
    shots = sum(row["shots"] for row in found)
    return (failures + 0.5) / (shots + 1)


def is_surface(code: str) -> bool:
    return code.startswith(("toric", "hyperbolic"))


def failure(code: str, parity: int | None = None) -> float:
    """The block's failure over the 12 cycles, either kind of error."""
    if is_surface(code):
        return 1 - (1 - block(code, "Z", parity)) * (1 - block(code, "X", parity))
    return block(code, "both", parity)


def per_cycle(code: str, parity: int | None = None) -> float:
    return 1 - (1 - failure(code, parity)) ** (1 / CYCLES)


def k_of(code: str) -> int:
    return next(row["k"] for row in ROWS if row["code"] == code)


def rate(code: str, parity: int | None = None) -> float:
    return 1 - (1 - per_cycle(code, parity)) ** (1 / k_of(code))


def enough(code: str) -> bool:
    if is_surface(code):
        need = SURFACE_LOTS[code.split("-")[0]] / 2
        return all(len(lots(code, basis)) >= need for basis in ("Z", "X"))
    return sum(row["shots"] for row in lots(code, "both")) >= ENOUGH


def seconds(code: str, parity: int | None = None) -> float:
    """Seconds inside the decoder for one shot; a surface code's two bases added."""
    total = 0.0
    for basis in ("Z", "X") if is_surface(code) else ("both",):
        found = lots(code, basis, parity)
        total += sum(row["decode_seconds"] for row in found) / sum(row["shots"] for row in found)
    return total


def overhead(reference: float, cost: float, parity: int | None = None) -> float:
    """Qubits per stored qubit (helpers counted: 2 L^2) of the smallest toric code that does at
    least as well as the reference, over the reference's own."""
    for side in SIDES:
        if rate(f"toric-{side}", parity) <= reference:
            return 2 * side * side / cost
    return 2 * SIDES[-1] ** 2 / cost


def line(name: str, needs: tuple[str, ...], result, control) -> None:
    short = [code for code in needs if not enough(code)]
    if short:
        print(f"# OPEN {name}: too few shots of {', '.join(short)}")
        return
    print(f"RESULT {name} {result():.5f}")
    if control is not None:
        print(f"CONTROL {name} {control():.5f}")


def main() -> None:
    ROWS.extend(load())
    big, tb = "bicycle-384-12-24", "two-block-384-14-16"
    line("D2", (GROSS,), lambda: abs(per_cycle(GROSS) / PAPER_GROSS - 1), None)
    line("H1", (big, GROSS), lambda: rate(big) / rate(GROSS), lambda: rate(GROSS, 1) / rate(GROSS, 0))
    line("H2", (*CENSUS, *PUBLISHED),
         lambda: min(rate(c) for c in CENSUS) / min(rate(c) for c in PUBLISHED),
         lambda: rate("bicycle-360-12-24", 1) / rate("bicycle-360-12-24", 0))  # fmt: skip
    line("H3", (tb, big), lambda: rate(tb) / rate(big), lambda: rate(big, 1) / rate(big, 0))
    toric = tuple(f"toric-{side}" for side in SIDES)
    line("H4", (GROSS, *toric), lambda: overhead(rate(GROSS), 24),
         lambda: overhead(rate("toric-12", 1), 288, 0))  # fmt: skip
    line("H5", ("hyperbolic-330", "hyperbolic-900", "toric-8", "toric-12"),
         lambda: per_cycle("hyperbolic-900") / per_cycle("hyperbolic-330"),
         lambda: per_cycle("toric-12") / per_cycle("toric-8"))  # fmt: skip
    line("H6", (GROSS, "toric-12"), lambda: seconds(GROSS) / seconds("toric-12"),
         lambda: seconds(GROSS, 1) / seconds(GROSS, 0))  # fmt: skip

    print("\n# every code: qubits per stored qubit (helpers counted), lots, failed blocks of shots"
          " (a surface code: bit flips, then phase flips), the block's rate per cycle, the rate"
          " per cycle and stored qubit, decoding seconds a shot")
    for code in sorted({row["code"] for row in ROWS}, key=lambda c: (is_surface(c), k_of(c), c)):
        first = next(row for row in ROWS if row["code"] == code)
        cost = (first["n"] + first["checks"]) / first["k"]
        counts = []
        for basis in ("Z", "X") if is_surface(code) else ("both",):
            found = lots(code, basis)
            counts.append(f"{sum(r['failures'] for r in found)}/{sum(r['shots'] for r in found)}")
        many = len(lots(code, "Z" if is_surface(code) else "both"))
        print(f"# {code:22s} {cost:6.1f} {many:4d}  {' '.join(counts):24s} {per_cycle(code):.3e}"
              f"  {rate(code):.3e}  {seconds(code):.2e}")


if __name__ == "__main__":
    main()
