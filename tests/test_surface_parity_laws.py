"""The period laws (examples/surface-parity/laws.py) against every measured sheet: no claim is
broken, and no surface has quietly lost its claims. Then the tori they name, and the births law."""

import importlib.util
import json
import sys
from collections import Counter
from pathlib import Path

import numpy as np
import pytest

STUDY = Path(__file__).resolve().parent.parent / "examples" / "surface-parity"


def _load(name: str, path: Path):
    if name not in sys.modules:
        spec = importlib.util.spec_from_file_location(name, path)
        sys.modules[name] = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(sys.modules[name])
    return sys.modules[name]


engine = _load("surface_parity_engine", STUDY / "engine.py")
laws = _load("surface_parity_laws", STUDY / "laws.py")
RECORDS = [json.loads(line) for line in (STUDY / "records.jsonl").open()]
VERTEX = "triangle-edge+vertex"

# How many measured sheets have an exact period claimed, of how many.
EXACT = {
    ("square", "torus"): (196, 196),
    ("square", "plane"): (256, 256),
    ("square", "cylinder"): (224, 224),
    ("square", "mobius"): (224, 224),
    ("square", "klein"): (196, 196),
    ("square", "sphere"): (105, 105),
    ("square", "projective"): (196, 196),
    ("square", "double-torus"): (178, 350),
    ("hexagon", "torus"): (98, 98),
    ("hexagon", "plane"): (67, 256),
    ("hexagon", "cylinder"): (56, 112),
    ("hexagon", "mobius"): (14, 112),
    ("hexagon", "klein"): (196, 196),
    ("hexagon", "double-torus"): (98, 182),
    ("triangle-edge", "torus"): (56, 56),
    ("triangle-edge", "plane"): (130, 256),
    ("triangle-edge", "cylinder"): (84, 112),
    ("triangle-edge", "mobius"): (64, 120),
    ("triangle-edge", "klein"): (64, 64),
    ("triangle-edge", "sphere"): (64, 64),
    ("triangle-edge", "projective"): (64, 64),
    ("triangle-edge", "double-torus"): (56, 104),
    (VERTEX, "torus"): (42, 42),
    (VERTEX, "plane"): (17, 256),
    (VERTEX, "cylinder"): (36, 96),
    (VERTEX, "mobius"): (20, 96),
    (VERTEX, "klein"): (42, 42),
    (VERTEX, "sphere"): (16, 45),
    (VERTEX, "projective"): (14, 42),
    (VERTEX, "double-torus"): (35, 63),
}
# How many of them have which standing.
STANDING = {"proved": 2690, "sketched": 6, "fits the data only": 216, "no law": 1420}


def broken(said, period, transient):
    """The claims in `said` that a sheet with this period and transient breaks."""
    holds = {
        "period": lambda v: v == period,
        "one_of": lambda v: period in v,
        "multiple_of": lambda v: period % v == 0,
        "divides": lambda v: v % period == 0,
        "odd_part": lambda v: v == period // (period & -period),
        "transient": lambda v: v == transient,
    }
    return [name for name, check in holds.items() if name in said and not check(said[name])]


def test_no_measured_sheet_breaks_a_claim():
    exact, sheets, standing, wrong = Counter(), Counter(), Counter(), []
    for r in RECORDS:
        size = r["lattice"], r["surface"], r["w"], r["h"]
        said = laws.law(*size)
        standing[said["status"]] += 1
        assert ("period" in said) == (said["status"] != "no law")
        if "same_period_as_torus" in said:
            assert laws.torus(size[0], *said["same_period_as_torus"]).period == r["period"]
        sheets[size[:2]] += 1
        exact[size[:2]] += "period" in said
        if failed := broken(said, r["period"], r["transient"]):
            wrong.append((*size, failed))
    assert wrong == []
    flat = {key: (exact[key], n) for key, n in sheets.items() if "hyperbolic" not in key[1]}
    assert flat == EXACT
    assert standing == STANDING


def test_a_wrong_claim_would_be_caught():
    said = laws.law("square", "sphere", 12, 8)
    assert broken(said, 2 * said["period"], 0) == ["period", "one_of"]


@pytest.mark.parametrize(
    "lattice, surface, w, h, period",
    [  # what the paper predictions got wrong
        ("square", "double-torus", 8, 3, 4),
        ("square", "double-torus", 32, 3, 4),
        ("hexagon", "double-torus", 12, 3, 2),
        ("triangle-edge", "projective", 6, 2, 2),
    ],
)
def test_the_mended_failures(lattice, surface, w, h, period):
    assert laws.law(lattice, surface, w, h)["period"] == period


@pytest.mark.parametrize(
    "lattice, w, h",
    [("square", 17, 24), ("square", 33, 20), ("hexagon", 26, 9), ("hexagon", 20, 18)]
    + [("triangle-edge", 34, 6), ("triangle-edge", 18, 20), (VERTEX, 22, 18), (VERTEX, 40, 6)],
)
def test_tori_beyond_the_measured_sizes(lattice, w, h):
    assert laws.law(lattice, "torus", w, h)["period"] == engine.torus(lattice, w, h).period


@pytest.mark.parametrize("lattice", engine.LATTICES)
@pytest.mark.parametrize("cells", [1, 2, 3])
def test_the_smallest_hyperbolic_patches(lattice, cells):
    found = engine.on_surface(lattice, "hyperbolic", cells, 1)
    said = laws.law(lattice, "hyperbolic", cells, 1)
    assert (said["period"], said["transient"]) == (found.period, found.transient)


def test_what_cannot_be_or_is_too_large():
    with pytest.raises(ValueError, match="hexagons"):
        laws.law("hexagon", "sphere", 8, 4)
    klein, sphere = (laws.law("square", s, 94, 59) for s in ("klein", "sphere"))
    assert "too large" in klein["why"] and "too large" in sphere["why"]
    assert klein["same_period_as_torus"] == (188, 59) and "period" not in klein


@pytest.mark.parametrize("lattice", engine.LATTICES)
@pytest.mark.parametrize("surface", ["torus", "plane", "cylinder", "klein", "sphere", "hyperbolic"])
def test_births_are_the_live_cells_with_an_odd_count_modulo_2(lattice, surface):
    if (lattice, surface) == ("hexagon", "sphere"):
        return
    adjacency = engine.neighbours(lattice, surface, 12, 6)
    joined = adjacency >= 0
    live = np.random.default_rng(3).random((20, len(adjacency))) < 0.5
    after = (live[:, adjacency] & joined).sum(axis=2) % 2 == 1
    births = (after & ~live).sum(axis=1)
    assert (births % 2 == (live & (joined.sum(axis=1) % 2 == 1)).sum(axis=1) % 2).all()
