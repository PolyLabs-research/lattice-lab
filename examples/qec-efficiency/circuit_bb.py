"""Circuit noise for the bicycle and two-block codes: the check-reading circuit of Bravyi and
others as a Stim memory experiment, and a BP-OSD decoder for it.

    python examples/qec-efficiency/circuit_bb.py check            # every structural check, quick
    python examples/qec-efficiency/circuit_bb.py distance NAME --by-decoding --rounds 3
    python examples/qec-efficiency/circuit_bb.py compare --p 0.004 --shots 3000   # the paper's
    python examples/qec-efficiency/circuit_bb.py timing NAME --p 0.003 --shots 100

    code = catalogue.get("bicycle-144-12-12")      # or bicycle(l, m, A, B) for any two trinomials
    circuit = memory(code, rounds=12, p=0.003, basis="Z")
    result = run(circuit, shots=1000, settings=PAPER_DECODER, seed=1)
    per_cycle(result.failures, result.shots, cycles=12)

**The circuit** is the one of Bravyi, Cross, Gambetta, Maslov, Rall and Yoder (arXiv:2308.07915v2,
Nature 627, 778; Table 5 and equation 9 of its section on the syndrome circuit), read from the
paper's TeX source and from the authors' own script, which agree. One helper qubit stands for each
check. A cycle has eight rounds. Each X-type check's helper is prepared in |+> in round 1, is the
control of a CNOT onto one of its six qubits in each of rounds 2 to 7, and is measured in the X
basis in round 8. Each Z-type check's helper is prepared in |0> in round 8 of the cycle before, is
the target of a CNOT from one of its six qubits in each of rounds 1 to 6, and is measured in round
7. With the terms named A = A1 + A2 + A3 and B = B1 + B2 + B3, the X helpers meet A2, B2, B1, B3,
A1, A3 in that order and the Z helpers meet A1, A3, B1, B2, B3, A2 (as transposes): `PAPER`.

**Which codes it is right for.** The paper writes A = x^a + y^b + y^c and B = y^d + x^e + x^f, but
its proof never uses that form. It uses two things: each term is a permutation, and every term of
A commutes with every term of B. Then a term of A and a term of B give an X-type check and a
Z-type check two qubits in common, one in each block, and the order is right when the X helper
reaches both before the Z helper or both after (`order_is_sound`). Counting the orders that pass
this rule gives 936, the number the paper reports. So the same order reads the checks of

- every bicycle code of the census, whatever its two trinomials (shifts of a torus commute);
- every two-block code over a group that does not commute, because there the terms of A multiply
  on one side and those of B on the other, and the two sides commute with each other.

`memory` asserts the two conditions and Stim then proves each circuit built: it refuses to make
the error model of a circuit whose detectors are not fixed without noise. What does *not* carry
over is the circuit's distance. The paper chose this order for its own codes; for another code
the names A1, A2, A3 are just the order its source writes the terms in, each of the 36 ways of
naming them is a sound and different circuit, and `distance_bound` has to be asked about each.

**The noise** is the paper's "standard circuit-based depolarizing noise", at one rate p:

- after every CNOT, one of the 15 two-qubit Paulis, each with probability p/15 (DEPOLARIZE2);
- a data qubit that waits through a round suffers X, Y or Z, each p/3 (DEPOLARIZE1). The left
  block waits in round 1, the right in round 7 and both in round 8: 2n waits a cycle;
- a helper is prepared in the orthogonal state with probability p (Z_ERROR after RX, X_ERROR
  after R);
- a helper's measurement reports the wrong result with probability p (MX(p), M(p)).

A cycle has 6n CNOTs, 2n waits, n preparations and n measurements, as the paper counts.

**The experiment.** Three kinds, all starting and ending without noise unless asked otherwise:

- `basis="Z"`: data prepared in |0>, cycles, data measured in Z. The k observables are the Z-type
  operators of the stored qubits, which bit flips (X errors) change.
- `basis="X"`: the same in the other basis; the observables are the X-type operators.
- `basis="both"`: what the paper simulates. The data starts in a state of the code (|0> on every
  qubit, then every X-type check read without noise), and after the cycles every check is read
  without noise. There are 2k observables, each an operator of a stored qubit taken at the start
  and again at the end: the first k are the Z-type ones and the last k the X-type ones. One shot
  then says whether anything stored was changed in either way, which is the paper's failure.

Every detector carries three coordinates: (the check's number, the cycle, the kind), kind 0 for
an X-type check and 1 for a Z-type check.

**Where this differs from the authors' script** (which was read for this, not run). (1) The
script follows the noisy cycles with two noiseless ones. The first of those still starts from the
last noisy preparation of the Z helpers. `extra_cycle=True` does the same; without it the final
reading is perfect and that last preparation harms nothing. (2) The script adds up the
probabilities of faults that look alike; Stim combines them as independent events, which differs
at order p^2. (3) The script keeps the faults that do nothing at all as one empty column of its
decoding matrix; here they are dropped. With `extra_cycle=True` the gross code's two matrices for
12 cycles have 8,784 and 8,856 columns, the paper's 8,785 and 8,857 less that one. (4) The script
ran on an older version of the `ldpc` library; the repair step of the installed one may break
ties differently. The tests (tests/test_qec_efficiency_circuit_bb.py) build the paper's list of
single faults a second way, with no circuit and no Stim, and find the same faults with the same
probabilities.

**The decoder** is the paper's: belief propagation (min-sum, at most 10,000 iterations) and then
ordered-statistics repair by combination sweep, the two kinds of error decoded apart, each from
the detectors of its own kind of check. `Settings` holds the numbers; the defaults are those of
the authors' script (`PAPER_DECODER`), where the order of the sweep (7) and the scaling factor
(0, which the `ldpc` library reads as 1 - 2^-iteration) are found. `apart=False` decodes both
kinds together from all detectors instead.

**The rate.** The paper reports the chance per cycle that anything stored in the block is changed,
1 - (1 - P)^(1/cycles) for a failure chance P over the whole run of `cycles` = d cycles:
`per_cycle`. PREDICTIONS.md's rate per stored qubit is `per_stored_qubit`.
"""

from __future__ import annotations

import argparse
import itertools
import json
import sys
import time
from dataclasses import dataclass
from pathlib import Path

import numpy as np
import sinter
import stim
from ldpc import BpOsdDecoder
from scipy import sparse

HERE = Path(__file__).resolve().parent
if str(HERE) not in sys.path:
    sys.path.insert(0, str(HERE))

import catalogue  # noqa: E402

PUBLISHED_JSON = HERE / "published.json"
X_KIND, Z_KIND = 0, 1  # a detector's third coordinate: the kind of check it watches

# --- the order of the CNOTs -----------------------------------------------------------------------


@dataclass(frozen=True)
class Schedule:
    """Which of its six qubits each helper meets in each of the seven rounds of CNOTs.

    A check's six qubits are numbered as the catalogue's `x_order` and `z_order` list them, which
    is how the authors' script numbers them: for an X-type check 0, 1, 2 are the terms A1, A2, A3
    in the left block and 3, 4, 5 the terms B1, B2, B3 in the right; for a Z-type check 0, 1, 2
    are B1, B2, B3 (transposed) in the left block and 3, 4, 5 are A1, A2, A3 (transposed) in the
    right. None is a round with no CNOT: the X helpers are being prepared in the first round and
    the Z helpers are being measured in the seventh."""

    x: tuple[int | None, ...] = (None, 1, 4, 3, 5, 0, 2)
    z: tuple[int | None, ...] = (3, 5, 0, 1, 2, 4, None)


PAPER = Schedule()  # Table 5 of the paper; `sX` and `sZ` in the authors' script


def order_is_sound(schedule: Schedule) -> bool:
    """Whether a schedule reads the checks of every code whose A terms commute with its B terms.

    Each helper must meet each of its six qubits once, the X helpers resting first and the Z
    helpers last. In a round where both kinds work they must be in different blocks, or two gates
    would want one qubit. And for every term a of A and b of B: the X-type check i and the Z-type
    check j that share the left qubit reached by a from i (and by b from j) share a right qubit
    too, reached by b from i and by a from j. An X helper's CNOT leaves its X on the data qubit,
    and a later CNOT of the Z helper on that qubit carries it on to the Z helper and spoils its
    reading, unless that happens an even number of times. So the X helper must come first at both
    shared qubits or at neither."""
    x, z = schedule.x, schedule.z
    if len(x) != 7 or len(z) != 7 or x[0] is not None or z[6] is not None:
        return False
    if sorted(x[1:]) != list(range(6)) or sorted(z[:6]) != list(range(6)):
        return False
    when_x = {term: step for step, term in enumerate(x) if term is not None}
    when_z = {term: step for step, term in enumerate(z) if term is not None}
    for step in range(1, 6):
        if (x[step] < 3) == (z[step] < 3):  # both in the left block, or both in the right
            return False
    return all(
        (when_x[a] < when_z[b]) == (when_x[3 + b] < when_z[3 + a])
        for a in range(3)
        for b in range(3)
    )


def sound_orders() -> list[Schedule]:
    """Every sound schedule of the paper's shape. There are 936; the paper says it found 935
    others beside its own by computer, which is what makes this count a test of the rule."""
    orders = list(itertools.permutations(range(6)))
    candidates = (Schedule((None, *x), (*z, None)) for x in orders for z in orders)
    return [schedule for schedule in candidates if order_is_sound(schedule)]


# --- the code's side ------------------------------------------------------------------------------


def bicycle(ell: int, m: int, A, B, name: str | None = None) -> catalogue.Code:
    """The bicycle code of two trinomials on the l x m torus, as a catalogue Code, for a code that
    is not in the catalogue. A and B are three (p, q) pairs each, for the terms x^p y^q in
    bb.py's convention; the order they are written in names them A1, A2, A3 and B1, B2, B3. The
    distance is not worked out here."""
    A, B = (tuple((int(p), int(q)) for p, q in poly) for poly in (A, B))
    hx, hz, x_order, z_order = catalogue.bicycle_matrices(A, B, ell, m)
    n = hx.shape[1]
    k = n - catalogue.rank(hx) - catalogue.rank(hz)
    meta = {"l": ell, "m": m, "A": A, "B": B, "x_order": x_order, "z_order": z_order}
    name = name or f"bicycle-{ell}x{m}-{A}-{B}"
    return catalogue.Code(name, "bicycle", hx, hz, k, None, "not worked out", meta)


@dataclass(frozen=True)
class Registers:
    """The circuit's qubits: the code's n data qubits keep their numbers, the helpers of the
    X-type checks follow in the checks' order, then the helpers of the Z-type checks."""

    data: np.ndarray
    x_helpers: np.ndarray
    z_helpers: np.ndarray


def registers(code: catalogue.Code) -> Registers:
    n, cx, cz = code.n, code.hx.shape[0], code.hz.shape[0]
    return Registers(np.arange(n), n + np.arange(cx), n + cx + np.arange(cz))


def terms_commute(code: catalogue.Code) -> bool:
    """Whether the code is of the shape the schedule's rule is about: every check has six qubits,
    three in each block; each term carries the checks one-to-one onto a block's qubits; a Z-type
    check's terms are the X-type checks' terms run backwards; and every term of A commutes with
    every term of B."""
    x_order, z_order = code.meta["x_order"], code.meta["z_order"]
    half = code.n // 2
    if x_order.shape != (half, 6) or z_order.shape != (half, 6):
        return False
    count = np.arange(half)
    x_left, x_right = x_order[:, :3], x_order[:, 3:] - half
    z_left, z_right = z_order[:, :3], z_order[:, 3:] - half
    for block in (x_left, x_right, z_left, z_right):
        if not (np.sort(block, axis=0) == count[:, None]).all():
            return False
    backwards = all(
        (z_right[x_left[:, t], t] == count).all() and (z_left[x_right[:, t], t] == count).all()
        for t in range(3)
    )
    commute = all(
        (x_right[x_left[:, a], b] == x_left[x_right[:, b], a]).all()
        for a in range(3)
        for b in range(3)
    )
    return backwards and commute


def cnot_rounds(code: catalogue.Code, schedule: Schedule = PAPER) -> list[np.ndarray]:
    """The seven rounds of CNOTs, each an array of (control, target) pairs. An X helper is the
    control and its data qubit the target; a data qubit is the control and its Z helper the
    target. No qubit is in two gates of one round (asserted)."""
    assert order_is_sound(schedule), f"{schedule} does not read the checks"
    assert terms_commute(code), f"{code.name}: not a code this circuit is for"
    x_order, z_order = code.meta["x_order"], code.meta["z_order"]
    reg = registers(code)
    rounds = []
    for x_term, z_term in zip(schedule.x, schedule.z, strict=True):
        pairs = []
        if x_term is not None:
            pairs.append(np.stack([reg.x_helpers, x_order[:, x_term]], axis=1))
        if z_term is not None:
            pairs.append(np.stack([z_order[:, z_term], reg.z_helpers], axis=1))
        pairs = np.concatenate(pairs)
        assert np.unique(pairs).size == pairs.size, "a qubit in two gates of one round"
        rounds.append(pairs)
    return rounds


# --- the circuit ----------------------------------------------------------------------------------


def _noise(circuit: stim.Circuit, name: str, qubits, p: float) -> None:
    if p > 0 and len(qubits):
        circuit.append(name, qubits, p)


def _measure(circuit: stim.Circuit, name: str, qubits, p: float) -> None:
    """A measurement that reports the wrong result with probability p."""
    if p > 0:
        circuit.append(name, qubits, p)
    else:
        circuit.append(name, qubits)


def cycle(code: catalogue.Code, p: float = 0.0, schedule: Schedule = PAPER) -> stim.Circuit:
    """One cycle of eight rounds, with the noise of rate p and no detectors. It takes the Z
    helpers as already prepared (by round 8 of the cycle before) and leaves them prepared. It
    records the Z helpers' measurements first, then the X helpers', each in the checks' order."""
    reg = registers(code)
    out = stim.Circuit()
    for step, pairs in enumerate(cnot_rounds(code, schedule)):
        if step == 0:
            out.append("RX", reg.x_helpers)
            _noise(out, "Z_ERROR", reg.x_helpers, p)
        out.append("CX", pairs.reshape(-1))
        _noise(out, "DEPOLARIZE2", pairs.reshape(-1), p)
        if step == 6:
            _measure(out, "M", reg.z_helpers, p)
        _noise(out, "DEPOLARIZE1", np.setdiff1d(reg.data, pairs), p)
        out.append("TICK")
    _measure(out, "MX", reg.x_helpers, p)
    out.append("R", reg.z_helpers)
    _noise(out, "X_ERROR", reg.z_helpers, p)
    _noise(out, "DEPOLARIZE1", reg.data, p)
    out.append("TICK")
    return out


def _record(offsets) -> list:
    return [stim.target_rec(int(offset)) for offset in offsets]


def _paulis(kind: str, qubits) -> list:
    target = stim.target_x if kind == "X" else stim.target_z
    return [target(int(q)) for q in qubits]


def _product(kind: str, qubits) -> list:
    """The targets of one measurement of a product of Paulis."""
    return stim.target_combined_paulis(_paulis(kind, qubits))


def memory(
    code: catalogue.Code,
    rounds: int,
    p: float,
    basis: str = "Z",
    *,
    schedule: Schedule = PAPER,
    ends: str = "perfect",
    extra_cycle: bool = False,
    detectors: str = "all",
) -> stim.Circuit:
    """The memory experiment: `rounds` noisy cycles between a start and an end.

    basis: "Z", "X" or "both" (the module's docstring says what each is). In "Z" and "X" there
        are k observables; in "both" there are 2k, the Z-type operators first.
    ends: "perfect" prepares and measures the data qubits without noise, as the paper does.
        "noisy" prepares each data qubit wrongly with probability p and misreads it with
        probability p, as many Stim experiments do. Not for "both", whose ends are readings of
        whole checks.
    extra_cycle: follow the noisy cycles with one noiseless cycle, as the authors' script does.
        Its Z helpers were still prepared with noise, by the last noisy cycle.
    detectors: "all", or "own" to keep only the detectors of the basis's own kind of check (the
        Z-type checks' in a Z experiment). A decoder that treats the two kinds of error apart
        never looks at the others, so it loses nothing, and the model is smaller to search for
        the circuit's distance in.

    Every detector's coordinates are (check, cycle, kind)."""
    assert basis in ("Z", "X", "both") and ends in ("perfect", "noisy"), (basis, ends)
    assert detectors in ("all", "own") and rounds >= 1 and 0 <= p < 1
    assert not (basis == "both" and (ends == "noisy" or detectors == "own"))
    reg = registers(code)
    n, cx, cz, k = code.n, code.hx.shape[0], code.hz.shape[0], code.k
    per = cz + cx  # measurements in a cycle: the Z helpers', then the X helpers'
    lx, lz = catalogue.logicals(code)
    edge = p if ends == "noisy" else 0.0
    watch = {
        X_KIND: basis in ("X", "both") or detectors == "all",
        Z_KIND: basis in ("Z", "both") or detectors == "all",
    }

    def stored(out: stim.Circuit) -> None:
        """Each stored qubit's operators, as they stand on the data qubits at this moment."""
        for i in range(k):
            out.append("OBSERVABLE_INCLUDE", _paulis("Z", np.flatnonzero(lz[i])), i)
            out.append("OBSERVABLE_INCLUDE", _paulis("X", np.flatnonzero(lx[i])), k + i)

    def compare(out: stim.Circuit, kind: int, last: int, before: int | None) -> None:
        """A detector for each check of a kind: its newest reading, which is `last` places back
        in the record for check 0, against an older one `before` places back (None: against
        nothing, because the reading is fixed by how the data was prepared)."""
        if not watch[kind]:
            return
        for check in range(cx if kind == X_KIND else cz):
            offsets = [check - last] + ([] if before is None else [check - before])
            out.append("DETECTOR", _record(offsets), (check, 0, kind))

    out = stim.Circuit()
    out.append("RX" if basis == "X" else "R", reg.data)
    _noise(out, "Z_ERROR" if basis == "X" else "X_ERROR", reg.data, edge)
    out.append("R", reg.z_helpers)
    if basis == "both":
        for check in range(cx):
            out.append("MPP", _product("X", np.flatnonzero(code.hx[check])))
        stored(out)
    out.append("TICK")

    # The first cycle. A Z-type check of data in |0> reads 0 and an X-type check of data in |+>
    # reads 0; the other kind's first reading is random unless a reading came before it.
    out += cycle(code, p, schedule)
    if basis in ("Z", "both"):
        compare(out, Z_KIND, per, None)
    if basis == "X":
        compare(out, X_KIND, cx, None)
    if basis == "both":
        compare(out, X_KIND, cx, per + cx)
    out.append("SHIFT_COORDS", [], (0, 1, 0))

    def later(noise: float) -> stim.Circuit:
        body = cycle(code, noise, schedule)
        compare(body, Z_KIND, per, 2 * per)
        compare(body, X_KIND, cx, per + cx)
        body.append("SHIFT_COORDS", [], (0, 1, 0))
        return body

    out += later(p) * (rounds - 1)
    if extra_cycle:
        out += later(0.0)

    if basis == "both":
        stored(out)
        for kind, checks in (("X", code.hx), ("Z", code.hz)):
            for row in checks:
                out.append("MPP", _product(kind, np.flatnonzero(row)))
        compare(out, X_KIND, cx + cz, 2 * cx + cz)
        compare(out, Z_KIND, cz, cz + cx + per)
        return out

    kind, checks, operators = (Z_KIND, code.hz, lz) if basis == "Z" else (X_KIND, code.hx, lx)
    _measure(out, "M" if basis == "Z" else "MX", reg.data, edge)
    newest = n + (per if basis == "Z" else cx)  # places back to the last reading of check 0
    for check, row in enumerate(checks):
        offsets = [q - n for q in np.flatnonzero(row)] + [check - newest]
        out.append("DETECTOR", _record(offsets), (check, 0, kind))
    for i, row in enumerate(operators):
        out.append("OBSERVABLE_INCLUDE", _record(np.flatnonzero(row) - n), i)
    return out


def places(circuit: stim.Circuit) -> dict[str, int]:
    """How many places a fault can strike in a circuit, by kind: CNOTs, waits, preparations and
    measurements with noise."""
    count = {"cnot": 0, "wait": 0, "prepare": 0, "measure": 0}
    names = {"DEPOLARIZE2": "cnot", "DEPOLARIZE1": "wait", "X_ERROR": "prepare",
             "Z_ERROR": "prepare", "M": "measure", "MX": "measure"}  # fmt: skip
    for op in circuit.flattened():
        if op.name in names and op.gate_args_copy():
            targets = len(op.targets_copy())
            count[names[op.name]] += targets // 2 if op.name == "DEPOLARIZE2" else targets
    return count


# --- that the circuit reads the code's checks -----------------------------------------------------


def cycle_flows(code: catalogue.Code) -> list[stim.Flow]:
    """What one cycle must do, as Stim flows over the circuit `R z_helpers` + `cycle(code)`:
    every check goes into its own helper's measurement, every check is still there afterwards,
    and every stored qubit's operators pass through unchanged."""
    qubits = code.n + code.hx.shape[0] + code.hz.shape[0]
    cz = code.hz.shape[0]
    lx, lz = catalogue.logicals(code)

    def pauli(kind: str, row) -> stim.PauliString:
        out = stim.PauliString(qubits)
        for q in np.flatnonzero(row):
            out[int(q)] = kind
        return out

    nothing = stim.PauliString(qubits)
    flows = []
    for check, row in enumerate(code.hz):  # the Z helpers are measured first
        flows.append(stim.Flow(input=pauli("Z", row), output=nothing, measurements=[check]))
        flows.append(stim.Flow(input=pauli("Z", row), output=pauli("Z", row)))
    for check, row in enumerate(code.hx):
        flows.append(stim.Flow(input=pauli("X", row), output=nothing, measurements=[cz + check]))
        flows.append(stim.Flow(input=pauli("X", row), output=pauli("X", row)))
    for kind, operators in (("X", lx), ("Z", lz)):
        flows.extend(stim.Flow(input=pauli(kind, r), output=pauli(kind, r)) for r in operators)
    return flows


def reads_the_checks(code: catalogue.Code, schedule: Schedule = PAPER) -> bool:
    """Whether one noiseless cycle measures exactly the code's checks and disturbs nothing else
    (signs apart: `has_all_flows` is asked about the Paulis only)."""
    circuit = stim.Circuit()
    circuit.append("R", registers(code).z_helpers)
    circuit += cycle(code, 0.0, schedule)
    return circuit.has_all_flows(cycle_flows(code), unsigned=True)


# --- the circuit's distance -----------------------------------------------------------------------


def distance_bound(
    code: catalogue.Code,
    rounds: int,
    basis: str = "Z",
    *,
    schedule: Schedule = PAPER,
    most_detectors: int = 6,
    most_degree: int = 6,
    only_cancelling: bool = True,
) -> tuple[int, list]:
    """An upper bound on the circuit's distance: the size of a set of faults that trips no
    detector and changes something stored, found by Stim's search, with the faults themselves.

    The search is cut short by its three limits (the most detectors left tripped while it works,
    the most detectors one fault may trip, and whether a step may only cancel), so what it
    returns is a real undetected error but perhaps not the smallest: on these codes, cut as
    short as the defaults cut it, it stops well above `distance_bound_by_decoding`. It looks
    only at the basis's own kind of check, which loses nothing: every fault has a twin (its X
    part alone, for bit flips) that does the same to those checks and nothing to the others."""
    circuit = memory(code, rounds, 0.001, basis, schedule=schedule, detectors="own")
    found = circuit.search_for_undetectable_logical_errors(
        dont_explore_detection_event_sets_with_size_above=most_detectors,
        dont_explore_edges_with_degree_above=most_degree,
        dont_explore_edges_increasing_symptom_degree=only_cancelling,
        canonicalize_circuit_errors=True,
    )
    return len(found), found


def distance_bound_by_decoding(
    code: catalogue.Code,
    rounds: int,
    basis: str = "Z",
    *,
    schedule: Schedule = PAPER,
    seconds: float = 60.0,
    most_trials: int = 1_000_000,
    seed: int = 0,
    max_iter: int = 100,
    osd_order: int = 10,
    splits: int = 30,
) -> tuple[int, np.ndarray, int]:
    """An upper bound on the circuit's distance by decoding, which is how the paper finds its
    own: (the size of the smallest set of faults found that trips no detector and changes
    something stored, the faults as columns of the basis's decoding problem, the number of
    trials made).

    A trial has two steps. The first is the paper's: take a random sum of the rows that say
    which faults change the stored qubits and of the detectors' rows, add it to the detectors'
    matrix as one more row, and ask BP-OSD for few faults that trip no detector but meet that
    row oddly. The second mends what the first found, when it is within three of the best so
    far: take about half of its faults, ask the decoder for the fewest faults that trip the same
    detectors as that half, and put those in the half's place. The detectors stay untripped, and
    the result is kept when it still changes something stored and has fewer faults; this is
    tried on up to `splits` random halves, and again after each success.

    Whatever either step gives is checked here to trip no detector and to change something
    stored, so the bound is sound however well or badly the search did. A set found for some
    number of cycles is also one for any larger number: put it in the last cycles, where the
    cycles before leave the data as the start did."""
    circuit = memory(code, rounds, 0.001, basis, schedule=schedule, detectors="own")
    (problem,) = problems(circuit.detector_error_model())
    check, flips = problem.check.tocsr(), problem.flips.tocsr()
    check_rows, flip_rows = check.toarray(), flips.toarray()
    rng = np.random.default_rng(seed)
    wanted = np.zeros(check.shape[0] + 1, dtype=np.uint8)
    wanted[-1] = 1
    settings = {"error_rate": 0.01, "bp_method": "minimum_sum", "ms_scaling_factor": 0.0,
                "osd_method": "OSD_CS", "osd_order": osd_order}  # fmt: skip
    mender = BpOsdDecoder(check, max_iter=2 * max_iter, **settings)

    def undetected(faults: np.ndarray) -> bool:
        return not (check.dot(faults) & 1).any() and bool((flips.dot(faults) & 1).any())

    def mended(faults: np.ndarray) -> np.ndarray:
        tries = 0
        while tries < splits:
            tries += 1
            support = np.flatnonzero(faults)
            size = int(rng.integers(max(1, support.size // 2 - 1), support.size // 2 + 2))
            half = np.zeros_like(faults)
            half[rng.choice(support, size=min(size, support.size - 1), replace=False)] = 1
            other = faults ^ half ^ mender.decode(check.dot(half) & 1)
            if other.sum() < support.size and undetected(other):
                faults, tries = other, 0
        return faults

    best, best_faults, trials = None, None, 0
    began = time.perf_counter()
    while trials < most_trials and time.perf_counter() - began < seconds:
        chosen = rng.integers(0, 2, size=flip_rows.shape[0])
        if not chosen.any():
            continue
        trials += 1
        row = (chosen @ flip_rows + rng.integers(0, 2, size=check_rows.shape[0]) @ check_rows) & 1
        matrix = sparse.vstack([check, sparse.csr_matrix(row.astype(np.uint8))]).tocsr()
        faults = BpOsdDecoder(matrix, max_iter=max_iter, **settings).decode(wanted)
        if not undetected(faults):
            continue  # not an undetected error that changes something: no use as a bound
        if best is None or faults.sum() <= best + 3:
            faults = mended(faults.astype(np.uint8))
        if best is None or faults.sum() < best:
            best, best_faults = int(faults.sum()), np.flatnonzero(faults)
    assert best is not None and undetected(np.bincount(best_faults, minlength=check.shape[1]))
    return best, best_faults, trials


# --- from Stim's error model to a decoding problem ------------------------------------------------


@dataclass(frozen=True)
class Problem:
    """One decoding problem: `check[d, f]` is 1 when fault f trips detector `detectors[d]`,
    `flips[o, f]` is 1 when it changes observable `observables[o]`, and `priors[f]` is its
    probability. Faults that look alike here have been merged into one."""

    check: sparse.csc_matrix
    flips: sparse.csc_matrix
    priors: np.ndarray
    detectors: np.ndarray
    observables: np.ndarray


def _faults(dem: stim.DetectorErrorModel) -> list[tuple[float, frozenset, frozenset]]:
    """(probability, detectors, observables) of each error of a Stim error model."""
    out = []
    for instruction in dem.flattened():
        if instruction.type != "error":
            continue
        tripped: set[int] = set()
        changed: set[int] = set()
        for target in instruction.targets_copy():
            if target.is_relative_detector_id():
                tripped ^= {target.val}
            elif target.is_logical_observable_id():
                changed ^= {target.val}
        out.append((instruction.args_copy()[0], frozenset(tripped), frozenset(changed)))
    return out


def _problem(faults, detectors: np.ndarray, observables: np.ndarray) -> Problem:
    """The problem that sees only these detectors and observables. A fault is cut down to what
    it does to them; faults that then do the same are one fault, happening when an odd number of
    them does; a fault that does nothing to them is dropped."""
    row = {int(d): i for i, d in enumerate(detectors)}
    obs = {int(o): i for i, o in enumerate(observables)}
    merged: dict[tuple, float] = {}
    for p, tripped, changed in faults:
        key = (
            tuple(sorted(row[d] for d in tripped if d in row)),
            tuple(sorted(obs[o] for o in changed if o in obs)),
        )
        if key[0] or key[1]:
            q = merged.get(key, 0.0)
            merged[key] = q * (1 - p) + p * (1 - q)
    keys = list(merged)

    def matrix(part: int, height: int) -> sparse.csc_matrix:
        rows = [r for key in keys for r in key[part]]
        columns = [f for f, key in enumerate(keys) for _ in key[part]]
        ones = np.ones(len(rows), dtype=np.uint8)
        return sparse.csc_matrix((ones, (rows, columns)), shape=(height, len(keys)))

    priors = np.array([merged[key] for key in keys])
    return Problem(matrix(0, len(row)), matrix(1, len(obs)), priors, detectors, observables)


def problems(dem: stim.DetectorErrorModel, apart: bool = True) -> list[Problem]:
    """The decoding problems of an error model made from `memory`.

    apart=True gives one problem for each kind of error, as the paper decodes: the detectors of
    the Z-type checks with the observables that bit flips change, and the detectors of the
    X-type checks with the observables that phase flips change. Which observables go with which
    kind is read off the model: a fault that trips detectors of one kind only changes only that
    kind's observables. A kind with no observable to guess (the X-type checks' detectors in a Z
    experiment) gives no problem, and an observable that no fault changes (there is no noise) is
    in none. apart=False gives the one problem with everything in it."""
    faults = _faults(dem)
    everything = np.arange(dem.num_detectors), np.arange(dem.num_observables)
    if not apart:
        return [_problem(faults, *everything)]
    coordinates = dem.get_detector_coordinates()
    kind = np.array([int(coordinates[d][2]) for d in range(dem.num_detectors)])
    belongs: dict[int, set[int]] = {o: set() for o in range(dem.num_observables)}
    for _, tripped, changed in faults:
        kinds = {int(kind[d]) for d in tripped}
        if len(kinds) == 1:
            for o in changed:
                belongs[o] |= kinds
    assert all(len(kinds) <= 1 for kinds in belongs.values()), "an observable of two kinds"
    out = []
    for this in (Z_KIND, X_KIND):
        observables = np.array([o for o, kinds in belongs.items() if kinds == {this}], dtype=int)
        if observables.size:
            out.append(_problem(faults, np.flatnonzero(kind == this), observables))
    return out


# --- the decoder ----------------------------------------------------------------------------------


@dataclass(frozen=True)
class Settings:
    """What the `ldpc` library's BP-OSD is told. The defaults are the authors' script's.

    max_iter: the most rounds of belief propagation before the repair step takes over.
    ms_scaling_factor: what min-sum messages are multiplied by; 0 means 1 - 2^-iteration.
    osd_method, osd_order: the repair. "OSD_CS" with order 7 is the paper's combination sweep;
        "OSD_0" is the plain repair with no search, which is faster."""

    max_iter: int = 10_000
    bp_method: str = "minimum_sum"
    ms_scaling_factor: float = 0.0
    schedule: str = "parallel"
    osd_method: str = "OSD_CS"
    osd_order: int = 7


PAPER_DECODER = Settings()


class Decoder:
    """BP-OSD for one error model: `decode` turns detection events into a guess at the
    observables. `settled` counts the decodings belief propagation finished by itself and
    `repaired` those that needed the ordered-statistics step; shots with no detection event are
    counted in neither."""

    def __init__(
        self,
        dem: stim.DetectorErrorModel,
        settings: Settings = PAPER_DECODER,
        apart: bool = True,
    ):
        self.problems = problems(dem, apart)
        self.num_detectors, self.num_observables = dem.num_detectors, dem.num_observables
        self.settled = self.repaired = 0
        self._decoders = [
            BpOsdDecoder(
                problem.check,
                error_channel=list(problem.priors),
                max_iter=settings.max_iter,
                bp_method=settings.bp_method,
                ms_scaling_factor=settings.ms_scaling_factor,
                schedule=settings.schedule,
                osd_method=settings.osd_method,
                osd_order=settings.osd_order,
            )
            for problem in self.problems
        ]

    def decode(self, detection_events: np.ndarray) -> np.ndarray:
        """(shots, observables) guesses for (shots, detectors) detection events."""
        events = np.asarray(detection_events, dtype=np.uint8)
        assert events.ndim == 2 and events.shape[1] == self.num_detectors, events.shape
        guess = np.zeros((events.shape[0], self.num_observables), dtype=np.uint8)
        for problem, decoder in zip(self.problems, self._decoders, strict=True):
            flips = problem.flips.tocsr()
            for shot, syndrome in enumerate(np.ascontiguousarray(events[:, problem.detectors])):
                if not syndrome.any():
                    continue  # nothing seen: belief propagation would answer "no fault" at once
                faults = decoder.decode(syndrome)
                self.settled += bool(decoder.converge)
                self.repaired += not decoder.converge
                guess[shot, problem.observables] = flips.dot(faults) & 1
        return guess


class _Compiled(sinter.CompiledDecoder):
    def __init__(self, decoder: Decoder):
        self.decoder = decoder

    def decode_shots_bit_packed(self, *, bit_packed_detection_event_data: np.ndarray) -> np.ndarray:
        count = self.decoder.num_detectors
        events = np.unpackbits(bit_packed_detection_event_data, axis=1, bitorder="little")
        return np.packbits(self.decoder.decode(events[:, :count]), axis=1, bitorder="little")


class BpOsd(sinter.Decoder):
    """The same decoder for sinter: `sinter.collect(..., decoders=["bposd"],
    custom_decoders={"bposd": BpOsd(settings)}, num_workers=1)`."""

    def __init__(self, settings: Settings = PAPER_DECODER, apart: bool = True):
        self.settings, self.apart = settings, apart

    def compile_decoder_for_dem(self, *, dem: stim.DetectorErrorModel) -> sinter.CompiledDecoder:
        return _Compiled(Decoder(dem, self.settings, self.apart))


# --- running it -----------------------------------------------------------------------------------


@dataclass(frozen=True)
class Result:
    """A run. A shot fails when the decoder's guess is wrong about any observable. `by_kind`
    counts the failures of each decoding problem, bit flips first; in a "both" experiment a shot
    can fail in both, so they can add up to more than `failures`."""

    shots: int
    failures: int
    by_kind: tuple[int, ...]
    model_seconds: float  # making Stim's error model and the decoder, once
    sample_seconds: float
    decode_seconds: float
    settled: int  # decodings belief propagation finished by itself
    repaired: int  # decodings that needed the ordered-statistics step


def run(
    circuit: stim.Circuit,
    shots: int,
    settings: Settings = PAPER_DECODER,
    *,
    apart: bool = True,
    seed: int | None = None,
) -> Result:
    """Sample a circuit and decode every shot, on one thread."""
    began = time.perf_counter()
    decoder = Decoder(circuit.detector_error_model(), settings, apart)
    sampler = circuit.compile_detector_sampler(seed=seed)
    built = time.perf_counter()
    events, actual = sampler.sample(shots, separate_observables=True)
    sampled = time.perf_counter()
    wrong = decoder.decode(events) != actual
    decoded = time.perf_counter()
    by_kind = tuple(int(wrong[:, pr.observables].any(axis=1).sum()) for pr in decoder.problems)
    return Result(
        shots=shots,
        failures=int(wrong.any(axis=1).sum()),
        by_kind=by_kind,
        model_seconds=built - began,
        sample_seconds=sampled - built,
        decode_seconds=decoded - sampled,
        settled=decoder.settled,
        repaired=decoder.repaired,
    )


def per_cycle(failures: float, shots: float, cycles: int) -> float:
    """The paper's rate: the chance per cycle that the block fails, from the chance over a run."""
    return 1.0 - (1.0 - failures / shots) ** (1.0 / cycles)


def per_stored_qubit(rate: float, k: int) -> float:
    """PREDICTIONS.md's rate: a block's failure rate shared among its k stored qubits."""
    return 1.0 - (1.0 - rate) ** (1.0 / k)


def paper_rate(name: str, p: float) -> dict:
    """What the paper gives for a code ("72-12-6", ...) at noise p: its fitted curve
    p^(d_circ / 2) exp(c0 + c1 p + c2 p^2), and the point read off its figure if there is one."""
    table = json.loads(PUBLISHED_JSON.read_text())["bicycle_circuit_noise"]
    row = next(code for code in table["codes"] if code["name"] == name)
    fit = p ** (row["d_circ_at_most"] / 2) * np.exp(row["c0"] + row["c1"] * p + row["c2"] * p * p)
    point = {q: rate for q, rate in table["measured_points"][name]}.get(p)
    return {"fit": float(fit), "point": point, "d_circ_at_most": row["d_circ_at_most"]}


# --- the command line -----------------------------------------------------------------------------


def _check(names: list[str]) -> None:
    orders = len(sound_orders())
    print(f"sound orders of the paper's shape: {orders} (the paper: 936)")
    assert orders == 936 and order_is_sound(PAPER)
    for name in names:
        code = catalogue.get(name)
        began = time.perf_counter()
        assert reads_the_checks(code), f"{name}: a cycle does not read the checks"
        faults = places(cycle(code, 0.001))
        n = code.n
        assert faults == {"cnot": 6 * n, "wait": 2 * n, "prepare": n, "measure": n}, faults
        sizes = []
        for basis in ("Z", "X", "both"):
            circuit = memory(code, 3, 0.001, basis)
            dem = circuit.detector_error_model()  # Stim refuses a detector that is not fixed
            quiet = memory(code, 3, 0.0, basis).compile_detector_sampler(seed=5)
            events, flipped = quiet.sample(64, separate_observables=True)
            assert not events.any() and not flipped.any(), f"{name} {basis}: not quiet"
            sizes.append(f"{basis}: {dem.num_detectors} detectors, {dem.num_errors} faults")
        print(f"{name:22s} reads its checks; {'; '.join(sizes)}; "
              f"{time.perf_counter() - began:.1f} s", flush=True)  # fmt: skip


def _distance(args) -> None:
    code = catalogue.get(args.name)
    rounds = args.rounds or code.d
    for basis in ("Z", "X"):
        began = time.perf_counter()
        if args.by_decoding:
            size, _, trials = distance_bound_by_decoding(
                code, rounds, basis, seconds=args.seconds, seed=args.seed
            )
            how = f"by decoding, {trials} trials"
        else:
            size, _ = distance_bound(
                code, rounds, basis, most_detectors=args.most_detectors,
                most_degree=args.most_degree, only_cancelling=not args.any_step,
            )  # fmt: skip
            how = "by Stim's search"
        print(f"{args.name} {basis} basis, {rounds} cycles: circuit distance at most {size} "
              f"({how}, {time.perf_counter() - began:.0f} s)", flush=True)  # fmt: skip


def _report(label: str, result: Result, cycles: int) -> None:
    rate = per_cycle(result.failures, result.shots, cycles)
    spread = rate / max(result.failures, 1) ** 0.5
    print(
        f"{label}: {result.failures} of {result.shots} failed (by kind {result.by_kind}); "
        f"per cycle {rate:.3e} +- {spread:.1e}; a shot: sample "
        f"{result.sample_seconds / result.shots * 1e3:.3f} ms, decode "
        f"{result.decode_seconds / result.shots * 1e3:.2f} ms; settled by belief propagation "
        f"{result.settled}, repaired {result.repaired}; model {result.model_seconds:.1f} s",
        flush=True,
    )


def _settings(args) -> Settings:
    return Settings(
        max_iter=args.max_iter,
        ms_scaling_factor=args.scaling,
        osd_method=args.osd_method,
        osd_order=args.osd_order,
    )


def _compare(args) -> None:
    code = catalogue.get("bicycle-72-12-6")
    for p in args.p:
        circuit = memory(code, code.d, p, "both", extra_cycle=True)
        result = run(circuit, args.shots, _settings(args), seed=args.seed)
        _report(f"[[72,12,6]] p={p}, {code.d} cycles and one noiseless", result, code.d)
        print(f"    the paper: {paper_rate('72-12-6', p)}", flush=True)


def _timing(args) -> None:
    code = catalogue.get(args.name)
    rounds = args.rounds or code.d
    for p in args.p:
        circuit = memory(code, rounds, p, args.basis, extra_cycle=args.extra_cycle)
        result = run(circuit, args.shots, _settings(args), apart=not args.together, seed=args.seed)
        _report(f"{args.name} p={p} basis {args.basis}, {rounds} cycles", result, rounds)


def main(argv: list[str] | None = None) -> None:
    parser = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    commands = parser.add_subparsers(dest="command", required=True)
    check = commands.add_parser("check", help="structural checks of every circuit")
    check.add_argument("names", nargs="*")
    distance = commands.add_parser("distance", help="a bound on the circuit's distance")
    distance.add_argument("name")
    distance.add_argument("--rounds", type=int, default=0)
    distance.add_argument("--most-detectors", type=int, default=6)
    distance.add_argument("--most-degree", type=int, default=6)
    distance.add_argument("--any-step", action="store_true")
    distance.add_argument("--by-decoding", action="store_true")
    distance.add_argument("--seconds", type=float, default=60.0)
    distance.add_argument("--seed", type=int, default=0)
    for name in ("compare", "timing"):
        sub = commands.add_parser(name)
        if name == "timing":
            sub.add_argument("name")
            sub.add_argument("--rounds", type=int, default=0)
            sub.add_argument("--basis", default="both")
            sub.add_argument("--extra-cycle", action="store_true")
            sub.add_argument("--together", action="store_true")
        sub.add_argument("--p", type=float, nargs="+", default=[0.003])
        sub.add_argument("--shots", type=int, default=200)
        sub.add_argument("--seed", type=int, default=1)
        sub.add_argument("--max-iter", type=int, default=PAPER_DECODER.max_iter)
        sub.add_argument("--scaling", type=float, default=PAPER_DECODER.ms_scaling_factor)
        sub.add_argument("--osd-method", default=PAPER_DECODER.osd_method)
        sub.add_argument("--osd-order", type=int, default=PAPER_DECODER.osd_order)
    args = parser.parse_args(argv)
    if args.command == "check":
        families = ("bicycle", "two-block")
        every = [n for n in catalogue.names() if catalogue.ENTRIES[n][0] in families]
        _check(args.names or every)
    else:
        {"distance": _distance, "compare": _compare, "timing": _timing}[args.command](args)


if __name__ == "__main__":
    sys.exit(main())
