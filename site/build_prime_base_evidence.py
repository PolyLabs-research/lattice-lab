"""Export the per-base measurements and the registered prime-table experiment's records."""

import argparse
import csv
import hashlib
import json
from pathlib import Path
import runpy
from shutil import copyfile

import numpy as np


SITE = Path(__file__).resolve().parent
OUT = SITE / "public/assets/digit-maps"


def export(study):
    files = json.loads((SITE / "review-state.json").read_text())["local_sources"]["digit-maps"]["files"]
    copies = {
        "predictions-leftover1.md": "strand-predictions.txt",
        "data/leftover1-score.txt": "strand-scores.txt",
        "data/primes-table.npz": "primes-table.npz",
    }
    for name in [*copies, "nearfrac.py", "data/leftover1.json", "data/leftover1-residuals.npz"]:
        digest = hashlib.sha256((study / name).read_bytes()).hexdigest()
        if digest != files[f"digit-maps/{name}"]:
            raise ValueError(f"Source differs from the reviewed record: {name}")

    # Reuse the original fifths formula. The extended formula's centred errors were saved.
    model = runpy.run_path(str(study / "nearfrac.py"))
    fifths = model["tables"](5)
    measurements = json.loads((study / "data/leftover1.json").read_text())
    OUT.mkdir(parents=True, exist_ok=True)
    with (
        np.load(study / "data/primes-table.npz", allow_pickle=False) as table,
        np.load(study / "data/leftover1-residuals.npz", allow_pickle=False) as residuals,
        (OUT / "strand-measurements.csv").open("w", newline="") as stream,
    ):
        writer = csv.writer(stream, lineterminator="\n")
        writer.writerow(["sample", "base", "m", "wobble_per_m", "fifths_centred_error_per_m",
                         "eighths_centred_error_per_m", "previous_gap", "next_gap"])
        primes = table["b"]
        previous_gap, next_gap = table["gap_prev"], table["gap_next"]
        for group in ("A", "B"):
            rows = [row for row in measurements if row["set"] == group]
            bases = np.array([row["b"] for row in rows])
            positions = np.searchsorted(primes, bases)
            if not np.array_equal(primes[positions], bases) or not np.array_equal(residuals["b" + group], bases):
                raise ValueError(f"Prime ordering disagrees in sample {group}")
            observed = np.array([row["Rl"] / row["m"] for row in rows])
            errors = observed - [model["predict"](int(b), fifths) for b in bases]
            centred = errors - errors.mean()
            for row, y, old, new, pos in zip(rows, observed, centred, residuals["l" + group], positions, strict=True):
                writer.writerow([group, row["b"], row["m"], y, old, new, previous_gap[pos], next_gap[pos]])

    for name, public_name in copies.items():
        copyfile(study / name, OUT / public_name)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("study", type=Path, help="the local digit-maps research directory")
    export(parser.parse_args().study)
