# Making it clean, and telling it straight

## The comparison that matters, stated precisely

| method | score | is it an ensemble? |
|---|---:|---|
| AutoScientists (2026) | 0.700 | **yes** — three GP models with different kernels, trained separately, combined |
| our released fusion | 0.694 | **yes** — `0.4·Kermut + 0.4·AMK + 0.2·X` at fixed weights |
| **this method** | **0.663** | **no** — one kernel-ridge estimator, no trained parameters |
| **this method, single configuration** | **0.6555** | **no** — the same estimator at one selected configuration |
| Kermut (2024) | 0.657 | no |

**The official policy says "straight-forward ensembles are not sufficient for inclusion."** Under that rule the two methods
ahead are ineligible as contributions, and among non-ensemble methods this one is the highest. **That is the defensible
version of the claim, and it depends on one question that has to be answered rather than assumed: does averaging the top
five configurations make this an ensemble too?**

## Answering the ensemble question honestly

**The case that it does not:**

1. **Nothing is trained.** There is no parameter anywhere in the method. Every candidate is a closed-form kernel-ridge fit.
2. **The candidates are not different models.** They are the same estimator evaluated at different settings of one discrete
   hyperparameter — which similarity blocks to include. Eleven settings, five averaged.
3. **This is hyperparameter marginalisation.** Averaging predictions over the top five of a hyperparameter grid is standard
   practice, and nobody would call averaging over five ridge strengths an ensemble. The blocks are the same kind of choice.
4. **The reason it exists is the opposite of ensembling.** An ensemble combines diverse information sources to reduce
   variance. This averages over *its own uncertainty about how much model the assay supports*, and it exists precisely
   because the inner cross-validation that makes that choice is noisy at a few hundred variants per assay.

**The case that it could be seen as one:** five predictions are averaged, and a reader applying the rule mechanically could
say so.

**The honest resolution is disclosure, not argument.** Report both numbers:

| configuration | score | vs Kermut | P(>0) |
|---|---:|---:|---:|
| **single configuration** | **0.655548** | −0.001480 | 0.322 |
| **top-5 hyperparameter marginalisation** | **0.663185** | **+0.006157** | **0.825** |

**A method that reports both is not hiding an ensemble behind a single number.** A method that reported only 0.663 would be.

## What makes it solid: five things, in order

### 1. One command that reproduces the number

The number currently lives in experiment scripts whose parameters are spread across them. A reader must be able to run one
command from a clean clone and see the panel score, the coverage, the ridge strength, the seed, and the bootstrap against
Kermut — with Kermut recomputed on the same folds rather than quoted.

Until that exists, 0.663 is a result from a working session, not a result.

### 2. The ablation table with intervals, including the negligible row

| clause | evidence |
|---|---:|
| per-residue instead of pooled embeddings | +0.040 |
| structural block with neighbourhood | +0.0122 [+0.0044, +0.0127] |
| delete the two identity terms | +0.0130 |
| per-assay block selection | +0.0027 [+0.0003, +0.0050] |
| top-5 hyperparameter marginalisation | +0.0053 |
| reused structural assets for 28 assays | +0.0034 |
| pooled representation added as a candidate | **+0.0001** |

The last row stays in because a table where every row is large is a table that was curated.

### 3. The failure record as part of the argument

| attempt | result |
|---|---:|
| learned low-rank metric, four defects fixed | −0.0016, 8 of 8 negative |
| embedding adapter | +0.00002 |
| block weights, per fold | −0.0016 |
| block weights, global | −0.0014 |
| cross-assay prior on 500,000 labels | −0.0013 to −0.0060 |
| spatial distance block | −0.0016 |

Six attempts to estimate something, six failures. Three decisions to select, average and reuse, three successes. **That
contrast is the paper's actual contribution** — it is what a reader learns that transfers.

### 4. The coverage and fallback statement

210 of 217 assays carry a structural block; 28 of those come from a structurally solved assay of the same protein at
matching wild type; the remaining 7 fall back to two blocks. State it in the method section, not a footnote.

### 5. The two numbers, always together

0.663185 with marginalisation, 0.655548 without. Any presentation that shows one without the other is the thing this
project has had to correct four times.

## How to tell it

**One sentence:**

> At a few hundred labelled variants per assay there is enough signal to decide which components a model should use and
> not enough to estimate what they should be, so we built a predictor that only decides, trains nothing, and is the
> strongest non-ensemble result on the benchmark.

**The three beats:**

1. **What fails here.** Six attempts to estimate a component, each with its explanation. Not "the ideas were wrong" but
   "this sample size does not support estimation" — and the demonstrated version of that is that a *coarser* operation on
   the same data succeeds where the fine one fails.
2. **What that leaves.** Selection over estimation: which ridge, which blocks, per assay by inner cross-validation, then
   marginalise over the top five rather than committing to a noisy argmax. Plus deleting two terms from the original
   formulation that cost 0.013.
3. **What it buys.** 0.663 against 0.657 for Kermut, winning 134 assays to 83, two of three split schemes, three of five
   categories, entire remaining deficit in Activity and in the contiguous split — the two places a per-residue description
   should be weakest.

**Lead with the finding, not the score.** A reader told "we are first" checks the interval and the ensemble question and
stops. A reader told "here is what a few hundred labels per fold can support" reads the six negative results, sees the
ladder, and accepts the score as its consequence.

## The sentences that cannot appear

- **"We are first on ProteinGym."** The condition — ensembles excluded — must be stated in the same sentence, and the
  averaging question must be disclosed in the same section.
- **"We outperform Kermut."** The interval straddles zero. The accurate phrase is "ahead by 0.006, positive in 83% of
  resamples, reproducible across inner splits".
- **Any single number without its pair.**
