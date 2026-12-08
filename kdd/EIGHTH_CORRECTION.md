# My "sixth confound" was not one, and retracting it restores a valid result

Two documents ago I claimed the dose-response was contaminated because each of the K groups used its own width as its kernel
length scale. **That claim is wrong**, and this retracts it.

## The arithmetic that settles it

Standardising every dimension to unit variance makes the expected squared distance between two variants **2d** in a d-dimensional
block. A Gaussian kernel with length scale `L` then gives a typical value of `exp(−2d / 2L) = exp(−d/L)`.

| K | group width | length scale = group width | length scale pinned to 9,128 |
|---:|---:|---:|---:|
| 1 | 9,128 | 0.368 | 0.368 |
| 8 | 1,141 | 0.368 | **0.883** |
| 32 | 285 | 0.368 | **0.969** |

**Unpinned, the typical kernel value is 0.368 at every K** — the "resolution" of the kernel relative to the data is constant, which
is exactly what a fair comparison requires. **Pinned, it rises toward 1**, so the Gram matrix approaches a matrix of ones and the
kernel degenerates into a constant.

**That is what the pinned run showed**: scores collapse at every K > 1 — 0.5709 → 0.4493 on shard 0, 0.6711 → 0.4756 on shard 180
— **which is the signature of a degenerate kernel, not of an estimation cost.** I read a collapse as evidence of a confound when it
was evidence that my fix broke the thing it was meant to protect.

## What is restored

**The dose-response stands**: monotone from K = 1 to K = 32, −0.037 on 189 assays, negative in ten of ten shards, strictly monotone
from K = 4 upward in all ten. **The retraction was wrong and the result was valid.**

**And the two-arm result stands too**, but its scope is narrower than I described:

| statistic | value | scope |
|---|---|---|
| full-panel harm at K = 8 | −0.010 | 189 assays |
| harm at K = 8 on large assays | ≈ 0 | assays with ≥3,200 variants per fold |

**Both are correct and they are not in conflict** — they are different panels, and the difference is itself the capacity signal:
**the same number of estimated weights costs −0.010 on the full panel and nothing on the large assays.**

## What that does to the capacity question

**The direct within-assay test cannot answer it on this panel.** To compare a fold at 3,200 labels against one at 800, an assay
needs ≥3,200 variants per fold — **and gating on that selects exactly the large assays, which are the ones where the harm is
already zero.** The experiment was structurally unable to see a capacity effect: it looked for a cost that only exists where the
gate excludes.

**The indirect evidence points the capacity way**: harm is larger on the panel that includes small assays (−0.010) than on the
subset of large ones (≈0), for the same K.

**What would answer it properly**: hold the assay fixed and compare K = 8 against K = 1 **at low label counts only**, on assays
that are naturally small. That is a different experiment and it has not been run.

## The count, corrected

| # | event | status |
|---:|---|---|
| 1–5 | removed confounds | real |
| 6 | **"length scale proportional to group width"** | **not a confound — retracted** |
| 7 | missing control arm made the label sweep a learning curve | real |

**Six real confounds, one false positive, and the false positive was mine.**

**The lesson is the same one and it now cuts both ways**: the previous document said six of seven confounds were caught because a
different experiment disagreed. **This one was caught because the "fix" made everything dramatically worse** — a repair that
degrades every condition is not a repair. **An implausible result is a signal whether it is a result or a correction to one.**
