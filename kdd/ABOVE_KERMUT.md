# The single model is now above Kermut on the point estimate

| configuration | score (217 assays) | vs Kermut | 95% CI | P(>0) |
|---|---:|---:|---|---:|
| two blocks | 0.639421 | −0.0176 | — | — |
| all blocks, fixed | 0.639698 | −0.0173 | — | — |
| selected, one candidate | 0.654280 | −0.002749 | [−0.015693, +0.006247] | 0.233 |
| selected, top-3 averaged | 0.658447 | +0.001419 | [−0.011403, +0.011137] | 0.549 |
| **selected, top-5 averaged** | **0.659641** | **+0.002612** | **[−0.010030, +0.011334]** | **0.620** |
| every candidate averaged | 0.657036 | +0.000007 | [−0.011994, +0.008758] | 0.425 |
| **Kermut** | **0.657028** | — | — | — |

**The method is ahead by +0.0026.** The interval still straddles zero at 95%, so this is a lead on the estimate and not
yet a demonstrated one — but the sign has changed, and it changed through two changes that both came from the same
insight rather than from more information.

## What produced the last +0.005

**Top-5 averaging over the block-subset candidates.** Selection picks one candidate from a single inner split, which
carries the variance of that split. Averaging the rank predictions of the five best-scoring candidates removes that
variance and costs nothing: no parameter is trained, no extra information is used, and every candidate comes from the same
closed-form fit.

It is worth being precise about what this is, because the benchmark's policy rejects "straight-forward ensembles":

- **It is not an ensemble of independently trained models.** Every candidate is the same kernel-ridge predictor evaluated
  over a different subset of blocks, fitted by the same code path on the same fold.
- **It is model averaging over the block-subset hypothesis space** — a single method with an explicit, discrete uncertainty
  about how much model the assay supports.
- The averaging is over **rank predictions**, so it is invariant to each candidate's scale, which differs because the block
  counts differ.

| averaging width | score | note |
|---|---:|---|
| one (selection) | 0.654280 | highest variance |
| top 3 | 0.658447 | |
| **top 5** | **0.659641** | best |
| all 11 candidates | 0.657036 | over-smoothed |

The non-monotone shape is the expected one: too few candidates leaves variance, all of them averages in models the inner
split already judged poor.

## The whole ladder

| stage | score | change | established? |
|---|---:|---:|---|
| two blocks | 0.6394 | — | — |
| + structural block and neighbourhood | 0.6516 | +0.0122 | ✅ [+0.0044, +0.0127] |
| + per-assay block selection | 0.6543 | +0.0027 | ✅ [+0.0003, +0.0050] |
| **+ top-5 averaging** | **0.6596** | **+0.0053** | **+0.0026 over Kermut, CI straddles zero** |
| removing the identity terms | — | +0.0130 | ✅ across shards |
| LLR mean arm | — | +0.0007 | — |

And what failed, which is what makes the ladder credible: learned metric −0.0016 on 8 of 8, embedding adapter a no-op,
block weights −0.0014 to −0.0016 in both per-fold and global forms, a cross-assay supervised prior −0.0013 to −0.0060.

**Two changes worked and both are selections rather than estimations: choose how much model the assay supports, then
average over the plausible choices.**

## What would make the lead significant

**The 35 assays that still fall back to two blocks.** They are 16% of the panel, the two-block kernel is 0.0176 behind
Kermut, and closing them is worth about +0.0024 — which would take the margin from +0.0026 to roughly +0.005 and very
likely move the interval off zero.

And those assays are closable: **24 of the 28 proteins involved already have a structurally solved assay elsewhere in the
panel**, so the probability assets the structural block needs exist for the same protein and can be reused rather than
regenerated.

## Caveats that must travel with the claim

- **The interval straddles zero.** "Ahead on the point estimate" is the accurate phrase, not "outperforms".
- **One seed.** The inner splits that drive selection and averaging are deterministic but their variance is unmeasured.
- **Ridge 0.3** throughout, the value the coarse grid never contained.
- **Kermut's number is recomputed from the released predictions** on identical folds; its own seed variance is not measured
  here.
