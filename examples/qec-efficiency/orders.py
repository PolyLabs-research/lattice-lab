"""The order of the gates: how far each of a code's 36 orders lets a circuit's faults undercut it.

    python examples/qec-efficiency/orders.py seeds CODE --seconds 60     # its own small operators
    python examples/qec-efficiency/orders.py one CODE ORDER BASIS --seeds FILE
    python examples/qec-efficiency/orders.py list                             # the 36 orders

**The 36 orders.** The paper's circuit visits a check's six qubits in a fixed order of the terms
A1, A2, A3, B1, B2, B3 (circuit_bb.PAPER). Which of a code's three A terms is called A1 is only
the order its source writes them in, and the same for B, so each of the 6 x 6 ways of naming them
gives a circuit of the paper's shape, and circuit_bb's rule says every one reads the checks. Order
0 is the catalogue's own naming, which is what every run so far has used.

**The measure** is an upper bound on the circuit's distance: the size of the smallest set of
faults found that trips no detector and changes something stored, in a one-cycle experiment (a
set found for one cycle is one for any number: circuit_bb.distance_bound_by_decoding says why).

**The search** differs from circuit_bb's, which starts from nothing and, on the large codes, does
not get down to the code's own distance in minutes. A code's smallest operators are known (they
are how its distance was found), and a circuit can only undercut them where one fault flips two
or three of an operator's qubits at once. So:

1. `seeds`: collect many of the code's own small operators (bit-flip kind and phase-flip kind),
   by the paper's hunt on the code's check matrix alone, where it is quick and reaches the
   distance. Kept: every one found of size up to the distance plus 2.
2. `one`: for an order and a kind, write each seed as that many single-qubit faults at the end
   of the cycle (a set that trips no detector and changes something stored, of the seed's size),
   then shrink it: take about half of its faults, ask the decoder for the fewest faults that
   trip the same detectors, put them in the half's place, keep the result if it is smaller and
   still changes something stored. Repeat until a run of tries brings nothing.

Whatever comes out is checked to trip no detector and to change something stored, so the bound is
sound however the search went; it can be too high, never too low.
"""

from __future__ import annotations

import argparse
import itertools
import json
import sys
import time
from pathlib import Path

import numpy as np
from ldpc import BpOsdDecoder
from scipy import sparse

HERE = Path(__file__).resolve().parent
if str(HERE) not in sys.path:
    sys.path.insert(0, str(HERE))

import catalogue  # noqa: E402
import circuit_bb as cb  # noqa: E402

PERMUTATIONS = list(itertools.permutations(range(3)))
SOLVER = {"error_rate": 0.01, "bp_method": "minimum_sum", "ms_scaling_factor": 0.0,
          "osd_method": "OSD_CS", "osd_order": 10}  # fmt: skip


def order(index: int) -> cb.Schedule:
    """The paper's schedule with the A terms renamed by one permutation and the B terms by
    another: index = 6 * (which permutation of A) + (which of B). 0 renames nothing."""
    a, b = PERMUTATIONS[index // 6], PERMUTATIONS[index % 6]
    in_x = {**{i: a[i] for i in range(3)}, **{3 + j: 3 + b[j] for j in range(3)}}
    in_z = {**{j: b[j] for j in range(3)}, **{3 + i: 3 + a[i] for i in range(3)}}
    plan = cb.Schedule(
        x=tuple(None if t is None else in_x[t] for t in cb.PAPER.x),
        z=tuple(None if t is None else in_z[t] for t in cb.PAPER.z),
    )
    assert cb.order_is_sound(plan), index
    return plan


def name_of(index: int) -> str:
    a, b = PERMUTATIONS[index // 6], PERMUTATIONS[index % 6]
    return "A" + "".join(str(i + 1) for i in a) + " B" + "".join(str(j + 1) for j in b)


# --- shrinking a set of faults --------------------------------------------------------------------


class Shrinker:
    """A decoding problem (check[d, f], flips[o, f]) and the moves that make a set of faults
    smaller without tripping a detector or ceasing to change something stored."""

    def __init__(self, check: sparse.spmatrix, flips: sparse.spmatrix, seed: int,
                 max_iter: int = 200):  # fmt: skip
        self.check, self.flips = check.tocsr(), flips.tocsr()
        self.rng = np.random.default_rng(seed)
        self.solver = BpOsdDecoder(self.check, max_iter=max_iter, **SOLVER)
        self.max_iter = max_iter

    def undetected(self, faults: np.ndarray) -> bool:
        quiet = not (self.check.dot(faults) & 1).any()
        return quiet and bool((self.flips.dot(faults) & 1).any())

    def shrink(self, faults: np.ndarray, patience: int = 30) -> np.ndarray:
        faults = faults.astype(np.uint8)
        tries = 0
        while tries < patience:
            tries += 1
            support = np.flatnonzero(faults)
            if support.size < 3:
                break
            size = int(self.rng.integers(max(1, support.size // 2 - 1), support.size // 2 + 2))
            half = np.zeros_like(faults)
            half[self.rng.choice(support, size=min(size, support.size - 1), replace=False)] = 1
            other = faults ^ half ^ self.solver.decode(self.check.dot(half) & 1).astype(np.uint8)
            if other.sum() < support.size and self.undetected(other):
                faults, tries = other, 0
        return faults

    def hunt(self, seconds: float, most: int | None = None) -> list[np.ndarray]:
        """The paper's hunt from nothing: every set found that goes undetected, shrunk."""
        rows, flip_rows = self.check.toarray(), self.flips.toarray()
        wanted = np.zeros(rows.shape[0] + 1, dtype=np.uint8)
        wanted[-1] = 1
        found, best, began = [], None, time.perf_counter()
        while time.perf_counter() - began < seconds and (most is None or len(found) < most):
            chosen = self.rng.integers(0, 2, size=flip_rows.shape[0])
            if not chosen.any():
                continue
            row = (chosen @ flip_rows + self.rng.integers(0, 2, size=rows.shape[0]) @ rows) & 1
            matrix = sparse.vstack([self.check, sparse.csr_matrix(row.astype(np.uint8))]).tocsr()
            faults = BpOsdDecoder(matrix, max_iter=self.max_iter // 2, **SOLVER).decode(wanted)
            faults = faults.astype(np.uint8)
            if not self.undetected(faults):
                continue
            if best is None or faults.sum() <= best + 3:
                faults = self.shrink(faults)
            best = int(faults.sum()) if best is None else min(best, int(faults.sum()))
            found.append(faults)
        return found


# --- the code's own small operators ---------------------------------------------------------------


def parts(code, basis: str):
    """For a kind of experiment: (the checks that see its harmful errors, the stored-qubit
    operators those errors change). Basis Z: bit flips, seen by the Z-type checks."""
    lx, lz = catalogue.logicals(code)
    if basis == "Z":
        return np.asarray(code.hz, dtype=np.uint8), np.asarray(lz, dtype=np.uint8)
    return np.asarray(code.hx, dtype=np.uint8), np.asarray(lx, dtype=np.uint8)


def shifts(code) -> np.ndarray:
    """The shifts of the torus as permutations of a bicycle code's qubits (one row each): a
    code, its checks and the paper's circuit all look the same after one, so an operator and its
    shifted copies are undercut alike and one of them is enough. A two-block code's own
    symmetries are not worked out here: it gets the one row that moves nothing."""
    still = np.arange(code.n)[None, :]
    if code.family != "bicycle":
        return still
    ell, m, half = code.meta["l"], code.meta["m"], code.n // 2
    hx, hz = np.asarray(code.hx), np.asarray(code.hz)
    for index in (lambda x, y: x * m + y, lambda x, y: y * ell + x):  # which way bb.py numbers
        rows = []
        for dx in range(ell):
            for dy in range(m):
                moved = np.empty(half, dtype=np.int64)
                for x in range(ell):
                    for y in range(m):
                        moved[index(x, y)] = index((x + dx) % ell, (y + dy) % m)
                rows.append(np.concatenate([moved, half + moved]))
        table = np.array(rows)
        one = table[1], table[1][:half]  # a shift's action on the qubits and on the checks
        if all((h[np.ix_(one[1], one[0])] == h).all() for h in (hx, hz)):
            return table
    raise AssertionError(f"{code.name}: the shifts of its torus are not symmetries as numbered")


def seeds(code, basis: str, seconds: float, seed: int = 0, slack: int = 2) -> list[list[int]]:
    """Small operators of the code that the basis's checks do not see and that change something
    stored: the qubits of each, sizes up to the smallest found plus `slack`, one from each
    family of shifted copies."""
    checks, stored = parts(code, basis)
    found = Shrinker(sparse.csr_matrix(checks), sparse.csr_matrix(stored), seed).hunt(seconds)
    table = shifts(code)
    sets = set()
    for faults in found:
        qubits = np.flatnonzero(faults)
        sets.add(min(tuple(sorted(int(q) for q in row[qubits])) for row in table))
    least = min(len(s) for s in sets)
    return sorted((list(s) for s in sets if len(s) <= least + slack), key=lambda s: (len(s), s))


# --- one order ------------------------------------------------------------------------------------


def problem_of(code, index: int, basis: str, rounds: int = 1):
    """The decoding problem of an order over `rounds` cycles (one, in the sealed scan), and for
    each data qubit the fault that is its single flip at the end of the last cycle (a column of
    the problem)."""
    circuit = cb.memory(code, rounds, 0.001, basis, schedule=order(index), detectors="own")
    (problem,) = cb.problems(circuit.detector_error_model())
    checks, stored = parts(code, basis)
    coordinates = circuit.get_detector_coordinates()
    row = {int(d): i for i, d in enumerate(problem.detectors)}
    last = {int(c[0]): row[d] for d, c in coordinates.items()
            if d in row and int(c[1]) == rounds}  # fmt: skip
    assert len(last) == checks.shape[0], "the last readings' detectors"
    which = {int(o): i for i, o in enumerate(problem.observables)}
    assert sorted(which) == list(range(stored.shape[0])), "the observables"
    check, flips = problem.check.tocsc(), problem.flips.tocsc()
    column = {}
    for f in range(check.shape[1]):
        key = (tuple(sorted(check.indices[check.indptr[f]:check.indptr[f + 1]])),
               tuple(sorted(flips.indices[flips.indptr[f]:flips.indptr[f + 1]])))  # fmt: skip
        column[key] = f
    single = []
    for q in range(code.n):
        key = (tuple(sorted(last[j] for j in np.flatnonzero(checks[:, q]))),
               tuple(sorted(which[i] for i in np.flatnonzero(stored[:, q]))))  # fmt: skip
        single.append(column[key])
    return check, flips, np.array(single)


def bound(code, index: int, basis: str, seed_sets: list[list[int]], seed: int = 0,
          patience: int = 30, passes: int = 2, hunt: float = 0.0,
          rounds: int = 1) -> dict:  # fmt: skip
    """The smallest undetected set of faults found for one order, two ways: by shrinking the
    seeds, and by the paper's hunt from nothing for `hunt` seconds. The bound is the smaller."""
    began = time.perf_counter()
    check, flips, single = problem_of(code, index, basis, rounds)
    shrinker = Shrinker(check, flips, seed)
    best, best_from, sizes = None, None, []
    for qubits in seed_sets:
        faults = np.zeros(check.shape[1], dtype=np.uint8)
        np.add.at(faults, single[qubits], 1)
        faults &= 1
        assert shrinker.undetected(faults), "a seed that is seen, or changes nothing"
        least = int(faults.sum())
        for _ in range(passes):
            least = min(least, int(shrinker.shrink(faults, patience).sum()))
        sizes.append(least)
        if best is None or least < best:
            best, best_from = least, len(qubits)
    seeded_seconds = time.perf_counter() - began
    unseeded, tries = None, 0
    if hunt > 0:
        found = shrinker.hunt(hunt)
        tries = len(found)
        if found:
            unseeded = min(int(faults.sum()) for faults in found)
    both = [size for size in (best, unseeded) if size is not None]
    return {"code": code.name, "order": index, "naming": name_of(index), "basis": basis,
            "rounds": rounds, "bound": min(both), "seeded": best, "unseeded": unseeded,
            "from_seed_of_size": best_from, "seeds": len(seed_sets), "hunt_seconds": hunt,
            "hunt_found": tries, "faults": int(check.shape[1]), "seed": seed,
            "seeded_seconds": seeded_seconds, "seconds": time.perf_counter() - began,
            "sizes": sorted(sizes)[:10]}  # fmt: skip


def main(argv: list[str] | None = None) -> None:
    parser = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    commands = parser.add_subparsers(dest="command", required=True)
    commands.add_parser("list")
    grow = commands.add_parser("seeds")
    grow.add_argument("code")
    grow.add_argument("--seconds", type=float, default=60.0)
    grow.add_argument("--seed", type=int, default=0)
    grow.add_argument("--out", type=Path)
    one = commands.add_parser("one")
    one.add_argument("code")
    one.add_argument("order", type=int)
    one.add_argument("basis", choices=("Z", "X"))
    one.add_argument("--seeds", type=Path, required=True)
    one.add_argument("--most", type=int, default=0, help="use only this many seeds, smallest first")
    one.add_argument("--seed", type=int, default=0)
    one.add_argument("--hunt", type=float, default=0.0, help="seconds of the hunt from nothing")
    one.add_argument("--rounds", type=int, default=1, help="cycles (the sealed scan used 1)")
    one.add_argument("--out", type=Path)
    args = parser.parse_args(argv)
    if args.command == "list":
        for index in range(36):
            plan = order(index)
            print(f"{index:2d}  {name_of(index)}  x {plan.x}  z {plan.z}")
        return
    code = catalogue.get(args.code)
    if args.command == "seeds":
        found = {basis: seeds(code, basis, args.seconds, args.seed) for basis in ("Z", "X")}
        text = json.dumps({"code": code.name, "d": code.d, "seconds": args.seconds, **found})
        (args.out.write_text(text + "\n") if args.out else print(text))
        for basis, sets in found.items():
            sizes = sorted({len(s) for s in sets})
            print(f"# {code.name} basis {basis}: {len(sets)} operators, sizes "
                  + ", ".join(f"{size}: {sum(len(s) == size for s in sets)}" for size in sizes),
                  file=sys.stderr)  # fmt: skip
        return
    held = json.loads(args.seeds.read_text())
    sets = held["sets"] if "sets" in held else held[args.basis]  # the pod's files hold one kind
    if args.most:
        sets = sets[: args.most]
    row = bound(code, args.order, args.basis, sets, args.seed, hunt=args.hunt,
                rounds=args.rounds)  # fmt: skip
    text = json.dumps(row)
    if args.out:
        with args.out.open("a") as out:
            out.write(text + "\n")
    print(text)


if __name__ == "__main__":
    main()
