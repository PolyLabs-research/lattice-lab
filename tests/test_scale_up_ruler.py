"""The registered test of the ruler (examples/scale-up-ruler): a world's two clocks, a fine
run on record, the worlds and the design, the measures on made-up records whose answer is
known, the claims, and the whole of it end to end on worlds small enough to run here.
"""

import importlib.util
import json
import sys
from collections import Counter
from pathlib import Path

import numpy as np
import pytest

from lattice_lab.ledger import canonical

ROOT = Path(__file__).resolve().parent.parent
LAB = ROOT / "examples" / "scale-up-ruler"


def _load(name: str, path: Path):
    if name in sys.modules:
        return sys.modules[name]
    spec = importlib.util.spec_from_file_location(name, path)
    module = importlib.util.module_from_spec(spec)
    sys.modules[name] = module
    spec.loader.exec_module(module)
    return module


STUDY = _load("scale_up_ruler_study", LAB / "study.py")
LOOK, BEFORE, CLOCK, LADDER = STUDY.look, STUDY.before, STUDY.clock, STUDY.ladder
PLAIN, HOW, WALLS, HALF = STUDY.PLAIN, STUDY.HOW, STUDY.WALLS, STUDY.HALF
LEARNED, ENDLESS = STUDY.LEARNED, STUDY.ENDLESS
STILL = STUDY.STILL
SERVED, NEAR, JUST, FAR = STUDY.SERVED, STUDY.NEAR, STUDY.JUST, STUDY.FAR


# --- a world's two clocks ------------------------------------------------------------------------


def _thinning(share: float, reach: float, generations: int, power: float = 0.5) -> list[float]:
    """Walls every 64 generations that thin as a power of time and are at `share` at
    generation `reach`."""
    return [share * (g / reach) ** -power for g in range(64, generations + 1, 64)]


def _start(world: str, seed: int, reach: dict, generations: int, larger: float = 0.5) -> dict:
    """A start record of a run whose walls reach the still world's share at blocks of 8 and
    of 16 at the generations `reach` gives."""
    return {"kind": "start", "world": world, "seed": seed, "side": 1024,
            "generations": generations, "live": {"1024": 1.0, "4096": 1.0},
            "larger": {"1024": larger, "4096": larger},
            "walls": {str(b): _thinning(STUDY.STARTS_AT[b], reach[b], generations)
                      for b in STUDY.BLOCKS}}  # fmt: skip


def test_a_worlds_two_clocks():
    assert (STUDY.SIDE, STUDY.BLOCKS, STUDY.EVERY, STUDY.WALLS_EVERY) == (1024, (8, 16), 2, 64)
    assert (STUDY.FIRST_TICK, STUDY.LAST_TICK) == (16, 64)
    # the shares are the still world's walls when each block's matched age begins: step 4j's
    # at blocks of 8, and step 4i's registered records at blocks of 16
    assert STUDY.STARTS_AT == {8: CLOCK.STARTS_AT, 16: 0.1723}
    memory = ROOT / "examples" / "scale-up-memory" / "records.jsonl"
    seen = [json.loads(line) for line in memory.read_text().splitlines()]
    for block, generation in ((8, "256"), (16, "1024")):
        walls = [r["walls"][str(block)][generation] for r in seen
                 if r["kind"] == "start" and r["world"] == "still"]  # fmt: skip
        assert len(walls) == 16 and round(float(np.mean(walls)), 4) == STUDY.STARTS_AT[block]
    plan = {"w": {"learn": [1, 2], "try": [3, 4]}}
    rows = [_start("w", seed, {8: 256, 16: 1024}, 4096) for seed in (1, 2, 3, 4)]
    # the still world's walls give its matched ticks, and windows that are its matched ages
    assert STUDY.tick_of(rows, plan, "w", 8) == 16 and STUDY.window(16) == (256, 1024)
    assert STUDY.tick_of(rows, plan, "w", 16) == 64 and STUDY.window(64) == (1024, 4096)
    # a tick is read off the starts a world learns from alone, from the mean of their walls
    rows[2:] = [_start("w", seed, {8: 512, 16: 2048}, 4096) for seed in (3, 4)]
    assert STUDY.tick_of(rows, plan, "w", 8) == 16
    rows[1] = _start("w", 2, {8: 512, 16: 2048}, 4096)
    thin = np.mean([_thinning(STUDY.STARTS_AT[8], r, 4096) for r in (256, 512)], axis=0)
    mixed = STUDY.tick_of(rows, plan, "w", 8)
    assert mixed == 2 * round(CLOCK.reaches(list(thin), STUDY.STARTS_AT[8]) / 32)
    assert 16 < mixed < 32
    # a window that would end after the run is no tick, at that block alone
    rows = [_start("w", seed, {8: 300, 16: 1100}, 4096) for seed in (1, 2, 3, 4)]
    assert STUDY.tick_of(rows, plan, "w", 8) == 18 and STUDY.tick_of(rows, plan, "w", 16) is None
    rows = [_start("w", seed, {8: 300, 16: 1100}, 4480) for seed in (1, 2, 3, 4)]
    assert STUDY.tick_of(rows, plan, "w", 16) == 68 and 64 * 68 <= 4480
    # a start of the world missing, or walls that never thin so far: no tick
    assert STUDY.tick_of(rows[1:], plan, "w", 8) is None
    rows = [_start("w", seed, {8: 300, 16: 9000}, 4096) for seed in (1, 2, 3, 4)]
    assert STUDY.tick_of(rows, plan, "w", 16) is None
    # half a tick, to the nearest reading
    assert [STUDY.half_of(t) for t in (16, 18, 20, 64, 2)] == [8, 8, 10, 32, 2]
    # a run's length: a window at blocks of 16 for a tick ALLOWED times the guess
    assert STUDY.ALLOWED == 1.3
    assert STUDY.length(64.2) == 64 * 84 == 5376 and STUDY.length(291.4) == 64 * 380


# --- the worlds and the design -------------------------------------------------------------------


def test_the_worlds():
    chosen = STUDY.worlds()
    assert list(chosen.values()) == STUDY.select()  # worlds.json is what select gives
    assert list(chosen)[0] == STILL and len(chosen) == 12
    groups = Counter(w["group"] for w in chosen.values())
    assert groups == {"the still world": 1, SERVED: 3, NEAR: 2, JUST: 5, FAR: 1}
    # every world is one of step 4j's, in the group it had there, with what step 4k found
    in_4j = BEFORE.worlds()
    found = json.loads(STUDY.SUMMARY.read_text())["worlds"]
    for name, w in chosen.items():
        assert in_4j[name]["group"] == w["group"] == found[name]["group"]
        near = found[name]["the nearest reading"]
        assert w["nearest reading in step 4k"] == [near["block"], near["tick"]]
        between = near["block"] == 8 and near["tick"] != 16  # between two rungs: no block said
        assert w["block predicted at blocks of 16"] == (None if between else 2 * near["block"])
        assert w["walls' tick at blocks of 8 in step 4j"] == found[name]["walls' tick"]
        assert w["generations"] == STUDY.length(STUDY.GUESSED[name])
        assert w["generations"] % 128 == 0 and w["generations"] >= 4096 + 64
    # all five just missed are in, and they were nearest blocks of 4; the others of 8
    assert {n for n, w in in_4j.items() if w["group"] == JUST} == {
        n for n, w in chosen.items() if w["group"] == JUST}  # fmt: skip
    for w in chosen.values():
        assert w["nearest reading in step 4k"][0] == (4 if w["group"] in (JUST, FAR) else 8)
    said = {name: w["block predicted at blocks of 16"] for name, w in chosen.items()}
    assert {name for name, block in said.items() if block is None} == {
        "B34568/S247", "B2456/S35", "B234678/S1578"}  # fmt: skip
    assert {name for name, block in said.items() if block == 16} == {
        STILL, "B23456/S4678", "B345/S02457"}  # fmt: skip
    assert sum(block == 8 for block in said.values()) == 6
    # fresh starts: none of an earlier step's (the last was 20904), and no two worlds share
    plan = STUDY.design()
    seeds = [s for p in plan.values() for s in p["learn"] + p["try"]]
    assert len(seeds) == len(set(seeds)) == 96 and min(seeds) == 21001 and max(seeds) == 21908
    assert plan[STILL] == {"learn": [21901, 21902, 21903, 21904],
                           "try": [21905, 21906, 21907, 21908]}  # fmt: skip
    assert plan["B2458/S578"] == {"learn": [21101, 21102, 21103, 21104],
                                  "try": [21105, 21106, 21107, 21108]}  # fmt: skip
    long = STUDY.lengths()
    assert long[STILL] == 5376 and long["B234567/S01247"] == 24320 == max(long.values())
    assert sum(long.values()) == 100224
    # the fine runs, the longest first
    jobs = STUDY.start_jobs(plan, long)
    assert len(jobs) == 96 and jobs[0] == ("B234567/S01247", 21181, 24320)
    assert [j[2] for j in jobs] == sorted((j[2] for j in jobs), reverse=True)


# --- the measures, on made-up records ------------------------------------------------------------

KIN = LOOK.family()
RNG = np.random.default_rng(7)
MANY = 150_000  # the transitions a made-up start gives at a block and tick


def _drawn(reading: tuple[int, int], many: int) -> np.ndarray:
    """A tally of `many` transitions drawn from a reading of the still world."""
    chances = KIN[reading]["tally"].astype(float).ravel()
    return RNG.multinomial(many, chances / chances.sum()).reshape(KIN[reading]["tally"].shape)


def _records(world: str, seeds: list[int], readings: dict, reach: dict | None = None,
             generations: int = 4096, larger: float = 0.5) -> list[dict]:  # fmt: skip
    """The records of a world whose transitions at each block and tick are drawn from the
    readings of the still world that `readings` names."""
    reach = reach or {8: 256, 16: 1024}
    rows = [_start(world, seed, reach, generations, larger) for seed in seeds]
    for seed in seeds:
        blocks = {}
        for b in STUDY.BLOCKS:
            tick = reach[b] // 16
            blocks[str(b)] = None if readings.get((b, WALLS)) is None else {
                "tick": tick, "window": list(STUDY.window(tick)), "walls": [0.17, 0.09],
                WALLS: STUDY.sparse(_drawn(readings[(b, WALLS)], MANY)),
                HALF: STUDY.sparse(_drawn(readings[(b, HALF)], MANY))}  # fmt: skip
        rows.append({"kind": "tally", "world": world, "seed": seed, "blocks": blocks})
    return rows


def test_the_measures_on_made_up_records():
    seeds = list(range(1, 9))
    plan = {w: {"learn": seeds[:4], "try": seeds[4:]} for w in ("same", "half", "none")}
    chosen = {w: {"group": JUST} for w in plan}
    rows = (
        # a world that is the still world: its own rungs at each block, and at half the tick
        _records("same", seeds, {(8, WALLS): (8, 16), (8, HALF): (8, 8),
                                 (16, WALLS): (16, 64), (16, HALF): (16, 32)})
        # a world on a ruler twice as long, at twice the pace
        + _records("half", seeds, {(8, WALLS): (4, 8), (8, HALF): (4, 4),
                                   (16, WALLS): (8, 32), (16, HALF): (8, 16)})
        # a world with no tick at blocks of 16, where one species has all but taken the grid
        + _records("none", seeds, {(8, WALLS): (8, 16), (8, HALF): (8, 8)},
                   reach={8: 256, 16: 9000}, larger=0.9)
    )  # fmt: skip
    m = STUDY.Measures(rows, plan, kin=KIN, chosen=chosen)
    assert (m.tick("same", 8), m.tick("same", 16)) == (16, 64)
    assert m.tick("none", 16) is None and m.held("none") == pytest.approx(0.9)
    assert m.stands("same") and m.stands("same", 8) and m.stands("half", 16)
    assert not m.stands("none") and not m.stands("none", 8)  # one species holds the grid
    assert m.window_walls("same", 16) == pytest.approx(0.09 / 0.17)
    assert m.window_walls("none", 16) is None
    # each world is nearest the reading its transitions were drawn from
    assert m.nearest("same", 8, WALLS) == (8, 16) and m.nearest("same", 16, WALLS) == (16, 64)
    assert m.nearest("same", 8, HALF) == (8, 8) and m.nearest("same", 16, HALF) == (16, 32)
    assert m.nearest("half", 8, WALLS) == (4, 8) and m.nearest("half", 16, WALLS) == (8, 32)
    assert m.nearest("half", 8, HALF) == (4, 4) and m.nearest("half", 16, HALF) == (8, 16)
    assert m.nearest("half", 16, WALLS, 16)[0] == 16 and m.nearest("half", 16, WALLS, 4)[0] == 4
    assert m.nearest("none", 16, WALLS) is None
    # and that reading's rule is as good as its own, as it is: within a third of a percent
    drawn_from = (("same", 8, WALLS, (8, 16)), ("same", 16, WALLS, (16, 64)),
                  ("half", 8, WALLS, (4, 8)), ("half", 16, HALF, (8, 16)))  # fmt: skip
    for world, block, which, reading in drawn_from:
        assert abs(m.more(world, block, which, reading, PLAIN)) < 0.003
        assert abs(m.more(world, block, which, reading, PLAIN, ENDLESS)) < 0.005
        # with how long in view a short lesson costs more, and endless data gives most back
        raw, endless = (m.more(world, block, which, reading, HOW, y) for y in (LEARNED, ENDLESS))
        assert raw < endless and abs(endless) < 0.02
    # the still world's own rungs are not the rule of the world on the longer ruler
    assert m.more("half", 8, WALLS, (8, 16), PLAIN) > 0.03
    assert m.more("half", 16, WALLS, (16, 64), PLAIN) > 0.03
    # the yardstick: the own rule's bits by hand
    sees = STUDY.SEES[PLAIN]
    learn = sum(
        STUDY.dense(r["blocks"]["16"][WALLS], 8)
        for r in rows
        if r["kind"] == "tally" and r["world"] == "half" and r["seed"] in seeds[:4]
    )
    trial = sum(
        STUDY.dense(r["blocks"]["16"][WALLS], 8)
        for r in rows
        if r["kind"] == "tally" and r["world"] == "half" and r["seed"] in seeds[4:]
    )
    assert np.array_equal(m.learn("half", 16, WALLS), learn)
    assert np.array_equal(m.trial("half", 16, WALLS), trial)
    whole = LOOK.bits(sees, LOOK.rule(sees, learn), trial)
    assert m.own("half", 16, WALLS, PLAIN) == pytest.approx(whole)
    halves = [sum(STUDY.dense(r["blocks"]["16"][WALLS], 8) for r in rows
                  if r["kind"] == "tally" and r["world"] == "half" and r["seed"] in part)
              for part in (seeds[:2], seeds[2:4])]  # fmt: skip
    from_half = np.mean([LOOK.bits(sees, LOOK.rule(sees, half), trial) for half in halves])
    assert m.own("half", 16, WALLS, PLAIN, ENDLESS) == pytest.approx(2 * whole - from_half)
    assert m.own("half", 16, WALLS, PLAIN, ENDLESS) < whole < from_half
    lent = LOOK.bits(sees, LOOK.rule(sees, KIN[(8, 32)]["tally"]), trial)
    assert m.more("half", 16, WALLS, (8, 32), PLAIN) == pytest.approx(lent / whole - 1)
    assert (
        m.own("none", 16, WALLS, PLAIN) is None
        and m.more("none", 16, WALLS, (8, 16), PLAIN) is None
    )
    # every quantity a claim can name
    value = lambda quantity, world="half", **more: m.value(  # noqa: E731
        {"quantity": quantity, "world": world, **more}
    )
    assert value("walls' tick", block=16) == 64.0 and value("walls' tick", "none", block=16) is None
    assert value("walls' tick at blocks of 16 over blocks of 8") == 4.0
    assert value("walls' tick at blocks of 16 over blocks of 8", "none") is None
    assert value("walls at the end of its window over the start", block=8) == pytest.approx(9 / 17)
    assert value("block of the nearest reading", block=16, tick=WALLS) == 8.0
    assert value("block of the nearest reading", "same", block=16, tick=WALLS) == 16.0
    assert value("block of the nearest reading", block=8, tick=HALF) == 4.0
    assert value("more surprise", block=16, tick=HALF, rule_of=[8, 16]) == pytest.approx(
        m.more("half", 16, HALF, (8, 16), PLAIN)
    )
    assert value(
        "more surprise", block=16, tick=HALF, rule_of=[8, 16], reading=HOW, beside=ENDLESS
    ) == pytest.approx(m.more("half", 16, HALF, (8, 16), HOW, ENDLESS))
    assert value("more surprise, its nearest reading of a block", block=16, of=8) == pytest.approx(
        m.more("half", 16, WALLS, (8, 32), PLAIN)
    )
    assert value(
        "more surprise, its nearest reading of a block", block=16, of=None
    ) == pytest.approx(m.more("half", 16, WALLS, (8, 32), PLAIN))
    gap = value("more surprise, the nearest reading of another block less the nearest of this",
                block=16, this=8, other=16)  # fmt: skip
    other = m.more("half", 16, WALLS, m.nearest("half", 16, WALLS, 16), PLAIN)
    assert gap == pytest.approx(other - m.more("half", 16, WALLS, (8, 32), PLAIN)) and gap > 0.02
    nearer = value("more surprise of its nearest reading, through blocks of 16 less through "
                   "blocks of 8")  # fmt: skip
    assert nearer == pytest.approx(m.more("half", 16, WALLS, (8, 32), PLAIN)
                                   - m.more("half", 8, WALLS, (4, 8), PLAIN))  # fmt: skip
    assert value("more surprise of its nearest reading, through blocks of 16 less through "
                 "blocks of 8", "none") is None  # fmt: skip
    with pytest.raises(ValueError):
        value("no such quantity")
    # what the verdict tells of a world, and where it stands against the bars
    told = STUDY.told(m, "half")
    assert json.loads(json.dumps(told)) == told and told["walls' ticks"] == {"8": 16, "16": 64}
    at = told["through blocks of 16"][WALLS]
    assert at["read at"] == 64 and told["through blocks of 16"][HALF]["read at"] == 32
    assert (at["the nearest reading"]["block"], at["the nearest reading"]["tick"]) == (8, 32)
    assert at["the nearest reading"]["pace"] == 2.0
    assert set(at["the nearest reading of each block"]) == {"2", "4", "8", "16", "32"}
    assert set(at["the rungs about it"]) == {
        "blocks of 8 at 16 generations", "blocks of 8 at 32 generations",
        "blocks of 16 at 64 generations", "blocks of 16 at 128 generations"}  # fmt: skip
    assert "through blocks of 16" not in STUDY.told(m, "none")
    bars = told["against the bars"]
    assert bars["through blocks of 16, its nearest reading serves it"] is True
    assert bars["through blocks of 16, the still world's rule for blocks of 16 serves it"] is False
    assert bars["through blocks of 16 at half its walls' tick, the still world's rule for blocks "
                "of 8 serves it"] is True  # fmt: skip
    assert bars["through blocks of 8 at half its walls' tick, the still world's rule for blocks "
                "of 4 is like it"] is True  # fmt: skip
    double = "through blocks of 16 it is nearest twice the block it is nearest through blocks of 8"
    assert bars[double] is True and STUDY.bars(m, "same")[double] is True
    assert STUDY.bars(m, "none")[double] is None
    counted = STUDY.counted(m)  # the world that does not stand is not counted
    assert counted[double] == {JUST: [2, 2]}
    assert counted["through blocks of 16, the still world's rule for blocks of 16 serves it"] == {
        JUST: [1, 2]}  # fmt: skip


def test_the_judge():
    claim = {"at_least": 0.1, "at_most": 0.5}
    assert [STUDY.judge(v, claim, True) for v in (0.1, 0.3, 0.5, 0.09, 0.51, None)] == [
        "holds", "holds", "holds", "fails", "fails", "not tested"]  # fmt: skip
    assert STUDY.judge(0.3, claim, False) == "not tested"
    assert STUDY.judge(8.0, {"at_least": 8, "at_most": 8}, True) == "holds"
    assert STUDY.judge(4.0, {"at_least": 8, "at_most": 8}, True) == "fails"


# --- the claims ----------------------------------------------------------------------------------


def test_the_claims_the_study_registers():
    claims = STUDY.claims()
    labels = [c["label"] for c in claims]
    assert len(labels) == len(set(labels)) == len(claims)
    chosen = STUDY.worlds()
    by_family = Counter(c["family"] for c in claims)
    assert len(claims) == 105 and by_family == {
        "X": 6, "C": 22, "N": 19, "A": 23, "R": 25, "W": 2, "U": 8}  # fmt: skip
    for c in claims:
        assert c["at_least"] is not None or c["at_most"] is not None, c["label"]
        assert c["world"] in chosen and json.loads(json.dumps(c)) == c
        assert c.get("reading", PLAIN) == PLAIN and c.get("beside", LEARNED) == LEARNED
    # what each world carries, by the group step 4f left it in
    carried = {name: Counter(c["family"] for c in claims if c["world"] == name) for name in chosen}
    assert carried[STILL] == {"X": 6}
    wanted = {SERVED: {"C": 2, "N": 2, "A": 1, "R": 1}, NEAR: {"C": 2, "N": 1, "R": 1, "U": 1},
              JUST: {"C": 2, "N": 2, "A": 4, "R": 4, "U": 1},
              FAR: {"C": 2, "N": 2, "W": 2, "U": 1}}  # fmt: skip
    for name, w in chosen.items():
        if name == STILL:
            continue
        expect = dict(wanted[w["group"]])
        if w["block predicted at blocks of 16"] is None:
            expect["N"] = 1  # between two rungs: its block through blocks of 16 is not said
        assert carried[name] == expect, name
    bounds = {c["label"]: (c["at_least"], c["at_most"]) for c in claims}
    just, served, near, far = "B3468/S2378", "B23456/S4678", "B234678/S1578", "B13458/S358"
    assert bounds["X the still world's walls' tick at blocks of 16"] == (56, 72)
    assert bounds[f"X {STILL}: through blocks of 16 it is nearest blocks of 16"] == (16, 16)
    assert bounds[f"X {STILL}: through blocks of 16 at its walls' tick, blocks of 16 at 64 "
                  "generations serve it"] == (None, 0.015)  # fmt: skip
    assert bounds[f"C {just}: its clock at blocks of 16"] == (2.8, 4.6)
    assert bounds[f"C {just}: the same picture at blocks of 16"] == (0.44, 0.62)
    assert bounds[f"N {just}: through blocks of 8 it is nearest blocks of 4"] == (4, 4)
    assert bounds[f"N {just}: through blocks of 16 it is nearest blocks of 8"] == (8, 8)
    assert bounds[f"N {served}: through blocks of 16 it is nearest blocks of 16"] == (16, 16)
    assert bounds[f"N {far}: through blocks of 16 it is nearest blocks of 8"] == (8, 8)
    assert f"N {near}: through blocks of 8 it is nearest blocks of 8" in bounds
    assert not any(label.startswith(f"N {near}: through blocks of 16") for label in bounds)
    assert not any(label.startswith("N B34568/S247: through blocks of 16") for label in bounds)
    assert bounds[f"A {served}: through blocks of 8 at its walls' tick, blocks of 8 at 16 "
                  "generations serve it"] == (None, 0.025)  # fmt: skip
    assert bounds[f"R {served}: through blocks of 16 at its walls' tick, blocks of 16 at 64 "
                  "generations serve it"] == (None, 0.025)  # fmt: skip
    assert bounds[f"R {near}: through blocks of 16, its nearest reading serves it"] == (None, 0.025)
    assert bounds[f"A {just}: through blocks of 8, its nearest reading of blocks of 4 is like "
                  "it"] == (None, 0.05)  # fmt: skip
    assert bounds[f"A {just}: through blocks of 8 at half its walls' tick, blocks of 4 at 4 "
                  "generations are like it"] == (None, 0.05)  # fmt: skip
    assert bounds[f"A {just}: through blocks of 8 at its walls' tick, blocks of 8 at 16 "
                  "generations miss it"] == (0.05, None)  # fmt: skip
    assert bounds[f"A {just}: through blocks of 8, blocks of 4 beat blocks of 8"] == (0.005, None)
    assert bounds[f"R {just}: through blocks of 16, its nearest reading of blocks of 8 serves "
                  "it"] == (None, 0.025)  # fmt: skip
    assert bounds[f"R {just}: through blocks of 16 at half its walls' tick, blocks of 8 at 16 "
                  "generations serve it"] == (None, 0.025)  # fmt: skip
    assert bounds[f"R {just}: through blocks of 16 at its walls' tick, blocks of 16 at 64 "
                  "generations miss it"] == (0.04, None)  # fmt: skip
    assert bounds[f"R {just}: through blocks of 16, blocks of 8 beat blocks of 16"] == (0.005, None)
    assert bounds[f"W {far}: through blocks of 8, its nearest reading does not serve it"] == (
        0.05, None)  # fmt: skip
    assert bounds[f"W {far}: through blocks of 16, its nearest reading does not serve it"] == (
        0.04, None)  # fmt: skip
    assert bounds[f"U {just}: its nearest reading is nearer through blocks of 16"] == (
        None, -0.0025)  # fmt: skip
    assert STUDY.predictions() == claims
    # every quantity a claim names is one the measures know
    empty = STUDY.Measures([], STUDY.design(), kin=KIN, chosen=chosen)
    for c in claims:
        assert empty.value(c) is None, c["label"]
        assert STUDY.judge(empty.value(c), c, empty.stands(c["world"], c.get("block"))) == (
            "not tested")  # fmt: skip


# --- the sizing and the registration -------------------------------------------------------------

SIZING = _load("scale_up_ruler_sizing", LAB / "sizing.py")
WAYS = SIZING.WAYS


def test_the_bounds_were_sized_on_seen_runs():
    sizing = json.loads((LAB / "sizing.json").read_text())
    sized, chosen = sizing["the sized worlds"], STUDY.worlds()
    # six of the twelve worlds, from starts steps 4j and 4f had run
    assert list(sized) == list(SIZING.SIZED) and set(sized) <= set(chosen)
    assert Counter(w["group"] for w in sized.values()) == {
        "the still world": 1, SERVED: 1, NEAR: 1, JUST: 2, FAR: 1}  # fmt: skip
    fresh = {s for p in STUDY.design().values() for s in p["learn"] + p["try"]}
    for name, w in sized.items():
        assert w["group"] == chosen[name]["group"] and set(WAYS) <= set(w)
        assert [len(w["starts"][step]) for step in ("step 4j", "step 4f")] == [4, 4]
        seeds = w["starts"]["step 4j"] + w["starts"]["step 4f"]
        assert 17001 <= min(seeds) and max(seeds) <= 20904 and not fresh & set(seeds)
        assert w["starts"] == SIZING.seen()[name]
    assert SIZING.seen()[STILL] == {"step 4j": [20901, 20902, 20903, 20904],
                                    "step 4f": [17901, 17902, 17903, 17904]}  # fmt: skip
    plans = SIZING.plans()
    assert plans[WAYS[0]]["B2458/S578"] == {"learn": [20221, 20222, 20223, 20224],
                                            "try": [17301, 17302, 17303, 17304]}  # fmt: skip
    assert plans[WAYS[1]]["B2458/S578"]["try"] == plans[WAYS[0]]["B2458/S578"]["learn"]
    # every claim the study makes of a sized world, both ways round, against today's bounds
    seen = sizing["the study's claims of the sized worlds"]
    claims = {c["label"]: c for c in STUDY.claims({name: chosen[name] for name in sized})}
    assert set(seen) == set(claims) and len(claims) == 50
    for label, told in seen.items():
        claim = claims[label]
        assert (told["at least"], told["at most"]) == (claim["at_least"], claim["at_most"]), label
        for way in WAYS:
            assert told[way]["would"] == "holds", label  # all of them would have held
            assert STUDY.judge(told[way]["value"], claim, True) == "holds", label
    # and for each bound what the sized worlds gave
    drawn = sizing["what the bounds were drawn from"]
    for name, found in drawn.items():
        if isinstance(found, dict):
            gave = found["the sized worlds gave, both ways round"]
            assert gave["values"] and gave["least"] <= gave["most"], name
            assert gave["would have failed"] == gave["not tested"] == 0, name
    assert {name for name, found in drawn.items() if isinstance(found, str)} == set(SIZING.NOTES)
    served = "R: through blocks of 16, its nearest reading of blocks of 8 serves it"
    gave = drawn[served]["the sized worlds gave, both ways round"]
    assert (gave["values"], gave["least"], gave["most"]) == (4, 0.01033, 0.01137)
    gave = drawn["R: through blocks of 16 at half its walls' tick, blocks of 8 at 16 generations "
                 "serve it"]["the sized worlds gave, both ways round"]  # fmt: skip
    assert (gave["least"], gave["most"]) == (0.00841, 0.01224)
    gave = drawn["U: its nearest reading is nearer through blocks of 16"][
        "the sized worlds gave, both ways round"]  # fmt: skip
    assert (gave["values"], gave["least"], gave["most"]) == (8, -0.01385, -0.00992)
    # the guess a run is sized by, beside what the sized worlds' walls gave
    clocks = sizing["walls' tick at blocks of 16, as guessed and as each way round gave it"]
    for name, found in clocks.items():
        assert found["guessed"] == STUDY.GUESSED[name]
        assert abs(found[WAYS[0]] / found["guessed"] - 1) < 0.012, name  # the same four starts
        assert abs(found[WAYS[1]] / found["guessed"] - 1) < 0.08, name
        assert max(found[WAYS[0]], found[WAYS[1]]) * 1.2 < STUDY.ALLOWED * found["guessed"]
    # the sized worlds as the notes tell them
    for name, w in sized.items():
        for way in WAYS:
            assert 0.52 <= w[way]["the larger species' share of the live"] <= 0.56
            ticks = w[way]["walls' ticks"]
            assert 16 <= ticks["8"] <= 24 and 62 <= ticks["16"] <= 88
            at16 = w[way]["through blocks of 16"][STUDY.WALLS]["the nearest reading"]["block"]
            at8 = w[way]["through blocks of 8"][STUDY.WALLS]["the nearest reading"]["block"]
            wanted = {"the still world": (8, 16), SERVED: (8, 16), NEAR: (8, 8), JUST: (4, 8),
                      FAR: (4, 8)}[w["group"]]  # fmt: skip
            assert (at8, at16) == wanted, (name, way)


def test_the_registration():
    ledger = LAB / "ledger.jsonl"
    if not ledger.exists():
        pytest.skip("not registered yet")
    entries = [json.loads(line) for line in ledger.read_text().splitlines()]
    question = entries[0]["body"]
    registered = [e["body"] for e in entries if e["kind"] == "prediction"]
    assert entries[0]["kind"] == "question" and len(registered) == len(STUDY.claims()) == 105
    for body, claim in zip(registered, STUDY.claims(), strict=True):
        assert {k: body[k] for k in claim} == claim
    for name, digest in question["sha256"].items():
        assert STUDY.sha(LAB / name) == digest, name
    assert question["runs"] == 96 + 96 and question["side"] == 1024
    assert question["blocks"] == [8, 16] and len(question["worlds"]) == 12
    assert sum(w["in_the_sizing_look"] for w in question["worlds"].values()) == 6
    assert sum(w["generations"] for w in question["worlds"].values()) == 100224
    assert question["excluded_seen"] == STUDY.SEEN and question["statement"] == STUDY.STATEMENT


# --- end to end ----------------------------------------------------------------------------------

SMALL = (STILL, "B2458/S578")


@pytest.fixture
def small(monkeypatch, tmp_path):
    """Two worlds on a grid of side 128 for 1,536 generations, one start to learn from and
    one to try on, a window ending at 24 ticks."""
    monkeypatch.setattr(LADDER, "CACHE", tmp_path / "cache")
    monkeypatch.setattr(STUDY, "SIDE", 128)
    monkeypatch.setattr(STUDY, "LAST_TICK", 24)
    monkeypatch.setattr(STUDY, "EARLY", 256)
    monkeypatch.setattr(STUDY, "LATE", 1024)
    monkeypatch.setattr(STUDY, "STARTS_EACH", 2)
    chosen = [{**w, "generations": 1536}
              for w in json.loads((LAB / "worlds.json").read_text())["worlds"]
              if w["rule"] in SMALL]  # fmt: skip
    (tmp_path / "worlds.json").write_text(json.dumps({"worlds": chosen}))
    monkeypatch.setattr(STUDY, "WORLDS", tmp_path / "worlds.json")
    monkeypatch.setattr(STUDY, "RECORDS", tmp_path / "records.jsonl")
    return tmp_path


def test_one_fine_run_on_record(small):
    seed = STUDY.worlds()[STILL]["first"]
    record = STUDY.run_start((STILL, seed, 1536))
    assert record == STUDY.run_start((STILL, seed, 1536))  # the second time from what is kept
    assert (small / "cache" / f"ruler-B245678-S3678-128-1536-{seed}.npz").exists()
    assert json.loads(canonical(record)) == record
    kept = STUDY.fine(STILL, seed, 1536)
    assert kept[8].shape == (769, 16, 16) and kept[16].shape == (769, 8, 8)
    assert kept[8].dtype == np.int8 and kept["shares"].shape == (24, 2)
    assert set(record["walls"]) == {"8", "16"} and len(record["walls"]["16"]) == 24
    assert set(record["live"]) == set(record["larger"]) == {"256", "1024"}
    assert record["generations"] == 1536 and record["side"] == 128
    for b in (8, 16):
        assert record["walls"][str(b)][3] == round(LADDER.walls(kept[b][128]), 6)
    assert record["live"]["1024"] == pytest.approx(kept["shares"][15].sum(), abs=1e-6)
    assert record["larger"]["256"] == pytest.approx(kept["shares"][3].max(), abs=1e-6)
    # it is the reading step 4e's own code gives of the same world, at each block's own pace
    again = LADDER.fine("check", STILL, 1.0, seed, 128, 1536, blocks=(8, 16))
    assert np.array_equal(kept[8][::4], again[8]) and np.array_equal(kept[16][::8], again[16])
    # its tallies at ticks of 32 and 64, with nothing of the past in view, are the instrument's
    assert LADDER.EVERY == 16  # which reads a tick shorter than this less often than we do
    tally = STUDY.run_tally((STILL, seed, 1536, {"8": 32, "16": 64}))
    assert tally["kind"] == "tally" and set(tally["blocks"]) == {"8", "16"}
    at8, at16 = tally["blocks"]["8"], tally["blocks"]["16"]
    assert (at8["tick"], at8["window"]) == (32, [512, 768])
    assert (at16["tick"], at16["window"]) == (64, [1024, 1536])
    assert at8["walls"] == [record["walls"]["8"][7], record["walls"]["8"][11]]
    assert at16["walls"] == [record["walls"]["16"][15], record["walls"]["16"][23]]
    for part, b, tick in ((at8, 8, 32), (at16, 16, 64)):
        first, last = part["window"]
        counts = STUDY.dense(part[WALLS], 8)
        assert np.array_equal(counts.sum(axis=0), LADDER.tally(again[b], b, tick, first, last))
        assert counts.sum() == (128 // b) ** 2 * (last - first) // tick
        half = STUDY.dense(part[HALF], 8)
        assert np.array_equal(half.sum(axis=0),
                              LADDER.tally(again[b], b, tick // 2, first, last))  # fmt: skip
        assert half.sum() == 2 * counts.sum()
        # by how long a block has had its leader: step 4k's tally, eight ticks in view
        assert np.array_equal(counts, LOOK.tally(kept[b], 2, tick, first, last))
        assert np.array_equal(half, LOOK.tally(kept[b], 2, tick // 2, first, last))
    # a block whose walls gave no tick has nothing; a run with none at all is not read again
    one = STUDY.run_tally((STILL, seed, 1536, {"8": 32, "16": None}))
    assert one["blocks"]["16"] is None and one["blocks"]["8"] == at8
    assert STUDY.run_tally((STILL, 5, 1536, {"8": None, "16": None})) == {
        "kind": "tally", "world": STILL, "seed": 5, "blocks": {"8": None, "16": None}}  # fmt: skip
    assert not (small / "cache" / "ruler-B245678-S3678-128-1536-5.npz").exists()


def test_the_study_end_to_end_on_small_worlds(small):
    path = STUDY.RECORDS
    plan, long = STUDY.design(), STUDY.lengths()
    assert {w: len(p["learn"]) + len(p["try"]) for w, p in plan.items()} == dict.fromkeys(SMALL, 2)
    assert long == dict.fromkeys(SMALL, 1536)
    STUDY.execute(path, 1)
    rows = [json.loads(line) for line in path.read_text().splitlines()]
    assert Counter(r["kind"] for r in rows) == {"start": 4, "tally": 4}
    assert [r["kind"] for r in rows] == ["start"] * 4 + ["tally"] * 4
    m = STUDY.Measures(rows, plan)
    ticks = {w: {str(b): m.tick(w, b) for b in STUDY.BLOCKS} for w in SMALL}
    assert all(ticks[w]["8"] is not None for w in SMALL), ticks
    for r in rows:
        if r["kind"] == "tally":
            assert {b: None if part is None else part["tick"]
                    for b, part in r["blocks"].items()} == ticks[r["world"]]  # fmt: skip
    # a world's tallies are those of its kept leaders at the tick its learning start gives
    seed = plan[STILL]["try"][0]
    mine = next(
        r for r in rows if r["kind"] == "tally" and (r["world"], r["seed"]) == (STILL, seed)
    )
    tick = ticks[STILL]["8"]
    leaders = STUDY.fine(STILL, seed, 1536)[8]
    assert np.array_equal(STUDY.dense(mine["blocks"]["8"][WALLS], 8),
                          LOOK.tally(leaders, 2, tick, *STUDY.window(tick)))  # fmt: skip
    half = LOOK.tally(leaders, 2, STUDY.half_of(tick), *STUDY.window(tick))
    assert np.array_equal(STUDY.dense(mine["blocks"]["8"][HALF], 8), half)
    assert np.array_equal(m.trial(STILL, 8, WALLS), STUDY.dense(mine["blocks"]["8"][WALLS], 8))
    STUDY.execute(path, 1)  # run again, it finds everything done
    assert len(path.read_text().splitlines()) == len(rows)
    for record in rows:
        assert canonical(STUDY.rerun(record)) == canonical(record)
    claims = STUDY.claims()
    assert {c["world"] for c in claims} == set(SMALL)
    found = STUDY.decide(rows, claims)
    assert found["missing"] == [] and set(found["outcomes"]) == {c["label"] for c in claims}
    assert set(found["outcomes"].values()) <= {"holds", "fails", "not tested"}
    assert json.loads(json.dumps(found)) == found
    assert sum(sum(words.values()) for words in found["counts"].values()) == len(claims)
    assert set(found["worlds"]) == set(SMALL)
    # a claim at a block where a world has no tick is not tested
    for c in claims:
        if c.get("block") is not None and ticks[c["world"]][str(c["block"])] is None:
            assert found["outcomes"][c["label"]] == "not tested", c["label"]
    # a record short, or a tally at a tick the walls do not give: the verdict says so
    short = STUDY.decide(rows[1:], claims)
    assert short["missing"] and set(short["outcomes"].values()) == {"missing"}
    assert short["verdict"] == dict.fromkeys(sorted({c["family"] for c in claims}), "missing")
    wrong = json.loads(json.dumps(rows))
    tally = next(r for r in wrong if r["kind"] == "tally")
    tally["blocks"]["8"]["tick"] += 2
    off = STUDY.decide(wrong, claims)
    assert off["missing"] == [f"the tallies of {tally['world']} from start {tally['seed']} "
                              "at its ticks"]  # fmt: skip
    assert STUDY.decide(rows[:4], claims)["missing"]  # the tallies not made yet


# --- what the run found --------------------------------------------------------------------------


def _verdict():
    ledger = LAB / "ledger.jsonl"
    if not ledger.exists():
        pytest.skip("not registered yet")
    entries = [json.loads(line) for line in ledger.read_text().splitlines()]
    verdicts = [e["body"] for e in entries if e["kind"] == "verdict"]
    if not verdicts:
        pytest.skip("not run yet")
    return verdicts[0]


def test_the_verdict_is_what_the_records_give():
    """Judged again here from the records in the repository: the ledger's verdict, to the
    last figure."""
    verdict = _verdict()
    rows = [json.loads(line) for line in (LAB / "records.jsonl").read_text().splitlines()]
    assert Counter(r["kind"] for r in rows) == {"start": 96, "tally": 96}
    again = STUDY.decide(rows, STUDY.claims())
    assert again["missing"] == [] and set(again) == set(verdict) - {"question", "cites"}
    for part in again:
        assert again[part] == verdict[part], part


def test_the_registered_run_found_what_the_plan_says():
    """The figures docs/scale-up-plan.md tells of step 4l, from the ledger's verdict."""
    verdict = _verdict()
    assert verdict["missing"] == [] and set(verdict["outcomes"].values()) == {"holds"}
    assert verdict["counts"] == {"X": {"holds": 6}, "C": {"holds": 22}, "N": {"holds": 19},
                                 "A": {"holds": 23}, "R": {"holds": 25}, "W": {"holds": 2},
                                 "U": {"holds": 8}}  # fmt: skip
    value = {label: found["value"] for label, found in verdict["measured"].items()}
    told, chosen = verdict["worlds"], STUDY.worlds()
    just = [name for name, w in chosen.items() if w["group"] == JUST]

    def spread(ending: str, names=just) -> tuple[float, float]:
        found = [v for label, v in value.items()
                 if label.endswith(ending) and any(f" {n}:" in label for n in names)]  # fmt: skip
        assert len(found) == len(names), ending
        return round(min(found), 4), round(max(found), 4)

    def nearest(name: str, block: int, which: str = WALLS) -> tuple[int, int]:
        near = told[name][f"through blocks of {block}"][which]["the nearest reading"]
        return near["block"], near["tick"]

    # every world's two clocks
    assert {name: tuple(w["walls' ticks"][b] for b in ("8", "16")) for name, w in told.items()} == {
        STILL: (16, 64), "B23456/S4678": (16, 64), "B345/S02457": (18, 68),
        "B34568/S247": (18, 66), "B2456/S35": (20, 76), "B234678/S1578": (32, 120),
        "B2458/S578": (20, 76), "B2367/S3": (22, 82), "B3468/S2378": (28, 104),
        "B38/S013467": (36, 128), "B234567/S01247": (80, 270), "B13458/S358": (24, 84)}  # fmt: skip
    others = [name for name in chosen if name != STILL]
    assert spread("its clock at blocks of 16", others) == (3.375, 4.0)
    assert spread("the same picture at blocks of 16", others) == (0.5004, 0.5493)
    # the anchor
    assert nearest(STILL, 8) == (8, 16) and nearest(STILL, 16) == (16, 64)
    assert value[f"X {STILL}: through blocks of 8 at its walls' tick, blocks of 8 at 16 "
                 "generations serve it"] == -0.00015  # fmt: skip
    assert value[f"X {STILL}: through blocks of 16 at its walls' tick, blocks of 16 at 64 "
                 "generations serve it"] == -0.00127  # fmt: skip
    # the five just missed: blocks of 4 through blocks of 8, as step 4k found
    assert all(nearest(n, 8) == (4, 8) and nearest(n, 8, HALF) == (4, 4) for n in just)
    assert spread("through blocks of 8, its nearest reading of blocks of 4 is like it") == (
        0.024, 0.0425)  # fmt: skip
    assert spread("blocks of 4 at 4 generations are like it") == (0.022, 0.0439)
    assert spread("through blocks of 8 at its walls' tick, blocks of 8 at 16 generations miss "
                  "it") == (0.0679, 0.0926)  # fmt: skip
    assert spread("through blocks of 8, blocks of 4 beat blocks of 8") == (0.0113, 0.0277)
    # and blocks of 8 through blocks of 16, inside the bar in all five
    assert all(nearest(n, 16) == (8, 24) and nearest(n, 16, HALF) == (8, 16) for n in just)
    served = spread("through blocks of 16, its nearest reading of blocks of 8 serves it")
    assert served == (0.0076, 0.0201) and served[1] < STUDY.SERVES
    assert spread("through blocks of 16 at half its walls' tick, blocks of 8 at 16 generations "
                  "serve it") == (0.0078, 0.0183)  # fmt: skip
    assert spread("blocks of 16 at 64 generations miss it") == (0.0521, 0.0672)
    assert spread("through blocks of 16, blocks of 8 beat blocks of 16") == (0.0235, 0.0314)
    unseen = ("B3468/S2378", "B38/S013467", "B234567/S01247")  # not in the sizing look
    assert [round(value[f"R {n}: through blocks of 16, its nearest reading of blocks of 8 "
                        "serves it"], 4) for n in unseen] == [0.0076, 0.0095, 0.0201]  # fmt: skip
    # the worlds served are the still world's blocks of 16; the full one leans to blocks of 32
    assert [nearest(n, 16) for n in ("B23456/S4678", "B345/S02457", "B34568/S247")] == [
        (16, 48), (16, 64), (16, 80)]  # fmt: skip
    assert spread("blocks of 16 at 64 generations serve it",
                  ("B23456/S4678", "B345/S02457", "B34568/S247")) == (0.0005, 0.0106)  # fmt: skip
    full = told["B23456/S4678"]["through blocks of 16"][WALLS]["the nearest reading of each block"]
    plain = f"{PLAIN}, beside its own {LEARNED}"
    assert (full["16"][plain], full["32"][plain]) == (0.0084, 0.0077)
    thin = told["B34568/S247"]["through blocks of 16"][WALLS]["the nearest reading of each block"]
    assert (thin["16"][plain], thin["8"][plain]) == (0.0025, 0.0092)
    # the two nearly served are nearest blocks of 8 through both blocks, and served
    for name, at8, behind in (("B2456/S35", (8, 32), 0.0083), ("B234678/S1578", (8, 24), 0.0058)):
        assert nearest(name, 8) == at8 and nearest(name, 16) == (8, 16)
        each = told[name]["through blocks of 16"][WALLS]["the nearest reading of each block"]
        assert round(each["16"][plain] - each["8"][plain], 4) == behind
    assert spread("through blocks of 16, its nearest reading serves it",
                  ("B2456/S35", "B234678/S1578")) == (0.004, 0.0088)  # fmt: skip
    # the world missed moves up a rung and stays missed
    far = "B13458/S358"
    assert nearest(far, 8) == (4, 8) and nearest(far, 16) == (8, 32)
    assert value[f"W {far}: through blocks of 8, its nearest reading does not serve it"] == 0.07041
    assert value[f"W {far}: through blocks of 16, its nearest reading does not serve it"] == 0.05503
    # every world outside the class is nearer through blocks of 16
    outside = [name for name, w in chosen.items() if w["group"] in (NEAR, JUST, FAR)]
    assert spread("its nearest reading is nearer through blocks of 16", outside) == (
        -0.0224, -0.009)  # fmt: skip
    # the worlds against the bars, by group
    met = verdict["worlds met a bar, of those with the number, by group"]
    assert met["through blocks of 8, its nearest reading serves it"][JUST] == [2, 5]
    assert met["through blocks of 16, its nearest reading serves it"] == {
        SERVED: [3, 3], NEAR: [2, 2], JUST: [5, 5], FAR: [0, 1]}  # fmt: skip
    assert met["through blocks of 16 at half its walls' tick, the still world's rule for blocks "
               "of 8 serves it"][JUST] == [5, 5]  # fmt: skip
    assert met["through blocks of 16, the still world's rule for blocks of 16 serves it"] == {
        SERVED: [3, 3], NEAR: [1, 2], JUST: [0, 5], FAR: [0, 1]}  # fmt: skip
    assert met["through blocks of 16 it is nearest twice the block it is nearest through blocks "
               "of 8"] == {SERVED: [3, 3], NEAR: [0, 2], JUST: [5, 5], FAR: [1, 1]}  # fmt: skip
    # with how long in view, which nothing is claimed of: the yardstick is a point or two out
    how = {y: f"{HOW}, beside its own {y}" for y in (LEARNED, ENDLESS)}
    rung = told[STILL]["through blocks of 16"][WALLS]["the nearest reading"]
    assert (rung[how[LEARNED]], rung[how[ENDLESS]]) == (-0.0214, -0.0072)
    near = [told[n]["through blocks of 16"][WALLS]["the nearest reading"] for n in just]
    assert (min(x[how[LEARNED]] for x in near), max(x[how[LEARNED]] for x in near)) == (
        -0.0087, 0.0164)  # fmt: skip
    assert (min(x[how[ENDLESS]] for x in near), max(x[how[ENDLESS]] for x in near)) == (
        0.0002, 0.037)  # fmt: skip
