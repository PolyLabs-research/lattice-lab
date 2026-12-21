"""Small independent checks for the golden families note. Standard library only."""
from math import gcd, isqrt

# Three reflection pairs at 11 and 44, with a distinguishing prime and first indices.
EXAMPLES = (
    ((3, 2), (4, 1), 79, (2, 9)),
    ((13, 5), (1, 3), 31, (4, 4)),
    ((7, 1), (9, 5), 19, (2, 2)),
)
# Reported prime indices from the certificate study. Used as input, not a prime test.
INDICES = (0, 1, 3, 4, 5, 11, 16, 19, 26, 75, 344, 347, 380, 520, 1374)


def check(test, description):
    if not test:
        raise ValueError(description)


def step(t, r):
    return 2*t + 5*r, t + 2*r


def value(t, r):
    return t*t + 5*t*r + 5*r*r


def label(t, r):
    return abs(t*t - 5*r*r)


def terms(start, count):
    a, b = value(*start), value(*step(*start))
    for _ in range(count):
        yield a
        a, b = b, 18*b - a


def first_index(start, p):
    """Check a complete period if the sequence never hits zero modulo p."""
    a, b = initial = value(*start) % p, value(*step(*start)) % p
    i = 0
    while a:
        a, b = b, (18*b - a) % p
        i += 1
        # The recurrence is reversible, so its first repeated state is the start.
        if (a, b) == initial:
            return None
    return i


def starts(m):
    # In the reduced regions, r² <= M and t² <= M + 5r² for each label M.
    for r in range(1, isqrt(4*m) + 1):
        for t in range(1, isqrt(4*m + 5*r*r) + 1):
            if (t <= 2*r or 2*t >= 5*r) and gcd(t, r) == 1 and t % 5:
                if label(t, r) in (m, 4*m):
                    yield t, r


def check_transfer():
    source = list(terms((3, 2), 1501))
    destination = list(terms((56, 19), 3*1500 + 3))
    point = (3, 2)
    for i, u in enumerate(source):
        check(value(*point) == u and label(*point) == 11, f"Coordinates at {i}")
        v = destination[3*i + 2]
        check(v > u and v % u == 0, f"Divisibility at {i}")
        point = step(*point)
    check(len(str(source[1374])) == 1725, "Length at index 1374")
    print("All 1,501 terms of the 59 family divide larger terms at 3i + 2.")
    print("Digits at the reported prime indices:", [len(str(source[i])) for i in INDICES])


def check_pairs():
    pairs = [(a, b) for a, b, _, _ in EXAMPLES]
    check(set(starts(11)) == {s for pair in pairs for s in pair}, "All starts at 11 and 44")
    totals = [0, 0, 0]
    for p in range(2, 10_001):
        if any(p % d == 0 for d in range(2, isqrt(p) + 1)):
            continue
        visits = [(first_index(a, p), first_index(b, p)) for a, b in pairs]
        check(all((i is None) == (j is None) for i, j in visits), f"Reflection for {p}")
        hits = [k for k, (i, _) in enumerate(visits) if i is not None]
        if len(hits) == 1:
            totals[hits[0]] += 1
        for k, (_, _, witness, expected) in enumerate(EXAMPLES):
            if p == witness:
                check(hits == [k] and visits[k] == expected, f"First hits of {p}")
                print(f"{p} singles out pair {k + 1} at indices {expected}.")
    check(totals == [39, 43, 54], "Exclusive counts through 10,000")
    print("Exclusive counts for 11 and 44 through 10,000:", totals)


if __name__ == "__main__":
    check_transfer()
    check_pairs()
