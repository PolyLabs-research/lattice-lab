"""circuit_surface.py held to published numbers, and timed. Small runs, for correctness only.

    python examples/qec-efficiency/circuit_surface_checks.py torus-a       # crosses near 2.9%?
    python examples/qec-efficiency/circuit_surface_checks.py hyperbolic-a  # near 1.3%?
    python examples/qec-efficiency/circuit_surface_checks.py torus-b       # circuit noise
    python examples/qec-efficiency/circuit_surface_checks.py stim          # beside Stim's circuit
    python examples/qec-efficiency/circuit_surface_checks.py distance      # do schedules cost any?
    python examples/qec-efficiency/circuit_surface_checks.py timing        # seconds per shot

Add `--out FILE` to append every row to a file as a line of JSON, and `--scale 0.2` to take a
fifth of the shots. Each command is one process on one thread and meant to finish in minutes.

**What the published numbers are** (VALIDATION.md has the sources and exact conditions).

- Level A on the torus: 2.93%, for a lattice that is also periodic in time, counting a failure
  when the leftover loop wraps any of the three ways. Here time has two ends (the data start
  clean and the last round is perfect) and a failure is either stored qubit changed, so small
  sizes need not cross at the same place; the curves should still cross close to it.
- Level A on the hyperbolic squares: about 1.3% for phase flips, with the failure rate per round
  1 - (1 - P)^(1/rounds) of the whole block plotted, rounds = distance. Phase flips are
  `basis="X"` here. Two of the published codes are not this catalogue's, so "consistent with"
  is all that can be asked.
- Level B on the torus: no published figure for exactly this noise. Planar codes with the same
  six-step round and the same faults cross at 0.67% (Stephens); thresholds quoted for circuit
  noise run from about 0.5% to 1%.

A crossing is read off two curves by joining each one's points with straight lines in
log(failure rate) and finding where the difference changes sign.
"""

from __future__ import annotations

import argparse
import json
import math
import sys
import time
import zlib
from pathlib import Path

import numpy as np
import stim

HERE = Path(__file__).resolve().parent
if str(HERE) not in sys.path:
    sys.path.insert(0, str(HERE))

import catalogue  # noqa: E402
import circuit_surface as cs  # noqa: E402


def build(name: str, level: str, p: float, rounds: int, basis: str, how: str | None):
    code = catalogue.get(name)
    if level == "A":
        return cs.noisy_measurement(code, p, rounds, basis)
    return cs.circuit_noise(code, p, rounds, basis, how)


def point(name, level, p, rounds, basis, shots, how=None, decoder="matching", **settings) -> dict:
    """One point: build the circuit and its decoder, sample, decode, and count."""
    code = catalogue.get(name)
    began = time.perf_counter()
    circuit = build(name, level, p, rounds, basis, how)
    built = time.perf_counter()
    made = cs.Matching(circuit) if decoder == "matching" else cs.BpOsd(circuit, **settings)
    ready = time.perf_counter()
    seed = zlib.crc32(f"{name} {level} {p} {rounds} {basis} {how} {decoder}".encode())
    found = cs.run(circuit, made, shots, seed=seed)
    block = found["failures"] / shots
    row = {
        "code": name,
        "level": level,
        "p": p,
        "rounds": rounds,
        "basis": basis,
        "schedule": how,
        "decoder": decoder,
        "shots": shots,
        "failures": found["failures"],
        "block": block,
        "per_round": cs.per_round(block, rounds),
        "per_stored_qubit": cs.per_stored_qubit(block, code.k),
        "detectors": circuit.num_detectors,
        "seconds_build": built - began,
        "seconds_decoder": ready - built,
        "seconds_sampling_per_shot": found["seconds_sampling"] / shots,
        "seconds_decoding_per_shot": found["seconds_decoding"] / shots,
    }
    if decoder == "matching":
        row.update(split=made.split, split_share=made.split_share, left_out=made.left_out)
    else:
        row["settings"] = made.settings
    return row


def crossing(ps: list[float], small: list[float], large: list[float]) -> float | None:
    """Where two curves cross, or None: `small` and `large` are the failure rates of the smaller
    and the larger code at each p. Below the crossing the larger code fails less."""
    if min(small + large) <= 0:
        return None
    gap = [math.log(b) - math.log(a) for a, b in zip(small, large, strict=True)]
    for i in range(len(ps) - 1):
        if gap[i] < 0 <= gap[i + 1]:
            return ps[i] + (ps[i + 1] - ps[i]) * (-gap[i]) / (gap[i + 1] - gap[i])
    return None


def table(rows: list[dict], names: list[str], ps: list[float], key: str, title: str) -> None:
    """Print one curve for each code and the crossings of neighbouring curves."""
    print(f"\n{title}")
    print(f"{'p':>8s} " + " ".join(f"{name:>16s}" for name in names))
    curve = {name: [] for name in names}
    for p in ps:
        cells = []
        for name in names:
            row = next(r for r in rows if r["code"] == name and r["p"] == p)
            curve[name].append(row[key])
            cells.append(f"{row[key]:10.3e} ({row['failures']:5d})")
        print(f"{p:8.4f} " + " ".join(f"{cell:>16s}" for cell in cells))
    for a, b in zip(names, names[1:], strict=False):
        at = crossing(ps, curve[a], curve[b])
        print(
            f"  {a} and {b} cross at " + ("no p in this range" if at is None else f"p = {at:.4f}")
        )


def torus_a(scale: float, save) -> None:
    sizes, ps = (6, 8, 10, 12), [0.025, 0.027, 0.029, 0.031, 0.033]
    rows = []
    for size in sizes:
        for p in ps:
            rows.append(point(f"toric-{size}", "A", p, size, "Z", int(scale * 80_000)))
            save(rows[-1])
    names = [f"toric-{size}" for size in sizes]
    table(rows, names, ps, "block", "Level A, torus, rounds = side, bit flips: either stored "
          "qubit changed (failures in brackets)")  # fmt: skip
    other = point("toric-8", "A", 0.029, 8, "X", int(scale * 80_000))
    save(other)
    same = next(r for r in rows if r["code"] == "toric-8" and r["p"] == 0.029)
    print(f"\ntoric-8 at p = 0.029, phase flips instead: {other['block']:.4f} "
          f"(bit flips: {same['block']:.4f})")  # fmt: skip


def hyperbolic_a(scale: float, save) -> None:
    cases = (("hyperbolic-30", 40_000), ("hyperbolic-90", 40_000), ("hyperbolic-330", 16_000),
             ("hyperbolic-900", 6_000))  # fmt: skip
    ps = [0.010, 0.012, 0.013, 0.014, 0.016, 0.018]
    for basis, flips in (("X", "phase flips (the published kind)"), ("Z", "bit flips")):
        rows = []
        for name, shots in cases:
            rounds = catalogue.get(name).d
            for p in ps:
                rows.append(point(name, "A", p, rounds, basis, int(scale * shots)))
                save(rows[-1])
        names = [name for name, _ in cases]
        table(rows, names, ps, "per_round", f"Level A, hyperbolic squares, rounds = distance, "
              f"{flips}: the block's failure rate per round")  # fmt: skip
        table(rows, names, ps, "block", "  the same runs: the block's failure rate in all")


def torus_b(scale: float, save) -> None:
    cases = ((4, 80_000), (6, 80_000), (8, 60_000), (10, 40_000), (12, 24_000))
    grids = {
        "interleaved": [0.004, 0.005, 0.006, 0.007, 0.008, 0.009, 0.010],
        "one-kind-at-a-time": [0.002, 0.003, 0.004, 0.005, 0.006],
    }
    for how, ps in grids.items():
        rows = []
        for size, shots in cases:
            for p in ps:
                rows.append(point(f"toric-{size}", "B", p, size, "Z", int(scale * shots), how))
                save(rows[-1])
        names = [f"toric-{size}" for size, _ in cases]
        steps = cs.schedule_for(catalogue.get("toric-4"), how).steps
        table(rows, names, ps, "block", f"Level B, torus, {how} ({steps} steps a round), "
              "rounds = side, bit flips: either stored qubit changed")  # fmt: skip


def noise_per_round(circuit: stim.Circuit, rounds: int) -> dict:
    """How many places each kind of fault can strike, per round, in a circuit of this many."""
    found: dict[str, float] = {}
    for instruction in circuit.flattened():
        if instruction.name in ("DEPOLARIZE1", "DEPOLARIZE2", "X_ERROR", "Z_ERROR"):
            places = len(instruction.targets_copy()) // (2 if instruction.name[-1] == "2" else 1)
            found[instruction.name] = found.get(instruction.name, 0) + places / rounds
    return {name: round(count, 1) for name, count in sorted(found.items())}


def stims_patch(p: float, distance: int = 6) -> stim.Circuit:
    """Stim's own surface-code memory circuit, a flat patch with edges, with p everywhere."""
    return stim.Circuit.generated(
        "surface_code:unrotated_memory_z",
        distance=distance,
        rounds=distance,
        after_clifford_depolarization=p,
        before_round_data_depolarization=p,
        before_measure_flip_probability=p,
        after_reset_flip_probability=p,
    )


def firing_rates(circuit: stim.Circuit, p: float) -> np.ndarray:
    """For each detector, the summed probability of the single faults that trip it, in units of
    p: at small p, how often it fires."""
    total = np.zeros(circuit.num_detectors)
    for chance, trips, _ in cs._each_fault(circuit.detector_error_model()):
        total[sorted(trips)] += chance
    return total / p


def beside_stim(scale: float, save) -> None:
    """The torus of side 6 under level B beside Stim's own surface-code circuit of distance 6.

    They are not the same experiment. Stim's is a flat patch with edges, [[61, 1, 6]] in 61 + 60
    qubits, where the torus is [[72, 2, 6]] in 72 + 72. Stim reads and resets a helper in one
    step, so a data qubit waits once a round where here it waits twice; it turns the X-type
    helpers with H gates, each with a fault, where here they are prepared and read in the X basis;
    and its first and last readings of the data are noisy where here they are clean. Both are
    decoded by matching. The failure rates should be of one size, not equal.

    What can be compared exactly is how often one detector in the middle fires, at small p: the
    summed probability of the single faults that trip it. By hand, for the interleaved round on
    the torus: 2p from the helper's two preparations, 2p from its two readings, 64p/15 from its
    own eight CNOTs, 32p/15 from the other cell's CNOTs on its four qubits, 80p/15 from those
    qubits' eight waits and 80p/15 from the four corners' CNOTs, their spread included: 316p/15.
    Stim's patch has one wait a round on each data qubit instead of two, so its Z-type
    detectors should come to 316p/15 - 4 (2p/3) = 276p/15."""
    shots = int(scale * 200_000)
    print(f"{'p':>7s} {'torus, one kind':>20s} {'torus, interleaved':>20s} "
          f"{'Stim, flat patch':>17s}   failures of one stored qubit in 6 rounds (failures in "
          "brackets)")  # fmt: skip
    import pymatching

    for p in (0.003, 0.005, 0.007):
        cells = []
        for how in cs.SCHEDULES:
            row = point("toric-6", "B", p, 6, "Z", shots, how)
            save(row)
            cells.append(f"{row['per_stored_qubit']:.2e} ({row['failures']})")
        theirs = stims_patch(p)
        matcher = pymatching.Matching.from_detector_error_model(
            theirs.detector_error_model(decompose_errors=True)
        )
        seed = zlib.crc32(f"stim unrotated 6 {p}".encode())
        detections, truth = theirs.compile_detector_sampler(seed=seed).sample(
            shots, separate_observables=True
        )
        failures = int((matcher.decode_batch(detections) != truth).any(axis=1).sum())
        save({"code": "stim unrotated 6", "p": p, "shots": shots, "failures": failures})
        cells.append(f"{failures / shots:.2e} ({failures})")
        print(f"{p:7.4f} {cells[0]:>20s} {cells[1]:>20s} {cells[2]:>17s}")
    code = catalogue.get("toric-6")
    print("\nplaces a fault can strike, per round:")
    for how in cs.SCHEDULES:
        places = noise_per_round(cs.circuit_noise(code, p, 6, "Z", how), 6)
        print(f"  torus of side 6, {how}: {places}")
    print(f"  Stim's flat patch of distance 6: {noise_per_round(theirs, 6)}")

    small = 1e-5
    print("\nhow often a detector of round 3 fires, in units of p/15 (how many detectors):")
    for how in cs.SCHEDULES:
        circuit = cs.circuit_noise(code, small, 6, "Z", how)
        where, rates = cs.detectors(circuit), firing_rates(circuit, small)
        for kind, label in ((0, "cells"), (1, "corners")):
            middle = (where[:, 1] == 3) & (where[:, 2] == kind)
            print(f"  torus, {how}, {label}: {_tally(rates[middle])}")
    theirs = stims_patch(small)
    place = theirs.get_detector_coordinates()
    rates = firing_rates(theirs, small)
    z_type = {tuple(place[d][:2]) for d in place if place[d][2] == 0}  # only Z-type start at once
    for label, wanted in (("Z-type", True), ("X-type", False)):
        middle = [
            d for d in place if place[d][2] == 3 and (tuple(place[d][:2]) in z_type) == wanted
        ]
        print(f"  Stim's flat patch, {label}: {_tally(rates[middle])}  (the largest are away "
              "from the edges)")  # fmt: skip


def _tally(rates: np.ndarray) -> str:
    values, counts = np.unique(np.round(15 * rates, 2), return_counts=True)
    return ", ".join(f"{value:g} ({count})" for value, count in zip(values, counts, strict=True))


def fewest_faults(circuit: stim.Circuit, most: int = 6) -> int | None:
    """The size of the smallest set of faults Stim's search finds that trips no detector and
    changes a stored qubit: an upper bound on the circuit's distance, and a heuristic one."""
    try:
        found = circuit.search_for_undetectable_logical_errors(
            dont_explore_detection_event_sets_with_size_above=most,
            dont_explore_edges_with_degree_above=most,
            dont_explore_edges_increasing_symptom_degree=False,
            canonicalize_circuit_errors=True,
        )
    except ValueError:
        return None
    return len(found)


def distance(scale: float, save) -> None:
    del scale
    print(
        f"{'code':15s} {'basis':5s} {'code distance':>13s} {'level A':>8s} "
        f"{'B, one kind':>12s} {'B, interleaved':>15s}   (matching graph's shortest in brackets)"
    )
    for name in ("toric-4", "toric-6", "hyperbolic-30", "hyperbolic-90"):
        code = catalogue.get(name)
        for basis in ("Z", "X"):
            # Bit flips change Z values and run from cell to cell; phase flips run along sides.
            d = code.meta["across_sides" if basis == "Z" else "along_sides"]
            cells = []
            for level, how in (("A", None), ("B", "one-kind-at-a-time"), ("B", "interleaved")):
                began = time.perf_counter()
                circuit = build(name, level, 0.001, d, basis, how)
                found = fewest_faults(circuit)
                graph = len(cs.Matching(circuit).model.shortest_graphlike_error())
                save({"code": name, "basis": basis, "level": level, "schedule": how, "rounds": d,
                      "code_distance": d, "fewest_faults_found": found, "matching_graph": graph,
                      "seconds": time.perf_counter() - began})  # fmt: skip
                cells.append(f"{found} ({graph})")
            print(f"{name:15s} {basis:5s} {d:13d} {cells[0]:>8s} {cells[1]:>12s} {cells[2]:>15s}",
                  flush=True)  # fmt: skip


def timing(scale: float, save, names=None, levels=None, decoders=None, bases=None, p=None,
           how="interleaved", shots=None, settings=None) -> None:  # fmt: skip
    """Seconds per shot to sample and to decode, rounds = distance. Without `p`, level A is
    timed at 1% and level B at 0.2%: decoding takes longer the more detectors trip."""
    cases = {"toric-12": 4000, "hyperbolic-900": 600, "hyperbolic-3720": 150}
    noise = {"A": 0.01, "B": 0.002}
    print(f"{'code':16s} {'level':5s} {'p':>6s} {'basis':5s} {'decoder':9s} {'rounds':>6s} "
          f"{'detectors':>9s} {'build s':>8s} {'decoder s':>9s} {'sample s/shot':>13s} "
          f"{'decode s/shot':>13s} {'shots/hour':>11s} {'failures':>10s}")  # fmt: skip
    for name in names or cases:
        code = catalogue.get(name)
        for level in levels or noise:
            rate = p or noise[level]
            for basis in bases or ("Z", "X"):
                for decoder in decoders or ("matching",):
                    few = 1 if decoder == "matching" else 0.02
                    count = shots or max(2, int(scale * cases.get(name, 1000) * few))
                    more = (settings or {}) if decoder == "bposd" else {}
                    row = point(name, level, rate, code.d, basis, count, how, decoder, **more)
                    save(row)
                    each = row["seconds_sampling_per_shot"] + row["seconds_decoding_per_shot"]
                    print(
                        f"{name:16s} {level:5s} {rate:6.3f} {basis:5s} {decoder:9s} {code.d:6d} "
                        f"{row['detectors']:9d} {row['seconds_build']:8.2f} "
                        f"{row['seconds_decoder']:9.2f} {row['seconds_sampling_per_shot']:13.2e} "
                        f"{row['seconds_decoding_per_shot']:13.2e} {3600 / each:11.3g} "
                        f"{row['failures']:4d}/{count:<5d}",
                        flush=True,
                    )


COMMANDS = {
    "torus-a": torus_a,
    "hyperbolic-a": hyperbolic_a,
    "torus-b": torus_b,
    "stim": beside_stim,
    "distance": distance,
    "timing": timing,
}


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    parser.add_argument("command", choices=sorted(COMMANDS))
    parser.add_argument("--scale", type=float, default=1.0, help="multiply every shot count")
    parser.add_argument("--out", type=Path, help="append each row here as a line of JSON")
    parser.add_argument("--codes", nargs="*", help="timing only: which codes")
    parser.add_argument("--levels", nargs="*", help="timing only: A, B")
    parser.add_argument("--decoders", nargs="*", help="timing only: matching, bposd")
    parser.add_argument("--bases", nargs="*", help="timing only: Z, X")
    parser.add_argument("--p", type=float, help="timing only: the noise, for every level named")
    parser.add_argument("--schedule", default="interleaved", help="timing only, level B")
    parser.add_argument("--shots", type=int, help="timing only: shots for every row")
    parser.add_argument("--set", nargs="*", default=[], metavar="NAME=VALUE",
                        help="timing only: BP-OSD settings, e.g. osd_order=0")  # fmt: skip
    args = parser.parse_args(argv)

    def save(row: dict) -> None:
        if args.out:
            with args.out.open("a") as file:
                file.write(json.dumps({"command": args.command, **row}, default=float) + "\n")

    began = time.time()
    sys.stdout.reconfigure(line_buffering=True)  # a run cut short still shows what it printed
    if args.command == "timing":
        settings = {}
        for item in args.set:
            key, value = item.split("=", 1)
            settings[key] = type(cs.BELIEF[key])(value)
        timing(args.scale, save, args.codes, args.levels, args.decoders, args.bases, args.p,
               args.schedule, args.shots, settings)  # fmt: skip
    else:
        COMMANDS[args.command](args.scale, save)
    print(f"\n{time.time() - began:.0f} s")
    return 0


if __name__ == "__main__":
    sys.exit(main())
