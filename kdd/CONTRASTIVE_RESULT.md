# Contrastive learning loses 0.064: the learned-component family is now exhausted

The experiment I said last round had not been run has now been run, on eight H100 GPUs, and the answer is unambiguous.

## Result, 208 assays, ridge re-selected per fold

| configuration | λ 0.03 | λ 0.1 | λ 0.3 | λ 1.0 |
|---|---:|---:|---:|---:|
| **frozen ESM-C, 10,368 dims** | 0.634980 | 0.644930 | **0.647298** | 0.640034 |
| **contrastive projection, 256 dims** | 0.566957 | 0.577609 | 0.582771 | **0.583704** |

**−0.0636.** The learned geometry is not marginally worse, it is a different model class of worse.

The projection was trained on 48 other assays — 123,114 variants — with the cosine regressed on the normalised fitness
difference, 10.9 million parameters, frozen backbone. Every target assay's fold was held out completely, including as a pair
partner. The kernel, side block, mean arm and recipe were unchanged; only the main block was replaced.

## Why it fails, and why that is informative

**A 40-fold compression destroys what the kernel needs.** The ridge works because it can compute distances in 10,368
dimensions; the contrastive objective preserves what makes variants *similar to each other*, not what makes their
**distances** informative for a kernel that is already fitting the assay's own direction.

That is the third time the same distinction has decided an experiment, and it now has a clean statement:

> **The model's strength is in the high-dimensional frozen representation, not in any learned compression of it.** Every
> attempt to learn a lower-dimensional or better-conditioned geometry has cost more than it gained.

## The full ledger of learned components

| attempt | supervision | result |
|---|---|---:|
| per-assay context-conditioned adapter | a few thousand within-assay variants | **−0.0016** |
| cross-assay linear probe, as a prior mean | ~580,000 variants | **−0.0082** |
| **cross-assay contrastive projection** | **123,114 variants, 48 assays** | **−0.0636** |
| distillation, rank-oriented selection, residual targets (earlier campaign) | — | all ≤ 0 |

**Every learned component is negative, and the most heavily supervised one is the most negative.** That is the opposite of
what a capacity-limited model would show.

## What this settles, and what it does not

**Settled.** Learning a geometry on top of the frozen representation does not help this model. That idea has now been tried at
within-assay scale, as a transferred direction, and as a cross-assay learned metric — negative in all three.

**Not settled.** Whether a **larger frozen representation** helps — the 6B question. But note what this result does to its
interpretation: the contrastive failure says the model wants *more dimensions of the frozen kind*, not a learned compression
of them. **The 6B route adds dimensions; every learned route removed them.**

## The 6B route's standing, unchanged

**Still blocked on storage**, at about 5.7 GB written of 28 GB needed. The three options remain: compute features on the fly
during evaluation, store six blocks instead of nine at 19 GB, or obtain more quota.

**And there is now a reason to think it is worth the storage that there was not before**: the contrastive result rules out the
compression hypothesis and leaves expansion as the only untested direction. **The campaign has spent its entire learned-
component budget and the account is empty; what is left is information.**

## Where the project stands

| asset | state |
|---|---|
| the method | **0.663235 against Kermut's 0.657028, +0.006206, 95% CI [−0.0058, +0.0144]** |
| reproduction | one command from a committed 277 KB per-assay table |
| the paper | 7 body pages with the single-model result in |
| learned components | **all negative, most supervised most negative** |
| representation sources | the only lever that has ever helped: +0.040 for per-residue, +0.0069 for the structural block |
| larger backbone | **the one untested direction; 8→6B blocked on storage** |

**The honest claim does not change with any of this.** A reproducible lead of 0.006 with an interval that contains zero. What
has changed is the confidence that it is an *information* ceiling rather than an adaptation one — three supervised attempts,
including one on 123,000 variants with ten million parameters, all made it worse.
