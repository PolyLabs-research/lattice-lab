# The parity rule off the torus

The periods of the parity rule (every cell becomes the parity of its live neighbours) are known on
the torus ([docs/xor-periods.md](../../docs/xor-periods.md),
[docs/parity-lattices.md](../../docs/parity-lattices.md)). This asks what they are on LatticeLife's
other surfaces: plane, cylinder, Mobius strip, Klein bottle, sphere, projective plane, double torus
and hyperbolic plane, on squares, hexagons and both kinds of triangle neighbourhood.

**Status: exploratory, with a registered test drafted and not yet registered or run.** Every sheet
up to 16 x 16 cells (32 x 16 on the double torus, and only n x n on the hyperbolic plane) has been
measured, and 43 closed hyperbolic surfaces of up to 4,060 cells. Larger sheets are kept for the
test, and we have computed no period there.

What happened, in order:

1. Two theorists (an AI model, working separately) derived the laws on paper and wrote them as code,
   `predictions/a` and `predictions/b`, before they had seen any period off the torus but some of
   n x n Klein bottles of squares (their notes name n = 5 to 15). (While the engine was being
   tested, periods of sheets up to 6 x 6 had been computed; only whether two methods agreed was
   printed.) The two agreed on 1,803 of the 1,804 measured sheets where both gave a period.
2. `engine.py` computes the exact period and transient of the rule on any surface from the list of
   neighbours alone. `measure.py` ran it on 4,332 sheets (`records.jsonl`).
3. `score.py` scored both (`scores.json`). Of 20,666 firm claims, seven on five sheets failed. Four
   sheets are double tori three cells high, where the code took a half torus that stands still for
   one that dies. The fifth is the sheet the theorists disagreed on. Their guesses, marked as such,
   about a power of 2 did badly for edge+vertex triangles on the sphere and projective plane (9
   right of 52, for each of the two) and were mixed on the double torus: nearly all right on
   hexagons, 49 of 56 on edge triangles, about half to three quarters on the other two lattices.
4. The open powers of 2 were then worked out with the data in view, everything was merged into
   `laws.py`, and two referees (the same AI model) went through the proofs.

**What is known and what is not.** Off the torus the laws give the exact period for 2,520 of the
3,940 measured sheets: 2,298 argued to a proof, 216 only a pattern read off these sheets, 6
sketched. They give bounds for 1,069 more and nothing for 351. There is no law for either hyperbolic
surface (past three cells), for double tori with halves of two widths, or for most open sheets of
hexagons and triangles. The laws agree with every measured sheet, but that is no test of them, since
they were corrected with those sheets in view. The independent evidence is the score in step 3, and
the registered test would be the rest.

- [LAWS.md](LAWS.md): the laws in one table, how firm each is, and the ideas.
- [PROOFS.md](PROOFS.md): the proofs. No person or proof assistant has checked them.
- `births.py`: what replaces "births are always even" ([capabilities, section
  7](../../docs/capabilities.md#7-conserved-quantities)), tested by stepping LatticeLife for 56,400
  generations: births are odd exactly when an odd number of live cells have an odd number of
  neighbours.
- `study.py`: the registered test, drafted: 1,736 larger sheets, 2,959 claims. For 539 of the sheets
  only bounds are claimed. Neither hyperbolic surface is in it.

```bash
uv run python examples/surface-parity/measure.py      # 23 seconds
uv run python examples/surface-parity/score.py
uv run python examples/surface-parity/births.py
```

`two_power_primes.json` holds the prime factors of 2^d - 1 for d up to 1206, taken from OEIS A001265
and checked here by multiplying them out; it carries its source.

All but `laws.py` need a LatticeLife with surfaces, and `measure.py` and `births.py` one with the closed
hyperbolic surfaces too: the commit this repository pins (6244fec) has both.
