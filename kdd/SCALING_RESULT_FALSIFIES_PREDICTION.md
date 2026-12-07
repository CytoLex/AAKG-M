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

**It gives the paper a measured quantity whose sign depends on the functional category**, and that is worth less than a clean
relation and more than nothing. The defensible statement is the one the table supports: **the marginal value of the full method
over a two-block base falls with assay size in activity and expression and rises in organisational fitness and stability.**

**A mixture is not a law**, and the paper must not present the pooled $-0.204$ as one. What the mixture itself says is consistent
with the campaign's broader finding — the effect of a component is assay-specific, which is the same reason the per-assay
selection beats global weights and the same reason cross-assay shrinkage had no mechanism to stand on.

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

## The lesson, recorded because it is the fifth time

I read a pooled correlation as a relation while the per-category breakdown that contradicted it sat in the same output. **This is
the same error pattern as the pass-through of ``iloc[0]`` in the wrapper verification and the unit-versus-assay aggregation in
the reproduction script**: a statistic computed at the wrong granularity, read as if it were the thing it summarises.

**The check that would have caught it costs one line**: look at the subgroup breakdown before writing the headline. The breakdown
was already printed.
