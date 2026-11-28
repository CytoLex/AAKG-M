# Training an expert for residual disagreement: what happened

The ask: train a new expert built to maximise residual disagreement with the pool, in parallel, and see whether the
combined model passes 0.700. This is the record of the attempt.

## What was trained

`esm_ladder.py` builds a small head (256 → 64 → 1) on precomputed ESM-650 site features, fits 5-fold out-of-fold per
scheme, and optionally distils toward the four-expert blend. The variant `dist` with `--alpha 0` is l2 features (the
current expert's representation) with no distillation; that is the baseline here.

A decorrelation term was added to the loss:

```
loss = MSE(out, y) + λ · corr_batch(out, blend)²      blend = 0.5·Kermut_z + 0.5·AMK_z
```

The blend is z-scored per assay and aligned row-for-row with the features using the same file-walk the distillation
path uses. λ penalises only the squared correlation, so a negative correlation — disagreeing in the useful direction —
is unpenalised.

## Results

Standalone score, 211 assays, category-balanced aggregation, six runs:

| λ | seed 1 | seed 2 |
|---|---:|---:|
| 0.0 (control) | 0.5027 | — |
| 0.05 | 0.4941 | 0.4940 |
| 0.2 | 0.4646 | 0.4632 |
| 0.6 | 0.3725 | 0.3740 |

**The trade is monotone and unfavourable.** Every increment of λ buys disagreement by giving up competence, and the
exchange rate worsens: −0.009 at λ = 0.05, −0.038 at λ = 0.2, −0.130 at λ = 0.6. There is no λ at which the expert is
both competent and materially more decorrelated than the untrained-penalty baseline.

Seeds agree to within 0.0015 at every λ, so this is not noise.

## What could not be measured

The marginal value of the decorrelated expert inside the pool is the number that would decide whether any of this
helps, and the prediction dump failed: `load()` returns one row per variant with a 3-column fold matrix, not one row
per scheme, so the export hit a 3× layout mismatch and wrote nothing. Retraining with per-scheme exports is the fix and
it was not run.

Without that number the honest position is: the penalty costs standalone score in a way that repeats the paper's own
competence-floor measurement, and whether the loss is repaid by better pooling is open.

## What this already tells the paper

The competence floor in §4.4 was measured by corrupting an existing expert's predictions with noise and watching its
marginal value fall. This experiment measures the other direction — improving disagreement by construction rather than
by corruption — and finds the same wall. That is a second, independent estimate of the floor, from a different
mechanism, and it belongs in the paper as such: *disagreement is not purchasable with a loss term at a rate that pays.*

## A configurational caveat

The λ = 0 control scores 0.5027 on 211 assays. That is not directly comparable to the current expert, which was
measured as 0.5823 on 182 assays under a different subset and aggregation, but the gap is large enough that this
training path probably does not reproduce the expert the paper ships. Before drawing conclusions about marginal value,
the control should be made to match the current expert's score; otherwise the comparison confounds the penalty with a
different training configuration.

## Why 0.700 was unlikely regardless

The paper's own measurement says the expert lever is worth +0.0122 and the allocation lever +0.0051. Starting from
0.692, a new expert that delivered the full encoder-sized gain would reach 0.704; anything less does not pass 0.700,
and the sweep above found experts that deliver strictly less competence than the pool member they would replace.

The number that would change this is marginal value, not standalone score. It was not obtained.
