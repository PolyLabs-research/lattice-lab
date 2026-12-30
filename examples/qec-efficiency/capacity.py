"""How often a code loses what it stores under the simplest noise, and how long decoding takes.

    python examples/qec-efficiency/capacity.py --out rates.jsonl --codes toric-8 toric-12 \\
        --p 0.09 0.11 --decoder matching --shots 20000 --failures 200

**The noise.** Every data qubit suffers a bit flip (X) with probability p and, independently, a
phase flip (Z) with probability p. Then every check is read once, perfectly. This is the first of
the two kinds of noise in PREDICTIONS.md. It is cheap, and kind to every code, because real checks
are read by noisy circuits. It shows what a code and its decoder can do before a circuit comes in.

**One shot.** The bit flips trip Z-type checks (`code.hz`) and the phase flips trip X-type checks
(`code.hx`). The two kinds are independent, so each is decoded on its own: the decoder is shown
which checks tripped and proposes flips to undo them. What is left, error plus correction, trips
no check. The shot fails on the bit-flip side (called `x` in every result) when what is left
changes a stored qubit: when it shares an odd number of qubits with some row of the catalogue's
`lz`. On the phase-flip side (`z`) the test is against `lx`. Leftover flips that change nothing
stored are not a failure, however many qubits they touch: they are a product of checks. A decoder
whose correction does not undo the checks it was shown is counted as failing, and counted apart
as `unsolved`. The block fails when either side does.

**What `failures` returns.** The shots taken; the failures on each side and on either; each as a
rate with a 95% interval (Wilson's, which behaves when failures are few or none); the rate per
stored qubit, 1 - (1 - P)^(1/k) for a block that fails with probability P, with P's interval
carried through; the seconds per shot spent inside the decoder; and the decoder's settings.

**Decoders.** All are made by `make_decoder` and have one method, `decode(syndromes)`, which takes
a row of tripped checks for each shot and returns a row of flips for each.

- `bposd`: belief propagation, then ordered-statistics repair when it has not settled (the `ldpc`
  package). Works on any code.
- `bplsd`: belief propagation, then the same package's localised repair, which is meant to be
  faster.
- `matching`: minimum-weight matching (PyMatching), for checks where every qubit lies in at most
  two: the surface codes. It finds a lightest correction, always.
- `most-likely` and `fewest-flips`: tables made by going through every pattern of flips, for codes
  of about twenty qubits or fewer. The first picks the likeliest answer given the checks, which no
  decoder can beat; the second a lightest pattern. They exist so that the rest of this file can be
  tested against numbers known exactly.

`settings(name)` gives a decoder's full settings and every result records them. The scaling
factor of belief propagation matters a great deal (VALIDATION.md, section 4), and the `ldpc`
package's own default of 1.0 is a poor one for these codes, so it is always set here.

**Exact numbers for small cases.** `failing_patterns` puts every pattern of up to some number of
flips through a decoder and counts those it fails on. With every pattern counted that gives the
decoder's failure rate exactly; with the light ones only it gives the rate at small p to within a
stated remainder. The tests use both to check the sampling.
"""

from __future__ import annotations

import argparse
import importlib.metadata
import itertools
import json
import math
import os
import sys
import time
import zlib
from pathlib import Path

import catalogue
import numpy as np
from scipy import sparse

Z95 = 1.959963984540054  # the normal deviate that leaves 2.5% in each tail
BATCH = 1000  # shots decoded between two looks at the stop rule
TABLE_BITS = 22  # a table decoder goes through 2^n patterns and keeps 2^(checks + k) sums

# Belief propagation as Gong, Cammerer and Renes ran it for the bicycle codes with perfect checks
# (arXiv:2403.18901, their fig. 4; VALIDATION.md, section 4): min-sum, every message updated at
# once, 100 iterations, then a combination sweep of order 10. They found the scaling factor 0.5
# best up to 144 qubits and 0.625 best at 288.
BELIEF = {
    "bp_method": "minimum_sum",  # or "product_sum"
    "ms_scaling_factor": 0.625,  # min-sum only; 0 means 1 - 2^-iteration, growing as it goes
    "max_iter": 100,  # iterations before belief propagation gives up; 0 means the qubit count
    "schedule": "parallel",  # or "serial"
}
DEFAULTS = {
    "bposd": {**BELIEF, "osd_method": "OSD_CS", "osd_order": 10},  # or "OSD_0" (order 0), "OSD_E"
    "bplsd": {**BELIEF, "lsd_method": "LSD_CS", "lsd_order": 10, "bits_per_step": 1},
    "matching": {},
    "most-likely": {},
    "fewest-flips": {},
}
VERSIONS = {name: importlib.metadata.version(name) for name in ("ldpc", "pymatching", "numpy")}
NOISE = (
    "each data qubit: an X flip with probability p and, independently, a Z flip with probability "
    "p; every check read once, perfectly"
)


def settings(decoder: str | dict = "bposd", **changes) -> dict:
    """A decoder's full settings: its name under "decoder", then every option with its value.

    `decoder` is a name from DEFAULTS, or settings already (a dict with "decoder" in it), and the
    keyword arguments change options. An option the decoder does not have is refused: a mistyped
    name must not pass for a setting that was applied."""
    given = {"decoder": decoder} if isinstance(decoder, str) else dict(decoder)
    given.update(changes)
    name = given.pop("decoder", None)
    if name not in DEFAULTS:
        raise ValueError(f"no decoder called {name!r}: choose from {sorted(DEFAULTS)}")
    unknown = sorted(set(given) - set(DEFAULTS[name]))
    if unknown:
        raise ValueError(f"{name} has no setting {unknown}: it has {sorted(DEFAULTS[name])}")
    # Each value in the type of its default, so that 1 and 1.0 are recorded as one setting.
    given = {key: type(DEFAULTS[name][key])(value) for key, value in given.items()}
    return {"decoder": name, **DEFAULTS[name], **given}


# --- the decoders ---------------------------------------------------------------------------------


class _Belief:
    """Belief propagation with a repair step, from the ldpc package. It takes one syndrome at a
    time, so a batch is a loop. `converged` counts the syndromes that belief propagation settled
    by itself, without the repair: the repair is the slow part."""

    def __init__(self, chosen: dict, checks: np.ndarray, p: float, stored: np.ndarray):
        options = {key: value for key, value in chosen.items() if key != "decoder"}
        matrix = sparse.csr_matrix(checks)
        if chosen["decoder"] == "bposd":
            from ldpc import BpOsdDecoder

            self._decoder = BpOsdDecoder(matrix, error_rate=float(p), **options)
            used = {"osd_method": self._decoder.osd_method, "osd_order": self._decoder.osd_order}
        else:
            from ldpc.bplsd_decoder import BpLsdDecoder

            self._decoder = BpLsdDecoder(matrix, error_rate=float(p), **options)
            used = {"lsd_method": self._decoder.lsd_method, "lsd_order": self._decoder.lsd_order}
        for key in ("bp_method", "ms_scaling_factor", "schedule", "max_iter"):
            used[key] = getattr(self._decoder, key)
        # The package changes some settings without saying (an order with a method that takes
        # none becomes 0), so what it reports back is compared with what was asked for.
        asked = dict(options, max_iter=options["max_iter"] or checks.shape[1])
        for key, value in used.items():
            if str(type(asked[key])(value)).lower() != str(asked[key]).lower():
                raise ValueError(f"{chosen['decoder']}: asked for {key}={asked[key]!r}, the "
                                 f"decoder reports {value!r}")  # fmt: skip
        self.n = checks.shape[1]
        self.converged = 0

    def decode(self, syndromes: np.ndarray) -> np.ndarray:
        out = np.zeros((len(syndromes), self.n), dtype=np.uint8)
        decoder, converged = self._decoder, 0
        for i, syndrome in enumerate(np.ascontiguousarray(syndromes, dtype=np.uint8)):
            out[i] = decoder.decode(syndrome)
            converged += decoder.converge
        self.converged += converged
        return out


class _Matching:
    """Minimum-weight matching. Every qubit is an edge between the two checks it lies in (or from
    its one check to nowhere), all edges equally heavy, so the correction is a lightest set of
    flips with the given syndrome. p plays no part."""

    converged = None

    def __init__(self, chosen: dict, checks: np.ndarray, p: float, stored: np.ndarray):
        import pymatching

        most = int(np.asarray(checks).sum(axis=0).max())
        if most > 2:
            raise ValueError(f"matching needs every qubit in at most two checks; one is in {most}")
        self._matching = pymatching.Matching.from_check_matrix(sparse.csc_matrix(checks))

    def decode(self, syndromes: np.ndarray) -> np.ndarray:
        return self._matching.decode_batch(np.ascontiguousarray(syndromes, dtype=np.uint8))


def _numbers(matrix: np.ndarray) -> list[int]:
    """Each row of zeros and ones as a whole number, bit q for column q."""
    return [sum(1 << int(q) for q in np.flatnonzero(row)) for row in np.asarray(matrix)]


def _readings(patterns: np.ndarray, rows: list[int]) -> np.ndarray:
    """For each pattern (a whole number, bit q for qubit q) the whole number whose bit r says
    whether the pattern shares an odd number of qubits with row r."""
    out = np.zeros(patterns.shape, dtype=np.int64)
    for r, row in enumerate(rows):
        out |= (np.bitwise_count(patterns & np.uint64(row)).astype(np.int64) & 1) << r
    return out


class _Table:
    """A decoder made by going through every pattern of flips on a small code.

    `fewest-flips` answers each syndrome with a lightest pattern that has it; of several, the one
    that comes first when a pattern is read as a whole number, bit q for qubit q. `most-likely`
    sorts the patterns with a syndrome by what they do to the stored qubits, adds up the
    probability of each sort, and answers with a lightest pattern of the likeliest sort (of two
    equally likely, the sort that comes first by the same reading). Given the syndrome that is
    the best guess there is, so no decoder fails less often."""

    converged = None

    def __init__(self, chosen: dict, checks: np.ndarray, p: float, stored: np.ndarray):
        m, n = np.asarray(checks).shape
        if max(n, m + (0 if stored is None else len(stored))) > TABLE_BITS:
            raise ValueError(f"{chosen['decoder']} goes through every pattern of flips: at most "
                             f"{TABLE_BITS} qubits, or checks and stored qubits")  # fmt: skip
        self.n = n
        patterns = np.arange(1 << n, dtype=np.uint64)
        weight = np.bitwise_count(patterns).astype(np.int64)
        syndrome = _readings(patterns, _numbers(checks))
        lightest_first = np.lexsort((patterns, weight))
        if chosen["decoder"] == "most-likely":
            # Number each (syndrome, sort) cell, add up the probability in each, and keep for
            # every syndrome the cell with the most.
            sorts = 1 << len(stored)
            cell = syndrome * sorts + _readings(patterns, _numbers(stored))
            chance = np.bincount(
                cell, weights=p**weight * (1 - p) ** (n - weight), minlength=(1 << m) * sorts
            ).reshape(1 << m, sorts)
            keep = cell == syndrome * sorts + chance.argmax(axis=1)[syndrome]
            lightest_first = lightest_first[keep[lightest_first]]
        seen, first = np.unique(syndrome[lightest_first], return_index=True)
        self._answer = np.full(1 << m, -1, dtype=np.int64)
        self._answer[seen] = patterns[lightest_first[first]].astype(np.int64)
        self._place = np.int64(1) << np.arange(m, dtype=np.int64)
        self._qubits = np.arange(n, dtype=np.int64)

    def decode(self, syndromes: np.ndarray) -> np.ndarray:
        answers = self._answer[np.asarray(syndromes, dtype=np.int64) @ self._place]
        if (answers < 0).any():
            raise ValueError("a syndrome that no pattern of flips gives")
        return ((answers[:, None] >> self._qubits) & 1).astype(np.uint8)


_MAKERS = {
    "bposd": _Belief,
    "bplsd": _Belief,
    "matching": _Matching,
    "most-likely": _Table,
    "fewest-flips": _Table,
}


def make_decoder(decoder: str | dict, checks: np.ndarray, p: float, stored=None):
    """A decoder for one kind of flip: an object whose `decode(syndromes)` takes an array with a
    row for each shot and a column for each check (1 where the check tripped) and returns an array
    with a row for each shot and a column for each qubit (1 where it proposes a flip).

    `checks` are the checks that see this kind of flip, and p its probability on each qubit.
    `stored` are the stored qubits' operators that the flips are judged against; only
    `most-likely` looks at them, and cannot be made without them."""
    chosen = settings(decoder)
    if stored is None and chosen["decoder"] == "most-likely":
        raise ValueError("most-likely needs the stored qubits' operators")
    return _MAKERS[chosen["decoder"]](chosen, np.asarray(checks, dtype=np.uint8), p, stored)


# --- one batch of shots, judged -------------------------------------------------------------------


def _sparse(matrix: np.ndarray):
    return sparse.csr_matrix(np.asarray(matrix, dtype=np.int32))


def _odd(matrix, flips: np.ndarray) -> np.ndarray:
    """(shots, rows): 1 where the row of the sparse matrix shares an odd number of qubits with
    the shot's flips. Counted in 32-bit whole numbers, so nothing wraps round."""
    return np.ascontiguousarray(((matrix @ flips.T.astype(np.int32)) & 1).T.astype(np.uint8))


class _Side:
    """One kind of flip on one code: the checks that see it, the stored qubits' operators that
    judge it, and a decoder. `kind` is "x" for bit flips, which the Z-type checks see and the
    Z-type operators judge, and "z" for phase flips, with the X-type checks and operators."""

    def __init__(self, code: catalogue.Code, kind: str, p: float, chosen: dict):
        lx, lz = catalogue.logicals(code)
        checks, stored = {"x": (code.hz, lz), "z": (code.hx, lx)}[kind]
        self.decoder = make_decoder(chosen, checks, p, stored)
        self.checks, self.stored = _sparse(checks), _sparse(stored)
        self.failed = self.unsolved = 0
        self.seconds = 0.0

    def judge(self, flips: np.ndarray) -> np.ndarray:
        """Decode each row of flips from its syndrome alone. Returns, for each row, whether what
        is left changes a stored qubit, or still trips a check."""
        syndromes = _odd(self.checks, flips)
        began = time.perf_counter()
        corrections = self.decoder.decode(syndromes)
        self.seconds += time.perf_counter() - began
        left = flips ^ np.asarray(corrections, dtype=np.uint8)
        unsolved = _odd(self.checks, left).any(axis=1)
        failed = unsolved | _odd(self.stored, left).any(axis=1)
        self.unsolved += int(unsolved.sum())
        self.failed += int(failed.sum())
        return failed


# --- rates and their intervals --------------------------------------------------------------------


def wilson(count: int, shots: int, z: float = Z95) -> tuple[float, float]:
    """Wilson's interval for a probability, from `count` events in `shots` tries: the
    probabilities under which a count this far from its mean is no more than z standard deviations
    out. Unlike the plain estimate plus or minus its error, it stays inside 0 to 1 and does not
    shrink to nothing when the count is 0."""
    if shots <= 0:
        return 0.0, 1.0
    centre = (count + z * z / 2) / (shots + z * z)
    half = z * math.sqrt(count * (shots - count) / shots + z * z / 4) / (shots + z * z)
    low = 0.0 if count == 0 else max(0.0, centre - half)
    high = 1.0 if count == shots else min(1.0, centre + half)
    return low, high


def per_stored_qubit(block: float, k: int) -> float:
    """1 - (1 - P)^(1/k): the failure rate of each of k stored qubits that would give the block's
    rate P if they failed independently. It sets codes that store different numbers side by side.
    Worked through logarithms so that a small P is not lost to rounding."""
    if block >= 1.0:
        return 1.0
    return -math.expm1(math.log1p(-block) / k)


def _rates(k: int, shots: int, x: int, z: int, either: int) -> dict:
    """Each count as a rate with its interval, and the rate per stored qubit from `either`. The
    map from a block's rate to a stored qubit's rises steadily, so it carries an interval's two
    ends to the ends of an interval with the same coverage."""
    out = {}
    for name, count in (("x", x), ("z", z), ("either", either)):
        low, high = wilson(count, shots)
        out[f"{name}_rate"] = count / shots if shots else None
        out[f"{name}_low"], out[f"{name}_high"] = low, high
    out["per_qubit_rate"] = per_stored_qubit(either / shots, k) if shots else None
    out["per_qubit_low"] = per_stored_qubit(out["either_low"], k)
    out["per_qubit_high"] = per_stored_qubit(out["either_high"], k)
    return out


# --- sampling -------------------------------------------------------------------------------------


def _streams(name: str, p: float, seed: int) -> dict:
    """Two random streams, one for each kind of flip, fixed by the seed, the code's name and p.

    Each stream is used a row at a time, so the flips of shot i do not depend on the batch size.
    The name and p are mixed in so that two codes of one size, or one code at two noise levels,
    are not given the same flips; the decoder is left out so that two decoders given the same
    seed are tried on the same flips."""
    entropy = [int(seed), zlib.crc32(name.encode()), int(np.float64(p).view(np.uint64))]
    x, z = np.random.SeedSequence(entropy).spawn(2)
    return {"x": np.random.default_rng(x), "z": np.random.default_rng(z)}


def failures(
    code: catalogue.Code,
    p: float,
    shots: int,
    decoder: str | dict = "bposd",
    seed: int = 0,
    *,
    max_failures: int | None = None,
    batch: int = BATCH,
) -> dict:
    """Sample the noise on a code and count the shots its decoder fails on.

    Shots are taken a batch at a time until `shots` are done or, if `max_failures` is given, the
    block has failed that many times: the count is looked at between batches, so a run stops on a
    whole batch and can overshoot. Stopping on a count of failures makes the rate come out a
    little high, by about one part in `max_failures`; that is small beside the interval.

    The result is a dict that goes straight into JSON:

    - `code`, `family`, `n`, `k`, `d`, `noise`, `p`, `seed`, `batch`, `max_shots`,
      `max_failures`, `decoder` (its full settings) and `versions` (of the decoding packages);
    - `shots`: how many were taken;
    - `x_failures`, `z_failures`, `either_failures`: shots where bit flips, phase flips, or
      either changed a stored qubit after correction;
    - `x_rate`, `x_low`, `x_high` and the same for `z` and `either`: each count over the shots,
      with Wilson's 95% interval;
    - `per_qubit_rate`, `per_qubit_low`, `per_qubit_high`: 1 - (1 - P)^(1/k) of the `either`
      rate and of its interval's ends;
    - `seconds_per_shot`: time inside the decoder for one shot, both kinds of flip together;
      `x_seconds_per_shot` and `z_seconds_per_shot` are its two parts, and `wall_seconds` the
      whole call, sampling and checking included;
    - `x_unsolved`, `z_unsolved`: shots whose correction left a check tripped (counted as
      failures; a sound decoder gives none);
    - `x_converged`, `z_converged`: for bposd and bplsd, the share of shots that belief
      propagation settled without the repair step; None for the other decoders.

    The same code name, p, seed, batch, shot limits and decoder give the same counts again."""
    if not 0.0 < p < 0.5:
        raise ValueError(f"p must be between 0 and 1/2, not {p}")
    if shots < 1 or batch < 1 or seed < 0 or (max_failures is not None and max_failures < 1):
        raise ValueError("shots, batch and max_failures must be at least 1, and the seed 0")
    began = time.perf_counter()
    chosen = settings(decoder)
    sides = {kind: _Side(code, kind, p, chosen) for kind in ("x", "z")}
    streams = _streams(code.name, p, seed)
    done = either = 0
    while done < shots and (max_failures is None or either < max_failures):
        size = min(batch, shots - done)
        failed = np.zeros(size, dtype=bool)
        for kind, side in sides.items():
            failed |= side.judge((streams[kind].random((size, code.n)) < p).astype(np.uint8))
        either += int(failed.sum())
        done += size
    x, z = sides["x"], sides["z"]
    share = {kind: side.decoder.converged for kind, side in sides.items()}
    return {
        "code": code.name,
        "family": code.family,
        "n": code.n,
        "k": code.k,
        "d": code.d,
        "noise": NOISE,
        "p": p,
        "seed": seed,
        "batch": batch,
        "max_shots": shots,
        "max_failures": max_failures,
        "decoder": chosen,
        "versions": VERSIONS,
        "shots": done,
        "x_failures": x.failed,
        "z_failures": z.failed,
        "either_failures": either,
        **_rates(code.k, done, x.failed, z.failed, either),
        "seconds_per_shot": (x.seconds + z.seconds) / done,
        "x_seconds_per_shot": x.seconds / done,
        "z_seconds_per_shot": z.seconds / done,
        "x_unsolved": x.unsolved,
        "z_unsolved": z.unsolved,
        "x_converged": None if share["x"] is None else share["x"] / done,
        "z_converged": None if share["z"] is None else share["z"] / done,
        "wall_seconds": time.perf_counter() - began,
    }


def pool(rows: list[dict]) -> list[dict]:
    """Add up results for the same code, noise level, decoder and stop rule taken with different
    seeds, and work the rates out again from the totals. A seed that appears twice in a group is
    refused: its shots would be counted twice. Times are averaged over the shots."""
    groups: dict[tuple, list[dict]] = {}
    for row in rows:
        key = (row["code"], row["p"], json.dumps(row["decoder"], sort_keys=True),
               row["batch"], row["max_shots"], row["max_failures"])  # fmt: skip
        groups.setdefault(key, []).append(row)
    out = []
    for group in groups.values():
        seeds = [row["seed"] for row in group]
        if len(set(seeds)) != len(seeds):
            raise ValueError(f"{group[0]['code']} at p = {group[0]['p']}: a seed appears twice")
        first = group[0]
        shots = sum(row["shots"] for row in group)
        total = {key: sum(row[key] for row in group)
                 for key in ("x_failures", "z_failures", "either_failures",
                             "x_unsolved", "z_unsolved")}  # fmt: skip
        pooled = {key: first[key] for key in ("code", "family", "n", "k", "d", "noise", "p")}
        pooled.update(seeds=seeds, decoder=first["decoder"], shots=shots, **total)
        pooled.update(_rates(first["k"], shots, total["x_failures"], total["z_failures"],
                             total["either_failures"]))  # fmt: skip
        for key in ("seconds_per_shot", "x_seconds_per_shot", "z_seconds_per_shot"):
            pooled[key] = sum(row[key] * row["shots"] for row in group) / shots
        out.append(pooled)
    return out


# --- exact counts on small cases ------------------------------------------------------------------


def failing_patterns(
    code: catalogue.Code,
    p: float,
    decoder: str | dict = "bposd",
    max_weight: int | None = None,
    chunk: int = 20000,
) -> dict:
    """Put every pattern of at most `max_weight` flips through the decoder and count the ones it
    fails on: `x[w]` of the patterns of w bit flips and `z[w]` of the patterns of w phase flips,
    out of C(n, w) each. With `max_weight` left out every pattern is counted, 2^n of them.

    Every decoder here answers a syndrome the same way each time, so these counts fix its failure
    rate: `exact_rates` turns them into it. p matters only to decoders that use it (belief
    propagation and `most-likely`); the counts are theirs at that p."""
    chosen = settings(decoder)
    n = code.n
    top = n if max_weight is None else min(max_weight, n)
    counts = {}
    for kind in ("x", "z"):
        side = _Side(code, kind, p, chosen)
        counts[kind] = []
        for weight in range(top + 1):
            patterns = itertools.combinations(range(n), weight)
            failed = 0
            while True:
                some = list(itertools.islice(patterns, chunk))
                if not some:
                    break
                flips = np.zeros((len(some), n), dtype=np.uint8)
                if weight:
                    flips[np.arange(len(some))[:, None], np.array(some)] = 1
                failed += int(side.judge(flips).sum())
            counts[kind].append(failed)
    return {"code": code.name, "n": n, "p": p, "decoder": chosen, "max_weight": top, **counts}


def exact_rates(counts: dict, p: float | None = None) -> dict:
    """The failure rates that `failing_patterns`' counts fix: for each of `x`, `z` and `either`
    a pair (low, high) that the true rate lies between.

    A side fails with probability at least the sum over w of count[w] p^w (1 - p)^(n - w), and at
    most that plus the probability of more flips than were counted. When every weight was counted
    the two are equal. The two kinds of flip are independent and decoded apart, so the block
    survives when both sides do. p is the one the counts were made at unless another is given,
    which is right only for a decoder that makes no use of p."""
    n, top = counts["n"], counts["max_weight"]
    p = counts["p"] if p is None else p

    def exactly(w: int) -> float:
        """The probability of exactly w flips among n, through logarithms: on thousands of
        qubits the number of patterns is too large to hold as a float."""
        patterns = math.lgamma(n + 1) - math.lgamma(w + 1) - math.lgamma(n - w + 1)
        return math.exp(patterns + w * math.log(p) + (n - w) * math.log1p(-p))

    beyond = math.fsum(exactly(w) for w in range(top + 1, n + 1))
    out = {}
    for kind in ("x", "z"):
        low = math.fsum(count * p**w * (1 - p) ** (n - w) for w, count in enumerate(counts[kind]))
        out[kind] = (low, low + beyond)
    out["either"] = tuple(1 - (1 - out["x"][i]) * (1 - out["z"][i]) for i in (0, 1))
    return out


# --- the command line -----------------------------------------------------------------------------


def _key(row: dict) -> str:
    """What makes two runs the same run: everything that fixes the counts."""
    return json.dumps(
        [row["code"], row["p"], row["decoder"], row["seed"], row["batch"],
         row["max_shots"], row["max_failures"]],
        sort_keys=True,
    )  # fmt: skip


def read(path) -> list[dict]:
    """The results in a file of JSON lines. A line that is not whole JSON (a run stopped while
    writing it) is left out."""
    path, rows = Path(path), []
    if path.exists():
        for line in path.read_text().splitlines():
            try:
                rows.append(json.loads(line))
            except json.JSONDecodeError:
                continue
    return rows


def _append(path: Path, row: dict) -> None:
    """Add one line and see it onto the disk. If the file ends part-way through a line, start a
    new one first, so that the broken line cannot swallow this one."""
    broken = path.exists() and path.stat().st_size > 0 and not path.read_bytes().endswith(b"\n")
    with path.open("a") as handle:
        handle.write(("\n" if broken else "") + json.dumps(row) + "\n")
        handle.flush()
        os.fsync(handle.fileno())


def _value(text: str):
    try:
        return json.loads(text)
    except json.JSONDecodeError:
        return text


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(
        description="Failure rates under the simplest noise: one JSON line for each code, noise "
        "level and seed, added to --out. Points already in the file are skipped, so a run that "
        "was stopped can be started again with the same command."
    )
    parser.add_argument("--out", required=True, type=Path, help="the file of JSON lines")
    parser.add_argument("--codes", nargs="+", required=True, help="names from the catalogue")
    parser.add_argument("--p", nargs="+", type=float, required=True, help="noise levels")
    parser.add_argument("--decoder", default="bposd", choices=sorted(DEFAULTS))
    parser.add_argument("--set", nargs="*", default=[], metavar="KEY=VALUE",
                        help="decoder settings to change, e.g. ms_scaling_factor=0.5")  # fmt: skip
    parser.add_argument("--shots", type=int, required=True, help="the most shots at a point")
    parser.add_argument("--failures", type=int, default=None,
                        help="stop a point once the block has failed this often")  # fmt: skip
    parser.add_argument("--seed", nargs="+", type=int, default=[0],
                        help="one line for each seed; pool() adds them up")  # fmt: skip
    parser.add_argument("--batch", type=int, default=BATCH)
    args = parser.parse_args(argv)

    changes = dict(item.split("=", 1) for item in args.set)
    chosen = settings(args.decoder, **{key: _value(text) for key, text in changes.items()})
    for name in args.codes:
        catalogue.get(name)  # an unknown name stops the run before anything is sampled
    done = {_key(row) for row in read(args.out)}
    for name, p, seed in itertools.product(args.codes, args.p, args.seed):
        asked = {"code": name, "p": p, "decoder": chosen, "seed": seed, "batch": args.batch,
                 "max_shots": args.shots, "max_failures": args.failures}  # fmt: skip
        if _key(asked) in done:
            print(f"{name} p={p} seed={seed}: already in {args.out.name}", flush=True)
            continue
        row = failures(catalogue.get(name), p, args.shots, chosen, seed,
                       max_failures=args.failures, batch=args.batch)  # fmt: skip
        _append(args.out, row)
        print(
            f"{name} p={p} seed={seed}: {row['either_failures']} of {row['shots']} failed "
            f"(x {row['x_failures']}, z {row['z_failures']}); per stored qubit "
            f"{row['per_qubit_rate']:.3g} [{row['per_qubit_low']:.3g}, "
            f"{row['per_qubit_high']:.3g}]; {row['seconds_per_shot']:.3g} s a shot decoding",
            flush=True,
        )
    return 0


if __name__ == "__main__":
    sys.exit(main())
