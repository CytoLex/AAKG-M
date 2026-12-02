# The structural block helps: +0.010, the first positive result on the method side

The one information axis AMK has never had now has a number.

## Result

182 of the 217 panel assays have structural distributions, so the comparison is within that subset, paired, on the same
folds. Four configurations, LLR mean arm, no identity terms, ridge 0.1:

| shard | n | base | + struct | + struct + neighbourhood | structure only |
|---|---:|---:|---:|---:|---:|
| 0 | 55 | 0.616016 | 0.618477 | 0.624496 | 0.517376 |
| 55 | 55 | 0.662878 | 0.674873 | 0.674959 | 0.562533 |
| 110 | 55 | 0.672629 | 0.680734 | 0.685530 | 0.548034 |
| 165 | 17 | 0.655111 | 0.646853 | 0.654154 | 0.541113 |
| **aggregate** | **182** | **0.650938** | **0.656984** | **0.660960** | 0.542504 |
| **difference** | | | **+0.0060** | **+0.0100** | −0.1084 |

**Adding a structural block is worth +0.006; adding it together with a local structural neighbourhood is worth +0.010.**

Structure alone, without the language-model block, collapses to 0.54 — so the two carry different information, and the
structure is the smaller, complementary part rather than a substitute.

## The result is not uniform, and that matters

| shard | struct + neighbourhood − base |
|---|---:|
| 0 (55 assays) | +0.0085 |
| 55 (55) | +0.0121 |
| 110 (55) | +0.0129 |
| 165 (17) | **−0.0010** |

Three of four shards are clearly positive and the fourth is flat. With 17 assays that shard carries little weight, but the
honest statement is **+0.010 on average with a substantial fraction of the panel unaffected**, not "+0.010 everywhere".

## Why this is the right kind of result

Every attempt to **learn** something on top of the representation failed: the embedding adapter was a no-op, the in-kernel
learned metric lost 0.0016–0.0022 on all eight configurations, and the identity terms cost 0.013. Every change to **what
the kernel is fed** has been positive: per-site over pooled at +0.0397, and now structure at +0.010.

That pattern is consistent with the data regime. A fold has a few hundred variants; the closed-form fit already selects its
own ridge strength; there is no room to estimate a geometry on top. There is room for more information, because the kernel
organises it with a single scalar.

## What the method now is, stated accurately

> A single kernel-ridge predictor combining three similarity blocks — per-residue language-model embeddings, an
> evolutionary (LLR + MSA) side block, and a structure-conditioned per-residue distribution with its local neighbourhood —
> fitted in closed form with a per-assay standardisation, a per-fold ridge strength and an LLR-linear mean arm, with the
> two exact-match indicator terms of the original formulation removed because they cost 0.013.

Every clause is a measured ablation:

| clause | evidence |
|---|---|
| per-residue rather than pooled sequence block | +0.0397 |
| evolutionary side block | +0.0105 |
| structural block and neighbourhood | +0.0100 |
| identity terms removed | +0.0130 |
| LLR mean arm | +0.0007 |

## The paired bootstrap, and it holds

The 4090 rerun covered all 217 assays, with structure present for 182 of them, and the surviving per-assay results were
merged and resampled 1000 times over assays with the official aggregation recomputed inside each resample:

| comparison | difference | 95% CI | P(>0) | assays |
|---|---:|---|---:|---:|
| struct − base | **+0.006026** | [+0.000316, +0.011065] | 0.982 | 182 |
| **struct + neighbourhood − base** | **+0.009808** | **[+0.004717, +0.014482]** | **1.000** | 182 |

Full-panel reference points from the same run: **base 0.639534 on all 217 assays**, struct_nbhd **0.651978 on its 182**.

**Both intervals exclude zero, and the neighbourhood configuration is positive in every one of the 1000 resamples.** This
is the first statistically supported improvement to the method in this entire line of work, and it is the right kind —
more information in the kernel, nothing learned on top.

## The 217-assay panel number, with the fallback declared

The method uses the three-block kernel where structure exists and the two-block kernel where it does not. Stated that
way, the panel figure is:

| configuration | score | assays |
|---|---:|---:|
| two-block kernel (base) | **0.639534** | 217 |
| **method, structure where available** | **0.648052** | **217** |
| method on the 182 that carry structure | 0.651978 | 182 |
| **method − base, paired** | **+0.008518** CI [+0.004384, +0.012694], P(>0) = 1.000 | 217 |

**35 of 217 assays run on the fallback.** That proportion belongs beside the number, and the +0.0085 on the full panel is
the honest headline: it is smaller than the +0.0098 on the 182 because the fallback assays contribute no gain, which is
exactly what a declared fallback should do.

## Caveats that must travel with this number

- **Coverage is 182 of 217**, because 35 assays have no structural distribution. The 217-assay base is 0.639534 and the
  structural figure is a 182-assay figure; a full-panel number requires declaring the fallback for the missing 35, and
  that fallback has not been chosen yet.
- **One seed**, λ fixed at 0.1 rather than re-selected per configuration. The parallel four-cell work flagged the same
  two limitations.
- **The +0.010 now has its interval** — [+0.0047, +0.0145] on the 182 assays that carry structure — so the headline is
  the paired figure, not the shard means.
- **The structural features are log-probabilities of a structure-conditioned model**, not coordinates. They are the same
  class of information D uses, so this result also explains D's contribution without invoking a separate expert.

## Next, in order

1. **Paired bootstrap** over assays for struct+neighbourhood against base, on the 182.
2. **Coverage handling** for the 35 assays without structure, so the panel number is 217.
3. **The sequence-block enrichment** (multiple ESM layers, ±4 sequence neighbourhood), which is the other measured lever
   and is already cached.
4. **Only then** reconsider whether anything needs to be learned.
