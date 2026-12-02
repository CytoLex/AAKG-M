# Learning the metric: four defects fixed, then a clean negative result

The learned-metric direction is now tested properly rather than sitting at a floor. It loses.

## The four defects, in the order they were found

Each one made the previous measurement meaningless, and every one is worth recording because each produced a
plausible-looking number:

| # | defect | what it produced |
|---|---|---|
| 1 | the projection was a dense 10368 x 10368 matmul (`B` rank → out_dim times a square `P`) | −0.0026 that was noise, and a run that never finished |
| 2 | metric parameterised as `I + U Uᵀ`, whose gradient at `U = 0` is exactly zero | `|U| = 0.0000e+00` at every epoch — an exact saddle |
| 3 | probe term and base term normalised by different dimensions | coefficients of 0.14 changed the score by 5e-7 |
| 4 | unconstrained coefficients | negative `a` made the distance non-Euclidean, so Cholesky failed |

Fixed in turn by: writing the projection low-rank; parameterising the metric **linearly** in coefficients on fixed unit
probes (`d = ‖x−y‖²/d + Σ a_k (Δu_k)²/r`), whose gradient at zero is non-zero — verified numerically at 135/82/69/126 before
launching; normalising both terms by their own dimension, measured at parity (1.79 vs 1.75, ratio 0.98); and constraining
`a = softplus(b) ≥ 0` so the Gram matrix stays positive-definite.

## The result

215 assays, four shards, 217-assay panel, zero-initialised onto the exact baseline:

| shard | n | baseline | position split, Spearman | random split, Huber |
|---|---:|---:|---:|---:|
| 0 | 55 | 0.638039 | 0.636663 | 0.635364 |
| 55 | 55 | 0.591327 | 0.590090 | 0.588457 |
| 110 | 55 | 0.679181 | 0.677369 | 0.678138 |
| 165 | 52 | 0.653461 | 0.651403 | 0.651301 |
| **mean** | | **0.640502** | 0.638881 | 0.638315 |
| **difference** | | | **−0.0016** | **−0.0022** |

**All eight configurations are below the baseline. None is above it.**

The learned coefficients are substantial — median `sum(a)` ≈ 0.6 — so the metric really moves; at parity scaling that is a
perturbation of the same order as the base distance. This is not under-training and not a units artefact.

## What it means

**Learning a low-rank metric on the per-site block, trained on inner support/query tasks and applied through the same
closed-form fit, makes prediction slightly worse.** The identity metric is at or above the best point this parameterisation
reaches.

That is a real result, and it is the one the review asked for: the proposal's central idea was that the useful thing to
learn is *which mutations should be treated as similar*. On this evidence, in this feature space, with this training signal,
learning it costs more than it gains.

## Why it plausibly fails, now that the confounds are removed

- **The inner signal is a proxy.** The adapter is trained to minimise inner query error (or inner rank correlation) and
  evaluated on outer rank correlation. The paper's own measurements show the two come apart, and here they do.
- **The identity metric may already be near-optimal.** The Gaussian kernel with length scale equal to the block dimension
  is a reasonable default for standardised features, and a 16-probe perturbation may be too blunt an instrument to improve it.
- **The training set is small.** A few hundred variants per fold, split again for the inner task, is little data for
  learning a geometry.
- **There is nothing structural to condition on.** The context vector is the evolutionary side block, substitution
  identity, LLR and position. Even in the best case this could only learn an assay-agnostic, structure-blind metric.

## Where this leaves the project

| finding | size | status |
|---|---:|---|
| per-site block over mean-pooled, same kernel | **+0.0397** | positive, replicated across shards |
| removing the two identity terms | **+0.0130** | positive, replicated |
| LLR mean arm over a constant | +0.0007 | neutral |
| structure-conditioned adapter (embedding perturbation) | +0.00002 | no-op at the floor |
| in-kernel learned metric, after four defects fixed | **−0.0016 / −0.0022** | **negative, 8/8** |

**The method's contribution is exactly one measured thing: residue-level resolution in the sequence block, worth about
0.04 over mean pooling in an otherwise identical kernel.** Everything else that was tried — identity terms, the LLR mean
arm, an embedding adapter, a learned metric — is neutral or negative.

That is a narrow claim, but every part of it is now measured on the same panel with the same protocol, and the negatives
are as informative as the positive: they say the difference from Kermut is in the feature resolution, not in the model.
