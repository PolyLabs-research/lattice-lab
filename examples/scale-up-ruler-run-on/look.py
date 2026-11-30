"""
Does the ruler run a world on? A look at the worlds of step 4l. Exploratory: nothing here
is registered.

    uv run --no-sync python examples/scale-up-ruler-run-on/look.py

Step 4l (examples/scale-up-ruler) found that a world the rule just missed is the still world
on a ruler twice as long: read through blocks of 16 it is served, one tick ahead, by the
still world's rule for blocks of 8. Step 4k had found that a rule nearer a world one tick
ahead ran it on no better: by itself, the calm rule of step 4j ended nearest every world,
served or not. Decision D17 of docs/scale-up-plan.md asked whether, through blocks of 16,
the two now agree: whether the rule that serves a world by the ruler also says where its
territories will be.

**Nothing is run of any world.** The look reads the leaders step 4l's registered run kept
of its 96 fine runs (blocks of 8 and of 16, every two generations) and its records. A rule
is run on by itself as steps 4i and 4j ran one (`ahead` of examples/scale-up-memory/look.py):
from the leaders of a start the world is tried on, at the first generation of its window, a
tick at a time to the last, each block's next leader drawn from the rule's chances; PAIRS
times, two runs each with draws of their own.

**The rules**, at each block B a world is read through (8 and 16), each as it is and with
how long a block has had its leader in view:

- its own, learned from the four starts it learns from: at its walls' tick, and at half of
  it;
- the block's own rung (the still world's blocks of B at their matched tick), at its walls'
  tick: through blocks of 8 this is step 4j's rule as step 4j ran it;
- the rung below (the still world's blocks of B/2 at their matched tick), at half its walls'
  tick and at its walls' tick: through blocks of 16 this is step 4j's rule, and half the
  walls' tick is where step 4l found it serving the worlds just missed;
- its nearest reading at its walls' tick, and its nearest at half of it, where those are
  not one of the rungs above.

**What is read** of a rule in a world, over the four starts the world is tried on:

- *blocks amiss over blocks changed* (step 4e's measure): of the blocks whose leader
  changed over the window, as many as end with a leader that is not the real world's. A
  rule that supposes nothing moves scores 1.
- *blocks amiss over twins apart:* two runs of one rule, with draws of their own, end with
  different leaders in some blocks. If the real world were one more run of that rule, a
  run would end as far from the world as from its twin, and this would be 1. It says
  whether the world is a run of the rule, where the first measure also rewards a rule for
  being calm.
- *walls kept:* the rule's walls at the end over the real world's.
- *changes of hands:* the blocks that change leader in a tick, in the rule's world over the
  real one; and of those changes, the share undone at the next tick, in each.
- *the vote of its runs:* one run of a rule that changes hands as the world does ends far
  from the world for that alone, so the first measure favours a rule that is calm over one
  that is true. A rule says most about where the territories will be through many runs
  together: RUNS runs from one start, and each block given the leader most of them end
  with. The blocks where that vote is not the real world's leader, over the blocks that
  changed; and the share of blocks where three quarters of the runs agree.

**The clock a lent rule brings.** A rule of the still world, run for so many of its ticks,
might thin a world's walls as the still world's own walls thin over that many of its
ticks, whatever the world's own pace. So beside the walls a lent rule's run-ons keep, the
summary says what that account gives: the still world's walls (through the rule's block, on
this grid, from step 4l's eight registered starts of it) after as many of the rule's ticks
as it was run for, counted from where they are what the world's are at the start of its
window, over the world's walls at the end. For the still world's blocks of 8 and of 16
only: step 4l kept no other.

The summary goes to look/summary.json. A world's part is kept in
~/lattice-lab-runs/ruler/run-on/ as it is done, and read from there if it is.
"""

from __future__ import annotations

import argparse
import importlib.util
import json
import sys
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
RULER = HERE.parent / "scale-up-ruler"


def _module(name: str, path: Path):
    """A module from its file, under a name of its own: the examples hold several study.py."""
    if name not in sys.modules:
        spec = importlib.util.spec_from_file_location(name, path)
        module = importlib.util.module_from_spec(spec)
        sys.modules[name] = module
        spec.loader.exec_module(module)
    return sys.modules[name]


study = _module("scale_up_ruler_study", RULER / "study.py")  # step 4l's study
family = study.look  # step 4k's look: the still world's readings
memory = family.look  # steps 4h and 4i: a rule run on by itself

OUT = HERE / "look" / "summary.json"
KEPT = Path.home() / "lattice-lab-runs" / "ruler" / "run-on"
PAIRS = 4  # run-ons of a rule from one start: this many pairs, eight runs
RUNS = 16  # and this many more, with draws of their own, are put to the vote
DRAWS = 20261130  # the runs put to the vote name their draws by this
SURE = 0.75  # a block's vote is sure where this share of the runs agree
Q = study.Q
STILL = study.STILL
PLAIN, HOW, SEES = study.PLAIN, study.HOW, study.SEES
WALLS, HALF = study.WALLS, study.HALF
number, over = study.number, study.over

OWN, OWN_HALF = "its own, at its walls' tick", "its own, at half its walls' tick"
RUNG = "the block's own rung, at its walls' tick"
BELOW_HALF = "the rung below, at half its walls' tick"
BELOW = "the rung below, at its walls' tick"
NEAR, NEAR_HALF = "its nearest reading, at its walls' tick", "its nearest reading, at half of it"
NAMES = (OWN, OWN_HALF, RUNG, BELOW_HALF, BELOW, NEAR, NEAR_HALF)


def rules(m, kin: dict, world: str, block: int) -> dict[str, dict]:
    """The rules run on in one world through one block: for each its name, which tick it is
    run at, the reading of the still world it is (none for the world's own), and its tally
    by how long a block has had its leader. A nearest reading that is one of the rungs
    already named is left out."""
    below = block // 2
    lent = {
        RUNG: (WALLS, tuple(study.rung(block))),
        BELOW_HALF: (HALF, tuple(study.rung(below))),
        BELOW: (WALLS, tuple(study.rung(below))),
        NEAR: (WALLS, m.nearest(world, block, WALLS)),
        NEAR_HALF: (HALF, m.nearest(world, block, HALF)),
    }
    out: dict = {
        OWN: {"at": WALLS, "reading": None, "tally": m.learn(world, block, WALLS)},
        OWN_HALF: {"at": HALF, "reading": None, "tally": m.learn(world, block, HALF)},
    }
    seen = set()
    for name, (which, reading) in lent.items():
        if reading is None or (which, reading) in seen:
            continue
        seen.add((which, reading))
        out[name] = {"at": which, "reading": list(reading), "tally": kin[reading]["tally"]}
    return out


def run_on(sees, leaders: np.ndarray, tally: np.ndarray, tick: int, first: int, last: int,
           draws: tuple[int, ...], pairs: int = PAIRS) -> dict:  # fmt: skip
    """A rule run on by itself over a window from one start, `pairs` times two runs
    (`memory.ahead`): at the end, the share of blocks whose leader is not the real world's,
    the share that changed leader in the real world, the share in which two runs of the
    rule differ, and the walls of the rule's world and of the real one; and over the whole
    run-on, the blocks that change leader in a tick and the share of those changes undone
    at the next, in the rule's world and in the real one."""
    counts = sees.of(tally)
    runs = [memory.ahead(sees, leaders, counts, study.EVERY, tick, draws, first, last, pair)
            for pair in range(pairs)]  # fmt: skip
    mean = lambda values: float(np.mean(values))  # noqa: E731
    return {
        "amiss": mean([[r["apart_rule"][-1], r["apart_other"]] for r in runs]),
        "changed": runs[0]["apart_start"][-1],
        "twins": mean([r["apart_twin"][-1] for r in runs]),
        "walls": mean([[r["walls_rule"][-1], r["walls_other"]] for r in runs]),
        "walls_world": runs[0]["walls_world"][-1],
        "changes": mean([r["changes_rule"] for r in runs]),
        "changes_world": runs[0]["changes_world"],
        "returns": mean([r["returns_rule"] for r in runs]),
        "returns_world": runs[0]["returns_world"],
    }


def majority(grids: np.ndarray, start: np.ndarray) -> tuple[np.ndarray, np.ndarray]:
    """For every block, the leader most of some runs end with, and how many runs that is.
    Where two leaders are level it is the leader the block started with, if that is one of
    them, and else the lower number. `grids` holds the runs along its first axis."""
    counts = np.stack([(grids == leader).sum(axis=0) for leader in range(Q)])
    most = counts.max(axis=0)
    kept = np.take_along_axis(counts, start[None].astype(np.int64), axis=0)[0] == most
    return np.where(kept, start, counts.argmax(axis=0)), most


def vote(sees, leaders: np.ndarray, tally: np.ndarray, tick: int, first: int, last: int,
         draws: tuple[int, ...], runs: int = RUNS) -> dict:  # fmt: skip
    """A rule run on by itself over a window from one start, `runs` times side by side with
    draws of their own, and every block then given the leader most of the runs end with
    (`majority`). At the end: the share of blocks where the vote is not the real world's
    leader; the same share for the runs one by one; the share that changed leader in the
    real world; and the share of blocks where SURE of the runs agree."""
    chance = sees.chances(sees.of(tally))
    steps = (last - first) // tick
    start = leaders[first // study.EVERY]
    there = leaders[(first + steps * tick) // study.EVERY]
    code = sees.code(leaders, study.EVERY, tick, np.array([first], dtype=np.int64))[0]
    rng = np.random.default_rng([DRAWS, *draws])
    grids = np.repeat(start[None], runs, axis=0)
    codes = np.repeat(code[None], runs, axis=0)
    for _ in range(steps):
        new = memory.step(chance, codes, grids, rng)
        codes = sees.moved(codes, grids, new)
        grids = new
    chosen, most = majority(grids, start)
    return {
        "vote": float((chosen != there).mean()),
        "single": float((grids != there[None]).mean()),
        "changed": float((start != there).mean()),
        "sure": float((most >= SURE * runs).mean()),
    }


def voted(found: list[dict]) -> dict:
    """What the votes of a rule's runs from a world's trial starts say together."""
    mean = lambda what: float(np.mean([f[what] for f in found]))  # noqa: E731
    return {
        "the vote of its runs, amiss over changed": number(over(mean("vote"), mean("changed")), 4),
        "those runs one by one, amiss over changed": number(
            over(mean("single"), mean("changed")), 4),
        "blocks where three quarters of the runs agree": number(mean("sure"), 4),
    }  # fmt: skip


def told(found: list[dict]) -> dict:
    """What a rule's run-ons from a world's trial starts say together."""
    mean = lambda what: float(np.mean([f[what] for f in found]))  # noqa: E731
    return {
        "amiss over changed": number(over(mean("amiss"), mean("changed")), 4),
        "amiss over twins apart": number(over(mean("amiss"), mean("twins")), 4),
        "walls kept": number(over(mean("walls"), mean("walls_world")), 4),
        "changes of hands in a tick, over the world's": number(
            over(mean("changes"), mean("changes_world")), 4),
        "changes undone at the next tick, the rule's world and the real one": [
            number(mean("returns"), 4), number(mean("returns_world"), 4)],
    }  # fmt: skip


def world(m, kin: dict, name: str, pairs: int = PAIRS, votes: int = RUNS,
          blocks: tuple[int, ...] = study.BLOCKS) -> dict:  # fmt: skip
    """One world of step 4l: every rule run on through blocks of 8 and of 16 (or those of
    `blocks`), from the leaders its registered run kept of the starts it is tried on; and
    `votes` more runs of each put to the vote (none if 0)."""
    plan, long = m.plan[name], study.lengths(m.chosen)[name]
    runs = {seed: study.fine(name, seed, long) for seed in plan["try"]}
    out: dict = {"group": m.chosen[name]["group"],
                 "walls' ticks": {str(b): m.tick(name, b) for b in study.BLOCKS}}  # fmt: skip
    for block in blocks:
        tick = m.tick(name, block)
        if tick is None:
            continue
        first, last = study.window(tick)
        part: dict = {}
        for rule, found in rules(m, kin, name, block).items():
            at = tick if found["at"] == WALLS else study.half_of(tick)
            entry: dict = {"reading": found["reading"], "tick": at}
            if found["reading"] is not None:  # a lent rule: how near it is one tick ahead
                entry["one tick ahead, more surprise"] = number(
                    m.more(name, block, found["at"], found["reading"], PLAIN), 4)  # fmt: skip
            for j, (reading, sees) in enumerate(SEES.items()):
                draws = lambda seed, j=j: (seed, block, NAMES.index(rule), j)  # noqa: E731, B023
                entry[reading] = told([
                    run_on(sees, runs[seed][block], found["tally"], at, first, last,
                           draws(seed), pairs)
                    for seed in plan["try"]])  # fmt: skip
                if votes:
                    entry[reading] |= voted([
                        vote(sees, runs[seed][block], found["tally"], at, first, last,
                             draws(seed), votes)
                        for seed in plan["try"]])  # fmt: skip
            part[rule] = entry
        out[f"through blocks of {block}"] = part
    return out


# --- the clock a lent rule brings -----------------------------------------------------------------

CLOCK = "walls kept, were the rule to bring the still world's clock"


def still_walls(m) -> dict[int, list[float]]:
    """The still world's walls through blocks of 8 and of 16 every 64 generations: the mean
    of its eight registered starts of step 4l."""
    seeds = m.plan[STILL]["learn"] + m.plan[STILL]["try"]
    return {block: study.thinning(m.rows, STILL, seeds, block) for block in study.BLOCKS}


def walls_at(thinning: list[float], generation: float) -> float | None:
    """Walls read every 64 generations, at any generation between the first reading and the
    last: between two readings they are taken to thin as a power of time."""
    place = generation / study.WALLS_EVERY
    if place < 1 or place > len(thinning):
        return None
    before = min(int(place), len(thinning) - 1)
    high, low = thinning[before - 1], thinning[before]
    return float(high * (low / high) ** (np.log(place / before) / np.log((before + 1) / before)))


def by_its_clock(thinning: list[float], tick: int, steps: int, start: float,
                 end: float) -> float | None:  # fmt: skip
    """The walls a lent rule would keep of a world if it thinned them as the still world's
    walls thin: the still world's walls (`thinning`, through the rule's block) `steps` of
    the rule's ticks after they are what the world's are at the start of its window, over
    the world's walls at the end."""
    began = study.clock.reaches(thinning, start)
    there = None if began is None else walls_at(thinning, began + steps * tick)
    return None if there is None else there / end


def with_clocks(m, name: str, found: dict) -> dict:
    """A world's part, with what the clock of each lent rule of blocks of 8 or 16 gives."""
    thin = still_walls(m)
    out = {k: v for k, v in found.items() if not k.startswith("through blocks of")}
    for block in study.BLOCKS:
        part = found.get(f"through blocks of {block}")
        if part is None:
            continue
        ends = [
            m.tallies[name][seed]["blocks"][str(block)]["walls"] for seed in m.plan[name]["try"]
        ]
        start, end = (float(np.mean([walls[i] for walls in ends])) for i in (0, 1))
        first, last = study.window(m.tick(name, block))
        new: dict = {}
        for rule, entry in part.items():
            new[rule] = dict(entry)
            if entry["reading"] is not None and thin.get(entry["reading"][0]):
                new[rule][CLOCK] = number(by_its_clock(
                    thin[entry["reading"][0]], entry["reading"][1],
                    (last - first) // entry["tick"], start, end), 4)  # fmt: skip
        out[f"through blocks of {block}"] = new
    return out


# --- every world ---------------------------------------------------------------------------------

BEST = "amiss over changed"
BY_VOTE = "the vote of its runs, amiss over changed"


def nearest_rule(part: dict, reading: str, what: str = BEST) -> str:
    """The rule whose run-ons end with the fewest blocks amiss (or whose votes do)."""
    return min(part, key=lambda rule: part[rule][reading][what])


def beside(part: dict, top: str, bottom: str, reading: str, what: str = BEST) -> float | None:
    """One rule's figure over another's, where the world has both."""
    if top not in part or bottom not in part:
        return None
    return number(over(part[top][reading][what], part[bottom][reading][what]), 4)


def digest(worlds: dict) -> dict:
    """What the look asks of each world through each block, by the runs one by one and by
    their vote: which rule ends nearest; the rung below at half the tick beside the world's
    own there and beside the block's own rung; the rung below at the walls' tick beside the
    block's own rung; and the world's own at its walls' tick beside the block's own rung."""
    out: dict = {}
    for name, w in worlds.items():
        for block in study.BLOCKS:
            part = w.get(f"through blocks of {block}")
            if part is None:
                continue
            said: dict = {}
            for reading in SEES:
                for how, what in (("one by one", BEST), ("by their vote", BY_VOTE)):
                    if what not in part[OWN][reading]:
                        continue
                    said[f"{reading}, {how}"] = {
                        "ends nearest": nearest_rule(part, reading, what),
                        "the rung below at half the tick, over its own at half the tick": beside(
                            part, BELOW_HALF, OWN_HALF, reading, what),
                        "the rung below at half the tick, over the block's own rung": beside(
                            part, BELOW_HALF, RUNG, reading, what),
                        "the rung below at its walls' tick, over the block's own rung": beside(
                            part, BELOW, RUNG, reading, what),
                        "its own at its walls' tick, over the block's own rung": beside(
                            part, OWN, RUNG, reading, what),
                    }  # fmt: skip
            out.setdefault(name, {})[f"through blocks of {block}"] = said
    return out


def part_path(name: str, block: int, pairs: int, votes: int) -> Path:
    return KEPT / f"{name.replace('/', '-')}-{block}-{pairs}-{votes}.json"


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    parser.add_argument(
        "--worlds", nargs="*", help="these worlds only (the summary is not written)"
    )
    parser.add_argument("--pairs", type=int, default=PAIRS)
    parser.add_argument("--votes", type=int, default=RUNS)
    args = parser.parse_args()
    rows = [json.loads(line) for line in study.RECORDS.read_text().splitlines()]
    kin = family.family()
    m = study.Measures(rows, study.design(), kin=kin)
    KEPT.mkdir(parents=True, exist_ok=True)
    names = args.worlds or list(m.plan)
    worlds: dict = {name: {} for name in names}
    for block in sorted(study.BLOCKS, reverse=True):  # the block the question is about first
        for name in names:
            path = part_path(name, block, args.pairs, args.votes)
            if path.exists():
                found = json.loads(path.read_text())
            else:
                found = world(m, kin, name, args.pairs, args.votes, (block,))
                path.write_text(json.dumps(found) + "\n")
            worlds[name] = {**found, **worlds[name]}
            print(block, name, json.dumps(digest({name: found})[name]), flush=True)
    if args.worlds or (args.pairs, args.votes) != (PAIRS, RUNS):
        return
    through = [f"through blocks of {block}" for block in study.BLOCKS]
    worlds = {name: with_clocks(m, name, {**{k: v for k, v in w.items() if k not in through},
                                          **{k: w[k] for k in through if k in w}})
              for name, w in worlds.items()}  # fmt: skip
    OUT.parent.mkdir(parents=True, exist_ok=True)
    OUT.write_text(json.dumps({
        "what": "the rules of step 4l run on by themselves (look.py, exploratory): each world "
                "of examples/scale-up-ruler through blocks of 8 and of 16, from the leaders its "
                "registered run kept of the four starts the world is tried on; every figure is "
                f"over those four starts, with {2 * PAIRS} runs of a rule from each read one by "
                f"one and {RUNS} more put to the vote",
        "what each world shows": digest(worlds),
        "worlds": worlds,
    }, indent=1) + "\n")  # fmt: skip


if __name__ == "__main__":
    main()
