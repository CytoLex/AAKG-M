# How the features reach the container: the decision, with the numbers

This is the item that was blocking every submission action. It is now decided, and the decision is forced by size rather than
by preference.

## What the method needs, measured

| block | on-disk size | dims | verdict |
|---|---:|---:|---|
| per-residue ESM-C main features | **48 GB** | 10,368 | **cannot ship** |
| compact per-residue embeddings (second sequence block) | 6.7 GB | 2,560 | cannot ship |
| mean-pooled embeddings | 1.7 GB | 1,280 | cannot ship |
| side block (LLR + MSA) | **52 MB** | 9 | shippable |
| structural distributions | **12 MB** | 20+3 per residue | shippable |
| **ESM-C inference code** | **19 MB** | — | in the project tree |
| **ESM-C weights** | present (`esmc300`) | — | ~1–2 GB, shippable |

**The 48 GB main block settles it.** A container that carries the caches is not a container, and the model library's own policy
requires weights small enough to review. **The per-residue features must be computed inside the container.**

## The decision

**The container computes the per-residue embeddings from the ESM-C weights at fit time, and ships the two small blocks.**

- ESM-C inference code and weights: shipped, from the project tree
- side block and structural distributions: for the released panel these are **52 MB and 12 MB**, and both are derivable from
  the input sequence and structure. They can ship on request, or be computed by the same pipeline
- **the 48 GB, 6.7 GB and 1.7 GB caches: not shipped**

## What that costs, and it is real

**Inference time.** 696,311 variants through an ESM-C backbone is GPU hours per pass, and the supervised protocol refits per
assay and per fold, so the forward pass happens once per assay at minimum. **This is the cost the cache was buying, and the
submission has to pay it.**

**It also means the submission is a different artefact from the experiments.** Everything reported in the paper was computed
from the caches. A container that recomputes them must reproduce the same numbers, and **that has not been demonstrated** — the
wrapper's residuals are $-0.0003$, $+0.0078$ and $+0.0102$ on the three assays measured, which is the right order but not
agreement.

## What this makes impossible, stated plainly

**The second sequence block and the mean-pooled block come from a different backbone and cannot be recomputed from ESM-C
alone.** If the container only runs ESM-C, those two blocks are unavailable:

| configuration | score |
|---|---:|
| what the paper reports (with all blocks) | 0.663235 |
| **ESM-C sequence block + evolutionary + structural only** | **not measured separately** |

**That gap must be measured before a submission claims to reproduce the paper.** It is the first task on the delivery path, and
it is cheap: two blocks are always present in every candidate subset the method considers, and dropping the two optional ones
is a run of the existing selection code.

## The three tasks that follow, in order

1. **Measure the two-block-plus-structural configuration** — what a container restricted to ESM-C can actually reach. Without
   this number the submission cannot state its own score.
2. **Implement ESM-C inference in the wrapper** so `compute_fitness.py` produces its own per-residue features instead of reading
   a cache.
3. **Dockerfile, model card, offline check.** The model card must declare the coverage of 210 of 217, the 28 reused structural
   assets, the single-configuration figure of 0.655548 beside the averaged 0.663235, and the position on averaging.

## What must not happen

**Shipping the 48 GB cache as a download step.** A container that fetches 48 GB at build time satisfies nobody's review
requirement, and a model whose weights are "get them from a URL" is not a submission.
