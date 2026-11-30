# Making the method a legitimate submission rather than an ensemble

The question: ProteinGym's new policy says "straight-forward ensembles are not sufficient for inclusion", and our model
looks like one. What would it take to be a submission they would take, and what does AutoScientists do that we do not?

## What AutoScientists actually submitted

Their 0.700 is **also an ensemble** — this is the first thing to get right, because it changes what the bar is:

> "the discovered predictor is a **three-GP ensemble** that combines Kermut's structure kernel with **expanded
> zero-shot features**, **greedy diversity-based feature selection**, and **quantile warped targets**."

So the clause does not mean "no ensembles". It means "no *straight-forward* ensembles" — averaging existing predictors
without contributing information or machinery. Their four components are all contributions:

| component | what it is | is it ours? |
|---|---|---|
| expanded zero-shot features | new information the base model lacked | no, but we have unused feature sources |
| greedy diversity-based feature selection | a selection algorithm | **we have a sharper version — see below** |
| quantile warped targets | optimise the ranking objective, not regression | **not used anywhere in our pipeline** |
| rank-oriented model selection | pick by Spearman, not MSE | **our training has no validation-based selection at all** |

And their own ablation says where the gain sits:

> "The discovered **quantile warping and rank oriented model selection** improve variant ordering but not calibrated
> regression, as **MSE increases by 0.006**."

The improvement to the score is bought by optimising for the ranking metric directly, at a cost in calibrated
regression. That is precisely the phenomenon §3.6 of our paper measures from the evaluation side.

## Why our model reads as an ensemble, specifically

Two reasons, and the second is the fatal one:

1. The fusion is a fixed-weight average of four predictors, of which Kermut and AMK are already in the ProteinGym zoo.
2. **Our "new" expert X is 90% distilled toward `0.4·Kermut_z + 0.5·AMK_z`** — §4.2, α = 0.9. Expanding the fusion,

   ```
   0.4·Kermut + 0.4·AMK + 0.2·X   with   X ≈ 0.4·Kermut + 0.5·AMK
   ≈ 0.48·Kermut + 0.50·AMK
   ```

   The model is very nearly an equal average of two existing entries. Measured: `0.5·Kermut + 0.5·AMK` alone reaches
   0.6890 on 211 assays against the fusion's 0.6917 on 217.

Even a sympathetic reviewer would find that expansion. It has to be fixed before any submission.

## What a legitimate version looks like

A single model, no pool distillation, with three contributions of its own:

1. **Rank-warped targets.** Train on within-assay percentile ranks rather than z-scored values. Spearman is invariant
   to the transform, so this changes only the loss landscape. **Measured: l3 goes from 0.5027 to 0.5166, +0.014**, with
   no new features.
2. **Rank-oriented model selection.** Choose the stopping epoch by held-out Spearman rather than training loss. Not yet
   implemented; our training runs a fixed 30 epochs with no validation split.
3. **Unused feature sources.** The ±8 mean, ±4 standard deviation and assay context bought **+0.027** in
   `combo_nbhd_plus`. Per-residue structure bought **+0.007** in l3 over l2. Zero-shot predictor outputs are a further
   untouched source and are the largest of AutoScientists' components.

And one thing we have that they do not: **their feature selection criterion is diversity; ours can be measured marginal
value subject to a competence floor**, which is what §3 of the paper establishes and what §4.4 measures at +0.786. As a
selection rule it is sharper than a diversity proxy and it would be our contribution rather than a borrowed one.

## The arithmetic, honestly

Components measured so far, all on the site-embedding pipeline:

| step | solo (211 assays) |
|---|---:|
| base representation, plain target | 0.4620 |
| + unused local statistics and context | 0.4891 |
| + rank-warped target | ≈ 0.50 |
| + seed averaging | 0.5304 |
| + rank-oriented selection | not measured |
| **for comparison: Kermut** | **0.657** |

Seed averaging and rank warping are not additive in a simple way — the 0.5304 figure came from a different base — but
the scale is clear. **A standalone model built this way lands near 0.53–0.56, not near 0.657.**

## Why that gap is structural

Kermut is a composite-kernel Gaussian process over sequence and **structure** kernels, trained per assay. Our expert is
a small MLP over frozen ESM embeddings. The difference is not tuning; it is that the GP has access to a structural
similarity structure the MLP does not, and no amount of target warping or feature selection manufactures it.

Closing the gap means giving the standalone model the information Kermut has — structural kernels, MSA-derived
features — which is a modelling project, not a revision.

## Recommendation

**Do not submit the fusion.** It is an ensemble by construction and the expansion above proves it.

**If inclusion matters more than effort**, the sequence is: drop the pool distillation, add the rank-warped target and
rank-oriented selection, submit the encoder alone as a single model with its contribution stated as "a
mutant-minus-reference representation with neighbourhood pooling, selected for measured marginal value". The score
would be around 0.53–0.56, below Kermut, and the case would rest entirely on novelty of the representation.

**What I would argue instead**: the paper's contribution is the measurement framework, and no model submission is
needed to support it. The four contributions the policy asks for — new information, new machinery, honest ablation,
usable card — are not how this project's value is expressed, and chasing them would cost more than the paper gains.

## What is already done and reusable either way

- Rank-warped target implemented and measured (+0.014): `headroom/patch_rank_target.py`, `headroom/run_rank_sweep.sh`.
- Extra-feature variant implemented and measured (+0.027): `combo_nbhd_plus` construction.
- Both are documented with their numbers in `DECORR_EXPERT_ATTEMPT.md`.
