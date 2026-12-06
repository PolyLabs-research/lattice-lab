"""Recalculate the PolyLabs factorisation estimates from timings.csv. Requires Python 3 and NumPy.

    python3 recalculate.py timings.csv

Each row is a round on a fixed block of 32 different integers. The timing columns give
CPU microseconds per complete factorisation. Blank columns mean that comparison was
not exported for that series. The public-api series reuses the A and B integers.
"""
import argparse
import csv
from collections import defaultdict
from pathlib import Path

import numpy as np


BANDS = {
    "small": ("24x24", "20x32"),
    "word": ("28x28", "24x40", "32x32", "archive_word"),
    "primary": ("24x44", "34x34", "36x36", "archive_wide"),
    "extension": ("28x48", "38x39"),
}
COMPARISONS = ("independent_us", "matched_stock_us", "pretest_on_us", "pretest_off_us")
SEEDS = {("initial", "A"): 7202735, ("initial", "B"): 7202736,
         ("public-api", "A"): 7202795, ("public-api", "B"): 7202796,
         ("follow-up", "C"): 7202721, ("follow-up", "D"): 7202722}


def estimates(path):
    rows = defaultdict(dict)
    with Path(path).open(encoding="utf-8", newline="") as source:
        for row in csv.DictReader(source):
            runs = rows[row["series"], row["cohort"], row["group"], int(row["block"])]
            rep = int(row["round"])
            if rep in runs or int(row["products"]) != 32:
                raise ValueError("Duplicate timing or unexpected block size")
            runs[rep] = row
    result = {}
    for (series, cohort), seed in SEEDS.items():
        rng = np.random.default_rng(seed)
        bands = {"extension": BANDS["extension"]} if series == "follow-up" else BANDS
        for band, groups in bands.items():
            points, samples = defaultdict(list), defaultdict(list)
            for group in groups:
                count = 32 if series == "follow-up" else 16
                blocks = [rows[series, cohort, group, b] for b in range(count)]
                if any(set(block) != set(range(1, 8)) for block in blocks):
                    raise ValueError(f"Incomplete timing rounds in {cohort} {group}")
                columns = [name for name in ("candidate_us", *COMPARISONS) if blocks[0][1][name]]
                medians = {name: np.array([np.median([float(r[name]) for r in block.values()])
                                           for block in blocks]) for name in columns}
                # The same resampled blocks are used on both sides of each comparison.
                pick = rng.integers(0, count, (10000, count))
                selected = medians["candidate_us"]
                for name in columns[1:]:
                    reference = medians[name]
                    points[name].append(selected.mean() / reference.mean())
                    samples[name].append(selected[pick].mean(axis=1) / reference[pick].mean(axis=1))
            for name in points:
                saving = 100 * (1 - np.exp(np.mean(np.log(points[name]))))
                draws = 100 * (1 - np.exp(np.mean(np.log(samples[name]), axis=0)))
                lower, upper = np.percentile(draws, [2.5, 97.5])
                result[series, cohort, band, name] = (saving, lower, upper)
    return result


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("csv", nargs="?", type=Path, default=Path(__file__).with_name("timings.csv"))
    results = estimates(parser.parse_args().csv)
    print("Series, cohort, size band, comparison, CPU time saved (%) [paired 95% interval]")
    for (series, cohort, band, name), (point, low, high) in results.items():
        print(f"{series}, {cohort}, {band}, {name}, {point:.2f}% [{low:.2f}, {high:.2f}]")
