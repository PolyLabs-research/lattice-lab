# Lean proofs of lattice periods

What happens if we look at a repeating grid every third step? A cycle of 12 steps
then repeats every four observations. A cycle of 10 steps still takes ten
observations to repeat. If the original period is *P*, the new one is *P*
divided by the greatest common divisor of *P* and 3.

The surprising part is that a different rule can do those three steps in one go.
The proof below works on every square grid with wrapping edges and a positive side length.

## Follow one proof

1. [The four neighbours](LatticeProofs/Rules.lean#L23-L24) lie immediately above, below,
   left and right of a cell. In each step the cell becomes 1 if an odd number of those
   neighbours are 1, and 0 otherwise.
2. After three steps, any starting cell that contributed an even number of times cancels
   out. [Sixteen offsets remain](LatticeProofs/Rules.lean#L74-L76). On a small grid
   several offsets can wrap onto the same cell. Each counts separately.
   [The polynomial identity](LatticeProofs/Identities.lean#L157) and
   [its application to the two rules](LatticeProofs/Periods.lean#L72) establish the equality.
3. [The general theorem about taking several steps at once](LatticeProofs/GroupRing.lean#L158)
   gives [the period of the sixteen-offset rule](LatticeProofs/Periods.lean#L125-L127).
   The statement concerns the eventual period of the whole update map. A particular starting
   pattern can settle into a shorter cycle.

## Find the other proofs

| Question | Lean source |
| --- | --- |
| How do eigenvalues determine the period on a grid of odd side length? | [Eigenvalue lemmas](LatticeProofs/Eigen.lean) and [period as a least common multiple](LatticeProofs/Bridge.lean#L353) |
| How do triangular grids and even side lengths change the calculation? | [Triangle](LatticeProofs/Triangle.lean), [tori](LatticeProofs/Tori.lean) and [periods](LatticeProofs/Periods.lean) |
| Which power of two divides a period? | [Square](LatticeProofs/TwoPart.lean), [hexagon](LatticeProofs/HexTwoPart.lean), [triangle](LatticeProofs/TriTwoPart.lean) and [VO + T13](LatticeProofs/VOT13Law.lean) |
| Why are some periods smaller than the upper bound? | [Cubes at 25](LatticeProofs/Cubes25.lean), [cubes at 37](LatticeProofs/Cubes37.lean), [units times cubes at 37 and 61](LatticeProofs/UnitCubes.lean) and [ninth powers at 37](LatticeProofs/Ninth37.lean) |

The [mathematical guide](../docs/proofs.md) gives the hypotheses and
[open questions](../docs/proofs.md#what-is-not). Seven modules come from the
[language model experiments](../docs/llm-pilot.md). The library covers period
laws for linear cellular automata. The [error correction study](../examples/qec-efficiency/)
reports separate simulations and measurements.

## Check the proofs

With Git and the Lean toolchain manager `elan` installed, run the following commands.

```sh
git clone https://github.com/PolyLabs-research/lattice-lab.git
cd lattice-lab/proofs
lake exe cache get
./check.sh
```

[The toolchain](lean-toolchain) selects Lean 4.35.0. The
[manifest](lake-manifest.json) pins mathlib and the other dependencies.
The cache download is optional. Without it the first build can take much longer.

[The script](check.sh) builds the [library and its seven additional roots](lakefile.toml)
and then asks Lean to [print the axioms of 70 selected results](Axioms.lean).
The [Lean 4.35.0 output](axiom-report.txt) records all 70 replies from 30 December 2026.
Each line names a declaration and the axioms used in its proof. Every listed
axiom is one of `propext`, `Classical.choice` and `Quot.sound`. A result that
depended on an unfinished proof would list `sorryAx`.

After the build, compare your own output with the published report.

```sh
lake env lean Axioms.lean | diff -u axiom-report.txt -
```

The report covers these 70 statements and their dependencies. Read each
statement to check what it assumes about the rule and the size of the grid.

[The separate Python tests](../tests/test_proofs.py) compare the generated Lean
definitions with the atlas code and check examples numerically.
