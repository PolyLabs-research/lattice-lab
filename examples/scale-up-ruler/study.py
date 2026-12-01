"""
A registered test: is a world the rule just missed the still world on a ruler twice as long?

    uv run --no-sync python examples/scale-up-ruler/study.py register
    uv run --no-sync python examples/scale-up-ruler/study.py run --workers 2
    uv run --no-sync lattice-lab verify --lab examples/scale-up-ruler

**Why.** Step 4j of docs/scale-up-plan.md (examples/scale-up-class-memory) read 29 worlds
each on a clock set by its walls, through blocks of 8, and found the still world's rule for
blocks of 8 serving some of them and just missing five. Step 4k (examples/scale-up-family, a
look) set every world beside the still world's own rule at other blocks and ticks, and
found the five just missed nearest the still world's blocks of 4: as if such a world were
the still world on a ruler twice as long. That was shown by reading the worlds at other
ticks. Decision D16 asked for the test that matters, which is to read the worlds through
another block: if a world just missed is, through blocks of 8, the still world's blocks of
4, then through blocks of 16 it should be the still world's blocks of 8.

**The worlds** (`worlds.json`, by `select`): the still world; three of the ten worlds step
4f found served; the two it found nearly served that are half full; all five it just
missed; and the one of the ten it missed that came nearest. Each against its copy under the
standoff on a wrapped grid of side 1,024, from eight fresh starts: four to read its ticks
from and learn its own rules, four to try on.

**Two blocks, each on its own clock.** Every run is read through blocks of 8 and of 16
every two generations. At each block a world's walls' tick is a sixteenth of the generation
at which its walls there have thinned to what the still world's are when that block's
matched age begins (generation 256 at blocks of 8, 1,024 at blocks of 16), and the world is
read from 16 of those ticks to 64: at the walls' tick, and at half of it. A window at
blocks of 16 ends some four times later than at blocks of 8, so each world is run for as
long as its own window should need (`worlds.json`).

**How a world is placed**, as in step 4k. The still world's own rule at every block and
tick its kept runs give is a family of 64 readings (examples/scale-up-family/still.json). A
world's nearest reading, at one block and tick, is the one whose plain rule has least
surprise on the starts the world learns from. How near a reading is, is its rule's surprise
on the starts the world is tried on beside that of the world's own rule, learned at the
same block and tick: so much more surprise.

**Rules as they are.** Every claim is of plain rules, with nothing of a block's past in
view. The same numbers with how long a block has had its leader in view are in the verdict
and nothing is claimed of them: a rule with more in view has more to learn, at blocks of 16
a world's own rule has a quarter of the blocks to learn it from, and a lent rule then looks
nearer than it is. The verdict also tells every number beside the world's own rule as it
would be with endless data.

**Predictions** (`claims`). The sizing look (sizing.py) put six of the twelve worlds
through every measure, from starts earlier steps had run, and what it showed is what is
registered:

    X  the still world, run again on this grid, is the still world of the ladder at both
       blocks: its walls' ticks, its nearest block, its own rung
    C  through blocks of 16 every world is the same picture, on a clock some four times as
       slow
    N  through blocks of 8 every world is nearest the block step 4k found; and through
       blocks of 16 a world that step 4k found at a rung is nearest twice that block: 16
       for the worlds like the still world, 8 for the five just missed and the world missed
    A  through blocks of 8 the worlds are, on fresh starts, as step 4k read them: the still
       world's blocks of 8 serve the worlds served; its blocks of 4 are like the five just
       missed (within 5%) where its blocks of 8 miss them (by 5% or more)
    R  through blocks of 16 the same holds one rung up, and better: the still world's
       blocks of 16 serve the worlds served; its blocks of 8 serve each of the five just
       missed within step 4j's bar of 2.5%, at the walls' tick and (as step 4j's own rule)
       at half of it, where its blocks of 16 miss them by 4% or more; and its ladder serves
       the two worlds nearly served
    W  the world missed is served by no reading at either block
    U  every world outside the class is nearer the still world's ladder through blocks of
       16 than through blocks of 8

Step 4k found three of the twelve between two rungs: the two nearly served and one of the
three served are nearest blocks of 8 at a tick longer than the matched one. Of which block
those three are nearest through blocks of 16, nothing is said.

A claim holds if its number is inside its bound and fails if it is not. It is **not
tested** where a world's walls give it no tick at the block the claim is about whose window
ends inside its run, or one species has all but taken the grid.

**Every world against the same bars.** Whatever is claimed of a world, the verdict also
says where it stands against each bar of the study (`bars`), and counts the worlds that
meet each by group (`counted`).

Every number is worked out again in `decide` from the tallies in the records. **What the
registration had seen** is in the question's `excluded_seen`.
"""

from __future__ import annotations

import hashlib
import importlib.util
import json
import sys
from concurrent.futures import ProcessPoolExecutor, as_completed
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
FAMILY = HERE.parent / "scale-up-family"


def _module(name: str, path: Path):
    """A module from its file, under a name of its own: the examples hold several study.py."""
    if name not in sys.modules:
        spec = importlib.util.spec_from_file_location(name, path)
        module = importlib.util.module_from_spec(spec)
        sys.modules[name] = module
        spec.loader.exec_module(module)
    return sys.modules[name]


look = _module("scale_up_family_look", FAMILY / "look.py")  # step 4k's look
before = look.study  # step 4j's study
clock, ladder, zoom = look.clock, look.ladder, look.zoom

from lattice_lab.study import Study, append_records, main  # noqa: E402

RECORDS = HERE / "records.jsonl"
SIZING = HERE / "sizing.json"
WORLDS = HERE / "worlds.json"

STILL = before.STILL
SIDE = 1024
BLOCKS = (8, 16)  # every world is read through both
EVERY = 2  # the generations between readings of a block
WALLS_EVERY = 64  # the generations between readings of a world's walls
FIRST_TICK, LAST_TICK = 16, 64  # a window runs from this many of a block's ticks to this many
# the still world's walls when each block's matched age begins (step 4i's registered records)
STARTS_AT = {8: 0.1655, 16: 0.1723}
STARTS_EACH = 8  # a world's starts: half to read its ticks from and learn its own rules
FIRST_START, STEP, STILL_FIRST = 21001, 20, 21901  # world i starts at 21001 + 20 i
EARLY, LATE = before.EARLY, before.LATE  # generations 1,024 and 4,096, as in step 4j
PLAIN, HOW = look.PLAIN, look.HOW
SEES, AGE = look.SEES, look.AGE  # as it is; with how long in view, up to 8 ticks
WALLS, HALF = "at its walls' tick", "at half its walls' tick"
TICKS = (WALLS, HALF)
Q = ladder.Q
sparse, dense, number = before.sparse, before.dense, before.number
over, less, judge = before.over, before.less, before.judge
SERVED, NEAR, JUST, FAR = before.SERVED, before.NEAR, before.JUST, before.FAR


def worlds() -> dict[str, dict]:
    """The worlds by their rule, as worlds.json holds them."""
    return {w["rule"]: w for w in json.loads(WORLDS.read_text())["worlds"]}


def design(chosen: dict | None = None) -> dict:
    """Which starts each world learns from (its ticks, and its own rules) and which it is
    tried on: the first half and the second half of its starts."""
    chosen = worlds() if chosen is None else chosen
    out = {}
    for rule, w in chosen.items():
        seeds = list(range(w["first"], w["first"] + STARTS_EACH))
        out[rule] = {"learn": seeds[: STARTS_EACH // 2], "try": seeds[STARTS_EACH // 2 :]}
    return out


def lengths(chosen: dict | None = None) -> dict[str, int]:
    """How many generations each world is run for."""
    chosen = worlds() if chosen is None else chosen
    return {rule: w["generations"] for rule, w in chosen.items()}


# --- the runs ------------------------------------------------------------------------------------


def cache_path(rule: str, seed: int, generations: int) -> Path:
    tag = rule.replace("/", "-")
    return ladder.CACHE / f"ruler-{tag}-{SIDE}-{generations}-{seed}.npz"


def fine(rule: str, seed: int, generations: int) -> dict:
    """`rule` against a copy of itself under the standoff from a full start, read through
    blocks of 8 and of 16 every two generations: the leader of every block at every reading,
    and every 64 generations each species' share of the grid. Kept on disk, and read from
    there if it is."""
    path = cache_path(rule, seed, generations)
    if path.exists():
        with np.load(path) as kept:
            return {"shares": kept["shares"], **{b: kept[f"leaders_{b}"] for b in BLOCKS}}
    grid = zoom.lattice((rule, rule), "standoff", SIDE)
    start = zoom.mixed_start(SIDE, seed, 2, density=1.0)
    grid.occupancy = start.astype(np.int8).copy()
    grid.lifespans[start > 0] = 1
    rng = np.random.default_rng([20261123, 2, int(seed)])  # the standoff draws nothing
    frames = {b: [zoom.leaders(zoom.read(grid.occupancy, SIDE, b, 2))] for b in BLOCKS}
    shares = []
    for generation in range(1, generations + 1):
        grid.step(rng)
        if generation % EVERY == 0:
            for b in BLOCKS:
                frames[b].append(zoom.leaders(zoom.read(grid.occupancy, SIDE, b, 2)))
        if generation % WALLS_EVERY == 0:
            shares.append([float((grid.occupancy == s).mean()) for s in (1, 2)])
    out = {"shares": np.array(shares), **{b: np.stack(frames[b]) for b in BLOCKS}}
    path.parent.mkdir(parents=True, exist_ok=True)
    np.savez_compressed(path, shares=out["shares"],
                        **{f"leaders_{b}": out[b] for b in BLOCKS})  # fmt: skip
    return out


def walls(leaders: np.ndarray, generations: int) -> list[float]:
    """A run's walls at one block every WALLS_EVERY generations, from the first such
    generation on: the share of neighbouring blocks under different leaders."""
    return [round(ladder.walls(leaders[g // EVERY]), 6)
            for g in range(WALLS_EVERY, generations + 1, WALLS_EVERY)]  # fmt: skip


def start_record(rule: str, seed: int, generations: int, found: dict) -> dict:
    """What goes on record of one fine run before its world's ticks are known: its walls at
    both blocks every 64 generations, and the share of the grid live and the larger species'
    share at generations 1,024 and 4,096."""
    shares = found["shares"]
    return {
        "kind": "start",
        "world": rule,
        "seed": seed,
        "side": SIDE,
        "generations": generations,
        "live": {str(g): round(float(shares[g // 64 - 1].sum()), 6) for g in (EARLY, LATE)},
        "larger": {str(g): round(float(shares[g // 64 - 1].max()), 6) for g in (EARLY, LATE)},
        "walls": {str(b): walls(found[b], generations) for b in BLOCKS},
    }


def run_start(job: tuple[str, int, int]) -> dict:
    rule, seed, generations = job
    return start_record(rule, seed, generations, fine(rule, seed, generations))


def thinning(rows: list[dict], world: str, seeds, block: int) -> list[float] | None:
    """The mean walls of some of a world's starts at one block, every 64 generations."""
    found = [r["walls"][str(block)] for r in rows
             if r["kind"] == "start" and r["world"] == world and r["seed"] in seeds]  # fmt: skip
    if len(found) != len(list(seeds)) or not found:
        return None
    return [float(v) for v in np.mean(found, axis=0)]


def tick_of(rows: list[dict], plan: dict, world: str, block: int) -> int | None:
    """A world's walls' tick at one block, from the walls of the starts it learns from: a
    sixteenth of the generation at which they have thinned to the still world's at the
    start of that block's matched age, to the nearest reading. None where they never get
    there, or a window of that tick would not end inside the world's run."""
    thin = thinning(rows, world, plan[world]["learn"], block)
    at = clock.reaches(thin, STARTS_AT[block]) if thin else None
    if at is None:
        return None
    tick = max(EVERY, EVERY * round(at / FIRST_TICK / EVERY))
    return tick if LAST_TICK * tick <= WALLS_EVERY * len(thin) else None


def half_of(tick: int) -> int:
    """Half a tick, to the nearest reading."""
    return look.tick_at(tick, 0.5)


def window(tick: int) -> tuple[int, int]:
    """The generations a block of this walls' tick is read over."""
    return FIRST_TICK * tick, LAST_TICK * tick


def tally_record(rule: str, seed: int, ticks: dict, found: dict) -> dict:
    """What goes on record of one fine run once its world's ticks are known: for each block
    its walls' tick, its window, its walls at the ends of the window, and its tally by how
    long a block has had its leader, read at the walls' tick and at half of it. A block
    whose walls gave the world no tick has nothing."""
    blocks = {}
    for block in BLOCKS:
        tick = ticks[str(block)]
        if tick is None:
            blocks[str(block)] = None
            continue
        first, last = window(tick)
        leaders = found[block]
        blocks[str(block)] = {
            "tick": tick,
            "window": [first, last],
            "walls": [round(ladder.walls(leaders[g // EVERY]), 6) for g in (first, last)],
            WALLS: sparse(look.tally(leaders, EVERY, tick, first, last)),
            HALF: sparse(look.tally(leaders, EVERY, half_of(tick), first, last)),
        }
    return {"kind": "tally", "world": rule, "seed": seed, "blocks": blocks}


def run_tally(job: tuple[str, int, int, dict]) -> dict:
    rule, seed, generations, ticks = job
    if all(tick is None for tick in ticks.values()):
        return tally_record(rule, seed, ticks, {})
    return tally_record(rule, seed, ticks, fine(rule, seed, generations))


def start_jobs(plan: dict, long: dict) -> list[tuple[str, int, int]]:
    """Every fine run, the longest first."""
    jobs = [(w, seed, long[w]) for w in plan for seed in plan[w]["learn"] + plan[w]["try"]]
    return sorted(jobs, key=lambda job: (-job[2], job[0], job[1]))


def tally_jobs(rows: list[dict], plan: dict, long: dict) -> list[tuple[str, int, int, dict]]:
    """For every world, the tallies of each of its starts at the world's ticks."""
    out = []
    for world in plan:
        ticks = {str(b): tick_of(rows, plan, world, b) for b in BLOCKS}
        out += [(world, seed, long[world], ticks)
                for seed in plan[world]["learn"] + plan[world]["try"]]  # fmt: skip
    return out


def execute(path: Path, workers: int, plan: dict | None = None, long: dict | None = None) -> None:
    """The fine runs, the longest first and each on record as soon as it is done; then, for
    each world, its tallies at the ticks its walls give. (`plan` and `long` are the
    registered design unless the sizing look says otherwise.)"""
    plan = design() if plan is None else plan
    long = lengths() if long is None else long
    rows = [json.loads(line) for line in path.read_text().splitlines()] if path.exists() else []
    done = {(r["kind"], r["world"], r["seed"]) for r in rows}
    with ProcessPoolExecutor(max(workers, 1)) as pool:
        for kind, run in (("start", run_start), ("tally", run_tally)):
            jobs = start_jobs(plan, long) if kind == "start" else tally_jobs(rows, plan, long)
            waiting = [pool.submit(run, job) for job in jobs
                       if (kind, job[0], job[1]) not in done]  # fmt: skip
            for finished in as_completed(waiting):
                record = finished.result()
                append_records(path, [record])
                rows.append(record)


# --- what is measured ----------------------------------------------------------------------------

LEARNED, ENDLESS = "as it learned it", "as it would be with endless data"  # a world's own rule
# the quantity of the claims U
UP = "more surprise of its nearest reading, through blocks of 16 less through blocks of 8"


def rule(sees, counts: np.ndarray) -> np.ndarray:
    return look.rule(sees, counts)


class Measures:
    """Every number a claim is judged on, from the records of a run."""

    def __init__(self, rows: list[dict], plan: dict, kin: dict | None = None,
                 chosen: dict | None = None):  # fmt: skip
        self.rows, self.plan = rows, plan
        kin = look.family() if kin is None else kin
        self.rules = {key: {name: rule(sees, found["tally"]) for name, sees in SEES.items()}
                      for key, found in kin.items()}  # fmt: skip
        self.chosen = worlds() if chosen is None else chosen
        self.starts: dict = {}
        self.tallies: dict = {}
        for r in rows:
            where = self.starts if r["kind"] == "start" else self.tallies
            where.setdefault(r["world"], {})[r["seed"]] = r
        self._pooled: dict = {}
        self._nearest: dict = {}
        self._bits: dict = {}

    # --- a world's clocks

    def tick(self, world: str, block: int) -> int | None:
        return tick_of(self.rows, self.plan, world, block)

    def held(self, world: str) -> float | None:
        """The larger species' share of the live cells at generation 4,096."""
        mine = list(self.starts.get(world, {}).values())
        if not mine:
            return None
        return float(np.mean([r["larger"][str(LATE)] / r["live"][str(LATE)] for r in mine]))

    def stands(self, world: str, block: int | None = None) -> bool:
        """A claim about a world stands if two species hold ground in it (the larger has at
        most HOLDS_GROUND of the live cells at generation 4,096) and its walls give it a
        tick at the block the claim is about (at both, if it is about both)."""
        held = self.held(world)
        if held is None or held > HOLDS_GROUND:
            return False
        blocks = BLOCKS if block is None else (block,)
        return all(self.tick(world, b) is not None for b in blocks)

    def window_walls(self, world: str, block: int) -> float | None:
        """Of a world's walls at the start of its window at one block, the share left at the
        end."""
        mine = [r["blocks"][str(block)] for r in self.tallies.get(world, {}).values()]
        if not mine or any(m is None for m in mine):
            return None
        return over(float(np.mean([m["walls"][1] for m in mine])),
                    float(np.mean([m["walls"][0] for m in mine])))  # fmt: skip

    # --- one tick ahead

    def pooled(self, world: str, block: int, which: str, seeds: tuple) -> np.ndarray:
        key = (world, block, which, seeds)
        if key not in self._pooled:
            total = np.zeros((AGE.size, Q, 9, 9, Q), dtype=np.int64)
            for seed in seeds:
                row = self.tallies.get(world, {}).get(seed)
                if row is not None and row["blocks"][str(block)] is not None:
                    total += dense(row["blocks"][str(block)][which], AGE.size)
            self._pooled[key] = total
        return self._pooled[key]

    def learn(self, world: str, block: int, which: str) -> np.ndarray:
        return self.pooled(world, block, which, tuple(self.plan[world]["learn"]))

    def trial(self, world: str, block: int, which: str) -> np.ndarray:
        return self.pooled(world, block, which, tuple(self.plan[world]["try"]))

    def own(self, world: str, block: int, which: str, sees_name: str,
            beside: str = LEARNED) -> float | None:  # fmt: skip
        """The surprise of a world's own rule on the starts it is tried on, in bits a block:
        the rule as learned from the starts the world learns from, or (ENDLESS) as it would
        be with endless data. What a rule loses to a short lesson falls as one over the
        lesson's length, so the second is twice the first, less the mean of the two rules
        learned from half of those starts each."""
        key = (world, block, which, sees_name, beside)
        if key not in self._bits:
            sees = SEES[sees_name]
            seeds = self.plan[world]["learn"]
            own, trial = self.learn(world, block, which), self.trial(world, block, which)
            found = None
            if own.sum() and trial.sum():
                found = look.bits(sees, rule(sees, own), trial)
                if beside == ENDLESS:
                    mid = len(seeds) // 2
                    halves = [self.pooled(world, block, which, tuple(part))
                              for part in (seeds[:mid], seeds[mid:])]  # fmt: skip
                    short = [look.bits(sees, rule(sees, half), trial) for half in halves
                             if half.sum()]  # fmt: skip
                    found = 2 * found - float(np.mean(short)) if len(short) == 2 else None
            self._bits[key] = found
        return self._bits[key]

    def nearest(self, world: str, block: int, which: str, of_block: int | None = None):
        """The reading of the still world whose plain rule has least surprise on the starts a
        world learns from, at one block and tick (among the readings of one block, if
        `of_block` is given)."""
        key = (world, block, which, of_block)
        if key not in self._nearest:
            own, sees = self.learn(world, block, which), SEES[PLAIN]
            keys = [k for k in self.rules if of_block is None or k[0] == of_block]
            self._nearest[key] = (
                None
                if not own.sum() or not keys
                else min(keys, key=lambda k: (look.bits(sees, self.rules[k][PLAIN], own), k))
            )
        return self._nearest[key]

    def more(self, world: str, block: int, which: str, reading, sees_name: str,
             beside: str = LEARNED) -> float | None:  # fmt: skip
        """How much more surprise a reading's rule has than the world's own, on the starts
        the world is tried on."""
        here = self.own(world, block, which, sees_name, beside)
        if not here or reading is None:
            return None
        there = look.bits(SEES[sees_name], self.rules[tuple(reading)][sees_name],
                          self.trial(world, block, which))  # fmt: skip
        return there / here - 1

    def value(self, claim: dict) -> float | None:
        q, world, block = claim["quantity"], claim["world"], claim.get("block")
        which, sees = claim.get("tick", WALLS), claim.get("reading", PLAIN)
        beside = claim.get("beside", LEARNED)
        if q == "walls' tick":
            tick = self.tick(world, block)
            return None if tick is None else float(tick)
        if q == "walls' tick at blocks of 16 over blocks of 8":
            return over(self.tick(world, 16), self.tick(world, 8))
        if q == "walls at the end of its window over the start":
            return self.window_walls(world, block)
        if q == "block of the nearest reading":
            found = self.nearest(world, block, which)
            return None if found is None else float(found[0])
        if q == "more surprise":
            return self.more(world, block, which, claim["rule_of"], sees, beside)

        def of(block_of: int | None) -> float | None:
            near = self.nearest(world, block, which, block_of)
            return self.more(world, block, which, near, sees, beside)

        if q == "more surprise, its nearest reading of a block":
            return of(claim["of"])
        if q == "more surprise, the nearest reading of another block less the nearest of this":
            return less(of(claim["other"]), of(claim["this"]))
        if q == UP:
            there, here = (self.more(world, b, which, self.nearest(world, b, which), sees, beside)
                           for b in (16, 8))  # fmt: skip
            return less(there, here)
        raise ValueError(f"unknown quantity {q!r}")


HOLDS_GROUND = 0.8  # the larger species has at most this share of the live cells


# --- the worlds ----------------------------------------------------------------------------------

SUMMARY = FAMILY / "look" / "summary.json"
# the worlds, by what step 4f found of them; of the ten served, three that are quick to run
CHOSEN = {
    SERVED: ("B23456/S4678", "B345/S02457", "B34568/S247"),
    NEAR: ("B2456/S35", "B234678/S1578"),
    JUST: ("B2458/S578", "B2367/S3", "B3468/S2378", "B38/S013467", "B234567/S01247"),
    FAR: ("B13458/S358",),
}
ALLOWED = 1.3  # a run lasts this many times what a world's window at blocks of 16 should need
# a world's walls' tick at blocks of 16, as guessed from the leaders step 4j kept of its four
# starts there (blocks of 8; a block of 16 given the leader of most of its four, or of the
# first of them where they are level)
GUESSED = {
    STILL: 64.2, "B23456/S4678": 59.8, "B345/S02457": 68.2, "B34568/S247": 68.2,
    "B2456/S35": 70.8, "B234678/S1578": 108.4, "B2458/S578": 74.9, "B2367/S3": 82.1,
    "B3468/S2378": 99.1, "B38/S013467": 121.7, "B234567/S01247": 291.4, "B13458/S358": 85.2,
}  # fmt: skip


def length(tick: float) -> int:
    """The generations a world is run for: its window at blocks of 16, were its walls' tick
    there ALLOWED times the guess."""
    return LAST_TICK * EVERY * int(np.ceil(ALLOWED * tick / EVERY))


def select() -> list[dict]:
    """The worlds, with what steps 4j and 4k found of each: the still world, three of the
    ten worlds step 4f found served, the two it found nearly served that are half full, the
    five it just missed, and the one of the ten it missed that came nearest. For each: its
    walls' tick at blocks of 8 in step 4j, the reading of the still world step 4k found it
    nearest there, how long it is run, and the block this study says it is nearest through
    blocks of 16: twice the block it was nearest through blocks of 8. No block is said of a
    world step 4k found between the rungs (nearest blocks of 8, but at a tick longer than
    their matched one)."""
    found = json.loads(SUMMARY.read_text())["worlds"]
    names = [(STILL, "the still world")] + [(w, g) for g, ws in CHOSEN.items() for w in ws]
    out = []
    for name, group in names:
        near = found[name]["the nearest reading"]
        assert found[name]["group"] == group, name
        between = near["block"] == 8 and near["tick"] != rung(8)[1]
        out.append({
            "rule": name,
            "first": STILL_FIRST if name == STILL else FIRST_START + STEP * (len(out) - 1),
            "group": group,
            "generations": length(GUESSED[name]),
            "walls' tick at blocks of 8 in step 4j": found[name]["walls' tick"],
            "nearest reading in step 4k": [near["block"], near["tick"]],
            "block predicted at blocks of 16": None if between else 2 * near["block"],
        })  # fmt: skip
    return out


def rung(block: int, pace: int = 1) -> list[int]:
    """The still world's reading of a block at so many of its matched ticks."""
    return [block, pace * block * block // 4]


# --- the predictions -----------------------------------------------------------------------------

# the bounds (sizing.json says what the sized worlds gave beside each)
STILL_TICKS = {8: (14, 18), 16: (56, 72)}  # X: the still world's walls' ticks
ANCHOR = {8: 0.01, 16: 0.015}  # X: the still world's own rung on its fresh starts, at most
CLOCKS = (2.8, 4.6)  # C: a world's walls' tick at blocks of 16 over its tick at blocks of 8
SAME_PICTURE = (0.44, 0.62)  # C: walls at the end of a window over those at its start
SERVES = 0.025  # step 4j's bar: a rule serves a world within this much more surprise
LIKE = 0.05  # A: a reading is like a world within this much more surprise
MISSES = {8: 0.05, 16: 0.04}  # A, R: a world just missed, the block's own rung, at least
CLEAR = 0.005  # A, R: the block below beats the block read through by this or more
STAYS_MISSED = {8: 0.05, 16: 0.04}  # W: the world missed, its nearest reading, at least
NEARER = 0.0025  # U: its nearest reading is this much nearer through blocks of 16, or more


def claims(chosen: dict | None = None) -> list[dict]:
    chosen = worlds() if chosen is None else chosen
    out = []

    def claim(family, label, text, quantity, world, at_least=None, at_most=None, **more):
        out.append({"label": label, "family": family, "claim": text, "quantity": quantity,
                    "world": world, "at_least": at_least, "at_most": at_most, **more})  # fmt: skip

    def nearest(family, name, block, wanted):
        claim(family, f"{family} {name}: through blocks of {block} it is nearest blocks of "
              f"{wanted}",
              f"read through blocks of {block} at its walls' tick, the reading of the still "
              f"world with least surprise on the starts {name} learns from is one of blocks "
              f"of {wanted}",
              "block of the nearest reading", name, at_least=wanted, at_most=wanted,
              block=block, tick=WALLS)  # fmt: skip

    def its_nearest(family, name, block, of, bound, word, far=False):
        which = "its nearest reading" + ("" if of is None else f" of blocks of {of}")
        claim(family, f"{family} {name}: through blocks of {block}, {which} {word}",
              f"read through blocks of {block} at its walls' tick, the reading of the still "
              "world" + ("" if of is None else f"'s blocks of {of}") + " nearest the starts "
              f"it learns from has at {'least' if far else 'most'} {bound:.1%} more surprise "
              "than the world's own rule on the starts it is tried on",
              "more surprise, its nearest reading of a block", name,
              at_least=bound if far else None, at_most=None if far else bound,
              block=block, tick=WALLS, of=of)  # fmt: skip

    def reading(family, name, block, tick, of, bound, word, far=False):
        what = f"blocks of {of[0]} at {of[1]} generations"
        claim(family, f"{family} {name}: through blocks of {block} {tick}, {what} {word}",
              f"read through blocks of {block} {tick}, the still world's rule for {what} has "
              f"at {'least' if far else 'most'} {bound:.1%} more surprise than the world's "
              "own rule on the starts it is tried on",
              "more surprise", name, at_least=bound if far else None,
              at_most=None if far else bound, block=block, tick=tick, rule_of=of)  # fmt: skip

    def clear(family, name, block, this, other):
        claim(family, f"{family} {name}: through blocks of {block}, blocks of {this} beat "
              f"blocks of {other}",
              f"read through blocks of {block} at its walls' tick, the nearest reading of "
              f"blocks of {other} has at least {CLEAR:.1%} more of the world's own surprise "
              f"than the nearest reading of blocks of {this}",
              "more surprise, the nearest reading of another block less the nearest of this",
              name, at_least=CLEAR, block=block, tick=WALLS, this=this, other=other)  # fmt: skip

    for name, w in chosen.items():
        group, here = w["group"], w["nearest reading in step 4k"][0]
        there = w["block predicted at blocks of 16"]
        if name == STILL:
            for block in BLOCKS:
                low, high = STILL_TICKS[block]
                claim("X", f"X the still world's walls' tick at blocks of {block}",
                      f"the still world's walls' tick at blocks of {block} is between {low} "
                      f"and {high} generations",
                      "walls' tick", name, at_least=low, at_most=high, block=block)  # fmt: skip
                nearest("X", name, block, block)
                reading("X", name, block, WALLS, rung(block), ANCHOR[block], "serve it")
            continue
        # every world: the same picture at both blocks, on the clock its walls set
        claim("C", f"C {name}: its clock at blocks of 16",
              f"its walls' tick at blocks of 16 is between {CLOCKS[0]} and {CLOCKS[1]} times "
              "its walls' tick at blocks of 8",
              "walls' tick at blocks of 16 over blocks of 8", name,
              at_least=CLOCKS[0], at_most=CLOCKS[1])  # fmt: skip
        claim("C", f"C {name}: the same picture at blocks of 16",
              f"through blocks of 16 it has between {SAME_PICTURE[0]} and {SAME_PICTURE[1]} "
              "of its walls left at the end of its window of those it had at the start",
              "walls at the end of its window over the start", name,
              at_least=SAME_PICTURE[0], at_most=SAME_PICTURE[1], block=16)  # fmt: skip
        # its nearest block: as step 4k found it through blocks of 8, and twice that through 16
        nearest("N", name, 8, here)
        if there is not None:
            nearest("N", name, 16, there)
        if group == SERVED:
            reading("A", name, 8, WALLS, rung(8), SERVES, "serve it")
            reading("R", name, 16, WALLS, rung(16), SERVES, "serve it")
        elif group == NEAR:
            its_nearest("R", name, 16, None, SERVES, "serves it")
        elif group == JUST:
            # through blocks of 8 as step 4k found it; through blocks of 16 one rung up, and served
            for family, block, bound, is_it, are_it in (
                ("A", 8, LIKE, "is like it", "are like it"),
                ("R", 16, SERVES, "serves it", "serve it"),
            ):
                below = block // 2
                its_nearest(family, name, block, below, bound, is_it)
                reading(family, name, block, HALF, rung(below), bound, are_it)
                reading(family, name, block, WALLS, rung(block), MISSES[block], "miss it", far=True)
                clear(family, name, block, below, block)
        elif group == FAR:
            for block in BLOCKS:
                its_nearest("W", name, block, None, STAYS_MISSED[block], "does not serve it",
                            far=True)  # fmt: skip
        if group != SERVED:
            claim("U", f"U {name}: its nearest reading is nearer through blocks of 16",
                  "at its walls' tick, how much more surprise its nearest reading of the still "
                  "world has than the world's own rule is less through blocks of 16 than "
                  f"through blocks of 8, by at least {NEARER:.2%} of the world's own surprise",
                  UP, name, at_most=-NEARER, tick=WALLS)  # fmt: skip
    return out


def predictions() -> list[dict]:
    return claims()


# --- the verdict ---------------------------------------------------------------------------------


def beside(m: Measures, world: str, block: int, which: str, reading) -> dict:
    """How much more surprise a reading's rule has than a world's own: as it is and with how
    long in view, beside the world's own rule as it learned it and as it would be with
    endless data."""
    return {f"{name}, beside its own {yardstick}": number(
                m.more(world, block, which, reading, name, yardstick), 4)
            for name in SEES for yardstick in (LEARNED, ENDLESS)}  # fmt: skip


def told(m: Measures, world: str) -> dict:
    """What a reader wants of one world beside the verdicts: its clocks, and at each block
    and tick its nearest reading, the nearest of each block, and the rungs about it."""
    w = m.chosen.get(world, {})
    out: dict = {
        "group": w.get("group"),
        "the larger species' share of the live": number(m.held(world), 4),
        "walls' ticks": {str(b): m.tick(world, b) for b in BLOCKS},
        "walls' tick at blocks of 16 over blocks of 8": number(
            over(m.tick(world, 16), m.tick(world, 8)), 3),
    }  # fmt: skip
    for block in BLOCKS:
        tick = m.tick(world, block)
        if tick is None:
            continue
        part: dict = {"window": list(window(tick)),
                      "walls at the end of its window over the start": number(
                          m.window_walls(world, block), 4)}  # fmt: skip
        for which in TICKS:
            near = m.nearest(world, block, which)
            each = {b: m.nearest(world, block, which, b) for b in look.BLOCKS}
            rungs = [rung(b, pace) for b in (block // 2, block) for pace in (1, 2)]
            part[which] = {
                "read at": tick if which == WALLS else half_of(tick),
                "its own rule, bits a block": {
                    f"{name}, {yardstick}": number(m.own(world, block, which, name, yardstick), 6)
                    for name in SEES for yardstick in (LEARNED, ENDLESS)},
                "the nearest reading": None if near is None else {
                    "block": near[0], "tick": near[1], "pace": round(look.pace(*near), 3),
                    **beside(m, world, block, which, near)},
                "the nearest reading of each block": {
                    str(b): None if found is None else {
                        "tick": found[1], **beside(m, world, block, which, found)}
                    for b, found in each.items()},
                "the rungs about it": {
                    f"blocks of {b} at {t} generations": beside(m, world, block, which, (b, t))
                    for b, t in rungs},
            }  # fmt: skip
        out[f"through blocks of {block}"] = part
    out["against the bars"] = bars(m, world)
    return out


def bars(m: Measures, world: str) -> dict:
    """Where a world stands against the study's bars, whatever its group and whether or not
    a claim was made of it, so that the worlds can be counted the same way over all of
    them. None where the world has no such number."""

    def most(value: float | None, bound: float) -> bool | None:
        return None if value is None else bool(value <= bound)

    out: dict = {}
    for block in BLOCKS:
        near = m.more(world, block, WALLS, m.nearest(world, block, WALLS), PLAIN)
        own = m.more(world, block, WALLS, rung(block), PLAIN)
        below = m.more(world, block, HALF, rung(block // 2), PLAIN)
        through = f"through blocks of {block}"
        out |= {
            f"{through}, its nearest reading serves it": most(near, SERVES),
            f"{through}, its nearest reading is like it": most(near, LIKE),
            f"{through}, the still world's rule for blocks of {block} serves it": most(
                own, SERVES),
            f"{through} at half its walls' tick, the still world's rule for blocks of "
            f"{block // 2} serves it": most(below, SERVES),
            f"{through} at half its walls' tick, the still world's rule for blocks of "
            f"{block // 2} is like it": most(below, LIKE),
        }  # fmt: skip
    here, there = (m.nearest(world, b, WALLS) for b in BLOCKS)
    out["through blocks of 16 it is nearest twice the block it is nearest through blocks of 8"] = (
        None if here is None or there is None else bool(there[0] == 2 * here[0])
    )
    return out


def counted(m: Measures) -> dict:
    """For each bar and each group of worlds, how many meet it, of those that stand and have
    the number (the still world apart)."""
    out: dict = {}
    for world in m.plan:
        if world == STILL or not m.stands(world):
            continue
        for bar, met in bars(m, world).items():
            if met is not None:
                cell = out.setdefault(bar, {}).setdefault(m.chosen[world]["group"], [0, 0])
                cell[0] += int(met)
                cell[1] += 1
    return out


def decide(rows: list[dict], registered: list[dict]) -> dict:
    plan, long = design(), lengths()
    have = {(r["kind"], r["world"], r["seed"]) for r in rows}
    missing = [f"{world} from start {seed}" for world, seed, _ in start_jobs(plan, long)
               if ("start", world, seed) not in have]  # fmt: skip
    if not missing:  # a tally counts only at the ticks the world's walls give
        kept = {(r["world"], r["seed"]): {b: None if part is None else part["tick"]
                                          for b, part in r["blocks"].items()}
                for r in rows if r["kind"] == "tally"}  # fmt: skip
        missing = [f"the tallies of {world} from start {seed} at its ticks"
                   for world, seed, _, ticks in tally_jobs(rows, plan, long)
                   if kept.get((world, seed)) != ticks]  # fmt: skip
    outcomes, measured, reported, met = {}, {}, {}, {}
    if missing:
        outcomes = {c["label"]: "missing" for c in registered}
    else:
        m = Measures(rows, plan)
        for c in registered:
            value = m.value(c)
            outcomes[c["label"]] = judge(value, c, m.stands(c["world"], c.get("block")))
            measured[c["label"]] = {"value": number(value)}
        reported = {world: told(m, world) for world in plan}
        met = counted(m)

    def overall(family: str) -> str:
        words = {outcomes[c["label"]] for c in registered if c["family"] == family}
        for word in ("missing", "fails", "holds"):
            if word in words:
                return word
        return "not tested"

    counts: dict = {}
    for c in registered:
        counts.setdefault(c["family"], {}).setdefault(outcomes[c["label"]], 0)
        counts[c["family"]][outcomes[c["label"]]] += 1
    return {
        "verdict": {f: overall(f) for f in sorted({c["family"] for c in registered})},
        "counts": counts,
        "outcomes": outcomes,
        "measured": measured,
        "missing": missing[:20],
        "worlds met a bar, of those with the number, by group": met,
        "worlds": reported,
    }


def sha(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def rerun(record: dict) -> dict:
    """One stored record, computed again (for `lattice-lab verify`)."""
    long = lengths()
    if record["kind"] == "start":
        return run_start((record["world"], record["seed"], long[record["world"]]))
    ticks = {b: None if part is None else part["tick"] for b, part in record["blocks"].items()}
    return run_tally((record["world"], record["seed"], long[record["world"]], ticks))


def question() -> dict:
    plan, chosen, long = design(), worlds(), lengths()
    sizing = json.loads(SIZING.read_text())
    sized = sizing["the sized worlds"]
    step_4j = FAMILY.parent / "scale-up-class-memory"
    memory = FAMILY.parent / "scale-up-memory"
    return {
        "id": "scale-up-ruler",
        "title": "Is a world the rule just missed the still world on a ruler twice as long?",
        "statement": STATEMENT,
        "source": "docs/scale-up-plan.md, steps 4j and 4k and decision D16",
        "worlds": {name: {"rules": [name] * 2, "tie_break": "standoff", "density": 1.0,
                          "group": w["group"], "generations": long[name],
                          "in_the_sizing_look": name in sized,
                          "learned_from": plan[name]["learn"], "tried_on": plan[name]["try"]}
                   for name, w in chosen.items()},  # fmt: skip
        "side": SIDE,
        "blocks": list(BLOCKS),
        "a world's clocks": "at each block its walls' tick is a sixteenth of the generation "
        "at which the mean walls of the starts it learns from thin to the still world's when "
        f"that block's matched age begins ({STARTS_AT[8]} at blocks of 8, {STARTS_AT[16]} at "
        f"blocks of 16), to the nearest {EVERY} generations; its window there runs from "
        f"{FIRST_TICK} of those ticks to {LAST_TICK}; and it is read over that window at the "
        "walls' tick and at half of it",
        "the still world's readings": "examples/scale-up-family/still.json: the still world's "
        "own rule at every block and tick step 4g's kept runs give (blocks of 2 to 32, side "
        "2,048, starts 18001 to 18008), as step 4k made them. A world's nearest reading is "
        "the one whose plain rule has least surprise on the starts the world learns from",
        "more surprise": "a rule's bits a block on the starts a world is tried on, over those "
        "of the world's own rule learned from the starts it learns from, less one: every "
        "claim is of rules as they are, with nothing of a block's past in view",
        "runs": 2 * len(start_jobs(plan, long)),
        "not_tested": "A claim about a world at a block is not tested where its walls give it "
        "no tick there whose window ends inside its run, or the larger species has more than "
        f"{HOLDS_GROUND} of the live cells at generation 4,096; a claim about both blocks "
        "needs a tick at both. And no claim is tested without a number to judge.",
        "sizing": sizing["what the bounds were drawn from"],
        "sha256": {
            "study.py": sha(HERE / "study.py"),
            "worlds.json": sha(WORLDS),
            "sizing.json": sha(SIZING),
            "sizing.py": sha(HERE / "sizing.py"),
            "../scale-up-family/look.py": sha(FAMILY / "look.py"),
            "../scale-up-family/still.json": sha(look.STILL_READINGS),
            "../scale-up-family/look/summary.json": sha(SUMMARY),
            "../scale-up-class-memory/study.py": sha(step_4j / "study.py"),
            "../scale-up-class-memory/clock.py": sha(step_4j / "clock.py"),
            "../scale-up-class-memory/extras.py": sha(step_4j / "extras.py"),
            "../scale-up-memory/look.py": sha(memory / "look.py"),
            "../scale-up-memory/study.py": sha(memory / "study.py"),
            "../scale-up-closure-territories/ladder.py": sha(Path(ladder.__file__)),
        },
        "excluded_seen": SEEN,
    }  # fmt: skip


# the statement and what the registration had seen (written once the sizing look was in)
STATEMENT = (
    "Twelve worlds are read through blocks of 8 and of 16, each block on a clock set by the "
    "world's walls there, and each world is set beside the still world's own rule at every "
    "block and tick (step 4k's 64 readings). The still world, run again, is the still world "
    "of the ladder at both blocks (X), and through blocks of 16 every world is the same "
    "picture on a clock some four times as slow (C). Through blocks of 8 each world is "
    "nearest the block step 4k found, and through blocks of 16 a world found at a rung is "
    "nearest twice that block: the worlds like the still world its blocks of 16, the five "
    "just missed and the world missed its blocks of 8 (N). Through blocks of 8 the worlds "
    "are, on fresh starts, as step 4k read them: the still world's blocks of 8 serve the "
    "worlds served, and its blocks of 4 are like the five just missed where its blocks of 8 "
    "miss them (A). Through blocks of 16 the same holds one rung up, and better: the still "
    "world's blocks of 16 serve the worlds served; its blocks of 8 serve each of the five "
    "just missed within step 4j's bar of 2.5%, at the walls' tick and, as step 4j's own "
    "rule, at half of it, where its blocks of 16 miss them; and its ladder serves the two "
    "worlds nearly served (R). The world missed is served by no reading at either block "
    "(W). And every world outside the class is nearer the still world's ladder through "
    "blocks of 16 than through blocks of 8 (U). So a world the rule just missed is the "
    "still world on a ruler twice as long: read through a block twice the size, it is "
    "served by the rule that just missed it. Every claim is of plain rules, with nothing of "
    "a block's past in view."
)
SEEN = [
    "Step 4j (examples/scale-up-class-memory) ran these twelve worlds, among its thirty, on "
    "side 1,024 to generation 5,120 from four starts each (among 20001 to 20564, and 20901 "
    "to 20904), read through blocks of 8; and step 4k (examples/scale-up-family) set each "
    "beside the still world's readings there. The worlds, their groups, the block each is "
    "said to be nearest and the guess that sizes its run are taken from those two steps.",
    "The sizing look (sizing.py here, exploratory, on a rented pod): six of the twelve (the "
    "still world, B345/S02457, B2456/S35, B2458/S578, B2367/S3 and B13458/S358), each run "
    "again from the four starts step 4j gave it and the first four step 4f ran it from, "
    "read through blocks of 8 and of 16, and put through this study's own run and measures, "
    "both ways round. Every bound here was drawn from it. After it those runs were read at "
    "eight other ticks, one way round, for the nearest block of each alone. Through blocks "
    "of 16 the other six worlds have not been read.",
    "The claims were drafted before the sizing look and changed after it, as sizing.json "
    "says: the nearest block through blocks of 16 is no longer claimed of the three worlds "
    "step 4k found between two rungs; the bound on the still world's blocks of 8 in the "
    "five just missed went from 5% to 2.5%; and the claims U were added.",
    "The still world's readings (examples/scale-up-family/still.json) are step 4g's eight "
    "runs of the still world on side 2,048 from starts 18001 to 18008. The two shares that "
    "set the clocks are the still world's walls in step 4i's sixteen registered starts, "
    "19001 to 19016.",
    "No start from 21001 on has been generated or run on a grid of this size (the study's "
    "tests run two of these worlds from theirs on side 128).",
]

STUDY = Study(
    directory=HERE,
    question=question,
    predictions=predictions,
    execute=execute,
    decide=decide,
    rerun=rerun,
)

if __name__ == "__main__":
    main(STUDY)
