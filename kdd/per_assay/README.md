# Per-assay results for the final method against Kermut

`final_method_vs_kermut.csv` — 3,249 rows, **one per (assay, split scheme, fold)**, 217 assays, three official
splits, five folds. Six (assay, scheme) pairs carry four folds rather than five, which is why the row count is
216 × 15 + 1 × 9 = 3,249 rather than 217 × 15.

| column | content |
|---|---|
| `assay` | ProteinGym DMS identifier |
| `fold` | not a column; each (assay, scheme) appears once per fold, so any aggregation must average the folds first |
| `scheme` | `fold_random_5`, `fold_modulo_5` or `fold_contiguous_5` |
| `method` | Spearman for this method on the held-out fold, **averaged across the three inner-split seeds** |
| `Kermut` | Spearman for Kermut on the same variants and the same fold, recomputed from the released out-of-fold bundle |
| `UniProt_ID`, `coarse_selection_type` | grouping keys for the official aggregation |

**This file is the release artefact for the reported number.** `kdd/amk/reproduce_selfcontained.py` computes everything from
it with no further inputs, verified from a fresh clone. It averages the folds within each (assay, scheme) before anything
else, which is the official order:

```
python3 kdd/amk/reproduce_selfcontained.py
```

which prints the panel score, the paired bootstrap against Kermut, and the breakdowns by split scheme and by category.

`kdd/amk/regenerate_on_cluster.py` is the maintenance script that rebuilds this artefact from the raw experiment outputs on
the shared cluster filesystem. A reader does not need it and cannot run it.

## What the numbers are

Panel score **0.663235** for the method against **0.657028** for Kermut on identical folds, a difference of **+0.006206**
with a 95% interval of **[−0.005775, +0.014368]** over assays and **82.8%** of bootstrap resamples positive. Per assay the
method wins 134 and loses 83.

**The interval includes zero.** The lead is reproducible and criterion-invariant but not statistically established.

## Why the artefact is per-assay rather than per-variant

The method's output is one Spearman value per (assay, scheme) cell, and the official metric aggregates those. Storing the
cells rather than the hundreds of thousands of per-variant predictions makes the claim checkable in a file small enough to
commit, while every number in the paper is a deterministic function of it. The per-variant predictions and the block-selection
logs are on the shared cluster filesystem at `cytolex-aakg-.../kdd_out/` and available on request.

## Configuration the column corresponds to

Kernel ridge in closed form with no trained parameters; blocks are a per-site ESM-C embedding, an LLR + MSA side block, a
structure-conditioned per-residue distribution with local neighbourhood, a second per-site representation and a mean-pooled
representation, with the first two always present and the rest selectable; ridge strength 0.3 chosen per fold by inner
cross-validation; block subset chosen per assay-fold by position-split inner cross-validation with the inner score averaged
over three splits; the reported prediction is the equal-weight average of the rank predictions of the top five subsets; the
two exact-match identity terms of the original formulation are removed; and the whole thing is averaged over three
inner-split seeds.

Structural coverage is 210 of 217 assays: 182 have their own structure asset, 28 reuse a solved protein-mate's asset at
matching wild type, and 7 fall back to the two-block kernel.
