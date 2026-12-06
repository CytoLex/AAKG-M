# The cross-assay adapted projection is the first learned component that helps the kernel

Answering the question directly, after running it.

## Do not LoRA the backbone. Do adapt the geometry, on cached embeddings.

LoRA on ESM-C pays two costs that are avoidable: a backward pass through the backbone, and a re-extraction of 217 assays'
features. **The embeddings are already on disk**, so what has to change is the geometry, and a projection trained on cached
embeddings changes it for a fraction of the cost.

## The result

A 512-dimensional projection trained on the cached per-site embeddings, assay-disjoint over four groups, predicting each
assay's standardised label from the other groups' ~500,000 variants. Then used as an extra kernel block, on 60 assays:

| kernel | score |
|---|---:|
| `seq + evo` | 0.714162 |
| **`seq + evo + adapt`** | **0.719699** |
| **difference** | **+0.005448** |
| **wins** | **43 / 60** |

**This is the first learned or adapted component in this entire work that improves the kernel.** Every prior attempt —
learned metric, embedding adapter, block weights per fold, block weights globally, Bayesian model averaging, cross-assay
*linear* prior — came back neutral or negative.

And the readout generalises on its own terms: on assays the projection never saw, its scalar output correlates with the true
label at **Spearman 0.34 to 0.44** across four independent groups.

## Why this one worked where eight others did not

**The eight failures all estimated something inside a fold**, from 1,340 labels, and the failure pattern was monotone in
estimated capacity — three block weights were already too many. The adapted projection is estimated **once, outside every
fold, from 500,000 labels**, and then frozen. It is the only mechanism in this work that operates in the data-rich regime,
and it is the only one that helped.

**That is the same lesson the whole campaign has been circling, now with a positive instance**: at a few hundred labels per
fold, estimate nothing; from half a million labels across assays, estimate once and freeze.

## What is not yet established

**The 60-assay comparison is against the two-block base, not against the method's own block set.** The method already carries
a structural block with a neighbourhood, and the question a submission cares about is whether the adapted geometry adds to
*that*. **A full-panel run of `seq+evo+struct` against `seq+evo+struct+adapt` is in flight and has not reported.**

Until it does, the honest statement is: **+0.0054 over a two-block kernel on 60 assays, 43 wins, no interval.** That is
promising and it is not yet a claim.

## What would make it a claim

1. **The full-panel comparison against the method's blocks** — in flight.
2. **A paired bootstrap** over the panel.
3. **The adapted block added to the per-assay selection as one more candidate**, so it is used where it helps and rejected
   where it does not — the design that produced every established gain in this work.
4. **A second inner-split seed for the projection training**, since its initialisation is random.

## The cost, stated

Training is one pass over ~500,000 cached embeddings per assay-disjoint group, four groups, two epochs. It ran in under an
hour on one consumer GPU. **That is the argument against LoRA restated as a number: the effect of adapting the geometry is
reachable without adapting the backbone.**

## What this changes

The earlier assessment said "do not run the expensive experiment, and the cheap proxies are blocked". The cheap proxy turned
out to be available after all — not as another frozen backbone, but as a trained projection on the cached features — and it
**is positive**. So the recommendation changes: **the adapted projection is worth pursuing**, with the four steps above, and
the backbone still is not.
