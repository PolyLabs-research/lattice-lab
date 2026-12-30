"""Noisy checks for the plain surface codes (examples/qec-efficiency/circuit_surface.py).

What a wrong simulator would get wrong is tested here from the definitions: that a round of
either schedule measures exactly the code's checks (two ways: Stim's stabiliser flows, and
simulating known flips), that the rule the schedules are tested by is the truth (schedules made
at random pass it exactly when they measure the checks), that every fault of the simpler noise
is the flip or wrong reading it should be, that the circuit noise sits where the definition says
and nowhere else, and that the decoders correct what they must."""

import sys
from pathlib import Path

import numpy as np
import pytest

stim = pytest.importorskip("stim")
pytest.importorskip("ldpc")
pymatching = pytest.importorskip("pymatching")
pytest.importorskip("latticelife")

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "examples" / "qec-efficiency"))

import catalogue  # noqa: E402
import circuit_surface as cs  # noqa: E402

SMALL = ("toric-4", "hyperbolic-30", "hyperbolic-90")
SURFACE = [n for n in catalogue.names() if catalogue.ENTRIES[n][0] in ("toric", "hyperbolic")]
BOTH = [(basis, how) for basis in "ZX" for how in cs.SCHEDULES]


def parts(code, basis):
    """(the checks that see the flips that matter, as ordered lists; the stored operators)."""
    lx, lz = catalogue.logicals(code)
    return (code.meta["z_order"], lz) if basis == "Z" else (code.meta["x_order"], lx)


def circuits(code, p, rounds):
    """Every kind of circuit for a code: (label, basis, circuit)."""
    for basis in "ZX":
        yield f"A {basis}", basis, cs.noisy_measurement(code, p, rounds, basis)
        yield f"A both {basis}", basis, cs.noisy_measurement(code, p, rounds, basis, kinds="both")
        for how in cs.SCHEDULES:
            yield f"B {how} {basis}", basis, cs.circuit_noise(code, p, rounds, basis, how)


def tripped(circuit):
    """Run a circuit whose only noise is flips that are certain to happen (`X_ERROR(1)`): (the
    detectors that trip, as (check, round, kind) triples; the stored qubits that change)."""
    detections, changed = circuit.compile_detector_sampler(seed=0).sample(
        2, separate_observables=True
    )
    assert (detections[0] == detections[1]).all() and (changed[0] == changed[1]).all()
    where = cs.detectors(circuit)
    return {tuple(where[d, :3]) for d in np.flatnonzero(detections[0])}, set(
        np.flatnonzero(changed[0]).tolist()
    )


def with_gate(circuit, ticks, gate):
    """The circuit with one more instruction put in after its `ticks`-th TICK. A flip has to be
    written as noise of probability 1: Stim reports detectors against the circuit run without
    noise, and a plain X gate would be part of that."""
    lines, seen = str(circuit).splitlines(), 0
    for i, line in enumerate(lines):
        seen += line == "TICK"
        if seen == ticks:
            return stim.Circuit("\n".join(lines[: i + 1] + [gate] + lines[i + 1 :]))
    raise AssertionError("not that many steps")


# --- schedules ------------------------------------------------------------------------------------


@pytest.mark.parametrize("name", SURFACE)
def test_each_kind_alone_fits_in_as_few_layers_as_its_heaviest_check(name):
    code = catalogue.get(name)
    for order in (code.meta["x_order"], code.meta["z_order"]):
        layer = cs._coloured(order)
        assert layer.min() == 0 and layer.max() + 1 == order.shape[1]
        assert (np.sort(layer, axis=1) == np.arange(order.shape[1])).all()  # a helper: all differ
        pairs = order.reshape(-1) * order.shape[1] + layer.reshape(-1)
        assert len(np.unique(pairs)) == pairs.size  # a qubit: no two in one layer


@pytest.mark.parametrize("name", SURFACE)
def test_every_schedule_is_valid_and_as_deep_as_stated(name):
    code = catalogue.get(name)
    n, (cells, a), (corners, b) = code.n, code.meta["z_order"].shape, code.meta["x_order"].shape
    for how, steps, helper_waits in (
        ("one-kind-at-a-time", a + b + 2, 0),
        ("interleaved", max(a, b) + 2, (max(a, b) - a) * cells + (max(a, b) - b) * corners),
    ):
        plan = cs.schedule_for(code, how)
        assert cs.broken(code, plan) == []
        tally = cs.counts(code, plan)
        assert tally["steps"] == plan.steps == steps
        assert tally["cnots"] == 4 * n  # every qubit lies in two cells and at two corners
        assert tally["data_waits"] == (steps - 4) * n
        assert tally["helper_waits"] == helper_waits
    assert cs.schedule_for(code, "one-kind-at-a-time").steps == {4: 10, 5: 11, 6: 12}[max(a, b)]
    assert cs.schedule_for(code, "interleaved").steps == {4: 6, 5: 7, 6: 8}[max(a, b)]


def test_the_kept_schedules_are_what_the_search_finds():
    code = catalogue.get("hyperbolic-30")
    found, kept = cs.find_interleaved(code), cs.schedule_for(code, "interleaved")
    assert (found.x_step == kept.x_step).all() and (found.z_step == kept.z_step).all()
    assert cs.find_interleaved(code, layers=5, tries=3) is None  # gives up; never returns junk


@pytest.mark.parametrize("name", ["toric-4", "hyperbolic-30"])
def test_the_rule_for_schedules_is_exactly_whether_a_round_measures_the_checks(name):
    """Schedules made by putting the layers of the two kinds in some order: no qubit is ever in
    two CNOTs at once, so only the rule about which of a corner and a cell comes first can fail.
    It must fail exactly when Stim's flows say the round does not measure the checks. Thirty
    orders are random, and mostly fail. Ten keep the two kinds apart, each kind's layers in a
    random order, and must pass whichever kind goes first."""
    code = catalogue.get(name)
    rng = np.random.default_rng(7)
    x_layer, z_layer = cs._coloured(code.meta["x_order"]), cs._coloured(code.meta["z_order"])
    a, b = z_layer.max() + 1, x_layer.max() + 1
    seen = {True: 0, False: 0}
    for trial in range(40):
        if trial < 30:
            steps = rng.permutation(a + b) + 1
        else:  # the cells' layers and the corners' layers, each shuffled, one kind first
            cells, corners = rng.permutation(a), rng.permutation(b)
            first = [cells + 1, corners + a + 1] if trial % 2 else [cells + b + 1, corners + 1]
            steps = np.concatenate(first)
        both = {"Z": 0, "X": 0}
        plan = cs.Schedule(
            "random", a + b + 2, steps[a:][x_layer], steps[:a][z_layer], both,
            dict.fromkeys(both, a + b + 1),
        )  # fmt: skip
        wrong = cs.broken(code, plan)
        assert all("comes first oddly often" in w for w in wrong)
        assert trial < 30 or not wrong
        round_, where = cs.one_round(code, plan)
        assert round_.has_all_flows(cs.flows(code, where)) == (not wrong)
        seen[not wrong] += 1
    assert seen[True] >= 10 and seen[False] >= 10, seen  # both outcomes were met


def test_broken_names_each_thing_that_can_be_wrong():
    code = catalogue.get("toric-4")
    good = cs.schedule_for(code, "interleaved")

    def changed(**new):
        return cs.Schedule(**{**{f: getattr(good, f) for f in good.__dataclass_fields__}, **new})

    x_step = good.x_step.copy()
    x_step[0, [0, 1]] = x_step[0, [1, 0]]  # one corner does two of its CNOTs the other way round
    assert any("data qubit is in two CNOTs" in w for w in cs.broken(code, changed(x_step=x_step)))
    x_step = good.x_step.copy()
    x_step[0, 0] = x_step[0, 1]
    assert any("helper is in two CNOTs" in w for w in cs.broken(code, changed(x_step=x_step)))
    late = changed(prepare={"Z": 0, "X": 1})
    assert any("before it is prepared" in w for w in cs.broken(code, late))
    with pytest.raises(AssertionError, match="before it is prepared"):
        cs.circuit_noise(code, 0.001, 2, "Z", late)
    with pytest.raises(ValueError, match="no schedule called"):
        cs.schedule_for(code, "fastest")
    with pytest.raises(ValueError, match="not a surface code"):
        cs.schedule_for(catalogue.get("bicycle-72-12-6"))


@pytest.mark.parametrize("name", SMALL)
@pytest.mark.parametrize("how", cs.SCHEDULES)
def test_a_round_measures_exactly_the_checks_by_flows(name, how):
    """Stim's flows, signs included: each check's value going in is its helper's reading, and
    every check and every stored operator comes out as it went in."""
    code = catalogue.get(name)
    round_, where = cs.one_round(code, cs.schedule_for(code, how))
    wanted = cs.flows(code, where)
    assert len(wanted) == 2 * (code.hx.shape[0] + code.hz.shape[0]) + 2 * code.k
    assert round_.has_all_flows(wanted)
    assert round_.num_measurements == code.hx.shape[0] + code.hz.shape[0]


@pytest.mark.parametrize("name", SMALL)
@pytest.mark.parametrize("how", cs.SCHEDULES)
def test_a_round_reports_hx_and_hz_of_known_flips(name, how):
    """The same thing by simulation. Start from zeros, flip known qubits with X, and read the
    checks: the cells must read hz times the flips. Flip known qubits with Z and read twice more:
    each corner must change by hx times those flips, once, and the cells must not move. At the
    end the data, read directly, must still hold the X flips and nothing else."""
    code = catalogue.get(name)
    n, cells, corners = code.n, code.hz.shape[0], code.hx.shape[0]
    round_, where = cs.one_round(code, cs.schedule_for(code, how))
    rng = np.random.default_rng(11)
    lx, lz = catalogue.logicals(code)
    for _ in range(3):
        bit, phase = rng.random(n) < 0.3, rng.random(n) < 0.3
        circuit = stim.Circuit(f"R {' '.join(map(str, range(n)))}")
        circuit.append("X", np.flatnonzero(bit))
        circuit += round_
        circuit.append("Z", np.flatnonzero(phase))
        circuit += round_ + round_
        circuit.append("M", range(n))
        record = circuit.compile_sampler(seed=5).sample(8).astype(np.uint8)
        reading = record[:, : 3 * (cells + corners)].reshape(8, 3, cells + corners)
        z, x = reading[:, :, where["Z"]], reading[:, :, where["X"]]
        assert (z == code.hz @ bit % 2).all()
        assert ((x[:, 0] ^ x[:, 1]) == code.hx @ phase % 2).all()
        assert (x[:, 1] == x[:, 2]).all()
        assert x[:, 0].any() and not x[:, 0].all()  # the corners' first readings are coin tosses
        data = record[:, -n:]
        assert ((data @ code.hz.T) % 2 == code.hz @ bit % 2).all()
        assert ((data @ lz.T) % 2 == lz @ bit % 2).all()


# --- circuits without noise -----------------------------------------------------------------------


@pytest.mark.parametrize("name", SMALL)
def test_without_noise_nothing_trips_and_nothing_stored_changes(name):
    code = catalogue.get(name)
    rounds = 3
    for label, basis, circuit in circuits(code, 0.0, rounds):
        names = {instruction.name for instruction in circuit}
        assert not names & {"X_ERROR", "Z_ERROR", "DEPOLARIZE1", "DEPOLARIZE2"}, label
        assert circuit.num_observables == code.k, label
        own, other = (code.hz, code.hx) if basis == "Z" else (code.hx, code.hz)
        want = (rounds + 1) * own.shape[0]
        if "both" in label or label.startswith("B"):
            want += (rounds - 1) * other.shape[0]
        assert circuit.num_detectors == want, label
        assert cs.own_kind(circuit).sum() == (rounds + 1) * own.shape[0], label
        detections, changed = circuit.compile_detector_sampler(seed=1).sample(
            64, separate_observables=True
        )
        assert not detections.any() and not changed.any(), label


def test_what_the_builders_refuse():
    code = catalogue.get("toric-4")
    with pytest.raises(ValueError, match="basis"):
        cs.noisy_measurement(code, 0.01, 2, "Y")
    with pytest.raises(ValueError, match="kinds"):
        cs.noisy_measurement(code, 0.01, 2, "Z", kinds="all")
    with pytest.raises(ValueError, match="round"):
        cs.circuit_noise(code, 0.01, 0)
    with pytest.raises(ValueError, match="probability"):
        cs.circuit_noise(code, 0.6, 2)
    with pytest.raises(ValueError, match="not a surface code"):
        cs.noisy_measurement(catalogue.get("bicycle-72-12-6"), 0.01, 2)


# --- level A --------------------------------------------------------------------------------------


def faults_by_place(circuit, own_only=False):
    """{(the (check, round, kind) of each detector tripped, the stored qubits changed): p}."""
    where = cs.detectors(circuit)
    out = {}
    for p, trips, changes in cs._each_fault(circuit.detector_error_model()):
        trips = {tuple(where[d, :3]) for d in trips if where[d, 3] or not own_only}
        if own_only and not trips and not changes:
            continue
        key = (frozenset(trips), frozenset(changes))
        assert key not in out
        out[key] = p
    return out


@pytest.mark.parametrize("name", SMALL)
@pytest.mark.parametrize("basis", "ZX")
def test_level_a_faults_are_exactly_the_flips_and_the_wrong_readings(name, basis):
    """From the definition: a flip of qubit q before round r trips q's two checks in round r and
    changes the stored qubits whose operator holds q; a wrong reading of check c in round r trips
    c in rounds r and r + 1; each has probability p; and there is nothing else."""
    code = catalogue.get(name)
    order, stored = parts(code, basis)
    kind, p, rounds = cs.KIND_NUMBER[basis], 0.0125, 3
    want = {}
    for r in range(rounds):
        for q in range(code.n):
            checks = np.flatnonzero((order == q).any(axis=1))
            assert len(checks) == 2
            key = (
                frozenset((int(c), r, kind) for c in checks),
                frozenset(np.flatnonzero(stored[:, q]).tolist()),
            )
            assert key not in want
            want[key] = p
        for c in range(order.shape[0]):
            want[(frozenset({(c, r, kind), (c, r + 1, kind)}), frozenset())] = p
    got = faults_by_place(cs.noisy_measurement(code, p, rounds, basis))
    assert got.keys() == want.keys()
    assert all(abs(got[key] - p) < 1e-12 for key in got)


@pytest.mark.parametrize("name", ["toric-4", "hyperbolic-30"])
@pytest.mark.parametrize("basis", "ZX")
def test_level_a_with_both_kinds_is_two_problems_that_never_meet(name, basis):
    code = catalogue.get(name)
    both = cs.noisy_measurement(code, 0.02, 3, basis, kinds="both")
    where = cs.detectors(both)
    for _, trips, changes in cs._each_fault(both.detector_error_model()):
        kinds = {int(where[d, 3]) for d in trips}
        assert len(kinds) == 1  # no fault trips a cell and a corner
        assert not changes or kinds == {1}  # only the run's own kind changes anything stored
    own = cs.noisy_measurement(code, 0.02, 3, basis)
    assert faults_by_place(both, own_only=True) == faults_by_place(own)


def test_level_a_detectors_trip_as_often_as_the_arithmetic_says():
    """Sampling alone, no fault analysis. A detector compares two readings, and trips when an
    odd number of the things between them went wrong: four data flips and one wrong reading in
    round 0, four flips and two readings later, one reading at the perfect end."""
    code, p, rounds, shots = catalogue.get("toric-4"), 0.03, 3, 40_000
    circuit = cs.noisy_measurement(code, p, rounds, "Z")
    detections = circuit.compile_detector_sampler(seed=3).sample(shots)
    where = cs.detectors(circuit)
    for r, things in ((0, 5), (1, 6), (2, 6), (3, 1)):
        want = (1 - (1 - 2 * p) ** things) / 2
        got = detections[:, where[:, 1] == r].mean()
        sigma = (want * (1 - want) / (shots * 16)) ** 0.5
        assert abs(got - want) < 5 * sigma, (r, got, want)


# --- level B --------------------------------------------------------------------------------------


def steps_of(circuit):
    """The circuit cut at its TICKs: for each step, {instruction name: its targets}."""
    out = [{}]
    for instruction in circuit:
        if instruction.name == "TICK":
            out.append({})
        elif instruction.name not in ("DETECTOR", "OBSERVABLE_INCLUDE"):
            targets = [t.value for t in instruction.targets_copy()]
            out[-1].setdefault(instruction.name, []).extend(targets)
    return out


@pytest.mark.parametrize("name", SMALL)
@pytest.mark.parametrize("how", cs.SCHEDULES)
def test_level_b_noise_is_where_the_definition_says(name, how):
    """In every step every qubit in use does exactly one thing; a CNOT is followed by a two-qubit
    fault on its pair, a preparation is followed and a reading preceded by a flip of the right
    letter, and a one-qubit fault falls on exactly the qubits that waited."""
    code = catalogue.get(name)
    n, rounds, p = code.n, 3, 0.003
    plan = cs.schedule_for(code, how)
    cells, corners = np.arange(code.hz.shape[0]) + n, np.arange(code.hx.shape[0]) + n + len(code.hz)
    steps = steps_of(cs.circuit_noise(code, p, rounds, "Z", how))
    assert steps[0] == {"R": list(range(n))}  # the data are prepared without noise
    assert steps[-1] == {"M": list(range(n))}  # and read without noise
    body = steps[1:-1]
    assert len(body) == rounds * plan.steps + (how == "one-kind-at-a-time")
    alive = set(range(n))  # qubits in use: the data, and helpers between preparation and reading
    for step in body:
        cx = step.get("CX", [])
        assert step.get("DEPOLARIZE2", []) == cx
        assert set(step.get("X_ERROR", [])) == set(step.get("R", []) + step.get("M", []))
        assert set(step.get("Z_ERROR", [])) == set(step.get("RX", []) + step.get("MX", []))
        assert set(step.get("R", []) + step.get("M", [])) <= set(cells.tolist())
        assert set(step.get("RX", []) + step.get("MX", [])) <= set(corners.tolist())
        for control, target in zip(cx[::2], cx[1::2], strict=True):
            # a corner's helper controls; a cell's helper is the target
            assert (control in corners and target < n) or (control < n and target in cells)
        read, prepared = (
            step.get("M", []) + step.get("MX", []),
            step.get("R", []) + step.get("RX", []),
        )
        waited = step.get("DEPOLARIZE1", [])
        busy = cx + waited + read + [q for q in prepared if q not in read]
        assert len(set(busy)) == len(busy)  # nothing does two things in one step
        assert set(read) <= alive
        alive = (alive - set(read)) | set(prepared)
        assert set(cx + waited) | set(prepared) == alive  # nothing in use is left without a fault
    assert alive == set(range(n))  # every helper was read in the end
    tally = cs.counts(code, plan)
    count = {
        name: sum(len(step.get(name, [])) for step in body)
        for name in ("CX", "DEPOLARIZE1", "X_ERROR", "Z_ERROR")
    }
    assert count["CX"] == 2 * rounds * tally["cnots"]
    extra = n if how == "one-kind-at-a-time" else 0  # the data wait through the last reading
    assert count["DEPOLARIZE1"] == rounds * (tally["data_waits"] + tally["helper_waits"]) + extra
    assert count["X_ERROR"] == 2 * rounds * len(cells)
    assert count["Z_ERROR"] == 2 * rounds * len(corners)


def test_level_b_a_detector_fires_as_often_as_a_count_by_hand_says():
    """The summed probability of the single faults that trip one detector in the middle of an
    interleaved run on the torus, counted from the definition of the noise. A cell's helper is
    prepared and read once in each of the two rounds the detector compares: 2p and 2p. A fault
    after one of its own eight CNOTs trips it for 8 of the 15 Paulis: 64p/15. Its four qubits
    each meet the other cell once (8 of 15 again: 32p/15) and wait twice a round (X or Y, two
    in three: 80p/15). And a fault after a corner's CNOT trips it when it leaves an X on exactly
    one of the two qubits the corner and the cell share, the X that spreads from the corner's
    helper counted: 8p/15 for each CNOT from the first shared qubit's to the second's, which
    comes to ten CNOTs over the four corners, 80p/15. In all 316p/15, and by symmetry the same
    for a corner. Stim's own circuit, with one wait a round, should be 40p/15 less."""
    p = 1e-6
    for basis, how in (("Z", "interleaved"), ("X", "interleaved")):
        circuit = cs.circuit_noise(catalogue.get("toric-6"), p, 6, basis, how)
        rate = np.zeros(circuit.num_detectors)
        for chance, trips, _ in cs._each_fault(circuit.detector_error_model()):
            rate[sorted(trips)] += chance
        middle = np.isin(cs.detectors(circuit)[:, 1], (2, 3, 4))
        assert middle.sum() == 3 * 72
        assert np.allclose(rate[middle] / p, 316 / 15, rtol=1e-4)
    theirs = stim.Circuit.generated(
        "surface_code:unrotated_memory_z", distance=6, rounds=6, after_clifford_depolarization=p,
        before_round_data_depolarization=p, before_measure_flip_probability=p,
        after_reset_flip_probability=p,
    )  # fmt: skip
    rate = np.zeros(theirs.num_detectors)
    for chance, trips, _ in cs._each_fault(theirs.detector_error_model()):
        rate[sorted(trips)] += chance
    place = theirs.get_detector_coordinates()
    z_type = {tuple(place[d][:2]) for d in place if place[d][2] == 0}
    middle = [d for d in place if place[d][2] == 3 and tuple(place[d][:2]) in z_type]
    assert abs(rate[middle].max() / p - 276 / 15) < 1e-3  # away from the patch's edges


@pytest.mark.parametrize("name", SMALL)
@pytest.mark.parametrize("basis,how", BOTH)
def test_level_b_a_flip_between_rounds_trips_its_two_checks_in_the_next_round(name, basis, how):
    code = catalogue.get(name)
    order, stored = parts(code, basis)
    plan, rounds, kind = cs.schedule_for(code, how), 4, cs.KIND_NUMBER[basis]
    clean = cs.circuit_noise(code, 0.0, rounds, basis, how)
    for q in (0, code.n // 2, code.n - 1):
        for r in (0, 2):  # after round r: its last step ends at TICK 1 + (r + 1) * steps
            gate = f"{'X' if basis == 'Z' else 'Z'}_ERROR(1) {q}"
            trips, changes = tripped(with_gate(clean, 1 + (r + 1) * plan.steps, gate))
            checks = np.flatnonzero((order == q).any(axis=1))
            assert trips == {(int(c), r + 1, kind) for c in checks}
            assert changes == set(np.flatnonzero(stored[:, q]).tolist())
            # the other letter does nothing that this basis can see
            other = f"{'Z' if basis == 'Z' else 'X'}_ERROR(1) {q}"
            assert tripped(with_gate(clean, 1 + (r + 1) * plan.steps, other))[1] == set()


@pytest.mark.parametrize("name", SMALL)
def test_level_b_a_fault_on_a_helper_midway_spreads_to_the_qubits_still_to_come(name):
    """One kind at a time, where the timing is plain. An X on a corner's helper after some of
    its CNOTs reaches the qubits of the later ones, and the cells see it in the next round. A Z
    on a cell's helper reaches the qubits of its later CNOTs, and the corners, which come after
    the cells, see it in the same round."""
    code = catalogue.get(name)
    n, rounds, r = code.n, 4, 1
    plan = cs.schedule_for(code, "one-kind-at-a-time")
    lx, lz = catalogue.logicals(code)
    cases = (
        ("Z", "X", n + len(code.hz), code.meta["x_order"], plan.x_step, code.hz, lz, r + 1, 0),
        ("X", "Z", n, code.meta["z_order"], plan.z_step, code.hx, lx, r, 1),
    )
    for basis, letter, first_helper, order, step, seeing, stored, round_seen, kind in cases:
        clean = cs.circuit_noise(code, 0.0, rounds, basis, "one-kind-at-a-time")
        for check in (0, order.shape[0] - 1):
            for after in sorted(step[check])[:-1]:
                reached = np.zeros(n, dtype=np.int64)
                reached[order[check][step[check] > after]] = 1
                gate = f"{letter}_ERROR(1) {first_helper + check}"
                trips, changes = tripped(with_gate(clean, 1 + r * plan.steps + after + 1, gate))
                assert trips == {
                    (int(c), round_seen, kind) for c in np.flatnonzero(seeing @ reached % 2)
                }
                assert changes == set(np.flatnonzero(stored @ reached % 2).tolist())


# --- decoders -------------------------------------------------------------------------------------


def test_what_matching_does_with_faults_that_trip_more_than_two_detectors():
    torus, hyperbolic = catalogue.get("toric-4"), catalogue.get("hyperbolic-30")
    level_a = cs.noisy_measurement(torus, 0.01, 3, "Z")
    assert set(cs.fault_sizes(level_a)["all"]) == {2}
    for basis, how in BOTH:
        circuit = cs.circuit_noise(torus, 0.002, 3, basis, how)
        sizes = cs.fault_sizes(circuit)
        assert max(sizes["all"]) > 2  # a Y trips both kinds
        assert set(sizes["own"]) == {0, 2}  # but of one kind, on the torus, never more than two
        assert abs(sum(entry["share"] for entry in sizes["all"].values()) - 1) < 1e-9
        made = cs.Matching(circuit)
        assert (made.split, made.left_out, made.ambiguous) == (0, 0, 0)
        circuit = cs.circuit_noise(hyperbolic, 0.002, 3, basis, how)
        sizes = cs.fault_sizes(circuit)
        assert set(sizes["own"]) == {0, 2, 4}  # a helper's fault midway can trip four
        made = cs.Matching(circuit)
        # split counts faults after those that look alike to this kind are merged
        assert 0 < made.split <= sizes["own"][4]["faults"] and made.left_out == 0
        assert 0 < made.split_share < 0.01 and made.left_out_share == 0


def test_matching_corrects_every_fault_and_every_pair_at_level_a():
    """Distance 6 and every fault equally likely: matching finds a lightest explanation, and one
    or two faults plus at most as many more cannot go round the torus."""
    code = catalogue.get("toric-6")
    for basis in "ZX":
        circuit = cs.noisy_measurement(code, 0.01, 3, basis)
        made, table = cs.Matching(circuit), cs.faults(circuit)
        trips, changes = table.trips.toarray().T, table.changes.toarray().T
        assert (made.decode(trips) == changes).all()
        rng = np.random.default_rng(2)
        pairs = rng.integers(0, len(trips), size=(3000, 2))
        pairs = pairs[pairs[:, 0] != pairs[:, 1]]
        seen = trips[pairs[:, 0]] ^ trips[pairs[:, 1]]
        assert (made.decode(seen) == changes[pairs[:, 0]] ^ changes[pairs[:, 1]]).all()


@pytest.mark.parametrize("level", ["A", "B"])
def test_both_decoders_correct_every_single_fault(level):
    code = catalogue.get("toric-4")
    for basis in "ZX":
        if level == "A":
            circuit = cs.noisy_measurement(code, 0.01, 3, basis)
        else:
            circuit = cs.circuit_noise(code, 0.002, 3, basis, "interleaved")
        table = cs.faults(circuit, cs.own_kind(circuit))
        trips, changes = table.trips.toarray().T, table.changes.toarray().T
        full = np.zeros((len(trips), circuit.num_detectors), dtype=np.uint8)
        full[:, cs.own_kind(circuit)] = trips
        assert (cs.Matching(circuit).decode(full) == changes).all()
        assert (cs.BpOsd(circuit).decode(full) == changes).all()


def test_matching_here_agrees_with_stims_own_splitting():
    """Where Stim can split faults itself (63 stored qubits at most), matching on its pieces and
    matching on this module's must fail equally often: they differ only where two explanations
    tie."""
    code = catalogue.get("hyperbolic-30")
    circuit = cs.circuit_noise(code, 0.003, 4, "X", "interleaved")
    detections, truth = circuit.compile_detector_sampler(seed=9).sample(
        20_000, separate_observables=True
    )
    theirs = pymatching.Matching.from_detector_error_model(
        circuit.detector_error_model(decompose_errors=True)
    )
    mine = (cs.Matching(circuit).decode(detections) != truth).any(axis=1)
    other = (theirs.decode_batch(detections) != truth).any(axis=1)
    assert mine.sum() > 300
    assert (mine != other).mean() < 0.005
    assert abs(int(mine.sum()) - int(other.sum())) < 0.05 * mine.sum()


def test_bposd_settings_and_kinds():
    code = catalogue.get("toric-4")
    circuit = cs.circuit_noise(code, 0.004, 3, "Z", "interleaved")
    own, both = cs.BpOsd(circuit), cs.BpOsd(circuit, kinds="both", osd_order=0, max_iter=20)
    assert own.settings == {**cs.BELIEF, "kinds": "own"}
    assert both.settings["osd_order"] == 0 and both.settings["max_iter"] == 20
    assert own.faults.trips.shape[0] == cs.own_kind(circuit).sum() < both.faults.trips.shape[0]
    assert both.faults.trips.shape[0] == circuit.num_detectors
    with pytest.raises(ValueError, match="no setting"):
        cs.BpOsd(circuit, scaling=0.5)
    # Seen apart or together, the answer is seldom wrong at this noise, and matching agrees.
    for decoder in (own, both, cs.Matching(circuit)):
        found = cs.run(circuit, decoder, 400, seed=4)
        assert found["shots"] == 400 and len(found["failures_each"]) == code.k
        assert found["failures"] <= sum(found["failures_each"]) <= 2 * found["failures"]
        assert found["failures"] < 40


def test_bposd_fails_about_as_often_as_matching_on_the_same_shots():
    """Matching is the better decoder for these codes, by a little; a wrapper that mixed up its
    rows or columns would be far worse."""
    code = catalogue.get("toric-6")
    circuit = cs.noisy_measurement(code, 0.02, 6, "Z")
    detections, truth = circuit.compile_detector_sampler(seed=8).sample(
        2000, separate_observables=True
    )
    matching = int((cs.Matching(circuit).decode(detections) != truth).any(axis=1).sum())
    belief = int((cs.BpOsd(circuit).decode(detections) != truth).any(axis=1).sum())
    assert 20 < matching < 120, matching
    assert 0.7 * matching < belief < 3 * matching, (matching, belief)


def test_run_is_repeatable_and_rates_are_the_stated_arithmetic():
    code = catalogue.get("toric-4")
    circuit = cs.noisy_measurement(code, 0.03, 4, "Z")
    made = cs.Matching(circuit)
    first, again = cs.run(circuit, made, 3000, seed=6), cs.run(circuit, made, 3000, seed=6)
    assert first["failures"] == again["failures"] > 0
    assert first["failures_each"] == again["failures_each"]
    assert abs(cs.per_round(1 - 0.9**4, 4) - 0.1) < 1e-12
    assert abs(cs.per_stored_qubit(1 - 0.9**7, 7) - 0.1) < 1e-12


# --- the physics, coarsely ------------------------------------------------------------------------


@pytest.mark.parametrize(
    "level,how,low,high",
    [
        ("A", None, 0.02, 0.04),  # the published crossing is near 2.9%
        ("B", "interleaved", 0.004, 0.012),  # circuit noise: several tenths of a percent
        ("B", "one-kind-at-a-time", 0.002, 0.008),
    ],
)
def test_a_larger_torus_fails_less_below_the_crossing_and_more_above(level, how, low, high):
    def failures(side, p):
        code = catalogue.get(f"toric-{side}")
        if level == "A":
            circuit = cs.noisy_measurement(code, p, side, "Z")
        else:
            circuit = cs.circuit_noise(code, p, side, "Z", how)
        return cs.run(circuit, cs.Matching(circuit), 6000, seed=side)["failures"]

    assert failures(8, low) < 0.7 * failures(4, low)
    assert failures(8, high) > 1.2 * failures(4, high)


def test_the_stated_distances_survive_or_not_as_recorded():
    """The fewest pieces of the matching graph that trip nothing and change a stored qubit. At
    level A this is the code's distance for that kind of flip. On the torus every fault trips at
    most two detectors of one kind, so the graph is the whole truth there."""
    for name, basis, d in (
        ("toric-4", "Z", 4),
        ("hyperbolic-30", "X", 4),
        ("hyperbolic-30", "Z", 6),
    ):
        code = catalogue.get(name)
        circuit = cs.noisy_measurement(code, 0.01, 3, basis)
        assert len(cs.Matching(circuit).model.shortest_graphlike_error()) == d
        assert code.meta["across_sides" if basis == "Z" else "along_sides"] == d
    torus = catalogue.get("toric-4")
    for basis, how in BOTH:
        circuit = cs.circuit_noise(torus, 0.001, 3, basis, how)
        assert len(cs.Matching(circuit).model.shortest_graphlike_error()) == 4
