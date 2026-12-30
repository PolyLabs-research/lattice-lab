"""A look, with no status: how many stored qubits a failure really costs.

    python examples/qec-efficiency/per_qubit.py > per-qubit.txt

The sealed run counts failed blocks and turns a block's failure rate P into a rate per stored
qubit by 1 - (1 - P)^(1/k). That is the right figure when any one failure ruins the whole register,
and it is what the published comparisons use. It is not the share of stored qubits that are
corrupted: a failed block of 12 may have lost one qubit or all of them. This counts that share
directly: for every shot, which of the k stored qubits ended up changed, by either kind of flip.

It uses its own sampler and calls the decoders itself, so it also checks capacity.py once more:
the share of failed blocks printed here should agree with simple-rates.jsonl.
"""

from __future__ import annotations

import sys

import catalogue
import numpy as np
import pymatching
from ldpc import BpOsdDecoder
from scipy import sparse

CASES = (
    ("toric-12", 0.05, "matching", None),
    ("toric-12", 0.03, "matching", None),
    ("bicycle-144-12-12", 0.05, "bposd", 0.5),
    ("bicycle-144-12-12", 0.03, "bposd", 0.5),
    ("bicycle-384-12-24", 0.06, "bposd", 0.625),
    ("two-block-384-14-16", 0.05, "bposd", 0.625),
    ("hyperbolic-900", 0.06, "matching", None),
    ("hyperbolic-900", 0.03, "matching", None),
    ("hyperbolic-900", 0.02, "matching", None),
    ("hyperbolic-330", 0.06, "matching", None),
    ("hyperbolic-330", 0.03, "matching", None),
    ("hyperbolic-330", 0.02, "matching", None),
)
SHOTS = 20000


def decoder_for(checks: np.ndarray, p: float, kind: str, scaling):
    matrix = sparse.csr_matrix(checks)
    if kind == "matching":
        return pymatching.Matching(matrix).decode
    return BpOsdDecoder(
        matrix, error_rate=p, bp_method="minimum_sum", ms_scaling_factor=scaling, max_iter=100,
        schedule="parallel", osd_method="OSD_CS", osd_order=10,
    ).decode  # fmt: skip


def main() -> None:
    print("code, p: failed blocks; rate per stored qubit by the formula; share of stored qubits"
          " corrupted; stored qubits lost in a failed block, on average")  # fmt: skip
    for name, p, kind, scaling in CASES:
        code = catalogue.get(name)
        lx, lz = catalogue.logicals(code)
        hx, hz = np.asarray(code.hx), np.asarray(code.hz)
        rng = np.random.default_rng([7, int(p * 1000), len(name)])
        sides = (
            (hz, lz, decoder_for(hz, p, kind, scaling)),
            (hx, lx, decoder_for(hx, p, kind, scaling)),
        )
        failed, lost = 0, 0
        shots = SHOTS if kind == "matching" else 6000
        for _ in range(shots):
            changed = np.zeros(code.k, dtype=bool)
            for checks, stored, decode in sides:
                error = (rng.random(code.n) < p).astype(np.uint8)
                left = error ^ decode(checks @ error % 2).astype(np.uint8)
                changed |= (stored @ left % 2).astype(bool)
            failed += bool(changed.any())
            lost += int(changed.sum())
        formula = 1 - (1 - (failed + 0.5) / (shots + 1)) ** (1 / code.k)
        each = lost / failed if failed else float("nan")
        print(
            f"{name:22s} p={p}: {failed}/{shots} blocks; formula {formula:.4f}; corrupted share "
            f"{lost / shots / code.k:.4f}; lost per failed block {each:.2f} of {code.k}",
            flush=True,
        )
    sys.stdout.flush()


if __name__ == "__main__":
    main()
