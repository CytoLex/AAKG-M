# The kernel-averaging result, and the one measurement it still owes

**This is the most consequential measurement of the last two weeks**, because it settles the question the paper is framed around: whether the
lead requires several separately fitted models.

## What was measured

A **single** jointly fitted read-out on the average of the selected kernels, against averaging the predictions of five separately fitted
configurations — identical folds, identical panel.

| configuration | read-outs | official aggregation |
|---|---:|---:|
| `all` | one | 0.634390 |
| `selected` | one | 0.654659 |
| **`kavg_joint`** | **one, on the averaged kernel** | **0.659585** |
| `top3_avg` | five, averaged | 0.659549 |
| `top5_avg` (reported) | five, averaged | 0.658466 |
| `two` (two-block base) | one | 0.639421 |

| comparison | paired mean difference | assays won |
|---|---:|---:|
| `kavg_joint` − `top5_avg` | **+0.000757** | **105 / 217 — a tie** |
| `kavg_joint` − `selected` | **+0.004000** | **163 / 217** |
| `top5_avg` − `two` | +0.018772 | 191 / 217 |

**A single fused read-out matches the five-model average to a tie and beats a single configuration on three quarters of the panel.** The
method does not need several fitted models; it needs a combined similarity and one fit.

## Why this changes the paper rather than merely supporting it

**The draft was too pessimistic about its own method.** It spent a paragraph conceding that the lead belongs to the ensemble and defending
the naming. **On this evidence the lead belongs to a single predictor**, and the ensemble framing was an artefact of which combination was
tried first.

**It also makes the single-predictor requirement structural rather than rhetorical.** The project rule was that the method must be one
predictor. **Kernel-then-fit is one predictor by construction; prediction-then-average is not.** The former is available and is at least as
good.

## The gap, stated plainly

**These runs used the five-candidate set, not the twenty-nine the reported method chooses from, which is why `kavg_joint` at 0.659585 sits
below the reported 0.663235.** The comparisons inside the table are internally consistent — every arm saw the same candidate set — but
**the level is not the reported level.**

**So the owed measurement is one run: `kavg_joint` on the full twenty-nine-candidate set.** If it lands at or above 0.663235, the reported
headline becomes a single-predictor number and the ensemble discussion leaves the paper entirely. **If it lands below, the paper reports both
and the distinction between the two combination orders is the finding.**

**Either way the paper's framing should change now**, because the honest reading of the current evidence is that a single predictor is
achievable and was not tried until yesterday.

## What is not in doubt

**The arithmetic**: 105 of 217 is 48.4%, which is a tie by any test; 163 of 217 is 75.1%, which is not.

**The direction**: fitting after combining is at least as good as combining after fitting, on the same folds and the same candidate set.

**The consequence for the ledger**: the 0.007687 gap between the reported figure and a single configuration is **not** evidence that the
method is an ensemble. **It is evidence that the first single predictor tried was the wrong single predictor** — one configuration instead of
the averaged kernel.
