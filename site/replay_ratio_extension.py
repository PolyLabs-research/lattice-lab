"""Recalculate both timing intervals and the direct recoveries on all supplied products."""
import csv
import hashlib
import json
import math
from pathlib import Path

from replay_ratio_screen import check_timings, first_factor, strongest_lifts


def replay_pairs(path, record, fixed, extended, catalogue, seen):
    if hashlib.sha256(path.read_bytes()).hexdigest() != record["pairs_sha256"]:
        raise ValueError(f"Unexpected sample in {path.name}")
    count, old_hits, outside = 0, 0, 0
    new_hits = [0] * (len(extended)-len(fixed))
    with path.open(encoding="ascii", newline="") as stream:
        for row in csv.DictReader(stream):
            p, q = int(row["p"]), int(row["q"])
            n = p*q
            if (p >= q or p.bit_length() != 30 or q.bit_length() != 30 or n.bit_length() != 60
                    or p in seen or q in seen):
                raise ValueError("Invalid or repeated prime operand")
            seen.update((p, q))
            count += 1
            pos, factor = first_factor(n, extended)
            if not pos:
                continue
            if factor not in (p, q):
                raise ArithmeticError("Direct split disagrees with the supplied factors")
            if pos <= len(fixed):
                old_hits += 1
            else:
                new_hits[pos-len(fixed)-1] += 1
                old_pos, _ = first_factor(n, catalogue)
                outside += int(old_pos == 0)
    direct = dict(fixed_direct=old_hits, extended_direct=old_hits+sum(new_hits), added=sum(new_hits),
                  added_outside_entire_old_catalogue=outside, first_new_hits=new_hits)
    if count != record["products"] or direct != record["direct"]:
        raise ArithmeticError("Direct-hit counts differ from the published values")
    print(f"  {old_hits:,} early pairs with 160, {direct['extended_direct']:,} with 168; {outside} beyond the old catalogue.")
    return direct


def main():
    folder = Path(__file__).resolve().parent
    study = json.loads((folder / "extension-168.json").read_text())
    fixed = list(map(tuple, study["schedules"]["fixed160"]))
    extended = list(map(tuple, study["schedules"]["extended168"]))
    catalogue = sorted({(4*a*b, (a+b)%2) for a in range(1, 33) for b in range(1, a+1) if math.gcd(a,b) == 1})
    if (len(fixed) != 160 or len(set(extended)) != len(extended) or len(extended) != 168
            or extended[:160] != fixed or not set(fixed) <= set(catalogue)
            or not set(extended[160:]).isdisjoint(catalogue) or len(catalogue) != 282
            or strongest_lifts(fixed[-1:])):
        raise ValueError("Unexpected ratio schedules")
    seen, lower_bounds = set(), []
    fresh = answers = fixed_hits = extra = first_new = 0
    fixed_ns = extended_ns = inputs_per_solver = 0
    for name, record in study["cohorts"].items():
        check_timings(folder, name, record, study["block_size"], record["seed"])
        direct = replay_pairs(folder / f"{name}-pairs.csv", record, fixed, extended, catalogue, seen)
        fixed_hits += direct["fixed_direct"]
        extra += direct["added"]
        first_new += direct["first_new_hits"][0]
        totals = record["full"]["total_cpu_ns"]
        fixed_ns += totals["fixed160"]
        extended_ns += totals["extended168"]
        calls = record["rounds"] * record["products"]
        if 2*calls != record["verified_timed_answers"]:
            raise ValueError("Unexpected timed answer count")
        fresh += record["products"]
        inputs_per_solver += calls
        answers += 2*calls
        lower_bounds.append(record["full"]["comparisons"]["extended168_vs_fixed160"]["paired95"][0])
    chosen = "extended168" if min(lower_bounds) > 0 else "fixed160"
    if (fresh != study["fresh_products"] or answers != study["verified_timed_answers"]
            or chosen != study["selected"] or len(seen) != 2*fresh):
        raise ValueError("Selection or aggregate counts differ")
    example = study["example"]
    n, p, q = (int(example[k]) for k in ("product", "smaller_prime", "larger_prime"))
    pos, factor = first_factor(n, extended)
    k, parity = extended[pos-1]
    s, t = int(example["midpoint"]), int(example["square_root_of_difference"])
    if (p*q != n or factor not in (p, q) or pos != example["position"] or pos <= len(fixed)
            or k != example["multiplier"] or s%2 != parity or s*s-k*n != t*t or (s-2)**2 >= k*n
            or first_factor(n, catalogue)[0]):
        raise ArithmeticError("Worked example differs from the published square check")
    print(f"\n{fresh:,} products, {extra} extra direct pairs ({100*extra/fixed_hits:.2f}% more early splits).")
    print(f"Complete CPU saved {100*(1-extended_ns/fixed_ns):.4f}% or {(fixed_ns-extended_ns)/inputs_per_solver:.2f} ns per product.")
    print(f"First new check in the last fixed slot adds {first_new} pairs. Selected {chosen}; {answers:,} timed answers.")
    print(f"Check {pos} splits {n} into {p} and {q}.")


if __name__ == "__main__":
    main()
