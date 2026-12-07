"""Recalculate the paired CPU savings and check the ratio catalogue. Requires Python 3 and NumPy."""
import hashlib
import json
import math
from pathlib import Path

import numpy as np


def check_timings(directory, phase, record, block_size, seed):
    archive = directory / f"{phase}-timings.npz"
    if hashlib.sha256(archive.read_bytes()).hexdigest() != record["timings_sha256"]:
        raise ValueError(f"Unexpected block timings in {phase}")
    with np.load(archive, allow_pickle=False) as data:
        names = data["names"].tolist()
        costs = data["block_cpu_ns"]
    rounds, blocks, methods = costs.shape
    if (names != record["names"] or blocks*block_size != record["products"]
            or rounds != record["rounds"] or methods != len(names) or np.any(costs <= 0)):
        raise ValueError("Incomplete timing panel")
    totals = costs.sum(axis=(0, 1))
    np.testing.assert_array_equal(totals, [record["full"]["total_cpu_ns"][n] for n in names])
    print(f"\n{phase.capitalize()} on {record['products']:,} products")
    for name, total in zip(names, totals):
        mean = total/(rounds*blocks*block_size*1000)
        np.testing.assert_allclose(mean, record["full"]["us_per_input"][name], rtol=0, atol=1e-12)
        print(f"  {name:10} {mean:.4f} CPU microseconds per input")

    # Resample whole timing rounds and blocks, using the same choices for every solver.
    generator = np.random.default_rng(seed+200)
    draws = np.empty((4000, methods), dtype=np.int64)
    flat = costs.reshape(rounds, blocks*methods)
    for i in range(len(draws)):
        wr = np.bincount(generator.integers(rounds, size=rounds), minlength=rounds)
        wb = np.bincount(generator.integers(blocks, size=blocks), minlength=blocks)
        draws[i] = wb @ (wr @ flat).reshape(blocks, methods)

    comparisons = record["full"]["comparisons"]
    for label, published in comparisons.items():
        new, old = (names.index(s) for s in label.split("_vs_"))
        saved = 100*(1-totals[new]/totals[old])
        values = 100*(1-draws[:, new]/draws[:, old])
        np.testing.assert_allclose(saved, published["cpu_saved_percent"], rtol=0, atol=1e-12)
        for field in ("paired95", "simultaneous95"):
            if field in published:
                tail = .025/len(comparisons) if field == "simultaneous95" else .025
                lo, hi = np.quantile(values, [tail, 1-tail])
                np.testing.assert_allclose([lo, hi], published[field], rtol=0, atol=1e-12)
                print(f"  {label}  {saved:+.4f}%  {field} [{lo:+.4f}%, {hi:+.4f}%]")


def strongest_lifts(checks):
    """For each feasible reduced u/v retain the smallest scale in the supplied list."""
    scales = {}
    for multiplier, parity in checks:
        product = multiplier//4
        for v in range(1, math.isqrt(product)+1):
            u, remainder = divmod(product, v)
            if remainder or u > 2*v or (u+v) % 2 != parity:
                continue
            scale = math.gcd(u, v)
            key = (u//scale, v//scale)
            scales[key] = min(scale, scales.get(key, scale))
    return scales


def first_factor(n, checks):
    for index, (k, parity) in enumerate(checks, 1):
        s = math.isqrt(k*n-1)+1
        s += (parity-s) % 2
        t = math.isqrt(s*s-k*n)
        if t*t == s*s-k*n:
            for end in (s-t, s+t):
                d = math.gcd(n, end)
                if 1 < d < n:
                    return index, d
    return 0, 0


def check_catalogue(record):
    full = {(4*a*b, (a+b)%2) for a in range(1,33) for b in range(1,a+1) if math.gcd(a,b) == 1}
    cover = list(map(tuple, record["catalogue"]["full_coverage_schedule"]))
    if len(full) != 282 or len(set(cover)) != len(cover) or not set(cover) <= full or strongest_lifts(cover) != strongest_lifts(full):
        raise ValueError("Inconsistent coverage certificate")
    example = record["example"]
    n, p, q = (int(example[k]) for k in ("product", "smaller_prime", "larger_prime"))
    index, factor = first_factor(n, record["schedules"][record["selected"]])
    if n != p*q or index != example["position"] or factor not in (p, q):
        raise ValueError("Worked example differs from the recorded check")
    print(f"\n{len(cover)} checks cover the feasible alignments of all {len(full)} checks.")
    print(f"Check {index} splits {n} into {p} and {q}.")


if __name__ == "__main__":
    folder = Path(__file__).resolve().parent
    data = json.loads((folder / "ratio-screen.json").read_text())
    for stage, values in data["phases"].items():
        check_timings(folder, stage, values, data["block_size"], values["seed"])
    check_catalogue(data)
