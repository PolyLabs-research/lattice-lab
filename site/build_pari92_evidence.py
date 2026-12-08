"""Export the 92-bit screen and timing controls from the local midpoint92 study."""
import argparse
import hashlib
import json
from pathlib import Path

from build_ratio_screen_evidence import OUT, SITE, checked, read, write_bundle


def json_bytes(value):
    return (json.dumps(value, indent=2, ensure_ascii=False, allow_nan=False)+"\n").encode()


def export(study):
    results = study / "results"
    orders = study / "call_order/results"
    main = read(results / "audit.json")
    control = read(results / "direct-control.json")
    cross = read(orders / "audit.json")
    repeats = read(orders / "repeats/audit.json")
    main_manifest = read(results / "manifest.json", main["manifest"])
    cross_manifest = read(orders / "manifest.json", cross["manifest"])
    threshold = read(results / "design.json", main_manifest["design"])["target_ns"]
    bundle = {"recalculate.py": (SITE / "replay_pari92.py").read_bytes(),
              "screen/audit.json": checked(results / "audit.json"),
              "interleaved/audit.json": checked(results / "direct-control.json"),
              "crossover/audit.json": checked(orders / "audit.json"),
              "repeats/audit.json": checked(orders / "repeats/audit.json")}
    for name, h in main_manifest["files"].items():
        bundle["screen/"+name] = checked(results / name,h)
    for name,h in control["file_hashes"].items():
        bundle["interleaved/"+name] = checked(results / name,h)
    for name,h in cross_manifest["files"].items():
        bundle["crossover/"+name] = checked(orders / name,h)
    for i in (1,2):
        directory = orders / "repeats" / f"run-{i}"
        run = read(directory / "direct-control.json", repeats["hashes"][f"repeat_{i}"])
        for name,h in run["file_hashes"].items():
            bundle[f"repeats/run-{i}/"+name] = checked(directory / name,h)
    summary = dict(title="92-bit ratio screen and complete PARI calls", date="2026-12-08",
                   workload="Uniformly sampled balanced 92-bit products of two distinct 46-bit primes",
                   hardware="One AMD Ryzen AI Max+ 395 core", solver="PARI 2.15.4, one thread",
                   units="Thread CPU nanoseconds unless the field specifies milliseconds. Positive savings favor screening.",
                   target_ns_per_miss=threshold,
                   screen={k:v for k,v in main.items() if k not in ("manifest","warm_passes","post_passes")},
                   interleaved={k:v for k,v in control.items() if k not in ("design","file_hashes")},
                   matched_order={k:v for k,v in cross.items() if k not in ("manifest",)},
                   unchanged_harness_repeats={k:v for k,v in repeats.items() if k not in ("design","hashes")},
                   evidence_sha256={name:hashlib.sha256(data).hexdigest()
                                    for name,data in sorted(bundle.items())})
    blob = json_bytes(summary)
    (OUT / "pari92.json").write_bytes(blob)
    bundle["pari92.json"] = blob
    write_bundle("pari92.zip", bundle, date=(2026,12,8))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("study",type=Path,help="the project's midpoint92 directory")
    export(parser.parse_args().study)
