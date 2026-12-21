# Golden families and their prime divisors

PolyLabs Research · 21 December 2026 · [Interactive comparisons](https://polylabs-research.net/golden-families) · [Small independent checks](families.py) · [The frequency experiments](README.md)

**A prime can divide a term without being a term.** In the sequence starting with 59, the third term is 19,039. It is divisible by 79. Among the six sequences in the comparison below, only one other sequence ever has a term divisible by 79.

## From golden waves to sequences

The [earlier spacing experiment](README.md#gs3--how-common-are-close-pairs) gave four sequences with the same recurrence. The new studies start with positive integers $t,r$ and use

$$T(t,r)=(2t+5r,t+2r),\qquad U(t,r)=t^2+5tr+5r^2.$$

The initial pair is coprime, $5$ does not divide $t$, and either $t\le 2r$ or $2t\ge5r$. One step multiplies $t+r\sqrt5$ by $2+\sqrt5=\varphi^3$. That keeps the label $M=|t^2-5r^2|$ fixed. Read off $u_i=U(T^i(t,r))$ at each step, starting at index zero. Then

$$u_{i+2}=18u_{i+1}-u_i.$$

**GS4.** A separate sieve matched all 99,716,564 primes below 2,032,000,000 in the archive. Each of the 49,857,789 primes congruent to 1 or 4 modulo five had one positive representation. Of these, 49,152,826 were the first prime in their sequence. The working proof allows any prescribed first-prime index when the initial pair can vary. A finite check verified examples for indices 0 through 18.

## Predicting two prime terms

**GS5.** We scored all starts in two new ranges of initial values before computing their outcomes. A success meant at least two prime terms at indices 0 through 10. The score combined term size with divisibility checks through 997. The records were saved locally.

| Initial values, upper endpoint excluded | Families | Mean forecast | Observed | Highest tenth | Lowest tenth |
|---|---:|---:|---:|---:|---:|
| 12,000,000,000 to 12,002,000,000 | 206,097 | 42.68% | 88,001 (42.70%) | 79.05% | 3.94% |
| 120,000,000,000 to 120,002,000,000 | 206,302 | 39.21% | 80,744 (39.14%) | 74.26% | 3.68% |

The score beat size alone and the shifted control on both ranking and mean squared probability error in both ranges. A follow-up compared starts within 19,211 labels. The highest-scoring choices succeeded 53.95% of the time and the lowest 16.81%. In 1,361 comparisons only the lower-ranked choice succeeded.

**GS6.** The working argument permits an arbitrarily large prescribed number of prime terms across a family chosen for that target. For two primes, the proof uses a list of a trillion candidate positions. It leaves the question for two prescribed positions open. Lean checks part of the argument, including a deduction from analytic estimates. The estimates themselves remain written mathematics.

## Keep the start fixed

**GS7.** The start $(3,2)$ has label 11 and begins 59, 1,061, 19,039, 341,641. We chose it after looking at four sequences. The first 1,501 terms include 15 primes at these indices.

```text
0  1  3  4  5  11  16  19  26  75  344  347  380  520  1374
```

The last of these has 1,725 digits. The local verification compared every coordinate value against the recurrence, checked five small primes by trial division and PARI/GP, validated ten primality certificates and verified 1,486 composite witnesses. Whether this fixed sequence contains infinitely many prime terms remains open. The sequence starting with 19 also has infinitely many prime divisors, yet 19 is its only prime term.

**GS8–GS9.** All 15 primes divide larger terms in each of five other families. All 75 specified positions passed. For instance, if $v$ starts at $(56,19)$, then $u_i$ from $(3,2)$ divides $v_{3i+2}$ for every $i$. The prime at index 1,374 therefore divides the term at index 4,124 in the sequence starting with 10,261. The general odd-power result carries whole terms, including composite terms and their multiplicities, into a related sequence.

## When a prime distinguishes a pair

**GS10.** Take an odd label $m>1$ whose prime divisors are all congruent to 1 or 4 modulo five. Compare all starts at $m$ and $4m$. A reflection reverses the recurrence up to sign and shift. Both reflected starts have the same prime divisors. An exclusive prime divides a term for both starts in exactly one pair, with no occurrences in the other pairs of this comparison.

| Label | Starting coordinates | Reflected coordinates | Exclusive prime | First indices |
|---|---|---|---:|---|
| 11 | (3, 2) | (4, 1) | 79 | 2 and 9 |
| 44 | (13, 5) | (1, 3) | 31 | 4 and 4 |
| 44 | (7, 1) | (9, 5) | 19 | 2 and 2 |

For the 70,295 eligible odd labels up to one million, all 327,057 pairs had an exclusive prime. The independent census check verified 3,795,534 occurrence decisions and all 654,114 first indices. Exclusivity applies within the comparison, so the same prime can serve again at other labels.

## What the proof covers

**GS11.** The new working proof proposes positive natural density for the exclusive primes of each pair. Density here means the limiting fraction of **all primes**. At a non-cube all pairs have the same limiting share. At a cube the pairs at $m$ have a larger share than those at $4m$. Within either label they still tie.

Here 59 is a label, separate from the sequence starting with 59 at label 11. For each row, the observed ratio divides the first count by the mean of the other two. The denominator for each individual share is the 50,847,534 primes through one billion.

| Odd label | Pair at m | First at 4m | Second at 4m | Observed ratio | Proposed limiting ratio |
|---|---:|---:|---:|---:|---:|
| 59 | 1,829,735 | 1,829,777 | 1,830,186 | 1.000 | 1 |
| 59² | 1,736,792 | 1,738,600 | 1,739,100 | 0.999 | 1 |
| 59³ | 5,489,698 | 203,349 | 203,744 | 26.970 | 27 |
| 59⁹ | 5,896,791 | 22,254 | 22,626 | 262.780 | 261 |

The prime-power case gives the largest possible ratio at a fixed number of successive integer cube roots. For $209^3$ there are six pairs. The observed ratio of the two label means was 17.421. The predicted limit lies between 17.45 and 17.46. The interval describes the limit and places no bound on the finite count.

GS10 had left the general starting-label result conditional. GS11 uses the [Dedekind zeta result in OpenAI’s formal development](https://github.com/openai/math/blob/0a7d702ba75db81ba09de7600adeefcd637588c1/lean/OAI/NumberTheory/ExtendedRiemannHypothesis/FormalConjectures.lean#L221-L262) via a [prime ideal estimate](https://arxiv.org/abs/1312.4463). [Andrew Sutherland’s MIT verification record](https://math.mit.edu/~drew/erh/index.html) describes the independent checks of the external formal statements. Those checks cover a separate input to the PolyLabs argument.

The GS11 Lean audit covered 24 declarations, including the divisibility criterion and ratio calculation. The bridge from local conditions to natural densities remains a written proof for review. The numerical replay matched the counts through one billion. A different method reproduced all 48 counts through one million, and the calculation of limiting intervals used no measured counts.

## Check the examples

From the repository root, using Python 3.11 or later with no extra packages, run

```sh
python3 site/golden-spectrum/families.py
```

The script checks the transfer of all 1,501 terms, enumerates the six starts at labels 11 and 44, and follows the recurrence modulo every prime through 10,000. A full return to the initial state rules out a later first occurrence. The exclusive counts for the three pairs are 39, 43 and 54 in table order. This small replay takes the prime indices as inputs. The certificate checks and larger research runs were performed locally.
