# Can we move to a larger ESM-C?

**The current features are from ESM-C 600M. A larger one exists — ESM-C 6B — but the weights are only partly downloaded
and the featurisation recipe is not documented. So the answer is "yes in principle, blocked on two concrete things."**

## Which ESM-C is in use

The main block is 10,368 dimensions per variant, and **10,368 = 1,152 × 9 exactly**. ESM-C 600M has a hidden size of
1,152; ESM-C 300M has 960, and 10,368 / 960 = 10.8 is not an integer. So the cached features are 600M representations,
concatenated over nine of something — layers, most likely, though the recipe is not in the tree.

**The largest model in the ESM-C line is 6B, at a hidden size of 2,560.** That is the only larger option.

## What blocks it

| requirement | status |
|---|---|
| 6B weights, complete | **partial only** — `model_verified` is 1.3 GB and `model_parallel` 2.5 GB, against roughly 12 GB for a full 6B in bf16; `model/` holds a 19 MB `.part` file |
| download tooling | present — `parallel_download.py` and a venv tarball in the same directory |
| **featurisation recipe** | **not documented.** 10,368 = 1,152 × 9 tells us nine copies of the hidden state, not which nine, not pooling, not whether WT is concatenated as well |
| extraction pipeline | not in the tree — the producer of `features/esmc/*/block_*.pt` was never found |

## What it would cost, and what it should be expected to return

**Cost**: completing a ~12 GB download, reconstructing the featurisation by matching the existing 10,368-dimension cache,
then extracting over 217 assays and roughly two million variants with a 6B model. That is many GPU-hours and one interface
to reverse-engineer, and it is larger than everything else tried in this campaign combined.

**Expected return**: the only within-family scale measurement available is ESM-2 150M to 650M, where **a 4.3-fold increase
in parameters was worth +0.0077**. A 600M to 6B jump is tenfold, so a naive extrapolation lands near **+0.01** — the same
order as the representation choice's +0.040 divided by four, and comparable to the block additions that did not work.

**That is not nothing.** On a model that is 0.0020 short of the published leader, +0.01 would clear it comfortably. But it
is an extrapolation across a tenfold jump in one family using a 4.3-fold result from another, on 55 assays, and it is the
least certain number in this document.

## What to do about it

**The cheap first step is not the extraction, it is the recipe.** The existing 10,368-dimension cache can be reproduced
from a 600M model in the library that is already installed, and once a single assay matches bit-for-bit, the 6B extraction
is a mechanical change with a known input format. Without that, an extraction would produce features whose relationship to
the current ones is unknown, and any measured difference would conflate the backbone with the featurisation.

**So the order is:**

1. Reproduce one assay's 10,368-dimension block from ESM-C 600M and confirm it matches. This also settles whether "× 9" is
   layers, and which.
2. Complete the 6B download using the tooling already in `aakg_esmc_r9_offline`.
3. Extract 6B features with **the same** recipe, and swap only the `main` block.
4. Compare on the same kernel, ridge and assay set — the +0.0077 scale result is the benchmark to beat.

## The honest framing

This is the one remaining lever with real upside, because every other direction in this campaign has returned between
−0.015 and +0.007 and this one is untested rather than tested-and-negative. But it is a data-engineering project, not a
modelling change, and its expected value rests on extrapolating a small result across a large jump.
