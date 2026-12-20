"""Independent finite checks for the Golden Spectrum note, Python 3.11+."""
from decimal import Decimal, localcontext
from math import isqrt, log

LIMIT = 1_000_000
PHI = (1 + 5**0.5) / 2
ELL = log(PHI)


def prime_flags():
    prime = bytearray([1]) * (LIMIT + 1)
    prime[:2] = b"\0\0"
    for p in range(2, isqrt(LIMIT) + 1):
        if prime[p]:
            prime[p*p::p] = bytes((LIMIT - p*p) // p + 1)
    return prime


def check(test, description):
    if not test:
        raise ValueError(description)


def directions(prime):
    """Enumerate a = k + nφ directly. N >= k² bounds the outer loop."""
    by_norm = {}
    for k in range(2, isqrt(LIMIT) + 1):
        for n in range(k):
            q = k*k + n*(k-n)
            if q > LIMIT:
                continue
            if prime[q] or (n == 0 and prime[k] and k % 5 in (2, 3)):
                by_norm.setdefault(q, []).append((k, n))
    for p in range(2, LIMIT + 1):
        if prime[p]:
            expected = 1 if p == 5 else 2 if p % 5 in (1, 4) else 0
            check(len(by_norm.get(p, [])) == expected, f"Multiplicity at {p}")
    return by_norm


def folded(k, n):
    a = log(k + n * PHI) / ELL
    return abs(a - round(a))


def period(pair):
    with localcontext() as ctx:
        ctx.prec = 45
        phi = (1 + Decimal(5).sqrt()) / 2
        a, b = [(k + n * phi).ln() / phi.ln() for k, n in pair]
        return 1 / abs(abs(a - round(a)) - abs(b - round(b)))


def candidates(prime):
    near, extra = set(), set()
    x, y = 2, 1
    while x <= LIMIT + 10:
        near.update(p for p in range(max(256, x-10), min(x+10, LIMIT)+1) if prime[p] and p % 5 in (1, 4))
        x, y = y, x + y
    for x, y in [(41, 739), (31, 569), (59, 1061), (229, 4111)]:
        while x <= LIMIT:
            if x >= 256 and prime[x]:
                extra.add(x)
            x, y = y, 18*y - x
    return near, extra


def main():
    prime = prime_flags()
    rows = directions(prime)
    for limit, count in [(100, 24), (250, 53), (1000, 163)]:
        found = sum(len(v) for q, v in rows.items() if q <= limit)
        check(found == count, f"Count through {limit}")
        print(f"Norm ≤ {limit:4}: {found} reference directions")
    for p, expected in [(29, '405.42034'), (199, '19057.19129'), (521, '130621.34082')]:
        length = period(rows[p])
        check(f"{length:.5f}" == expected, f"Beat period at {p}")
        print(f"Prime {p:3}: {length:.5f} observations per beat")
    f, g = 0, 1
    for _ in range(17):
        f, g = g, f + g
    for p, q, a, b, sign, expected in [
        (61, 131, (7, 3), (11, 10), 1, '768.735805'),
        (79, 101, (8, 3), (9, 4), -1, '768.254593'),
    ]:
        check(a in rows[p] and b in rows[q], "Direction membership")
        check(p*q == 5*f + sign*6, "Fibonacci identity")
        length = period([a, b])
        check(f"{length:.6f}" == expected, "Fibonacci beat")
        print(f"{p} and {q}: {length:.6f} observations per beat, F17 = {f}")
    hits = set()
    tested = 0
    for p, pair in rows.items():
        if p < 256 or len(pair) != 2:
            continue
        tested += 1
        low, high = sorted(folded(*point) for point in pair)
        scaled = p * ELL * (high - low)
        # Guard against a decision close to the cut in double precision.
        if abs(scaled - 10.25) < 1e-6:
            scaled = float(Decimal(p) * ((1 + Decimal(5).sqrt()) / 2).ln() / period(pair))
        if scaled <= 10.25:
            hits.add(p)
    near, extra = candidates(prime)
    check(tested == 39185, "Sample size")
    check(hits == near | extra and not near & extra, "Family comparison")
    check((len(near), len(extra)) == (20, 7), "Family sizes")
    print(f"{len(hits)} of {tested} pairs passed the cut. {len(near)} near Lucas, {len(extra)} in four recurrences.")


if __name__ == "__main__":
    main()
