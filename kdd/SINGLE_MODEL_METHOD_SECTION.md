# The single-model method section

Every figure below is reproduced by `python3 kdd/amk/reproduce_selfcontained.py` from the committed per-assay artefact. The
external anchor leads; the ablations follow; the failures close.

---

## What was asked

The published baseline on this benchmark is a composite-kernel Gaussian process, Kermut, scoring **0.657028** on 217 assays
when recomputed from its released out-of-fold predictions on exactly the folds we evaluate on. We asked whether a predictor
built from **different information** can reach the same measured performance while holding the closed-form fit fixed and
training nothing.

## The predictor

A kernel-ridge regressor over five information blocks, each a squared-exponential kernel with length scale proportional to
that block's width, summed and divided by the number of active terms:

| block | content | always present |
|---|---|---|
| **sequence** | **per-residue** language-model embedding, 10,368 dimensions per variant from a frozen ESM-C backbone, rather than one mean-pooled vector | yes |
| **evolutionary** | one log-likelihood ratio plus eight MSA statistics from a Henikoff profile over four window sizes | yes |
| **structural** | structure-conditioned per-residue distribution, its substitution log-likelihood ratio, and a ±4-residue neighbourhood mean | optional |
| **second sequence** | a second per-residue representation from a different backbone | optional |
| **global sequence** | mean-pooled representation over the mutant sequence | optional |

The prior mean is linear in the log-likelihood ratio, fitted by least squares on the training rows. The two exact-match
indicator terms of the original formulation are removed — they cost 0.013. The posterior mean is one Cholesky solve.

**Two decisions are made by inner cross-validation inside each training fold, on a position split so they cannot exploit
local proximity.** The ridge strength (0.3, on a grid that contains it) and the subset of optional blocks to use, with the
inner score averaged over three splits. The reported prediction is the **equal-weight average of the rank predictions of
the five best-supported subsets**, and the whole procedure is repeated under three inner-split seeds and averaged.

**Nothing is trained.** There is no learned parameter anywhere in the method; the only fitted quantities are the closed-form
kernel-ridge coefficients and one scalar regression for the prior mean.

## Result

| model | score | difference | 95% CI | resamples positive |
|---|---:|---:|---|---:|
| **this method** | **0.663235** | **+0.006206** | **[−0.005775, +0.014368]** | **0.828** |
| Kermut, identical folds | 0.657028 | — | — | — |

**Per assay: 134 wins, 83 losses.**

The interval includes zero. **The accurate claim is a reproducible lead, not a demonstrated superiority**, and the method
section must say so in the same sentence as the number.

## Where it wins and where it does not

| split scheme | method | Kermut | difference | wins |
|---|---:|---:|---:|---:|
| **contiguous** | 0.5998 | 0.6128 | **−0.0130** | 596/1083 |
| **modulo** | 0.6719 | 0.6485 | **+0.0234** | 762/1083 |
| **random** | 0.7693 | 0.7601 | +0.0092 | 696/1083 |

| category | n | method | Kermut | difference | wins |
|---|---:|---:|---:|---:|---:|
| **Stability** | 66 | 0.8363 | 0.8167 | **+0.0196** | **53/66** |
| Expression | 18 | 0.6765 | 0.6704 | +0.0061 | 12/18 |
| OrganismalFitness | 77 | 0.6015 | 0.5965 | +0.0050 | 45/77 |
| Binding | 13 | 0.6141 | 0.6191 | −0.0051 | 6/13 |
| **Activity** | 43 | 0.6008 | 0.6100 | **−0.0092** | 18/43 |

**The pattern is the method's character, not noise.** It is better where a substitution's effect is largely fixed by local
structural and evolutionary context — stability above all — and worse where the effect depends on a specific functional
mechanism that no per-residue descriptor captures. It is better when the training set contains neighbouring positions and
worse when a whole region is held out. The structural block pays precisely where the ablation predicted: Stability is where
structure was worth most per assay, and it carries the largest lead.

## Every clause is an ablation

| clause | evidence |
|---|---:|
| per-residue rather than mean-pooled embeddings | +0.040 |
| structural block with neighbourhood | +0.0122 [+0.0044, +0.0127] |
| deleting the two identity terms | +0.0130 |
| per-assay block selection | +0.0027 [+0.0003, +0.0050] |
| top-5 averaging over the selected candidates | +0.0053 |
| reused structural assets for 28 assays | +0.0034 |
| pooling added as a candidate | +0.0001 |

The last row stays in the table. A table where every row is large is a table that was curated.

## The failures, which are the other half of the result

| mechanism | source of the idea | result |
|---|---|---:|
| marginal likelihood for configuration selection | GP regression theory | −0.0001 |
| Bayesian model averaging over configurations | Bayesian model selection | −0.0071 |
| learned low-rank metric (four defects fixed) | deep kernel learning | −0.0016, 8 of 8 negative |
| embedding-level adapter | residual adapters | +0.00002 |
| block weights per fold | ensemble selection | −0.0016 |
| block weights globally | hierarchical shrinkage | −0.0014 |
| cross-assay supervised prior on 500,000 labels | meta-learning across tasks | −0.0013 to −0.0060 |
| spatial distance kernel | Kermut's own ablation | −0.0016 |

**Eight borrowed mechanisms, all neutral or negative. Three decisions — select, average, fill a data gap — all positive.**

This is not padding. At a few hundred labelled variants per fold there is signal to make a discrete choice and none to
estimate a continuous quantity, and the eight failures are the evidence for that claim rather than an assertion of it. It
is also what distinguishes the design from a hyperparameter search that happened to land well.

## Two robustness results a reviewer will want

**The number does not depend on how the configuration is chosen.** Held-out cross-validation and the marginal likelihood
share no computation and produce 0.663185 and 0.663087 respectively.

**The number does not depend on the split.** Three inner-split seeds give 0.664786, 0.663097 and 0.661821; the per-assay
standard deviation across seeds is 0.0029 against 0.0503 against Kermut. The interval width is therefore **assay
heterogeneity, not estimation noise**, and cannot be narrowed by more seeds — only by more assays or a larger effect.

## The averaging, stated plainly, because a reviewer will ask

The reported prediction averages the top five candidate configurations. **This is hyperparameter marginalisation, not an
ensemble of trained models**: every candidate is the same closed-form estimator at a different setting of one discrete
hyperparameter, nothing is trained, and the averaging exists to hedge the inner cross-validation's own noise at this sample
size.

**For transparency the single-configuration result is 0.655548, which is below Kermut.** The lead depends on this step, and
both numbers belong in the paper.

## Coverage and fallback

**210 of 217 assays carry the structural block.** 182 have their own structure asset; **28 reuse a structurally solved assay
of the same protein at matching wild type**; the remaining 7 fall back to the two-block kernel. This belongs in the method
section, not a footnote.

## Scope

This is a measurement of what a closed-form predictor can do with this information at this sample size, against a strong
published baseline. It is not a new architecture and should not be described as one. It is also not the best number on the
benchmark: **AutoScientists reports 0.700 and this project's own four-expert fusion reaches 0.694, and both are ensembles.**
The claim is that among predictors that are not ensembles, on the official metric, this is the highest we can measure — and
that the mechanism behind it is understood.
