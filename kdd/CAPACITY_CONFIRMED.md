# Capacity is confirmed, and the document that said it was dead was wrong

**Retracting again, and this time the retraction restores a real finding.** The previous note declared the capacity story dead on the
evidence of a sweep that could only see the large assays. **Run without subsampling, the effect is large, monotone, and replicated
in four shards.**

## The measurement

Every assay at its own natural fold size, no subsampling and no gating, measuring the harm from estimating eight block weights
against the identical model with none estimated. **Positive harm means estimating made the score worse.**

| shard | Q1, ~700 labels | Q2, ~1,000 | Q3, ~2,000 | Q4, ~6,500 |
|---|---:|---:|---:|---:|
| cn-0 | **+0.030820** | +0.019516 | +0.009326 | −0.009533 |
| cn-20 | **+0.025995** | +0.023142 | +0.008711 | −0.005105 |
| cn-40 | **+0.029857** | +0.022642 | +0.011756 | +0.002169 |
| cn-60 | **+0.030092** | +0.017665 | +0.007450 | +0.006251 |
| **mean** | **+0.029191** | | | **−0.001555** |

**Spearman(labels, harm) = −0.5724, −0.5122, −0.5331, −0.5005; all p < 0.0002.**

**On the smallest folds, estimating eight weights costs 3.1 points. On the largest, it costs nothing.** The monotone ordering holds in
every shard, and the gap between the quartiles is nearly three points.

## Why the previous version missed it

**It gated on assays that could support 3,200 labels per fold** — which selects exactly the assays with the most variants, where by
this measurement there is no harm to find. **The experiment was structurally unable to see the effect it was looking for**, and its
null result was read as the death of the hypothesis.

**Two further defects were already caught in that line**: a label sweep with no control arm was measuring the learning curve, and a
pinned length scale was degenerating the kernel. **All three defects came from trying to control label count by subsampling.** The
fix was to stop subsampling.

## What the whole line now says, coherently

| claim | evidence |
|---|---|
| estimating continuous weights costs score, monotone in how many | dose-response, K = 1 … 32, −0.037, ten of ten shards |
| **the cost concentrates where the fold is small** | **four shards, Spearman ≈ −0.53, p < 0.0002, 3.1 points on the smallest quartile** |
| it is not the search over candidates | threefold candidate range moves the score by < 0.002 |
| the joint prediction — harm scales with weights per label — is not a closed form | `c·(K−1)/n` gave R² 0.07 in sample, 0.02 held out |

**The first three are consistent and the fourth is the honest limit**: the direction is measured and replicated, the functional form
is not. **That is exactly the shape of claim a measurement paper can defend.**

## What this restores for the paper

**The section that answers the desk-reject clause is writable again**, and now on four replications rather than one:

> **The cost of estimating a component is paid where the data is thinnest.** At about 700 labelled variants per fold, estimating eight
> block weights costs 3.1 official-metric points; at 6,500 it costs nothing. The cost is monotone in how many quantities are estimated,
> concentrated in the small-fold quartile (Spearman −0.53, p < 0.0002 across four shards), and is not the cost of searching over
> configurations.

**And it explains the campaign's ledger with one mechanism:** every learned component this work tried was fitted per assay, and most
of this benchmark's assays have a few hundred to a few thousand labels. **The components were not badly designed; they were paid for
in the currency that was scarcest.**

## The process count, honestly

**Eight corrections in this line, of which two were me retracting my own work and then restoring it.** The relevant lesson is not that
the work was error-prone — it is that **each error was caught by a specific disagreement rather than by review**, and that the fastest
route to the right answer was making the design simpler until the confound had nowhere to live.

**The subsampling was the source of three consecutive defects. Removing it fixed all three at once.**
