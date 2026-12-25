"""Settling times for soups that went quiet without the whole grid repeating by the cap.

A grid can be at rest but for separate oscillators whose joint cycle is longer than the cap. Its
settling time is still well defined, cell by cell: the first generation from which every cell
repeats with a period of its own. Where the whole grid does repeat this is the same number as
the sweep's transient (`main` checks that on soups of every surface). A cell with no period of up
to 180 in the last 720 generations is still changing irregularly, and the soup has no settling time.

    python examples/surface-settling/quiet.py      # reads records.jsonl, writes quiet.jsonl
"""

from __future__ import annotations

import json
from pathlib import Path

import numpy as np
from latticelife.core.rules import Rule
from latticelife.experiments.harness import single_species_session
from measure import EDGE, STEPS, VERTEX, config_for

HERE = Path(__file__).resolve().parent
WINDOW, LONGEST = 720, 180


def quiet_time(shape, mode, rule, surface, grid, seed, steps=STEPS) -> tuple[int | None, int]:
    """(settling time cell by cell, or None; cells still irregular at the end)."""
    session = single_species_session(
        config_for(mode), Rule.from_bs_string(rule), shape, grid, 0.5, seed, surface
    )
    n = session.grid.n_cells
    history = np.zeros((steps, n), dtype=bool)
    history[0] = session.grid.occupancy != 0
    for t in range(1, steps):
        session.step()
        history[t] = session.grid.occupancy != 0
    tail = history[steps - WINDOW :]
    waiting = np.arange(n)
    settled = 0
    for p in range(1, LONGEST + 1):
        repeats = (tail[p:, waiting] == tail[:-p, waiting]).all(axis=0)
        done = waiting[repeats]
        if done.size:
            differs = history[p:, done] != history[:-p, done]
            rows = np.flatnonzero(differs.any(axis=1))
            if rows.size:
                settled = max(settled, int(rows[-1]) + 1)
        waiting = waiting[~repeats]
        if not waiting.size:
            return settled, 0
    return None, int(waiting.size)


def main() -> None:
    records = [json.loads(line) for line in (HERE / "records.jsonl").open()]
    rng = np.random.default_rng(0)
    settled = [r for r in records if r["transient"] is not None and r["seed"] <= 20]
    wrong = 0
    sample = rng.choice(len(settled), 300, replace=False)
    for i in sample:
        r = settled[i]
        mode = EDGE if r["triangle_mode"] == EDGE else VERTEX
        time, _ = quiet_time(
            r["shape"], mode, r["rule"], r.get("surface", "torus"), r["grid"], r["seed"]
        )
        wrong += time != r["transient"]
    same = len(sample) - wrong
    print(f"cell by cell against the whole grid's transient: {same} of {len(sample)} the same")

    path = HERE / "quiet.jsonl"
    done = set()
    if path.exists():
        done = {tuple(json.loads(line)["key"]) for line in path.open()}
    boiling: dict = {}
    with path.open("a") as out:
        for r in records:
            if r["no_repeat_before"] is None:
                continue
            surface = r.get("surface", "torus")
            group = (r["shape"], r["triangle_mode"], r["rule"], surface, str(r["grid"]))
            key = (*(str(g) for g in group), r["seed"])
            if key in done or boiling.get(group, 0) >= 10:  # ten in a row boiling: leave the rest
                continue
            mode = EDGE if r["triangle_mode"] == EDGE else VERTEX
            time, irregular = quiet_time(r["shape"], mode, r["rule"], surface, r["grid"], r["seed"])
            boiling[group] = boiling.get(group, 0) + 1 if time is None else 0
            out.write(json.dumps({"key": key, "time": time, "irregular": irregular}) + "\n")
            out.flush()


if __name__ == "__main__":
    main()
