# Is the ESM-2 sequence backbone the problem?

Short answer: **the family was the problem, and the model already fixed it — the size is not the problem, and there is no
third family on disk to try.**

## First, a correction to the premise

The main sequence block is **ESM-C per-residue** (10,368 dims). ESM-2 appears only twice, and neither is the main block:

| block | what it is | contribution |
|---|---|---|
| `main` | **ESM-C per-residue**, 10,368 dims | the model |
| `site650` | ESM-2 650M per-site, 2,560 dims | **+0.0021** |
| pooled | ESM-2 650M whole-sequence mean, 1,280 dims | **−0.0027** (harmful) |

So ESM-2 contributes 0.002 of a 0.655 model. **If ESM-2 is the problem, the model is not very exposed to it.**

## Second, the family comparison — measured, same granularity, all 217 assays

| backbone in the main slot | dims | score |
|---|---:|---:|
| **ESM-C per-residue** | 10,368 | **0.649050** |
| ESM-2 650M per-site | 2,560 | 0.604585 |
| **difference** | | **+0.0445** |

At equal granularity, **ESM-C beats ESM-2 650M by 0.0445.** So yes — ESM-2 is the weaker backbone here, by a wide margin,
and the model is already built on the better one.

## Third, the size question — measured, but on a small subset

The cached series is ESM-2 35M (480 dims), 150M (640) and 650M (1280), the first two covering only 10 and 56 assays. On the
**55 assays that have both 150M and 650M**, same kernel, same side block, same ridge:

| backbone | params | dims | score |
|---|---:|---:|---:|
| ESM-2 150M | 150M | 640 | 0.601105 |
| ESM-2 650M | 650M | 1280 | 0.608832 |
| **difference** | **4.3×** | | **+0.007727** |

**A 4.3-fold increase in backbone parameters buys 0.0077.** That is the same order as the block additions that failed
(+0.002 to +0.006) and far below the representation choice (+0.040).

**So backbone scale is not the lever.** If the model has a ceiling imposed by the sequence model, it is imposed by *which*
backbone and *what granularity*, not by how many parameters it has.

## What this leaves

| question | answer | evidence |
|---|---|---|
| Is ESM-2 worse than what we use? | **yes, by 0.0445** | same slot, same granularity, 217 assays |
| Does the model depend on ESM-2? | barely, +0.0021 | block ablations |
| Would a bigger ESM-2 help? | **no, +0.0077 for 4.3×** | 55 assays |
| Would a different family help? | **untested, and untestable with what is cached** | ESM-C and ESM-2 only |
| Would a larger ESM-C help? | **untested** | only one ESM-C checkpoint is cached |

**The only backbone experiments with real upside left are ones that need new feature extraction**: a structure-aware
protein language model (SaProt, ProstT5), a newer generation (ESM-3), or a larger ESM-C. None are on disk, and each is a
feature-extraction run over 217 assays rather than a kernel change.

## The honest synthesis

The model's strength comes from **one representation decision** — per-residue rather than pooled — worth +0.040. Everything
since has been worth between −0.015 and +0.007, whether it was a new information block, a learned metric, or a larger
backbone. That is a consistent picture: **the model has extracted most of what these backbones offer in this kernel
construction, and the next step is not a bigger version of the same thing.**

## Caveats

The 150M-versus-650M comparison covers 55 assays, not 217, and both are whole-sequence means, so it conflates backbone scale
with the pooled representation the model has already shown to be inferior. It is enough to say scale is not a large lever;
it is not enough to bound it precisely.
