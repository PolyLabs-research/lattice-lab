"""Reproduce the finite examples from PolyLabs Research, Geometry atlas and Primes.

Use Python 3.10 or newer. No data files or third-party packages are needed.
"""

from collections import Counter
from itertools import combinations_with_replacement
from math import comb, isqrt


def cycles(permutation):
    """Return the lengths of all cycles, verifying that each state occurs once."""
    unseen = set(permutation)
    if unseen != set(permutation.values()):
        raise ValueError("A turn must be a permutation")
    lengths = []
    while unseen:
        start = unseen.pop()
        state, length = permutation[start], 1
        while state != start:
            unseen.remove(state)
            state = permutation[state]
            length += 1
        lengths.append(length)
    return sorted(lengths)


def turn(state, n, b):
    # A set bit means the upper member of that pair is in the sum.
    for i in range(n):
        bit = 1 << i
        if state & bit or state.bit_count() < b:
            state ^= bit
    return state


def paths(n, b):
    # Count walks in the closed interval [n-b, b] by their terminal heights.
    heights = range(n - b, b + 1)
    total = 0
    for start in heights:
        ends = Counter({start: 1})
        for _ in range(n):
            ends = Counter({h: ends[h - 1] + ends[h + 1] for h in heights})
        total += ends[n - start]
    return total


def cube_checks():
    grids = states = 0
    print("Sum | starts | back after two turns | cycle lengths")
    for n in range(2, 13):
        for b in range(1, n + 1):
            moves = {x: turn(x, n, b) for x in range(1 << n) if x.bit_count() <= b}
            lengths = cycles(moves)
            back = sum(moves[y] == x for x, y in moves.items())
            assert len(moves) == sum(comb(n, j) for j in range(b + 1))
            assert 1 not in lengths
            assert back == paths(n, b) == 2 * lengths.count(2)
            assert bool(back) == (2 * b > n)
            grids += 1
            states += len(moves)
            if n == 5:
                print(sum([11, 17, 29, 41, 59]) + 2 * b, len(moves), back, lengths, sep=" | ")
    print(f"Cube checks passed on {grids} grids and {states:,} starts.")


def sweep(sites, links):
    # Occupancies allow two or more pieces to share a site. The transfer
    # is simultaneous, so a newly released two cannot fund the same visit.
    counts = [0] * (links + 1)
    for position in sites:
        counts[position] += 1
    free = links - sum(sites)
    for low in range(links):
        net = min(counts[low], free) - counts[low + 1]
        counts[low] -= net
        counts[low + 1] += net
        free -= net
    return tuple(i for i, count in enumerate(counts) for _ in range(count))


def triangle(links, pieces=2):
    starts = combinations_with_replacement(range(links + 1), pieces)
    return cycles({s: sweep(s, links) for s in starts if sum(s) <= links})


def chain_checks():
    for links in range(1, 65):
        q = 2 * links + 1
        prime = all(q % d for d in range(2, isqrt(q) + 1))
        period = next(r for r in range(1, links + 1) if pow(2, r, q) in (1, q - 1))
        lengths = triangle(links)
        assert sum(lengths) == (links + 2) ** 2 // 4
        assert (len(lengths) == 1) == (links % 2 == 1 and prime and period == links)
        if links in (9, 15):
            print(f"{links} links, two pieces: {lengths}")
    print("Two-piece criterion passed for 1 to 64 links.")
    three = triangle(9, 3)
    assert three == [2, 4, 5, 5, 9, 13, 15]
    print(f"9 links, three pieces: {three}")


if __name__ == "__main__":
    if not __debug__:
        raise SystemExit("Run without optimisation to enable the checks.")
    cube_checks()
    chain_checks()
