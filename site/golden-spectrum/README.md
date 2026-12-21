# Golden Spectrum

**21 December 2026** · [Golden families and their prime divisors, GS4–GS11](FAMILIES.md) · [Compare the counts](https://polylabs-research.net/golden-families#density) · [Python checks](families.py)

PolyLabs Research · 20 December 2026 · [Interactive beat explorer](https://polylabs-research.net/golden-spectrum#beats) · [Independent finite checks](check.py)

**One apparent wave turned through almost 180° while its amplitude changed by only 0.21%.** It was our clue that the detector had missed two contributions from the same prime, 521.

## Where the numbers come from

In a model of sampling around a circle, the preferred step oscillates close to the golden step $1/\varphi$ turns, with $\varphi=(1+\sqrt5)/2$. We took the smooth model's odd harmonics, removed their smooth decay and used the log magnitudes of the remaining arithmetic factors. This gives a deterministic sequence indexed by $t=0,1,\ldots$ at orders $2t+1$.

A direction $a=k+n\varphi$ with integers $0\le n<k$ has norm $q=k^2+n(k-n)$. Put $\alpha=\log(a)/\log(\varphi)$. In the proposed expansion the leading wave is

$$\frac{1}{q}\cos\left(2\pi(t+1/2)\alpha\right).$$

The folded frequency is the distance from $\alpha$ to the nearest integer. Repeats at multiple $h$ have amplitude $1/(h q^h)$. Numerically recovering these terms does not prove the full expansion or settle the original conjecture about exceptional bases.

## GS1 · Recovering the frequencies

The detector saw only ordered log magnitudes. We subtracted a weighted mean, applied a Blackman window, searched an eightfold padded Fourier grid and refined the peaks. We used the model to flag repeats and estimate each norm by rounding the reciprocal amplitude. The scorer then matched the nearest unused reference frequencies within 0.2 original bins.

| Values used to fit | Norm limit | Frequency matches | Correct norms | Squared error reduction on next block |
|---:|---:|---:|---:|---:|
| 65,536 | 100 | 24/24 | 24/24 | 98.798% |
| 65,536 | 250 | 53/53 | 49/53 | 99.584% |
| 131,072 | 250 | 53/53 | 52/53 | 99.595% |

For the first row, 26 peaks passed the amplitude cut of 1/100.5 and two were repeats. The planned targets were at least 90% precision and recall and over 95% error reduction. The fit was saved locally before computing the next 65,536 observations. These records have no independent timestamp. Each score is $100(1-\sum(x-\hat x)^2/\sum x^2)$ for a continuation of the same length as the fit. The three strongest waves with repeats gave 78.405% in the first test. The best of 20 shuffled fits gave 0.001088%. The longer fit reuses the first continuation.

**Where five enters.** The polynomial for φ is $x^2-x-1$ with discriminant five. In the finite reference count, primes with remainder 1 or 4 modulo five have two directions at norm $p$. Five has one. Primes with remainder 2 or 3 contribute through the direction $a=p$ at norm $p^2$. An exploratory grouping of small fitted norms separated 2, 3 and 7 from 11, 19, 29, 31 and 41. Five was the smallest modulus that kept them apart, even with the singleton 5 omitted. This recovers a feature of a series computed using φ.

## GS2 · The missed pair

Through norm 1,000 the initial search on 131,072 observations matched 161 of 163 directions. Two extra peaks remained. At the strongest phase warning, the apparent norm was 296. The measured phase changed by 179.824° between blocks. Following up with 262,144 observations and the symmetry $x_{-t-1}=x_t$ gave reciprocal amplitudes 520.582 and 521.125. The refit matched all 163 frequencies but only 132 norms. Reflection reuses the same observations.

The directions $21+5\varphi$ and $21+16\varphi$ have norm 521. Their frequency gap $d$ is about 0.000007655717 cycles per observation. At their midpoint the two opposite signs give a signed envelope proportional to $\sin(\pi d t)$ for continuous observation coordinate $t$. It reverses after $1/d$ observations. The table uses the **known midpoint** and two blocks of length $1/d$ rounded to the nearest integer. This explains why the angle below differs from the original warning.

| Prime | Observations per beat | Measured phase change |
|---:|---:|---:|
| 29 | 405.42034 | 178.409° |
| 199 | 19,057.19129 | 179.814° |
| 521 | 130,621.34082 | 179.997° |

The separate warning test counted neighbours within one frequency bin and at least 1% as strong. The 521 pair sat just outside this definition. Among 108 matched directions of norms 251–1,000, only four had a qualifying neighbour. Ranking by relative complex change gave ROC area 0.94952, above the planned 0.75 and the weakest-first comparison of 0.67308. At the 1% change threshold it caught all four and raised 41 false alarms.

## GS3 · One Fibonacci number in two beats

The 17th Fibonacci number is 1,597, counting from $F_0=0$, $F_1=1$. Two products lie symmetrically around five times this number.

| Norms | Product | Directions $(k,n)$ | Predicted period | Measured period |
|---|---:|---|---:|---:|
| 61 and 131 | 7,991 = 5 × 1,597 + 6 | (7,3) and (11,10) | 768.735805 | 768.735861 |
| 79 and 101 | 7,979 = 5 × 1,597 − 6 | (8,3) and (9,4) | 768.254593 | 768.254258 |

Set $z=\sqrt5\varphi^{-17}$. Multiplying the two addresses in each row gives $\varphi^{12}(1+z)$ and $\varphi^{11}(1-z)$ respectively. The two gaps are $|\log(1\pm z)|/\log\varphi$. Each prime has two addresses, so the products alone cannot identify the waves. The measured periods use the earlier reflected fit of 262,144 values. With the family and directions known, both estimates of the Fibonacci number rounded to 1,597 across all five overlapping fits. This comparison was retrospective.

## GS3 · How common are close pairs?

For split primes from 256 to 1,000,000 we kept pairs with $p\log(\varphi)d\le10.25$. Direct enumeration found **27 of 39,185 pairs**. The same list came from two integer rules in this range.

- Twenty are within ten of a Lucas number, including three exact hits. The Lucas sequence starts at 2 and 1 and adds the previous two terms.
- Seven appear in four sequences with $u_{j+2}=18u_{j+1}-u_j$, starting at (41, 739), (31, 569), (59, 1061) and (229, 4111).

Only 3 of 25 measurable pairs came within 10° of a phase reversal in two short windows. In an exploratory test using the full 262,144 observations, 20 pairs were separated by at least eight bins. Both measured complex amplitudes were within 10% of the signed prediction for 13 of them. None of 2,280 shifted controls met the same condition. These windows overlap and the frequencies were known.

## Run the public check

From the repository root with Python 3.11 or later, run

```sh
python3 site/golden-spectrum/check.py
```

The script independently enumerates the reference directions, checks all five beat lengths and compares the two lists of close pairs. It needs only the standard library. It uses floating-point frequencies with extra decimal precision for beat periods and borderline comparisons. This is a finite numerical check. The detector scores, phase measurements and controls above come from local replays of GS1–GS3. The public check does not regenerate the harmonic series or rerun those fits.
