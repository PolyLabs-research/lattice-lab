# The prediction loop, version 2

2026-12-25. Written after an audit of every prediction registered so far (121 rows over 13 studies, outside this archive).
What the audit found, in one paragraph: guesses held 21 of 32 (66%), not the "3 in 4" I had said; derived lines held 38 of 41
and none of them could have changed the picture, yet three studies were reported as "n of n held" on derived lines alone;
failures were mostly wrong pictures (9 of 20), not translation slips (3); 12 of 27 statistical tests had no control registered,
and several registered controls contained the group under test; one test that could not fail reached a run; where I stated a
confidence I was overconfident (mean 81% stated, 56% held, Brier 0.25); 47 rows re-derived known results and some were
counted as findings. Version 2 fixes each of those with a rule a script can check. `loop.py` is the script.

## The quick card (every study)

1. **Write the predictions file from `TEMPLATE.md`.** One block per claim: `derived` or `guess`. Every guess carries a
   probability from 55, 65, 75, 85, 95, a `fresh:` line saying what was not seen when it was written, and `if_fails:`.
   Every rate test carries `null:` (the control, computed in the same run) and `null_value:` (what chance gives).
   Every line carries `new:` (known / implicit / open), with the literature search done before, not after.
2. **`python3 loop.py seal <file>`.** It refuses when a field is missing, a probability is off the grid, a test has no
   number, a null would pass the test (the test cannot tell chance from the claim), a derived line was not tried on data in
   hand, or a calibration review is overdue. Otherwise it hashes the file and appends to `registrations.log`.
3. **Run.** Scripts print `RESULT <id> <value>` and, for rate tests, `CONTROL <id> <value>` from the same run.
4. **`python3 loop.py mark <file> <output...>`.** Status comes from the output, never typed: held, failed, or `not severe`
   (the control passed the test too). A study stays open until every id has a result. For each failure write one cause
   word: `slip`, `design`, `world`, `chance`, `unknown`.
5. **Write the prose.** Looks go in their own section with `promote: yes|no`. A promoted look becomes a new id in a sealed
   file (`follows: <study>/<id>`) tested on data not yet computed. Amendments are new ids; the old id stays failed.
6. **`python3 loop.py board`.** Paste its output unedited. Guesses first.

## The rules, and how each is enforced

| | Rule | Fixes | Enforced |
|---|---|---|---|
| R1 | Two ledgers, never added. Derived lines report "n checked, k failed (ids)" with no rate; the guess rate is the only number called the loop's performance. | W1 | board |
| R2 | Every guess has p on the grid 55–95, phrased in the favoured direction; scored by Brier and a reliability table by p. No p on derived lines. | W5 | seal, board |
| R3 | Every test is `measure op number`. "Most", "clearly", "nearly all" do not seal. | W4 | seal |
| R4 | Every rate test registers its null, in words that say what the control keeps and destroys, and the chance value. If the chance value passes the test, the file does not seal. After the run the control is printed beside the result; if it passes the test, the line is `not severe` and scored as a design failure. The control group must be disjoint from the group under test. | W4 | seal, mark |
| R5 | Status is computed from `RESULT` lines; a registered id with no result keeps the study open; unregistered ids are refused. | W1, W2 | mark |
| R6 | Ids never change and failures never upgrade. A corrected claim is a new id with `follows:`, sealed before its run; the first mark stands on every board. A `slip` is only a claimed cause until the mend holds. | W2 | seal, mark |
| R7 | Derived lines must have been tried on data already in hand before sealing (`checked_on_seen:`). A derived line that fails on data it was already checked on is listed as a slip by id, forever. | W2 | seal |
| R8 | `new:` on every line, decided before the run: `known (source)`, `implicit (what known result predicts it)`, `open`. A held guess with `new: known` or `implicit` is a check, not a finding; board counts findings only among `open`. | W3 | seal, board |
| R9 | `if_fails:` on every line with a stakes word: `drop` (a stated reading goes), `amend` (a number or mechanism changes), `fix` (only my code or translation), `none`. Board prints the mix; a study with no `drop` or `amend` guess is labelled a check study. | W1, W2 | seal, board |
| R10 | Guesses are tested on data not seen when written. The header says what was seen; each guess says what is fresh. (Manual: the script checks the field exists, not the truth of it.) | W3 | seal |
| R11 | Looks are looks: they have ids and no status. A look becomes a result only through a new sealed id on unseen data. | W1 | mark |
| R12 | Calibration review every 20 scored guesses: three written lines in `REVIEWS.md` (hit rate by p, the overconfident band, what changes). Sealing a new study is refused while a review is due. | W5 | seal, board |

## What stays manual, and is made visible instead

The truth of `fresh:`, `new:`, `if_fails:` and `null:` is the author's. The board prints them so readers can check them against
the claims; it does not score them. The one thing a script cannot catch is a predictions file written after looking at the
fresh data; the seal time in `registrations.log` and the output files' timestamps are the only witness.

## Costs, honestly

A ten-prediction file takes about ten minutes longer to write than before (the null and its value are the slow part, and
that is the point). `mark` needs scripts to print `RESULT` lines. Reviews cost three lines every twenty guesses.

## Series 0

The audit ledger of the old studies (outside this archive) is frozen as series 0: it was classified after the fact,
so it is printed separately and never merged with the new board.
