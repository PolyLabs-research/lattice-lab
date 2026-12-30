"""The circuit with the two polynomials' roles swapped, bounded: prints RESULT and CONTROL lines.

    python examples/qec-efficiency/swap_check.py > swap-results.txt

swap-predictions.md fixes it. A bicycle code written with (B, A) in place of (A, B) is the same
code with its two blocks exchanged, and the paper's circuit for it makes a single fault flip two
B terms together. The terms are named so that the pair is the original (B2, B3).
"""

from __future__ import annotations

import catalogue
import circuit_bb as cb
import orders

NAME = "bicycle-384-12-24"
RULE = 23  # the counting rule's bit-flip figure for the pair (B2, B3)
SEEDS_SECONDS, HUNT = 120.0, 90.0


def searched(code, index: int) -> dict[str, dict]:
    out = {}
    for basis in ("Z", "X"):
        sets = orders.seeds(code, basis, SEEDS_SECONDS, seed=0, slack=2)
        least = min(len(s) for s in sets)
        small = [s for s in sets if len(s) == least][:150]
        used = small + [s for s in sets if len(s) > least][:80]
        out[basis] = orders.bound(code, index, basis, used, seed=0, hunt=HUNT)
        row = out[basis]
        print(f"# {code.name} order {index} ({row['naming']}) basis {basis}: at most "
              f"{row['bound']} "
              f"(seeded {row['seeded']} from {row['seeds']} seeds, from nothing {row['unseeded']})",
              flush=True)  # fmt: skip
    return out


def main() -> None:
    plain = catalogue.get(NAME)
    ell, m, A, B = plain.meta["l"], plain.meta["m"], plain.meta["A"], plain.meta["B"]
    swapped = cb.bicycle(ell, m, B, A, name=NAME + "-swapped")
    assert swapped.k == plain.k and cb.terms_commute(swapped)
    # in the swapped code the terms called A are the original B1, B2, B3; order 12 names them
    # (B2, B1, B3), so that the pair a single fault flips, A1 with A3, is the original (B2, B3)
    index = 12
    assert orders.PERMUTATIONS[index // 6] == (1, 0, 2)
    new = searched(swapped, index)
    old = searched(plain, 0)
    print(f"RESULT Q1 {min(row['bound'] for row in new.values())}")
    print(f"CONTROL Q1 {min(row['bound'] for row in old.values())}")
    print(f"RESULT Q2 {abs(new['Z']['bound'] - RULE)}")


if __name__ == "__main__":
    main()
