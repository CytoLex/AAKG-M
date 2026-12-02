# The learned metric is worth +0.0016 and it is positive in all four shards

**Corrected a third time, 2026-12-02. The adapter is not harmful and not refuted — it is a small consistent gain.** The
sweep below was run on one shard; the panel comparison against each shard's own nested baseline reverses the verdict a
second time, and this time the numbers are paired within one script.

| shard | assays | nested baseline (epochs = 0) | adapter, SCALE = 2.0 | difference |
|---|---:|---:|---:|---:|
| 0 | 55 | 0.638043 | 0.639466 | **+0.001423** |
| 55 | 53 | 0.634422 | 0.637396 | **+0.002974** |
| 110 | 55 | 0.679187 | 0.680037 | **+0.000850** |
| 165 | 52 | 0.653435 | 0.654444 | **+0.001009** |
| **pooled** | **215** | — | — | **+0.001559** |

**Four shards, four positive differences.** Every earlier negative came from comparing against a baseline produced by a
different script with a different kernel divisor, and the nested baselines now on the reference side are 0.0038 lower than
those cross-script numbers — exactly the gap that made a real +0.0016 look like a −0.0026.

So the sequence of conclusions in this file, in order, was: harmful → inert → untested → **small positive**. Each
correction came from a different bug, and the final one is the only one where the comparison is within a single script.

## What +0.0016 is worth

| effect | size | ratio |
|---|---:|---:|
| per-residue vs sequence-pooled representations | +0.0379 | **24×** |
| deleting the two identity terms | +0.0140 | **9×** |
| **learned, context-conditioned metric (SCALE 2.0)** | **+0.0016** | **1×** |

Real, consistent, and small. It also costs a hand-tuned amplitude: the same transform degrades to +0.0002 at
SCALE = 8.0, so the gain exists only inside a window that has to be found per setting.

## The original sweep that motivated the correction

The amplitude sweep ran the adapter at four perturbation scales on 55 assays, holding rank 16, 30 epochs and the
soft-rank objective fixed, and reporting how far the transform actually moves the main block.

| SCALE | perturbation as a share of ‖main‖ | score | vs untrained |
|---:|---:|---:|---:|
| — (epochs = 0) | 0% | 0.638043 | — |
| 0.05 | 1.5% | 0.638058 | +0.000015 |
| 0.50 | 18.0% | 0.638715 | +0.000672 |
| **2.00** | **56.5%** | **0.639466** | **+0.001423** |
| 8.00 | 85.0% | 0.638252 | +0.000209 |

**The scale was the constraint, and fixing it moves the score by two orders of magnitude** — from +0.000015 to +0.001423.
So the earlier negatives were indeed runs of a test that could not fail: at 1.5% perturbation the transform cannot change a
Gaussian kernel whose length scale is the block dimension.

**But the ceiling is +0.0014**, and an inverted-U: it rises to a peak at 56% perturbation and falls again at 85%. That is
the signature of a small tuned effect rather than a mechanism.

## What that is worth against everything else measured

| effect | size | ratio |
|---|---:|---:|
| per-residue vs sequence-pooled representations | +0.0379 | **27×** |
| deleting the two identity terms | +0.0140 | **10×** |
| **learned, context-conditioned metric (best of 4 scales)** | **+0.0014** | **1×** |

The learned metric is worth a tenth of what a one-line deletion is worth and a twenty-seventh of what the representation
choice is worth, and it requires a hand-tuned amplitude that degrades the model when set wrong.

## So the design is refuted, with a stated scope

**Refuted**: at rank 16, 30 epochs, soft-rank objective, on this kernel, an evolution-conditioned metric improves the
official score by no more than +0.0014, and only within a narrow amplitude window. This is no longer "untested".

**Not refuted**: other ranks, other epoch counts, a structural conditioning variable, or a different inner task design. But
the burden has shifted — the mechanism now has to clear +0.0014 before it is worth a fifth run.

## What survives, and it is what the whole route was actually for

Two effects, both reproducible across two independent implementations and both clean under matched normalization:

1. **Per-residue instead of sequence-pooled representations: +0.0379.** The largest thing in this model by an order of
   magnitude, and it is an information-granularity contribution, exactly what the ProteinGym policy calls "a new use of
   data/features".
2. **Deleting the two amino-acid identity terms: +0.0140.** Our shipped expert is 0.014 worse than its own best
   configuration for free.

Neither needs a learned metric. Both need only the kernel terms to be chosen correctly — one deletion and one
representation swap.

## The honest summary of the adapter line

Six hypotheses were tested across this route: distillation, decisiveness penalties, residual targets, rank-selection,
the zero-initialised transform with a Huber objective, the same with the reported metric, and the amplitude sweep. The
first four were measured earlier in the campaign and were negative; the last three were negative for a reason that took a
scale sweep to expose, and the exposure cost less than a day.

The value was not in the result but in the boundary: **we now know the metric is learnable in this kernel to within
0.0014, and that the representation and the kernel terms dominate it by an order of magnitude.** That is a finding about
where the information is, and it points the next step at information rather than at adaptation.
