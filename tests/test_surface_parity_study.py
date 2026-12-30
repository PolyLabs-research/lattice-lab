"""The registered test of the surface period laws (examples/surface-parity/study.py), tried out on
sheets that were measured before the laws were written: the whole procedure, a wrong law that it
has to catch, and that registering computes nothing about any surface.

No test here computes a period on a sheet kept for the real run."""

import dataclasses
import importlib.util
import json
import subprocess
import sys
from pathlib import Path

import pytest
from latticelife.core import surfaces

from lattice_lab import cli
from lattice_lab.ledger import Ledger, canonical, check_order
from lattice_lab.study import StudyError, register, run

HERE = Path(__file__).resolve().parent.parent / "examples" / "surface-parity"


def _load(name: str, path: Path):
    if name not in sys.modules:
        spec = importlib.util.spec_from_file_location(name, path)
        sys.modules[name] = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(sys.modules[name])
    return sys.modules[name]


S = _load("surface_parity_study", HERE / "study.py")
KNOWN = {
    (r["lattice"], r["surface"], r["w"], r["h"]): r
    for r in map(json.loads, (HERE / "records.jsonl").read_text().splitlines())
}
# Sheets of up to 16 cells a side (32 wide on the double torus) in the place of the larger ones,
# as if only those of up to 8 had been measured.
SMALL = S.Range(measured=8, last=16, longest=16, drawn=12, looked=60, by_hand=False, controls=2)


def _registered(directory: Path, r=SMALL):
    """A study in a repository of its own, registered and committed."""

    def git(*args):
        who = ["-c", "user.name=t", "-c", "user.email=t@t"]
        subprocess.run(["git", "-C", directory, *who, *args], check=True, capture_output=True)

    study = S.study(directory, r)
    git("init", "-q")
    register(study)
    git("add", S.LEDGER)
    git("commit", "-q", "-m", "register")
    return study


def _rows(study) -> list[dict]:
    return [json.loads(line) for line in study.records_path.read_text().splitlines()]


def _predictions(study) -> list[dict]:
    entries = Ledger(study.ledger_path).entries
    return [e["body"] for e in entries if e["kind"] == "prediction"]


@pytest.fixture(scope="module")
def small(tmp_path_factory):
    study = _registered(tmp_path_factory.mktemp("small"))
    verdict = run(study)
    return study, verdict


# --- the whole procedure, on known sheets ---------------------------------------------------------


def test_the_laws_hold_where_they_are_known_to(small, capsys):
    study, verdict = small
    assert verdict["verdict"] == "every law held"
    assert not verdict["refuted laws"] and not verdict["not settled at"]
    assert not verdict["measured before and changed"]
    judged = verdict["lattices and surfaces"]
    assert len(judged) == 26 and {pair["verdict"] for pair in judged.values()} == {"held"}
    for body in _predictions(study):
        pair = judged[f"{body['lattice']} {body['surface']}"]
        claims = sum(len(said["claims"]) for said in body["sheets"].values())
        assert claims == sum(law["held"] for law in pair["laws"]) > 0

    ledger = Ledger(study.ledger_path)
    assert ledger.verify() == [] and check_order(ledger, study.directory) == []
    (study.directory / "study.py").write_text(  # which verify imports for its `rerun`
        "from pathlib import Path\nfrom surface_parity_study import study\n"
        "STUDY = study(Path(__file__).parent)  # rerun\n"
    )
    assert cli.main(["verify", "--lab", str(study.directory), "--rerun", "20"]) == 0
    assert json.loads(capsys.readouterr().out)["reruns"] == {
        "checked": 20,
        "identical": 20,
        "different": [],
    }


def test_the_small_run_stayed_on_measured_sheets(small):
    rows = _rows(small[0])
    assert len({S._key(row) for row in rows}) == len(rows) > 300
    for row in rows:
        before = KNOWN[S._key(row)]
        assert (S.number(row["period"]), row["transient"]) == (
            before["period"],
            before["transient"],
        )
        assert row["exact"] and row["dies"] == before["dies"]


def test_some_sheets_tell_the_law_from_each_rival(small):
    """And there the measured period is the law's. On the Klein bottle the rival that unfolds it is
    the law itself, but for the squares three high."""
    judged = small[1]["lattices and surfaces"]
    told_apart = dict.fromkeys((S.OWN, S.UNFOLDED, S.APART, S.TWICE), 0)
    for pair in judged.values():
        for rival, count in pair["rivals"].items():
            assert 0 == count["rival_right_there"] <= count["told_apart"] <= count["sheets"]
            told_apart[rival] += count["told_apart"]
    assert min(told_apart.values()) >= 10
    assert judged["hexagon klein"]["rivals"][S.UNFOLDED]["told_apart"] == 0


# --- wrong laws, missing sheets, a changed engine -------------------------------------------------


def test_a_planted_wrong_law_is_refuted(tmp_path, monkeypatch):
    """The law here says that a Klein bottle of squares has the period of the torus of its own
    size, which is true of some sheets and false of others."""
    honest = S.laws.law

    def planted(lattice, surface, w, h):
        if (lattice, surface) != ("square", "klein"):
            return honest(lattice, surface, w, h)
        return {"period": S.laws.torus(lattice, w, h).period, "status": "proved", "why": "planted"}

    monkeypatch.setattr(S.laws, "law", planted)
    monkeypatch.setattr(S, "SURFACES", ("klein", "sphere"))
    verdict = run(_registered(tmp_path))
    assert verdict["verdict"] == "refuted" and verdict["refuted at"] == ["square klein"]
    (law,) = verdict["refuted laws"]
    assert (law["where"], law["claim"], law["why"]) == ("square klein", "period", "planted")
    assert law["held"] > 0 and len(law["failed"]) > 0
    for failure in law["failed"]:
        w, h = map(int, failure["sheet"].split("x"))
        assert S.number(failure["measured"]) == KNOWN["square", "klein", w, h]["period"]
        assert S.number(failure["claimed"]) == KNOWN["square", "torus", w, h]["period"]
        assert failure["measured"] != failure["claimed"]
    others = {k: v["verdict"] for k, v in verdict["lattices and surfaces"].items()}
    assert others.pop("square klein") == "refuted" and set(others.values()) == {"held"}


@pytest.mark.parametrize("claim", ["period", "transient"])
def test_one_failure_refutes_whatever_else_holds(small, claim):
    study, _ = small
    rows, bodies = _rows(study), _predictions(study)
    sheet = ("square", "plane", 9, 9)
    row = next(row for row in rows if S._key(row) == sheet)
    row[claim] = row[claim] + 1 if claim == "transient" else S.text(3 * S.number(row[claim]))
    verdict = S.decide(rows, bodies)
    assert verdict["verdict"] == "refuted" and verdict["refuted at"] == ["square plane"]
    (law,) = verdict["refuted laws"]
    assert law["claim"] == claim and [f["sheet"] for f in law["failed"]] == ["9x9"]
    assert law["held"] >= 10  # and they do not help
    judged = verdict["lattices and surfaces"]["square plane"]
    assert {law["claim"]: law["verdict"] for law in judged["laws"]} == {
        "period": "held",
        "transient": "held",
    } | {claim: "refuted"}


def test_a_proved_bound_is_judged_apart_from_the_guess_beside_it(small):
    """An edge+vertex sphere's power of 2 is a fit and its odd part is proved. Doubling the period
    breaks the first and not the second."""
    study, _ = small
    rows, bodies = _rows(study), _predictions(study)
    where = {"lattice": S.VERTEX, "surface": "sphere"}
    body = next(b for b in bodies if where.items() <= b.items())
    fits = [size for size, said in body["sheets"].items() if "fits" in said["standing"]]
    for row in rows:
        if where.items() <= row.items() and f"{row['w']}x{row['h']}" in fits:
            row["period"] = S.text(2 * S.number(row["period"]))
    verdict = S.decide(rows, bodies)
    assert [(law["claim"], law["standing"]) for law in verdict["refuted laws"]] == [
        ("period", "fits the data only")
    ]
    judged = verdict["lattices and surfaces"][f"{S.VERTEX} sphere"]["laws"]
    bounds = {law["claim"]: law["verdict"] for law in judged if law["claim"] in S.BOUNDS}
    assert bounds == {"one_of": "held", "odd_part": "held"}


def test_what_is_missing_or_not_exact_settles_nothing(small):
    study, _ = small
    rows, bodies = _rows(study), _predictions(study)
    missing = ("square", "plane", 9, 9)
    without = [row for row in rows if S._key(row) != missing]
    blurred = [row | {"exact": S._key(row) != missing} for row in rows]
    for some in (without, blurred):
        verdict = S.decide(some, bodies)
        assert verdict["verdict"] == "not settled"
        assert verdict["not settled at"] == ["square plane"] and not verdict["refuted laws"]
    # A failure elsewhere is still a failure.
    wrong = [r | {"period": "5"} if S._key(r) == ("square", "klein", 9, 9) else r for r in without]
    verdict = S.decide(wrong, bodies)
    assert verdict["verdict"] == "refuted" and verdict["refuted at"] == ["square klein"]
    assert S.decide([], bodies)["verdict"].startswith("no test")


def test_a_run_goes_on_where_it_stopped(small, tmp_path):
    study, _ = small
    (tmp_path / S.LEDGER).write_text(study.ledger_path.read_text())
    lines = study.records_path.read_text().splitlines(keepends=True)
    part = tmp_path / S.RECORDS
    part.write_text("".join(lines[:-7]))
    S.execute(part, 1)
    assert part.read_text() == "".join(lines)
    S.execute(part, 1)
    assert part.read_text() == "".join(lines)


def test_the_run_stops_when_a_known_sheet_comes_out_different(small, tmp_path, monkeypatch):
    study, _ = small
    (tmp_path / S.LEDGER).write_text(study.ledger_path.read_text())
    honest = S.engine.on_surface

    def broken(*sheet):
        found = honest(*sheet)
        return dataclasses.replace(found, period=2 * found.period)

    monkeypatch.setattr(S.engine, "on_surface", broken)
    with pytest.raises(StudyError, match="was measured as"):
        S.execute(tmp_path / S.RECORDS, 1)
    assert not (tmp_path / S.RECORDS).exists()  # it had not come to a new sheet
    known = S._sizes(_predictions(study)[0], "measured before")
    rows = [r | {"transient": 99} if S._key(r) in known else r for r in _rows(study)]
    verdict = S.decide(rows, _predictions(study))
    assert verdict["verdict"].startswith("no test")
    assert len(verdict["measured before and changed"]) == SMALL.controls


# --- the real registration ------------------------------------------------------------------------


@pytest.fixture
def nothing_runs(monkeypatch):
    """Joining a sheet and every step of the engine are made to fail."""

    def refused(*args, **kwargs):
        raise AssertionError("something was computed about a sheet")

    for name in ("whole", "on_surface", "torus", "neighbours", "minimal_polynomial", "_Map"):
        monkeypatch.setattr(S.engine, name, refused)
    for name in ("surface_adjacency", "_joined_adjacency", "join", "_join_sheet", "touching"):
        monkeypatch.setattr(surfaces, name, refused)
    monkeypatch.setattr(S.engine, "surface_adjacency", refused)


def test_registering_computes_nothing_and_takes_new_sheets_only(nothing_runs, monkeypatch):
    """The real one, but with fewer rectangles and without the three largest squares: the whole
    takes some two minutes."""
    monkeypatch.delitem(sys.modules, "surface_parity_study")
    fresh = _load("surface_parity_study", HERE / "study.py")  # so that the import is seen too
    assert fresh.engine is S.engine and fresh.LEDGER == "ledger.jsonl"
    r = dataclasses.replace(fresh.HELD_OUT, last=45, drawn=2, looked=5)
    assert json.loads(canonical(fresh.STUDY.question()))["range"]["measured"] == 16
    bodies = fresh.predictions(r)
    assert len(bodies) == 26
    kinds = set()
    for body in bodies:
        lattice, surface = body["lattice"], body["surface"]
        sheets = fresh._sizes(body, "sheets")
        assert not sheets.keys() & KNOWN.keys()
        assert fresh._sizes(body, "measured before").keys() <= KNOWN.keys()
        for (_, _, w, h), said in sheets.items():
            assert w * h <= 2400 and (h > 16 or w > (32 if surface == "double-torus" else 16))
            assert fresh.accepts(lattice, surface, w, h) and said["claims"]
            kinds.add(said["chosen"].split(":")[0])
        squares = {f"{n}x{n}" for n in range(17, 46) if fresh.accepts(lattice, surface, n, n)}
        assert squares <= body["sheets"].keys() | set(body["left out, nothing claimed"])
        drawn = [size for size, said in body["sheets"].items() if said["chosen"] == "drawn"]
        assert 1 <= len(drawn) <= r.drawn
    assert kinds == {"by hand", "n x n", "drawn"}


def test_the_sheets_chosen_by_hand_can_be_joined_and_have_a_claim():
    for lattice, surface, sizes, _ in S.BY_HAND:
        for size in sizes:
            assert S.accepts(lattice, surface, *size) and S.is_new(surface, *size, S.HELD_OUT)
            assert S.claims_in(S.laws.law(lattice, surface, *size))


def test_the_rule_on_sizes_is_latticelifes(small):
    """`accepts` asks for the rule alone. Every sheet it lets through could be joined."""
    for lattice in S.engine.LATTICES:
        for surface in (*S.SURFACES, "torus"):
            wide = 24 if surface == "double-torus" else 12
            accepted = {
                (lattice, surface, w, h)
                for w in range(1, wide + 1)
                for h in range(1, 13)
                if S.accepts(lattice, surface, w, h)
            }
            measured = {k for k in KNOWN if k[:2] == (lattice, surface) and k[2] <= wide}
            assert accepted == {k for k in measured if k[3] <= 12}


# --- parts ----------------------------------------------------------------------------------------


@pytest.mark.parametrize(
    "claim, value, held, broken",
    [
        ("period", "12", 12, 24),
        ("one_of", ["12", "24"], 24, 48),
        ("odd_part", "3", 48, 9),
        ("multiple_of", "6", 30, 15),
        ("divides", "60", 20, 40),
    ],
)
def test_what_breaks_a_claim(claim, value, held, broken):
    assert S.holds(claim, value, held) and not S.holds(claim, value, broken)


def test_the_transient_is_a_claim_of_its_own():
    assert S.holds("transient", 4, 1, 4) and not S.holds("transient", 4, 1, 5)


def test_large_numbers_survive_being_written():
    """Python refuses to write more than 4,300 digits in decimal."""
    for n in (1, 12, 2**64 - 1, 2**13_999 - 1, 2**14_000, 3**20_000):
        assert S.number(json.loads(json.dumps(S.text(n)))) == n


def test_the_rivals_are_the_tori_they_say():
    square = {size: S.laws.torus("square", *size).period for size in ((12, 8), (12, 16), (6, 8))}
    assert S.rivals("square", "sphere", 12, 8) == {
        S.OWN: square[12, 8],
        S.UNFOLDED: square[12, 16],
    }
    assert S.rivals("square", "double-torus", 12, 8) == {
        S.OWN: square[12, 8],
        S.APART: square[6, 8],
        S.TWICE: 2 * square[6, 8],
    }
    assert S.rivals("hexagon", "klein", 7, 8).keys() == {S.UNFOLDED}  # no torus is 7 wide
