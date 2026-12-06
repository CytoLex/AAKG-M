# Contrastive learning: the one version of "learn a metric" that has not been tested, and the only one that fits

I was too quick to dismiss this last time. Contrastive learning is **not** the same as the two attempts that failed, and it
routes around the storage wall that just stopped the 6B run.

## Three things called "learning a metric", and only one is untested

| attempt | what it transfers | supervision | result |
|---|---|---|---|
| per-assay adapter (the context-conditioned transform) | a geometry, fitted **inside one assay** | a few thousand variants | **−0.0016**, negative in every configuration, worse with capacity |
| cross-assay linear probe | a **direction** | ~580,000 labelled variants | **0.307** alone against the kernel's 0.624, **−0.008** as a prior, worse when widened |
| **cross-assay contrastive projection** | **a geometry** | ~580,000 labelled variants | **not tested** |

**The distinction matters.** The probe transfers a *direction*: it says "fitness points this way", and when the per-assay
kernel already fits its own direction it has nothing to add. Contrastive learning transfers a *geometry*: it says "these two
variants are alike and those two are not", and then **the per-assay kernel fits its own direction in that geometry**.

The adapter did test a geometry — but from a few thousand within-assay samples, which is the regime §4.2 already records as
overfitting. **Contrastive learning is the same idea at cross-assay scale, and that combination has not been run.**

## Why it is also the only option that fits the constraint

The 6B features need **28 GB** and the extraction died at about 5.7 GB on a per-user quota. A contrastive projection changes
that arithmetic completely:

| artefact | size |
|---|---:|
| 6B features, nine blocks | 28 GB |
| projected features, 256 dimensions | 0.6 GB |
| **the projection matrix itself** | **10.6 MB** |

**Ten megabytes of checkpoint instead of 28 gigabytes of features**, and the projected features are cheap enough to compute on
the fly during evaluation if even 0.6 GB is tight.

## The design

**Supervision.** Within each training assay, normalise the DMS scores, then treat pairs whose normalised fitness differs by less
than a threshold as positives and the rest as negatives — or regress the cosine directly on the fitness difference, which is
smoother and uses every pair rather than a thresholded subset. Available pairs are abundant: 217 assays of a few thousand
variants each, and pairs are quadratic within an assay.

**Architecture.** A projection from the frozen ESM-C per-residue representation at the mutated site — 10,368 dimensions — down
to 256, with a small nonlinearity. **Frozen backbone, trained projection.** That is the whole model, 2.6 million parameters,
and it trains on one GPU in well under an hour.

**What the kernel then sees.** The same per-assay kernel ridge, the same side block, the same mean arm, the same recipe — with
the main block replaced by the projected 256-dimension view. Nothing else changes, so the comparison isolates the geometry.

## What must be true for the result to mean anything

1. **The projection is trained only on other assays.** The target assay's fold is never seen, in any form, at any point —
   including as a pair partner. This campaign has already found one leakage path of exactly this shape.
2. **The per-assay ridge is re-selected**, since the block width changes.
3. **The comparison is against the current model at its own best settings**, recomputed on the same folds.
4. **The projection is trained once, not per target assay.** If it has to be refitted per held-out assay, the cost multiplies
   by 217 and the leakage surface with it.

## The expectation, stated before the run

**Low but not zero.** The campaign's record on learned components is −0.0016, and the cross-assay channel measured weak and
low-rank. Against that: the geometry has never been learned at cross-assay scale, the projection is the only version whose
output the per-assay kernel can still fit a direction into, and it is cheap.

**The honest prior is that it probably does not help.** But it is the last untested idea in the "learn something on top"
family, it costs an hour and ten megabytes, and unlike the 6B run it will actually produce an answer in this environment.

## The decision this presents, plainly

**The 6B route is blocked on storage and needs a resource decision** — compute features on the fly, store fewer blocks, or ask
for quota. That decision is not mine to make and it may take time.

**The contrastive projection needs none of it.** One GPU-hour, ten megabytes, and the same evaluation harness that is already
written. **If the goal is to learn something about this model before the storage question is settled, this is the experiment to
run.**
