# ruff: noqa: E501
"""The jobs of the circuit-noise review, one a line as NAME|COMMAND, the longest first.

    python examples/qec-efficiency/pod/circuit_jobs.py > examples/qec-efficiency/pod/circuit_jobs.txt

Nothing here is a registered run. The jobs hold the two circuit builders to their own tests and
to published figures, bound the circuits' distances, and time one shot of every code that the
circuit-noise comparison might include, so that its cost can be quoted. Each job ran
in its own process from the repository root.
"""

from __future__ import annotations

E = "examples/qec-efficiency"
BB = f"python3 -u {E}/circuit_bb.py"
BIG = ("bicycle-384-12-24", "two-block-384-14-16", "bicycle-360-12-24", "two-block-336-10-14",
       "bicycle-310-10-22", "bicycle-294-10-20", "bicycle-288-12-18", "bicycle-144-12-12")  # fmt: skip
DECODERS = {"paper": "", "it1000": " --max-iter 1000", "it200": " --max-iter 200"}


def jobs() -> list[tuple[str, str]]:
    out = []
    # an upper bound on each circuit's distance, by hunting for small faults that go unseen
    for name in BIG:
        out.append((f"distance-{name}", f"{BB} distance {name} --by-decoding --rounds 6 --seconds 420"))
    # one shot's cost, and a first sight of the failure rate, for every code and three decoders
    for name in BIG:
        for p in (0.004, 0.006):
            for label, flags in DECODERS.items():
                out.append((f"timing-{name}-p{p}-{label}",
                            f"{BB} timing {name} --p {p} --basis both --extra-cycle --shots 60{flags}"))  # fmt: skip
    # the gross code against the paper's 4.0e-4 per cycle at p = 0.003 (about 120 failures)
    for seed in range(1, 11):
        out.append((f"gross-p0.003-paper-s{seed}",
                    f"{BB} timing bicycle-144-12-12 --p 0.003 --basis both --extra-cycle --shots 2500 --seed {seed}"))  # fmt: skip
    # what a shorter decoder loses, on the gross code at p = 0.004
    for label, flags in DECODERS.items():
        for seed in range(1, 5):
            out.append((f"gross-p0.004-{label}-s{seed}",
                        f"{BB} timing bicycle-144-12-12 --p 0.004 --basis both --extra-cycle --shots 1000 --seed {seed}{flags}"))  # fmt: skip
    # [[72,12,6]] against the paper's curve
    for p, shots in ((0.003, 8000), (0.004, 4000), (0.005, 4000)):
        for seed in range(1, 9):
            out.append((f"paper72-p{p}-s{seed}", f"{BB} compare --p {p} --shots {shots} --seed {seed}"))
    # the surface-code builder against published thresholds and Stim's own circuit
    for command in ("torus-a", "hyperbolic-a", "torus-b", "stim", "distance", "timing"):
        out.append((f"surface-{command}",
                    f"python3 -u {E}/circuit_surface_checks.py {command} --out review/surface-{command}.jsonl"))  # fmt: skip
    # the builders' own tests
    out.append(("tests-bb", "python3 -m pytest -q tests/test_qec_efficiency_circuit_bb.py"))
    out.append(("tests-surface", "python3 -m pytest -q tests/test_qec_efficiency_circuit_surface.py"))
    return out


if __name__ == "__main__":
    for name, command in jobs():
        print(f"{name}|{command}")
