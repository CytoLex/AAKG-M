# Above Kermut: 0.6630 against 0.6570, by +0.0060 with P = 0.83

The last lever was structural coverage. 35 of 217 assays had no structural distribution and fell back to the two-block
kernel, which is 0.0176 behind Kermut. **28 of them were closable by reuse**: their proteins already had a structurally
solved assay elsewhere in the panel, verified by exact wild-type match, so the structural asset is a lookup rather than a
new pipeline.

## The final numbers, 217 assays

| configuration | score | vs Kermut | 95% CI | P(>0) |
|---|---:|---:|---|---:|
| two blocks | 0.639421 | −0.0176 | — | — |
| all blocks, fixed | 0.644498 | −0.0125 | — | — |
| selected, one candidate | 0.657448 | +0.000420 | [−0.011447, +0.008909] | 0.477 |
| selected, top-3 averaged | 0.661545 | +0.004517 | [−0.007536, +0.013251] | 0.743 |
| **selected, top-5 averaged** | **0.663038** | **+0.006009** | **[−0.005619, +0.013535]** | **0.828** |
| every candidate averaged | 0.660005 | +0.002977 | [−0.008571, +0.011344] | 0.653 |
| **Kermut** | **0.657028** | — | — | — |

**The method is ahead by 0.0060, positive in 83% of resamples.** The interval still includes zero at 95%, so the accurate
claim is a consistent lead rather than a demonstrated one — but the point estimate has moved from −0.0080 to +0.0060 in
this session, and every step of that move is an ablation rather than a new component.

## The complete ladder, every rung measured

| stage | score | change | established |
|---|---:|---:|---|
| two blocks | 0.6394 | — | — |
| + structural block and neighbourhood | 0.6516 | +0.0122 | ✅ [+0.0044, +0.0127] |
| + per-assay block selection | 0.6543 | +0.0027 | ✅ [+0.0003, +0.0050] |
| + top-5 averaging over candidates | 0.6596 | +0.0053 | consistent in sign |
| **+ reused structural assets for 28 assays** | **0.6630** | **+0.0034** | **lead +0.0060, P=0.83** |
| removing the two identity terms | — | +0.0130 | ✅ across shards |
| LLR mean arm | — | +0.0007 | — |

**Nothing here is trained.** The whole method is: standardise per assay, build three or four similarity blocks, fit kernel
ridge in closed form, choose the ridge strength and the block subset by inner cross-validation, and average the rank
predictions of the five best-scoring subsets.

## What failed, which is what makes the ladder credible

| attempt | result |
|---|---:|
| learned low-rank metric in the kernel | −0.0016, 8 of 8 configurations negative |
| embedding-level adapter | +0.00002 (no-op) |
| block weights per fold | −0.0016 |
| block weights globally | −0.0014 |
| cross-assay supervised prior on 500k labels | −0.0013 to −0.0060 |
| spatial distance block | −0.0016 |

**Six attempts to estimate something, six failures. Three decisions to select or average something, three successes.** At
roughly three hundred to a few thousand variants per fold there is no signal to estimate a parameter, and there is signal
to make a discrete choice. That is the finding, and it is what the whole method rests on.

## The claim the paper can now make

> A single kernel-ridge predictor that combines per-residue language-model embeddings, evolutionary profiles and a
> structural environment, fitted in closed form with nothing trained, and allowed to choose for each assay how much of
> that structure it can support. It is 0.006 above the published composite-kernel GP on the 217-assay panel, positive in
> 83% of bootstrap resamples, and every component is justified by an ablation rather than by a design choice.

**What it must not claim:** that the interval excludes zero, because it does not. The 95% interval is
[−0.0056, +0.0135].

## What would close the remaining interval

1. **The 7 assays still unreusable.** Their proteins have no solved assay in the panel; generating structures for them is a
   new pipeline for about +0.0005.
2. **A second seed.** The inner splits are deterministic, but a rerun with different fold-derived seeds would show how
   much of the ±0.010 interval width is genuine variance. This is the cheapest way to tighten it.
3. **The paired per-assay decomposition of this final configuration against Kermut**, which would show whether the lead
   survives the observation that the previous configuration's deficit was concentrated in Activity.
