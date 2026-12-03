# Draft: the single-model method section

Rewritten after the same-fold paired comparison against Kermut. **The external anchor leads; the ablations follow.** Every
figure is traceable to `OFFICIAL_EVAL_CONFIRMED.md`, `SINGLE_MODEL_HPO_RESULT.md`, `AMK_PANEL_BASELINES.md` and the paired
analysis in this section.

---

**What was asked.** The published leader on this benchmark is a composite-kernel Gaussian process, Kermut, scoring
0.657 on 216 assays when recomputed from its released out-of-fold predictions on the same folds we evaluate on. We asked
whether a predictor built from **different information** can reach the same measured performance, holding the closed-form
fit fixed.

**The predictor.** A kernel-ridge regressor over three information blocks:

- a **per-residue** protein-language-model embedding — 10,368 dimensions per variant from a frozen ESM-C backbone, rather
  than a single mean-pooled vector per variant;
- a **nine-dimensional evolutionary profile** — one log-likelihood ratio plus eight MSA statistics from a Henikoff
  profile over four window sizes;
- a **structural environment block** together with sequence-neighbourhood features.

The kernel is a sum of squared-exponential blocks, each with length scale proportional to that block's width, divided by
the number of active terms. The prior mean is a linear function of the log-likelihood ratio, fitted by least squares on the
training rows. The posterior mean is one Cholesky solve, and nothing is trained by gradient descent.

**Result: measured parity, not a new best.**

| model | score | difference from Kermut | 95% CI | P(>0) |
|---|---:|---:|---|---:|
| Kermut (published leader, same folds) | 0.657028 | — | — | — |
| **this method** | **0.651772** | **−0.005257** | **[−0.020811, +0.005736]** | 0.156 |
| two blocks only (no structure or neighbourhood) | 0.642200 | −0.014828 | [−0.028796, −0.004578] | 0.001 |

**The interval for the full model crosses zero; the interval for the two-block variant does not.** So the honest statement
is that the model built from per-residue sequence, evolutionary profiles and structural environment is **indistinguishable
from the published leader at this measurement resolution**, while the same model without the structural and neighbourhood
blocks is **significantly worse**. The structural block is what carries the model to parity.

## What the ablations explain about how that was reached

Each is measured with the official aggregation on the same folds; none involved training.

| component | delta | note |
|---|---:|---|
| **per-residue** embeddings instead of sequence-pooled | **+0.040** | official script: 0.639 vs 0.599 |
| **structural environment + sequence neighbourhood** | **+0.0069** | interval excludes zero; this is what reaches parity |
| deleting the two amino-acid identity terms | **+0.013 to +0.016** | official: 0.639 vs 0.623 |
| ridge strength 0.3 instead of 0.1 | +0.003 | official: 0.642 vs 0.639 |
| learning a context-conditioned metric | **−0.0016** | negative result, see below |

The largest single term is the representation: per-residue embeddings carry more than any learned component, any
mechanism, and more than the structural block. The smallest is the learned metric.

## What we did not claim, and why

**We do not claim to beat Kermut.** The point estimate is below it and the interval includes zero, so the data support
parity and nothing more. A claim of superiority would require a difference whose interval excludes zero, and this one does
not.

**We do not claim the two-block variant is competitive.** It is significantly worse (−0.0148, interval entirely negative),
and reporting that is what makes the parity of the full model meaningful rather than coincidental.

**We do not claim a new kernel.** The construction — composite squared-exponential blocks plus a prior mean, fitted by
ridge — is the family Kermut belongs to.

**What we do claim** is stated by the evidence and nothing more: a predictor built from residue-level sequence,
evolutionary profiles and structural context reaches the measured performance of the published composite-kernel GP, and
the contribution of each block to that is quantified above.

## The negative result, reported as one

Keeping the closed-form fit, we tried to make the metric itself learnable: a low-rank, context-conditioned transform of
the mutation representation, initialised at zero so the model starts exactly at the static kernel. At the design's implied
amplitude the transform moves the prediction by a fraction of a percent and the metric not at all; sweeping the amplitude
raises the score by at most **+0.0016**, positive in all four shards, and degrades when set too high.

**+0.0016 against +0.040 for the representation choice and +0.0069 for the structural block.** In this model the
information is in what the kernel is allowed to see, not in how it is adapted.

---

## Notes for insertion

1. **Lead with the parity result.** The comparison against a published system on the same folds is the only external
   anchor this work has, and it is the first thing a reviewer needs.
2. **Do not describe the earlier two-block variant as competitive.** It is significantly worse; saying so is what makes
   the full model's parity credible.
3. **Do not call the model a structure kernel.** It has three blocks of which one is structural; the others are a
   language-model embedding and an evolutionary profile. Earlier drafts that called the whole model structural were
   wrong, including `data/README.md`.
4. **The 0.642 / 0.6518 are single-model numbers, not the fused predictor's 0.692.** Different models. If this
   configuration replaces the AMK column in the fusion, the fusion must be re-run before both are quoted together.
5. **Two measurement caveats** from `SINGLE_MODEL_HPO_STATE.md`: the ridge grid was powers of ten in every run before this
   one, so earlier absolute numbers may be under-tuned by about 0.003; and the pooled-block question is settled
   (it hurts) but was confounded in the first sweep.
