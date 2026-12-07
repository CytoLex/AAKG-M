# The within-assay truncation curve: a suggestive shape on an unusable sample

The within-assay curve is the right test — the assay is fixed and only $n$ varies, which removes the confound the between-assay
comparison carries. It ran, and it produced too few assays to claim anything. Both facts are recorded.

## What it produced

Two runs, differing only in how many assays they started from. Gains are the full block set over the two-block base, with the
training labels truncated.

**Run A, 3 assays:**

| fraction | median $n_{train}$ | base | full | gain |
|---|---:|---:|---:|---:|
| 25% | 233 | 0.3216 | 0.3298 | +0.0082 |
| 50% | 467 | 0.3377 | 0.3542 | **+0.0165** |
| 100% | 934 | 0.3850 | 0.3905 | +0.0056 |

**Run B, 7 assays:**

| fraction | median $n_{train}$ | base | full | gain |
|---|---:|---:|---:|---:|
| 25% | 241 | 0.5422 | 0.5470 | +0.0047 |
| 50% | 482 | 0.5667 | 0.5733 | **+0.0067** |
| 100% | 965 | 0.5998 | 0.6009 | +0.0012 |

## Two things in that table are worth separating

**The sanity check passes.** The base score rises monotonically with the label fraction in both runs — $0.3216 \to 0.3377 \to
0.3850$ and $0.5422 \to 0.5667 \to 0.5998$. Truncating labels should weaken the base and it does, in the right direction and by a
plausible amount. **The harness is measuring what it claims to measure.**

**The gain is not monotone: it peaks at half the labels and falls at full labels.** That is an inverted U, and it has a mechanism
that reconciles it with the between-assay result: at 25\% there are too few labels for the *selection* to identify the right
component, at 50\% there is enough to select and the base is still weak enough to need the help, and at 100\% the base is strong
enough that the components add little. **Two different failures at the two ends, and a maximum in between.**

## Why it cannot be claimed

**Three and seven assays.** Every reported figure is an average over a handful, and the surviving assays are not a random sample:
they are the ones with enough variants and structural coverage to enter the harness at all, which is why the median $n_{train}$ at
full labels is 965 rather than the panel's ~2{,}000. **The eight assays available are the small ones.**

**The correlation statistics attached to those runs are meaningless at this size** — $\rho = -1.000$ over three assays is a
statement about three points. They are not reported as findings.

## What would make it a result

**About fifty assays across the size range.** The blocker is not compute now that variants are capped at 1{,}200; it is that the
harness drops assays for structural coverage and for having fewer than 200 joinable variants, and both filters bite hardest on
exactly the mid-size assays that would populate the curve.

**The fix is mechanical**: relax the structural requirement to the two-block fallback rather than skipping the assay, and lower
the joinable-variant floor. Neither changes what the curve means, because the base is measured in every case.

## What the paper says in the meantime

**Nothing changes.** The paper reports the between-assay relation with its per-category breakdown, because that one has 217 assays
behind it. The within-assay curve is recorded here as a suggestive shape with a plausible mechanism and an unacceptable sample, and
**the paper does not use it.**
