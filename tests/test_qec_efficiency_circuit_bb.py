"""Circuit noise for the bicycle and two-block codes (examples/qec-efficiency/circuit_bb.py).

A simulator that is wrong and looks right is the thing to fear, so each test here sets the module
against something it did not make itself:

- the order of the CNOTs against the paper's table, copied here as text, and the rule for a sound
  order against the paper's count of 936 and against Stim, order by order;
- one cycle against the code's check matrices, as Stim flows and by simulating the state;
- the error model Stim derives from the circuit against a second one built here, fault by fault,
  straight from the paper's table and its list of faults, with no circuit and no Stim;
- the sizes of the two decoding matrices against the ones the paper prints for the gross code;
- the decoder against every single fault, and its belief propagation against a plain one.

The comparison of failure rates with the paper's figure needs thousands of shots and is not run
here: `python examples/qec-efficiency/circuit_bb.py compare` does it.
"""

import itertools
import sys
from pathlib import Path

import numpy as np
import pytest

stim = pytest.importorskip("stim")
pytest.importorskip("ldpc")
pytest.importorskip("pymatching")
sinter = pytest.importorskip("sinter")
pytest.importorskip("latticelife")

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "examples" / "qec-efficiency"))

import catalogue  # noqa: E402
import circuit_bb as cb  # noqa: E402

CODES = [n for n in catalogue.names() if catalogue.ENTRIES[n][0] in ("bicycle", "two-block")]
SMALL = "bicycle-72-12-6"
GROSS = "bicycle-144-12-12"
CENSUS = "bicycle-240-8-18"  # the smallest of the census's own
TWO_BLOCK = "two-block-240-4-16"
FAST = cb.Settings(max_iter=30, osd_method="OSD_0", osd_order=0)

# Table 5 of Bravyi and others (arXiv:2308.07915v2), copied from the paper's TeX source on
# 2026-12-25: a row for each round, what the helper of X-type check i does and what the helper of
# Z-type check i does. "CNOT X -> L A2" is a CNOT from the X helper i onto the left block's qubit
# A2(i); "CNOT R A1^T -> Z" is one from the right block's qubit A1^T(i) onto the Z helper i.
TABLE_5 = [
    ("InitX", "CNOT R A1^T -> Z"),  # the left block waits
    ("CNOT X -> L A2", "CNOT R A3^T -> Z"),
    ("CNOT X -> R B2", "CNOT L B1^T -> Z"),
    ("CNOT X -> R B1", "CNOT L B2^T -> Z"),
    ("CNOT X -> R B3", "CNOT L B3^T -> Z"),
    ("CNOT X -> L A1", "CNOT R A2^T -> Z"),
    ("CNOT X -> L A3", "MeasZ"),  # the right block waits
    ("MeasX", "InitZ"),  # both blocks wait
]
# The authors' script (github.com/sbravyi/BivariateBicycleCodes, decoder_setup.py), the same day.
SCRIPT_SX = ["idle", 1, 4, 3, 5, 0, 2]
SCRIPT_SZ = [3, 5, 0, 1, 2, 4, "idle"]
# How the script numbers a check's six qubits, which is how the catalogue lists them.
X_NEIGHBOUR = {"L A1": 0, "L A2": 1, "L A3": 2, "R B1": 3, "R B2": 4, "R B3": 5}
Z_NEIGHBOUR = {"L B1^T": 0, "L B2^T": 1, "L B3^T": 2, "R A1^T": 3, "R A2^T": 4, "R A3^T": 5}


def table_5_x(step: int) -> int | None:
    entry = TABLE_5[step][0]
    return X_NEIGHBOUR[entry.removeprefix("CNOT X -> ")] if entry.startswith("CNOT") else None


def table_5_z(step: int) -> int | None:
    entry = TABLE_5[step][1]
    if not entry.startswith("CNOT"):
        return None
    return Z_NEIGHBOUR[entry.removeprefix("CNOT ").removesuffix(" -> Z")]


# --- the order of the CNOTs -----------------------------------------------------------------------


def test_the_order_is_the_papers_table_and_the_authors_script():
    assert cb.PAPER.x == tuple(table_5_x(step) for step in range(7))
    assert cb.PAPER.z == tuple(table_5_z(step) for step in range(7))
    assert list(cb.PAPER.x) == [None if s == "idle" else s for s in SCRIPT_SX]
    assert list(cb.PAPER.z) == [None if s == "idle" else s for s in SCRIPT_SZ]
    assert (
        TABLE_5[7] == ("MeasX", "InitZ") and TABLE_5[0][0] == "InitX" and TABLE_5[6][1] == "MeasZ"
    )


def test_the_rule_passes_936_orders_as_the_paper_counts():
    orders = cb.sound_orders()
    assert len(orders) == 936 and cb.PAPER in orders and len(set(orders)) == 936
    # naming the three terms of A and of B another way turns a sound order into a sound order
    for a in itertools.permutations(range(3)):
        for b in itertools.permutations(range(3)):
            rename_x = [*a, *(3 + t for t in b)]
            rename_z = [*b, *(3 + t for t in a)]
            x = tuple(None if t is None else rename_x[t] for t in cb.PAPER.x)
            z = tuple(None if t is None else rename_z[t] for t in cb.PAPER.z)
            assert cb.order_is_sound(cb.Schedule(x, z))


def test_the_rule_refuses_what_is_not_an_order():
    x, z = cb.PAPER.x, cb.PAPER.z
    assert not cb.order_is_sound(cb.Schedule(x[1:] + x[:1], z))  # the X helpers do not rest first
    assert not cb.order_is_sound(cb.Schedule(x, z[-1:] + z[:-1]))  # nor the Z helpers last
    assert not cb.order_is_sound(cb.Schedule((None, 1, 4, 3, 5, 0, 0), z))  # a qubit met twice
    assert not cb.order_is_sound(cb.Schedule((None, 4, 1, 3, 5, 0, 2), z))  # two gates, one qubit


@pytest.mark.parametrize("name", [GROSS, TWO_BLOCK])
def test_the_rule_agrees_with_stim_order_by_order(name, monkeypatch):
    """Sixty orders, half of them the rule's and half not: Stim finds that a cycle reads the
    checks for exactly the rule's. The builder is told to take any order for this."""
    code = catalogue.get(name)
    rng = np.random.default_rng(1)
    sound = cb.sound_orders()
    orders = [sound[i] for i in rng.choice(len(sound), 30, replace=False)]
    while len(orders) < 60:
        x = (None, *rng.permutation(6).tolist())
        z = (*rng.permutation(6).tolist(), None)
        clash = any((x[step] < 3) == (z[step] < 3) for step in range(1, 6))
        if not clash and not cb.order_is_sound(cb.Schedule(x, z)):
            orders.append(cb.Schedule(x, z))
    rule = [cb.order_is_sound(schedule) for schedule in orders]
    monkeypatch.setattr(cb, "order_is_sound", lambda schedule: True)
    assert [cb.reads_the_checks(code, schedule) for schedule in orders] == rule
    assert sum(rule) == 30


def test_two_gates_on_one_qubit_are_refused(monkeypatch):
    monkeypatch.setattr(cb, "order_is_sound", lambda schedule: True)
    clash = cb.Schedule((None, 4, 1, 3, 5, 0, 2), cb.PAPER.z)
    with pytest.raises(AssertionError, match="two gates"):
        cb.cnot_rounds(catalogue.get(SMALL), clash)


# --- one cycle reads the code's checks ------------------------------------------------------------


@pytest.mark.parametrize("name", CODES)
def test_every_code_is_one_the_circuit_is_for(name):
    code = catalogue.get(name)
    assert cb.terms_commute(code)
    n = code.n
    assert cb.places(cb.cycle(code, 0.001)) == {
        "cnot": 6 * n,
        "wait": 2 * n,
        "prepare": n,
        "measure": n,
    }
    assert cb.places(cb.cycle(code, 0.0)) == {"cnot": 0, "wait": 0, "prepare": 0, "measure": 0}


def test_a_code_whose_terms_do_not_commute_is_refused():
    """The two-block code with a term of B moved to the same side as A's: the checks no longer
    agree term by term, and the builder says so instead of building a wrong circuit. In all three
    two-block codes A1 and B1 are the group's identity, which commutes with everything, and A2
    does not commute with A3: so it is A2 that B1 is made a copy of."""
    import dataclasses

    code = catalogue.get(TWO_BLOCK)
    x_order = code.meta["x_order"].copy()
    z_order = code.meta["z_order"].copy()
    half = code.n // 2
    a2, a3 = x_order[:, 1], x_order[:, 2]
    assert not (a2[a3] == a3[a2]).all(), "the group commutes after all"
    # B1 becomes "multiply as A2 does" in both lists, which keeps each a one-to-one map
    x_order[:, 3] = x_order[:, 1] + half
    z_order[:, 0] = z_order[:, 4] - half
    spoiled = dataclasses.replace(code, meta={**code.meta, "x_order": x_order, "z_order": z_order})
    assert not cb.terms_commute(spoiled)
    with pytest.raises(AssertionError, match="not a code this circuit is for"):
        cb.cycle(spoiled)


@pytest.mark.parametrize("name", [SMALL, CENSUS, TWO_BLOCK, "two-block-384-14-16"])
def test_a_cycle_reads_exactly_the_checks(name):
    """Stim's flows: each row of hx goes into its own X helper's measurement and each row of hz
    into its own Z helper's; the checks and the stored qubits' operators come out unchanged. And
    the same test fails when it should: a check set against its neighbour's helper has no flow."""
    code = catalogue.get(name)
    assert cb.reads_the_checks(code)
    circuit = stim.Circuit()
    circuit.append("R", cb.registers(code).z_helpers)
    circuit += cb.cycle(code)
    flows = cb.cycle_flows(code)
    cz = code.hz.shape[0]
    assert len(flows) == 2 * (code.hx.shape[0] + cz) + 2 * code.k
    reading = flows[0]  # the first Z-type check into measurement 0
    assert circuit.has_flow(reading, unsigned=True)
    wrong_helper = stim.Flow(
        input=reading.input_copy(), output=reading.output_copy(), measurements=[1]
    )
    assert not circuit.has_flow(wrong_helper, unsigned=True)
    wrong_kind = stim.Flow(
        input=reading.input_copy(), output=reading.output_copy(), measurements=[cz]
    )
    assert not circuit.has_flow(wrong_kind, unsigned=True)


@pytest.mark.parametrize("name", [SMALL, CENSUS, TWO_BLOCK])
def test_a_cycle_reads_the_checks_with_the_right_signs(name):
    """By simulating the state, signs and all. Data in |0>: every Z-type check reads 0, the
    X-type checks read at random, and the state left behind has exactly those values of the
    X-type checks. Then an X or a Z put on a data qubit changes the next readings of exactly the
    checks of the other kind that hold that qubit."""
    code = catalogue.get(name)
    reg = cb.registers(code)
    cx, cz = code.hx.shape[0], code.hz.shape[0]
    quiet = cb.cycle(code)
    sim = stim.TableauSimulator(seed=7)
    sim.do(quiet)
    record = np.array(sim.current_measurement_record(), dtype=np.uint8)
    z_read, x_read = record[:cz], record[cz:]
    assert not z_read.any() and 0 < x_read.sum() < cx
    for check in range(cx):
        pauli = stim.PauliString(code.n + cx + cz)
        for q in np.flatnonzero(code.hx[check]):
            pauli[int(q)] = "X"
        assert sim.peek_observable_expectation(pauli) == 1 - 2 * int(x_read[check])
    for check in range(cz):
        pauli = stim.PauliString(code.n + cx + cz)
        for q in np.flatnonzero(code.hz[check]):
            pauli[int(q)] = "Z"
        assert sim.peek_observable_expectation(pauli) == 1
    rng = np.random.default_rng(2)
    for q in rng.choice(reg.data, 8, replace=False).tolist():
        for flip, checks_x, checks_z in ((sim.x, 0, code.hz[:, q]), (sim.z, code.hx[:, q], 0)):
            flip(q)
            x_read, z_read = x_read ^ checks_x, z_read ^ checks_z
            sim.do(quiet)
            record = np.array(sim.current_measurement_record()[-(cx + cz) :], dtype=np.uint8)
            assert (record[:cz] == z_read).all() and (record[cz:] == x_read).all()


# --- the memory experiment ------------------------------------------------------------------------


@pytest.mark.parametrize("name", CODES)
def test_without_noise_nothing_fires(name):
    """Stim makes an error model only of a circuit whose detectors and observables are fixed
    without noise, so making one is the proof; sampling the noiseless circuit says it again."""
    code = catalogue.get(name)
    for basis in ("Z", "X", "both"):
        dem = cb.memory(code, 2, 0.001, basis).detector_error_model()
        assert dem.num_observables == (2 * code.k if basis == "both" else code.k)
        half = code.n // 2
        assert dem.num_detectors == {"Z": 4 * half, "X": 4 * half, "both": 6 * half}[basis]
        sampler = cb.memory(code, 2, 0.0, basis).compile_detector_sampler(seed=3)
        events, flipped = sampler.sample(16, separate_observables=True)
        assert not events.any() and not flipped.any()


def test_stim_does_refuse_a_detector_that_is_not_fixed():
    """The proof above rests on Stim refusing. It does: one more detector, on a single data
    qubit's measurement, which is random by itself, and no error model is made."""
    code = catalogue.get(SMALL)
    circuit = cb.memory(code, 2, 0.001, "Z")
    circuit.detector_error_model()
    circuit.append("DETECTOR", [stim.target_rec(-1)])
    with pytest.raises(ValueError, match="non-deterministic"):
        circuit.detector_error_model()
    # the builder itself refuses an order that the rule refuses
    other = cb.Schedule((None, 0, 4, 3, 5, 1, 2), cb.PAPER.z)
    assert not cb.order_is_sound(other)
    with pytest.raises(AssertionError, match="does not read the checks"):
        cb.memory(code, 2, 0.001, "Z", schedule=other)


def test_an_unsound_order_gives_detectors_that_are_not_fixed(monkeypatch):
    """The paper's order with A1 and A2 exchanged for the X helpers only: forced past the
    builder's rule, it makes a circuit that Stim refuses."""
    other = cb.Schedule((None, 0, 4, 3, 5, 1, 2), cb.PAPER.z)
    assert not cb.order_is_sound(other)
    monkeypatch.setattr(cb, "order_is_sound", lambda schedule: True)
    circuit = cb.memory(catalogue.get(SMALL), 2, 0.001, "Z", schedule=other)
    with pytest.raises(ValueError, match="non-deterministic"):
        circuit.detector_error_model()


def with_error(code, basis, kind, qubits, rounds=2):
    """A noiseless experiment with a Pauli put on some data qubits before the first cycle:
    (the detectors that fire, as coordinates; the observables that flip)."""
    circuit = cb.memory(code, rounds, 0.0, basis)
    first_tick = next(i for i, op in enumerate(circuit) if op.name == "TICK")
    error = stim.Circuit()
    error.append("X_ERROR" if kind == "X" else "Z_ERROR", [int(q) for q in qubits], 1.0)
    circuit.insert(first_tick + 1, error)
    events, flipped = circuit.compile_detector_sampler(seed=1).sample(4, separate_observables=True)
    assert (events == events[0]).all() and (flipped == flipped[0]).all()
    coordinates = circuit.get_detector_coordinates()
    fired = {tuple(int(c) for c in coordinates[d]) for d in np.flatnonzero(events[0])}
    return fired, set(np.flatnonzero(flipped[0]).tolist())


@pytest.mark.parametrize("name", [SMALL, CENSUS, TWO_BLOCK])
def test_a_known_error_fires_the_right_detectors_and_observables(name):
    code = catalogue.get(name)
    k = code.k
    lx, lz = catalogue.logicals(code)
    rng = np.random.default_rng(4)
    for q in rng.choice(code.n, 3, replace=False).tolist():
        # A bit flip on q: the Z-type checks that hold q fire in the first cycle and never again.
        seen_by_z = {(int(c), 0, cb.Z_KIND) for c in np.flatnonzero(code.hz[:, q])}
        changed_z = set(np.flatnonzero(lz[:, q]).tolist())
        assert with_error(code, "Z", "X", [q]) == (seen_by_z, changed_z)
        assert with_error(code, "both", "X", [q]) == (seen_by_z, changed_z)
        # A phase flip on q: the X-type checks that hold q, and the X-type operators.
        seen_by_x = {(int(c), 0, cb.X_KIND) for c in np.flatnonzero(code.hx[:, q])}
        changed_x = set(np.flatnonzero(lx[:, q]).tolist())
        assert with_error(code, "X", "Z", [q]) == (seen_by_x, changed_x)
        assert with_error(code, "both", "Z", [q]) == (seen_by_x, {k + i for i in changed_x})
        # The wrong kind of flip for the basis is invisible to its observables.
        assert with_error(code, "Z", "Z", [q])[1] == set()
        assert with_error(code, "X", "X", [q])[1] == set()
    for i in (0, k - 1):
        # A stored qubit's own operator: no detector, and exactly its partner's observable.
        assert with_error(code, "Z", "X", np.flatnonzero(lx[i])) == (set(), {i})
        assert with_error(code, "X", "Z", np.flatnonzero(lz[i])) == (set(), {i})
        assert with_error(code, "both", "X", np.flatnonzero(lx[i])) == (set(), {i})
        assert with_error(code, "both", "Z", np.flatnonzero(lz[i])) == (set(), {k + i})


def test_the_catalogues_error_of_weight_d_is_never_detected():
    """The catalogue's undetected error of weight d, put into the circuit: no detector fires in
    any cycle and the stored qubits it changes are the ones the catalogue names."""
    for name in (SMALL, CENSUS):
        code = catalogue.get(name)
        kind, qubits = catalogue.witness(code)
        changed = set(catalogue.assert_error(code, kind, qubits))
        basis = "Z" if kind == "X" else "X"
        assert with_error(code, basis, kind, qubits, rounds=3) == (set(), changed)


def test_options_of_the_experiment():
    code = catalogue.get(SMALL)
    half, k = code.n // 2, code.k
    base = cb.memory(code, 3, 0.002, "Z")
    assert base.num_ticks == 1 + 3 * 8 and base.num_qubits == 2 * code.n
    assert cb.places(base) == {
        "cnot": 3 * 6 * code.n,
        "wait": 3 * 2 * code.n,
        "prepare": 3 * code.n,
        "measure": 3 * code.n,
    }
    # noisy ends: one more wrong preparation and one more misreading for each data qubit
    noisy = cb.places(cb.memory(code, 3, 0.002, "Z", ends="noisy"))
    assert noisy["prepare"] == 3 * code.n + code.n and noisy["measure"] == 3 * code.n + code.n
    # the extra cycle adds detectors and no place for a fault
    extra = cb.memory(code, 3, 0.002, "Z", extra_cycle=True)
    assert cb.places(extra) == cb.places(base)
    assert extra.num_detectors == base.num_detectors + 2 * half
    # only the basis's own detectors
    own = cb.memory(code, 3, 0.002, "Z", detectors="own")
    assert own.num_detectors == 4 * half and base.num_detectors == 6 * half
    kinds = {int(c[2]) for c in own.get_detector_coordinates().values()}
    assert kinds == {cb.Z_KIND}
    assert own.num_observables == k and cb.memory(code, 3, 0.002, "both").num_observables == 2 * k
    for wrong in ({"ends": "noisy"}, {"detectors": "own"}):
        with pytest.raises(AssertionError):
            cb.memory(code, 3, 0.002, "both", **wrong)
    # a code given by its polynomials is the catalogue's code
    made = cb.bicycle(6, 6, [(3, 0), (0, 1), (0, 2)], [(0, 3), (1, 0), (2, 0)])
    assert (made.hx == code.hx).all() and (made.hz == code.hz).all() and made.k == k
    assert cb.memory(made, 2, 0.001, "X").num_detectors == 4 * half


# --- the error model, fault by fault, built a second way ------------------------------------------


def term_maps(ell: int, m: int, poly):
    """Each term x^p y^q as bb.py's matrix: (where row i has its one, where the transpose's row
    i has its one), positions numbered i m + j."""
    i, j = np.divmod(np.arange(ell * m), m)
    forward = [((i - p) % ell) * m + (j - q) % m for p, q in poly]
    back = [((i + p) % ell) * m + (j + q) % m for p, q in poly]
    return forward, back


def single_faults(code, cycles: int, p: float, extra_cycle: bool = False):
    """The paper's list of single faults and what each does, with no circuit and no Stim.

    The four registers are numbered as the paper orders them: X helpers, left block, right
    block, Z helpers. Every fault is followed to the end as a pair of bit patterns, its X part
    and its Z part: a CNOT copies an X part from control to target and a Z part from target to
    control, a preparation wipes its qubit, a Z helper's reading is its X part and an X helper's
    its Z part. The faults are those of the paper's section on the noise: after each CNOT each
    of the 15 Paulis on its two qubits, on each waiting qubit X, Y or Z, after each preparation
    the flip that makes the orthogonal state, and at each measurement a wrong report.

    Returns {kind: {(detectors as (check, cycle), observables): probability}} for the two kinds
    of check, each seen as its own basis's experiment sees it, with faults that look alike
    merged as independent events. The probabilities are Stim's: it replaces "one of 15 Paulis
    with probability p" by 15 independent Paulis of the probability that gives the same channel,
    and likewise for the 3. Under ("nothing", kind) is the number of faults that have a part of
    that kind's errors which no detector of the kind sees and which changes nothing stored: an
    X on an X helper after its last CNOT, for one."""
    ell, m, A, B = (code.meta[key] for key in ("l", "m", "A", "B"))
    half = ell * m
    helpers_x, left, right, helpers_z = (block * half + np.arange(half) for block in range(4))
    block_of = {"L": left, "R": right}
    forward_a, back_a = term_maps(ell, m, A)
    forward_b, back_b = term_maps(ell, m, B)
    forward = {"A1": forward_a[0], "A2": forward_a[1], "A3": forward_a[2],
               "B1": forward_b[0], "B2": forward_b[1], "B3": forward_b[2]}  # fmt: skip
    back = {"A1^T": back_a[0], "A2^T": back_a[1], "A3^T": back_a[2],
            "B1^T": back_b[0], "B2^T": back_b[1], "B3^T": back_b[2]}  # fmt: skip
    each_of_15 = (1 - (1 - 16 * p / 15) ** 0.125) / 2
    each_of_3 = (1 - (1 - 4 * p / 3) ** 0.5) / 2

    # The steps in time order, and the faults born after each step.
    steps = []  # ("wipe", qubits) | ("cnot", controls, targets) | ("read", kind, cycle)
    born = []  # (step, x qubits, z qubits, probability, misread: None or (kind, cycle, check))
    total = cycles + (1 if extra_cycle else 0)
    for cycle in range(total):
        noisy = cycle < cycles

        def fault(x_qubits, z_qubits, probability, misread=None, noisy=noisy):
            if noisy:
                born.append((len(steps) - 1, x_qubits, z_qubits, probability, misread))

        for x_does, z_does in TABLE_5:
            touched = []
            pairs = []
            if x_does == "InitX":
                steps.append(("wipe", helpers_x))
                for q in helpers_x:
                    fault([], [q], p)
            if x_does.startswith("CNOT"):
                block, term = x_does.removeprefix("CNOT X -> ").split()
                pairs += list(zip(helpers_x, block_of[block][forward[term]], strict=True))
            if z_does.startswith("CNOT"):
                block, term = z_does.removeprefix("CNOT ").removesuffix(" -> Z").split()
                pairs += list(zip(block_of[block][back[term]], helpers_z, strict=True))
            if pairs:
                controls, targets = (np.array(side) for side in zip(*pairs, strict=True))
                steps.append(("cnot", controls, targets))
                for c, t in pairs:
                    touched += [c, t]
                    for on_c, on_t in itertools.product("IXYZ", repeat=2):
                        if on_c + on_t != "II":
                            xs = [q for q, pauli in ((c, on_c), (t, on_t)) if pauli in "XY"]
                            zs = [q for q, pauli in ((c, on_c), (t, on_t)) if pauli in "YZ"]
                            fault(xs, zs, each_of_15)
            if z_does == "MeasZ":
                steps.append(("read", "Z", cycle))
                for check in range(half):
                    fault([], [], p, ("Z", cycle, check))
            if x_does == "MeasX":
                steps.append(("read", "X", cycle))
                for check in range(half):
                    fault([], [], p, ("X", cycle, check))
            if z_does == "InitZ":
                steps.append(("wipe", helpers_z))
                for q in helpers_z:
                    fault([q], [], p)
            for q in np.setdiff1d(np.concatenate([left, right]), touched):
                fault([q], [], each_of_3)
                fault([q], [q], each_of_3)
                fault([], [q], each_of_3)

    # Follow every fault at once: one row for each.
    count = len(born)
    x_part = np.zeros((count, 4 * half), dtype=bool)
    z_part = np.zeros((count, 4 * half), dtype=bool)
    read = {"Z": np.zeros((count, total, half), dtype=bool),
            "X": np.zeros((count, total, half), dtype=bool)}  # fmt: skip
    by_step: dict[int, list[int]] = {}
    for f, spec in enumerate(born):
        by_step.setdefault(spec[0], []).append(f)
    for index, step in enumerate(steps):
        if step[0] == "wipe":
            x_part[:, step[1]] = False
            z_part[:, step[1]] = False
        elif step[0] == "cnot":
            x_part[:, step[2]] ^= x_part[:, step[1]]
            z_part[:, step[1]] ^= z_part[:, step[2]]
        elif step[1] == "Z":
            read["Z"][:, step[2]] = x_part[:, helpers_z]
        else:
            read["X"][:, step[2]] = z_part[:, helpers_x]
        for f in by_step.get(index, []):
            _, xs, zs, _, misread = born[f]
            x_part[f, xs] ^= True
            z_part[f, zs] ^= True
            if misread:
                read[misread[0]][f, misread[1], misread[2]] ^= True
    data = np.concatenate([left, right])
    lx, lz = catalogue.logicals(code)
    out = {}
    for kind, left_over, checks, operators in (
        (cb.Z_KIND, x_part[:, data], code.hz, lz),
        (cb.X_KIND, z_part[:, data], code.hx, lx),
    ):
        readings = read["Z" if kind == cb.Z_KIND else "X"].astype(np.uint8)
        final = (left_over.astype(np.uint8) @ checks.T.astype(np.uint8)) & 1
        history = np.concatenate([readings, final[:, None, :]], axis=1)
        history[:, 1:] ^= history[:, :-1].copy()  # a detector is a change from the reading before
        changed = (left_over.astype(np.uint8) @ operators.T.astype(np.uint8)) & 1
        merged: dict = {}
        nothing = 0
        for f in range(count):
            when, which = np.nonzero(history[f])
            key = (
                frozenset(zip(which.tolist(), when.tolist(), strict=True)),
                frozenset(np.flatnonzero(changed[f]).tolist()),
            )
            if key[0] or key[1]:
                q, probability = merged.get(key, 0.0), born[f][3]
                merged[key] = q * (1 - probability) + probability * (1 - q)
            elif born[f][1 if kind == cb.Z_KIND else 2]:
                nothing += 1
        out[kind] = merged
        out["nothing", kind] = nothing
    return out


def as_faults(circuit, problem) -> dict:
    """A decoding problem's columns in the same form as `single_faults` gives them."""
    coordinates = circuit.get_detector_coordinates()
    check, flips = problem.check.tocsc(), problem.flips.tocsc()
    out = {}
    for f in range(check.shape[1]):
        tripped = problem.detectors[check.indices[check.indptr[f] : check.indptr[f + 1]]]
        changed = problem.observables[flips.indices[flips.indptr[f] : flips.indptr[f + 1]]]
        key = (
            frozenset((int(coordinates[d][0]), int(coordinates[d][1])) for d in tripped),
            frozenset(int(o) for o in changed),
        )
        assert key not in out
        out[key] = float(problem.priors[f])
    return out


def assert_same_faults(ours: dict, theirs: dict) -> None:
    assert ours.keys() == theirs.keys()
    assert max(abs(ours[key] / theirs[key] - 1) for key in ours) < 1e-9


@pytest.mark.parametrize("extra_cycle", [False, True])
def test_the_error_model_is_the_papers_fault_by_fault(extra_cycle):
    """The centre of this file. For [[72,12,6]] and two cycles, the faults Stim finds in the
    module's circuit are the faults of the paper's table and noise followed by hand: the same
    detectors, the same stored qubits, the same probabilities, for bit flips and for phase
    flips, with and without the authors' extra noiseless cycle."""
    code = catalogue.get(SMALL)
    p = 0.003
    second = single_faults(code, 2, p, extra_cycle)
    assert len(second[cb.Z_KIND]) > 500 and len(second[cb.X_KIND]) > 500
    # Some faults do nothing. The authors' script files them all under one empty column of each
    # of its matrices (it was read for this, not run), and this module drops them: which is why
    # the paper's two column counts are one more than the ones tested further down.
    assert second["nothing", cb.Z_KIND] > 0 and second["nothing", cb.X_KIND] > 0
    for basis, kind in (("Z", cb.Z_KIND), ("X", cb.X_KIND)):
        circuit = cb.memory(code, 2, p, basis, extra_cycle=extra_cycle)
        (problem,) = cb.problems(circuit.detector_error_model())
        assert_same_faults(as_faults(circuit, problem), second[kind])
        own = cb.memory(code, 2, p, basis, extra_cycle=extra_cycle, detectors="own")
        (alone,) = cb.problems(own.detector_error_model())
        assert_same_faults(as_faults(own, alone), second[kind])
    # The experiment with both kinds at once holds the same two problems.
    circuit = cb.memory(code, 2, p, "both", extra_cycle=extra_cycle)
    bit_flips, phase_flips = cb.problems(circuit.detector_error_model())
    k = code.k
    assert bit_flips.observables.tolist() == list(range(k))
    assert phase_flips.observables.tolist() == list(range(k, 2 * k))
    assert_same_faults(as_faults(circuit, bit_flips), second[cb.Z_KIND])
    shifted = {
        (tripped, frozenset(o - k for o in changed)): probability
        for (tripped, changed), probability in as_faults(circuit, phase_flips).items()
    }
    assert_same_faults(shifted, second[cb.X_KIND])


def test_the_second_way_would_notice_a_wrong_circuit():
    """The comparison above has teeth: one idle qubit's noise left out, or two rounds of the
    table exchanged, and the two error models differ."""
    code = catalogue.get(SMALL)
    p = 0.003
    second = single_faults(code, 2, p)[cb.Z_KIND]
    circuit = cb.memory(code, 2, p, "Z")
    waits = [i for i, op in enumerate(circuit) if op.name == "DEPOLARIZE1"]
    op = circuit[waits[0]]
    fewer = circuit.copy()
    fewer.pop(waits[0])
    fewer.insert(waits[0], stim.CircuitInstruction("DEPOLARIZE1", op.targets_copy()[1:], [p]))
    (problem,) = cb.problems(fewer.detector_error_model())
    found = as_faults(fewer, problem)
    assert found.keys() == second.keys()  # the same faults can still happen in other ways
    assert max(abs(found[key] / second[key] - 1) for key in second) > 0.1
    other = sorted(set(cb.sound_orders()) - {cb.PAPER}, key=lambda s: (s.x, s.z))[0]
    swapped = cb.memory(code, 2, p, "Z", schedule=other)
    (problem,) = cb.problems(swapped.detector_error_model())
    assert as_faults(swapped, problem).keys() != second.keys()


def test_the_decoding_matrices_have_the_papers_sizes():
    """The paper, for the gross code and 12 cycles: the two decoding matrices have 8,857 and
    8,785 columns, at most 6 ones in a column and 35 in a row. The authors' script keeps the
    faults that do nothing as one empty column in each; this module drops them. So: one less.
    The larger is the bit flips' matrix, whose extra columns are the Z helpers' last
    preparations, which only the script's extra cycle can see: 72 of them."""
    code = catalogue.get(GROSS)
    circuit = cb.memory(code, 12, 0.003, "both", extra_cycle=True)
    bit_flips, phase_flips = cb.problems(circuit.detector_error_model())
    assert bit_flips.check.shape == (14 * 72, 8857 - 1)
    assert phase_flips.check.shape == (14 * 72, 8785 - 1)
    for problem in (bit_flips, phase_flips):
        assert problem.check.sum(axis=0).max() == 6 and problem.check.sum(axis=1).max() == 35
        assert problem.flips.shape[0] == 12 and (problem.priors > 0).all()
    plain = cb.memory(code, 12, 0.003, "both")
    assert [pr.check.shape for pr in cb.problems(plain.detector_error_model())] == [
        (13 * 72, 8785 - 1),
        (13 * 72, 8785 - 1),
    ]
    assert bit_flips.check.shape[1] - phase_flips.check.shape[1] == code.hz.shape[0]


def test_taking_the_problems_together():
    code = catalogue.get(SMALL)
    dem = cb.memory(code, 2, 0.003, "both").detector_error_model()
    (whole,) = cb.problems(dem, apart=False)
    assert whole.check.shape == (dem.num_detectors, dem.num_errors)
    assert whole.flips.shape == (2 * code.k, dem.num_errors)
    apart = cb.problems(dem)
    assert sum(pr.check.shape[0] for pr in apart) == dem.num_detectors
    assert all(pr.check.shape[1] < dem.num_errors for pr in apart)
    # In a Z experiment the X-type checks' detectors have nothing to guess: one problem only.
    z_only = cb.problems(cb.memory(code, 2, 0.003, "Z").detector_error_model())
    assert len(z_only) == 1 and z_only[0].check.shape[0] == 3 * code.n // 2


# --- the decoder ----------------------------------------------------------------------------------


def plain_min_sum(matrix, syndrome, priors, most, factor):
    """Min-sum belief propagation written out, all checks and then all bits in each round:
    (the log ratios it ends with, whether it found something that fits the syndrome)."""
    rows, columns = matrix.shape
    start = np.log((1 - priors) / priors)
    to_check = np.where(matrix, start[None, :], 0.0)
    to_bit = np.zeros((rows, columns))
    for iteration in range(1, most + 1):
        for i in range(rows):
            members = np.flatnonzero(matrix[i])
            for j in members:
                others = [x for x in members if x != j]
                sign = (-1) ** int(syndrome[i]) * np.prod([-1 if to_check[i, x] <= 0 else 1
                                                           for x in others])  # fmt: skip
                to_bit[i, j] = factor(iteration) * sign * min(abs(to_check[i, x]) for x in others)
        ratios = start + to_bit.sum(axis=0)
        if (((matrix @ (ratios <= 0)) & 1) == syndrome).all():
            return ratios, True
        to_check = np.where(matrix, ratios[None, :] - to_bit, 0.0)
    return ratios, False


def test_a_scaling_factor_of_zero_means_one_less_two_to_the_minus_iteration():
    """The authors' script sets the min-sum scaling factor to 0, which the library of their day
    read as a factor that changes with the iteration. The installed library still does: its
    messages are those of a plain min-sum with factor 1 - 2^-iteration, and of no fixed factor."""
    from ldpc import BpDecoder

    rng = np.random.default_rng(3)
    worst = {"changing": 0.0, "one": 0.0, "half": 0.0}
    cases = 0
    while cases < 25:
        matrix = np.zeros((12, 24), dtype=np.uint8)
        for j in range(24):
            matrix[rng.choice(12, 3, replace=False), j] = 1
        priors = rng.uniform(0.01, 0.1, size=24)
        syndrome = (matrix @ (rng.random(24) < 0.12)) & 1
        if (matrix.sum(axis=1) < 2).any() or not syndrome.any():
            continue
        cases += 1
        for most in (1, 2, 3, 6):
            decoder = BpDecoder(
                matrix,
                error_channel=list(priors),
                max_iter=most,
                bp_method="minimum_sum",
                ms_scaling_factor=0.0,
                schedule="parallel",
            )
            decoder.decode(syndrome.astype(np.uint8))
            got = np.array(decoder.log_prob_ratios)
            for label, factor in (
                ("changing", lambda it: 1 - 2.0**-it),
                ("one", lambda it: 1.0),
                ("half", lambda it: 0.5),
            ):
                ratios, settled = plain_min_sum(matrix, syndrome, priors, most, factor)
                worst[label] = max(worst[label], float(np.abs(ratios - got).max()))
                if label == "changing":
                    assert settled == bool(decoder.converge)
    assert worst["changing"] < 1e-9 and worst["one"] > 1 and worst["half"] > 1


def test_the_paper_settings_are_the_authors_scripts():
    assert cb.PAPER_DECODER == cb.Settings(
        max_iter=10_000,
        bp_method="minimum_sum",
        ms_scaling_factor=0.0,
        schedule="parallel",
        osd_method="OSD_CS",
        osd_order=7,
    )


@pytest.mark.parametrize("settings", [FAST, cb.PAPER_DECODER])
def test_the_decoder_mends_every_single_fault(settings):
    """Each fault of the [[72,12,6]] experiment by itself, in each of the two problems: the
    decoder is given the detectors that fault trips and must say what it does to the stored
    qubits. A decoder wired to the wrong rows or columns fails this at once."""
    code = catalogue.get(SMALL)
    dem = cb.memory(code, 2, 0.003, "both").detector_error_model()
    decoder = cb.Decoder(dem, settings)
    step = 1 if settings is FAST else 9
    for problem in decoder.problems:
        chosen = np.arange(0, problem.check.shape[1], step)
        events = np.zeros((chosen.size, dem.num_detectors), dtype=np.uint8)
        events[:, problem.detectors] = problem.check.toarray()[:, chosen].T
        want = np.zeros((chosen.size, dem.num_observables), dtype=np.uint8)
        want[:, problem.observables] = problem.flips.toarray()[:, chosen].T
        assert (decoder.decode(events) == want).all()
    assert decoder.settled + decoder.repaired > 0


def test_the_decoder_for_sinter_gives_the_same_answers():
    code = catalogue.get(SMALL)
    circuit = cb.memory(code, 2, 0.004, "both")
    dem = circuit.detector_error_model()
    events, actual = circuit.compile_detector_sampler(seed=5).sample(40, separate_observables=True)
    direct = cb.Decoder(dem, FAST).decode(events)
    compiled = cb.BpOsd(FAST).compile_decoder_for_dem(dem=dem)
    packed = compiled.decode_shots_bit_packed(
        bit_packed_detection_event_data=np.packbits(events, axis=1, bitorder="little")
    )
    unpacked = np.unpackbits(packed, axis=1, bitorder="little")[:, : dem.num_observables]
    assert (unpacked == direct).all()
    assert (direct == actual).all(axis=1).sum() >= 30  # most shots at this noise are mended


def test_a_run_counts_failures_and_can_be_repeated():
    code = catalogue.get(SMALL)
    circuit = cb.memory(code, 2, 0.006, "both")
    first = cb.run(circuit, 150, FAST, seed=11)
    again = cb.run(circuit, 150, FAST, seed=11)
    assert (first.failures, first.by_kind) == (again.failures, again.by_kind)
    assert first.shots == 150 and 0 < first.failures < 150
    assert max(first.by_kind) <= first.failures <= sum(first.by_kind)
    assert first.settled + first.repaired <= 2 * 150
    # with no noise there is nothing to decode and nothing fails
    quiet = cb.run(cb.memory(code, 2, 0.0, "both"), 20, FAST, seed=1)
    assert quiet.failures == 0 and quiet.settled == quiet.repaired == 0


def test_the_rates():
    assert cb.per_cycle(0, 100, 6) == 0
    assert abs(cb.per_cycle(271, 1000, 3) - 0.1) < 1e-3  # 1 - 0.9^3 = 0.271
    assert abs(cb.per_stored_qubit(1 - 0.99**12, 12) - 0.01) < 1e-12
    paper = cb.paper_rate("144-12-12", 0.003)
    assert paper["d_circ_at_most"] == 10 and paper["point"] == 4.01e-4
    assert 3.5e-4 < paper["fit"] < 4.5e-4
    assert cb.paper_rate("72-12-6", 0.0045)["point"] is None


# --- the circuit's distance -----------------------------------------------------------------------


def test_a_bound_on_the_circuit_distance_is_a_real_undetected_error():
    """Both searches, on [[72,12,6]] with two cycles. Whatever a search returns is tested here
    from the error model: the faults together trip no detector and change something stored.
    The paper's bound for this code is 6, which the decoding search reaches at once; Stim's
    search, cut as short as it is here, stops at 7."""
    code = catalogue.get(SMALL)
    for basis in ("Z", "X"):
        size, faults, trials = cb.distance_bound_by_decoding(
            code, 2, basis, seconds=20, most_trials=60, seed=0
        )
        (problem,) = cb.problems(
            cb.memory(code, 2, 0.001, basis, detectors="own").detector_error_model()
        )
        assert size == len(faults) == 6 and trials <= 60
        assert not (problem.check[:, faults].sum(axis=1) % 2).any()
        assert (problem.flips[:, faults].sum(axis=1) % 2).any()
        size, found = cb.distance_bound(code, 2, basis)
        assert size == len(found) and 6 <= size <= 8
        tripped: set = set()
        for fault in found:
            tripped ^= {str(term.dem_target) for term in fault.dem_error_terms}
        assert tripped and all(target.startswith("L") for target in tripped)
