# Settling times off the torus: predictions

Written before any settling time had been computed on a surface other than the torus. This is a
look, not a registered study: the file is hashed and dated, but nobody outside this machine can
check when. Sheets with a side of 192 cells or more are left alone for a registered test.

## What is run

The nine rules whose settling times on the torus are already known: B2/S34 on hexagons
(`examples/settling-time-replication`) and the eight drawn at random in
`examples/settling-universality`. Density 0.5, seeds 1 to 200, a cap of 2,000 generations.

- **Sheets:** L x L with L = 16, 32, 64, 128, on the torus (again, as the control), plane, cylinder,
  Mobius strip, Klein bottle and double torus, and for squares and triangles the sphere and the
  projective plane too. One seed gives the same starting cells on every surface, so runs are
  compared soup by soup.
- **Hyperbolic plane:** patches of L x L cells, and closed hyperbolic surfaces of the available
  sizes nearest those.
- **Life:** B3/S23, B34/S23, B35/S345 and B345/S23 at density 0.3 on a closed hyperbolic surface of
  squares with about 2,500 cells or the next size up, five soups each, 2,000 generations.

"Settling time" is LatticeLife's: the generation at which the final cycle begins, or the grid
empties. A soup that does neither by the cap counts as unsettled and is reported, never dropped.

## Why the log law should not care about the surface

On the torus a soup settles when its last region does, so the time is the largest of about L^2
local times and grows as ln L. That argument uses only what a cell sees nearby. Joining the sheet
another way leaves every cell's surroundings as they were except at a few corners; an edge changes
them along a line, which is a vanishing share of the cells; the hyperbolic plane changes them
everywhere.

## Predictions

"z" is a difference over its bootstrap error (seeds resampled in pairs), averaged over sizes with
inverse-variance weights. A family of k tests is judged at 1% in all, so each at 0.01 / k.

- **P1. Closed surfaces are the torus.** Klein bottle, double torus, sphere and projective plane, for
  every rule that has them (30 pairs of rule and surface): over L = 32, 64, 128 the median settling
  time differs from the torus's by no more than chance in all 30 (|z| < 3.6), and the 30 relative
  differences average within 2% of zero.
- **P2. The Mobius strip is the cylinder.** They have the same length of edge. All nine rules, same
  sizes, no difference beyond chance (|z| < 3.5).
- **P3. An edge shifts the time but not its growth.** Plane, cylinder and Mobius strip, nine rules (27
  pairs): the slope of the median in ln L from 32 to 128 equals the torus's within |z| < 3.6. I
  expect the times themselves to differ for some rules and make no prediction which way.
- **P4. Most large soups do not notice the seam.** The share of soups whose settling time is exactly
  the torus's, seed by seed, is larger at L = 128 than at L = 32 on the Klein bottle for all nine
  rules, and averages between 0.5 and 0.9 over the rules at L = 128.
- **P5. Closed hyperbolic triangles, edge neighbours.** A cell still has three neighbours and only
  the length of the shortest loop changes (seven cells instead of six). Both rules settle in at
  least 95% of soups, with medians within a factor of two of the torus's at the nearest number of
  cells, growing with the number of cells.
- **P6. Closed hyperbolic hexagons are another world.** A cell still has six neighbours, but two
  neighbouring cells no longer share any. B2/S34 needs two live neighbours for a birth, so I expect
  its median to differ from the torus's by more than 10% at every size from 1,000 cells up, or the
  soups not to settle.
- **P7. The fluctuations keep Gumbel's shape.** Kelly's skewness, averaged over all rules and the
  sizes 32 to 128, is within two standard errors of 0.2215 on each of the four closed surfaces of P1.
- **P8. Conway's rule dies on the hyperbolic plane because of the twelve neighbours, not the edge.**
  With no edge at all, B3/S23 settles by generation 200 in five soups of five, and the three livelier
  rules are still changing at generation 2,000 in five of five each.

No prediction is made for closed hyperbolic squares and edge+vertex triangles under the torus's
rules: their cells have 12 and 15 neighbours instead of 8 and 12, so the same B/S string is another
rule there. Nor for the patches, which are mostly edge.
