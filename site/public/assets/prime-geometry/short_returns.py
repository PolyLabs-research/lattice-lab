"""Check the predictions in SHORT-RETURNS.md against the original turn function.

Python 3.10+, standard library only. Bits print in visit order, first pair on
the left. A cycle length is always a *least* period.
"""

from collections import Counter
from math import comb
from check import turn


def word(x, n):
    return f"{x:0{n}b}"[::-1]


def encode(bits):
    return int(bits[::-1], 2)


def ring_window(ring, offset, n):
    """Read n consecutive places of a nonempty circular word, first bit first."""
    offset %= len(ring)
    repeats = 1 + (offset + n - 1) // len(ring)
    return encode((ring * repeats)[offset:offset + n])


def short_prediction(n, b):
    """Start -> least period for the single-upper-per-column family, k >= 3."""
    q, r = divmod(n, b)
    k, d = q + 1, b - r
    if k < 3 or b % d:
        return {}
    ring = "1" * d + "0" * ((k - 1) * d)
    assert n + d == k * b and (n + d) % (k * d) == 0
    result = {ring_window(ring, i, n): k for i in range(k * d)}
    assert len(result) == k * d
    return result


def boundary_prediction(n, b):
    """Exact starts at kb = 2(n+1) in the regime n >= 2b."""
    k, remainder = divmod(2 * (n + 1), b)
    if n < 2 * b or remainder or b % 2:
        return set()
    result = set()
    for gap in range(2, (k + 1) // 2):
        ring = "1" + "0" * (gap - 1) + "1" + "0" * (k - 1 - gap)
        result.update(ring_window(ring, i, n) for i in range(k))
    assert len(result) == k * ((k - 3) // 2)
    return result


def two_ring(n, x):
    """Reconstruct the unique circular word with the visible n places first."""
    w = word(x, n)
    if "11" in w or x == 0 or x in (1, 1 << (n - 1)):
        # A pair of adjacent ones may be hidden, straddle the cut or be visible.
        if x == 0:
            return w + "11"
        if x == 1:
            return w + "01"
        if x == 1 << (n - 1):
            return w + "10"
        return w + "00"
    return w + str(2 - x.bit_count())


def two_spectrum(n):
    """Counter of least periods and the number of cycles of each length, b=2."""
    lengths = Counter()
    if n % 2:
        lengths[(n + 1) // 2] += 1
        lengths[n + 2] += 1
    else:
        lengths[(n + 2) // 2] += 2
    if n >= 4:
        lengths[n + 1] += (n - 2) // 2
    return lengths


def observed(n, b):
    """Enumerate by the published rule. No arithmetic prediction enters here."""
    unseen = {x for x in range(1 << n) if x.bit_count() <= b}
    assert len(unseen) == sum(comb(n, j) for j in range(b + 1))
    while unseen:
        start = unseen.pop()
        orbit = [start]
        x = turn(start, n, b)
        while x != start:
            unseen.remove(x)  # also catches collisions and departures from the grid
            orbit.append(x)
            x = turn(x, n, b)
        yield orbit


def check_grid(n, b):
    singles, boundary, spectrum = {}, set(), Counter()
    states = 0
    for orbit in observed(n, b):
        k = len(orbit)
        states += k
        spectrum[k] += 1
        assert k > 1
        if b == 2:
            for x, y in zip(orbit, orbit[1:] + orbit[:1]):
                ring = two_ring(n, x)
                assert ring.count("1") == 2
                assert ("11" in ring + ring[:1]) == (len(ring) == n + 2)
                assert y == ring_window(ring, n, n)
                assert two_ring(n, y) == ring[n:] + ring[:n]
        if n >= 2 * b and k * b == 2 * (n + 1):
            boundary.update(orbit)
        if k == 2:
            assert 2 * b > n
            continue
        # Column j contains a one in precisely those rows whose bit j is set.
        seen = repeated = 0
        for x in orbit:
            repeated |= seen & x
            seen |= x
        assert seen == (1 << n) - 1
        d = k * b - sum(x.bit_count() for x in orbit)
        if seen & ~repeated:
            assert not repeated and d > 0
            singles.update((x, k) for x in orbit)
        else:
            assert d >= 2 and k * b >= 2 * (n + 1) and k >= 5
        if n >= 2 * b and k * b < 2 * (n + 1):
            assert not repeated
    assert singles == short_prediction(n, b), (n, b)
    assert boundary == boundary_prediction(n, b), (n, b)
    if b == 2:
        assert spectrum == two_spectrum(n), (n, spectrum)
    return states, spectrum, len(singles) // (n // b + 1)


def check_switch(limit=45):
    """Switch the pair containing 5 at every upper position of an alternating start."""
    for lows, bits, b in [((3, 11, 29, 41, 71), "10101", 3),
                          ((5, 11, 29, 41, 71), "00101", 2)]:
        assert sum(lows) + 2 * b == 161
        chosen = tuple(low + 2 * int(bit) for low, bit in zip(lows, bits))
        assert chosen == (5, 11, 31, 41, 73) and sum(chosen) == 161

    # Beyond the exhaustive grids, test just the constructed starts.
    switches = 0
    for n in range(3, limit + 1, 2):
        m = n // 2
        old = encode("1" + "01" * m)
        other = turn(old, n, m + 1)
        assert other != old and turn(other, n, m + 1) == old
        for i in range(0, n, 2):
            new = old ^ (1 << i)
            assert new.bit_count() == m
            ring = word(new, n) + "0"
            x = new
            for step in range(1, n + 2):
                x = turn(x, n, m)
                assert x == ring_window(ring, -step, n)
                assert (x == new) == (step == n + 1), (n, i + 1, step)
            switches += 1
    return switches


def main(limit=16):
    if not __debug__:
        raise SystemExit("Run without optimisation to enable the checks.")
    grids = states = single_cycles = 0
    for n in range(1, limit + 1):
        for b in range(1, n + 1):
            count, periods, special = check_grid(n, b)
            grids += 1
            states += count
            single_cycles += special
            if (n, b) in {(5, 2), (5, 3), (7, 3), (8, 3), (10, 4)}:
                print(f"n={n}, b={b}: {count} starts, periods {sorted(periods.elements())}")
    print(f"Verified {grids} grids, {states:,} starts, {single_cycles} cycles "
          f"with one upper choice per column and period at least three.")
    print(f"Two-ring predictions agree for all n from 2 to {limit}.")
    print(f"Verified {check_switch()} constructed switches for odd n from 3 to 45.")


if __name__ == "__main__":
    main()
