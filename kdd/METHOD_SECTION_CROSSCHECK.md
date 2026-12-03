# Cross-check of the drafted method section against the measured results

Every number in `SINGLE_MODEL_METHOD_SECTION.md` checked against the runs that produced it. No network needed; this is the
comparison of a draft against the primary results.

## Numbers that match

| claim in the draft | draft value | measured independently | verdict |
|---|---:|---:|---|
| per-residue vs sequence-pooled | **+0.040** (0.639 vs 0.599) | **+0.0397** (0.6540 vs 0.6143) | **consistent** |
| mean arm, LLR vs constant | +0.0004 | +0.0007 to +0.0010 | consistent, tiny either way |
| the predictor's own score | 0.639 on 216 assays | **0.639534** on 217 (two-block kernel) | **consistent** |

## Numbers that differ, and by how much

**Identity-term deletion: draft says +0.016, measurement says +0.013–0.014.**

| arm | measured |
|---|---:|
| per-site, LLR mean, indicators on → off | +0.0129 |
| per-site, constant mean, indicators on → off | +0.0144 |
| parallel four-cell grid (reported separately) | +0.0104 cost |

The draft also records a "matched kernel normalisation" figure of +0.0140 against +0.0155 confounded, which sits closer to
my numbers. **The +0.016 in the headline table is about 0.002 above every measurement I have.** It should be either
sourced to a specific run or lowered to the measured range; as written it is the largest identity-term number in the
repository and I cannot reproduce it.

## The material gap: the structural block is missing

This is not a rounding question. The draft's method is the **two-block** kernel at 0.639. The best measured configuration
is the **three-block** kernel — adding a structure-conditioned per-residue distribution and its local neighbourhood — at

| configuration | score | interval |
|---|---:|---|
| two-block kernel (what the draft describes) | 0.6395 | — |
| **three-block, structure where available** | **0.6481** | **[+0.0044, +0.0127]**, P(>0)=1.000, n=217 |

**+0.0085 with an interval that excludes zero, which is larger than the mean-arm effect the draft does report and of the
same kind as the two effects it headlines.** Omitting it understates the method.

The draft's four insertion notes say the ridge grid never visited 0.3 and that the pooled-block question is confounded.
Both hold for my numbers too — every figure above is at λ = 0.1.

## The learned-metric paragraph

Corrected in the previous commit. The draft described an implementation whose parameters never moved (the `I + UUᵀ`
saddle) and reported +0.0016 as a small positive; the controlled measurement is **−0.0016 / −0.0022 with all eight
configurations below baseline**, after four implementation defects were removed. A negative result is more useful than a
mis-measured positive one, and it is the load-bearing argument for why the method has nothing learned in it.

## What the section should say once these are folded in

The honest version of the contribution is three measured information choices and one deletion:

| change | size | status |
|---|---:|---|
| per-residue instead of pooled embeddings | +0.040 | consistent |
| deleting the two identity terms | **+0.013** (draft says +0.016) | needs the draft's number sourced or lowered |
| structure block with neighbourhood | **+0.0085 [+0.0044, +0.0127]** | **missing from the draft** |
| LLR mean arm | +0.0007 | consistent |
| learned metric | −0.0016 | corrected |

## Two things that must not be lost

1. **λ = 0.1 everywhere.** A value the grid never contained (0.3) is worth about +0.004 on this kernel, so every number
   here is measured at a possibly sub-optimal ridge strength. The comparison is internally fair, the absolute level is not
   final.
2. **216 vs 217 assays.** The draft says 216, my runs say 217 for the base and 215/217 depending on the join and the
   filter era. The panel size should be stated once, consistently, with the filter that produced it.
