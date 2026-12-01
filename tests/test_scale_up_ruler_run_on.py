"""The look at whether the ruler runs a world on (examples/scale-up-ruler-run-on): which
rules are run on in a world, what is read of a run-on, and the look end to end on worlds
small enough to run here.
"""

import importlib.util
import json
import sys
from collections import Counter
from pathlib import Path

import numpy as np
import pytest

ROOT = Path(__file__).resolve().parent.parent
LAB = ROOT / "examples" / "scale-up-ruler-run-on"


def _load(name: str, path: Path):
    if name in sys.modules:
        return sys.modules[name]
    spec = importlib.util.spec_from_file_location(name, path)
    module = importlib.util.module_from_spec(spec)
    sys.modules[name] = module
    spec.loader.exec_module(module)
    return module


LOOK = _load("scale_up_ruler_run_on_look", LAB / "look.py")
STUDY, MEMORY = LOOK.study, LOOK.memory
PLAIN, HOW, WALLS, HALF = LOOK.PLAIN, LOOK.HOW, LOOK.WALLS, LOOK.HALF
STILL = LOOK.STILL
KIN = LOOK.family.family()


class _Placed:
    """Measures with made-up answers: a world's nearest readings and its own tallies."""

    def __init__(self, near: dict):
        self.near = near

    def nearest(self, world, block, which):
        return self.near.get((block, which))

    def learn(self, world, block, which):
        return np.full((8, 3, 9, 9, 3), block if which == WALLS else -block)


def test_the_rules_run_on_in_a_world():
    # a world just missed, through blocks of 16: its nearest reading at half the tick is the
    # rung below, which is named once; its nearest at the walls' tick is a reading of its own
    m = _Placed({(16, WALLS): (8, 24), (16, HALF): (8, 16)})
    found = LOOK.rules(m, KIN, "w", 16)
    assert list(found) == [LOOK.OWN, LOOK.OWN_HALF, LOOK.RUNG, LOOK.BELOW_HALF, LOOK.BELOW,
                           LOOK.NEAR]  # fmt: skip
    assert {name: (f["at"], f["reading"]) for name, f in found.items()} == {
        LOOK.OWN: (WALLS, None), LOOK.OWN_HALF: (HALF, None), LOOK.RUNG: (WALLS, [16, 64]),
        LOOK.BELOW_HALF: (HALF, [8, 16]), LOOK.BELOW: (WALLS, [8, 16]),
        LOOK.NEAR: (WALLS, [8, 24])}  # fmt: skip
    assert found[LOOK.OWN]["tally"][0, 0, 0, 0, 0] == 16
    assert found[LOOK.OWN_HALF]["tally"][0, 0, 0, 0, 0] == -16
    assert np.array_equal(found[LOOK.BELOW_HALF]["tally"], KIN[(8, 16)]["tally"])
    assert np.array_equal(found[LOOK.NEAR]["tally"], KIN[(8, 24)]["tally"])
    # a world on the block it is read through: its nearest readings are the rungs or others
    m = _Placed({(8, WALLS): (8, 16), (8, HALF): (8, 8)})
    found = LOOK.rules(m, KIN, "w", 8)
    assert list(found) == [LOOK.OWN, LOOK.OWN_HALF, LOOK.RUNG, LOOK.BELOW_HALF, LOOK.BELOW,
                           LOOK.NEAR_HALF]  # fmt: skip
    assert found[LOOK.RUNG]["reading"] == [8, 16] and found[LOOK.BELOW]["reading"] == [4, 4]
    assert (found[LOOK.NEAR_HALF]["at"], found[LOOK.NEAR_HALF]["reading"]) == (HALF, [8, 8])
    # a world with no nearest reading at a tick: nothing is run for it
    assert LOOK.NEAR not in LOOK.rules(_Placed({}), KIN, "w", 16)
    assert set(LOOK.NAMES) == {LOOK.OWN, LOOK.OWN_HALF, LOOK.RUNG, LOOK.BELOW_HALF, LOOK.BELOW,
                               LOOK.NEAR, LOOK.NEAR_HALF}  # fmt: skip


def test_what_run_ons_say_together():
    found = [
        {"amiss": 0.10, "changed": 0.20, "twins": 0.05, "walls": 0.09, "walls_world": 0.10,
         "changes": 0.02, "changes_world": 0.04, "returns": 0.5, "returns_world": 0.3},
        {"amiss": 0.14, "changed": 0.20, "twins": 0.07, "walls": 0.11, "walls_world": 0.10,
         "changes": 0.04, "changes_world": 0.04, "returns": 0.3, "returns_world": 0.3},
    ]  # fmt: skip
    told = LOOK.told(found)
    assert told == {
        "amiss over changed": 0.6,
        "amiss over twins apart": 2.0,
        "walls kept": 1.0,
        "changes of hands in a tick, over the world's": 0.75,
        "changes undone at the next tick, the rule's world and the real one": [0.4, 0.3],
    }
    part = {
        "a": {PLAIN: {"amiss over changed": 0.6}, HOW: {"amiss over changed": 0.5}},
        "b": {PLAIN: {"amiss over changed": 0.4}, HOW: {"amiss over changed": 0.55}},
    }
    assert LOOK.nearest_rule(part, PLAIN) == "b" and LOOK.nearest_rule(part, HOW) == "a"
    assert LOOK.beside(part, "a", "b", PLAIN) == 1.5
    assert LOOK.beside(part, "a", "c", PLAIN) is None


def test_the_vote_of_a_rules_runs():
    # the leader most runs end with; level, the leader the block started with, else the lower
    grids = np.array(
        [[[1, 1, 2, 0]], [[1, 2, 2, 0]], [[2, 2, 1, 1]], [[2, 0, 1, 2]]], dtype=np.int8
    )
    for start, wanted in (([1, 1, 1, 1], [1, 2, 1, 0]), ([2, 2, 2, 2], [2, 2, 2, 0]),
                          ([0, 0, 0, 1], [1, 2, 1, 0])):  # fmt: skip
        chosen, most = LOOK.majority(grids, np.array([start], dtype=np.int8))
        assert chosen.tolist() == [wanted] and most.tolist() == [[2, 2, 2, 2]]
    # a rule under which nothing moves, in a world where nothing does: every run is the world
    still = np.zeros((8, 3, 9, 9, 3), dtype=np.int64)
    for leader in range(3):
        still[:, leader, :, :, leader] = 10**9
    frame = np.random.default_rng(3).integers(0, 3, size=(8, 8)).astype(np.int8)
    leaders = np.repeat(frame[None], 200, axis=0)  # every two generations, to generation 398
    for reading in (PLAIN, HOW):
        found = LOOK.vote(LOOK.SEES[reading], leaders, still, 8, 128, 384, (1, 8, 0, 0), runs=4)
        assert found == {"vote": 0.0, "single": 0.0, "changed": 0.0, "sure": 1.0}
    # a world that did move: every block the rule keeps is amiss where the world changed
    moved = leaders.copy()
    moved[100:] = (frame + 1) % 3
    found = LOOK.vote(LOOK.SEES[PLAIN], moved, still, 8, 128, 384, (1, 8, 0, 0), runs=4)
    assert found == {"vote": 1.0, "single": 1.0, "changed": 1.0, "sure": 1.0}
    said = LOOK.voted([{"vote": 0.1, "single": 0.2, "changed": 0.4, "sure": 0.9},
                       {"vote": 0.3, "single": 0.4, "changed": 0.4, "sure": 0.7}])  # fmt: skip
    assert said == {"the vote of its runs, amiss over changed": 0.5,
                    "those runs one by one, amiss over changed": 0.75,
                    "blocks where three quarters of the runs agree": 0.8}  # fmt: skip


def test_the_clock_a_lent_rule_brings():
    # walls every 64 generations that thin as the root of time, 0.16 at generation 256
    thin = [0.16 * (g / 256) ** -0.5 for g in range(64, 4097, 64)]
    assert LOOK.walls_at(thin, 256) == pytest.approx(0.16)
    assert LOOK.walls_at(thin, 300) == pytest.approx(0.16 * (300 / 256) ** -0.5)
    assert LOOK.walls_at(thin, 4096) == pytest.approx(0.04)
    assert LOOK.walls_at(thin, 32) is None and LOOK.walls_at(thin, 4100) is None
    # a rule of tick 16 run for 48 ticks from walls of 0.16: the still world at generation 1,024
    assert LOOK.by_its_clock(thin, 16, 48, 0.16, 0.08) == pytest.approx(1.0)
    # for 96 ticks: generation 1,792, where a world that kept the pace of 48 has more walls
    assert LOOK.by_its_clock(thin, 16, 96, 0.16, 0.08) == pytest.approx((1792 / 1024) ** -0.5)
    # from thinner walls it starts later; from walls the record never has, or past its end: none
    assert LOOK.by_its_clock(thin, 16, 48, 0.08, 0.04) == pytest.approx(
        0.16 * ((1024 + 768) / 256) ** -0.5 / 0.04)  # fmt: skip
    assert LOOK.by_its_clock(thin, 16, 48, 0.5, 0.2) is None
    assert LOOK.by_its_clock(thin, 64, 96, 0.16, 0.08) is None


@pytest.fixture
def small(monkeypatch, tmp_path):
    """Two worlds of step 4l on a grid of side 128 for 1,536 generations, one start to learn
    from and one to try on, a window ending at 24 ticks; and their registered run made."""
    monkeypatch.setattr(STUDY.ladder, "CACHE", tmp_path / "cache")
    monkeypatch.setattr(STUDY, "SIDE", 128)
    monkeypatch.setattr(STUDY, "LAST_TICK", 24)
    monkeypatch.setattr(STUDY, "EARLY", 256)
    monkeypatch.setattr(STUDY, "LATE", 1024)
    monkeypatch.setattr(STUDY, "STARTS_EACH", 2)
    chosen = [{**w, "generations": 1536}
              for w in json.loads((STUDY.HERE / "worlds.json").read_text())["worlds"]
              if w["rule"] in (STILL, "B2458/S578")]  # fmt: skip
    (tmp_path / "worlds.json").write_text(json.dumps({"worlds": chosen}))
    monkeypatch.setattr(STUDY, "WORLDS", tmp_path / "worlds.json")
    monkeypatch.setattr(STUDY, "RECORDS", tmp_path / "records.jsonl")
    STUDY.execute(STUDY.RECORDS, 1)
    rows = [json.loads(line) for line in STUDY.RECORDS.read_text().splitlines()]
    return STUDY.Measures(rows, STUDY.design(), kin=KIN)


def test_the_look_end_to_end_on_small_worlds(small):
    m = small
    found = LOOK.world(m, KIN, STILL, pairs=1, votes=4)
    assert list(LOOK.world(m, KIN, STILL, pairs=1, votes=0, blocks=(8,))) == [
        "group", "walls' ticks", "through blocks of 8"]  # fmt: skip
    assert json.loads(json.dumps(found)) == found and found["group"] == "the still world"
    tick = m.tick(STILL, 8)
    assert tick is not None and found["walls' ticks"]["8"] == tick
    part = found["through blocks of 8"]
    assert set(part) <= set(LOOK.NAMES) and {LOOK.OWN, LOOK.OWN_HALF, LOOK.RUNG} <= set(part)
    assert part[LOOK.OWN]["tick"] == tick and part[LOOK.OWN_HALF]["tick"] == STUDY.half_of(tick)
    assert part[LOOK.OWN]["reading"] is None and part[LOOK.RUNG]["reading"] == [8, 16]
    assert "one tick ahead, more surprise" not in part[LOOK.OWN]
    assert part[LOOK.RUNG]["one tick ahead, more surprise"] == STUDY.number(
        m.more(STILL, 8, WALLS, (8, 16), PLAIN), 4)  # fmt: skip
    for entry in part.values():
        for reading in (PLAIN, HOW):
            assert set(entry[reading]) == set(LOOK.told([{
                "amiss": 1, "changed": 1, "twins": 1, "walls": 1, "walls_world": 1,
                "changes": 1, "changes_world": 1, "returns": 1, "returns_world": 1}])) | set(
                LOOK.voted([{"vote": 1, "single": 1, "changed": 1, "sure": 1}]))  # fmt: skip
            assert 0 < entry[reading]["amiss over changed"] < 3
    # a rule's figures are those of the instrument of steps 4i and 4j, run from the trial start
    seed = m.plan[STILL]["try"][0]
    leaders = STUDY.fine(STILL, seed, 1536)[8]
    first, last = STUDY.window(tick)
    sees = LOOK.SEES[PLAIN]
    theirs = MEMORY.ahead(sees, leaders, sees.of(KIN[(8, 16)]["tally"]), 2, tick,
                          (seed, 8, LOOK.NAMES.index(LOOK.RUNG), 0), first, last, 0)  # fmt: skip
    amiss = np.mean([theirs["apart_rule"][-1], theirs["apart_other"]])
    assert part[LOOK.RUNG][PLAIN]["amiss over changed"] == STUDY.number(
        amiss / theirs["apart_start"][-1], 4)  # fmt: skip
    assert part[LOOK.RUNG][PLAIN]["amiss over twins apart"] == STUDY.number(
        amiss / theirs["apart_twin"][-1], 4)  # fmt: skip
    mine = LOOK.run_on(sees, leaders, KIN[(8, 16)]["tally"], tick, first, last,
                       (seed, 8, LOOK.NAMES.index(LOOK.RUNG), 0), 1)  # fmt: skip
    assert mine["changed"] == theirs["apart_start"][-1]
    assert mine["walls_world"] == theirs["walls_world"][-1]
    assert mine["walls"] == pytest.approx(
        np.mean([theirs["walls_rule"][-1], theirs["walls_other"]])
    )
    # the world's own rule is the one learned from the start it learns from, at that tick
    own = LOOK.run_on(sees, leaders, m.learn(STILL, 8, WALLS), tick, first, last,
                      (seed, 8, LOOK.NAMES.index(LOOK.OWN), 0), 1)  # fmt: skip
    assert part[LOOK.OWN][PLAIN]["amiss over changed"] == STUDY.number(
        own["amiss"] / own["changed"], 4)  # fmt: skip
    # the digest names a rule of the world for each reading, and its ratios are of its figures
    said = LOOK.digest({STILL: found})[STILL]["through blocks of 8"]
    assert set(said) == {f"{reading}, {how}" for reading in (PLAIN, HOW)
                         for how in ("one by one", "by their vote")}  # fmt: skip
    for reading in (PLAIN, HOW):
        for how, what in (("one by one", LOOK.BEST), ("by their vote", LOOK.BY_VOTE)):
            mine = said[f"{reading}, {how}"]
            assert mine["ends nearest"] in part
            assert mine["its own at its walls' tick, over the block's own rung"] == (
                STUDY.number(part[LOOK.OWN][reading][what] / part[LOOK.RUNG][reading][what], 4)
            )
    # the clock of a lent rule of blocks of 8 or 16 is added to a world's part, and to no other
    still = LOOK.still_walls(m)
    assert set(still) == {8, 16} and len(still[8]) == 1536 // 64
    clocked = LOOK.with_clocks(m, STILL, found)
    assert list(clocked) == list(found) and clocked["group"] == found["group"]
    for rule, entry in clocked["through blocks of 8"].items():
        assert {k: v for k, v in entry.items() if k != LOOK.CLOCK} == part[rule]
        assert (LOOK.CLOCK in entry) == (
            entry["reading"] is not None and entry["reading"][0] in (8, 16)
        )
    ends = m.tallies[STILL][seed]["blocks"]["8"]["walls"]
    assert clocked["through blocks of 8"][LOOK.RUNG][LOOK.CLOCK] == STUDY.number(
        LOOK.by_its_clock(still[8], 16, (last - first) // tick, ends[0], ends[1]), 4)  # fmt: skip
    # the vote of a rule's runs is the look's own, from the same trial start
    cast = LOOK.vote(sees, leaders, KIN[(8, 16)]["tally"], tick, first, last,
                     (seed, 8, LOOK.NAMES.index(LOOK.RUNG), 0), 4)  # fmt: skip
    assert part[LOOK.RUNG][PLAIN][LOOK.BY_VOTE] == STUDY.number(cast["vote"] / cast["changed"], 4)


# --- what the look found -------------------------------------------------------------------------

ONE, VOTE = LOOK.BEST, LOOK.BY_VOTE
TWINS, KEPT, CHANGES = "amiss over twins apart", "walls kept", (
    "changes of hands in a tick, over the world's")  # fmt: skip
SURE = "blocks where three quarters of the runs agree"
JUST, FAR = STUDY.JUST, STUDY.FAR


def _summary() -> dict:
    return json.loads(LOOK.OUT.read_text())["worlds"]


def _spread(values, places: int = 2) -> tuple[float, float]:
    values = list(values)
    return round(min(values), places), round(max(values), places)


def test_the_look_found_what_the_plan_says():
    """The figures docs/scale-up-plan.md tells of step 4m, from look/summary.json."""
    worlds = _summary()
    assert list(worlds) == list(STUDY.worlds()) and len(worlds) == 12
    parts = {block: {name: w[f"through blocks of {block}"] for name, w in worlds.items()}
             for block in (8, 16)}  # fmt: skip
    assert sum(len(p) for by in parts.values() for p in by.values()) == 148
    just = [name for name, w in worlds.items() if w["group"] == JUST]
    own, half, rung = LOOK.OWN, LOOK.OWN_HALF, LOOK.RUNG
    below_half, below, near = LOOK.BELOW_HALF, LOOK.BELOW, LOOK.NEAR

    def told(block, rule, reading, what, names=just):
        return _spread(parts[block][n][rule][reading][what] for n in names)

    def beside(block, top, bottom, reading, what, names=just):
        return _spread(parts[block][n][top][reading][what] / parts[block][n][bottom][reading][what]
                       for n in names)  # fmt: skip

    # the five just missed through blocks of 16: the table
    for name in just:
        assert parts[16][name][below_half]["reading"] == [8, 16]
        assert parts[16][name][rung]["reading"] == [16, 64]
        assert parts[16][name][near]["reading"] == [8, 24]
    table = {
        own: ((0.61, 0.70), (0.43, 0.50), (0.48, 0.56), (0.31, 0.37), (0.98, 1.02)),
        half: ((0.75, 0.87), (0.46, 0.54), (0.61, 0.76), (0.30, 0.37), (0.93, 0.99)),
        rung: ((0.48, 0.55), (0.41, 0.45), (0.34, 0.40), (0.31, 0.36), (1.02, 1.07)),
        below_half: ((0.78, 0.89), (0.52, 0.58), (0.67, 0.80), (0.41, 0.47), (0.76, 0.80)),
        below: ((0.54, 0.61), (0.42, 0.47), (0.38, 0.47), (0.30, 0.35), (1.00, 1.04)),
        near: ((0.60, 0.69), (0.44, 0.49), (0.48, 0.55), (0.32, 0.38), (0.88, 0.90)),
    }
    for rule, wanted in table.items():
        assert (told(16, rule, PLAIN, ONE), told(16, rule, HOW, ONE), told(16, rule, PLAIN, VOTE),
                told(16, rule, HOW, VOTE), told(16, rule, HOW, KEPT)) == wanted, rule  # fmt: skip
    ahead = lambda rule: _spread(  # noqa: E731
        (100 * parts[16][n][rule]["one tick ahead, more surprise"] for n in just), 1
    )
    assert (ahead(rung), ahead(below_half), ahead(below), ahead(near)) == (
        (5.2, 6.7), (0.8, 1.8), (1.7, 2.8), (0.8, 2.0))  # fmt: skip
    # 1: where the ruler's rule serves a world it does not run it on
    assert beside(16, below_half, half, PLAIN, ONE) == (0.98, 1.04)
    assert beside(16, below_half, rung, PLAIN, ONE) == (1.57, 1.67)
    assert beside(16, below_half, own, HOW, VOTE) == (1.25, 1.39)
    assert beside(16, below_half, half, HOW, VOTE) == (1.29, 1.39)
    assert told(16, below_half, HOW, TWINS) == (1.15, 1.25)
    assert told(16, own, HOW, TWINS) == (0.93, 0.98)
    for reading, what, most in (
        (HOW, ONE, 12),
        (HOW, VOTE, 11),
        (PLAIN, VOTE, 12),
        (PLAIN, ONE, 10),
    ):
        worst = [n for n, p in parts[16].items()
                 if max(p, key=lambda rule: p[rule][reading][what]) == below_half]  # fmt: skip
        assert len(worst) == most and (set(just) <= set(worst)) == (most > 10)
    # 2: a lent rule brings the still world's clock
    clock = lambda block, rule, names=just: _spread(  # noqa: E731
        parts[block][n][rule][LOOK.CLOCK] for n in names
    )
    assert clock(16, below_half) == (0.77, 0.83) and clock(16, below) == (1.00, 1.07)
    apart = [entry[HOW][KEPT] - entry[LOOK.CLOCK] for by in parts.values() for p in by.values()
             for entry in p.values() if entry.get(LOOK.CLOCK) is not None]  # fmt: skip
    assert len(apart) == 68
    assert (sum(abs(d) <= 0.05 for d in apart), sum(abs(d) <= 0.10 for d in apart)) == (57, 67)
    at16 = [entry[HOW][KEPT] - entry[LOOK.CLOCK] for p in parts[16].values()
            for entry in p.values() if entry.get(LOOK.CLOCK) is not None]  # fmt: skip
    assert len(at16) == 47 and round(float(np.mean(np.abs(at16))), 2) == 0.03
    assert (sum(abs(d) <= 0.05 for d in at16), sum(abs(d) <= 0.10 for d in at16)) == (37, 46)
    assert _spread(1 / parts[16][n][rung][HOW][CHANGES] for n in just) == (1.72, 1.83)
    # 3 and 4: at the walls' tick the same rule runs these worlds on, and so nearly does the rung
    assert sum(parts[16][n][below]["one tick ahead, more surprise"] <= STUDY.SERVES
               for n in just) == 4  # fmt: skip
    assert beside(16, below, own, HOW, ONE) == (0.94, 1.02)
    assert beside(16, below, own, HOW, VOTE) == (0.94, 0.99)
    assert told(16, below, HOW, TWINS) == (0.97, 1.02)
    assert beside(16, rung, own, HOW, VOTE) == (0.97, 1.08)
    assert beside(16, below, rung, HOW, VOTE) == (0.92, 0.98)
    assert _spread(parts[16][n][rung][r][CHANGES] for n in just for r in (PLAIN, HOW)) == (
        0.51, 0.58)  # fmt: skip

    def nearest(block, reading, what, names):
        return Counter(min(parts[block][n], key=lambda rule: parts[block][n][rule][reading][what])
                       for n in names)  # fmt: skip

    everyone = list(worlds)
    assert nearest(16, PLAIN, ONE, just) == nearest(16, HOW, ONE, just) == {rung: 5}
    assert nearest(16, HOW, VOTE, just) == {below: 3, half: 2}
    assert nearest(16, HOW, VOTE, everyone)[below] == 7 and rung not in nearest(
        16, HOW, VOTE, everyone)  # fmt: skip
    # 5: what the vote changes
    assert nearest(16, PLAIN, ONE, everyone)[rung] == 11
    assert nearest(16, PLAIN, VOTE, everyone)[rung] == 10
    assert nearest(16, HOW, ONE, everyone)[rung] == 7
    fewer = [entry[r][VOTE] / entry[r][ONE] for p in parts[16].values() for entry in p.values()
             for r in (PLAIN, HOW)]  # fmt: skip
    assert round(float(np.mean(fewer)), 2) == 0.75
    assert _spread(entry[r][SURE] for p in parts[16].values() for entry in p.values()
                   for r in (PLAIN, HOW)) == (0.84, 0.92)  # fmt: skip
    # 6: all twelve worlds through blocks of 16, with how long in view and by the vote
    assert beside(16, below, own, HOW, VOTE, everyone) == (0.88, 1.02)
    assert beside(16, rung, own, HOW, VOTE, everyone) == (0.97, 1.08)
    assert beside(16, below_half, own, HOW, VOTE, everyone) == (1.25, 1.43)
    far = [name for name, w in worlds.items() if w["group"] == FAR]
    assert [round(100 * parts[16][far[0]][rule]["one tick ahead, more surprise"])
            for rule in (below, rung)] == [7, 13]  # fmt: skip
    nearly = [name for name, w in worlds.items() if w["group"] == STUDY.NEAR]
    assert _spread((100 * parts[16][n][below_half]["one tick ahead, more surprise"]
                    for n in nearly), 1) == (1.2, 1.4)  # fmt: skip
    # 7: through blocks of 8 it is step 4k again
    assert all(parts[8][n][rung]["reading"] == [8, 16] and parts[8][n][near]["reading"] == [4, 8]
               and parts[8][n][below_half]["reading"] == [4, 4] for n in just)  # fmt: skip
    assert nearest(8, PLAIN, ONE, just) == nearest(8, HOW, ONE, just) == {rung: 5}
    assert (told(8, rung, PLAIN, ONE), told(8, rung, HOW, ONE)) == ((0.55, 0.58), (0.47, 0.51))
    assert (told(8, near, PLAIN, ONE), told(8, near, HOW, ONE)) == ((0.73, 0.78), (0.56, 0.60))
    assert (told(8, own, PLAIN, ONE), told(8, own, HOW, ONE)) == ((0.70, 0.75), (0.51, 0.56))
    assert (told(8, below_half, PLAIN, ONE), told(8, below_half, HOW, ONE)) == (
        (0.87, 0.94), (0.59, 0.65))  # fmt: skip
    assert told(8, half, PLAIN, ONE) == (0.88, 0.92)
    assert beside(8, below, own, HOW, VOTE) == (0.96, 0.99)
    assert beside(8, below, rung, HOW, VOTE) == (0.97, 0.99)
    # 8: the worlds outside the class run on nearer through the larger block
    groups = {group: [n for n, w in worlds.items() if w["group"] == group]
              for group in ("the still world", STUDY.SERVED, STUDY.NEAR, JUST, FAR)}  # fmt: skip
    through = {group: tuple(told(block, own, HOW, ONE, names) for block in (8, 16))
               for group, names in groups.items()}  # fmt: skip
    assert through == {
        "the still world": ((0.42, 0.42), (0.47, 0.47)), STUDY.SERVED: ((0.41, 0.43), (0.39, 0.43)),
        STUDY.NEAR: ((0.45, 0.48), (0.40, 0.42)), JUST: ((0.51, 0.56), (0.43, 0.50)),
        FAR: ((0.68, 0.68), (0.60, 0.60))}  # fmt: skip
    often = {group: tuple(_spread(1 / parts[block][n][rung][HOW][CHANGES] for n in names)
                          for block in (8, 16)) for group, names in groups.items()}  # fmt: skip
    assert often == {
        "the still world": ((0.98, 0.98), (1.03, 1.03)), STUDY.SERVED: ((0.84, 1.27), (0.79, 1.16)),
        STUDY.NEAR: ((1.46, 1.55), (1.38, 1.48)), JUST: ((1.85, 1.98), (1.72, 1.83)),
        FAR: ((2.59, 2.59), (2.38, 2.38))}  # fmt: skip
