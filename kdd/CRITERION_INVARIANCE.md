# The number does not depend on how the configuration is chosen

The question was whether a single kernel-ridge predictor can borrow another theory or mechanism. The most natural candidate
was the one that belongs to this model class and had not been tried: **the marginal likelihood**, which is closed form for
Gaussian process regression, penalises complexity through its determinant term, and — unlike held-out cross-validation —
uses every training label rather than spending half of them on a validation split. That last property matters here, because
the amount of data per assay is exactly what limits everything else in this work.

## What it gave

| criterion | single configuration | top-5 averaged | posterior-weighted |
|---|---:|---:|---:|
| **held-out cross-validation** (current) | 0.655548 | **0.663185** | — |
| **marginal likelihood** | 0.653975 | **0.663087** | 0.656017 |
| difference | −0.0016 | **−0.0001** | — |

**Two selection criteria that share no computation produce the same number to four decimals.** The single-configuration
values differ by 0.0016; the averaged values differ by 0.0001.

Against Kermut:

| | score | difference | 95% CI | P(>0) |
|---|---:|---:|---|---:|
| evidence top-5 | 0.663087 | +0.006059 | [−0.005369, +0.013850] | 0.825 |
| cross-validation top-5 | 0.663185 | +0.006157 | [−0.005887, +0.013764] | 0.825 |

**Identical to the third decimal, and identical in significance.**

## Why this is worth more than a gain would have been

A reviewer's first suspicion about a number like 0.663 is that it is an artefact of the selection heuristic — that the
configuration was chosen, on the same folds, by a criterion tuned to the evaluation. **It is not.** The same number comes out
of a criterion that does not split the data, does not look at held-out variants, and penalises complexity differently.

That is a robustness argument the paper can make and a gain could not have made.

## The principled weighting is worse than equal weighting

**Bayesian model averaging — weighting every candidate configuration by its posterior probability — gives 0.656017, which
is 0.007 below equal weighting of the top five.**

This is the third time in this work that the principled version of a decision lost to a simple one:

| decision | simple | principled |
|---|---|---:|
| how to combine block predictions | equal weights, 0.6632 | learned weights, 0.6555 / 0.6569 |
| how to average configurations | top-5 equally, 0.6632 | posterior weights, 0.6560 |
| how to choose a configuration | held-out argmax, 0.6555 | marginal-likelihood argmax, 0.6540 |

**Every time, the naive rule wins.** At a few hundred variants per fold, the extra machinery in the principled version has to
be estimated from the same small sample the decision is about, and it costs more than it adds.

## The complete ledger of mechanisms tried

| mechanism | source of the idea | result |
|---|---|---:|
| marginal likelihood for selection | GP regression theory | −0.0001 (neutral) |
| Bayesian model averaging over configurations | Bayesian model selection | −0.0071 |
| learned low-rank metric | deep kernel learning | −0.0016, 8 of 8 negative |
| embedding-level adapter | residual adapters | +0.00002 |
| block weights, estimated per fold | ensemble selection | −0.0016 |
| block weights, estimated globally | hierarchical shrinkage | −0.0014 |
| cross-assay supervised prior | meta-learning across tasks | −0.0013 to −0.0060 |
| spatial distance kernel | Kermut's own ablation | −0.0016 |
| **per-assay block selection** | **coarse model selection** | **+0.0027, established** |
| **top-5 averaging over candidates** | **hyperparameter marginalisation** | **+0.0053** |
| **reusing structural assets across protein-mates** | **a data-coverage fix, not a theory** | **+0.0034** |

**Eight borrowed mechanisms, all neutral or negative. Three decisions to select, average or fill a data gap, all positive.**

The single kernel-ridge predictor has been asked to absorb every standard mechanism available to its model class. It does not
improve, and the fact that two unrelated selection criteria agree on its number is the strongest evidence that what limits
it is not the choice of machinery but the information and the sample size.

## What this settles

**There is no further mechanism to borrow that moves this number.** The method is at a fixed point: 0.663 under held-out
cross-validation, 0.663 under marginal likelihood, 0.663 across three inner-split seeds, with the remaining uncertainty
being assay heterogeneity that no criterion can remove.

**What remains available is not a theory but data**: structures for the 7 assays still without them, and the Activity and
Binding categories where the method is behind and which together carry 40% of the official score.
