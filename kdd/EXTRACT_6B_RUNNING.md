# The 6B extraction is running

One assay validated end to end, then the full panel launched across eight shards.

## The validated run

```
MAFG_MOUSE_Tsuboyama_2023_1K1V: 762 variants, sequence 41
d_model 2560, tokens 43, offset 2
saved .../feat6b/MAFG_MOUSE_Tsuboyama_2023_1K1V.pt  shape torch.Size([762, 23040])
EXTRACT_DONE
real  1m27.513s
```

**762 variants in 87 seconds is 8.7 per second**, so the panel's roughly 620,000 variants is about **20 hours single-threaded
and about 2.5 hours across the eight shards now running**. Output shape is `(n, 23040)` — nine blocks of the 6B's 2,560
dimensions — a drop-in replacement for the 600M cache's `(n, 10368)` main block.

## Three failures between "the model loads" and "the extraction works"

All three were the container, not the method:

1. **`Numpy is not available`** — this NVIDIA torch build refuses the image's numpy 2.5.5. Pinning `numpy<2` did not take,
   so the script was rewritten to stay in torch throughout and save with `torch.save`. That is the version that worked.
2. **Disk quota exceeded** — the 6B needs 25.4 GB and a stale legacy copy was holding 24 GB. Deleting it let the correct
   checkpoint finish in one attempt.
3. **The legacy checkpoint will not load at all** — `EvolutionaryScale/esmc-6b-2024-12` uses pre-alignment config field
   names, and the current library refuses it *even after the names are rewritten*. Only `biohub/ESMC-6B` works.

## What the comparison will need

**The block width changes from 10,368 to 23,040**, so the kernel's length scale — which is proportional to block width in this
model — and the ridge strength both have to be re-selected per fold. The comparison must be against the current model at
**its own best ridge**, not against a stale number, or the 6B will look better or worse for a reason that has nothing to do
with the backbone.

The same caution applies to the block count: the recipe fills nine blocks where eight are identified and one is a repeat of
the windowed difference. If chunk 0 turns out to matter, the 6B block would be nine-ninths wrong in the same way the 600M one
is eight-ninths right, and the comparison would be tilted against 6B by a small, unknown amount.

## What is being tested

**Not a new mechanism.** The kernel, the mean arm, the fit and the recipe are all unchanged. The single difference is that the
representation comes from a model with ten times the parameters. That is the only remaining lever in the campaign that has not
been measured, and the only one that changes what the model can see rather than how it combines what it already sees.

**Expected, and stated before the result**: about **+0.01**, extrapolated from the only within-family scale measurement
available, where a 4.3-fold increase in ESM-2 parameters was worth +0.0077 on 55 assays. That extrapolation is the least
certain number in the project and this run is what replaces it with a measurement.

**On the current result**: the method is at **0.663235 against Kermut's 0.657028 on identical folds, +0.006206 with a 95%
interval of [−0.0058, +0.0144]**. If the 6B adds even half of the expected gain, the interval stops containing zero and the
claim becomes a demonstrated improvement rather than a reproducible lead. If it adds nothing, the interval stays where it is
and the honest claim does not change.
