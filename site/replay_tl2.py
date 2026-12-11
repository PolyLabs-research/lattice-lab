"""Replay the TL2 confirmation with Python 3 in the extracted evidence directory."""
import json
from math import isqrt
from pathlib import Path
from statistics import median


def has_root(q):
    for b in range(q):
        t = pow(b, 3, q)
        if (t*t-3*t+1) % q == 0 or (t*t+t+1) % q == 0:
            return True
    return False


def divide(n, primes):
    factors = []
    for q in primes:
        if n % q:
            continue
        exponent = 0
        while n % q == 0:
            n //= q
            exponent += 1
        factors.append((q, exponent))
    return factors, n


def main():
    here = Path(__file__).resolve().parent
    fields = json.loads((here/'confirmation-fields.json').read_text())
    record = json.loads((here/'mask-results.json').read_text())
    primes = [q for q in range(5, 16382, 2)
              if all(q % k for k in range(3, isqrt(q)+1, 2))]
    eligible = [q for q in primes if has_root(q)]
    assert [len(primes), len(eligible)] == [1898, 881]
    assert [b for b, _ in fields] == list(range(1801, 2401))
    hits = 0
    for b, signed in fields:
        magnitude = -int(signed)
        t = b**3
        raw = (t*t-3*t+1)*(t*t+t+1)
        expected = raw//3 if b%3 == 1 else 3*raw
        ratio, rem = divmod(expected, magnitude)
        assert not rem and isqrt(ratio)**2 == ratio and ratio > 0
        full = divide(magnitude, primes)
        assert full == divide(magnitude, eligible)
        hits += any(exp % 2 for _, exp in full[0])
    assert hits == record['confirmation']['all']['hits'] == 560
    for name in ('all', 'exact_roots'):
        batches = record['confirmation'][name]['samples_ns']
        print(name, round(median(batches)/len(fields)/1000, 2), 'recorded µs per field')
    print(len(fields), 'matching decompositions;', hits, 'odd-exponent hits')


if __name__ == '__main__':
    main()
