"""Reconcile the two sets of fits to how d is spread over the census's classes.

Exploratory, nothing registered. It reads the census records only and runs in a few seconds:

    python examples/qec-census-4/regularity/reconcile/reconcile.py > .../reconcile/reconcile.out

The two sets:

- the NOTE (`../README.md`, from `../scripts/verify-theory-2`): k = 4 connected classes, one
  point per group (isomorphic tori counted once), groups of at least 20 classes;
- the DASHBOARD (`../../dashboards/build.py`, `bulk()` and `population_fits()`): connected classes
  of every k, one point per n (every stage 3a torus at that n pooled, isomorphic copies
  included), n >= 30.

Every exponent is a least-squares slope of log(statistic) on log(n), with 1.96 standard errors.
"""

from __future__ import annotations

import glob
import json
import math
from collections import defaultdict
from pathlib import Path

import numpy as np
from scipy import stats

EX = Path(__file__).resolve().parents[3]


def grp(ell: int, m: int) -> tuple[int, int]:
    """The invariant factors of Z_l x Z_m: tori with the same pair carry the same codes."""
    g = math.gcd(ell, m)
    return (g, ell * m // g)


def quantile(xs: list[float], q: float) -> float:
    """The dashboard's percentile (`build.py` `_quantile`): linear interpolation."""
    xs = sorted(xs)
    pos = (len(xs) - 1) * q
    lo = math.floor(pos)
    hi = min(lo + 1, len(xs) - 1)
    return xs[lo] + (xs[hi] - xs[lo]) * (pos - lo)


def slope(ns, ys) -> tuple[float, float]:
    r = stats.linregress(np.log(np.array(ns, float)), np.log(np.array(ys, float)))
    return r.slope, 1.96 * r.stderr


# ---------------------------------------------------------------- the records

S3A: dict[tuple[int, int], dict] = {}  # stage 3a: every class of the torus has an exact d
for path in sorted(glob.glob(str(EX / "qec-census-3" / "data" / "*.jsonl"))):
    lines = [json.loads(x) for x in open(path) if x.strip()]
    head = lines[0]
    assert all(r["status"] == "complete" for r in lines[1:]), path
    S3A[(head["l"], head["m"])] = {"n": head["n"], "hdr": head["classes"], "rows": lines[1:]}

LATER: dict[tuple[int, int], dict] = {}  # stages 3b, 3c and 4: bounds, exact d for the top only
for study, stage in (("qec-census-3b", "3b"), ("qec-census-3c", "3c"), ("qec-census-4", "4")):
    for x in open(EX / study / "records.jsonl"):
        r = json.loads(x)
        if r.get("job") != "torus":
            continue
        rows = r.get("rows") or []
        conn = [y for y in rows if y["connected"]]
        best = {int(k): v for k, v in (r.get("best", {}).get("connected") or {}).items()}
        LATER[(r["l"], r["m"])] = {
            "n": r["n"],
            "stage": stage,
            "hdr": r.get("classes") or 0,
            "conn": len(conn),
            "k4": sum(1 for y in conn if y["k"] == 4),
            "best": best,
            "exact": sum(1 for y in conn if (y.get("exact") or {}).get("status") == "complete"),
        }
assert not set(S3A) & set(LATER)

n_conn = sum(1 for t in S3A.values() for r in t["rows"] if r["connected"])
print("1. THE RECORDS")
print(
    f"stage 3a: {len(S3A)} tori, {sum(1 for t in S3A.values() if t['hdr'])} with codes, "
    f"{n_conn} connected classes, every one with an exact d"
)


def points(k4: bool, dedupe: bool, unit: str, floor: int, n_min: int) -> list[tuple[int, list]]:
    """Stage 3a's connected classes as one point per n or per group: (n, the d of each class)."""
    seen: set = set()
    at: dict = defaultdict(list)
    for (ell, m), t in sorted(S3A.items()):
        g = grp(ell, m)
        if dedupe:
            if (t["n"], g) in seen:
                continue
            seen.add((t["n"], g))
        ds = [r["d"] for r in t["rows"] if r["connected"] and (r["k"] == 4 or not k4)]
        if ds:
            at[(t["n"],) if unit == "n" else (t["n"], ell, m)].extend(ds)
    return sorted((key[0], ds) for key, ds in at.items() if key[0] >= n_min and len(ds) >= floor)


distinct = sum(len(ds) for _, ds in points(False, True, "group", 1, 0))
print(
    f"isomorphic tori counted once: {distinct} connected classes "
    f"({n_conn - distinct} of the {n_conn} are second and third copies)"
)

COLS = ("mean", "median", "p90", "max", "classes")


def stats_of(pts) -> dict[str, list[float]]:
    return {
        "mean": [float(np.mean(ds)) for _, ds in pts],
        "median": [float(np.median(ds)) for _, ds in pts],
        "p90": [quantile(ds, 0.9) for _, ds in pts],
        "max": [float(max(ds)) for _, ds in pts],
        "classes": [float(len(ds)) for _, ds in pts],
    }


def report(pts, label: str) -> dict[str, tuple[float, float]]:
    ns = [n for n, _ in pts]
    out = {c: slope(ns, ys) for c, ys in stats_of(pts).items()}
    cells = "  ".join(f"{c} {out[c][0]:.3f}±{out[c][1]:.3f}" for c in COLS)
    print(f"{label:46s} {len(pts):3d} pts, n {min(ns):3d}-{max(ns)}  {cells}")
    return out


# ---------------------------------------------------------------- the exponents

print("\n2. THE TWO PUBLISHED SETS, RECOMPUTED FROM THE RECORDS")
dash = report(points(False, False, "n", 1, 30), "dashboard (0.674, 0.673, 0.618)")
note = report(points(True, True, "group", 20, 42), "note (0.686, 0.708, 0.681, 0.670)")
assert [round(dash[c][0], 3) for c in ("median", "p90", "max")] == [0.674, 0.673, 0.618]
assert [round(note[c][0], 3) for c in COLS[:4]] == [0.686, 0.708, 0.681, 0.670]

print("\n3. FROM THE DASHBOARD TO THE NOTE, ONE CHANGE AT A TIME")
report(points(False, False, "n", 1, 30), "0 the dashboard")
report(points(False, True, "n", 1, 30), "1 + isomorphic copies counted once")
report(points(True, True, "n", 1, 30), "2 + k = 4 only")
report(points(True, True, "group", 1, 30), "3 + one point per group, not per n")
report(points(True, True, "group", 20, 30), "4 + groups of at least 20 classes (the note)")
print(
    "(every group of 20 or more k = 4 classes has n >= 42, so the note's n >= 42 changes nothing)"
)

print("\n4. STEP 2 IS NINE SIZES, NOT A MIXING OF k")
all_k = dict(points(False, True, "n", 1, 30))
only4 = dict(points(True, True, "n", 1, 30))
for n, ds in sorted(all_k.items()):
    if n not in only4:
        ks = sorted(
            {r["k"] for t in S3A.values() if t["n"] == n for r in t["rows"] if r["connected"]}
        )
        print(
            f"  n = {n:3d}: no k = 4 class; k = {ks}, {len(ds):4d} classes, "
            f"median d {np.median(ds):4.1f}, largest {max(ds)}"
        )
report(
    [(n, ds) for n, ds in sorted(all_k.items()) if n in only4],
    "every k, only the sizes that have a k = 4 class",
)
share = sum(len(only4[n]) for n in only4) / sum(len(all_k[n]) for n in only4)
print(f"at those sizes {100 * share:.0f}% of the connected classes have k = 4")

# ---------------------------------------------------------------- what a size's pool holds

print("\n5. WHAT THE POOL AT ONE SIZE HOLDS")
groups_3a = {(t["n"], grp(ell, m)) for (ell, m), t in S3A.items() if t["hdr"]}
copies = defaultdict(list)
for (ell, m), t in sorted(S3A.items()):
    if t["hdr"]:
        copies[(t["n"], grp(ell, m))].append(f"{ell}x{m}")
for n in (168, 180, 192, 196, 198):
    parts = []
    for (nn, _g), names in sorted(copies.items()):
        if nn == n:
            t = S3A[tuple(map(int, names[0].split("x")))]
            parts.append(f"{' = '.join(names)}: {sum(1 for r in t['rows'] if r['connected'])}")
    pooled = sum(len(ds) for nn, ds in points(False, False, "n", 1, 0) if nn == n)
    once = sum(len(ds) for nn, ds in points(False, True, "n", 1, 0) if nn == n)
    print(f"  n = {n}: the dashboard pools {pooled}; counted once {once}  [{'; '.join(parts)}]")

print("\ngroups with codes at n <= 200 that stage 3a does not hold (held out of stage 1):")
held = {}
for (ell, m), t in sorted(LATER.items(), key=lambda kv: (kv[1]["n"], kv[0])):
    if t["n"] > 200 or not t["conn"] or (t["n"], grp(ell, m)) in groups_3a:
        continue
    if (t["n"], grp(ell, m)) in held:
        continue
    held[(t["n"], grp(ell, m))] = (f"{ell}x{m}", t)
    here = sum(len(ds) for nn, ds in points(False, True, "n", 1, 0) if nn == t["n"])
    top = {k: v["d"] for k, v in sorted(t["best"].items())}
    assert all(v["settled"] for v in t["best"].values())
    print(
        f"  n = {t['n']:3d}  {ell}x{m:<3d} {t['conn']:5d} connected classes ({t['k4']:4d} with "
        f"k = 4), {t['exact']:2d} with an exact d; best d by k {top}; "
        f"stage 3a holds {here} at this n"
    )
missing = sum(t["conn"] for _, t in held.values())
print(
    f"{len(held)} groups at {len({n for n, _ in held})} sizes, {missing} connected classes: "
    f"{100 * missing / (missing + distinct):.0f}% of the connected classes at n <= 200"
)

mx_3a = {n: max(ds) for n, ds in points(False, True, "n", 1, 30)}
mx_all = dict(mx_3a)
for (n, _), (_, t) in held.items():
    mx_all[n] = max(mx_all.get(n, 0), max(v["d"] for v in t["best"].values()))
for label, mx in (
    ("largest d per n, stage 3a alone (the dashboard)", mx_3a),
    ("largest d per n, the held-out groups added", mx_all),
):
    b, e = slope(sorted(mx), [mx[n] for n in sorted(mx)])
    print(f"{label:50s} {len(mx):3d} sizes  {b:.3f}±{e:.3f}")

# ---------------------------------------------------------------- a free check of the note's fit

print("\n6. THE HELD-OUT GROUPS AGAINST THE NOTE'S FIT FOR THE LARGEST d (k = 4, per group)")
pts = points(True, True, "group", 20, 42)
ns = np.array([n for n, _ in pts], float)
mx = np.array([max(ds) for _, ds in pts], float)
fit = stats.linregress(np.log(ns), np.log(mx))
resid = np.log(mx) - (fit.intercept + fit.slope * np.log(ns))
print(
    f"fit on stage 3a's {len(pts)} groups: largest d = {math.exp(fit.intercept):.3f} n^"
    f"{fit.slope:.3f}; residuals' spread {resid.std(ddof=2):.3f} in log d"
)
new_n, new_mx = [], []
for (n, _), (name, t) in sorted(held.items()):
    if t["k4"] >= 20 and 4 in t["best"]:
        pred = math.exp(fit.intercept) * n**fit.slope
        d = t["best"][4]["d"]
        new_n.append(n)
        new_mx.append(d)
        print(
            f"  n = {n:3d}  {name:5s} {t['k4']:4d} k = 4 classes: largest d {d:2d}, the fit gives "
            f"{pred:5.2f} ({d - pred:+.2f})"
        )
errs = np.array(new_mx) - math.exp(fit.intercept) * np.array(new_n, float) ** fit.slope
print(
    f"{len(errs)} held-out groups: mean error {errs.mean():+.2f}, largest {abs(errs).max():.2f} "
    f"(one step of d is 2)"
)
b, e = slope(list(ns) + new_n, list(mx) + new_mx)
print(f"refitted on all {len(ns) + len(new_n)} groups: largest d ~ n^{b:.3f}±{e:.3f}")

# ---------------------------------------------------------------- the best of a fixed sample


def expected_max(ds: list[int], n0: int) -> float:
    """The expected largest d among n0 classes drawn without replacement (exact)."""
    ds = sorted(ds)
    total, prev = 0.0, 0.0
    for v in sorted(set(ds)):
        c = sum(1 for x in ds if x <= v)
        cdf = math.comb(c, n0) / math.comb(len(ds), n0) if c >= n0 else 0.0
        total += v * (cdf - prev)
        prev = cdf
    return total


print("\n7. THE BEST OF A SAMPLE OF 20 CLASSES AGAINST THE REAL LARGEST d")
for label, pts in (
    ("the note's points", points(True, True, "group", 20, 42)),
    ("the dashboard's points with 20 or more classes", points(False, False, "n", 20, 30)),
):
    ns_ = [n for n, _ in pts]
    b1, e1 = slope(ns_, [expected_max(ds, 20) for _, ds in pts])
    b2, e2 = slope(ns_, [max(ds) for _, ds in pts])
    print(
        f"  {label:48s} {len(pts)} pts  sample of 20: {b1:.3f}±{e1:.3f}   "
        f"all classes: {b2:.3f}±{e2:.3f}"
    )

# ---------------------------------------------------------------- the count of classes

print("\n8. HOW THE NUMBER OF CLASSES GROWS: THREE FIGURES IN THE NOTES")
EVERY = {}
for (ell, m), t in S3A.items():
    conn = [r for r in t["rows"] if r["connected"]]
    EVERY[(ell, m)] = {
        "n": t["n"],
        "stage": "3a",
        "hdr": t["hdr"],
        "conn": len(conn),
        "k4": sum(1 for r in conn if r["k"] == 4),
    }
EVERY.update(LATER)
print(
    f"all stages: {len(EVERY)} tori, {sum(1 for t in EVERY.values() if t['hdr'])} with codes, "
    f"{sum(t['hdr'] for t in EVERY.values())} classes"
)


def per_torus(field, lo=0, hi=10**9, dedupe=False, floor=1, stage=None):
    seen, out = set(), []
    for (ell, m), t in sorted(EVERY.items()):
        if stage and t["stage"] != stage:
            continue
        if dedupe:
            if (t["n"], grp(ell, m)) in seen:
                continue
            seen.add((t["n"], grp(ell, m)))
        if lo <= t["n"] <= hi and t[field] >= floor:
            out.append((t["n"], t[field]))
    return out


def per_n(field, lo=0, hi=10**9):
    at: dict[int, int] = defaultdict(int)
    for n, c in per_torus(field, lo, hi, dedupe=True):
        at[n] += c
    return sorted(at.items())


def count_fit(pairs, label):
    b, e = slope([n for n, _ in pairs], [c for _, c in pairs])
    lo, hi = min(n for n, _ in pairs), max(n for n, _ in pairs)
    print(f"  {label:66s} {len(pairs):3d} pts, n {lo:3d}-{hi}  n^{b:.2f}±{e:.2f}")
    return b


b = count_fit(per_torus("hdr"), "dashboard, 2.48: every class, per torus, copies kept")
assert round(b, 2) == 2.48
count_fit(per_n("conn", 60, 384), "note, 2.70: connected, summed per n over groups, n 60-384")
b = count_fit(
    per_torus("k4", 42, 198, True, 20, "3a"),
    "note's check, 2.1: k = 4, per group of 20 or more, stage 3a",
)
assert round(b, 1) == 2.1
print("like for like, every stage, n 12-400:")
count_fit(per_torus("conn", dedupe=True), "connected, per group")
count_fit(per_n("conn"), "connected, summed per n over groups")
count_fit(per_torus("k4", dedupe=True), "k = 4 connected, per group")
count_fit(per_n("k4"), "k = 4 connected, summed per n over groups")
print("like for like, n 12-198:")
count_fit(per_torus("conn", hi=198, dedupe=True), "connected, per group")
count_fit(per_n("conn", hi=198), "connected, summed per n over groups")
count_fit(per_torus("k4", hi=198, dedupe=True), "k = 4 connected, per group")
count_fit(per_n("k4", hi=198), "k = 4 connected, summed per n over groups")
for n in (360, 396):
    sizes = sorted({t["conn"] for (ell, m), t in EVERY.items() if t["n"] == n and t["conn"]})
    print(f"  groups at n = {n} hold {sizes} connected classes")

# ---------------------------------------------------------------- the top of each group

print("\n9. HOW THIN THE TOP IS, PER GROUP (k = 4, connected, groups of 20 or more classes)")
pts = points(True, True, "group", 20, 42)
at_max = [sum(1 for d in ds if d == max(ds)) / len(ds) for _, ds in pts]
below = [sum(1 for d in ds if d == max(ds) - 2) / len(ds) for _, ds in pts]
print(
    f"{len(pts)} groups: share of classes at the largest d: median {np.median(at_max):.3f}, "
    f"range {min(at_max):.4f} to {max(at_max):.3f}"
)
print(
    f"           share one step below it:           median {np.median(below):.3f}, "
    f"range {min(below):.3f} to {max(below):.3f}"
)
few = sum(1 for _, ds in pts if sum(1 for d in ds if d == max(ds)) <= 2)
print(f"           groups whose largest d is held by one or two classes: {few}")
big = sorted(pts, key=lambda p: -len(p[1]))[:8]
for n, ds in sorted(big):
    top = max(ds)
    hist = {d: sum(1 for x in ds if x == d) for d in sorted(set(ds))}
    print(
        f"  n = {n:3d}  {len(ds):4d} classes, most common d {max(hist, key=hist.get):2d}, "
        f"largest {top}: {hist[top]:3d} at it ({100 * hist[top] / len(ds):4.1f}%), "
        f"{hist.get(top - 2, 0):4d} one step below ({100 * hist.get(top - 2, 0) / len(ds):4.1f}%)"
    )
