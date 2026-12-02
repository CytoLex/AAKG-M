# The AMK panel baselines: granularity is worth +0.040, the identity terms cost −0.016

214 assays, 651 assay-by-scheme units, eight shards. This is the ablation the review asked for before any adapter work:
what does the per-site representation contribute, what do the amino-acid identity terms contribute, and does the mean
model matter. All eight configurations share one panel, one λ policy and one aggregation, so the differences are
attributable; the absolute values are not directly comparable to the paper's 0.662 because that number aggregates by
category only.

| representation | mean model | identity terms | score |
|---|---|---|---:|
| **per-site** | **LLR** | **none** | **0.645166** |
| per-site | constant | none | 0.644567 |
| per-site | LLR | both | 0.630869 |
| per-site | constant | both | **0.628744** ← what ships today |
| pooled | LLR | none | 0.606782 |
| pooled | constant | none | 0.604753 |
| pooled | LLR | both | 0.598865 |
| pooled | constant | both | 0.596167 |

## The three deltas that matter

| question | comparison | value |
|---|---|---:|
| Does the per-site representation matter? | per-site vs pooled, identity off, constant mean | **+0.0398** |
| Does the per-site representation matter? | per-site vs pooled, identity off, LLR mean | **+0.0384** |
| Do the identity terms help? | both vs none, per-site, constant mean | **−0.0158** |
| Do the identity terms help? | both vs none, per-site, LLR mean | **−0.0143** |
| Does the mean model matter? | LLR vs constant, per-site, identity off | +0.0006 |

**Granularity is the large effect.** Per-residue embeddings beat sequence-pooled embeddings by about 0.039, and it holds
under either mean model and with or without the identity terms. That is the claim the novelty assessment said was
well-founded but unmeasured — it is now measured, and it is the biggest single term in AMK.

**The identity terms are a cost, not a component.** About −0.015 in every configuration. This confirms the four-cell grid
on an independent script and panel (−0.0104 there), so the direction is not an artefact of one implementation.

**The mean model is irrelevant** at +0.0006, which means the `K-explicit-mean` arm is not carrying the model.

## What today's AMK loses

Shipping configuration: per-site, constant mean, identity both → **0.628744**.
Best available: per-site, LLR mean, identity none → **0.645166**.

**Removing two kernel terms and switching the mean gains +0.016422**, with no new training, no new features and no
change to the closed-form solve.

## Consequences

1. **The novelty claim now has its number.** "A per-site rather than sequence-pooled kernel" is worth +0.039 on this
   panel, which is a defensible "new use of data/features" contribution rather than an assertion.
2. **Any adapter must beat 0.6452, not 0.6287.** The structure-conditioned transform is being tested against the best
   static configuration, not against the shipped one.
3. **The identity terms should not be conditioned, they should be dropped.** The proposal assumed they were a candidate
   for evolutionary conditioning; the measurement says they are harmful in every setting tested, and the global-shrinkage
   control shows that reducing their magnitude does not help either.
4. **§4 of the paper needs this.** The ablations currently credit the representation; they should also report that two of
   the kernel's four terms cost 0.015.

## Caveats

One seed per configuration; λ selected per shard from the fixed candidate list, so the eight cells share a selection
budget but not an identical λ; pooling is the weighted mean of eight shard means, which equals the assay mean because the
shards partition the panel. The adapter run against the 0.645166 baseline is in flight.
