"""Export the published CPU measurements from the frozen local factoring study.

    python3 site/build_factoring_evidence.py /path/to/factoring/accelerated
"""
import argparse
import csv
import hashlib
import json
from pathlib import Path
from shutil import copyfile


OUT = Path(__file__).resolve().parent / "public/assets/factoring"
BANDS = {
    "small": ("24x24", "20x32"),
    "word": ("28x28", "24x40", "32x32", "archive_word"),
    "primary": ("24x44", "34x34", "36x36", "archive_wide"),
    "extension": ("28x48", "38x39"),
}
METRICS = ("candidate_us", "independent_us", "matched_stock_us", "pretest_on_us", "pretest_off_us")


def read(path, expected=None):
    data = path.read_bytes()
    if expected and hashlib.sha256(data).hexdigest() != expected:
        raise ValueError(f"Digest mismatch for {path.name}")
    return json.loads(data)


def export_cohort(writer, series, cohort, records, plans, key):
    indexed = {}
    for record in records:
        k = (record["group"], record["block"], record["round"], record[key])
        if k in indexed or record["n"] != 32:
            raise ValueError(f"Unexpected timing record {k}")
        indexed[k] = record["cpu_us"]
    for group, roles in plans.items():
        blocks = 32 if series == "follow-up" else 16
        for block in range(blocks):
            for rep in range(1, 8):
                readings = {col: indexed[group, block, rep, name] for col, name in roles.items()}
                writer.writerow([series, cohort, group, block, rep, 32,
                                 *(readings.get(col, "") for col in METRICS)])


def export(study):
    results = study / "results"
    OUT.mkdir(parents=True, exist_ok=True)
    public = read(results / "public-summary.json")
    public_times = read(results / "public-timings.json", public["timings_sha256"])
    with (OUT / "timings.csv").open("w", newline="", encoding="utf-8") as out:
        writer = csv.writer(out, lineterminator="\n")
        writer.writerow(["series", "cohort", "group", "block", "round", "products", *METRICS])
        for cohort in ("A", "B", "C", "D"):
            summary = read(results / f"{cohort}-summary.json")
            data = read(results / f"{cohort}-timings.json", summary["timings_sha256"])
            if cohort in ("A", "B"):
                selection = read(results / "selection.json", summary["selection_sha256"])["plans"]
                plans = {}
                for band, groups in BANDS.items():
                    p = selection[band]
                    for g in groups:
                        plans[g] = {"candidate_us": p["candidate"], "independent_us": p["tuned_control"]}
                        if band == "extension":
                            plans[g]["pretest_off_us"] = p["same_kernel_no_pretest"]
                export_cohort(writer, "initial", cohort, data, plans, "plan")
                api_plans = {g: {"candidate_us": "candidate", "independent_us": "tuned_control"} for g in plans}
                api_rows = [r for r in public_times if r["cohort"] == cohort]
                export_cohort(writer, "public-api", cohort, api_rows, api_plans, "plan")
            else:
                read(results / "extension-selection.json", summary["selection_sha256"])
                roles = {"candidate_us": "proposed", "independent_us": "tuned_control",
                         "matched_stock_us": "matched_stock", "pretest_on_us": "with_pretest"}
                export_cohort(writer, "follow-up", cohort, data, {g: roles for g in BANDS["extension"]}, "role")
    copyfile(results / "factorisation-performance.png", OUT / "factorisation-performance.png")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("study", type=Path)
    export(parser.parse_args().study)
