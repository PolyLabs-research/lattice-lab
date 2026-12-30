"""
A registered test: do the period laws hold on sheets not computed here before?

    .venv/bin/python examples/surface-parity/study.py register
    (commit examples/surface-parity/ledger.jsonl and push it)
    .venv/bin/python examples/surface-parity/study.py run
    .venv/bin/lattice-lab verify --lab examples/surface-parity

**The question.** laws.py gives the parity rule's period on a sheet of w x h cells joined into a
surface, from w and h alone: exactly for some, bounds for others. The laws were derived on paper,
then checked and corrected against every sheet of up to 16 x 16 cells (up to 32 x 16 on the double
torus; records.jsonl). So those sheets cannot test them. This does, on larger ones.

**The sheets** (`sheets_of`), for each lattice and surface about which laws.py claims anything:

    n x n        every n from 17 to 48 that LatticeLife accepts
    drawn        a fixed number of rectangles, by a seeded generator, shared evenly among the
                 different reasons laws.py gives there, so that a rare case is not left out
    by hand      the sheets LAWS.md points to: where a plain statement should first fail, or where
                 something was only read off the small sheets (`BY_HAND`)

Each has a side above 16 cells (double torus: a width above 32 or a height above 16) and at most
2,400 cells, so that engine.py's answer is exact. A sheet about which laws.py says nothing is left
out, as nothing could fail there.

**The predictions** carry the numbers outright, and beside them what a simple rival would say
(`rivals`), so that it shows how many sheets can tell the law from the rival.

**The verdict** (`decide`). One failure refutes a law. Successes elsewhere are not set against it.

Nothing is computed about any surface when this module is imported or registered. The numbers in
the predictions come from laws.py's formulas, the rivals' too. `run` reads the sheets from the
ledger, so what is run is what was registered, even if laws.py has changed since.
"""

from __future__ import annotations

import hashlib
import importlib.util
import json
import random
import sys
from collections import Counter
from dataclasses import asdict, dataclass
from itertools import product, zip_longest
from math import lcm
from pathlib import Path

from latticelife.core.surfaces import validate_surface

from lattice_lab.ledger import Ledger
from lattice_lab.study import Study, StudyError, append_records, main

HERE = Path(__file__).resolve().parent
LEDGER, RECORDS = "ledger.jsonl", "heldout.jsonl"
MEASURED = HERE / "records.jsonl"


def _load(name: str):
    """A module of this directory. Other examples have an engine.py too, so not by that name."""
    known = f"surface_parity_{name}"
    if known not in sys.modules:
        spec = importlib.util.spec_from_file_location(known, HERE / f"{name}.py")
        sys.modules[known] = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(sys.modules[known])
    return sys.modules[known]


engine, laws = _load("engine"), _load("laws")

# The torus is left out: its law was tested on larger tori before, and is used here as known.
SURFACES = ("plane", "cylinder", "mobius", "klein", "sphere", "projective", "double-torus")
VERTEX = "triangle-edge+vertex"
BOUNDS = ("one_of", "odd_part", "multiple_of", "divides")
CLAIMS = ("period", "transient", *BOUNDS)


@dataclass(frozen=True)
class Range:
    """Which sheets a test takes. The tests of this module use a smaller one, inside what has
    been measured. On the double torus the widths `measured` and `longest` count twice."""

    measured: int = 16  # sheets up to this many cells a side are known: one side must be above
    last: int = 48  # the largest n x n
    longest: int = 64  # the longest side of a drawn rectangle
    cells: int = 2400  # engine.py is exact up to 2,413 cells
    drawn: int = 40  # rectangles for each lattice and surface
    looked: int = 200  # how many of the shuffled rectangles are looked at to find them
    by_hand: bool = True
    controls: int = 3  # sheets measured before that are computed again, for each


HELD_OUT = Range()

# (lattice, surface, sheets, why they are worth a look)
BY_HAND = [
    ("square", "double-torus", [(40, 3), (56, 3)], "three rows: the door should change nothing"),
    ("square", "double-torus", [(34, 3), (36, 3), (48, 3), (64, 3)], "three rows: it should here"),
    ("square", "double-torus", [(36, 4), (40, 4)], "four rows: 2 or 4 times is all that is said"),
    ("square", "double-torus", [(16, 18), (16, 22)], "halves 8 wide: read off two small sheets"),
    ("square", "double-torus", [(36, 5), (36, 17), (36, 18)], "halves twice an odd number wide"),
    ("square", "double-torus", [(42, 5), (42, 13), (30, 17)], "waves that fit the door"),
    ("hexagon", "double-torus", [(48, 3), (48, 6), (48, 12), (48, 24)], "single, then doubled"),
    ("triangle-edge", "double-torus", [(48, 2), (48, 4), (48, 8), (48, 16)], "doubled at 4 only"),
    (VERTEX, "double-torus", [(36, 6), (40, 10), (48, 12), (16, 18)], "a pattern that only fits"),
    ("square", "projective", [(20, 3), (28, 3), (3, 20), (3, 28)], "half the torus over it"),
    ("square", "projective", [(24, 3), (3, 24), (20, 5)], "next to those, and not half"),
    ("triangle-edge", "projective", [(18, 2), (22, 2), (26, 2)], "half at 2 x 2 and 6 x 2 only"),
    (VERTEX, "projective", [(32, 4), (32, 6), (20, 4), (24, 6)], "the power of 2"),
    (VERTEX, "sphere", [(32, 4), (32, 6), (24, 6), (24, 8)], "the power of 2"),
    ("triangle-edge", "sphere", [(20, 1), (20, 3), (24, 3), (32, 3)], "a torus rolled up askew"),
    ("square", "mobius", [(17, 1), (20, 5), (24, 5), (28, 5)], "half that of its double cover"),
    ("square", "mobius", [(18, 5), (32, 5), (20, 11)], "next to those, and not half"),
    ("square", "klein", [(17, 3), (20, 3), (32, 3)], "three rows: the torus of its own size"),
    ("square", "cylinder", [(17, 2), (20, 2), (17, 5)], "less than the mirrored torus"),
    ("square", "plane", [(18, 2), (2, 18), (20, 4)], "less than the mirrored torus"),
    ("hexagon", "plane", [(31, 4), (31, 6), (31, 8), (31, 10)], "a fit, at the next power of 2"),
    ("hexagon", "cylinder", [(32, 3), (32, 4), (32, 5), (32, 6)], "a fit, at the next power of 2"),
    (VERTEX, "cylinder", [(32, 2), (32, 4), (32, 5), (32, 6)], "a fit, at the next power of 2"),
    (VERTEX, "mobius", [(32, 4), (32, 6), (32, 8), (32, 10)], "a fit, at the next power of 2"),
    ("triangle-edge", "plane", [(31, 3), (31, 5), (31, 6), (23, 5), (23, 6)], "w + 1 = 32 or 24"),
    ("triangle-edge", "cylinder", [(32, 3), (32, 5), (24, 5), (24, 6)], "w = 32 or 24"),
    ("triangle-edge", "mobius", [(32, 4), (32, 6), (24, 4), (24, 6)], "w = 32 or 24"),
    ("hexagon", "plane", [(17, 1), (17, 2), (20, 2)], "one row, two rows"),
    ("hexagon", "cylinder", [(18, 1), (18, 2), (20, 2)], "one row, two rows"),
    ("hexagon", "mobius", [(17, 1), (17, 2), (19, 2), (21, 2)], "one row, two rows"),
    ("triangle-edge", "plane", [(17, 1), (17, 2), (20, 2)], "one row, two rows"),
    ("triangle-edge", "cylinder", [(18, 1), (18, 2), (20, 2)], "one row, two rows"),
    ("triangle-edge", "mobius", [(17, 1), (18, 2), (20, 2), (22, 2)], "one row, two rows"),
    (VERTEX, "plane", [(1, 17), (1, 20)], "one column"),
    (VERTEX, "cylinder", [(18, 1), (20, 1)], "one row: a ring"),
    (VERTEX, "mobius", [(17, 1), (19, 1)], "one row: a ring"),
]


# --- numbers as text ------------------------------------------------------------------------------


def text(n: int) -> str:
    """In decimal, or in hexadecimal past the 4,300 digits that Python will write in decimal (some
    of the numbers that a period is said to divide)."""
    return str(n) if n.bit_length() < 14_000 else hex(n)


def number(written: str) -> int:
    return int(written, 0)


# --- the sheets -----------------------------------------------------------------------------------


def accepts(lattice: str, surface: str, w: int, h: int) -> bool:
    """Whether LatticeLife joins w x h cells into this surface. Its rules on sizes are asked and
    no sheet is built."""
    shape, mode = engine.LATTICES[lattice]
    try:
        validate_surface(shape, w, h, surface, mode)
    except ValueError:
        return False
    return True


def is_new(surface: str, w: int, h: int, r: Range) -> bool:
    """Whether the sheet is past those measured before, and small enough for an exact answer."""
    wide = r.measured * (2 if surface == "double-torus" else 1)
    return (w > wide or h > r.measured) and w * h <= r.cells


def claims_in(said: dict) -> dict:
    """What laws.law says that a measured period and transient can break."""
    return {name: said[name] for name in CLAIMS if name in said}


def rectangles(lattice: str, surface: str, r: Range, but: set) -> dict[tuple[int, int], dict]:
    """`r.drawn` new rectangles and what laws.py says of each. All that fit are shuffled, the first
    `r.looked` are sorted by the reason laws.py gives, and the sheets are taken from each in
    turn."""
    wide = r.longest * (2 if surface == "double-torus" else 1)
    fit = [
        (w, h)
        for w, h in product(range(1, wide + 1), range(1, r.longest + 1))
        if w != h
        and (w, h) not in but
        and is_new(surface, w, h, r)
        and accepts(lattice, surface, w, h)
    ]
    random.Random(f"surface-parity: {lattice} {surface}").shuffle(fit)
    reasons: dict[tuple, list] = {}
    for size in fit[: r.looked]:
        said = laws.law(lattice, surface, *size)
        if claims_in(said):
            reasons.setdefault((said["status"], said["why"]), []).append((size, said))
    in_turn = [pick for turn in zip_longest(*reasons.values()) for pick in turn if pick]
    return dict(in_turn[: r.drawn])


def sheets_of(lattice: str, surface: str, r: Range):
    """(how the sheet was chosen, (w, h), what laws.py says of it) for every sheet of a test."""
    taken = set()
    if r.by_hand:
        for its_lattice, its_surface, sizes, why in BY_HAND:
            if (its_lattice, its_surface) == (lattice, surface):
                for size in sizes:
                    taken.add(size)
                    yield f"by hand: {why}", size, laws.law(lattice, surface, *size)
    for n in range(r.measured + 1, r.last + 1):
        if accepts(lattice, surface, n, n) and is_new(surface, n, n, r):
            yield "n x n", (n, n), laws.law(lattice, surface, n, n)
    for size, said in rectangles(lattice, surface, r, taken).items():
        yield "drawn", size, said


# --- the rivals -----------------------------------------------------------------------------------

OWN, UNFOLDED = "the torus of its own size", "the torus it unfolds to"
APART, TWICE = "its two tori, not joined", "twice its two tori, not joined"


def rivals(lattice: str, surface: str, w: int, h: int) -> dict[str, int]:
    """The periods that someone would name who knew the law of the torus and nothing of the
    surface. A torus that LatticeLife refuses, or too large for the formula, names none."""

    def tori(*sizes: tuple[int, int]) -> int | None:
        if not all(accepts(lattice, "torus", *size) for size in sizes):
            return None
        try:
            return lcm(*(laws.torus(lattice, *size).period for size in sizes))
        except OverflowError:
            return None

    out = {OWN: tori((w, h))}
    if surface == "double-torus":
        left = w // 2 if lattice == "square" else w // 4 * 2
        out[APART] = tori((left, h), (w - left, h))
        out[TWICE] = out[APART] and 2 * out[APART]
    else:
        # Two copies side by side where an edge is joined the other way round, and where it is
        # open the mirror image beyond an empty line.
        across = {"plane": 2 * w + 2, "mobius": 2 * w, "klein": 2 * w, "projective": 2 * w}
        down = 2 * h + 2 if surface in ("plane", "cylinder", "mobius") else 2 * h
        out[UNFOLDED] = tori((across.get(surface, w), h if surface == "klein" else down))
    return {name: period for name, period in out.items() if period}


# --- the registration ----------------------------------------------------------------------------


def holds(claim: str, value, period: int, transient: int | None = None) -> bool:
    """Whether a claim, as registered, is true of this period and transient."""
    if claim == "transient":
        return transient == value
    if claim == "one_of":
        return period in map(number, value)
    value = number(value)
    return {
        "period": period == value,
        "odd_part": period // (period & -period) == value,
        "multiple_of": period % value == 0,
        "divides": value % period == 0,
    }[claim]


def _written(claim: str, value):
    if claim == "transient":
        return value
    return [text(v) for v in value] if claim == "one_of" else text(value)


def controls(lattice: str, surface: str, r: Range) -> dict[str, dict]:
    """The largest sheets measured before, with their periods and transients."""
    wide = r.measured * (2 if surface == "double-torus" else 1)
    known = [
        row
        for row in map(json.loads, MEASURED.read_text().splitlines())
        if (row["lattice"], row["surface"]) == (lattice, surface)
        and row["w"] <= wide
        and row["h"] <= r.measured
    ]
    known.sort(key=lambda row: (row["cells"], row["w"]))
    return {
        f"{row['w']}x{row['h']}": {"period": text(row["period"]), "transient": row["transient"]}
        for row in known[len(known) - r.controls :]
    }


def predictions(r: Range = HELD_OUT) -> list[dict]:
    """One entry for each lattice and surface, sheet by sheet."""
    out = []
    for lattice, surface in product(engine.LATTICES, SURFACES):
        sheets, silent = {}, []
        for chosen, (w, h), said in sheets_of(lattice, surface, r):
            claims = {k: _written(k, v) for k, v in claims_in(said).items()}
            if not claims:
                silent.append(f"{w}x{h}")
                continue
            others = rivals(lattice, surface, w, h)
            sheets[f"{w}x{h}"] = {
                "chosen": chosen,
                "standing": said["status"],
                "why": said["why"],
                "claims": claims,
                "rivals": {name: text(period) for name, period in others.items()},
                "told apart from": [
                    name
                    for name, period in others.items()
                    if not all(holds(k, v, period) for k, v in claims.items() if k != "transient")
                ],
            }
        if sheets:
            out.append(
                {
                    "law": f"laws.py on {lattice} cells joined into: {surface}",
                    "lattice": lattice,
                    "surface": surface,
                    "sheets": sheets,
                    "left out, nothing claimed": silent,
                    "measured before": controls(lattice, surface, r),
                }
            )
    return out


def question(r: Range = HELD_OUT) -> dict:
    return {
        "id": "surface-parity",
        "title": "Do the parity rule's period laws hold on surfaces larger than any computed?",
        "rule": "every cell becomes the parity of its live neighbours, however many it has",
        "laws": "laws.py in this directory, in words in LAWS.md. Each prediction entry holds the "
        "numbers it gives, the standing it claims for them (proved, sketched, fits the data only) "
        "and its reason. The bounds (one_of, odd_part, multiple_of, divides) are claimed as proved "
        "everywhere, also where there is no exact period",
        "computed before": "the period and transient of every sheet LatticeLife accepts up to "
        "16 x 16 cells, up to 32 x 16 on the double torus and only n x n on the hyperbolic "
        "patch, on every lattice and surface "
        "(records.jsonl), and closed hyperbolic surfaces of up to 4,100 cells. No period or "
        "transient of any larger sheet off the torus is known to us. Tori of every size were free "
        "to compute, and were",
        "how the laws came about": "two theorists derived predictions on paper before they had "
        "seen any measurement off the torus but some of n x n Klein bottles of squares "
        "(predictions/a, predictions/b). They were scored on the sheets above "
        "(scores.json), and the laws were corrected and extended there with the data in view, "
        "above all those of the double torus. So agreement on those sheets is no test, and none of "
        "them is counted here",
        "also seen": "births.py ran the rule for 60 generations on sheets of 24 x 7, 20 x 6 and "
        "40 x 13 cells to count births modulo 2, with no period worked out. laws.py was compared "
        "with the two theorists' formulas on larger sizes: paper with paper",
        "sheets": "every accepted n x n with 17 <= n <= 48; a fixed number of rectangles for each "
        "lattice and surface, drawn by a seeded generator and shared among the reasons laws.py "
        "gives; and sheets chosen by hand where LAWS.md expects an exception or has only a fit. "
        "Each has a side above 16 (double torus: a width above 32 or a height above 16) and at "
        "most 2,400 cells",
        "range": asdict(r),
        "chosen by hand": [
            {"lattice": lattice, "surface": surface, "sheets": [f"{w}x{h}" for w, h in s], "why": y}
            for lattice, surface, s, y in (BY_HAND if r.by_hand else [])
        ],
        "not tested": "the torus (its law was tested on tori before, and is used here); the "
        "hyperbolic patch above three cells and the closed hyperbolic surfaces, about which "
        "laws.py claims nothing; the transient but on squares; sheets of which laws.py says "
        "nothing, or whose numbers are too large for it to work out",
        "rivals": f"'{OWN}' says that joining the sides differently changes nothing. '{UNFOLDED}' "
        "says that the period is that of the torus made of copies of the sheet, an open edge "
        f"counting as a mirror. '{APART}' says that the double torus's door changes nothing, "
        f"'{TWICE}' that it always doubles the period. A rival is told apart from the law on a "
        "sheet where its number breaks a claim. Where it is told apart nowhere, this test cannot "
        "choose between the two: they agree, or too little is claimed",
        "pass rule": "a law is one claim about one lattice on one surface, with its standing and "
        "its reason. A single sheet that breaks it refutes it. The sheets where it holds are "
        "counted but never set against a failure. It has held only if it holds on every "
        "registered sheet and every one of them was computed exactly; otherwise it is not "
        "settled. A lattice and surface hold only if all their laws do, and the study says 'every "
        "law held' only if all of them do. When a proved law fails, its proof or this code is "
        "wrong; when a sketch or a fit fails, the bounds beside it are judged on their own",
        "method": "engine.py: the exact minimal polynomial of the 0/1 matrix built from "
        "LatticeLife's adjacency array, its factors and the order of x modulo each. It uses none "
        "of the laws. Before the first new sheet, the largest sheets measured before are computed "
        "again, and the run stops if one differs",
        "sha256": {
            name: hashlib.sha256((HERE / name).read_bytes()).hexdigest()
            for name in ("study.py", "laws.py", "LAWS.md", "engine.py", "two_power_primes.json")
        },
    }


# --- the run -------------------------------------------------------------------------------------


def compute(lattice: str, surface: str, w: int, h: int) -> dict:
    """The record of one sheet. The table lists the minimal polynomial's factors other than x:
    degree, multiplicity, order of x, how many such."""
    found = engine.on_surface(lattice, surface, w, h)
    return {
        "lattice": lattice,
        "surface": surface,
        "w": w,
        "h": h,
        "cells": found.cells,
        "transient": found.transient,
        "period": text(found.period),
        "exact": found.exact,
        "dies": found.dies,
        "table": [[d, times, text(order), count] for d, times, order, count in found.table()],
    }


def rerun(record: dict) -> dict:
    return compute(*_key(record))


def _key(record: dict) -> tuple[str, str, int, int]:
    return record["lattice"], record["surface"], record["w"], record["h"]


def _sizes(body: dict, part: str) -> dict[tuple[str, str, int, int], dict]:
    """A prediction entry's sheets, or the ones measured before, by lattice, surface, w and h."""
    return {
        (body["lattice"], body["surface"], *map(int, size.split("x"))): entry
        for size, entry in body[part].items()
    }


def execute(path: Path, workers: int) -> None:
    """Every registered sheet that `path` does not hold yet, the known ones first. In this process
    alone, whatever `workers` says: it is a matter of minutes."""
    entries = Ledger(path.parent / LEDGER).entries
    registered = [e["body"] for e in entries if e["kind"] == "prediction"]
    known, new = {}, {}
    for body in registered:
        known |= _sizes(body, "measured before")
        new |= _sizes(body, "sheets")
    done = set()
    if path.exists():
        done = {_key(json.loads(line)) for line in path.read_text().splitlines()}
    for sheet, before in known.items():
        if sheet in done:
            continue
        record = compute(*sheet)
        if any(record[name] != before[name] for name in before):
            raise StudyError(f"{sheet} was measured as {before} and now comes out as {record}")
        append_records(path, [record])
    left = sorted((sheet for sheet in new if sheet not in done), key=lambda s: s[2] * s[3])
    for i, sheet in enumerate(left, 1):
        append_records(path, [compute(*sheet)])
        if i % 100 == 0 or i == len(left):
            print(f"{i} of {len(left)} sheets", file=sys.stderr, flush=True)


# --- the verdict ---------------------------------------------------------------------------------


def _verdict(failed, unsettled) -> str:
    return "refuted" if failed else "not settled" if unsettled else "held"


def _judge(body: dict, found: dict) -> dict:
    """One lattice and surface: every law about it by itself."""
    told: dict[tuple, dict] = {}
    against = {}
    for sheet, said in _sizes(body, "sheets").items():
        size, record = f"{sheet[2]}x{sheet[3]}", found.get(sheet)
        settled = record is not None and record["exact"]
        for claim, value in said["claims"].items():
            # The bounds are claimed as proved whatever the standing of the period beside them.
            law = (
                (claim, "proved", "") if claim in BOUNDS else (claim, said["standing"], said["why"])
            )
            tally = told.setdefault(law, {"held": 0, "failed": [], "not settled": []})
            if not settled:
                tally["not settled"].append(size)
            elif holds(claim, value, number(record["period"]), record["transient"]):
                tally["held"] += 1
            else:
                measured = record["transient" if claim == "transient" else "period"]
                tally["failed"].append({"sheet": size, "claimed": value, "measured": measured})
        for rival, period in said["rivals"].items():
            count = against.setdefault(rival, Counter(sheets=0, told_apart=0, rival_right_there=0))
            count["sheets"] += 1
            if rival in said["told apart from"]:
                count["told_apart"] += 1
                count["rival_right_there"] += settled and record["period"] == period
    its_laws = [
        {
            "claim": claim,
            "standing": standing,
            "why": why,
            "verdict": _verdict(tally["failed"], tally["not settled"]),
            **tally,
        }
        for (claim, standing, why), tally in told.items()
    ]
    return {
        "verdict": _verdict(
            any(law["failed"] for law in its_laws), any(law["not settled"] for law in its_laws)
        ),
        "sheets": len(body["sheets"]),
        "laws": its_laws,
        "rivals": against,
    }


def decide(rows: list[dict], registered: list[dict]) -> dict:
    """Held, refuted or not settled for each law and for each lattice and surface, every failure
    with its numbers. One failure refutes; a sheet missing or not exact settles nothing."""
    found = {_key(row): row for row in rows}
    judged, changed = {}, []
    for body in registered:
        judged[f"{body['lattice']} {body['surface']}"] = _judge(body, found)
        for sheet, before in _sizes(body, "measured before").items():
            record = found.get(sheet)
            if record is None or any(record[name] != before[name] for name in before):
                changed.append(" ".join(map(str, sheet)))
    refuted = [
        {"where": where, **{k: law[k] for k in ("claim", "standing", "why", "held", "failed")}}
        for where, pair in judged.items()
        for law in pair["laws"]
        if law["failed"]
    ]
    unsettled = [where for where, pair in judged.items() if pair["verdict"] == "not settled"]
    if changed:
        verdict = "no test: sheets measured before are missing or no longer come out the same"
    elif refuted:
        verdict = "refuted"
    else:
        verdict = "not settled" if unsettled or not judged else "every law held"
    return {
        "verdict": verdict,
        "refuted laws": refuted,
        "refuted at": [where for where, pair in judged.items() if pair["verdict"] == "refuted"],
        "not settled at": unsettled,
        "measured before and changed": changed,
        "lattices and surfaces": judged,
    }


def study(directory: Path = HERE, r: Range = HELD_OUT) -> Study:
    return Study(
        directory=directory,
        question=lambda: question(r),
        predictions=lambda: predictions(r),
        execute=execute,
        decide=decide,
        records=RECORDS,
        ledger=LEDGER,
        rerun=rerun,
    )


STUDY = study()

if __name__ == "__main__":
    main(STUDY)
