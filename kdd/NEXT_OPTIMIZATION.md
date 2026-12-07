# What to optimize next, and why it is one experiment rather than five

The estimability law is a measured trend with a mechanism but **no closed form**: `c·(K−1)/n` gave R² of 0.07 in sample and 0.02
held out. **The failure is informative, and it points at a better law.**

## Why the obvious form failed

**K = 16 weights estimated from about a thousand labels is a ratio of 1/62.** On any parameter-to-label argument that should be
nearly free. **It costs three points.** So the damage is not coming from the number of parameters relative to the labels.

**What the estimator actually does is different from what it looks like.** The weights are not fitted by maximum likelihood —
they are the **argmax of an inner-CV statistic over a finite candidate set**. **Taking a maximum of a noisy criterion is biased**,
by an amount that grows with the size of the set searched and shrinks with the sample the criterion is evaluated on.

**On that account the cost depends on the search, not on the parameter count** — and the failed `1/n` scaling is exactly what a
search-based mechanism would produce, because the inner-CV sample does not shrink in proportion to the outer fold.

## The experiment that separates the two hypotheses

**Hold K fixed at 16 and vary only the number of candidates searched: 1, 5, 20, 60, 240.** Everything else identical — same
representation, same kernel, same side block, same ridge, same folds, same candidate pool (the first N of a fixed pool, so the
only change is how deep into it the search goes).

| if | then |
|---|---|
| **harm grows with the candidate count** | the mechanism is **search**, and the law is about searching |
| **harm is flat in the candidate count** | the mechanism is **estimation**, and the law is about parameters after all |

**Either answer is worth more than the failed form.** The first would replace a broken equation with a mechanism that predicts
the right shape.

## Why this is the highest-value optimization available

**Because it would unify three results the paper currently reports separately.**

| result | current explanation |
|---|---|
| block weights estimated per fold | −0.0016 |
| block weights estimated globally | −0.0014 |
| **adapter: +0.00002 forced, −0.0016 when offered to selection** | selection |
| **the estimability dose-response, −0.030 at K = 16** | capacity |

**Four entries, two stories.** If the candidate count drives the harm, they become **one story**: *the cost of choosing is the
cost of searching, and it is paid in whatever quantity the search ranges over* — parameters, weights, or components.

**And a unified mechanism is exactly what the desk-reject clause asks a measurement paper to supply**: not a list of things that
did not work, but a reason they did not, that predicts the next one.

## The three smaller optimizations, ranked

**① Fill the knee.** The curve is measured at 1, 2, 4, 8, 16 and the shape between 8 and 16 is where the steep part is. **Two
more doses — 10 and 12 — locate the knee** for the cost of one shard.

**② Test the law on a second mechanism family.** Everything so far is block weights. **The learned metric and the adapter are
different estimators** and the law should predict their harm from their search size. **If it does, the law is not about block
weights.**

**③ A designed experiment over label counts.** The current threshold of 1,215 is the median of an existing panel. **The honest
fix is a subsampling curve**: take the largest assays, evaluate at 100, 200, 400, 800, 1,600, 3,200 training labels, and read the
threshold off the curve rather than off a median split.

**③ is the one that would let the paper state a number.** ① and ② make the trend firmer; ③ makes it quantitative.

## What not to do

**Do not go back to adding mechanisms.** Eleven measured, all neutral or negative, and the dose-response now explains *why* they
fail. **A twelfth would be evidence against the paper's own thesis.**

**Do not fit more functional forms until the mechanism experiment lands.** The `c·(K−1)/n` failure was a guess at a form before
knowing the mechanism; **another guess would be the same mistake with different algebra.**

**The order is: mechanism first, then a form, then a threshold.** The mechanism experiment is running.
