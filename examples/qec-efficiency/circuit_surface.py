"""Noisy checks for the plain surface codes, on the torus and on closed hyperbolic surfaces.

    python examples/qec-efficiency/circuit_surface.py         # each schedule's depth, and its test
    python examples/qec-efficiency/circuit_surface.py find    # search again for schedules.json

Every circuit here is a Stim circuit for one of the catalogue's surface codes (`toric-*`,
`hyperbolic-*`): the checks are read `rounds` times with noise, then every data qubit is read
without noise. It carries a detector for every comparison of two readings that would agree
without noise, and one observable for each of the k stored qubits.

    code = catalogue.get("hyperbolic-90")
    circuit = noisy_measurement(code, p=0.01, rounds=5, basis="X")           # level A
    circuit = circuit_noise(code, p=0.002, rounds=5, basis="Z", schedule="interleaved")  # level B
    found = run(circuit, Matching(circuit), shots=10_000, seed=1)

**The two bases.** `basis="Z"` stores Z values: the data start as zeros, and at the end the Z-type
operators of the stored qubits (the catalogue's `lz`) are read. Bit flips (X) are what change
them, and the Z-type checks, the cells, are what see bit flips. `basis="X"` is the same with the
kinds exchanged: phase flips, the corners' checks, `lx`. A full account of a code needs both, and
on a hyperbolic surface the two differ, because cells have four sides and five cells meet at a
corner. The kind of check that sees the flips that matter is called the run's *own* kind below.

**Level A: noisy measurement.** Before each round every data qubit suffers an X flip with
probability p and, independently, a Z flip with probability p; then every check is read at once,
and each outcome is reported wrongly with probability p. There are no circuit faults. After
`rounds` such rounds the data are read perfectly, which amounts to one more round without noise.
This is the noise of the published thresholds for hyperbolic surface codes. The two kinds of flip
never meet at this level, so by default only the run's own kind of check and flip is put in the
circuit (`kinds="own"`); `kinds="both"` puts in everything, and the tests show the other half
changes nothing.

**Level B: circuit noise.** Every check has a helper qubit. A corner's helper is prepared in |+>,
is the control of a CNOT onto each of the corner's qubits, and is read in the X basis. A cell's
helper is prepared in |0>, is the target of a CNOT from each of the cell's qubits, and is read in
the Z basis. A round is a fixed number of steps; in each step a qubit does at most one thing. The
noise, at one rate p, is the bicycle circuits': after every CNOT a two-qubit depolarising fault
(`DEPOLARIZE2`); on every qubit that waits through a step a one-qubit one (`DEPOLARIZE1`); a flip
after every preparation and before every reading (`X_ERROR` for |0> and Z readings, `Z_ERROR` for
|+> and X readings). A data qubit waits whenever it is in no CNOT, the steps in which helpers are
prepared or read included. A helper can wait only between its own preparation and reading. The
data's own preparation at the start and reading at the end are without noise.

**The schedules.** A schedule says in which step each CNOT happens (`Schedule`).

- `one-kind-at-a-time`: all the cells' checks, then all the corners'. Works on any surface. The
  CNOTs of one kind are put in as few layers as that kind's heaviest check has qubits (a colouring
  of the links between helpers and qubits, which a bipartite graph always allows). A round takes
  a + b + 2 steps where a is the sides of a cell and b the cells at a corner: 10 on the torus, 11
  on the hyperbolic squares, 12 on the hexagons. The reading of one kind shares a step with the
  preparation of the other, so `rounds` rounds take `rounds` times that, plus one last reading.
- `interleaved`: both kinds at once, in T layers, T + 2 steps a round. On the torus T = 4 and the
  round has 6 steps, the usual surface-code cycle. Elsewhere it is found by search and kept only
  if it passes the test below; `schedule_for` raises if none was found.

**Why a schedule is valid** (`assert_valid` tests exactly this, on every circuit built). Say a
corner's helper is a and a cell's helper is b. The rule: *for every corner and every cell, the
number of qubits they share on which the corner's CNOT comes before the cell's is even.* Proof.
Follow the operator read at the end, X on a, backwards through the round. Passing the CNOT from a
onto q it picks up X on q. That X on q passes unchanged through other corners' CNOTs onto q, and
picks up X on b at each earlier CNOT from q onto a cell's helper b. X on b picks up nothing more.
So what is read is X on a, times X on the corner's qubits, times X on b once for each shared qubit
where the cell came first. a starts in |+>, so its X is 1. b starts in |0>, so a leftover X on b
makes the outcome a coin toss; with an even count nothing is left over and what is read is the
corner's check exactly. The count where the cell came first is even exactly when the count where
the corner came first is, since they share an even number. Run the same argument for Z on b and
the same condition comes out. Last, the data: a product of X on data qubits that every cell's
check agrees with passes through the round unchanged, because each cell's helper meets it an even
number of times; so the checks and the stored qubits' operators come out as they went in. Doing
one kind at a time passes the rule trivially: the corner never comes first. The tests confirm
both schedules with Stim's stabiliser flows, signs included.

**Decoders.** Both are made from the circuit's detector error model: the list of single faults,
each with the detectors it trips and the stored qubits it changes.

- `Matching` (PyMatching) needs every fault to trip one or two detectors. At level A every fault
  does. At level B some trip more: a Y fault trips both kinds, and a fault on a helper in the
  middle of its CNOTs spreads to several data qubits. Stim splits each such fault into pieces
  that trip one or two detectors of one kind, and matching then treats the pieces as separate
  faults: it is blind to their coming together. `fault_sizes` counts them.
- `BpOsd` (the `ldpc` package: belief propagation, then ordered-statistics repair) takes the
  faults as they are. `kinds="own"` shows it only the run's own kind of detector, which is how
  the bicycle codes' authors decode; `kinds="both"` shows it everything.

Qubits are numbered data first (the catalogue's order), then the cells' helpers, then the
corners'. A detector's coordinates are (check, round, kind, own): kind is 0 for a cell and 1 for a
corner, and own is 1 when the check is of the run's own kind.
"""

from __future__ import annotations

import functools
import itertools
import json
import sys
import time
from dataclasses import dataclass, field
from pathlib import Path

import numpy as np
import stim
from scipy import sparse

HERE = Path(__file__).resolve().parent
if str(HERE) not in sys.path:
    sys.path.insert(0, str(HERE))

import catalogue  # noqa: E402

SCHEDULES = ("one-kind-at-a-time", "interleaved")
SCHEDULES_JSON = HERE / "schedules.json"  # interleaved schedules found by search
KIND_NUMBER = {"Z": 0, "X": 1}  # a detector's third coordinate: cells' checks, corners' checks

# Belief propagation as the rest of this directory runs it (capacity.py): min-sum, every message
# at once, scaling factor 0.625, then a combination sweep of order 10.
BELIEF = {
    "bp_method": "minimum_sum",
    "ms_scaling_factor": 0.625,
    "max_iter": 100,
    "schedule": "parallel",
    "osd_method": "OSD_CS",
    "osd_order": 10,
}


# --- schedules ------------------------------------------------------------------------------------


@dataclass(frozen=True, eq=False)
class Schedule:
    """In which step of a round each thing happens. Steps are numbered from 0.

    `x_step` has the shape of the catalogue's `meta["x_order"]`: the step of the CNOT from corner
    v's helper onto qubit `x_order[v][i]`. `z_step` has the shape of `meta["z_order"]`: the step
    of the CNOT from qubit `z_order[c][s]` onto cell c's helper. `prepare[kind]` and
    `measure[kind]` are the steps in which that kind's helpers ("Z" the cells', "X" the corners')
    are prepared and read; a reading in step `steps` shares its step with step 0 of the next
    round, and after the last round is a step of its own."""

    name: str
    steps: int
    x_step: np.ndarray = field(repr=False)
    z_step: np.ndarray = field(repr=False)
    prepare: dict = field(repr=False)
    measure: dict = field(repr=False)

    @property
    def layers(self) -> int:
        """The steps of a round that hold CNOTs."""
        return len(np.union1d(self.x_step, self.z_step))


def _coloured(order: np.ndarray) -> np.ndarray:
    """A layer for every CNOT of one kind, so that no helper and no qubit is in two CNOTs of a
    layer, using as few layers as the busiest of them has CNOTs.

    `order[c]` lists check c's qubits and the answer has the same shape. The links between
    helpers and qubits form a graph with helpers on one side and qubits on the other, and such a
    graph can always be coloured with as many colours as its busiest node has links. The method
    is the textbook one. To colour the link from helper c to qubit q, take a colour a free at c
    and a colour b free at q. If a is taken at q, walk from q along links coloured a, b, a, ...
    and exchange the two colours along the walk. The walk reaches helpers only over links
    coloured a, and c has none, so it never reaches c; afterwards a is free at both ends."""
    checks, weight = order.shape
    busiest = max(weight, int(np.bincount(order.reshape(-1)).max()))
    layer = np.full(order.shape, -1, dtype=np.int64)
    at_check: list[dict[int, int]] = [{} for _ in range(checks)]  # colour -> place in order[c]
    at_qubit: dict[int, dict[int, tuple[int, int]]] = {}  # qubit -> colour -> (check, place)
    for c in range(checks):
        for i in range(weight):
            q = int(order[c, i])
            here = at_qubit.setdefault(q, {})
            a = next(x for x in range(busiest) if x not in at_check[c])
            if a in here:
                b = next(x for x in range(busiest) if x not in here)
                walk, node, colour, on_qubit = [], q, a, True
                while True:
                    if on_qubit:
                        link = at_qubit[node].get(colour)
                        if link is None:
                            break
                        node = link[0]
                    else:
                        place = at_check[node].get(colour)
                        if place is None:
                            break
                        link = (node, place)
                        node = int(order[link])
                    walk.append((link, colour))
                    on_qubit, colour = not on_qubit, a + b - colour
                for (cc, ii), colour in walk:
                    del at_check[cc][colour]
                    del at_qubit[int(order[cc, ii])][colour]
                for (cc, ii), colour in walk:
                    at_check[cc][a + b - colour] = ii
                    at_qubit[int(order[cc, ii])][a + b - colour] = (cc, ii)
                    layer[cc, ii] = a + b - colour
            at_check[c][a] = i
            here[a] = (c, i)
            layer[c, i] = a
    assert layer.min() >= 0 and layer.max() < busiest
    return layer


def one_kind_at_a_time(code: catalogue.Code) -> Schedule:
    """All the cells' checks, then all the corners'. Valid on any surface (module docstring).

    Step 0 prepares the cells' helpers; steps 1 to a hold their CNOTs; step a + 1 reads them and
    prepares the corners' helpers; steps a + 2 to a + b + 1 hold the corners' CNOTs; the corners'
    helpers are read in the next round's step 0."""
    z_layer = _coloured(code.meta["z_order"])
    x_layer = _coloured(code.meta["x_order"])
    a, b = int(z_layer.max()) + 1, int(x_layer.max()) + 1
    return Schedule(
        name="one-kind-at-a-time",
        steps=a + b + 2,
        x_step=x_layer + a + 2,
        z_step=z_layer + 1,
        prepare={"Z": 0, "X": a + 1},
        measure={"Z": a + 1, "X": a + b + 2},
    )


def _together(name: str, x_layer: np.ndarray, z_layer: np.ndarray) -> Schedule:
    """Both kinds at once: every helper prepared in step 0 and read in the last step."""
    layers = int(max(x_layer.max(), z_layer.max())) + 1
    both = {"Z": 0, "X": 0}
    return Schedule(
        name, layers + 2, x_layer + 1, z_layer + 1, both, dict.fromkeys(both, layers + 1)
    )


def _by_one_rule(code: catalogue.Code) -> Schedule | None:
    """An interleaved schedule that treats every cell alike and every corner alike, or None.

    A cell's CNOT is named by which of the cell's sides the qubit is. A corner's CNOT is named
    the same way, by the side of the cell that starts at the corner along that qubit (the
    catalogue's `x_sides`). Where every corner's names are all different, as on the torus, where
    they amount to the four compass directions, a rule is two lists: the layer of each name for a
    cell, and for a corner. Every pair of lists is tried and the first valid one taken. On the
    torus the usual order of the surface code's CNOTs is among them, so one is always found."""
    x_names = code.meta["x_sides"][:, :, 1]
    sides = code.meta["z_order"].shape[1]
    if x_names.shape[1] != sides or (np.sort(x_names, axis=1) != np.arange(sides)).any():
        return None
    z_names = np.broadcast_to(np.arange(sides), code.meta["z_order"].shape)
    for for_cell in itertools.permutations(range(sides)):
        for for_corner in itertools.permutations(range(sides)):
            plan = _together(
                "interleaved", np.array(for_corner)[x_names], np.array(for_cell)[z_names]
            )
            if not broken(code, plan):
                return plan
    return None


def find_interleaved(
    code: catalogue.Code, layers: int | None = None, seed: int = 0, tries: int = 20_000_000
) -> Schedule | None:
    """Search for an interleaved schedule in `layers` layers (by default the fewest there could
    be: as many as the heaviest check has qubits). None when the search gives up.

    Every helper starts with its CNOTs in different layers picked at random. Two things can then
    be wrong: a data qubit in two CNOTs of one layer, and a corner and a cell where the corner
    comes first on an odd number of shared qubits. The search picks one wrong thing at random, a
    helper it involves, and gives two of that helper's CNOTs each other's layers (or moves one to
    a layer the helper does not use), whichever leaves the fewest things wrong round that helper,
    ties broken at random; one move in fifty is made at random to get out of ruts. It stops when
    nothing is wrong. Nothing here needs to be believed: what comes out is put to `broken`."""
    import random

    rng = random.Random(seed)
    order = code.meta["x_order"].tolist() + code.meta["z_order"].tolist()
    corners = code.meta["x_order"].shape[0]
    layers = layers or max(len(row) for row in order)
    layer = [rng.sample(range(layers), len(row)) for row in order]
    at: list[list[tuple[int, int]]] = [[] for _ in range(code.n)]  # qubit -> (helper, place)
    for h, row in enumerate(order):
        for i, q in enumerate(row):
            at[q].append((h, i))
    shared: dict[tuple[int, int], list[tuple[int, int]]] = {}  # (corner, cell) -> their places
    for links in at:
        for v, i in links:
            for c, j in links:
                if v < corners <= c:
                    shared.setdefault((v, c), []).append((i, j))
    pairs = list(shared)
    places = [shared[pair] for pair in pairs]
    pairs_of: list[list[int]] = [[] for _ in order]
    for number, (v, c) in enumerate(pairs):
        pairs_of[v].append(number)
        pairs_of[c].append(number)

    def crowded(q: int) -> int:
        used = [layer[h][i] for h, i in at[q]]
        return len(used) - len(set(used))

    def odd(number: int) -> int:
        v, c = pairs[number]
        return sum(layer[v][i] < layer[c][j] for i, j in places[number]) & 1

    def wrong_round(h: int) -> int:
        return sum(map(crowded, order[h])) + sum(map(odd, pairs_of[h]))

    bad_qubits = {q for q in range(code.n) if crowded(q)}
    bad_pairs = {number for number in range(len(pairs)) if odd(number)}
    for _ in range(tries):
        if not bad_qubits and not bad_pairs:
            plan = _together("interleaved", np.array(layer[:corners]), np.array(layer[corners:]))
            return None if broken(code, plan) else plan
        if bad_qubits and (not bad_pairs or rng.random() < 0.5):
            h = rng.choice(at[rng.choice(sorted(bad_qubits))])[0]
        else:
            h = rng.choice(pairs[rng.choice(sorted(bad_pairs))])
        mine = layer[h]
        unused = [x for x in range(layers) if x not in mine]
        # A move is a list of (place, its new layer): an exchange, or one CNOT to an unused layer.
        moves = [
            ((i, mine[j]), (j, mine[i])) for i, j in itertools.combinations(range(len(mine)), 2)
        ]
        moves += [((i, x),) for i in range(len(mine)) for x in unused]
        if rng.random() < 0.02:
            best = [rng.choice(moves)]
        else:
            least, best = None, []
            for move in moves:
                back = [(i, mine[i]) for i, _ in move]
                for i, x in move:
                    mine[i] = x
                left = wrong_round(h)
                for i, x in back:
                    mine[i] = x
                if least is None or left < least:
                    least, best = left, [move]
                elif left == least:
                    best.append(move)
        for i, x in rng.choice(best):
            mine[i] = x
        for q in order[h]:
            (bad_qubits.add if crowded(q) else bad_qubits.discard)(q)
        for number in pairs_of[h]:
            (bad_pairs.add if odd(number) else bad_pairs.discard)(number)
    return None


def _from_file(code: catalogue.Code) -> Schedule | None:
    """The interleaved schedule kept for this code in schedules.json, or None. The file is only
    a record of what `find_interleaved` found; whatever it holds is tested before it is used."""
    if not SCHEDULES_JSON.exists():
        return None
    kept = json.loads(SCHEDULES_JSON.read_text()).get(code.name)
    if kept is None:
        return None
    return _together("interleaved", np.array(kept["x_layer"]), np.array(kept["z_layer"]))


def keep_interleaved(names: list[str], seed: int = 0) -> None:
    """Search for an interleaved schedule for each named code and keep it in schedules.json."""
    kept = json.loads(SCHEDULES_JSON.read_text()) if SCHEDULES_JSON.exists() else {}
    for name in names:
        code = catalogue.get(name)
        began = time.time()
        plan = find_interleaved(code, seed=seed)
        if plan is None:
            print(f"{name}: no schedule found in {time.time() - began:.0f} s", flush=True)
            continue
        assert_valid(code, plan)
        kept[name] = {
            "layers": plan.layers,
            "seed": seed,
            "x_layer": (plan.x_step - 1).tolist(),
            "z_layer": (plan.z_step - 1).tolist(),
        }
        SCHEDULES_JSON.write_text(json.dumps(kept, separators=(",", ":")) + "\n")
        print(f"{name}: {plan.layers} layers, found in {time.time() - began:.0f} s", flush=True)


@functools.cache
def schedule_for(code: catalogue.Code, how: str = "one-kind-at-a-time") -> Schedule:
    """The schedule of that name for a code, tested before it is returned. An interleaved
    schedule comes from one rule for every cell and corner where there is one (the torus), and
    otherwise from schedules.json, where `keep_interleaved` puts what its search finds."""
    if how not in SCHEDULES:
        raise ValueError(f"no schedule called {how!r}: choose from {SCHEDULES}")
    if code.family not in ("toric", "hyperbolic"):
        raise ValueError(f"{code.name} is not a surface code")
    if how == "one-kind-at-a-time":
        plan = one_kind_at_a_time(code)
    else:
        plan = _by_one_rule(code) or _from_file(code)
    if plan is None:
        raise ValueError(f"no interleaved schedule is known for {code.name}")
    assert_valid(code, plan)
    return plan


def _incidence(order: np.ndarray, step: np.ndarray, n: int, keep: np.ndarray) -> sparse.csr_matrix:
    """A checks x qubits matrix of zeros and ones marking the CNOTs picked out by `keep`."""
    rows = np.broadcast_to(np.arange(order.shape[0])[:, None], order.shape)
    return sparse.csr_matrix(
        (np.ones(int(keep.sum()), dtype=np.int32), (rows[keep], order[keep])),
        shape=(order.shape[0], n),
    )


def broken(code: catalogue.Code, plan: Schedule) -> list[str]:
    """Everything wrong with a schedule for this code; an empty list when it is valid.

    The module docstring proves that a round measures exactly the code's checks when (1) each
    helper is prepared before its CNOTs and read after them, (2) no helper and no data qubit is in
    two CNOTs of one step, and (3) for every corner and every cell, the corner's CNOT comes before
    the cell's on an even number of the qubits they share."""
    n = code.n
    x_order, z_order = code.meta["x_order"], code.meta["z_order"]
    wrong = []
    if plan.x_step.shape != x_order.shape or plan.z_step.shape != z_order.shape:
        return ["the steps do not have the shape of the checks"]
    for kind, step in (("X", plan.x_step), ("Z", plan.z_step)):
        if not (0 <= plan.prepare[kind] < step.min() and step.max() < plan.measure[kind]):
            wrong.append(f"a {kind}-type helper is used before it is prepared or after it is read")
        if not plan.measure[kind] <= plan.steps:
            wrong.append(f"the {kind}-type helpers are read after the next round has begun")
        if (np.diff(np.sort(step, axis=1), axis=1) == 0).any():
            wrong.append(f"a {kind}-type helper is in two CNOTs of one step")
    qubits = np.concatenate([x_order.reshape(-1), z_order.reshape(-1)])
    steps = np.concatenate([plan.x_step.reshape(-1), plan.z_step.reshape(-1)])
    if len(np.unique(qubits * (plan.steps + 1) + steps)) != len(qubits):
        wrong.append("a data qubit is in two CNOTs of one step")
    # (3): count, for every corner and cell, the shared qubits where the corner's CNOT is first.
    first = sparse.csr_matrix((x_order.shape[0], z_order.shape[0]), dtype=np.int32)
    for step in np.unique(plan.z_step):
        earlier = _incidence(x_order, plan.x_step, n, plan.x_step < step)
        first = first + earlier @ _incidence(z_order, plan.z_step, n, plan.z_step == step).T
    odd = int((first.data & 1).sum())
    if odd:
        wrong.append(f"{odd} pairs of a corner and a cell where the corner comes first oddly often")
    return wrong


def assert_valid(code: catalogue.Code, plan: Schedule) -> None:
    """Raise AssertionError unless a round of this schedule measures exactly the code's checks."""
    wrong = broken(code, plan)
    assert not wrong, f"{code.name}, {plan.name}: " + "; ".join(wrong)


def counts(code: catalogue.Code, plan: Schedule) -> dict:
    """What one round holds: steps, CNOTs, preparations, readings, and the waits of each sort."""
    n, cells, corners = code.n, code.meta["z_order"].shape[0], code.meta["x_order"].shape[0]
    cnots = plan.x_step.size + plan.z_step.size
    helper_waits = sum(
        int(((plan.measure[kind] - plan.prepare[kind] - 1) - step.shape[1]) * step.shape[0])
        for kind, step in (("X", plan.x_step), ("Z", plan.z_step))
    )
    return {
        "steps": plan.steps,
        "cnot_layers": plan.layers,
        "cnots": cnots,
        "preparations": cells + corners,
        "readings": cells + corners,
        "data_waits": plan.steps * n - cnots,
        "helper_waits": helper_waits,
    }


# --- writing circuits -----------------------------------------------------------------------------


def _own(basis: str) -> str:
    if basis not in ("Z", "X"):
        raise ValueError(f"basis must be 'Z' or 'X', not {basis!r}")
    return basis


def _join(qubits) -> str:
    return " ".join(map(str, np.asarray(qubits).reshape(-1).tolist()))


class _Writer:
    """Collects a circuit's lines, and remembers where each batch of readings sits in the record
    so that detectors can point back at them."""

    def __init__(self, code: catalogue.Code, p: float, basis: str):
        if not 0 <= p <= 0.5:
            raise ValueError(f"p = {p} is not a probability between 0 and 1/2")
        if code.family not in ("toric", "hyperbolic"):
            raise ValueError(f"{code.name} is not a surface code")
        self.code, self.p, self.basis = code, float(p), _own(basis)
        self.order = {"Z": code.meta["z_order"], "X": code.meta["x_order"]}
        self.lines: list[str] = []
        self.read = 0  # readings so far
        self.batch: dict[tuple[str, int], int] = {}  # (kind, round) -> its first reading

    def add(self, name: str, qubits, noise: bool = False) -> None:
        """One instruction on these qubits. A noise instruction carries p and is left out at
        p = 0, so that a noiseless circuit holds no noise at all."""
        if len(qubits) == 0 or (noise and self.p == 0):
            return
        self.lines.append(
            f"{name}({self.p!r}) {_join(qubits)}" if noise else f"{name} {_join(qubits)}"
        )

    def reading(self, kind: str, round_: int, detect: bool = True) -> None:
        """Note that a batch of readings, one for each check of a kind in order, has just been
        written, and write its detectors: each reading against the same check's reading a round
        before. In round 0 only the run's own kind has a detector, the reading itself: the data
        start in a state where those checks are sure to read 0, and the other kind's first
        readings are coin tosses."""
        count = self.order[kind].shape[0]
        self.batch[(kind, round_)] = self.read
        self.read += count
        if not detect:
            return
        own = int(kind == self.basis)
        tag = f"{round_},{KIND_NUMBER[kind]},{own}"
        now = self.read - self.batch[(kind, round_)]
        if round_ == 0:
            if own:
                self.lines += [f"DETECTOR({i},{tag}) rec[-{now - i}]" for i in range(count)]
            return
        before = self.read - self.batch[(kind, round_ - 1)]
        self.lines += [
            f"DETECTOR({i},{tag}) rec[-{now - i}] rec[-{before - i}]" for i in range(count)
        ]

    def finish(self, rounds: int) -> stim.Circuit:
        """Read every data qubit without noise. Each check of the run's own kind is then known
        from its qubits, which gives one last detector against its last reading, and the stored
        qubits' operators are known too: the observables."""
        n, kind = self.code.n, self.basis
        self.lines.append(f"{'M' if kind == 'Z' else 'MX'} {_join(np.arange(n))}")
        self.read += n
        last = self.read - self.batch[(kind, rounds - 1)]
        tag = f"{rounds},{KIND_NUMBER[kind]},1"
        for i, qubits in enumerate(self.order[kind].tolist()):
            data = " ".join(f"rec[-{n - q}]" for q in qubits)
            self.lines.append(f"DETECTOR({i},{tag}) {data} rec[-{last - i}]")
        lx, lz = catalogue.logicals(self.code)
        for i, row in enumerate(lz if kind == "Z" else lx):
            data = " ".join(f"rec[-{n - q}]" for q in np.flatnonzero(row).tolist())
            self.lines.append(f"OBSERVABLE_INCLUDE({i}) {data}")
        return stim.Circuit("\n".join(self.lines))


def noisy_measurement(
    code: catalogue.Code, p: float, rounds: int, basis: str = "Z", kinds: str = "own"
) -> stim.Circuit:
    """Level A: flips on the data before each round, and wrong readings, each with probability p.

    With `kinds="own"` the circuit holds only what can change the outcome: for basis "Z" the X
    flips and the cells' checks, for basis "X" the Z flips and the corners' checks. With
    `kinds="both"` it holds both kinds of flip and of check."""
    if kinds not in ("own", "both"):
        raise ValueError(f"kinds must be 'own' or 'both', not {kinds!r}")
    if rounds < 1:
        raise ValueError("at least one round")
    w = _Writer(code, p, basis)
    data = np.arange(code.n)
    used = [k for k in ("Z", "X") if kinds == "both" or k == w.basis]
    products = {
        kind: " ".join("*".join(f"{kind}{q}" for q in row) for row in w.order[kind].tolist())
        for kind in used
    }
    reads = f"MPP({w.p!r})" if w.p else "MPP"
    w.add("R" if w.basis == "Z" else "RX", data)
    w.lines.append("TICK")
    for round_ in range(rounds):
        for kind in used:  # a check of one kind sees the flips of the other kind's letter
            w.add("X_ERROR" if kind == "Z" else "Z_ERROR", data, noise=True)
        for kind in used:
            w.lines.append(f"{reads} {products[kind]}")
            w.reading(kind, round_)
        w.lines.append("TICK")
    return w.finish(rounds)


def _steps(code: catalogue.Code, plan: Schedule) -> list[dict]:
    """For each step of a round: the CNOTs as (control, target) pairs, and the qubits that wait.

    Data qubits are 0 to n - 1, then come the cells' helpers, then the corners'. A data qubit
    waits in every step in which it is in no CNOT. A helper waits in a step strictly between its
    preparation and its reading in which it is in no CNOT."""
    n = code.n
    order = {"Z": code.meta["z_order"], "X": code.meta["x_order"]}
    step_of = {"Z": plan.z_step, "X": plan.x_step}
    helpers = _helpers(code)
    out = []
    for step in range(plan.steps):
        pairs, waiting = [], np.ones(n + len(helpers["Z"]) + len(helpers["X"]), dtype=bool)
        for kind in ("Z", "X"):
            now = step_of[kind] == step
            helper = np.broadcast_to(helpers[kind][:, None], now.shape)[now]
            data = order[kind][now]
            # A corner's helper is the control; a cell's helper is the target.
            pairs.append(np.stack([helper, data] if kind == "X" else [data, helper], axis=1))
            if not plan.prepare[kind] < step < plan.measure[kind]:
                waiting[helpers[kind]] = False
        pairs = np.concatenate(pairs)
        waiting[pairs.reshape(-1)] = False
        out.append({"pairs": pairs, "waiting": np.flatnonzero(waiting)})
    return out


def _helpers(code: catalogue.Code) -> dict[str, np.ndarray]:
    cells, corners = code.meta["z_order"].shape[0], code.meta["x_order"].shape[0]
    return {"Z": code.n + np.arange(cells), "X": code.n + cells + np.arange(corners)}


def _rounds(w: _Writer, plan: Schedule, rounds: int, detect: bool) -> None:
    """Write `rounds` rounds of checks under circuit noise. In each step, in this order: the
    readings (a flip before each), the preparations (a flip after each), the CNOTs (a two-qubit
    fault after each), and a one-qubit fault on every qubit that waits."""
    code = w.code
    helpers, data = _helpers(code), np.arange(code.n)
    steps = _steps(code, plan)
    flip = {"Z": "X_ERROR", "X": "Z_ERROR"}  # what spoils |0> and a Z reading; |+> and an X one

    def read(kind: str, round_: int) -> None:
        w.add(flip[kind], helpers[kind], noise=True)
        w.add("M" if kind == "Z" else "MX", helpers[kind])
        w.reading(kind, round_, detect)

    for round_ in range(rounds):
        for step in range(plan.steps):
            for kind in ("Z", "X"):
                if plan.measure[kind] == step:
                    read(kind, round_)
                elif plan.measure[kind] == plan.steps and step == 0 and round_ > 0:
                    read(kind, round_ - 1)
            for kind in ("Z", "X"):
                if plan.prepare[kind] == step:
                    w.add("R" if kind == "Z" else "RX", helpers[kind])
                    w.add(flip[kind], helpers[kind], noise=True)
            w.add("CX", steps[step]["pairs"])
            w.add("DEPOLARIZE2", steps[step]["pairs"], noise=True)
            w.add("DEPOLARIZE1", steps[step]["waiting"], noise=True)
            w.lines.append("TICK")
    late = [kind for kind in ("Z", "X") if plan.measure[kind] == plan.steps]
    if late:  # one more step for the readings that would have shared the next round's step 0
        for kind in late:
            read(kind, rounds - 1)
        w.add("DEPOLARIZE1", data, noise=True)
        w.lines.append("TICK")


def circuit_noise(
    code: catalogue.Code,
    p: float,
    rounds: int,
    basis: str = "Z",
    schedule: str | Schedule = "one-kind-at-a-time",
) -> stim.Circuit:
    """Level B: `rounds` rounds of checks read by helper qubits, with a fault of probability p at
    every CNOT, wait, preparation and reading (module docstring). `schedule` is a name from
    SCHEDULES or a Schedule; either way it is tested before a circuit is written."""
    if rounds < 1:
        raise ValueError("at least one round")
    w = _Writer(code, p, basis)
    plan = schedule if isinstance(schedule, Schedule) else schedule_for(code, schedule)
    assert_valid(code, plan)
    w.add("R" if w.basis == "Z" else "RX", np.arange(code.n))
    w.lines.append("TICK")
    _rounds(w, plan, rounds, detect=True)
    return w.finish(rounds)


def one_round(code: catalogue.Code, plan: Schedule) -> tuple[stim.Circuit, dict[str, np.ndarray]]:
    """One round of checks alone, without noise, and where each check's reading lands in the
    record: `where["Z"][c]` for cell c, `where["X"][v]` for corner v. It starts by preparing the
    helpers and ends by reading them, and does not prepare or read the data: it is the thing to
    put to Stim's stabiliser flows to test that a round measures the checks and nothing else."""
    w = _Writer(code, 0.0, "Z")
    _rounds(w, plan, 1, detect=False)
    where = {kind: w.batch[(kind, 0)] + np.arange(w.order[kind].shape[0]) for kind in ("Z", "X")}
    return stim.Circuit("\n".join(w.lines)), where


def flows(code: catalogue.Code, where: dict[str, np.ndarray]) -> list[stim.Flow]:
    """What it means for a round to measure exactly the code's checks, as stabiliser flows.

    For every check: its value on the data going in is the helper's reading, and the check comes
    out as it went in. For every stored qubit's operator of either kind: it comes out as it went
    in. Nothing else can be measured by a round with all these flows: an operator the round
    measured would have to agree with every check and every stored operator, and only products of
    checks do."""
    out = []
    lx, lz = catalogue.logicals(code)
    for kind, order, stored in (("Z", code.meta["z_order"], lz), ("X", code.meta["x_order"], lx)):

        def product(qubits, kind=kind):
            return stim.PauliString("*".join(f"{kind}{q}" for q in qubits))

        for i, qubits in enumerate(order.tolist()):
            check = product(qubits)
            out.append(stim.Flow(input=check, output=check))
            out.append(stim.Flow(input=check, measurements=[int(where[kind][i])]))
        for row in stored:
            operator = product(np.flatnonzero(row).tolist())
            out.append(stim.Flow(input=operator, output=operator))
    return out


# --- faults, and the decoders ---------------------------------------------------------------------


def detectors(circuit: stim.Circuit) -> np.ndarray:
    """One row for each detector: (check, round, kind, own), as whole numbers."""
    coordinates = circuit.get_detector_coordinates()
    return np.array([coordinates[i] for i in range(circuit.num_detectors)], dtype=np.int64)


@dataclass(frozen=True, eq=False)
class Faults:
    """The single faults of a circuit as matrices. Column j is a fault: `trips[:, j]` marks the
    detectors it trips, `changes[:, j]` the stored qubits it changes, `p[j]` its probability."""

    trips: sparse.csc_matrix
    changes: sparse.csc_matrix
    p: np.ndarray


def _each_fault(model: stim.DetectorErrorModel):
    """(probability, detectors, observables) of every fault in a detector error model."""
    for instruction in model.flattened():
        if instruction.type != "error":
            continue
        trips: set[int] = set()
        changes: set[int] = set()
        for target in instruction.targets_copy():
            if target.is_relative_detector_id():
                trips ^= {target.val}
            elif target.is_logical_observable_id():
                changes ^= {target.val}
        yield instruction.args_copy()[0], trips, changes


def _merged(circuit: stim.Circuit, keep: np.ndarray | None) -> dict[tuple, float]:
    """The circuit's single faults as {(detectors, stored qubits): probability}, looking only at
    the detectors that `keep` marks and numbering those from 0. Faults that then look alike are
    merged, with the probability that an odd number of them happens; faults that trip none of
    the kept detectors and change nothing stored are dropped."""
    kept = np.arange(circuit.num_detectors) if keep is None else np.flatnonzero(keep)
    row = np.full(circuit.num_detectors, -1, dtype=np.int64)
    row[kept] = np.arange(len(kept))
    row = row.tolist()
    merged: dict[tuple, float] = {}
    for p, trips, changes in _each_fault(circuit.detector_error_model()):
        key = (tuple(sorted(row[d] for d in trips if row[d] >= 0)), tuple(sorted(changes)))
        if key == ((), ()):
            continue
        q = merged.get(key, 0.0)
        merged[key] = q * (1 - p) + p * (1 - q)
    assert all(key[0] for key in merged), "a fault that trips nothing changes a stored qubit"
    return merged


def faults(circuit: stim.Circuit, keep: np.ndarray | None = None) -> Faults:
    """The circuit's single faults as matrices. With `keep`, a mask over the detectors, only
    those detectors are looked at (and are the rows, in order); see `_merged`."""
    merged = _merged(circuit, keep)

    def matrix(part: int, rows: int) -> sparse.csc_matrix:
        lengths = [len(key[part]) for key in merged]
        indices = np.fromiter(itertools.chain.from_iterable(key[part] for key in merged), np.int64)
        pointer = np.concatenate([[0], np.cumsum(lengths)])
        shape = (rows, len(merged))
        return sparse.csc_matrix((np.ones(len(indices), dtype=np.uint8), indices, pointer), shape)

    rows = circuit.num_detectors if keep is None else int(np.count_nonzero(keep))
    return Faults(
        matrix(0, rows),
        matrix(1, circuit.num_observables),
        np.fromiter(merged.values(), np.float64, len(merged)),
    )


def own_kind(circuit: stim.Circuit) -> np.ndarray:
    """A mask over the detectors: those of the run's own kind, the kind that sees the flips that
    can change the stored values."""
    return detectors(circuit)[:, 3].astype(bool)


def fault_sizes(circuit: stim.Circuit) -> dict[str, dict[int, dict]]:
    """How many detectors a single fault trips. For each number: how many different faults, and
    the share of the summed fault probability they carry. Under "all" every detector is counted;
    under "own" only those of the run's own kind, which is what `Matching` works with, and there
    a fault that trips none is one matching never sees. Matching itself needs 1 or 2."""
    own = own_kind(circuit).tolist()
    found: dict[str, dict[int, list]] = {"all": {}, "own": {}}
    total = 0.0
    for p, trips, _ in _each_fault(circuit.detector_error_model()):
        total += p
        for which, size in (("all", len(trips)), ("own", sum(own[d] for d in trips))):
            entry = found[which].setdefault(size, [0, 0.0])
            entry[0] += 1
            entry[1] += p
    return {
        which: {
            size: {"faults": count, "share": weight / total}
            for size, (count, weight) in sorted(sizes.items())
        }
        for which, sizes in found.items()
    }


class Matching:
    """Minimum-weight matching on the circuit's faults (PyMatching), one kind of check alone.

    Matching needs every fault to trip one or two detectors. Three things are done to get there,
    and the last two are counted:

    1. Only the detectors of the run's own kind are shown to it. A fault that also trips the
       other kind (a Y on a data qubit, say) is then seen as its own-kind half, and what the
       other half would have told is lost. On the torus that is all: every fault trips none or
       two of one kind.
    2. A fault that still trips more than two (on the hyperbolic surfaces, a fault on a helper
       midway through its CNOTs can trip four) is split into faults that trip one or two each
       and are each a fault in their own right, with the same joint effect on the stored qubits.
       Each piece gets the whole fault's probability, as if it had happened alone. `split`
       counts these faults and `split_share` is their share of the summed fault probability.
    3. A fault that cannot be split that way is left out: `left_out`, `left_out_share`.

    `ambiguous` counts sets of detectors that two faults trip with different effects on the
    stored qubits: no decoder can tell those apart, and a pair of them is an undetected error."""

    def __init__(self, circuit: stim.Circuit):
        import pymatching

        self.keep = own_kind(circuit)
        merged = _merged(circuit, self.keep)
        total = sum(merged.values())
        known: dict[tuple, list[tuple]] = {}  # one or two detectors -> the effects seen with them
        for trips, changes in merged:
            if len(trips) <= 2:
                known.setdefault(trips, []).append(changes)
        self.ambiguous = sum(len(effects) > 1 for effects in known.values())

        def pieces(trips: tuple, changes: frozenset) -> list[tuple] | None:
            """Known faults that together trip exactly `trips` and change exactly `changes`."""
            if not trips:
                return [] if not changes else None
            for other in (None, *trips[1:]):
                piece = trips[:1] if other is None else (trips[0], other)
                rest = tuple(d for d in trips if d not in piece)
                for effect in known.get(piece, ()):
                    more = pieces(rest, changes ^ frozenset(effect))
                    if more is not None:
                        return [(piece, effect), *more]
            return None

        lines = []
        self.split = self.left_out = 0
        self.split_share = self.left_out_share = 0.0
        for (trips, changes), p in merged.items():
            parts = [(trips, changes)] if len(trips) <= 2 else pieces(trips, frozenset(changes))
            if parts is None:
                self.left_out, self.left_out_share = self.left_out + 1, self.left_out_share + p
                continue
            if len(trips) > 2:
                self.split, self.split_share = self.split + 1, self.split_share + p
            for piece, effect in parts:
                targets = [f"D{d}" for d in piece] + [f"L{i}" for i in effect]
                lines.append(f"error({p!r}) {' '.join(targets)}")
        self.split_share /= total
        self.left_out_share /= total
        lines.append(f"detector D{int(self.keep.sum()) - 1}")
        if circuit.num_observables:
            lines.append(f"logical_observable L{circuit.num_observables - 1}")
        self.model = stim.DetectorErrorModel("\n".join(lines))
        self.matcher = pymatching.Matching.from_detector_error_model(self.model)
        self.observables = circuit.num_observables

    def decode(self, detections: np.ndarray) -> np.ndarray:
        """For each shot (a row of tripped detectors), the stored qubits that the likeliest set
        of faults tripping exactly those detectors changes: shots x k, zeros and ones."""
        detections = np.ascontiguousarray(np.asarray(detections, dtype=np.uint8)[:, self.keep])
        return self.matcher.decode_batch(detections)[:, : self.observables].astype(np.uint8)


class BpOsd:
    """Belief propagation, then ordered-statistics repair, on the circuit's faults as they are
    (the `ldpc` package). Works whatever number of detectors a fault trips.

    `kinds="own"` uses only the detectors of the run's own kind: the checks that see the flips
    that can change the stored values. `kinds="both"` uses every detector. Other keyword
    arguments change the settings in BELIEF."""

    def __init__(self, circuit: stim.Circuit, kinds: str = "own", **changes):
        from ldpc import BpOsdDecoder

        if kinds not in ("own", "both"):
            raise ValueError(f"kinds must be 'own' or 'both', not {kinds!r}")
        unknown = sorted(set(changes) - set(BELIEF))
        if unknown:
            raise ValueError(f"no setting {unknown}: there are {sorted(BELIEF)}")
        self.settings = {**BELIEF, **changes, "kinds": kinds}
        self.keep = (
            own_kind(circuit) if kinds == "own" else np.ones(circuit.num_detectors, dtype=bool)
        )
        self.faults = faults(circuit, self.keep)
        self.decoder = BpOsdDecoder(
            self.faults.trips.tocsr(), error_channel=self.faults.p.tolist(), **{**BELIEF, **changes}
        )
        self.changes = self.faults.changes.tocsr()

    def decode(self, detections: np.ndarray) -> np.ndarray:
        """For each shot, the stored qubits changed by the set of faults the decoder settles on."""
        detections = np.asarray(detections, dtype=np.uint8)[:, self.keep]
        out = np.zeros((len(detections), self.changes.shape[0]), dtype=np.uint8)
        for i, tripped in enumerate(detections):
            out[i] = (self.changes @ self.decoder.decode(np.ascontiguousarray(tripped))) & 1
        return out


def run(circuit: stim.Circuit, decoder, shots: int, seed: int | None = None) -> dict:
    """Sample the circuit and decode. A shot fails when the decoder is wrong about any stored
    qubit. Returns the shots, the failures, the wrong answers for each stored qubit, and the
    seconds spent sampling and decoding (one thread)."""
    sampler = circuit.compile_detector_sampler(seed=seed)
    batch = max(1, min(shots, 20_000_000 // max(1, circuit.num_detectors)))
    failures, each = 0, np.zeros(circuit.num_observables, dtype=np.int64)
    sampling = decoding = 0.0
    done = 0
    while done < shots:
        size = min(batch, shots - done)
        began = time.perf_counter()
        detections, truth = sampler.sample(size, separate_observables=True)
        middle = time.perf_counter()
        wrong = decoder.decode(detections) != truth
        decoding += time.perf_counter() - middle
        sampling += middle - began
        failures += int(wrong.any(axis=1).sum())
        each += wrong.sum(axis=0)
        done += size
    return {
        "shots": shots,
        "failures": failures,
        "failures_each": each.tolist(),
        "seconds_sampling": sampling,
        "seconds_decoding": decoding,
    }


def per_round(block: float, rounds: int) -> float:
    """The failure rate of one round, for a block that fails with probability `block` in all."""
    return 1 - (1 - block) ** (1 / rounds)


def per_stored_qubit(block: float, k: int) -> float:
    """PREDICTIONS.md's measure: the rate at which k separate qubits would each have to fail for
    any of them to fail with probability `block`."""
    return 1 - (1 - block) ** (1 / k)


# --- the proofs, run ------------------------------------------------------------------------------


FLOWS_AT_ONCE = 600  # Stim follows each flow through the whole round: every flow of a small
# code, and this many picked at random of a large one


def main() -> None:
    if sys.argv[1:2] == ["find"]:  # search for interleaved schedules and keep them
        named = sys.argv[2:] or [n for n in catalogue.names() if n.startswith("hyperbolic")]
        return keep_interleaved(named)
    print(
        f"{'code':24s} {'schedule':19s} {'steps':>5s} {'layers':>6s} {'CNOTs':>6s} "
        f"{'data waits':>10s} {'helper waits':>12s}  passes the rule; flows that hold"
    )
    rng = np.random.default_rng(0)
    for name in catalogue.names():
        code = catalogue.get(name)
        if code.family not in ("toric", "hyperbolic"):
            continue
        for how in SCHEDULES:
            try:
                plan = schedule_for(code, how)  # raises unless the schedule passes the rule
            except ValueError as error:
                print(f"{name:24s} {how:19s} {error}")
                continue
            tally = counts(code, plan)
            round_, where = one_round(code, plan)
            wanted = flows(code, where)
            if len(wanted) > FLOWS_AT_ONCE:
                picked = rng.choice(len(wanted), FLOWS_AT_ONCE, replace=False)
                tried = [wanted[i] for i in picked]
            else:
                tried = wanted
            hold = "all" if round_.has_all_flows(tried) else "NOT ALL"
            print(
                f"{name:24s} {how:19s} {tally['steps']:5d} {tally['cnot_layers']:6d} "
                f"{tally['cnots']:6d} {tally['data_waits']:10d} {tally['helper_waits']:12d}  "
                f"yes; {hold} of {len(tried)} tried ({len(wanted)} in all)",
                flush=True,
            )


if __name__ == "__main__":
    sys.exit(main())
