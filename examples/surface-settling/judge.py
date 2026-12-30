"""Judge PREDICTIONS.md against records.jsonl. Written before the records existed.

python examples/surface-settling/judge.py      # prints the verdicts, writes results.json
"""

from __future__ import annotations

import json
import math
from collections import defaultdict
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
RESAMPLES = 4000
KELLY = 0.2215  # Gumbel's
CLOSED = ("klein", "double-torus", "sphere", "projective")
EDGED = ("plane", "cylinder", "mobius")
CAP = 2000


def z_limit(k: int, alpha: float = 0.01) -> float:
    """Two-sided normal bound for one of k tests judged at alpha in all."""
    from statistics import NormalDist

    return NormalDist().inv_cdf(1 - alpha / k / 2)


def quiet() -> dict:
    """Times measured cell by cell (quiet.py) for soups whose whole grid never repeated by the cap:
    {(shape, mode, rule, surface, grid, seed): time, or None when cells still change irregularly}"""
    path = HERE / "quiet.jsonl"
    rows = [json.loads(line) for line in path.open()] if path.exists() else []
    return {tuple(row["key"]): row["time"] for row in rows}


def settling(record: dict, by_cell: dict | None = None) -> float:
    """The generation the final cycle begins, or the grid empties; for a soup that did neither by
    the cap, the time measured cell by cell; infinite when there is none."""
    key = (
        record["shape"],
        str(record["triangle_mode"]),
        record["rule"],
        record.get("surface", "torus"),
        str(record["grid"]),
        record["seed"],
    )
    if record["no_repeat_before"] is not None and by_cell and by_cell.get(key) is not None:
        return by_cell[key]
    if record["transient"] is not None:
        return record["transient"]
    if record["no_repeat_before"] is None and record["extinction_step"] is not None:
        return record["extinction_step"]
    return math.inf


def cells(grid) -> int:
    if isinstance(grid, int):
        return grid * grid
    w, h = grid.split("x")
    return int(w) * int(h)


def load() -> dict:
    """{(shape, mode, rule): {surface: {cells: {seed: time}}}}"""
    out: dict = defaultdict(lambda: defaultdict(lambda: defaultdict(dict)))
    by_cell = quiet()
    for line in (HERE / "records.jsonl").open():
        r = json.loads(line)
        key = (r["shape"], r["triangle_mode"], r["rule"])
        surface, n = r.get("surface", "torus"), cells(r["grid"])
        if surface == "mobius" and r["shape"] == "hexagon":  # (L + 1) x L stands for L x L
            n = int(r["grid"].split("x")[1]) ** 2
        out[key][surface][n][r["seed"]] = settling(r, by_cell)
    return out


def column(times: dict) -> np.ndarray:
    return np.array([times[s] for s in sorted(times)], dtype=float)


def shift(a: np.ndarray, b: np.ndarray, rng) -> tuple[float, float]:
    """median(b) - median(a) for runs paired by seed, and its bootstrap error."""
    pick = rng.integers(0, len(a), size=(RESAMPLES, len(a)))
    drawn = np.median(b[pick], axis=1) - np.median(a[pick], axis=1)
    return float(np.median(b) - np.median(a)), float(drawn.std(ddof=1))


def pooled(values, errors) -> tuple[float, float]:
    w = 1 / np.maximum(np.asarray(errors, dtype=float), 0.25) ** 2  # times are whole generations
    return float((w * values).sum() / w.sum()), float(1 / math.sqrt(w.sum()))


def slope(rows: dict, sizes, rng, pick=None) -> np.ndarray:
    """Least-squares slope of the median in ln L, for every bootstrap resample."""
    x = np.log(np.sqrt(np.array(sizes, dtype=float)))
    x = x - x.mean()
    medians = []
    for i, n in enumerate(sizes):
        t = column(rows[n])
        medians.append(np.median(t[pick[i]], axis=1))
    return (x[:, None] * np.array(medians)).sum(axis=0) / (x**2).sum()


def kelly(q10, q50, q90):
    return (q90 + q10 - 2 * q50) / (q90 - q10)


def main() -> None:
    rng = np.random.default_rng(0)
    data = load()
    big = [32 * 32, 64 * 64, 128 * 128]
    result: dict = {"unsettled": [], "medians": {}}
    for key, surfaces in data.items():
        for surface, by_size in surfaces.items():
            for n, times in sorted(by_size.items()):
                t = column(times)
                name = "|".join(str(k) for k in key)
                result["medians"].setdefault(name, {}).setdefault(surface, {})[n] = [
                    float(np.median(t)),
                    len(t),
                    int(np.isinf(t).sum()),
                ]
                if np.isinf(t).any():
                    result["unsettled"].append([name, surface, n, int(np.isinf(t).sum()), len(t)])

    def family(pairs, limit):
        rows, never = [], []
        for key, base, surface in pairs:
            if any(
                np.isinf(column(data[key][s][n])).mean() > 0.05
                for s in (base, surface)
                for n in big
            ):
                never.append([key, surface])
                continue
            values, errors, relative = [], [], []
            for n in big:
                a, b = column(data[key][base][n]), column(data[key][surface][n])
                keep = np.isfinite(a) & np.isfinite(b)
                d, e = shift(a[keep], b[keep], rng)
                values.append(d), errors.append(e), relative.append(d / np.median(a[keep]))
            d, e = pooled(values, errors)
            rows.append(
                {
                    "rule": key,
                    "surface": surface,
                    "against": base,
                    "shift": d,
                    "error": e,
                    "z": d / e,
                    "by_size": values,
                    "relative": float(np.mean(relative)),
                }
            )
        worst = max(abs(r["z"]) for r in rows)
        return {
            "tests": len(pairs),
            "never_settle": never,
            "limit": limit,
            "worst": worst,
            "held": worst < limit and not never,
            "mean_relative": float(np.mean([r["relative"] for r in rows])),
            "rows": rows,
        }

    p1 = [(k, "torus", s) for k in data for s in CLOSED if s in data[k]]
    result["P1"] = family(p1, z_limit(len(p1)))
    result["P1"]["held_mean"] = abs(result["P1"]["mean_relative"]) < 0.02
    p2 = [(k, "cylinder", "mobius") for k in data]
    result["P2"] = family(p2, z_limit(len(p2)))
    result["edges"] = family([(k, "torus", s) for k in data for s in EDGED], z_limit(3 * len(data)))

    rows, never = [], []
    for key in data:
        for surface in EDGED:
            if any(np.isinf(column(data[key][surface][n])).mean() > 0.05 for n in big):
                never.append([key, surface])
                continue
            m = len(data[key]["torus"][big[0]])
            pick = [rng.integers(0, m, size=(RESAMPLES, m)) for _ in big]
            a = slope(data[key]["torus"], big, rng, pick)
            b = slope(data[key][surface], big, rng, pick)
            d = b - a
            rows.append(
                {
                    "rule": key,
                    "surface": surface,
                    "torus_slope": float(a.mean()),
                    "slope": float(b.mean()),
                    "z": float(d.mean() / d.std(ddof=1)),
                }
            )
    worst = max(abs(r["z"]) for r in rows)
    limit = z_limit(len(rows) + len(never))
    result["P3"] = {
        "tests": len(rows) + len(never),
        "never_settle": never,
        "limit": limit,
        "worst": worst,
        "held": worst < limit and not never,
        "rows": rows,
    }

    same = {}
    for key in data:
        for surface in (*CLOSED, *EDGED):
            if surface in data[key]:
                same["|".join(map(str, key)) + "|" + surface] = [
                    float(np.mean(column(data[key]["torus"][n]) == column(data[key][surface][n])))
                    for n in (16 * 16, *big)
                ]
    klein = [v for k, v in same.items() if k.endswith("|klein")]
    result["P4"] = {
        "same": same,
        "rises": sum(v[3] > v[1] for v in klein),
        "of": len(klein),
        "mean_at_128": float(np.mean([v[3] for v in klein])),
        "held": all(v[3] > v[1] for v in klein)
        and 0.5 <= float(np.mean([v[3] for v in klein])) <= 0.9,
    }

    closed = {}
    for key in data:
        rows = []
        for n, times in sorted(data[key]["closed-hyperbolic"].items()):
            flat = min(data[key]["torus"], key=lambda m: max(m / n, n / m))
            t = column(times)
            rows.append(
                {
                    "cells": n,
                    "median": float(np.median(t)),
                    "settled": float(np.isfinite(t).mean()),
                    "torus_cells": flat,
                    "torus_median": float(np.median(column(data[key]["torus"][flat]))),
                }
            )
        closed["|".join(map(str, key))] = rows
    result["closed_hyperbolic"] = closed
    edge = [rows for k, rows in closed.items() if "|edge|" in k]
    result["P5"] = {
        "held": all(
            r["settled"] >= 0.95 and 0.5 <= r["median"] / r["torus_median"] <= 2
            for rows in edge
            for r in rows
        )
        and all(rows[-1]["median"] > rows[0]["median"] for rows in edge)
    }
    hexagon = next(rows for k, rows in closed.items() if k.endswith("B2/S34"))
    result["P6"] = {
        "held": all(
            abs(r["median"] / r["torus_median"] - 1) > 0.1 or r["settled"] < 0.95
            for r in hexagon
            if r["cells"] >= 1000
        )
    }

    shapes = {}
    for surface in ("torus", *CLOSED, *EDGED):
        values, errors = [], []
        for key in data:
            for n in big if surface in data[key] else ():
                t = column(data[key][surface][n])
                if np.isinf(t).mean() > 0.05:  # never settles: no fluctuations to measure
                    continue
                t = t[np.isfinite(t)]
                draws = np.quantile(
                    t[rng.integers(0, len(t), size=(RESAMPLES, len(t)))], (0.1, 0.5, 0.9), axis=1
                )
                values.append(kelly(*np.quantile(t, (0.1, 0.5, 0.9))))
                errors.append(kelly(*draws).std(ddof=1))
        k, e = float(np.mean(values)), float(np.sqrt(np.sum(np.square(errors))) / len(errors))
        shapes[surface] = {"kelly": k, "error": e, "z": (k - KELLY) / e, "groups": len(values)}
    result["P7"] = {"shapes": shapes, "held": all(abs(shapes[s]["z"]) <= 2 for s in CLOSED)}

    life = defaultdict(list)
    path = HERE / "life-records.jsonl"
    for line in path.open() if path.exists() else ():
        r = json.loads(line)
        life[r["rule"], r.get("surface", "torus")].append(settling(r))
    result["life"] = {f"{rule}|{s}": sorted(v) for (rule, s), v in life.items()}
    if life:
        still = [life[r, "closed-hyperbolic"] for r in ("B34/S23", "B35/S345", "B345/S23")]
        result["P8"] = {
            "conway": all(t <= 200 for t in life["B3/S23", "closed-hyperbolic"]),
            "lively": all(math.isinf(t) for v in still for t in v),
        }
        result["P8"]["held"] = result["P8"]["conway"] and result["P8"]["lively"]

    (HERE / "results.json").write_text(json.dumps(result, indent=1, default=str) + "\n")
    for name in ("P1", "P2", "P3", "P4", "P5", "P6", "P7", "P8"):
        body = result.get(name, {})
        print(name, {k: v for k, v in body.items() if k not in ("rows", "same", "shapes")})


if __name__ == "__main__":
    main()
