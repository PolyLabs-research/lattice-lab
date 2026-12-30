#!/usr/bin/env python3
# ruff: noqa: E501
"""The prediction loop, version 2: seal a predictions file before a run, mark it from script output, print the board.

  python3 loop.py seal  <predictions.md>                 check the file, hash it, append to registrations.log
  python3 loop.py mark  <predictions.md> <output...>     read RESULT/CONTROL lines, write <study>-results.md (statuses)
  python3 loop.py board [folder...]                      scoreboard over every *-results.md written by mark (default: the study directory)
  python3 loop.py selftest                               exercise seal refusals, mark and board on a temporary study

Rules enforced here are R2 to R9 and R12 of PROTOCOL.md. Nothing here reads the truth of fresh:, new:, if_fails: or null:.
"""

import hashlib
import os
import re
import sys
import tempfile
import time
from collections import Counter, defaultdict

HERE = os.path.dirname(os.path.abspath(__file__))
LOG = os.path.join(HERE, "registrations.log")
REVIEWS = os.path.join(HERE, "REVIEWS.md")
GRID = (55, 65, 75, 85, 95)
OPS = {
    "=": lambda a, b: a == b,
    "<": lambda a, b: a < b,
    "<=": lambda a, b: a <= b,
    ">": lambda a, b: a > b,
    ">=": lambda a, b: a >= b,
}
REVIEW_EVERY = 20


def parse(path):
    """header fields, blocks ({id, kind, p, fields}), and problems found while parsing"""
    text = open(path, encoding="utf-8").read()
    header, blocks, cur, problems = {}, [], None, []
    for ln, raw in enumerate(text.splitlines(), 1):
        line = re.sub(r"\s+#.*$", "", raw).rstrip()
        m = re.match(r"^### (\S+) (derived|guess|look)(?: p=(\d+))?\s*$", line)
        if m:
            cur = {
                "id": m.group(1),
                "kind": m.group(2),
                "p": int(m.group(3)) if m.group(3) else None,
                "fields": {},
                "line": ln,
            }
            blocks.append(cur)
            continue
        if line.startswith("### "):
            problems.append(f"line {ln}: block header not understood: {raw.strip()}")
            cur = None
            continue
        m = re.match(r"^([a-z_]+):\s*(.*)$", line)
        if m and cur is not None:
            cur["fields"][m.group(1)] = m.group(2).strip()
        elif m and not blocks:
            header[m.group(1)] = m.group(2).strip()
    ids = [b["id"] for b in blocks]
    for i in set(ids):
        if ids.count(i) > 1:
            problems.append(f"id {i} appears {ids.count(i)} times")
    return header, blocks, problems, text


def parse_test(t):
    m = re.match(r"^(.+?)\s*(<=|>=|=|<|>)\s*(-?\d+(?:\.\d+)?)\s*(%)?\s*$", t or "")
    return (m.group(1).strip(), m.group(2), float(m.group(3))) if m else None


def num(s):
    m = re.search(r"-?\d+(?:\.\d+)?", (s or "").replace(",", ""))
    return float(m.group(0)) if m else None


def check(path):
    header, blocks, problems, text = parse(path)
    for k in ("study", "written", "seen", "searched", "runs"):
        if k not in header:
            problems.append(f"header lacks {k}:")
    if not blocks:
        problems.append("no ### blocks")
    for b in blocks:
        f, tag = b["fields"], f"{b['id']}"
        if b["kind"] == "look":
            problems.append(f"{tag}: looks belong in the results prose, not in a sealed file")
            continue
        for k in ("claim", "type", "test", "data", "new", "if_fails"):
            if k not in f or not f[k]:
                problems.append(f"{tag}: missing {k}:")
        if f.get("type") not in ("exact", "count", "rate"):
            problems.append(f"{tag}: type must be exact, count or rate")
        t = parse_test(f.get("test"))
        if not t:
            problems.append(
                f"{tag}: test must read '<measure> <op> <number>' (got '{f.get('test', '')}')"
            )
        if b["kind"] == "guess":
            if b["p"] not in GRID:
                problems.append(
                    f"{tag}: a guess needs p from {GRID} in its header (### {b['id']} guess p=75)"
                )
            if not f.get("fresh"):
                problems.append(
                    f"{tag}: a guess needs fresh: (what was not seen when it was written)"
                )
        else:
            if b["p"] is not None:
                problems.append(f"{tag}: derived lines carry no p")
            if not f.get("checked_on_seen"):
                problems.append(
                    f"{tag}: a derived line needs checked_on_seen: (tried on data in hand before sealing)"
                )
        if f.get("type") == "rate":
            if not f.get("null"):
                problems.append(
                    f"{tag}: a rate test needs null: (the control, computed in the same run)"
                )
            nv = num(f.get("null_value"))
            if nv is None:
                problems.append(f"{tag}: a rate test needs null_value: with a number")
            elif t and OPS[t[1]](nv, t[2]):
                problems.append(
                    f"{tag}: the null value {nv:g} already passes the test '{f['test']}': this test cannot tell chance from the claim"
                )
        if not re.match(r"^(known|implicit|open)\b", f.get("new", "")):
            problems.append(f"{tag}: new: must start with known, implicit or open")
        if not re.match(r"^(drop|amend|fix|none)\b", f.get("if_fails", "")):
            problems.append(f"{tag}: if_fails: must start with drop, amend, fix or none")
    due = review_due()
    if due:
        problems.append(due)
    return header, blocks, problems, text


def review_due():
    """R12: a review is due when 20 or more guesses have been scored since the last line in REVIEWS.md"""
    scored = 0
    for r in all_rows(default_folders()):
        if r["kind"] == "guess" and r["outcome"] in ("held", "failed"):
            scored += 1
    reviews = 0
    if os.path.exists(REVIEWS):
        reviews = sum(1 for line in open(REVIEWS, encoding="utf-8") if line.startswith("- "))
    if scored - REVIEW_EVERY * reviews >= REVIEW_EVERY:
        return f"calibration review due: {scored} guesses scored, {reviews} reviews in REVIEWS.md (one '- ' line per review, three sentences)"
    return None


def sha(path):
    return hashlib.sha256(open(path, "rb").read()).hexdigest()


def seal(path):
    header, blocks, problems, text = check(path)
    if problems:
        print("NOT SEALED:")
        [print("  -", p) for p in problems]
        return 1
    h = sha(path)
    stamp = time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime())
    with open(LOG, "a", encoding="utf-8") as f:
        f.write(
            f"{stamp} {header['study']} {os.path.relpath(path, os.path.dirname(HERE))} sha256 {h}\n"
        )
    kinds = Counter(b["kind"] for b in blocks)
    stakes = Counter(b["fields"]["if_fails"].split()[0] for b in blocks if b["kind"] == "guess")
    print(
        f"SEALED {header['study']}: {kinds.get('derived', 0)} derived, {kinds.get('guess', 0)} guesses (stakes {dict(stakes)}); sha256 {h[:16]}…; logged in {LOG}"
    )
    if not any(s in stakes for s in ("drop", "amend")):
        print("  note: no guess with stakes drop or amend: this is a check study")
    return 0


def read_outputs(paths):
    res, ctl = {}, {}
    for p in paths:
        for line in open(p, encoding="utf-8", errors="replace"):
            m = re.match(r"^\s*(RESULT|CONTROL)\s+(\S+)\s+(?:=\s*)?(-?\d+(?:\.\d+)?)", line)
            if m:
                (res if m.group(1) == "RESULT" else ctl).setdefault(
                    m.group(2), float(m.group(3))
                )  # first result per id wins
    return res, ctl


def mark(path, outputs):
    header, blocks, problems, text = parse(path)
    logged = [line for line in open(LOG, encoding="utf-8")] if os.path.exists(LOG) else []
    h = sha(path)
    if not any(h in line for line in logged):
        print(
            f"NOT MARKED: {path} was not sealed (its hash is not in {LOG}); seal it first, or it has been edited since"
        )
        return 1
    res, ctl = read_outputs(outputs)
    missing = [b["id"] for b in blocks if b["id"] not in res]
    extra = [i for i in res if i not in {b["id"] for b in blocks}]
    if extra:
        print(f"NOT MARKED: RESULT lines for unregistered ids: {extra}")
        return 1
    if missing:
        print(f"OPEN: no RESULT line for {missing}; the study stays open until every id has one")
        return 1
    out = [
        f"# {header.get('study')}: results",
        "",
        f"marked: {time.strftime('%Y-%m-%d %H:%M UTC', time.gmtime())}",
        f"predictions: {os.path.basename(path)} sha256 {h}",
        f"outputs: {' '.join(os.path.relpath(o, os.path.dirname(os.path.abspath(path))) for o in outputs)}",
        "",
        "## Marks (written by loop.py, do not edit)",
        "",
    ]
    rows = []
    for b in blocks:
        f = b["fields"]
        t = parse_test(f["test"])
        v = res[b["id"]]
        held = OPS[t[1]](v, t[2])
        status = "held" if held else "failed"
        note = ""
        if f.get("type") == "rate":
            c = ctl.get(b["id"])
            if c is None:
                status, note = "unchecked", "no CONTROL line in the outputs"
            elif OPS[t[1]](c, t[2]):
                status, note = (
                    "not severe",
                    f"the control also passes ({c:g}): scored as a design failure",
                )
            else:
                note = f"control {c:g}"
        rows.append((b, v, status, note))
        out.append(f"### {b['id']} {b['kind']}" + (f" p={b['p']}" if b["p"] else ""))
        out.append(f"status: {status}")
        out.append(f"value: {v:g}   test: {f['test']}" + (f"   {note}" if note else ""))
        out.append(
            "cause: "
            + (
                ""
                if status == "held"
                else "<slip | design | world | chance | unknown> - <one line>"
            )
            if status != "not severe"
            else "cause: design - the control passed the test too"
        )
        out.append("")
    out += [
        "## Looks (optional; a look has no status)",
        "",
        "### L1 look",
        "claim: ",
        "promote: no",
        "",
        "## Prose",
        "",
    ]
    rp = os.path.join(os.path.dirname(os.path.abspath(path)), f"{header.get('study')}-results.md")
    if os.path.exists(rp):
        print(
            f"NOT MARKED: {rp} exists; the first mark stands (R6). Write a mend as new ids instead."
        )
        return 1
    open(rp, "w", encoding="utf-8").write("\n".join(out))
    c = Counter(s for _, _, s, _ in rows)
    print(f"MARKED {header.get('study')}: {dict(c)} -> {rp}")
    print(
        "  fill in cause: for every failed line (one word and one line), then write the prose below the marks"
    )
    return 0


def rows_from_results(rp, pred_path):
    header, blocks, _, _ = parse(pred_path)
    kinds = {b["id"]: b for b in blocks}
    rows, cur = [], None
    for raw in open(rp, encoding="utf-8"):
        line = raw.rstrip()
        m = re.match(r"^### (\S+) (derived|guess|look)(?: p=(\d+))?", line)
        if m:
            cur = {
                "study": header.get("study"),
                "id": m.group(1),
                "kind": m.group(2),
                "p": int(m.group(3)) if m.group(3) else None,
                "status": None,
                "cause": None,
            }
            rows.append(cur)
            continue
        if cur is None:
            continue
        if line.startswith("status:"):
            cur["status"] = line.split(":", 1)[1].strip()
        if line.startswith("cause:"):
            c = line.split(":", 1)[1].strip()
            cur["cause"] = c.split()[0] if c and not c.startswith("<") else None
        if line.startswith("promote:"):
            cur["promote"] = line.split(":", 1)[1].strip()
        if line.startswith("claim:"):
            cur["claim"] = line.split(":", 1)[1].strip()
    for r in rows:
        b = kinds.get(r["id"])
        f = b["fields"] if b else {}
        r["new"] = (f.get("new", "") or "").split()[0] if f.get("new") else None
        r["stakes"] = (f.get("if_fails", "") or "").split()[0] if f.get("if_fails") else None
        r["type"] = f.get("type")
    return rows


def default_folders():
    return [os.path.normpath(os.path.join(HERE, ".."))]


def all_rows(folders):
    rows = []
    for folder in folders:
        if not os.path.isdir(folder):
            continue
        for fn in sorted(os.listdir(folder)):
            if not fn.endswith("-results.md"):
                continue
            rp = os.path.join(folder, fn)
            first = open(rp, encoding="utf-8").read(400)
            if "written by loop.py" not in first:
                continue
            m = re.search(r"^predictions: (\S+)", first, flags=re.M)
            pp = os.path.join(folder, m.group(1)) if m else None
            if pp and os.path.exists(pp):
                rows += rows_from_results(rp, pp)
    rows = [
        r for r in rows if not (r["kind"] == "look" and not r.get("claim"))
    ]  # an empty look stub is not a look
    for r in rows:
        r["outcome"] = {
            "held": "held",
            "failed": "failed",
            "not severe": "failed",
            "unchecked": "undecided",
        }.get(r["status"], "untested")
        if r["status"] == "not severe":
            r["cause"] = "design"
    return rows


def board(folders):
    rows = all_rows(folders)
    if not rows:
        print("board: no results written by loop.py in", folders)
        return 0
    guesses = [r for r in rows if r["kind"] == "guess"]
    derived = [r for r in rows if r["kind"] == "derived"]
    looks = [r for r in rows if r["kind"] == "look"]
    gt = [r for r in guesses if r["outcome"] in ("held", "failed")]
    held = [r for r in gt if r["outcome"] == "held"]
    print("# Board (loop.py, unedited)\n")
    print(
        f"Studies: {len({r['study'] for r in rows})}. Guesses scored: {len(gt)}, held {len(held)} ({100 * len(held) / len(gt):.0f}%)."
        if gt
        else "No guess scored yet."
    )
    if gt:
        brier = sum((r["p"] / 100 - (1 if r["outcome"] == "held" else 0)) ** 2 for r in gt) / len(
            gt
        )
        print(f"Brier {brier:.3f} (0.25 = coin at 50%). Reliability by stated p:")
        tab = defaultdict(lambda: [0, 0])
        for r in gt:
            tab[r["p"]][0] += 1
            tab[r["p"]][1] += r["outcome"] == "held"
        for p in sorted(tab):
            print(f"  p={p}: {tab[p][1]} of {tab[p][0]} held ({100 * tab[p][1] / tab[p][0]:.0f}%)")
        findings = [r for r in held if r["new"] == "open"]
        checks = [r for r in held if r["new"] in ("known", "implicit")]
        print(
            f"Held guesses that are findings (new: open): {len(findings)}; checks of known or implied results: {len(checks)}."
        )
        print(
            f"Stakes of scored guesses: {dict(Counter(r['stakes'] for r in gt))}. Failures by cause: {dict(Counter(r['cause'] or 'uncaused' for r in gt if r['outcome'] == 'failed'))}."
        )
        ns = [f"{r['study']}/{r['id']}" for r in rows if r["status"] == "not severe"]
        print(
            f"Tests that could not tell chance from the claim (not severe): {len(ns)}"
            + (f": {', '.join(ns)}" if ns else "")
            + "."
        )
    print(
        f"Derived lines: {len(derived)} checked, {sum(1 for r in derived if r['outcome'] == 'failed')} failed"
        + (
            ": " + ", ".join(f"{r['study']}/{r['id']}" for r in derived if r["outcome"] == "failed")
            if any(r["outcome"] == "failed" for r in derived)
            else ""
        )
        + ". (No rate: these check code and transcription.)"
    )
    print(
        f"Looks: {len(looks)} recorded, {sum(1 for r in looks if r.get('promote', '').startswith('yes'))} promoted to new ids."
    )
    opens = [f"{r['study']}/{r['id']}" for r in rows if r["outcome"] == "undecided"]
    if opens:
        print(f"Unchecked (no CONTROL line): {', '.join(opens)}")
    due = review_due()
    print(
        due
        if due
        else f"Calibration review: not due ({len(gt)} scored, next at {REVIEW_EVERY * (1 + (sum(1 for line in open(REVIEWS, encoding='utf-8') if line.startswith('- ')) if os.path.exists(REVIEWS) else 0))})."
    )
    return 0


def selftest():
    d = tempfile.mkdtemp(prefix="loop-selftest-")
    notes = os.path.join(d, "notes")
    os.makedirs(notes)
    global HERE, LOG, REVIEWS
    HERE = os.path.join(notes, "loop")
    LOG = os.path.join(d, "registrations.log")
    REVIEWS = os.path.join(d, "REVIEWS.md")
    good = """# Self-test study: predictions
study: selftest
written: 2026-12-25
seen: nothing
searched: yes: nowhere, it is a self-test
runs: fake.py -> out.txt

### D1 derived
claim: two plus two is four
type: exact
test: disagreements = 0
data: all
checked_on_seen: done on paper
new: known (arithmetic)
if_fails: fix - code

### G1 guess p=75
claim: a fair coin lands heads at least 40 times in 100
type: rate
test: heads >= 40
data: 100 flips
fresh: flips not yet made
null: a biased coin with heads probability 0.1, 100 flips, 20 draws: keeps the count, destroys the fairness
null_value: 10
new: open
if_fails: drop - the coin is not fair

### G2 guess p=55
claim: a count of exceptions is zero
type: count
test: exceptions = 0
data: fresh range
fresh: the range
new: implicit (a theorem)
if_fails: amend - the range of the rule
"""
    pp = os.path.join(notes, "selftest-predictions.md")
    open(pp, "w").write(good)
    print("1. seal a good file:")
    assert seal(pp) == 0
    bad_cases = {
        "p off grid": good.replace("### G1 guess p=75", "### G1 guess p=70"),
        "no number in test": good.replace("test: heads >= 40", "test: heads clearly above chance"),
        "null passes the test": good.replace("null_value: 10", "null_value: 50"),
        "derived not tried on seen data": good.replace("checked_on_seen: done on paper\n", ""),
        "guess without fresh": good.replace("fresh: the range\n", ""),
        "missing if_fails": good.replace("if_fails: amend - the range of the rule\n", ""),
        "p on a derived line": good.replace("### D1 derived", "### D1 derived p=95"),
    }
    print("\n2. seal must refuse each of these:")
    for name, txt in bad_cases.items():
        bp = os.path.join(d, "bad.md")
        open(bp, "w").write(txt)
        rc = seal(bp)
        print(f"   {name}: {'refused' if rc else 'ACCEPTED (BUG)'}")
        assert rc == 1
    out = os.path.join(d, "out.txt")
    print("\n3. mark with a missing result (study stays open):")
    open(out, "w").write("RESULT D1 0\nRESULT G1 47\nCONTROL G1 9\n")
    assert mark(pp, [out]) == 1
    print("\n4. mark with every result (G2 fails):")
    open(out, "w").write("RESULT D1 0\nRESULT G1 47\nCONTROL G1 9\nRESULT G2 3\n")
    assert mark(pp, [out]) == 0
    print("\n5. a second mark is refused (the first stands):")
    assert mark(pp, [out]) == 1
    print("\n6. a not-severe test:")
    pp2 = os.path.join(notes, "selftest2-predictions.md")
    open(pp2, "w").write(good.replace("study: selftest", "study: selftest2"))
    assert seal(pp2) == 0
    out2 = os.path.join(d, "out2.txt")
    open(out2, "w").write("RESULT D1 0\nRESULT G1 47\nCONTROL G1 45\nRESULT G2 0\n")
    assert mark(pp2, [out2]) == 0
    print("\n7. board:")
    board([notes])
    print("\n8. an edited sealed file is not marked:")
    open(pp, "a").write("\n")
    assert mark(pp, [out]) == 1
    print("\nSELFTEST PASSED in", d)
    return 0


if __name__ == "__main__":
    a = sys.argv[1:]
    if not a or a[0] not in ("seal", "mark", "board", "selftest"):
        print(__doc__)
        sys.exit(2)
    if a[0] == "seal":
        sys.exit(seal(a[1]))
    if a[0] == "mark":
        sys.exit(mark(a[1], a[2:]))
    if a[0] == "board":
        sys.exit(board(a[1:] or default_folders()))
    sys.exit(selftest())
