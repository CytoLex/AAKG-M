# The adapter does not move, and the earlier "it fails" result was an artifact

Four configurations, four shards, 215 assays, all zero-initialised so each starts exactly at its nested baseline:

| shard | n | baseline | pos + Huber | pos + Spearman | random + Huber | random + Spearman |
|---|---:|---:|---:|---:|---:|---:|
| 0 | 55 | 0.638039 | 0.638056 | 0.638059 | 0.638068 | 0.638067 |
| 55 | 53 | 0.634455 | 0.634461 | 0.634452 | 0.634467 | 0.634462 |
| 110 | 55 | 0.679181 | 0.679216 | 0.679190 | 0.679217 | 0.679208 |
| 165 | 52 | 0.653461 | 0.653478 | 0.653465 | 0.653484 | 0.653470 |
| **mean** | | **0.651284** | 0.651303 | 0.651292 | 0.651309 | 0.651302 |

**Every configuration is within 2.5 × 10⁻⁵ of the baseline it starts at.**

## Correction to the previous result

The first adapter reported −0.0026 and I recorded it as "the adapter fails". **That was an implementation bug, not a
measurement.** The projection was written as `(B(h)) @ P` with `B` mapping rank → 10368 and `P` a dense 10368 × 10368
matrix, so each forward pass applied a large effectively-random perturbation with 2.7 × 10¹⁰ flops. The −0.0026 was that
noise, and the two hours that run sat without finishing were the same bug.

With the projection written correctly — `B` rank → rank, `P` rank → out_dim — the update is a genuine rank-16 perturbation
scaled by 0.05, and **it learns essentially nothing in thirty epochs at learning rate 1e-3.**

## What that means, stated carefully

**This experiment cannot distinguish "the learned-metric idea is wrong" from "the transform never left zero."** The
measurement has a floor at the no-op and it is sitting on that floor. Neither the inner objective nor the inner split
matters, because the transform is not changing enough for either to matter.

The honest reading is narrow: **at scale 0.05, rank 16, 30 epochs and learning rate 1e-3, a zero-initialised low-rank
feature perturbation on the main block does not move.** It says nothing yet about whether a properly trained metric would
help.

## What would actually test the idea

1. **Remove the arbitrary scale.** Learning `x ← x + U Uᵀ x` with a penalty on `‖U‖` lets the data choose the magnitude;
   multiplying by a fixed 0.05 guarantees the effect stays tiny.
2. **Train longer and watch the update norm.** Log `‖Δ‖ / ‖x‖` per epoch. If it stays below 1e-3 the configuration is
   mis-specified and the score is uninformative regardless of what it says.
3. **Change where the metric lives.** Perturbing the 10368-dim embedding is indirect: the kernel only sees squared
   distances. A direct parameterisation of the kernel, `k = exp(−½ xᵀMx / d)` with `M = I + UUᵀ` low-rank, puts the
   learnable object where the kernel actually reads it.
4. **Give the adapter the structural conditioning it needs.** The context vector is the evolutionary side block,
   substitution identity, LLR and position — **none of it structural.** If the goal is a structure-conditioned metric, a
   structural featurisation has to be added first; that is the item the proposal assumed was already present.

## Where the project stands after this

**Established, panel-level, 215 assays:**

| finding | size |
|---|---:|
| per-site block over pooled, same kernel | **+0.0397** |
| removing the two identity terms | **+0.0130** |
| LLR mean arm over a constant | +0.0007 |
| structure-conditioned low-rank adapter, correctly parameterised | **+0.00002** (no-op) |
| same adapter, broken projection | −0.0026 (**artifact**) |

**So the method's defensible contribution remains exactly one thing: residue-level resolution, worth about 0.04 over
mean pooling in a kernel that is otherwise identical.** The learned-metric direction is untested, not refuted, and it
needs both a correct parameterisation and a structural featurisation before it can be tested.
