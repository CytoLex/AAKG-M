# Estimation is free. What the last two weeks measured was the cost of cutting the representation

**Definitive, four shards.** Hold the pieces fixed at eight and vary only **how many of the eight weights are estimated**, leaving the
rest at the uniform 1/8. The kernel, the panel, the folds and the length scale are identical across conditions — the only thing that
changes is the number of continuous quantities fitted.

| shard | nothing estimated | 2 estimated | 4 estimated | 8 estimated |
|---|---:|---:|---:|---:|
| ne-0 | 0.660721 | **+0.000747** | **+0.001316** | **+0.001209** |
| ne-20 | 0.674826 | +0.000996 | +0.001018 | +0.001490 |
| ne-40 | 0.677293 | +0.000854 | +0.000816 | +0.000888 |
| ne-60 | 0.699510 | +0.000572 | +0.000689 | +0.000332 |

**Every difference is positive and every one is smaller than 0.0015.** Estimating eight continuous weights, by inner cross-validation
over a candidate set, costs **nothing** — it is very slightly better than estimating none, which is what a working estimator should
look like.

## What that means for everything measured before it

**The comparison that produced the "cost of estimating" was K = 1 against K = 8.** At K = 1 the block is a single piece; at K = 8 it is
**cut into eight pieces** and eight weights are fitted to them. **Two things change at once, and this experiment shows which one
matters**: fixing the cut at eight pieces and varying the estimation from zero to eight moves the score by +0.001.

**So the −0.010 on the full panel, the −0.049 on the smallest-fold quartile, the monotone dose-response from K = 1 to K = 32, and the
sublinear exponent of 0.71 — all of them were measuring how far the representation was cut into pieces, not how many quantities were
estimated.**

## The capacity finding survives with a corrected name

**The fold-size dependence is still real**: the penalty from cutting is larger where the fold is small (Spearman −0.37 to −0.50, four
shards, p < 0.01). **What changes is the mechanism.**

**Not "supervision is too thin to support estimating a weight"** — estimating is free, as just measured.

**But "supervision is too thin to support a kernel on a small piece"** — a sub-kernel over 1,141 dimensions has an effectively smaller
sample than one over 9,128, and with few labels that matters more. **That is a statement about kernel resolution, not about parameter
fitting**, and it is consistent with every number in this line.

## The lesson, which is the tenth correction and the largest

**A design that varies two things at once will be attributed to whichever one the story already names.** Cutting and estimating were
inseparable in every previous experiment because estimating K weights requires K pieces. **The fix was not a better confound check; it
was a design in which the two could differ**, and it took one run.

**The pattern across all ten**: nine were confounds in how the numbers were produced or read, and every single one was caught by an
experiment whose *design* differed, never by re-examining the analysis of the experiment that had it. **The analysis was correct every
time.**

## What the paper can now say, and it is much less

**Three measured claims survive, none of them about estimation:**

1. **Cutting the representation into pieces costs score**, monotonically in how many pieces, on ten of ten shards.
2. **The cost of cutting is larger where the fold is small** (Spearman −0.37 to −0.50).
3. **Estimating weights is free** (+0.0003 to +0.0015 across four shards), so the cost in 1 and 2 is kernel resolution, not fitting.

**That is a statement about how a composite kernel should be built, and it is a more useful one than the estimability story it replaces**:
*if you are going to weight sub-blocks, weight a small number of large blocks, because the penalty comes from the cutting and not from
the fitting.* **Which is precisely what the final method does — and this is the first time that choice has been measured rather than
assumed.**
