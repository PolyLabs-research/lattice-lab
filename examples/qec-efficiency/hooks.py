"""A count that bounds how far a circuit's faults undercut a torus code, with no circuit search.

    python examples/qec-efficiency/hooks.py CODE --seeds FILE          # the six pairs of a code
    python examples/qec-efficiency/hooks.py CODE --seeds FILE --prove  # and build each fault set

**The mechanism.** In the paper's circuit a check's helper visits its six qubits one after another.
A fault on an X-type check's helper just before its last two visits flips both of those qubits,
and nothing in that cycle sees either flip: the Z-type checks have already passed them. So one
fault does the work of two bit flips, on two qubits of one block that lie a fixed step apart on
the torus: the difference of the two terms the helper visits last (in the paper's naming, A1 and
A3). An operator of the code that changes something stored can therefore be made with fewer faults
than it has qubits: one fewer for every such pair inside it.

**The count.** For a pair of terms, and for each of the code's own small operators: the
operator's size less the most disjoint pairs of its qubits, in the pair's block, that lie one
step apart. The smallest over the operators is the figure. It is an upper bound on the circuit's
distance for bit flips, since the faults can be written down (`prove` does, and checks them in
the circuit's own error model). It is not a lower bound: other faults can undercut further.

**The six pairs.** Two A terms (left block) are reached by naming the terms so that the pair is
A1 and A3. Two B terms (right block) are reached by the same circuit with the two polynomials'
roles swapped: the code written with (B, A) is the same code with its two blocks exchanged.
A pair of one A and one B term needs a circuit of another shape and is not built here.
"""

from __future__ import annotations

import argparse
import itertools
import json
import sys
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
if str(HERE) not in sys.path:
    sys.path.insert(0, str(HERE))

import catalogue  # noqa: E402
import circuit_bb as cb  # noqa: E402
import orders  # noqa: E402

PAIRS = [(which, i, j) for which in "AB" for i, j in itertools.combinations(range(3), 2)]


def label(pair: tuple) -> str:
    which, i, j = pair
    return f"{which}{i + 1}{which}{j + 1}"


def terms(code, which: str) -> tuple:
    return code.meta[which]


def step(code, pair: tuple) -> tuple[int, int]:
    """The step between the two qubits one fault flips: the difference of the pair's terms."""
    which, i, j = pair
    ell, m = code.meta["l"], code.meta["m"]
    t = terms(code, which)
    return ((t[j][0] - t[i][0]) % ell, (t[j][1] - t[i][1]) % m)


def cells(code, qubits, block: int) -> list[tuple[int, int]]:
    """The torus positions of the qubits that lie in one block (0 left, 1 right)."""
    m, half = code.meta["m"], code.n // 2
    return [((q - block * half) // m, (q - block * half) % m) for q in qubits
            if (q >= half) == bool(block)]  # fmt: skip


def matched(found: list[tuple[int, int]], delta: tuple[int, int], ell: int, m: int) -> list:
    """The most disjoint pairs {p, p + delta} inside a set of positions: along each run of
    positions one step apart, neighbours are paired off from its start."""
    have, seen, pairs = set(found), set(), []
    for cell in found:
        if cell in seen:
            continue
        start, steps = cell, 0
        while steps <= ell * m:
            before = ((start[0] - delta[0]) % ell, (start[1] - delta[1]) % m)
            if before not in have or before == cell:
                break
            start, steps = before, steps + 1
        run, here = [], start
        while here in have and here not in seen:
            seen.add(here)
            run.append(here)
            here = ((here[0] + delta[0]) % ell, (here[1] + delta[1]) % m)
        pairs += [(run[k], run[k + 1]) for k in range(0, len(run) - 1, 2)]
    return pairs


def count(code, seed_sets: list[list[int]], pair: tuple) -> dict:
    """The figure for a pair: the smallest, over the operators, of size less matched pairs."""
    ell, m, half = code.meta["l"], code.meta["m"], code.n // 2
    block = 0 if pair[0] == "A" else 1
    delta = step(code, pair)
    best = None
    for qubits in seed_sets:
        pairs = matched(cells(code, qubits, block), delta, ell, m)
        value = len(qubits) - len(pairs)
        if best is None or value < best["bound"]:
            as_qubits = [tuple(block * half + x * m + y for x, y in two) for two in pairs]
            best = {"bound": value, "operator": list(qubits), "pairs": as_qubits}
    return {"pair": label(pair), "step": list(delta), **best}


def numbered_as_assumed(code) -> bool:
    """Whether qubit x * m + y of each block sits at (x, y), as `cells` takes it: each term must
    then carry every check to a qubit one fixed step away."""
    ell, m, half = code.meta["l"], code.meta["m"], code.n // 2
    order = np.asarray(code.meta["x_order"])
    for column in range(6):
        q = order[:, column] - (half if column >= 3 else 0)
        g = np.arange(half)
        dx, dy = (q // m - g // m) % ell, (q % m - g % m) % m
        if not ((dx == dx[0]).all() and (dy == dy[0]).all()):
            return False
    return True


def mixed(code, seed_sets: list[list[int]]) -> dict[str, int]:
    """A look, not a limit: the same count for a pair of one A term and one B term, which a
    single fault would flip in a circuit whose helper visited those two last. The paper's shape
    has no such circuit, and no fault set is written down for these."""
    ell, m, half = code.meta["l"], code.meta["m"], code.n // 2
    order = np.asarray(code.meta["x_order"])
    out = {}
    for i in range(3):
        for j in range(3):
            left, right = int(order[0, i]), int(order[0, 3 + j]) - half
            delta = ((right // m - left // m) % ell, (right % m - left % m) % m)
            best = None
            for qubits in seed_sets:
                there = set(cells(code, qubits, 1))
                pairs = sum(((x + delta[0]) % ell, (y + delta[1]) % m) in there
                            for x, y in cells(code, qubits, 0))  # fmt: skip
                value = len(qubits) - pairs
                best = value if best is None else min(best, value)
            out[f"A{i + 1}B{j + 1}"] = best
    return out


def circuit_of(code, pair: tuple):
    """The code as the circuit sees it and the order of gates in which a single fault flips this
    pair: (code, order index, how to renumber the catalogue's qubits for it)."""
    which, i, j = pair
    other = ({0, 1, 2} - {i, j}).pop()
    index = 6 * orders.PERMUTATIONS.index((i, other, j))
    if which == "A":
        return code, index, lambda q: q
    half = code.n // 2
    ell, m = code.meta["l"], code.meta["m"]
    swapped = cb.bicycle(ell, m, code.meta["B"], code.meta["A"], name=code.name + "-swapped")
    return swapped, index, lambda q: (q + half) % code.n


def prove(code, pair: tuple, found: dict) -> dict:
    """Write the counted fault set down in the circuit's one-cycle error model for bit flips and
    check it: it must trip no detector, change something stored and have the counted size."""
    circuit_code, index, renumber = circuit_of(code, pair)
    check, flips, single = orders.problem_of(circuit_code, index, "Z")
    check, flips = check.tocsc(), flips.tocsc()

    def key(f: int) -> tuple[frozenset, frozenset]:
        return (frozenset(check.indices[check.indptr[f]:check.indptr[f + 1]].tolist()),
                frozenset(flips.indices[flips.indptr[f]:flips.indptr[f + 1]].tolist()))  # fmt: skip

    column = {key(f): f for f in range(check.shape[1])}
    faults = np.zeros(check.shape[1], dtype=np.uint8)
    paired, missing = set(), 0
    for a, b in found["pairs"]:
        a, b = renumber(a), renumber(b)
        ka, kb = key(single[a]), key(single[b])
        both = (ka[0] ^ kb[0], ka[1] ^ kb[1])
        if both in column:
            faults[column[both]] ^= 1
            paired |= {a, b}
        else:
            missing += 1
    for q in found["operator"]:
        q = renumber(q)
        if q not in paired:
            faults[single[q]] ^= 1
    shrinker = orders.Shrinker(check, flips, 0)
    size = int(faults.sum())
    return {"order": index, "swapped": pair[0] == "B", "size": size, "pairs_missing": missing,
            "undetected": bool(shrinker.undetected(faults)), "holds": bool(
                shrinker.undetected(faults) and size == found["bound"])}  # fmt: skip


def main(argv: list[str] | None = None) -> None:
    parser = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    parser.add_argument("code")
    parser.add_argument("--seeds", type=Path, required=True,
                        help="the code's small operators (bit flips)")  # fmt: skip
    parser.add_argument("--prove", action="store_true")
    args = parser.parse_args(argv)
    code = catalogue.get(args.code)
    held = json.loads(args.seeds.read_text())
    sets = held["sets"] if "sets" in held else held["Z"]
    for pair in PAIRS:
        found = count(code, sets, pair)
        line = f"{code.name} {found['pair']} step {tuple(found['step'])}: at most {found['bound']}"
        if args.prove:
            proof = prove(code, pair, found)
            verdict = "holds" if proof["holds"] else "DOES NOT HOLD"
            line += f"  (fault set of {proof['size']}: {verdict})"
        print(line)


if __name__ == "__main__":
    main()
