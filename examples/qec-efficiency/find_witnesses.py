"""Makes witnesses.json: one undetected error of weight d for each published bicycle code and each
two-block code of the catalogue.

    python examples/qec-efficiency/find_witnesses.py [name ...]   # every such code, or those named

The catalogue takes each code's distance d from elsewhere, and shows for each one error of that
weight that no check sees and that changes what is stored, so that d is at least not too large. For
a surface code it finds a shortest loop on the spot, and the census records such an error beside
each of its codes. The rest are gathered here:

- the five published codes up to [[288,12,18]]: the error that this repository's registered study
  examples/qec-distance ended its exhaustive search on (records.jsonl). The same search gave the
  published d for all five;
- the published [[360,12,24]]: the error of weight 24 that the registered study
  examples/qec-open-distance found (records.jsonl, its first line);
- the three two-block codes: found again here by the same exhaustive search
  (examples/qec-distance/search.c, through twoblock.exact), since settled.jsonl kept the distances
  but not the errors. The search runs to its end, so it also settles again, for Z flips, that
  nothing lighter exists. It needs a C compiler and took half a minute in all on one core here.

Nothing is taken on trust from any of them: each error is tested from the definition before it is
written (catalogue.assert_error), and again by catalogue.check whenever that is run.
"""

from __future__ import annotations

import json
import sys

import catalogue

DISTANCE_RECORDS = catalogue.EXAMPLES / "qec-distance" / "records.jsonl"
OPEN_RECORDS = catalogue.EXAMPLES / "qec-open-distance" / "records.jsonl"
SEARCH_SECONDS = 420.0  # the most one search may take
NOTE = (
    "One undetected error of weight d for each published bicycle code and each two-block code of "
    "catalogue.py: flips of the given kind on the qubits of `support`. Made by find_witnesses.py, "
    "which says where each comes from; catalogue.check tests every one from the definition."
)


def _lines(path) -> list[dict]:
    return [json.loads(line) for line in path.read_text().splitlines() if line.strip()]


def published(code: catalogue.Code) -> dict:
    """The error a registered study recorded for a published code."""
    meta = code.meta
    polynomials = {key: [list(term) for term in meta[key]] for key in ("A", "B")}
    if code.name == "bicycle-360-12-24":
        row = _lines(OPEN_RECORDS)[0]
        assert (row["code"], row["l"], row["m"], row["kind"]) == ("360", meta["l"], meta["m"], "Z")
        source = "examples/qec-open-distance/records.jsonl, line 1: the registered study's search"
    else:
        rows = [
            r
            for r in _lines(DISTANCE_RECORDS)
            if r.get("test") == "published-search"
            and (r["l"], r["m"], r["A"], r["B"]) == (meta["l"], meta["m"], *polynomials.values())
        ]
        assert len(rows) == 1, f"{len(rows)} search records for {code.name}"
        row = rows[0]
        assert row["status"] == "complete" and row["d"] == code.d, (row["status"], row["d"])
        source = (
            "examples/qec-distance/records.jsonl: the registered study's exhaustive search, "
            f"which ended with d = {row['d']}"
        )
    return {"kind": "Z", "support": sorted(row["witness"]), "from": source}


def two_block(code: catalogue.Code) -> dict:
    """An error of weight d on a two-block code, by the exhaustive search, for Z flips."""
    twoblock = catalogue._module("qec_efficiency_two_block", catalogue.TWO_BLOCK_PY)
    group = twoblock.surface_group(code.meta["shape"], code.meta["cells"])
    built = twoblock.code(group, list(code.meta["a"]), list(code.meta["b"]))
    result = twoblock.exact(built, "Z", bound=code.d + 1, time_limit=SEARCH_SECONDS)
    assert result["witness"] is not None, f"{code.name}: nothing found in {SEARCH_SECONDS} s"
    assert result["status"] == "complete" and result["d"] == code.d, result
    print(f"{code.name}: the search took {result['seconds']} s", flush=True)
    source = (
        "found by examples/qec-distance/search.c from every qubit (twoblock.exact): the search "
        f"for Z flips ran to its end with d = {result['d']}"
    )
    return {"kind": "Z", "support": sorted(result["witness"]), "from": source}


def main() -> None:
    wanted = [
        name
        for name in catalogue.names()
        if catalogue.ENTRIES[name][0] == "two-block"
        or catalogue.ENTRIES[name][2] is catalogue._build_published
    ]
    chosen = sys.argv[1:] or wanted
    assert set(chosen) <= set(wanted), sorted(set(chosen) - set(wanted))
    out = {}
    if catalogue.WITNESSES_JSON.exists():
        out = json.loads(catalogue.WITNESSES_JSON.read_text())["witnesses"]
    for name in chosen:
        code = catalogue.get(name)
        found = two_block(code) if code.family == "two-block" else published(code)
        assert len(found["support"]) == code.d, (name, len(found["support"]), code.d)
        changed = catalogue.assert_error(code, found["kind"], found["support"])
        out[name] = found
        print(
            f"{name}: weight {len(found['support'])}, changes stored qubits {changed}", flush=True
        )
        entries = [f"  {json.dumps(n)}: {json.dumps(out[n])}" for n in wanted if n in out]
        text = (
            f'{{\n "note": {json.dumps(NOTE)},\n "witnesses": {{\n'
            + ",\n".join(entries)
            + "\n }\n}\n"
        )
        assert json.loads(text)["witnesses"] == {n: out[n] for n in wanted if n in out}
        catalogue.WITNESSES_JSON.write_text(text)


if __name__ == "__main__":
    sys.exit(main())
