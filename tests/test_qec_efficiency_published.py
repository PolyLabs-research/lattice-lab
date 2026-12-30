"""The published numbers the efficiency simulators are checked against
(examples/qec-efficiency/published.json, explained in VALIDATION.md) agree with each other.

Nothing here simulates anything. A wrong target would make a right simulator look wrong, so these
tests look for slips in copying: a rate that does not match its own count of failures, a fitted
curve that misses the points it was fitted to. They are skipped where the simulation libraries are
missing, with the rest of this directory's tests, since the numbers are of use only there.
"""

import json
import math
from pathlib import Path

import pytest

pytest.importorskip("stim")
pytest.importorskip("ldpc")
pytest.importorskip("pymatching")

ROOT = Path(__file__).resolve().parent.parent
PUBLISHED = ROOT / "examples" / "qec-efficiency" / "published.json"

# Three rows of the source's own tables do not agree with themselves, and are copied as printed.
# Each is listed with failures / shots divided by the printed rate. The first rate is 11% above
# its count. The other two are out by ten: one has ten times the shots of the row beside it (same
# code, same noise), the other a rate ten times what its count gives.
KNOWN_SLIPS_IN_THE_SOURCE = {
    ("circuit", "72-12-6", 0.001): 0.889,
    ("combination_sweep_order_10", "288-12-18", 0.02): 0.1,
    ("combination_sweep_order_10_scaling_0.625_not_plotted", "144-12-12", 0.01): 0.1,
}


@pytest.fixture(scope="module")
def published():
    return json.loads(PUBLISHED.read_text())


def fitted_rate(code, p):
    """The paper's fitted curve: p^(d_circ / 2) exp(c0 + c1 p + c2 p^2)."""
    exponent = code["c0"] + code["c1"] * p + code["c2"] * p * p
    return p ** (code["d_circ_at_most"] / 2) * math.exp(exponent)


def test_the_fitted_curves_pass_near_the_points_and_the_table(published):
    # the paper gives its points error bars of about a tenth; its fit strays further at the ends
    block = published["bicycle_circuit_noise"]
    assert [c["name"] for c in block["codes"]] == [
        "72-12-6", "90-8-10", "108-8-10", "144-12-12", "288-12-18"]
    for code in block["codes"]:
        for p, rate in block["measured_points"][code["name"]]:
            assert 1 / 1.5 < fitted_rate(code, p) / rate < 1.5, (code["name"], p)
        for p, key in ((1e-3, "rate_at_1e-3"), (1e-4, "rate_at_1e-4")):
            assert 1 / 1.5 < fitted_rate(code, p) / code[key] < 1.5, (code["name"], p)


def test_the_table_rounds_the_points_read_from_the_figure(published):
    # the table's column at p = 0.001 is printed to one figure: the figure's markers must round
    # to it
    block = published["bicycle_circuit_noise"]
    for code in block["codes"]:
        at_1e3 = [rate for p, rate in block["measured_points"][code["name"]] if p == 0.001]
        for rate in at_1e3:
            assert abs(rate / code["rate_at_1e-3"] - 1) < 0.25, code["name"]


def test_the_codes_are_the_ones_their_names_say(published):
    for code in published["bicycle_circuit_noise"]["codes"]:
        assert code["name"] == f"{code['n']}-{code['k']}-{code['d']}"
        assert code["n"] == 2 * code["l"] * code["m"]
        assert code["d_circ_at_most"] <= code["d"]


def test_every_cnot_of_a_cycle_is_there_once(published):
    # six CNOTs for each check: each of A1..A3, B1..B3 once from the X-type checks and once, as a
    # transpose, onto the Z-type checks; idle places add up to 2n
    rounds = published["bicycle_circuit_noise"]["schedule_rounds"]
    assert [r["round"] for r in rounds] == list(range(1, 9))
    for side, mark in (("x_checks", ""), ("z_checks", "^T")):
        terms = sorted(
            word.split("(")[0] for r in rounds if "CNOT" in r[side]
            for word in r[side].split() if word[:1] in "AB" and "(i)" in word)
        assert terms == sorted(t + mark for t in ("A1", "A2", "A3", "B1", "B2", "B3")), side
    idle_half_blocks = sum(
        {"none": 0, "left block": 1, "right block": 1, "left block and right block": 2}[r["idle"]]
        for r in rounds)
    assert idle_half_blocks == 4  # four half-blocks of n / 2 qubits: 2n idle places


def test_the_authors_script_orders_the_cnots_as_the_paper_does(published):
    block = published["bicycle_circuit_noise"]
    order = block["authors_script_order"]
    for key, side, names in (("sX", "x_checks", order["neighbours_of_an_x_check"]),
                             ("sZ", "z_checks", order["neighbours_of_a_z_check"])):
        for step, neighbour in enumerate(order[key]):
            text = block["schedule_rounds"][step][side]
            if neighbour == "idle":
                assert "CNOT" not in text
            else:
                term = names[neighbour].split()[0]
                assert f" {term}(i)" in text, (key, step, term, text)


def test_rates_match_their_counts_of_failures(published):
    one = published["bicycle_circuit_noise_one_basis"]
    for name, rows in one["rows"].items():
        for p, rate, shots, failures in rows:
            per_cycle = 1 - (1 - failures / shots) ** (1 / one["d"][name])
            expected = KNOWN_SLIPS_IN_THE_SOURCE.get(("circuit", name, p), 1.0)
            assert abs(per_cycle / rate / expected - 1) < 0.01, (name, p)
    perfect = published["bicycle_perfect_checks"]
    for key in ("combination_sweep_order_10", "order_0",
                "combination_sweep_order_10_scaling_0.625_not_plotted"):
        for name, rows in perfect[key].items():
            for p, rate, shots, failures in rows:
                expected = KNOWN_SLIPS_IN_THE_SOURCE.get((key, name, p), 1.0)
                assert abs(failures / shots / rate / expected - 1) < 0.01, (key, name, p)


def test_a_fuller_repair_never_does_worse_on_the_same_noise(published):
    # the source ran both repairs over the same samples, so order 10 cannot fail more often
    perfect = published["bicycle_perfect_checks"]
    for name, rows in perfect["combination_sweep_order_10"].items():
        for (p, rate, _, _), (p0, rate0, _, _) in zip(rows, perfect["order_0"][name], strict=True):
            assert p == p0 and rate <= rate0 * 1.0001, (name, p)


def test_the_hyperbolic_codes_store_a_tenth_and_count_as_the_surface_says(published):
    # five squares at a corner: n sides, n / 2 squares and 2n / 5 corners, so
    # k = 2 - (corners - sides + squares) = n / 10 + 2
    for n, k, dz, dx, _, _ in published["hyperbolic_squares"]["codes"]:
        assert k == n // 10 + 2 and n % 10 == 0
        assert dz <= dx
