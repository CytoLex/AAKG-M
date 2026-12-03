# Can more supervision be extracted? No — and the reason is the most useful finding in this work

The question was how to use supervised information more fully so as to pass Kermut. The inventory said there was a great
deal to use: every fold fits one assay with its own 1,340-odd labels while the panel holds **696,311 labelled variants across
217 assays**. Roughly 99.8% of the available supervision is discarded for any given prediction.

That was tested directly rather than assumed, and it does not help.

## The test

Four assay-disjoint groups. For each held-out group, a ridge model is fit on every variant of the other three groups — 154
to 167 assays, some 500,000 labelled variants — using a fixed random projection of the per-site block (512 dims) plus the
side and structural blocks, with per-assay standardised targets so assays are commensurable. The resulting score enters the
per-assay kernel as a block, as its mean arm, or both. The per-assay kernel and solve are untouched, so the comparison
isolates the prior.

| configuration | score (217 assays) |
|---|---:|
| **base (no cross-assay prior)** | **0.648630** |
| + prior as a block | 0.647238 |
| + prior as both | 0.647328 |
| + prior as the mean arm | 0.642595 |

**Every form is worse.** Half a million labels from other assays, and the effect ranges from −0.0013 to −0.0060.

## Why, and why that is the interesting part

The prior has to learn a mapping from (per-site language-model embedding, evolutionary profile, structural environment) to
a standardised fitness score that holds **across assays**. The measurements say that mapping is not shared. What predicts
fitness well in one DMS does not predict it well in another, and averaging over 160 of them produces something too weak to
beat the assay's own few hundred labels.

This is not an isolated result. It is the same finding as every other experiment in this work, seen from the fourth side:

| experiment | what it assumed | result |
|---|---|---|
| learned metric, per fold | a shared geometry, estimable locally | −0.0016 |
| block weights, per fold | shared weights, estimable locally | −0.0016 |
| block weights, global | shared weights, estimable globally | −0.0014 |
| **pooled supervised prior** | **a shared feature-to-fitness mapping across assays** | **−0.0013 to −0.0060** |
| **per-assay block selection** | **nothing shared; each assay decides for itself** | **+0.0027, established** |

**Four attempts that assumed something is shared failed. The one that assumed nothing is shared worked.** That is a
coherent and, I think, the correct reading: **the assays are heterogeneous enough that the only transferable quantity is a
coarse structural decision — which blocks to use — not a mapping, a metric, or a weight.**

## So what does "use supervision fully" actually reduce to

**The supervision is already used at the right granularity**, in three places:

1. **The solve.** Every training label enters the closed-form fit. This is what Kermut does too.
2. **The ridge strength**, selected per fold by inner cross-validation. Worth +0.0027 to the baseline when the grid
   actually contains the optimum.
3. **The block selection**, per assay by inner cross-validation. **+0.0027, established, the only positive result in this
   work.**

Nothing is left over. The labels that look wasted are not usable for this assay because they describe other assays, and the
evidence that they do not transfer is now direct rather than inferred.

## What could still change this

Two things, neither cheap:

- **A far stronger pooled model.** This one is a linear ridge on a random projection. A nonlinear, per-assay-conditioned
  model trained on the same half-million labels might extract a mapping a linear one cannot. The encoder `X` is a step in
  that direction and contributed +0.0105 as an expert, so the ceiling is not obviously zero — but the simplest version
  fails outright.
- **Explicit assay-similarity weighting.** Instead of one prior for all held-out assays, weight the donor assays by
  similarity to the target. The 55 assays that share a protein with another are the natural test: if cross-assay transfer
  works anywhere it works there, and that is a clean falsification.

## The honest bottom line

**I do not think there is a supervision-side lever left that reaches Kermut.** The best configuration stands at 0.6543
against 0.6570, an interval that includes zero, and the four attempts to turn unused labels or unused learning capacity
into score have all come back negative while the one that asked the assay to decide for itself came back positive.

If the goal is to pass Kermut rather than to match it, the evidence now points at information the benchmark does not
currently supply — structures for the 35 assays that lack them, or activity-specific data — and not at anything this model
is failing to do with the labels it already has.
