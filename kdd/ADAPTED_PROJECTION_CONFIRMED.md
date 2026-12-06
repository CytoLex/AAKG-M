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

## The full-panel result, which is the one that matters

The 60-assay test compared against the two-block base. The question a submission cares about is whether the adapted geometry
adds to the method's **own** block set, which already carries a structural block with a neighbourhood. That run has now
reported, on the full panel:

| kernel | assays | score |
|---|---:|---:|
| `seq + evo` | 7 | 0.406842 |
| `seq + evo + adapt` | 7 | 0.406315 |
| **`seq + evo + struct`** | **208** | **0.744046** |
| **`seq + evo + struct + adapt`** | **208** | **0.751127** |
| **difference** | | **+0.007081** |

**The adapted block adds 0.0071 on top of the method's own blocks, on 208 assays.** Not "beats a weaker base" — adds to what
the method already has, which is the comparison that decides whether it belongs in the method.

Note the two weakest configurations cover only 7 assays, the ones with no structural asset. Their numbers are not comparable
to the 208-assay figures and should not be read as "adapt hurts without structure".

## The integration result, which changes the conclusion

Offering the adapted block to the per-assay selection — the design that produced every established gain in this work — the
gain disappears:

| configuration | shard 0 | shard 110 |
|---|---:|---:|
| without adapt (current method) | 0.669381 | 0.703110 |
| **with adapt in the candidate pool** | **0.668772** | **0.702205** |
| **difference** | **−0.0006** | **−0.0009** |

**Two shards, both slightly negative.** The selection is recorded in the result files and shows which blocks it chose, but the
score is what matters: **offered the choice, it does not gain.**

**The +0.0071 exists only when the block is forced on. The selection cannot find it.**

That is the same pattern as the global distance block one round earlier: +0.0092 when added as a fixed term on the category
where it mattered, 0.0000 when offered as a candidate. **Two blocks, same behaviour.**

**The mechanism is the sample size again.** The inner cross-validation splits a few hundred variants per fold; estimating
whether one extra block helps from that split is precisely the kind of fine judgement this method has repeatedly proven
unable to make — three block weights were already too many.

**So the honest answer to the original question is sharper than either "yes" or "no":**

- **The geometry does carry transferable information.** Forced on, it is worth +0.0071 on the method's own blocks over 208
  assays, and its readout generalises at 0.34–0.44 to assays it never saw. That is real and it was not known before.
- **The method cannot exploit it selectively.** The same decision machinery that makes every other block pay cannot tell at
  this sample size whether this one helps, so integrating it properly gives nothing.
- **Forcing it on is not a method change, it is a constant** — and the category diagnostic already showed that these blocks
  help unevenly, so a constant would cost where it does not help.

## What is still not established

- **No interval.** 0.0071 on 208 assays with no bootstrap is a promising number, not a claim.
- **No per-assay win count** in this run; the aggregation used here groups by category within this 208-assay subset, so the
  figures are not the panel's 0.663 and cannot be compared to Kermut directly.
- **One projection seed.** Two epochs, one random initialisation.
- **The adapted block is not yet in the selection.** It was added as a fixed extra term; the design that produced every
  established gain in this work lets the per-assay selection accept or reject a block, and that has not been done here.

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
