# The scale-up ladder: what it found

One account of the scale-up ladder, steps 0 to 4m (2026-11-23 to 2026-11-30), in place of
its eighteen step reports. Every figure here is from those reports, in
[scale-up-plan.md](scale-up-plan.md). Each report says how its step was run, what was
registered beforehand, what it cost and what it does not show, and the decisions you took
along the way are at the end of that file.

Two words are used strictly. A result is **registered** when its predictions were written to
a ledger, committed and pushed before any of its runs was made, and judged by bounds fixed
then. It is **a look** when it was read off runs already seen; a look is a lead, not a
finding.

## In one page

The question was whether a rule's behaviour on large grids can be found from small ones, by
zooming out a step at a time: replace each block of cells by one symbol, learn a rule for the
symbols, check that it does what the fine world does, and repeat with that rule. The ladder
looks for two things in particular: a **class**, different fine rules that land on the same
coarse rule, and a **fixed point**, a coarse rule that stops changing from one rung to the
next, which would be the large-scale law.

1. **The instrument works.** Where zooming out is exact by theorem (the parity rules), it
   reports no difference where there is none and a fair coin where the scales do not match:
   296 of 296 registered cases.
2. **In the first worlds, bigger is more of the same.** Laws fitted on grids up to side 256
   predicted grids up to side 4,096 in 124 of 124 registered ways, and nothing creeps with
   the size of the grid. Zoomed out, those worlds are maps of where things still move, with
   one exact law and no rule that stays the same from rung to rung. They organise nothing
   over a growing distance, so the ladder had nothing to climb in them.
3. **Territories come from competition.** About one rule in six sorts into growing
   territories when it meets a copy of itself, and which rules do is mostly a matter of how
   few of its own kind a cell needs to be born (registered, 10 of 10, on 600 fresh rules).
4. **A world of territories has a coarse description that works.** Who leads each block, how
   many of its eight neighbours each species leads, and how long the block has had its
   leader: that table runs the world on without its cells for thousands of generations,
   keeps its walls, and says where most of its territories will be. It is nearly the same
   table in two worlds whose fine rules share nothing (registered, steps 4e and 4i).
5. **There is a class, and it is wider for where the territories go than for the next
   tick.** One tick ahead, the still world's table serves the fuller worlds that keep its
   clock: 10 of 29 within 1%, about a quarter of the rules that grow territories, and 12
   to 14 with how long in view (registered, steps 4f and 4j). Run on by itself it reaches
   further, thin worlds included: it kept 19 of the 29 within step 4f's registered bound,
   ended nearer the world than the world's own table in 23 of them, and through blocks of
   16 ran all twelve worlds tried within about a tenth of their own (a look, step 4m).
6. **Near the class, worlds differ by a clock and a ruler.** One tick ahead, a world the
   table just misses is the still world on a ruler twice as long (registered, 105 of 105).
   What that measures is how often its blocks change hands for each tick of its walls, and
   run on it does not move the territories (a look).
7. **No fixed point yet, but the rungs draw together.** The rule changes less at each rung
   (the rule from the rung below is 8.6%, 2.8% and 1.4% off in the still world), and with
   how long in view one rung's rule runs the next rung about as well as that rung's own
   (registered). If the steps go on shortening as they have, three more rungs would come
   within about 1% of an end. That is a guess, and each rung costs sixteen times the one
   before.

Thirteen registered studies made 1,140 predictions: 1,047 held, 66 failed and 27 could not be
tested. Rented machines cost $19.03 in all; everything else ran on this machine.

## The instrument (steps 0 and 1)

A rule that is linear over the field of two elements (a parity rule) scales exactly: 2^k
generations are one generation with neighbours 2^k apart, and each coset of the sublattice
then runs as the rule on a torus 2^k times smaller. Both halves are proved in the library's
Lean files, so zooming out by 2^k with the clock slowed by 2^k is exact, and a parity rule is
its own fixed point. The instrument (`examples/scale-up-linear`) was registered against
that: no cell may differ where the theorem says none can (260 cases, over ten million
comparisons), and where the scales do not match every block must be a fair coin, inside an
exact interval (36 controls, there so that an instrument that always answered zero would
fail). **All 296 held** (step 0).

The instrument then moved into LatticeLife (`experiments.coarse`), and computed every one of
the calibration's 3,084 records again, identical to the last bit (step 1). LatticeLife's
update rule also took a setting for the birth tie-break: when two species could both be born
into a dead cell, it had always been a random draw, which made a two-species world depend on
the random stream as well as on its grid. The draw is still the default, draw for draw, and
the *standoff* (the cell stays empty) makes the world a function of its grid. The ladder's
territory worlds all use the standoff.

## Size: bigger is more of the same (steps 2, 3 and 3b)

The first worlds were Conway's Life against HighLife, and a five-species soup. With these
rules nobody wins: the species coexist in separate patches. The tie-break matters only where
contests are common (registered, 15 of 15: in the pair, where 0.41% of births are contested,
every measure stays within its margin; in the nine soups where a fifth of births or more are
contested, the standoff lowers the live fraction in all nine).

Laws fitted on sides 32 to 256 were registered against sides 512 to 4,096 (steps 3 and 3b).
**All 124 held, and then all 9 of a test of whether the large grids agree with each other.**
The means do not depend on the side (the soup's live fraction was predicted at 0.76615 ±
0.00013 and came out 0.76623 ± 0.00002 at side 4,096), every spread falls as one over the
side, and every pair of sides between 1,024 and 4,096 agrees within the margins registered
for them. Read after that verdict, the pair's live fraction changes by 0.04% ± 0.04% for each
doubling of the side.
The one thing that seemed to depend on size, whether the soup's rarest species survives, was
a count of unbreakable 2 x 2 blocks formed in the first few generations, as dense at every
size: a large grid keeps the species because it has room for a block.

So these worlds are made of independent patches, and nothing in them is organised over a
distance that a grid of 256 cells cannot see.

## Zooming out a world of patches (step 4)

Read through blocks, those worlds are maps of where things still move (registered, 43 of
45, on a torus twice as wide and at a block twice as large as the first look had used):

- **One exact law:** a block cannot start moving where nothing around it moved. Not one of
  902 million still neighbourhoods broke it, in the pair at blocks of 4 to 64 and the soup at
  blocks of 4 to 16.
- **One rule at every time:** in the pair, movement spreads from moving neighbours and dies
  without them, by a table learned early that serves late to within 1% of its surprise.
- **One number at every block:** a still block with one moving neighbour starts to move with
  a chance of 0.0075 to 0.0086 at every block from 4 to 64.
- **No fixed point:** every other entry of the table changes with the block, and run on by
  itself the table keeps the right amount of movement for about eight coarse generations,
  then lets it die too fast at small blocks.

The two failures were mine: a band at block 64 drawn from a short trend, and a claim about
the soup at block 32 that the first look had already shown could not be tested.

## Where territories come from (steps 4b and 4c)

A search of 2,407 worlds on a small grid (a look) found that a rule alone seldom organises
itself over a growing distance (about one in fifty seems to, and most of those are one kind
of ground taking the grid), but that one rule in six sorts into territories that keep growing
when it meets a copy of itself. The two species are then level by construction.

The registered test, on 600 rules no run had used (and 1,200 more for one claim), **held on
all ten predictions:** 17.7% of the fresh rules hold territories against their copy; 61.5%
of those that need two or three of their own kind for a birth, and none of the 43 that need
four or more; and 84 of 85 among those that need their own kind to be born and to last, and
live. Rules that organise when alone are not the ones that hold territories (1 of 21).

## A coarse rule for territories (steps 4d and 4e)

Two worlds were zoomed out: the **still world**, B245678/S3678 against its copy, which fills
its grounds and where nothing moves but the walls, and the **busy world**, B23467/S4568,
whose grounds stay busy inside. Both on a wrapped grid of side 1,024 for 4,096 generations,
under the standoff, from a full start.

- **A block changes hands by being surrounded.** A table of who leads a block and how many
  of its neighbours the rival leads removes 44% of the surprise at blocks of 4. Where the
  neighbours are adds little to how many there are, and marking whether a block is contested
  does not earn its place.
- **The clock belongs to the world.** Through blocks twice the size, these worlds are the same
  picture four times later, not twice: the *square clock*, a tick of a quarter of the block's
  size squared. On it the table changes less from rung to rung than on a clock that grows
  with the block.
- **Run on by itself, the table keeps the world.** From generation 1,024 to 4,096 with no
  cells under it, it ends with the real world's leader in all but 7% to 12% of the blocks at
  blocks of 4 to 16, where supposing nothing moved gets 21% wrong. At blocks of 16 it keeps
  the walls, and it errs no more than a second run of itself does.
- **Two worlds, one table.** Learned in one world and tried in the other, it has 0.1% to
  0.5% more surprise than the other world's own at blocks of 8 and 16.

**The registered test held on 73 of 89** (step 4e). Every one of the 58 claims about the two
worlds held on fresh starts, most at the first look's figure to two places. Of three worlds
never zoomed out, a near relative followed the still world's table as it is, another still
world followed it at half the pace, and a sparse world (B2/S0, on another clock) did not
follow it at all. The failures were one bound missed by a hair (0.70003 against 0.70), three
that showed the pace belongs to the world, and four that found the edge in the sparse world.

## How wide the class is (step 4f)

The registered test of 38 fresh worlds that grow territories **held on 54 of 128, and refuted
the claim it was built for:** a world can keep the class's clock and not follow its rule.

- 29 of the 38 thin their walls as about the square root of time, as the still world does.
  The still world's table serves 10 of those within 1% one tick ahead, and 4 more within 2%.
  It misses the other 15 by 4% to 38%.
- What marks the worlds it serves is how full they are: all have more than half the grid
  live. Weighted by how many rules each kind stands for, they are about a quarter of the
  rules of an even draw that grow territories.
- **Run on, the still world's table reaches further than it serves.** At the pace a world's
  walls give, it keeps 19 of the 29, and it beats the world's own table in 23 of them. As I
  read it, in a thin, busy world the world's own table, which is the better one tick ahead,
  learns how a block's leader flickers, and the flicker is not where the walls go.

## Rung after rung (step 4g)

One rung more: the still and the busy world on a grid of side 2,048 for 16,384 generations,
read through blocks of 4 to 32, each rung at its matched age on the square clock. **All 22
predictions held.**

- **Every rung is the same picture.** At the start of each rung's age a world has as many
  walls, to within 7%, and over the age they fall to about half.
- **The rule changes less at each rung.** The rule from the rung below has 8.6%, 2.8% and
  1.4% more surprise than the rung's own in the still world, and 5.6%, 3.0% and 1.6% in the
  busy one.
- **The ladder's own move works.** Used unchanged as the rule of the rung above, the rule
  from below runs the world on with 6% to 15% more blocks amiss than the rung's own.

Read after the verdict: the gaps do not add, they compound, as if each were the square of a
distance. As distances the steps shorten by about three tenths a rung, which adds up to an
end, about as far beyond blocks of 32 as blocks of 32 are beyond blocks of 8. What still moves
is how often a block on a wall changes hands. That chance falls by the same share at each
rung, so the table is settling from the top down.

## A rule that remembers (steps 4h and 4i)

The coarse rule has a memory, though the worlds have none: how long a block has had its
leader says what it does next. **Registered on fresh starts, all 74 predictions held:**

- At four rival neighbours, a block of 16 that has had its leader one tick changes hands
  eight times as often as one that has had it sixteen ticks or more.
- Run on, the rule with that in view ends with the wrong leader in 0.73 to 0.88 of the plain
  rule's blocks, keeps the walls (the plain rule loses 7% to 14% of them), and goes back to
  a block's old leader as often as the world does.
- The ladder's own test comes out nearly even with it: learned at blocks of 8 and used at
  blocks of 16, it ends amiss in 1.05 and 1.00 times as many blocks as the rule learned
  there, where the plain rule from below pays 1.15 and 1.14.
- Where a block is all but surrounded, the table is the same from rung to rung once its
  past is in view: what step 4g read there as the rule changing was the mix of young and old
  leads. Along a wall it still changes.

## The class again, on each world's own clock (step 4j)

Each of step 4f's 29 worlds on the clock was read with a tick of its own, set by its walls,
and the still world's table tried in all of them, with and without how long in view.
**222 of 223 predictions held.** With how long in view the table serves the four worlds the
plain table nearly served (12 to 14 in all, depending on how a world's own table is
measured), none of the five it just missed, and none of the ten it missed: in those a block
changes hands whatever its past. How much a block's past matters falls steadily with how far
the plain table missed a world (rank correlation −0.94). Run on, the plain table keeps all 29
worlds (amiss in at most 0.73 of the blocks that changed) and the remembering one runs 19 of
them within 0.55. The one failure was a world where the plain
table already ran on nearly as well as the remembering one.

## Near the class: a clock and a ruler (steps 4k, 4l and 4m)

**The family** (step 4k, a look). The still world read at every block and tick its kept runs
give is a family of 64 tables. Set beside it, the five worlds the table just missed are the
still world read through blocks of 4, to within 2% to 4%, where its table for blocks of 8 is
7% to 9% off; and that likeness moves with the tick as it should. The ten missed are no block
of the still world down to blocks of 2.

**The ruler** (step 4l, registered, **all 105 held**). Twelve worlds were read through blocks
of 8 and of 16, each block on a clock set by the world's walls. Through blocks of 16 all five
just-missed worlds are nearest the still world's blocks of 8, within 0.8% to 2.0% of that
table: inside the bar that defines the class. The table of step 4j, 7% to 9% from them through
blocks of 8, is within 0.8% to 1.8% of them through blocks of 16 at half their walls' tick.
The offset is one rung at both blocks, as a length would be. The worlds served are the still
world's blocks of 16 there, the world missed moves up a rung and stays missed, and every world
outside the class is nearer the ladder through the larger block.

**Run on** (step 4m, a look). Where that table serves a just-missed world one tick ahead, at
half its walls' tick, it is the worst of the tables tried at running it on. A table borrowed
from the still world brings the still world's clock with it: it thins a world's walls as the
still world's walls thin over as many of its ticks as it is run for (within 0.05 for 57 of
68 borrowed tables), and a just-missed world changes hands 1.7 to 1.8 times as often for the
same movement of its walls. At the walls' tick, the same table runs every one of the twelve
worlds on within 0.88 to 1.02 of the world's own (by the vote of sixteen runs, with how long
in view). So what puts a world outside the class one tick ahead is real, behaves as a length,
and is changing of hands that is undone: it does not move the territories.

## What it adds up to

Against the five things the plan set out to measure:

| | What the ladder found, for worlds of territories |
| --- | --- |
| closure | a table of who leads a block, how many neighbours the rival leads and how long the block has had its leader runs the world on over a rung's whole matched age (48 coarse generations: 768 generations at blocks of 8, 12,288 at blocks of 32), ending with 0.4 to 0.6 as many blocks amiss as supposing that nothing moved, and an eighth to a quarter fewer again with how long in view |
| horizon | not reached within the ages tried: in every world of the class the table ended nearer the world than supposing nothing moved, and from blocks of 16 up it erred about as much as a second run of itself |
| what survives | the leader, the number of neighbours each species leads, and how long the block has had its leader; where the neighbours are, and whether a block is contested, add little |
| classes | yes: the fuller worlds that keep the square-root clock share one table one tick ahead, and more worlds share it for where the territories go; beyond them, worlds differ by a pace and a ruler before they differ in kind |
| fixed points | not reached; the rule changes less at each rung, and with how long in view one rung's rule runs the next about as well as that rung's own |

Two lessons run through it. **The clock belongs to the world:** these worlds keep the square
clock, and each world's own pace can be read off its walls with no coarse rule at all. And
**the next tick and the long run are different questions.** A table that is best one tick
ahead learns flicker that is undone; for where the territories will be, the calmer table at
the walls' clock serves more widely, and step 4f, step 4j and step 4m each found that in their
own way.

## What is still open

- **The fixed point.** By step 4g's sums it is about three rungs above blocks of 32; each rung
  costs sixteen times the one before (step 4g's rung was $4.01 on a rented machine).
- **Why blocks on a wall keep changing hands from rung to rung.** One reading is that a wall
  wavers by a width of its own, a smaller share of a larger block; it fits step 4g's sums and
  has not been tested.
- **Why a thin world's blocks change hands whatever their past.** It is not only a flicker
  inside a tick (step 4j's `held.py` read the sized runs by who held a block most of a tick,
  and the tables changed little). Two fitted numbers describe it; nothing explains it.
- **Step 4m is a look.** Its two claims (the walls' tick runs every world on about as its own
  table does; a borrowed table brings its own clock) could be registered on fresh starts.
- **The ruler is known to a rung.** Blocks double from one reading to the next, so "twice as
  long" means nearer two than one or four.
- **Worlds on other clocks.** The sparse world B2/S0, three filling worlds whose walls thin
  as the 0.14th to 0.27th power of time, and the worlds that set, are outside, and no table
  for them has been looked for.
- **Two worlds carry the rung-to-rung findings,** the still and the busy one, both inside the
  class.
- **Step 5,** the reversible forms of the rules, is not built.

## Where I was wrong

Each of these is told in its step report; together they say how far to trust my
expectations.

- **Step 2.** The plan expected contests with winners and fronts. With these rules nobody
  wins.
- **Step 4.** I drew a band at block 64 from a short trend, and registered a claim the first
  look had already shown could not be tested. Both failed.
- **Step 4e.** One bound drawn too tight, missed by 0.00003.
- **Step 4f.** I took the square-root clock for the mark of the class, and drew two families of
  claims over every world on the clock. The clock is common and the table is not: 20 worlds
  refuted it. I also expected most of the worlds that fill their grid to be served; five of
  eleven were.
- **Step 4j.** I recommended it expecting the remembering table to carry the thin worlds. The
  sizing said it would not before anything was registered, and the run agreed. I also cut the
  run's length so fine that one world's tick landed on the limit.
- **Step 4l.** I drafted that every world's nearest block doubles with the block it is read
  through. The sizing showed it does not for worlds between two rungs, and that claim was
  dropped before registration.
- **Step 4m.** I expected the ruler's table to run the just-missed worlds on. Of the tables
  tried it is the worst at it.

## The studies

| Step | Folder in `examples/` | Kind | Predictions | Held | Failed | Not tested |
| --- | --- | --- | --- | --- | --- | --- |
| 0, 1 | `scale-up-linear` | registered | 296 | 296 | 0 | 0 |
| 2 | `scale-up-compete` | a look, and the laws for step 3 | | | | |
| 2 | `scale-up-tie-break` | registered | 15 | 15 | 0 | 0 |
| 3 | `scale-up-sizes` | registered | 62 | 62 | 0 | 0 |
| 3 | `scale-up-sizes-large` | registered | 62 | 62 | 0 | 0 |
| 3b | `scale-up-gap` | registered | 9 | 9 | 0 | 0 |
| 4 | `scale-up-closure` | a look and a registered test | 45 | 43 | 2 | 0 |
| 4b | `scale-up-search` | a look | | | | |
| 4c | `scale-up-territories` | registered | 10 | 10 | 0 | 0 |
| 4d, 4e | `scale-up-closure-territories` | a look and a registered test | 89 | 73 | 8 | 8 |
| 4f | `scale-up-class` | registered | 128 | 54 | 55 | 19 |
| 4g | `scale-up-rung` | registered | 22 | 22 | 0 | 0 |
| 4h, 4i | `scale-up-memory` | a look and a registered test | 74 | 74 | 0 | 0 |
| 4j | `scale-up-class-memory` | registered | 223 | 222 | 1 | 0 |
| 4k | `scale-up-family` | a look | | | | |
| 4l | `scale-up-ruler` | registered | 105 | 105 | 0 | 0 |
| 4m | `scale-up-ruler-run-on` | a look | | | | |
| | | **13 registered** | **1,140** | **1,047** | **66** | **27** |

Every registered run's ledger verifies, and in every one records were computed again and came
out byte for byte; for the runs made on rented machines, fine runs were also made again here
from their starts and matched the machine's records.

## What it cost

Rented machines: **$19.03**, for steps 3 ($2.57), 3b ($2.49), 4e ($0.96), 4f ($1.99, and
$1.23 for one machine replaced and five refused before it), 4g ($4.01), 4j ($0.47 and $1.52)
and 4l ($0.89 and $2.69, and $0.21 for two refused). You agreed to each launch, with its price and
its cap, before it was made. Everything else ran on this machine, on one or two cores; the
table in [scale-up-plan.md](scale-up-plan.md#what-the-runs-cost) has the time of every run.

## How to check it

```bash
uv run --no-sync lattice-lab verify --lab examples/scale-up-ruler --rerun 8
uv run --no-sync pytest -q tests/test_scale_up_*.py
```

`verify` checks a ledger's chain and computes sampled records again; it works the same on any
of the thirteen folders above. A record takes as long to compute again as the run that made
it, from seconds to over an hour and a half of one core (a fine run of step 4g made from its
start), unless the run's block leaders are kept on disk, so `--rerun` takes a number. The tests check each study's code against made-up records whose answers are
known, run each study end to end on small worlds, and judge each verdict again from the
records in the repository.
