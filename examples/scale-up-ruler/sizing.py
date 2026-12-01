"""
Sizing for the registered test of the ruler. Exploratory: nothing here is registered.

    uv run --no-sync python examples/scale-up-ruler/sizing.py run --workers 2
    uv run --no-sync python examples/scale-up-ruler/sizing.py

**What is run** (`run`). Six of the study's twelve worlds, each from eight starts that
earlier steps had already run (the four step 4j registered for it and the four step 4f ran
it from), so starts I had seen, put through the study's own run (`study.execute`): the fine
runs read through blocks of 8 and of 16 every two generations, each world's two walls'
ticks, and its tallies at each block at the walls' tick and at half of it. It is done twice,
the starts changing places: what a world learns from one way round it is tried on the
other. Four starts to learn from and four to try on, as the registered run has.

**Which worlds.** The still world; one of the three worlds served; one of the two nearly
served; two of the five just missed; and the world missed. That leaves six of the twelve
that this look did not see through blocks of 16: two served, one nearly served and three
just missed.

**What is kept.** The records go to ~/lattice-lab-runs/ruler/ (they are not registered).
Without `run`, the summary is made from them: every claim the study makes of a sized world,
with the value each way round gave and whether it would have held; for each bound, the least
and the most that the worlds carrying it gave; each sized world's walls' tick at blocks of
16 beside the guess its run was sized by; and all that the verdict tells of a world. That
goes to sizing.json, which the registration carries.
"""

from __future__ import annotations

import argparse
import importlib.util
import json
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent


def _module(name: str, path: Path):
    """A module from its file, under a name of its own: the examples hold several study.py."""
    if name not in sys.modules:
        spec = importlib.util.spec_from_file_location(name, path)
        module = importlib.util.module_from_spec(spec)
        sys.modules[name] = module
        spec.loader.exec_module(module)
    return sys.modules[name]


study = _module("scale_up_ruler_study", HERE / "study.py")
before = study.before  # step 4j's study

OUT = HERE / "sizing.json"
KEPT = Path.home() / "lattice-lab-runs" / "ruler"
STILL_SEEN = 17901  # the first of the still world's starts in step 4f
EACH = 4  # the starts taken of a world from each of the two steps
SIZED = (
    study.STILL,
    "B345/S02457",  # served
    "B2456/S35",  # nearly served
    "B2458/S578",  # just missed
    "B2367/S3",  # just missed
    "B13458/S358",  # missed
)
WAYS = ("step 4j's starts to learn from", "step 4f's starts to learn from")


def seen() -> dict[str, dict[str, list[int]]]:
    """The starts each sized world is run from here: the four step 4j registered for it,
    and the first four step 4f ran it from."""
    in_4f = json.loads((before.STEP_4F / "worlds.json").read_text())["worlds"]
    first_4f = {w["rule"]: w["first"] for w in in_4f} | {study.STILL: STILL_SEEN}
    first_4j = {name: w["first"] for name, w in before.worlds().items()}
    return {name: {"step 4j": list(range(first_4j[name], first_4j[name] + EACH)),
                   "step 4f": list(range(first_4f[name], first_4f[name] + EACH))}
            for name in SIZED}  # fmt: skip


def chosen() -> dict[str, dict]:
    """The sized worlds, as worlds.json holds them."""
    found = study.worlds()
    return {name: found[name] for name in SIZED}


def plans() -> dict[str, dict]:
    """Which starts each world learns from and is tried on, each way round."""
    out: dict = {way: {} for way in WAYS}
    for name, seeds in seen().items():
        out[WAYS[0]][name] = {"learn": seeds["step 4j"], "try": seeds["step 4f"]}
        out[WAYS[1]][name] = {"learn": seeds["step 4f"], "try": seeds["step 4j"]}
    return out


def records(way: str) -> Path:
    return KEPT / f"sizing-records-{WAYS.index(way) + 1}.jsonl"


def run(workers: int) -> None:
    """The study's own run on the sized worlds, each way round."""
    KEPT.mkdir(parents=True, exist_ok=True)
    long = study.lengths(chosen())
    for way, plan in plans().items():
        study.execute(records(way), workers, plan, long)
        print(f"{way}: {len(records(way).read_text().splitlines())} records", flush=True)


def bound_of(claim: dict) -> str:
    """A claim's name without its world: what the claims of one bound share."""
    return claim["label"].replace(f" {claim['world']}", "", 1)


def summary() -> dict:
    sized = chosen()
    registered = study.claims(sized)
    claims: dict = {c["label"]: {"at least": c["at_least"], "at most": c["at_most"]}
                    for c in registered}  # fmt: skip
    worlds: dict = {name: {"group": sized[name]["group"], "starts": seeds}
                    for name, seeds in seen().items()}  # fmt: skip
    bounds: dict = {}
    clocks: dict = {name: {"guessed": study.GUESSED[name]} for name in SIZED}
    for way, plan in plans().items():
        rows = [json.loads(line) for line in records(way).read_text().splitlines()]
        m = study.Measures(rows, plan, chosen=sized)
        for c in registered:
            value = m.value(c)
            would = study.judge(value, c, m.stands(c["world"], c.get("block")))
            claims[c["label"]][way] = {"value": study.number(value), "would": would}
            b = bounds.setdefault(
                bound_of(c),
                {"at least": c["at_least"], "at most": c["at_most"], "values": [], "would": []},
            )
            b["values"].append(value)
            b["would"].append(would)
        for name in SIZED:
            worlds[name][way] = study.told(m, name)
            thin = study.thinning(rows, name, plan[name]["learn"], 16)
            at = study.clock.reaches(thin, study.STARTS_AT[16]) if thin else None
            clocks[name][way] = study.number(None if at is None else at / study.FIRST_TICK, 2)
    drawn = {}
    for name, b in bounds.items():
        values = [v for v in b["values"] if v is not None]
        drawn[name] = {
            "at least": b["at least"],
            "at most": b["at most"],
            "the sized worlds gave, both ways round": {
                "values": len(values),
                "least": study.number(min(values)) if values else None,
                "most": study.number(max(values)) if values else None,
                "would have held": b["would"].count("holds"),
                "would have failed": b["would"].count("fails"),
                "not tested": b["would"].count("not tested"),
            },
        }  # fmt: skip
    return {
        "what": "the sizing look for the registered test of this folder (sizing.py, "
                "exploratory): the study's own run and measures on worlds and starts that "
                "steps 4f and 4j had already run, twice, the starts a world learns from and is "
                "tried on changing places",
        "what the bounds were drawn from": drawn | NOTES,
        "walls' tick at blocks of 16, as guessed and as each way round gave it": clocks,
        "the sized worlds": worlds,
        "the study's claims of the sized worlds": claims,
    }  # fmt: skip


# what the numbers above do not say by themselves (written once they were in)
NOTES: dict = {
    "where the runs were made": "on a rented pod (2026-11-30: the 48 fine runs on 30 workers, "
    "and their tallies both ways round, in 34 minutes; $0.89), this machine being shared with "
    "other jobs. All 48 of the pod's kept runs came home",
    "the guess a run is sized by": "a world's walls' tick at blocks of 16 was guessed from the "
    "leaders step 4j kept of its four starts there, which are of blocks of 8: a block of 16 "
    "was given the leader of most of its four blocks of 8. Read from those same four starts "
    "through blocks of 16 themselves, the six sized worlds' ticks are within 1.1% of the "
    "guess; read from step 4f's four starts they are from 6% below it to 8% above. A run "
    "lasts 1.3 times what the guess needs",
    "the nearest block at other ticks": "read after the pod's run from its kept runs, one way "
    "round, at eight ticks from a quarter of the walls' tick to twice it: through blocks of 8 "
    "and through blocks of 16, each of the six worlds is nearest the same block of the still "
    "world at every one of the eight, but for B13458/S358 through blocks of 16 at twice its "
    "walls' tick, where blocks of 4 and of 8 are level. Nothing else was read there",
    "what is not registered as I had drafted it": "before this look I had drafted that every "
    "world's nearest block doubles with the block it is read through. B2456/S35, nearly "
    "served, is nearest blocks of 8 through blocks of 8 and through blocks of 16 alike, both "
    "ways round, with blocks of 16 half a point to a point behind. So nothing is said of the "
    "nearest block, through blocks of 16, of the three worlds step 4k found between the rungs "
    "(nearest blocks of 8 at a tick longer than their matched one). And I had drafted that "
    "through blocks of 16 the still world's blocks of 8 would be like a world just missed "
    "within 5%, as its blocks of 4 are through blocks of 8. In the two that were sized they "
    "are within 0.8% to 1.2%, so the bound registered there is step 4j's bar for a rule that "
    "serves, 2.5%; and a claim was added that a world outside the class is nearer its "
    "nearest reading through blocks of 16 than through blocks of 8 (the four sized: 1.0 to "
    "1.4 points nearer)",
    "the worlds not seen": "six of the twelve were not sized: B23456/S4678 and B34568/S247 "
    "(served), B234678/S1578 (nearly served), and B3468/S2378, B38/S013467 and "
    "B234567/S01247 (just missed). Step 4k read all twelve through blocks of 8, from step "
    "4j's starts. Through blocks of 16 nothing of those six has been read but the guess of "
    "their walls' tick",
    "with how long in view": "the numbers are told and nothing is claimed of them. Through "
    "blocks of 16 the still world's own rung, with how long in view, comes out 2.6% to 2.7% "
    "better than the rule the still world learned here from four starts, and 0.7% to 1.0% "
    "better than that rule as it would be with endless data: a yardstick that far out cannot "
    "carry a bar of 2.5%. As it is, the two figures are 0.1% to 0.3% and 0.05% to 0.15%",
    "what a claim stands on": "in every sized world the larger species has between 0.52 and "
    "0.56 of the live cells at generation 4,096 (the bound is 0.8), and every one has a tick "
    "at both blocks whose window ends inside its run: 16 to 24 generations at blocks of 8, "
    "62 to 88 at blocks of 16",
}


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    parser.add_argument("step", nargs="?", choices=["run"], help="make the runs first")
    parser.add_argument("--workers", type=int, default=1)
    args = parser.parse_args()
    if args.step == "run":
        run(args.workers)
    found = summary()
    OUT.write_text(json.dumps(found, indent=1) + "\n")
    for name, b in found["what the bounds were drawn from"].items():
        print(name, json.dumps(b))
    print(
        json.dumps(found["walls' tick at blocks of 16, as guessed and as each way round gave it"])
    )


if __name__ == "__main__":
    main()
