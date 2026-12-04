# What the method is, what it is not, and how to present it

## First, the correction

**The single model at 0.663151 is not the best number on this benchmark.** The comparison that matters:

| method | score | what it is |
|---|---:|---|
| **AutoScientists (2026)** | **0.700** | three-GP ensemble, quantile-warped targets, feature selection |
| **our released four-expert fusion** | **0.694** | Kermut + AMK + X + D at fixed weights |
| **this single model** | **0.663** | closed-form kernel ridge, nothing trained |
| Kermut (Groth et al. 2024) | 0.657 | composite-kernel GP, our recomputation on identical folds |

**The honest sentence is "above the published baseline, below the best published ensemble and below our own fusion."**
Anything stronger is the fourth over-claim this project would have had to withdraw, after "it is an average of two published
models", "the pool ceiling is 0.697", and "0.700 is the inclusion threshold".

That is not a limitation of the presentation. It is what makes the rest of this document possible.

## What the method's claim actually is

**A single predictor that trains nothing, built from residue-level sequence, evolutionary and structural information,
matches the best published single baseline and slightly exceeds it — and every component is justified by an ablation
rather than by a design choice.**

Three things make that claim worth making:

1. **Nothing is fitted.** No encoder is trained, no metric is learned, no weight is optimised. The method is: standardise
   per assay, build candidate similarity blocks, fit kernel ridge in closed form, choose the ridge strength and the block
   subset by inner cross-validation, average the rank predictions of the five best subsets.
2. **It exceeds a well-tuned GP that uses the same class of information.** Kermut uses a composite kernel with
   marginal-likelihood-fitted hyperparameters; this reaches parity-plus without fitting anything.
3. **Six attempts to learn something all failed and three decisions all worked**, which is a transferable finding about
   what a few hundred labels per fold can and cannot support.

## How to make it clean

### 1. A one-command reproduction

A single script that takes the released inputs and prints the panel number, the per-category and per-scheme breakdown, and
the bootstrap against Kermut. **Right now the number lives in a set of experiment scripts with parameters scattered across
them; that is not a deliverable.**

Must include, in the script's own output rather than in a side document:
- the panel size and which assays are on the structural fallback,
- the ridge strength and why,
- the seed and the inner-split protocol,
- the exact Kermut comparison (same folds, recomputed not quoted).

### 2. The ablation table with intervals, as the method section

Every clause of the method description must map to a row:

| clause | evidence |
|---|---|
| per-residue instead of pooled embeddings | +0.040 |
| structural block and neighbourhood | +0.0122 [+0.0044, +0.0127] |
| delete the two identity terms | +0.0130 |
| per-assay block selection | +0.0027 [+0.0003, +0.0050] |
| top-5 averaging over candidates | +0.0053 |
| reused structural assets for 28 assays | +0.0034 |
| pooled block as a candidate | +0.0001 |

**The last row belongs in the table even though it is negligible**, because a table where every row is large is a table
that was curated.

### 3. The failure record, in the paper

Six rows, all negative, all with the same interpretation:

| attempt | result |
|---|---:|
| learned low-rank metric (4 defects fixed) | −0.0016, 8 of 8 negative |
| embedding adapter | +0.00002 |
| block weights per fold | −0.0016 |
| block weights global | −0.0014 |
| cross-assay prior on 500k labels | −0.0013 to −0.0060 |
| spatial distance block | −0.0016 |

**This is not padding.** It is the argument that the design is what remains after the alternatives were excluded, and it is
what distinguishes the work from a hyperparameter search that happened to land well.

## How to tell it

### The one-sentence version

> At a few hundred labelled variants per assay there is enough signal to decide which components a model should use, and
> not enough to estimate what they should be — so we built a predictor that only decides, trains nothing, and matches the
> published baseline.

### The three-beat structure

**Beat 1 — the problem with learning here.** Six attempts, three of them with implementation defects that had to be fixed
before they could even be measured, and every one of them negative. The explanation is not that the ideas were wrong but
that the sample size does not support estimating anything.

**Beat 2 — the structure that survives.** Selection over estimation: which blocks, chosen per assay by inner
cross-validation; which ridge, likewise; then average over the plausible choices rather than committing to one. Plus the
deletion of two terms from the original formulation that cost 0.013.

**Beat 3 — what that buys.** Parity-plus against Kermut at 0.663 against 0.657, with the per-assay decomposition showing
134 wins to 83, two of three split schemes, three of five categories, and the entire remaining deficit localised in Activity
and in the contiguous split.

### What to lead with

**Not the score.** Lead with the finding: *what a few hundred labels per fold can and cannot support.* The score is the
evidence for it, not the point of it. A reader who disagrees with the framing will still accept the six negative results
and the ablation ladder; a reader told "we beat Kermut" will check the interval and stop.

### The two sentences that must not appear

- "We outperform Kermut." The interval straddles zero; the correct phrase is "ahead on the point estimate, reproducible
  across inner splits, positive in 83% of resamples".
- "Our single model is the best published result." It is 0.663 against 0.700, and our own fusion is 0.694.

## What is still missing for a submission

1. **The one-command reproduction** described above, run from a clean clone.
2. **A declared coverage statement**: 210 of 217 assays have a structural block, 28 of them via a structurally solved assay
   of the same protein at matching wild type, and the remaining 7 fall back to two blocks.
3. **The `evedesign` fit-then-score wrapper** if this is to be a ProteinGym submission rather than a paper result — the
   method needs to be callable as `fit(system, training data)` and score new variants, which is a packaging job on working
   code.
4. **A decision on whether the paper reports the single model or the fusion.** The fusion is 0.694 and the single model is
   0.663; they support different claims and the paper cannot lead with both.
