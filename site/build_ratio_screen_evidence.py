"""Export the public evidence for the 60-bit ratio screen from its local length sweep."""
import argparse
import csv
import gzip
import hashlib
import io
import json
import math
from pathlib import Path
from shutil import copyfile
from zipfile import ZIP_DEFLATED, ZIP_STORED, ZipFile, ZipInfo


SITE = Path(__file__).resolve().parent
OUT = SITE / "public/assets/factoring/ratio-screen"


def checked(path, expected=None):
    data = path.read_bytes()
    if expected and hashlib.sha256(data).hexdigest() != expected:
        raise ValueError(f"Changed research record: {path.name}")
    return data


def read(path, expected=None):
    return json.loads(checked(path, expected))


def example(results, seed, checks):
    path = results / f"cases-{seed}.csv.gz"
    checked(path, read(results / f"sample-{seed}.json")["cases_sha256"])
    with gzip.open(path, "rt", newline="") as stream:
        row = next(row for row in csv.DictReader(stream) if row["seq"] == "211")
    p, q, n = (int(row[k]) for k in ("p", "q", "n"))
    return worked_example(n, p, q, checks)


def worked_example(n, p, q, checks):
    if p*q != n:
        raise ValueError("Invalid example")
    for pos, (k, parity) in enumerate(checks, 1):
        s = math.isqrt(k*n-1)+1
        s += (parity-s) % 2
        t = math.isqrt(s*s-k*n)
        if t*t == s*s-k*n and any(math.gcd(n, end) in (p,q) for end in (s-t, s+t)):
            return dict(product=str(n), smaller_prime=str(p), larger_prime=str(q), position=pos,
                        multiplier=k, midpoint=str(s), square_root_of_difference=str(t))
    raise ValueError("No direct factor for the worked example")


def timing_archive(path, sha):
    content = checked(path, sha)
    fields = {f"{n}.npy" for n in ("names", "sample_sha256", "cpu", "block_cpu_ns", "order_ids", "visits", "rounds_done")}
    with ZipFile(io.BytesIO(content)) as raw:
        if set(raw.namelist()) != fields:
            raise ValueError("Unexpected fields in the timing archive")
    return content


def write_bundle(name, downloads, date=(2026, 12, 7)):
    with ZipFile(OUT / name, "w") as archive:
        for filename, content in sorted(downloads.items()):
            entry = ZipInfo(filename, date_time=(*date, 0, 0, 0))
            entry.external_attr = 0o100644 << 16
            archive.writestr(entry, content, compress_type=ZIP_STORED if filename.endswith(".npz") else ZIP_DEFLATED)


def export(study):
    results = study / "results"
    decision = read(results / "selected.json")
    frozen = read(results / "freeze.json", decision["freeze_sha256"])
    choice = read(results / "choice.json", decision["choice_sha256"])
    tail = read(results / "catalogue-tail.json")
    checked(results / "selected.json", tail["accepted_sha256"])
    checked(study / "catalogue_tail.py", tail["script_sha256"])
    summary = dict(block_size=frozen["block"], selected=decision["name"], schedules=frozen["plans"], phases={})
    downloads = {}
    for phase, sha in (("discovery", choice["discovery_sha256"]), ("confirmation", decision["confirmation_sha256"])):
        record = read(results / f"{phase}.json", sha)
        summary["phases"][phase] = {k:record[k] for k in ("products","rounds","names","direct","full","timings_sha256")}
        summary["phases"][phase]["seed"] = frozen[phase]["seed"]
        filename = f"{phase}-timings.npz"
        downloads[filename] = timing_archive(results / filename, record["timings_sha256"])
    summary["example"] = example(results, frozen["confirmation"]["seed"], decision["checks"])
    summary["catalogue"] = dict(total=tail["catalogue_size"], infeasible_omissions=len(tail["infeasible"]),
                                dominated_omissions=len(tail["dominated"]), inactive_retained=tail["inactive_selected"],
                                missing=[dict(check=r["check"], lifts=r["lifts"]) for r in tail["possible"]],
                                full_coverage_schedule=tail["full_coverage_schedule"], cohorts=tail["cohorts"])
    OUT.mkdir(parents=True, exist_ok=True)
    copyfile(results / "length-curve.png", OUT / "length-curve.png")
    public_json = (json.dumps(summary, indent=2, allow_nan=False)+"\n").encode()
    (OUT / "ratio-screen.json").write_bytes(public_json)
    downloads["ratio-screen.json"] = public_json
    downloads["recalculate.py"] = (SITE / "replay_ratio_screen.py").read_bytes()
    write_bundle("timings-and-replay.zip", downloads)


def public_pairs(path, meta):
    content = checked(path, meta["cases_sha256"])
    output = io.StringIO()
    output.write("p,q\n")
    count = 0
    with gzip.open(io.BytesIO(content), "rt", encoding="ascii", newline="") as stream:
        for row in csv.DictReader(stream):
            p, q, n = (int(row[k]) for k in ("p", "q", "n"))
            if (int(row["seq"]) != count or not p < q or p*q != n
                    or p.bit_length() != 30 or q.bit_length() != 30 or n.bit_length() != 60):
                raise ValueError("Invalid synthetic pair")
            output.write(f"{p},{q}\n")
            count += 1
    if count != meta["count"]:
        raise ValueError("Incomplete sample")
    return output.getvalue().encode("ascii")


def export_extension(study):
    extension = study / "ratio_extension"
    confirmation = extension / "confirmation"
    results = confirmation / "results"
    audit = read(results / "audit.json")
    checked(confirmation / "audit_extension.py", audit["audit_source_sha256"])
    decision = read(results / "selected.json", audit["selection_sha256"])
    frozen = read(results / "freeze.json", decision["freeze_sha256"])
    pilot = read(extension / "results/plan.json", frozen["pilot_plan_sha256"])
    baseline = read(study / "results/selected.json", pilot["control_sha256"])
    fixed = frozen["plans"]["fixed160"]
    extended = frozen["plans"]["extended168"]
    if (not audit["verified"] or audit["selected"] != decision["name"] or baseline["checks"] != fixed
            or extended != fixed + pilot["extra_checks"] or len(set(map(tuple, extended))) != 168
            or len(fixed) != 160 or frozen["binary_sha256"] != pilot["binary_sha256"]):
        raise ValueError("The audited selection and its precursor disagree")
    summary = dict(workload="60-bit products of two distinct 30-bit primes", processor=frozen["cpu_model"],
                   block_size=frozen["block"], selected=decision["name"], schedules=frozen["plans"],
                   fresh_products=decision["fresh_products"], verified_timed_answers=decision["verified_timed_answers"],
                   freeze_sha256=decision["freeze_sha256"], audit_selection_sha256=audit["selection_sha256"],
                   exact_square_tests_in_audit=audit["exact_integer_square_tests"], cohorts={})
    downloads = {}
    for name, seed in frozen["cohorts"].items():
        record = read(results / f"{name}.json", decision["cohort_sha256"][name])
        meta = read(results / f"sample-{seed}.json", record["sample_sha256"])
        if (record["cohort"] != name or record["seed"] != meta["seed"] or meta["seed"] != seed
                or record["freeze_sha256"] != decision["freeze_sha256"] or meta["plan_sha256"] != record["freeze_sha256"]
                or record["products"] != meta["count"] or audit["direct_hits"][name] != record["direct"]):
            raise ValueError("Cohort records differ from the audited sample")
        pairs = public_pairs(results / f"cases-{seed}.csv.gz", meta)
        downloads[f"{name}-pairs.csv"] = pairs
        timings = f"{name}-timings.npz"
        downloads[timings] = timing_archive(results / timings, record["timings_sha256"])
        cohort = {k: record[k] for k in ("seed", "products", "rounds", "names", "direct", "timings_sha256",
                                         "full", "verified_timed_answers", "common_miss_screen", "extra_hit_timing")}
        cohort["pairs_sha256"] = hashlib.sha256(pairs).hexdigest()
        summary["cohorts"][name] = cohort
        if name == "A":
            case = record["examples"]["additional"]
            summary["example"] = worked_example(case["n"], case["p"], case["q"], extended)
    data = (json.dumps(summary, indent=2, allow_nan=False)+"\n").encode()
    OUT.mkdir(parents=True, exist_ok=True)
    (OUT / "extension-168.json").write_bytes(data)
    downloads["extension-168.json"] = data
    downloads["recalculate.py"] = (SITE / "replay_ratio_extension.py").read_bytes()
    downloads["replay_ratio_screen.py"] = (SITE / "replay_ratio_screen.py").read_bytes()
    write_bundle("extension-168.zip", downloads)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("study", type=Path, help="the local length_sweep directory")
    parser.add_argument("--extension", action="store_true", help="also export the fresh 168-check confirmation")
    args = parser.parse_args()
    export(args.study)
    if args.extension:
        export_extension(args.study)
