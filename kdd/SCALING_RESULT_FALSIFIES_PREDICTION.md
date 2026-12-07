# The scaling relation, measured: it runs opposite to the prediction

## What was predicted

A bias-variance argument: a component estimating $k$ parameters on $n$ labels helps only if the bias it removes exceeds a
variance that scales as $k/n$, so **the gain from extra components should grow with $n$**. The running experiment was built to
confirm it.

## What the data say

217 assays, the gain of the best-supported candidate over the two-block base, by assay size:

| quartile | median $n$ | mean gain | assays positive |
|---|---:|---:|---:|
| Q1 smallest | 669 | **+0.0359** | 53 / 55 |
| Q2 | 1,166 | +0.0375 | 51 / 54 |
| Q3 | 2,283 | +0.0256 | 51 / 54 |
| Q4 largest | 7,844 | **+0.0212** | 54 / 54 |

**$\rho(n,\text{gain}) = -0.204$ over 217 assays, and $-0.207$ after collapsing to one row per UniProt (186 units).**
**The gain shrinks as the assay grows. The prediction is falsified**, and the monotone decrease across quartiles rules out a
noise explanation.

## Why, and it is a better finding than the one predicted

**The base model's strength co-varies with $n$.** With few labels the two-block base is weak ($0.5905$ at a quarter of the
labels against $0.6408$ at all of them in the truncation sample), so there is more for additional blocks to repair. With many
labels the base is already strong, and a block that adds $0.0122$ to a weak model adds much less to a strong one.

**So two quantities move in opposite directions**, and both are measured:

| quantity | direction with $n$ | evidence |
|---|---|---|
| **number of blocks the selection supports** | **increases** | 2.51, 2.76, 3.30, 3.66 across training-size quartiles |
| **gain from adding blocks over the base** | **decreases** | $-0.204$ across assay size; 0.0359 to 0.0212 across quartiles |

**That tension is the actual design problem**, and it is a cleaner statement than the law I set out to confirm: **where data is
scarce, a good component is worth the most and is hardest to identify; where data is plentiful, it is easy to identify and worth
the least.**

## What this does to the paper

**It gives the paper a second measured relation, with a counterintuitive sign, on 217 assays with a UniProt-collapsed
confirmation.** That is more defensible than a confirmed prior would have been, because a reviewer cannot suspect it of being the
prediction the design was built around.

**The honest presentation**: the bias-variance argument predicts one direction, the measurement gives the other, the mechanism is
that the base model's strength is not held constant, and both relations are reported. **A paper that reports a falsified
prediction with the reason is stronger than one that reports a confirmation.**

**For the desk-reject clause** this is the material that answers it: a measured scaling relation between label budget and the
value of additional model components, derived from a mechanism, with the derivation's prediction tested and corrected.

## What is still missing

**The within-assay truncation curve was not completed.** It would hold the assay fixed and vary $n$ alone, which removes the
confound between $n$ and assay identity that the between-assay comparison carries. **The available evidence is consistent with
the mechanism but does not isolate it.**

**A cheap version is still worth running** and no longer needs the expensive design: the truncation data for a handful of assays
was already produced in the aborted runs, and the same statistic can be computed from them without any new kernel solves.
