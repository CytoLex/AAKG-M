# The result, reproduced in one command

`kdd/amk/reproduce.py` prints everything below from the stored per-assay results. Nothing here depends on a document; the
command is the record.

## Panel and coverage

```
panel assays                              217
own structural asset                      182
reused from a solved protein-mate          28   (wild-type matched)
fallback to two blocks                      7
structural coverage                       210 of 217
```

## Configuration

| | |
|---|---|
| estimator | kernel ridge, closed form, **no trained parameters** |
| blocks | per-site ESM-C, LLR+MSA side, structure+neighbourhood, second per-site, mean-pooled |
| ridge | 0.3, selected per fold by inner cross-validation on a grid containing it |
| block subset | chosen per assay-fold by position-split inner CV, inner score averaged over 3 splits |
| reported value | equal-weight average of the rank predictions of the top 5 subsets |
| identity terms | removed |

## Primary result

```
seed 0: selected 0.657381 | top5_avg 0.664786
seed 1: selected 0.654845 | top5_avg 0.663097
seed 2: selected 0.652519 | top5_avg 0.661821
per-seed spread 0.002965

seed-averaged, 217 assays   0.663235
Kermut, same folds          0.657028
difference                  +0.006206
95% interval over assays    [-0.005775, +0.014368]
resamples positive          0.828
```

**The interval includes zero.** The accurate claim is a lead on the point estimate, reproducible across inner splits, positive
in 83% of resamples — not a demonstrated superiority.

## Where it wins and loses

| split scheme | method | Kermut | diff | wins |
|---|---:|---:|---:|---:|
| contiguous | 0.5991 | 0.6127 | **−0.0136** | 108/217 |
| modulo | 0.6711 | 0.6483 | **+0.0227** | 174/217 |
| random | 0.7691 | 0.7599 | +0.0092 | 155/217 |

| category | n | method | Kermut | diff | wins |
|---|---:|---:|---:|---:|---:|
| **Stability** | 66 | 0.8363 | 0.8167 | **+0.0196** | 53/66 |
| Expression | 18 | 0.6765 | 0.6704 | +0.0061 | 12/18 |
| OrganismalFitness | 77 | 0.6015 | 0.5965 | +0.0050 | 45/77 |
| **Binding** | 13 | 0.6141 | 0.6191 | −0.0051 | 6/13 |
| **Activity** | 43 | 0.6008 | 0.6100 | **−0.0092** | 18/43 |

**Per assay: 134 wins, 83 losses.**

## Two corrections that the reproduction itself caught

**1. The aggregation order.** The first version of the script grouped at (assay, scheme) level rather than averaging the
three schemes per assay first, as the official metric does. The two differ by 0.0016, which was enough to make an interval
that should straddle zero appear to exclude it. Fixed before the number above.

**2. Which seed to quote.** The three seeds give 0.664786, 0.663097 and 0.661821. The first draft reported seed 0's 0.664786
with its interval of [−0.0050, +0.0165]. **That is cherry-picking** — the spread across seeds, 0.003, is not negligible next
to the effect. The primary result is now the per-assay average across all three, 0.663235.

Both were caught by building the reproduction rather than by writing the document, which is the argument for building it.

## What this settles and what it does not

**Settled:** the method scores 0.6632 on the 217-assay panel with the official aggregation, over Kermut's 0.6570 by 0.0062,
reproducibly across three inner splits and under two unrelated selection criteria (held-out cross-validation and marginal
likelihood). It uses no trained parameters.

**Not settled:** that the interval excludes zero. It does not.

**Not closeable:** the interval width by more seeds. Per-assay standard deviation across seeds is 0.0029 against 0.0503
against Kermut — seventeen times smaller — so the uncertainty is assay heterogeneity, not estimation noise.

## The claim in one paragraph

A single kernel-ridge predictor combining per-residue language-model embeddings, evolutionary profiles and a structural
environment — fitted in closed form with nothing trained, allowed to choose per assay how much of that structure it can
support, and averaged over its five best-supported configurations — reaches 0.6632 against 0.6570 for the published
composite-kernel GP on the 217-assay panel. The lead is reproducible across inner splits, positive in 83% of bootstrap
resamples, does not depend on the selection criterion, and is not statistically established. Every component is justified
by an ablation, and eight attempts to add a learned mechanism all lowered the score.
