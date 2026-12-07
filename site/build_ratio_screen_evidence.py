"""Export the public evidence for the 60-bit ratio screen from its local length sweep."""
import argparse
import csv
import gzip
import hashlib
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
        downloads[filename] = checked(results / filename, record["timings_sha256"])
        with ZipFile(results / filename) as raw:
            fields = {f"{n}.npy" for n in ("names","sample_sha256","cpu","block_cpu_ns","order_ids","visits","rounds_done")}
            if set(raw.namelist()) != fields:
                raise ValueError("Unexpected fields in the timing archive")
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
    with ZipFile(OUT / "timings-and-replay.zip", "w") as archive:
        for name, content in sorted(downloads.items()):
            entry = ZipInfo(name, date_time=(2026,12,7,0,0,0))
            entry.external_attr = 0o100644 << 16
            archive.writestr(entry, content, compress_type=ZIP_STORED if name.endswith(".npz") else ZIP_DEFLATED)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("study", type=Path, help="the local length_sweep directory")
    export(parser.parse_args().study)
