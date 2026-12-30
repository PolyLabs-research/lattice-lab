# <Study title>: predictions

study: <short-name>
written: <YYYY-MM-DD>
seen: <what data and results were in hand when this was written>
searched: <yes: where you looked for the central claim before the run | no>
runs: <script> -> <output file>

Prose between blocks is ignored by the scorer and is welcome.

### D1 derived
claim: <one sentence>
type: exact | count
test: <measure> = 0
data: <what it is tried on>
checked_on_seen: <the claim tried on data already in hand before sealing: what, and the value>
new: known (<source>) | implicit (<what known result predicts it>) | open
if_fails: fix - <what a failure would mean>

### G1 guess p=75
claim: <one sentence, phrased in the direction you favour>
type: rate
test: <measure> >= <number>
data: <what it is tried on>
fresh: <what was not computed or looked at when this was written>
null: <the control: what it keeps, what it destroys, how many draws, computed in the same run>
null_value: <what chance gives for the measure>
new: open
if_fails: drop | amend | fix | none - <what changes>

### G2 guess p=65
claim: ...
type: count
test: exceptions = 0
data: ...
fresh: ...
new: implicit (<theorem>)
if_fails: amend - ...

Field rules the sealer checks: `p` from 55, 65, 75, 85, 95 on guesses only; `test` has one of = < <= > >= and a number;
`type: rate` needs `null` and `null_value`, and `null_value` must not pass the test; derived lines need `checked_on_seen`;
guesses need `fresh`; every block needs `claim`, `type`, `test`, `data`, `new`, `if_fails`.

Scripts print one line per id: `RESULT <id> <value>` and, for rate tests, `CONTROL <id> <value>`.

Amendment file `<study>-amendment-N.md`: same header plus `amends: <predictions file> sha256 <hash>`; blocks are NEW ids
with `follows: <old id>`. Looks go in the results prose as `### L1 look` with `claim:` and `promote: yes|no`.
