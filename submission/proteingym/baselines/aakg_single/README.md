# aakg-single — a closed-form kernel-ridge predictor with nothing trained

The method, in one sentence: standardise each information block across an assay's variants, form candidate block subsets,
choose the ridge strength and the subset by position-split inner cross-validation inside the training fold, then average
the rank predictions of the five best-supported subsets. **No parameter is trained by gradient descent anywhere.**

On the ProteinGym supervised substitution panel (217 assays, official aggregation) it scores **0.663235** against
**0.657028** for Kermut recomputed on identical folds — a lead of +0.0062 with a 95% interval of [−0.0058, +0.0144], positive
in 82.8% of bootstrap resamples and winning 134 assays to 83.

**The interval includes zero.** The claim is a reproducible lead, not a demonstrated superiority, and any model card should
say so.

## Status of this directory

| item | state |
|---|---|
| `compute_fitness.py` | **written, compiles, not yet executed end to end** — it needs the frozen feature caches |
| `config_entry.json` | written |
| Dockerfile | **not written** |
| model card | **not written** |
| end-to-end run on the benchmark's own inputs | **not done** |

**Nothing here should be submitted until `compute_fitness.py` has been run against a real assay and its output compared to
the released per-assay scores.** The wrapper is a faithful transcription of the measured method, but transcription is not
verification.

## What it needs

The blocks are computed from frozen features, not from gradients, so they are supplied as cached tensors:

| argument | content |
|---|---|
| `--feature_dir` | per-assay `features.pt`: `features` (n, 10368), `positions`, `mutants`, `llr` |
| `--side_dir` | per-assay side tensor: `side` (n, 9), `wt`, `mut`, `mutants` |
| `--struct_dir` | per-assay `probability.pt`: `q` (residues, 20), `xyz` (residues, 3) |
| `--struct_reuse` | donor map, so 28 assays without their own asset use a wild-type-matched protein-mate's |
| `--pooled_dir` | per-assay npz with `mut` (n, 1280) |
| `--site2_dir` | per-assay npz with `emb` (n, 2560) |

Structural coverage is 210 of 217 assays: 182 own an asset, 28 reuse a protein-mate's, 7 fall back to the two-block kernel.
**This must be declared in any submission**, because it means the reported panel figure is a mixture of two configurations.

## What a submission still requires

1. **Run it.** One assay, one fold, compare against the released per-assay Spearman. Until that matches, this is code, not a
   result.
2. **The feature caches must either ship or be derivable inside the container.** They are multi-gigabyte; the alternative is
   computing ESM-C embeddings and the structure-conditioned distributions at fit time, which is a substantially larger
   engineering job than this wrapper.
3. **Dockerfile, offline execution, model card, licences.**
4. **A decision about the averaging**, because the benchmark's policy rejects "straight-forward ensembles" and this method
   averages the top five configurations. The honest framing is hyperparameter marginalisation — one estimator, one discrete
   hyperparameter, nothing trained — with the single-configuration result, 0.655548, disclosed beside it.
