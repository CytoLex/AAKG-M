# The within-assay curve, and why it corrects the cross-assay 3.4×

The median-split figure — harm 3.4 times steeper below 1,215 labels — compares **different assays**. **Folds are small for a
reason**: assays with few variants are often different in kind, so that comparison confounds supervision with the assay.

**This is the controlled version.** Take the ten assays with enough variants, subsample the training fold to a fixed grid
(100, 200, 400, 800, 1,600, 3,200 labels), and measure the cost of estimating sixteen weights **at each point on the grid, for
the same assay**. The only thing changing along the curve is how many labels the estimator sees.

## The measurement, three shards pooled

| labels used | no estimation | sixteen weights | **cost** |
|---:|---:|---:|---:|
| 100 | 0.514713 | 0.490345 | −0.024368 |
| 200 | 0.538775 | 0.509983 | −0.028792 |
| 400 | 0.561250 | 0.533046 | −0.028205 |
| 800 | 0.577485 | 0.551738 | −0.025747 |
| 1,600 | 0.594435 | 0.572536 | −0.021899 |
| **3,200** | **0.618954** | **0.600201** | **−0.018752** |

## What it says, including what it takes back

**The cost does fall with labels — but far less than the cross-assay comparison implied.** Four times the labels (800 → 3,200)
reduces the harm from −0.0257 to −0.0188, **27 per cent, not the factor of 3.4 the median split reported.**

**And it never goes away.** With 3,200 labelled variants in the training fold — more than most assays in this benchmark have in
total — **estimating sixteen weights still costs 1.9 points.** So supervision is not the whole story, and the earlier claim that
the harm is largely a small-fold phenomenon is **too strong and should be withdrawn.**

**The curve is also flat below about 800 labels**, which is the opposite of what a capacity argument predicts: if the cost were
driven by labels-per-parameter, it should keep rising as labels fall, and instead it plateaus around −0.025 to −0.029.

## What this does to the law

**The direction survives**: harm is monotone in how many quantities are estimated, the deficit shrinks with supervision, and it
is ordered across assays by fold size.

**The mechanism does not survive as a capacity story.** Three pieces of evidence now point away from "not enough labels per
parameter":

1. the `c·(K−1)/n` form gave R² 0.07 in sample and 0.02 held out;
2. the harm is flat below 800 labels instead of rising;
3. **at 3,200 labels it is still −0.019, where a capacity argument says it should be nearly free.**

**That is exactly what the selection-bias hypothesis predicts** — the cost of taking the argmax of a noisy inner-CV statistic
over a finite candidate set does not vanish as the outer fold grows, because what shrinks is the inner-validation sample, and it
does not grow without bound as labels fall, because the criterion's noise saturates. **The running experiment separates the two
directly by holding K fixed and varying only the candidate count.**

## What the paper should say after this

**The honest version, and it is still a contribution:**

> Estimating continuous quantities from a per-task fold costs 1.9 to 2.9 points on the official metric depending on how many
> labels are available, is monotone in how many are estimated, shrinks by about a quarter as the labels quadruple, and does not
> disappear at 3,200 labels — where a parameter-to-label argument says it should be free. **The cost therefore tracks the search
> over configurations rather than the count of parameters, which is testable and is being tested.**

**Weaker than a closed form, stronger than a slogan, and it names the mechanism it is betting on** — which is what a measurement
paper owes a reader.
