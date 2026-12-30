"""Replay the archived measurements and their marks without renting hardware."""

import hashlib
import json
import shutil
import subprocess
import sys
from pathlib import Path

import pytest

EXAMPLES = Path(__file__).resolve().parents[1] / "examples"
HERE = EXAMPLES / "qec-efficiency"


def test_original_predictions_and_marks(tmp_path):
    """Repeat the seven scoring runs without overwriting the original annotations."""
    loop = HERE / "loop" / "loop.py"
    registrations = (loop.parent / "registrations.log").read_text().splitlines()
    assert len(registrations) == 7
    studies = set()

    def marks(text):
        return [
            line
            for line in text.split("## Looks")[0].splitlines()
            if line.startswith(("predictions:", "### ", "status:", "value:"))
        ]

    for entry in registrations:
        _, study, filename, algorithm, digest = entry.split()
        assert algorithm == "sha256"
        assert hashlib.sha256((HERE / filename).read_bytes()).hexdigest() == digest
        saved = (HERE / f"{study}-results.md").read_text()
        output = saved.split("outputs: ", 1)[1].splitlines()[0]
        copy = shutil.copy(HERE / filename, tmp_path)
        subprocess.run([sys.executable, loop, "mark", copy, HERE / output], check=True)
        assert marks((tmp_path / f"{study}-results.md").read_text()) == marks(saved)
        studies.add(study)

    assert {f"{s}-results.md" for s in studies} == {p.name for p in HERE.glob("*-results.md")}
    board = subprocess.check_output([sys.executable, loop, "board"], text=True)
    assert board.split("\n\n", 1)[1].strip() in (HERE / "README.md").read_text()


@pytest.mark.parametrize(
    "script, report",
    [
        ("run_simple", "simple-results"),
        ("run_followup", "followup-results"),
        ("run_circuit", "circuit-results"),
        ("run_orders", "orders-results"),
        ("run_rule", "rule-results"),
        ("frontier", "frontier"),
        ("hook_filter", "hook-filter"),
        ("summary", "summary"),
    ],
)
def test_tables_from_saved_measurements(script, report, tmp_path):
    pytest.importorskip("ldpc")
    pytest.importorskip("pymatching")
    # Resume-capable scripts can append missing points. Run them on a disposable copy.
    run = tmp_path / "qec-efficiency"
    run.mkdir()
    for pattern in ("*.py", "*.json", "*.jsonl"):
        for file in HERE.glob(pattern):
            shutil.copy(file, run)
    for path in (
        "surface-codes/codes.json",
        "surface-codes/codes.py",
        "surface-two-block/twoblock.py",
        "surface-two-block/settled.jsonl",
        "qec-bb/bb.py",
        "qec-bb/codes.json",
        "qec-census-4/dashboards/data/frontier.json",
    ):
        (tmp_path / path).parent.mkdir(parents=True, exist_ok=True)
        shutil.copy(EXAMPLES / path, tmp_path / path)
    output = subprocess.check_output([sys.executable, run / f"{script}.py"], text=True, timeout=60)
    assert output == (HERE / f"{report}.txt").read_text()
    for file in run.glob("*-rates.jsonl"):
        assert file.read_bytes() == (HERE / file.name).read_bytes()


def test_two_block_census():
    """Check the published score ceilings, including the unsettled 336-qubit case."""
    source = EXAMPLES / "surface-two-block"

    def rows(name):
        return [json.loads(line) for line in (source / name).read_text().splitlines()]

    def key(row):
        return row["group"], tuple(row["a"]), tuple(row["b"])

    codes = {key(r): r for r in rows("codes.jsonl")}
    assert len(codes) == 4249
    assert sum(r["k"] > 0 for r in codes.values()) == 3875
    for r in rows("settled.jsonl"):
        assert codes[key(r)]["k"] == r["k"]
        codes[key(r)] = r

    # Two exceptional high-k entries were treated by hand in the study.
    assert sorted(r["k"] for r in codes.values() if r["k"] and "Z" not in r) == [152, 176]
    # T4 failed. Every one of the 51 high-k codes here has distance at most four.
    high_k = [r for r in codes.values() if r["n"] == 240 and r["k"] > 16]
    assert len(high_k) == 51
    assert all(min(r["Z"]["upper"], r["X"]["upper"]) <= 4 for r in high_k)
    for n, exact, ceiling in [(144, 4, 4), (240, 4.3, 4.3), (336, 5.8, 9.5), (384, 9.3, 9.3)]:
        rows_at_size = [r for r in codes.values() if r["n"] == n and "Z" in r]
        for field, expected in [("d", exact), ("upper", ceiling)]:
            scores = [
                r["k"] * min(r["Z"][field], r["X"][field]) ** 2 / n
                for r in rows_at_size
                if r["Z"][field] and r["X"][field]
            ]
            assert round(max(scores), 1) == expected
