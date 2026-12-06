# aakg-single — model card

## What it is

A kernel-ridge regressor over protein mutation effects that **trains nothing**. Four similarity blocks — per-residue
language-model embeddings, an evolutionary log-likelihood and MSA profile, a structure-conditioned per-residue distribution with
its local neighbourhood, and a second per-residue representation — summed into one kernel, solved in closed form. Two decisions
are made per assay-fold by inner cross-validation: the ridge strength, and which optional blocks to include. The prediction
averages the rank predictions of the five best-supported subsets over three inner-split seeds.

**No parameter is learned by gradient descent.** The only fitted quantities are the closed-form kernel-ridge coefficients and one
scalar for the prior mean.

## Scores, with the intervals that bound them

| | score | against Kermut on identical folds |
|---|---:|---:|
| **the reported configuration** | **0.663235** | **+0.006206**, 95% CI [−0.0058, +0.0144], 82.8% of resamples positive |
| **single configuration, no averaging** | **0.655548** | **−0.001480** |
| Kermut | 0.657028 | — |

217 assays, official aggregation (mean over split schemes per assay, then within UniProt and category, then over the five
categories). **Both rows are reported because the lead depends on the averaging**, and a model card that carried only the first
would be hiding the second.

**The interval includes zero.** This is a reproducible lead, not a demonstrated improvement over the published baseline.

## Coverage, declared

**210 of 217 assays carry the structural block.** 182 have their own structural asset; **28 reuse a structurally solved assay of
the same protein at matching wild type**; **7 fall back to the two-block kernel.** The reported panel figure is therefore a
mixture of two configurations.

## The averaging, and why it is not an ensemble

The reported prediction averages the top five candidate configurations. **This is hyperparameter marginalisation over one
discrete choice — which blocks to include — not an ensemble of trained models**: every candidate is the same closed-form
estimator, nothing is trained, and the averaging exists to hedge the inner cross-validation's own noise at this sample size. The
single-configuration figure is given above so a reader can see the difference.

## Deployment profile

| top of the list | recall | lift over random |
|---|---:|---:|
| top 1% | 0.1204 | 12.04x |
| **top 5%** | **0.2548** | **5.10x** |
| top 10% | 0.3555 | 3.56x |

**By category at the top 5%: stability 7.50x, binding 5.25x, expression 4.24x, organismal fitness 4.18x, activity 3.36x.** The
aggregate score averages that spread into one number and reports neither end.

## What it needs at inference

| input | size | source |
|---|---|---|
| ESM-C weights | ~1–2 GB | shipped |
| ESM-C inference code | 19 MB | shipped |
| side block (LLR + MSA) | 52 MB for the panel | shipped, or computed |
| structural distributions | 12 MB for the panel | shipped, or computed |

**The 48 GB per-residue cache is not shipped; the embeddings are computed from the weights.** This costs GPU hours per assay and
is the reason the submission is a different artefact from the experiments reported in the paper.

## What is not yet true

- **The wrapper does not compute its own per-residue features.** It reads the cache. Until it runs ESM-C itself, this is not a
  self-contained model.
- **It has been run on three assays only**, and reproduces the released values to −0.0003, +0.0078 and +0.0102.
- **The score a container-restricted method reaches is unmeasured.** Two of the four blocks come from a backbone that is not
  ESM-C; if the container only runs ESM-C, those blocks are unavailable and the score will differ from 0.663235.
- **No Dockerfile, no offline check.**

## Intended use and limits

For ranking candidate substitutions in a supervised protein-fitness assay with a few hundred to a few thousand labelled
variants. **It is weakest where the training set does not contain neighbouring positions** (contiguous split, −0.013 against
Kermut) and **on activity assays** (3.36x lift against 7.50x on stability). It is not a zero-shot predictor: it requires labelled
variants from the assay being predicted.

## Honest framing

This is not the best number on the benchmark. AutoScientists reports 0.700 and a four-expert fusion from earlier work in this
project reached 0.694, **and both are ensembles**; the scope here is predictors that train nothing. **What this model
demonstrates is that the published baseline is reachable without training, and that eleven attempts to add training to it were
neutral or negative.**
