# candidates: results

marked: 2026-12-26 17:04 UTC
predictions: candidates-predictions.md sha256 0ed7a12b60e468a5bcb74a31b32b93af7b84129436f28fc734e1faf46cd6d57d
outputs: candidates-results.txt

## Marks (written by loop.py, do not edit)

### C1 guess p=65
status: held
value: 24   test: bound_372 >= 23
cause:

### C2 guess p=55
status: held
value: 21   test: bound_378 >= 21
cause:

### C3 guess p=55
status: held
value: 23   test: bound_384_12x16 >= 22
cause:

## Looks (optional; a look has no status)

### L1 look
claim: by the same search, like for like: the census's [[372,10,24]] on the 2 x 93 torus is bounded at 24 (its whole distance), its [[384,12,24]] on 12 x 16 at 23 and on 4 x 48 with the roles swapped at 22, its [[378,12,22]] on 7 x 27 at 21; the published [[360,12,24]] in its best order at 21
promote: yes - to a run under circuit noise of the two best against [[360,12,24]], each in its best circuit; not yet sealed

## Prose

All three held. Searched for both kinds of error, the filter's top candidates keep what the count said or one less:
[[372,10,24]] on the 2 x 93 torus with the pair B2B3 is bounded at 24 for bit flips and 24 for phase flips, so the search
finds nothing below the code's own distance; [[384,12,24]] on 12 x 16 with A1A2 at 23 and 24; [[378,12,22]] on 7 x 27
with B1B2 at 21 and 22. The published [[360,12,24]] was bounded at 21 in its best order by the scan.

Phase flips were the open question, since the count is for bit flips only: for all three the phase-flip bound is at or
above the bit-flip one, so the count's ranking stood.

What it does not show. These are upper limits from a one-cycle search that is known to be 2 too high on [[288,12,18]]
against a certified value: "24" is not a certificate that the circuit keeps the whole distance, only that this search,
which finds 21 for the published code, finds nothing below 24 here. And no failure rate has been measured for any of
these circuits. The run was made on this machine: 24 minutes of one core.
