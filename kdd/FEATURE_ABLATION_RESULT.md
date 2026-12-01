# Feature ablation, corrected: per-site wins, and the first run was misaligned

Two runs of the same experiment gave opposite answers. The difference was a row-alignment bug, not a feature.

## The bug

The first run assumed the feature rows and the pooled-embedding rows were in the same order and matched them by
position. They are not. The correction joins on the **mutant string** through `features.pt`'s `mutants` list and the
side tensor's `mutants` list, which is the same fix applied independently in the parallel `Grid:` commits.

Confirmed along the way: **`block_*.pt` concatenated equals `features.pt`'s `features` tensor exactly** (max abs
difference 0.0 on 211 assays across the four shards). So the earlier per-site arm was reading the right numbers in the
wrong order, and its 0.459 was noise rather than a property of the representation.

## The corrected numbers

209 assays, 217-assay panel with the official aggregation, ridge swept per arm, four H100 shards:

| arm | λ=1e-4 | λ=1e-3 | λ=1e-2 | **λ=1e-1** | λ=1 | λ=10 |
|---|---:|---:|---:|---:|---:|---:|
| **per-site ESM-C** (10368) | 0.6092 | 0.6137 | 0.6317 | **0.6466** | 0.6302 | 0.5857 |
| pooled ESM-2 (1280) | 0.5405 | 0.5549 | 0.5872 | **0.6093** | 0.5972 | 0.5636 |
| both blocks | 0.6088 | 0.6117 | 0.6267 | **0.6474** | 0.6391 | 0.5983 |

**Per-site beats pooled by +0.0373 at the shared optimum**, and every arm peaks at λ = 0.1.

**Adding the pooled block on top of per-site buys +0.0008** — nothing.

## What this restores

The granularity hypothesis survives, and it is now measured rather than assumed: **residue-level ESM-C features carry
about +0.037 more than mean-pooled ESM-2 in an otherwise identical kernel.** That is a real, checkable difference between
this method and Kermut's sequence block, and it is the first positive evidence in this line of work that the two are not
the same object.

It also explains the earlier confusion: the misalignment made per-site look catastrophic, which would have led to
abandoning the one component that actually distinguishes the method.

## Two things still not matched to AMK

**The absolute level is below AMK's 0.662** even at the best λ, and the shape is wrong: AMK's saved fit uses λ = 1e-4
while every arm here peaks at λ = 0.1.

The missing piece is almost certainly the **two mean arms**. AMK fits two predictors per fold, `K-feature` (constant mean)
and `K-explicit-mean` (mean linear in the LLR), and takes their residuals before the Cholesky solve. This experiment fits
the kernel alone with an implicit zero mean. Adding the arms should raise every number and may move the optimal λ, which
is why the absolute comparison to AMK is not yet available.

So: **the relative ordering is solid, the absolute level is not yet AMK's.**

## What runs next

1. **Add the two mean arms** to the ablation so the absolute numbers land on AMK's scale. Then the comparison against
   0.662 is meaningful and the λ discrepancy can be explained or removed.
2. **The identity-indicator ablation**, on the per-site block, at λ = 0.1 — now that the sequence block is settled.
3. Only then the structure-conditioned metric adapter, built on the per-site block, which is where the information is.

## The infrastructure lessons, recorded

Three attempts were lost to things that were not science: float64 geometry (64× throttled on consumer cards), the code
running on CPU because the device move was dropped in the port, and finally row misalignment between two artifacts that
look identical. The first two were fixed by the H100 sharding; the third by joining on identity rather than position.

**Joining on identity rather than position is the general lesson**, and it is the same one that appears twice in the
earlier rounds of this project.
