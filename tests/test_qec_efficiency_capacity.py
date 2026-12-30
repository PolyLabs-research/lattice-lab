"""The simple-noise simulator (examples/qec-efficiency/capacity.py): proved right before it is
trusted.

A wrong simulator gives numbers that look as good as a right one's, so every part is set against
something known another way:

- on codes of 7 to 18 qubits, against failure rates worked out here by going through every
  pattern of flips, with code that shares nothing with the simulator's;
- against published rates for the bicycle codes, and the published threshold of the toric code;
- at small p, against a count of the lightest failures made by hand;
- and against itself with a mistake planted: each planted mistake must make a test fail.
"""

import importlib.util
import itertools
import json
import math
import sys
from pathlib import Path

import numpy as np
import pytest

pytest.importorskip("stim")
pytest.importorskip("ldpc")
pytest.importorskip("pymatching")
pytest.importorskip("latticelife")

ROOT = Path(__file__).resolve().parent.parent
HERE = ROOT / "examples" / "qec-efficiency"
sys.path.insert(0, str(HERE))

import capacity  # noqa: E402
import catalogue  # noqa: E402

PUBLISHED = json.loads((HERE / "published.json").read_text())
ROUNDING = 1e-12  # two exact sums of a quarter of a million terms may differ by this much

# --- small codes, written out here ----------------------------------------------------------------


def small(name, family, hx, hz, d):
    """A Code from two matrices written out by hand, with k counted from the ranks."""
    hx, hz = (np.array(h, dtype=np.uint8) for h in (hx, hz))
    assert not ((hx.astype(int) @ hz.T) % 2).any(), "an X-type and a Z-type check disagree"
    k = hx.shape[1] - catalogue.rank(hx) - catalogue.rank(hz)
    return catalogue.Code(name, family, hx, hz, k, d, "written out in the test", {})


def _steane():
    """[[7, 1, 3]]: both kinds of check are the Hamming code's, so the two sides are alike."""
    h = [[(q >> bit) & 1 for q in range(1, 8)] for bit in range(3)]
    return small("steane", "small", h, h, 3)


def _shor():
    """[[9, 1, 3]]: three blocks of three. Bit flips are caught inside a block and phase flips
    between blocks, so the two sides fail at different rates."""
    pairs = [(0, 1), (1, 2), (3, 4), (4, 5), (6, 7), (7, 8)]
    hz = [[int(q in pair) for q in range(9)] for pair in pairs]
    hx = [[int(q < 6) for q in range(9)], [int(q >= 3) for q in range(9)]]
    return small("shor", "small", hx, hz, 3)


def _fifteen():
    """[[15, 1, 3]]: qubits are the numbers 1 to 15. An X-type check for each binary digit, on
    the numbers that have it; a Z-type check for each digit and each pair of digits. It takes 7
    bit flips to change what is stored and only 3 phase flips: the two sides differ a great
    deal."""
    digit = [[(q >> bit) & 1 for q in range(1, 16)] for bit in range(4)]
    two = [[a & b for a, b in zip(digit[i], digit[j], strict=True)]
           for i in range(4) for j in range(i + 1, 4)]  # fmt: skip
    return small("fifteen", "small", digit, digit + two, 3)


def _torus(side):
    """The toric code on a side x side torus, built here and not by the catalogue. Qubit
    i side + j is the edge going right from corner (i, j), and side^2 + i side + j the edge going
    down from it. X-type checks are the corners, Z-type checks the squares."""

    def right(i, j):
        return (i % side) * side + j % side

    def down(i, j):
        return side * side + (i % side) * side + j % side

    hx = np.zeros((side * side, 2 * side * side), dtype=np.uint8)
    hz = np.zeros_like(hx)
    for i in range(side):
        for j in range(side):
            hx[i * side + j, [right(i, j), right(i, j - 1), down(i, j), down(i - 1, j)]] = 1
            hz[i * side + j, [right(i, j), right(i + 1, j), down(i, j), down(i, j + 1)]] = 1
    return small(f"torus-{side}", "toric", hx, hz, side)


def _bicycle():
    """[[18, 4, 4]]: a bicycle code on the 3 x 3 torus, the smallest with distance above 2 that a
    search of every pair of three-term polynomials on tori of up to 18 qubits turned up."""
    hx, hz, _, _ = catalogue.bicycle_matrices(
        ((0, 0), (0, 1), (1, 0)), ((0, 0), (0, 1), (2, 1)), 3, 3
    )
    return small("bicycle-18", "bicycle", hx, hz, 4)


STEANE, SHOR, FIFTEEN, TORUS3, BICYCLE18 = _steane(), _shor(), _fifteen(), _torus(3), _bicycle()
SMALL = {code.name: code for code in (STEANE, SHOR, FIFTEEN, TORUS3, BICYCLE18)}


def test_the_small_codes_are_what_they_say():
    stated = {"steane": (7, 1), "shor": (9, 1), "fifteen": (15, 1), "torus-3": (18, 2),
              "bicycle-18": (18, 4)}  # fmt: skip
    for name, code in SMALL.items():
        assert (code.n, code.k) == stated[name]
        lx, lz = catalogue.logicals(code)
        catalogue.assert_logicals(code, lx, lz)
    # the catalogue's own torus is the same code as the one built here, up to numbering
    ours, theirs = _torus(4), catalogue.get("toric-4")
    for a, b in ((ours.hx, theirs.hx), (ours.hz, theirs.hz)):
        assert a.shape == b.shape and (a.sum(axis=0) == 2).all() and (a.sum(axis=1) == 4).all()


# --- every pattern of flips, by plain counting ----------------------------------------------------


def sides(code):
    """The two kinds of flip as the simulator must treat them: bit flips ("x") are seen by the
    Z-type checks and judged by the Z-type operators; phase flips ("z") by the X-type ones."""
    lx, lz = catalogue.logicals(code)
    return {"x": (code.hz, lz), "z": (code.hx, lx)}


class Everything:
    """Every pattern of flips of one kind on a small code, gone through one at a time.

    A pattern is a whole number, bit q for qubit q. `reading[e]` holds which checks pattern e
    trips (the low bits, the syndrome) and which stored qubits it changes (the bits above). It is
    built by taking one flip off a pattern already read, which is not how the simulator reads a
    pattern, so the two can be set against each other. `chance[s][c]` is the probability of
    syndrome s together with change c."""

    def __init__(self, checks, stored, p):
        self.m, self.n = np.asarray(checks).shape
        column = [
            sum(1 << r for r in range(self.m) if checks[r][q])
            | sum(1 << (self.m + i) for i in range(len(stored)) if stored[i][q])
            for q in range(self.n)
        ]
        self.reading = reading = [0] * (1 << self.n)
        self.weight = weight = [0] * (1 << self.n)
        for e in range(1, 1 << self.n):
            rest = e & (e - 1)
            reading[e] = reading[rest] ^ column[(e ^ rest).bit_length() - 1]
            weight[e] = weight[rest] + 1
        self.chance, self.lightest = {}, {}
        for e in range(1 << self.n):
            s, c = self.syndrome(e), self.change(e)
            cell = self.chance.setdefault(s, {})
            cell[c] = cell.get(c, 0.0) + p ** weight[e] * (1 - p) ** (self.n - weight[e])
            if s not in self.lightest or (weight[e], e) < self.lightest[s]:
                self.lightest[s] = (weight[e], e)

    def syndrome(self, e):
        return self.reading[e] & ((1 << self.m) - 1)

    def change(self, e):
        return self.reading[e] >> self.m

    def best(self):
        """The failure rate of the best decoder there can be: for each syndrome it guesses the
        likeliest change, and fails when the change was another."""
        return 1 - math.fsum(max(cell.values()) for cell in self.chance.values())

    def rate(self, answer):
        """The failure rate of a decoder that answers syndrome s with the pattern answer[s]: it
        fails when the flips' change is not its answer's."""
        for s, e in answer.items():
            assert self.syndrome(e) == s, "an answer that does not undo its syndrome"
        return math.fsum(
            chance
            for s, cell in self.chance.items()
            for c, chance in cell.items()
            if c != self.change(answer[s])
        )

    def fewest(self):
        """The decoder that answers with a lightest pattern, the first by number of several."""
        return {s: e for s, (_, e) in self.lightest.items()}

    def answers(self, decoder):
        """What one of the simulator's decoders answers to each syndrome that can arise."""
        syndromes = sorted(self.chance)
        rows = np.array([[(s >> r) & 1 for r in range(self.m)] for s in syndromes], dtype=np.uint8)
        flips = decoder.decode(rows)
        return {s: sum(1 << q for q in np.flatnonzero(row).tolist())
                for s, row in zip(syndromes, flips, strict=True)}  # fmt: skip


_everything = {}


def everything(code, kind, p):
    """Kept, because going through a quarter of a million patterns in plain Python takes a
    second or two."""
    key = (code.name, kind, p)
    if key not in _everything:
        _everything[key] = Everything(*sides(code)[kind], p)
    return _everything[key]


def exact(cap, code, p, decoder):
    """A decoder's failure rate on each side and on either, exactly: each syndrome that can
    arise is shown to the decoder once, and its answers are weighed by plain counting."""
    out = {}
    for kind, (checks, stored) in sides(code).items():
        table = everything(code, kind, p)
        out[kind] = table.rate(table.answers(cap.make_decoder(decoder, checks, p, stored)))
    out["either"] = 1 - (1 - out["x"]) * (1 - out["z"])
    return out


def within(count, shots, chance, sigmas=4.0):
    """Whether a count is where a probability puts it, to within `sigmas` standard deviations
    of sampling (and half a count, for when the deviation is tiny)."""
    return abs(count - shots * chance) <= sigmas * math.sqrt(shots * chance * (1 - chance)) + 0.5


def sampling_agrees(cap, code, p, decoder, shots, seed=7):
    """The heart of these tests: the simulator's counts on a small code are where the exact
    failure rates put them, for bit flips, for phase flips and for either. Anything wrong in the
    sampling, the syndromes, the test for failure or the counting moves a count away."""
    wanted = exact(cap, code, p, decoder)
    got = cap.failures(code, p, shots, decoder, seed)
    assert got["shots"] == shots
    for kind in ("x", "z", "either"):
        count = got[f"{kind}_failures"]
        assert within(count, shots, wanted[kind]), (
            f"{code.name}, {kind}: {count} of {shots} failed, the exact rate is {wanted[kind]:.5f}"
        )
    return got, wanted


# --- on small codes, against every pattern of flips -----------------------------------------------


@pytest.mark.parametrize("name", sorted(SMALL))
@pytest.mark.parametrize("p", [0.03, 0.1])
def test_the_table_decoders_are_the_best_and_the_lightest(name, p):
    code = SMALL[name]
    for kind, (checks, stored) in sides(code).items():
        table = everything(code, kind, p)
        likeliest = table.answers(capacity.make_decoder("most-likely", checks, p, stored))
        assert table.rate(likeliest) == pytest.approx(table.best(), rel=1e-9, abs=ROUNDING)
        fewest = table.answers(capacity.make_decoder("fewest-flips", checks, p, stored))
        assert fewest == table.fewest()
        # and the best is no worse than the lightest
        assert table.best() <= table.rate(fewest) + ROUNDING


def decoders_for(code):
    """Every decoder that can be made for a code: matching only where no qubit is in three
    checks of a kind."""
    most = max(int(code.hx.sum(axis=0).max()), int(code.hz.sum(axis=0).max()))
    return ["most-likely", "fewest-flips", "bposd", "bplsd"] + (["matching"] if most <= 2 else [])


def test_matching_is_offered_where_it_should_be():
    assert {name for name, code in SMALL.items() if "matching" in decoders_for(code)} == {
        "shor", "torus-3"}  # fmt: skip


@pytest.mark.parametrize("name", sorted(SMALL))
def test_no_decoder_beats_the_best_and_matching_answers_with_a_lightest_pattern(name):
    code, p = SMALL[name], 0.08
    for decoder in decoders_for(code):
        for kind, (checks, stored) in sides(code).items():
            table = everything(code, kind, p)
            answers = table.answers(capacity.make_decoder(decoder, checks, p, stored))
            assert table.rate(answers) >= table.best() - ROUNDING, (decoder, kind)
            if decoder == "matching":
                assert all(table.weight[e] == table.lightest[s][0] for s, e in answers.items())


@pytest.mark.parametrize("decoder", ["bposd", "bplsd", "matching"])
def test_a_decoder_answers_a_syndrome_the_same_way_each_time(decoder):
    # the exact rates above show each syndrome to a decoder once; that is the decoder's rate
    # only if it would say the same again, whatever it was shown in between
    code, p = (TORUS3 if decoder == "matching" else BICYCLE18), 0.08
    for kind, (checks, stored) in sides(code).items():
        table = everything(code, kind, p)
        syndromes = np.array([[(s >> r) & 1 for r in range(table.m)] for s in sorted(table.chance)],
                             dtype=np.uint8)  # fmt: skip
        made = capacity.make_decoder(decoder, checks, p, stored)
        first = made.decode(syndromes)
        order = np.random.default_rng(1).permutation(len(syndromes))
        again = np.zeros_like(first)
        again[order] = made.decode(syndromes[order])
        one_by_one = np.vstack([made.decode(row[None, :]) for row in syndromes])
        assert (first == again).all() and (first == one_by_one).all()


@pytest.mark.parametrize(
    "name, decoders",
    [
        ("steane", ["most-likely", "fewest-flips", "bposd", "bplsd"]),
        ("shor", ["most-likely", "fewest-flips", "bposd", "bplsd", "matching"]),
        ("fifteen", ["most-likely", "fewest-flips", "bposd", "bplsd"]),
        ("torus-3", ["most-likely", "fewest-flips", "matching"]),
        ("bicycle-18", ["most-likely", "fewest-flips"]),
    ],
)
def test_counting_every_pattern_gives_the_exact_rates(name, decoders):
    # the simulator's own count over all 2^n patterns, against the plain count above: the two
    # read a pattern in different ways and must agree to rounding, not just to sampling error
    code, p = SMALL[name], 0.08
    for decoder in decoders:
        counts = capacity.failing_patterns(code, p, decoder)
        assert counts["max_weight"] == code.n and counts["decoder"] == capacity.settings(decoder)
        rates = capacity.exact_rates(counts)
        wanted = exact(capacity, code, p, decoder)
        for kind in ("x", "z", "either"):
            low, high = rates[kind]
            assert abs(high - low) < ROUNDING
            assert low == pytest.approx(wanted[kind], rel=1e-9, abs=ROUNDING), (decoder, kind)


def test_counting_only_the_light_patterns_brackets_the_exact_rate():
    code, p = TORUS3, 0.05
    wanted = exact(capacity, code, p, "matching")
    whole = capacity.failing_patterns(code, p, "matching")
    part = capacity.failing_patterns(code, p, "matching", max_weight=4)
    assert part["x"] == whole["x"][:5] and part["z"] == whole["z"][:5]
    assert part["x"][:2] == [0, 0] and part["x"][2] > 0  # distance 3: two flips can fail
    rates = capacity.exact_rates(part)
    beyond = 1 - sum(math.comb(18, w) * p**w * (1 - p) ** (18 - w) for w in range(5))
    for kind in ("x", "z", "either"):
        low, high = rates[kind]
        assert low < wanted[kind] < high
    assert rates["x"][1] - rates["x"][0] == pytest.approx(beyond, rel=1e-9)
    # matching makes no use of p, so its counts serve at another p
    other = capacity.exact_rates(whole, 0.11)
    assert other["x"][0] == pytest.approx(exact(capacity, code, 0.11, "matching")["x"], rel=1e-9)
    # on a code far too large to count through, the remainder is still a probability
    large = catalogue.get("hyperbolic-3720")
    single = capacity.failing_patterns(large, 0.0001, "matching", max_weight=1)
    low, high = capacity.exact_rates(single)["x"]
    more_than_one = 1 - 0.9999**7440 - 7440 * 0.0001 * 0.9999**7439
    assert low == 0.0 and high == pytest.approx(more_than_one, rel=1e-9)


SAMPLED = [
    (name, decoder, 0.08, 20000 if decoder in ("bposd", "bplsd") else 40000)
    for name, code in sorted(SMALL.items())
    for decoder in decoders_for(code)
]


@pytest.mark.parametrize("name, decoder, p, shots", SAMPLED)
def test_sampling_agrees_with_the_exact_rates(name, decoder, p, shots):
    got, wanted = sampling_agrees(capacity, SMALL[name], p, decoder, shots)
    assert got["x_unsolved"] == got["z_unsolved"] == 0
    assert got["decoder"] == capacity.settings(decoder)


def test_the_two_sides_are_told_apart():
    # on these two codes the sides fail at very different rates, so a simulator that mixed them
    # up, or judged one against the other's operators, could not pass the test above
    p = 0.08
    shor, fifteen = exact(capacity, SHOR, p, "fewest-flips"), exact(capacity, FIFTEEN, p, "bposd")
    assert shor["z"] > 1.8 * shor["x"]
    assert fifteen["z"] > 10 * fifteen["x"]


# --- the real codes: what counts as a failure -----------------------------------------------------

SURFACE = [n for n in catalogue.names() if catalogue.ENTRIES[n][0] in ("toric", "hyperbolic")]


@pytest.mark.parametrize("name", ["toric-8", "hyperbolic-90", "bicycle-144-12-12",
                                  "two-block-240-4-16"])  # fmt: skip
def test_what_counts_as_a_failure_on_a_real_code(name):
    code = catalogue.get(name)
    decoder = capacity.settings("matching" if name in SURFACE else "bposd")
    lx, lz = catalogue.logicals(code)
    one = np.eye(code.n, dtype=np.uint8)[:: max(1, code.n // 40)]  # single flips, here and there
    for kind, own_checks, operators in (("x", code.hx, lx), ("z", code.hz, lz)):
        side = capacity._Side(code, kind, 0.03, decoder)
        # flips on the qubits of a check of their own kind are a product of checks: they trip
        # nothing and change nothing, though they are flips left over
        assert not side.judge(own_checks.copy()).any()
        # the same with a single flip added: the decoder is shown only the single flip's
        # syndrome, and whatever it answers leaves a product of checks
        rows = np.arange(len(one)) % len(own_checks)
        assert not side.judge(own_checks[rows] ^ one).any()
        # a stored qubit's own operator trips nothing either, and changes that qubit
        assert side.judge(operators.copy()).all()
        assert side.unsolved == 0
    kind, qubits = catalogue.witness(code)
    flips = np.zeros((1, code.n), dtype=np.uint8)
    flips[0, qubits] = 1
    assert capacity._Side(code, kind.lower(), 0.03, decoder).judge(flips).all()


@pytest.mark.parametrize("name", catalogue.names())
def test_every_single_flip_is_corrected_on_every_code(name):
    # belief propagation can stop on a wrong answer to one flip: on the 7-qubit code it does
    # (the test after this one). On the catalogue's codes no decoder does.
    code = catalogue.get(name)
    decoders = ["matching"] if name in SURFACE else []
    decoders += ["bposd", "bplsd"] if code.n <= 2000 else []  # the largest takes 6 s each
    for decoder in decoders:
        counts = capacity.failing_patterns(code, 0.03, decoder, max_weight=1)
        assert counts["x"] == [0, 0] and counts["z"] == [0, 0], decoder


def test_belief_propagation_fails_on_one_flip_of_the_seven_qubit_code():
    # Not wanted, but true of the decoder, and the simulator must report a decoder as it is.
    # The flip on the qubit that lies in all three checks trips all three; after one round the
    # three qubits that lie in two checks each are also believed flipped, the four flips
    # together undo the syndrome, and belief propagation stops there, a stored qubit changed.
    counts = capacity.failing_patterns(STEANE, 0.05, "bposd")
    assert counts["x"][:2] == [0, 1] and counts["z"][:2] == [0, 1]
    assert capacity.failing_patterns(STEANE, 0.05, "fewest-flips")["x"][:3] == [0, 0, 21]


def lightest_failures(checks, stored, weight):
    """Among the patterns of `weight` flips: (the fewest any decoder can fail on, the most a
    decoder that always answers with a lightest pattern can fail on, the number of pairs of
    patterns that trip the same checks and differ in what they change).

    Patterns with one syndrome get one answer. The answer is right for those that change the
    stored qubits as it does and wrong for the rest, so the best a decoder can do is to side
    with the largest group."""
    groups = {}
    for some in itertools.combinations(range(checks.shape[1]), weight):
        some = list(some)
        s = (checks[:, some].sum(axis=1) & 1).astype(np.uint8).tobytes()
        c = (stored[:, some].sum(axis=1) & 1).astype(np.uint8).tobytes()
        cell = groups.setdefault(s, {})
        cell[c] = cell.get(c, 0) + 1
    fewest = sum(sum(cell.values()) - max(cell.values()) for cell in groups.values())
    most = sum(sum(cell.values()) - min(cell.values())
               for cell in groups.values() if len(cell) > 1)  # fmt: skip
    pairs = sum((sum(cell.values()) ** 2 - sum(v * v for v in cell.values())) // 2
                for cell in groups.values())  # fmt: skip
    return fewest, most, pairs


def test_the_lightest_failures_on_the_torus_are_the_ones_counted_by_hand():
    # On the 4 x 4 torus the shortest loops are the 8 straight lines of 4 sides, for each kind
    # of flip. Two flips on a line trip the same checks as the other two; the decoder can only
    # answer one way, so of the 6 pairs on a line it fails on 3: 24 in all, and nothing lighter.
    code = catalogue.get("toric-4")
    lx, lz = catalogue.logicals(code)
    by_hand = 2 * 4 * math.comb(4, 2) // 2
    assert by_hand == 24
    assert lightest_failures(code.hz, lz, 2)[:2] == (24, 24)
    assert lightest_failures(code.hx, lx, 2)[:2] == (24, 24)
    counts = capacity.failing_patterns(code, 0.01, "matching", max_weight=5)
    assert counts["x"][:3] == [0, 0, 24] and counts["z"][:3] == [0, 0, 24]
    assert capacity.failing_patterns(code, 0.01, "bposd", max_weight=2)["x"] == [0, 0, 24]
    # So at small p each side fails with probability 24 p^2, nearly. Counting up to five flips
    # pins the rate between two numbers a thousandth apart, and the sampled counts sit there.
    for p, shots, share in ((0.005, 400000, 0.8), (0.01, 200000, 0.65)):
        rates = capacity.exact_rates(counts, p)
        got = capacity.failures(code, p, shots, "matching", seed=4)
        for kind in ("x", "z", "either"):
            low, high = rates[kind]
            assert high - low < 2e-3 * low
            count = got[f"{kind}_failures"]
            assert within(count, shots, low) or within(count, shots, high), (p, kind, count)
        for kind in ("x", "z"):
            assert 24 * p**2 * (1 - p) ** 30 > share * rates[kind][0]


def test_the_lightest_failures_on_a_hyperbolic_surface_tell_the_two_sides_apart():
    # The surface of 30 squares has 30 shortest loops along the sides, of 4 sides, and 90 from
    # cell to cell, of 6 (the published counts: VALIDATION.md, section 2). Phase flips fail
    # along the first and bit flips along the second, so phase flips must fail at two flips
    # and bit flips only at three. A simulator with the sides exchanged gets this backwards.
    code = catalogue.get("hyperbolic-30")
    lx, lz = catalogue.logicals(code)
    z_fewest, z_most, z_pairs = lightest_failures(code.hx, lx, 2)
    x_fewest, x_most, x_pairs = lightest_failures(code.hz, lz, 3)
    assert z_pairs == 30 * math.comb(4, 2) // 2  # each loop of 4 splits into 3 pairs of halves
    assert x_pairs == 90 * math.comb(6, 3) // 2  # and each loop of 6 into 10
    assert (z_fewest, z_most) == (90, 90) and x_fewest == x_most
    assert lightest_failures(code.hz, lz, 2)[2] == 0  # no two bit flips are half of a loop
    for decoder in ("matching", "bposd"):
        counts = capacity.failing_patterns(code, 0.01, decoder, max_weight=3)
        assert counts["z"][:3] == [0, 0, 90], decoder
        assert counts["x"] == [0, 0, 0, x_fewest], decoder
    got = capacity.failures(code, 0.02, 20000, "matching", seed=2)
    assert got["z_low"] > got["x_high"]


def test_the_lightest_failures_of_a_bicycle_code_are_at_half_its_distance():
    # [[72, 12, 6]]: nothing of fewer than 3 flips fails, and of the 59,640 patterns of 3 flips
    # no decoder can fail on fewer than the number worked out here.
    code = catalogue.get("bicycle-72-12-6")
    lx, lz = catalogue.logicals(code)
    fewest = {"x": lightest_failures(code.hz, lz, 3)[0], "z": lightest_failures(code.hx, lx, 3)[0]}
    assert fewest == {"x": 744, "z": 744}
    for changes in ({}, {"ms_scaling_factor": 0.5}):
        counts = capacity.failing_patterns(
            code, 0.01, capacity.settings("bposd", **changes), max_weight=3
        )
        for kind in ("x", "z"):
            assert counts[kind][:3] == [0, 0, 0]
            assert counts[kind][3] >= fewest[kind]


# --- the toric code's threshold -------------------------------------------------------------------


def test_the_toric_code_with_matching_crosses_between_nine_and_a_half_and_eleven_percent():
    # Below the threshold a bigger torus fails less often, above it more often. The published
    # threshold is 10.3% (Wang, Harrington and Preskill), and with even sizes the curves cross a
    # little above it. As there, the rate is for one kind of flip changing either stored qubit;
    # the two kinds are two samples of it.
    shots = 40000
    for p, falling in ((0.095, True), (0.11, False)):
        one_kind, either = [], []
        for side in (8, 12, 16):
            got = capacity.failures(catalogue.get(f"toric-{side}"), p, shots, "matching", seed=3)
            pooled = got["x_failures"] + got["z_failures"]
            one_kind.append((pooled / (2 * shots), *capacity.wilson(pooled, 2 * shots)))
            either.append(got["either_rate"])
        if falling:
            one_kind, either = one_kind[::-1], either[::-1]
        for (_, _, high), (_, low, _) in zip(one_kind, one_kind[1:], strict=False):
            assert high < low, (p, one_kind)  # apart by more than the two intervals
        assert either == sorted(either) and 0.15 < one_kind[0][0] < one_kind[2][0] < 0.45


# --- published rates for the bicycle codes --------------------------------------------------------


def _published(table, name, p):
    rows = PUBLISHED["bicycle_perfect_checks"][table][name]
    (row,) = [row for row in rows if row[0] == p]
    return row[1], row[2]


@pytest.mark.parametrize(
    "name, p, shots, factor, table",
    [
        ("72-12-6", 0.05, 20000, 0.5, "combination_sweep_order_10"),
        ("72-12-6", 0.05, 20000, 0.5, "order_0"),
        ("144-12-12", 0.05, 15000, 0.5, "combination_sweep_order_10"),
        ("144-12-12", 0.05, 15000, 0.5, "order_0"),
        ("144-12-12", 0.03, 50000, 0.625, "combination_sweep_order_10_scaling_0.625_not_plotted"),
    ],
)
def test_bposd_gives_the_published_rates_for_bicycle_codes(name, p, shots, factor, table):
    # Gong, Cammerer and Renes, arXiv:2403.18901, fig. 4: bit flips only, the same belief
    # propagation, and both repairs. A bicycle code's two kinds of check are each other's mirror
    # image, so here the two sides are two samples of their one number.
    rate, their_shots = _published(table, name, p)
    repair = {"osd_method": "OSD_0", "osd_order": 0} if table == "order_0" else {}
    decoder = capacity.settings("bposd", ms_scaling_factor=factor, **repair)
    got = capacity.failures(catalogue.get(f"bicycle-{name}"), p, shots, decoder, seed=11)
    ours = (got["x_failures"] + got["z_failures"]) / (2 * shots)
    error = math.sqrt(rate * (1 - rate) * (1 / (2 * shots) + 1 / their_shots))
    assert abs(ours - rate) < 4 * error, (ours, rate, error)
    assert error < 0.12 * rate  # the comparison is a sharp one


def test_the_scaling_factor_matters_as_published():
    # the same source: on the gross code at p = 3%, 0.625 in place of 0.5 costs a factor of
    # 2.5 (0.00282 against 0.00112). The ldpc package's own default, 1.0, breaks down a little
    # higher: at p = 4% it fails in 4 blocks of 10 where 0.5 fails in under 2 of 100.
    code = catalogue.get("bicycle-144-12-12")

    def run(p, shots, factor):
        decoder = capacity.settings("bposd", ms_scaling_factor=factor)
        return capacity.failures(code, p, shots, decoder, seed=11)

    counts = {}
    for factor in (0.5, 0.625):
        got = run(0.03, 50000, factor)
        counts[factor] = got["x_failures"] + got["z_failures"]
    assert 1.6 < counts[0.625] / counts[0.5] < 3.6
    assert run(0.04, 2000, 0.5)["either_rate"] < 0.03 < 0.3 < run(0.04, 2000, 1.0)["either_rate"]


# --- rates, intervals and settings ----------------------------------------------------------------


def test_wilson_interval_is_the_textbook_one():
    from scipy.stats import binomtest

    for count, shots in ((0, 10), (1, 10), (10, 10), (3, 1000), (500, 1000), (17, 123456)):
        low, high = capacity.wilson(count, shots)
        theirs = binomtest(count, shots).proportion_ci(confidence_level=0.95, method="wilson")
        assert low == pytest.approx(theirs.low, abs=1e-12)
        assert high == pytest.approx(theirs.high, abs=1e-12)
        assert 0.0 <= low <= count / shots <= high <= 1.0
    assert capacity.wilson(0, 1000)[0] == 0.0 and capacity.wilson(1000, 1000)[1] == 1.0
    assert capacity.wilson(0, 1000)[1] == pytest.approx(1.96**2 / (1000 + 1.96**2), rel=1e-4)
    assert capacity.wilson(0, 0) == (0.0, 1.0)


def test_rate_per_stored_qubit():
    for k, rates in ((1, (1e-9, 0.003, 0.2)), (12, (1e-9, 0.003, 0.2)), (746, (1e-9, 0.003))):
        for each in rates:
            block = 1 - (1 - each) ** k  # k stored qubits failing independently
            assert capacity.per_stored_qubit(block, k) == pytest.approx(each, rel=1e-6)
    assert capacity.per_stored_qubit(1e-15, 12) == pytest.approx(1e-15 / 12, rel=1e-9)
    assert capacity.per_stored_qubit(0.0, 12) == 0.0 and capacity.per_stored_qubit(1.0, 12) == 1.0
    assert capacity.per_stored_qubit(0.3, 1) == pytest.approx(0.3)


def test_a_result_holds_what_it_says():
    code = catalogue.get("hyperbolic-30")  # k = 8
    got = capacity.failures(code, 0.04, 3000, "matching", seed=1)
    assert (got["code"], got["family"], got["n"], got["k"], got["d"]) == (
        "hyperbolic-30", "hyperbolic", 60, 8, 4)  # fmt: skip
    assert got["p"] == 0.04 and got["seed"] == 1 and got["shots"] == got["max_shots"] == 3000
    assert got["decoder"] == {"decoder": "matching"} and got["noise"] == capacity.NOISE
    assert set(got["versions"]) == {"ldpc", "pymatching", "numpy"}
    x, z, either = (got[f"{kind}_failures"] for kind in ("x", "z", "either"))
    assert max(x, z) <= either <= x + z and 0 < x < z
    for kind, count in (("x", x), ("z", z), ("either", either)):
        assert got[f"{kind}_rate"] == count / 3000
        assert (got[f"{kind}_low"], got[f"{kind}_high"]) == capacity.wilson(count, 3000)
    for end in ("rate", "low", "high"):
        assert got[f"per_qubit_{end}"] == capacity.per_stored_qubit(got[f"either_{end}"], 8)
    assert got["per_qubit_low"] < got["per_qubit_rate"] < got["per_qubit_high"] < got["either_low"]
    assert got["seconds_per_shot"] == pytest.approx(
        got["x_seconds_per_shot"] + got["z_seconds_per_shot"])  # fmt: skip
    assert 0 < got["seconds_per_shot"] * 3000 < got["wall_seconds"]
    assert got["x_converged"] is None and got["x_unsolved"] == got["z_unsolved"] == 0
    json.dumps(got)  # goes into a file as it is
    belief = capacity.failures(code, 0.04, 200, "bposd", seed=1)
    assert 0.0 < belief["x_converged"] <= 1.0 and 0.0 < belief["z_converged"] <= 1.0


def test_settings_are_complete_and_mistakes_are_refused():
    assert capacity.settings("bposd") == {
        "decoder": "bposd", "bp_method": "minimum_sum", "ms_scaling_factor": 0.625,
        "max_iter": 100, "schedule": "parallel", "osd_method": "OSD_CS", "osd_order": 10,
    }  # fmt: skip
    assert capacity.settings("bplsd") == {
        "decoder": "bplsd", "bp_method": "minimum_sum", "ms_scaling_factor": 0.625,
        "max_iter": 100, "schedule": "parallel", "lsd_method": "LSD_CS", "lsd_order": 10,
        "bits_per_step": 1,
    }  # fmt: skip
    assert capacity.settings("matching") == {"decoder": "matching"}
    changed = capacity.settings("bposd", ms_scaling_factor=1, osd_order="3")
    assert changed["ms_scaling_factor"] == 1.0 and isinstance(changed["ms_scaling_factor"], float)
    assert changed["osd_order"] == 3
    assert capacity.settings(changed) == changed
    assert capacity.settings(changed, max_iter=7)["max_iter"] == 7 and changed["max_iter"] == 100
    with pytest.raises(ValueError, match="no decoder called"):
        capacity.settings("union-find")
    with pytest.raises(ValueError, match="no setting"):
        capacity.settings("bposd", osd_ordre=3)
    with pytest.raises(ValueError, match="no setting"):
        capacity.settings("matching", max_iter=3)
    checks, stored = sides(STEANE)["x"]
    # a repair order that the method does not take: the package refuses one and quietly drops
    # the other, which is caught here by asking the decoder what it is using
    with pytest.raises(ValueError):
        capacity.make_decoder(capacity.settings("bposd", osd_method="OSD_0"), checks, 0.05, stored)
    with pytest.raises(ValueError, match="reports"):
        capacity.make_decoder(capacity.settings("bplsd", lsd_method="LSD_0"), checks, 0.05, stored)
    for good in (capacity.settings("bposd", osd_method="OSD_0", osd_order=0),
                 capacity.settings("bplsd", lsd_method="LSD_0", lsd_order=0),
                 capacity.settings("bposd", bp_method="product_sum", schedule="serial", max_iter=0),
                 capacity.settings("bposd", osd_method="OSD_E", osd_order=3)):  # fmt: skip
        made = capacity.make_decoder(good, checks, 0.05, stored)
        assert made.decode(np.array([[1, 0, 1]], dtype=np.uint8)).shape == (1, 7)


def test_decoders_refuse_codes_they_cannot_take():
    code = catalogue.get("bicycle-72-12-6")
    lx, lz = catalogue.logicals(code)
    with pytest.raises(ValueError, match="at most two checks"):
        capacity.make_decoder("matching", code.hz, 0.05, lz)
    for table in ("most-likely", "fewest-flips"):
        with pytest.raises(ValueError, match="every pattern"):
            capacity.make_decoder(table, code.hz, 0.05, lz)
    # only the likeliest-answer table needs to know what is stored
    checks = sides(STEANE)["x"][0]
    nothing_tripped = np.zeros((1, 3), dtype=np.uint8)
    for decoder in ("bposd", "bplsd", "fewest-flips"):
        answer = capacity.make_decoder(decoder, checks, 0.05).decode(nothing_tripped)
        assert answer.shape == (1, 7) and not answer.any()
    with pytest.raises(ValueError, match="needs the stored"):
        capacity.make_decoder("most-likely", checks, 0.05)
    for p in (0.0, 0.5, -0.1):
        with pytest.raises(ValueError):
            capacity.failures(STEANE, p, 10, "fewest-flips")
    with pytest.raises(ValueError):
        capacity.failures(STEANE, 0.1, 0, "fewest-flips")


# --- seeds, batches and the stop rule -------------------------------------------------------------

TIMES = {"seconds_per_shot", "x_seconds_per_shot", "z_seconds_per_shot", "wall_seconds"}


def _counts(result):
    return {key: value for key, value in result.items() if key not in TIMES}


def test_the_same_seed_gives_the_same_counts():
    first = capacity.failures(BICYCLE18, 0.08, 3000, "bposd", seed=5)
    assert _counts(capacity.failures(BICYCLE18, 0.08, 3000, "bposd", seed=5)) == _counts(first)
    other = capacity.failures(BICYCLE18, 0.08, 3000, "bposd", seed=6)
    assert (other["x_failures"], other["z_failures"]) != (first["x_failures"], first["z_failures"])
    # the flips of a shot do not depend on how the shots are cut into batches
    small_batches = capacity.failures(BICYCLE18, 0.08, 3000, "bposd", seed=5, batch=77)
    for key in ("shots", "x_failures", "z_failures", "either_failures"):
        assert small_batches[key] == first[key]
    # the code's name and p are mixed into the seed, and the two kinds of flip are drawn apart
    stream = capacity._streams("bicycle-18", 0.08, 5)
    again = capacity._streams("bicycle-18", 0.08, 5)
    assert (stream["x"].random(50) == again["x"].random(50)).all()
    assert (stream["x"].random(50) != stream["z"].random(50)).all()
    drawn = capacity._streams("bicycle-18", 0.08, 5)["x"].random(50)
    for other in (("bicycle-19", 0.08, 5), ("bicycle-18", 0.081, 5), ("bicycle-18", 0.08, 4)):
        assert (capacity._streams(*other)["x"].random(50) != drawn).all()


def test_two_decoders_given_one_seed_are_shown_the_same_syndromes(monkeypatch):
    shown = {}

    def recording(name, maker):
        class Recording(maker):
            def decode(self, syndromes):
                shown.setdefault(name, []).append(syndromes.copy())
                return super().decode(syndromes)

        return Recording

    for name in ("matching", "fewest-flips"):
        monkeypatch.setitem(capacity._MAKERS, name, recording(name, capacity._MAKERS[name]))
        capacity.failures(TORUS3, 0.08, 500, name, seed=9, batch=100)
    assert len(shown["matching"]) == 10  # five batches of bit flips and five of phase flips
    for a, b in zip(shown["matching"], shown["fewest-flips"], strict=True):
        assert a.shape == (100, 9) and (a == b).all() and a.any()


def test_the_stop_rule_stops_on_the_batch_that_reaches_the_failures():
    kwargs = dict(decoder="fewest-flips", seed=1, batch=100)
    stopped = capacity.failures(SHOR, 0.1, 100000, max_failures=50, **kwargs)
    assert stopped["shots"] % 100 == 0 and stopped["shots"] < 100000
    assert stopped["either_failures"] >= 50 and stopped["max_failures"] == 50
    # the same shots without the rule: the batch before had not reached 50, this one has
    before = capacity.failures(SHOR, 0.1, stopped["shots"] - 100, **kwargs)
    assert before["either_failures"] < 50
    same = capacity.failures(SHOR, 0.1, stopped["shots"], **kwargs)
    assert same["either_failures"] == stopped["either_failures"]
    # with failures to spare, the shots run out first
    assert capacity.failures(SHOR, 0.1, 300, max_failures=10**6, **kwargs)["shots"] == 300


def test_a_correction_that_leaves_checks_tripped_is_a_failure(monkeypatch):
    class Idle:
        """A decoder that proposes nothing."""

        converged = None

        def __init__(self, chosen, checks, p, stored):
            self.n = checks.shape[1]

        def decode(self, syndromes):
            return np.zeros((len(syndromes), self.n), dtype=np.uint8)

    monkeypatch.setitem(capacity._MAKERS, "matching", Idle)
    p, shots = 0.1, 20000
    got = capacity.failures(SHOR, p, shots, "matching", seed=3)
    # bit flips trip no check when each block of three has none or all three flipped; phase
    # flips when the three blocks have the same parity of flips
    quiet_x = ((1 - p) ** 3 + p**3) ** 3
    odd = (1 - (1 - 2 * p) ** 3) / 2
    quiet_z = (1 - odd) ** 3 + odd**3
    assert within(got["x_unsolved"], shots, 1 - quiet_x)
    assert within(got["z_unsolved"], shots, 1 - quiet_z)
    # Bit flips that trip nothing are whole blocks flipped, and an odd number of whole blocks
    # changes the stored qubit: those shots fail too, though nothing is left tripped.
    silent = 3 * p**3 * (1 - p) ** 6 + p**9
    assert within(got["x_failures"] - got["x_unsolved"], shots, silent)
    assert got["z_failures"] >= got["z_unsolved"] > 0


# --- the command line -----------------------------------------------------------------------------


def test_the_command_line_appends_and_takes_up_where_it_stopped(tmp_path, capsys):
    out = tmp_path / "rates.jsonl"
    base = ["--out", str(out), "--codes", "toric-4", "hyperbolic-30", "--decoder", "matching",
            "--shots", "400", "--failures", "30", "--batch", "100"]  # fmt: skip
    assert capacity.main([*base, "--p", "0.05", "0.08", "--seed", "1", "2"]) == 0
    rows = capacity.read(out)
    assert len(rows) == 8 and len(out.read_text().splitlines()) == 8
    assert [(r["code"], r["p"], r["seed"]) for r in rows[:3]] == [
        ("toric-4", 0.05, 1), ("toric-4", 0.05, 2), ("toric-4", 0.08, 1)]  # fmt: skip
    direct = capacity.failures(catalogue.get("toric-4"), 0.05, 400, "matching", 1,
                               max_failures=30, batch=100)  # fmt: skip
    assert _counts(rows[0]) == _counts(direct)

    # the same command again adds nothing
    capsys.readouterr()
    assert capacity.main([*base, "--p", "0.05", "0.08", "--seed", "1", "2"]) == 0
    assert len(capacity.read(out)) == 8 and capsys.readouterr().out.count("already in") == 8

    # a run stopped while writing leaves half a line: it is left out, and the next line is whole
    with out.open("a") as handle:
        handle.write('{"code": "toric-4", "p": 0.0')
    assert len(capacity.read(out)) == 8
    assert capacity.main([*base, "--p", "0.05", "0.11", "--seed", "1"]) == 0
    rows = capacity.read(out)
    assert len(rows) == 10 and [r["p"] for r in rows[8:]] == [0.11, 0.11]

    # a changed setting is a different run
    assert capacity.main([*base[:-2], "--batch", "50", "--p", "0.05", "--seed", "1"]) == 0
    assert len(capacity.read(out)) == 12

    # settings reach the decoder and the file
    changed = ["--set", "ms_scaling_factor=0.5", "osd_method=OSD_0", "osd_order=0"]
    assert capacity.main(["--out", str(out), "--codes", "bicycle-72-12-6", "--p", "0.05",
                          "--shots", "200", "--decoder", "bposd", *changed]) == 0  # fmt: skip
    last = capacity.read(out)[-1]
    assert last["decoder"] == capacity.settings("bposd", ms_scaling_factor=0.5,
                                                osd_method="OSD_0", osd_order=0)  # fmt: skip
    with pytest.raises(KeyError):
        capacity.main(["--out", str(out), "--codes", "toric-5", "--p", "0.05", "--shots", "10"])


def test_the_script_runs_from_anywhere(tmp_path):
    import subprocess

    out = tmp_path / "rates.jsonl"
    command = [sys.executable, str(HERE / "capacity.py"), "--out", str(out), "--codes", "toric-4",
               "--p", "0.05", "--decoder", "matching", "--shots", "300"]  # fmt: skip
    done = subprocess.run(command, cwd=tmp_path, capture_output=True, text=True, timeout=120)
    assert done.returncode == 0, done.stderr
    (row,) = capacity.read(out)
    direct = capacity.failures(catalogue.get("toric-4"), 0.05, 300, "matching", 0)
    assert _counts(row) == _counts(direct)


def test_pooling_adds_seeds_up():
    code = catalogue.get("toric-4")
    rows = [capacity.failures(code, 0.06, 500, "matching", seed) for seed in (1, 2, 3)]
    rows.append(capacity.failures(code, 0.08, 500, "matching", 1))
    pooled = capacity.pool(rows)
    assert [(r["p"], r["seeds"], r["shots"]) for r in pooled] == [
        (0.06, [1, 2, 3], 1500), (0.08, [1], 500)]  # fmt: skip
    first = pooled[0]
    for kind in ("x", "z", "either"):
        total = sum(r[f"{kind}_failures"] for r in rows[:3])
        assert first[f"{kind}_failures"] == total and first[f"{kind}_rate"] == total / 1500
        assert (first[f"{kind}_low"], first[f"{kind}_high"]) == capacity.wilson(total, 1500)
    assert first["per_qubit_rate"] == capacity.per_stored_qubit(first["either_rate"], 2)
    assert first["decoder"] == {"decoder": "matching"}
    with pytest.raises(ValueError, match="twice"):
        capacity.pool([rows[0], rows[0]])


# --- mistakes planted on purpose ------------------------------------------------------------------

SIDES_LINE = 'checks, stored = {"x": (code.hz, lz), "z": (code.hx, lx)}[kind]'
PLANTED = {
    "phase flips are never judged": (
        SIDES_LINE, 'checks, stored = {"x": (code.hz, lz), "z": (code.hx, lx * 0)}[kind]'),
    "bit flips are never judged": (
        SIDES_LINE, 'checks, stored = {"x": (code.hz, lz * 0), "z": (code.hx, lx)}[kind]'),
    "phase flips are judged against the operators meant for bit flips": (
        SIDES_LINE, 'checks, stored = {"x": (code.hz, lz), "z": (code.hx, lz)}[kind]'),
    "bit flips are judged against the operators meant for phase flips": (
        SIDES_LINE, 'checks, stored = {"x": (code.hz, lx), "z": (code.hx, lx)}[kind]'),
    "the two kinds of flip are shown to each other's checks": (
        SIDES_LINE, 'checks, stored = {"x": (code.hx, lx), "z": (code.hz, lz)}[kind]'),
    "any flip left over counts as a failure": (
        "failed = unsolved | _odd(self.stored, left).any(axis=1)",
        "failed = unsolved | left.any(axis=1)"),
    "the block's count forgets the bit flips": (
        "failed |= side.judge(", "failed = side.judge("),
    "phase flips are the bit flips over again": (
        'return {"x": np.random.default_rng(x), "z": np.random.default_rng(z)}',
        'return {"x": np.random.default_rng(x), "z": np.random.default_rng(x)}'),
    "flips come at the wrong rate": (
        ".random((size, code.n)) < p)", ".random((size, code.n)) < 0.9 * p)"),
    "the error is forgotten and the correction judged alone": (
        "left = flips ^ np.asarray(corrections, dtype=np.uint8)",
        "left = np.asarray(corrections, dtype=np.uint8)"),
}  # fmt: skip


def the_check_that_must_catch_them(cap):
    """Sampling against exact rates on three small codes: one whose sides are alike, and two
    whose sides differ."""
    for code in (STEANE, SHOR, FIFTEEN):
        sampling_agrees(cap, code, 0.08, "fewest-flips", 40000)


def test_the_simulator_as_written_passes_the_check_the_planted_mistakes_must_fail():
    the_check_that_must_catch_them(capacity)


@pytest.mark.parametrize("mistake", sorted(PLANTED))
def test_a_planted_mistake_is_caught(mistake, tmp_path):
    old, new = PLANTED[mistake]
    text = (HERE / "capacity.py").read_text()
    assert text.count(old) == 1, "the line to spoil is not there: the test needs rewriting"
    path = tmp_path / "capacity_spoiled.py"
    path.write_text(text.replace(old, new))
    spec = importlib.util.spec_from_file_location("capacity_spoiled", path)
    spoiled = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(spoiled)
    with pytest.raises(AssertionError, match="the exact rate is|does not undo"):
        the_check_that_must_catch_them(spoiled)
