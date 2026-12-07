# The dose-response on the full panel, with one mechanism ruled out

## The curve, 189 assays, valid design

| weights estimated | score | change from none |
|---:|---:|---:|
| **1 (none)** | **0.645206** | — |
| 2 | 0.643805 | −0.001401 |
| 4 | 0.641140 | −0.004066 |
| 8 | 0.635116 | −0.010090 |
| 16 | 0.624286 | −0.020920 |
| **32** | **0.608398** | **−0.036808** |

**Monotone at every dose on 189 assays, from a splitter that cannot degenerate** — the block is divided by dimension and every
group is asserted non-empty before use.

**This replaces the retracted curve**, whose headline came from seven empty groups each contributing a constant kernel. The shape
is the same and the magnitude at K = 16 is smaller (−0.021 against the retracted −0.030); **the fall at K = 32 is larger than
anything the buggy version measured, because the buggy version could not go past 16 at all.**

## Search is not the mechanism

Holding K = 8 and the labels fixed, and varying only **how many candidate weight vectors the inner-CV search examines**:

| shard | 5 candidates | 20 | 60 | spread |
|---|---:|---:|---:|---:|
| mk-20 | 0.619217 | 0.620703 | 0.620450 | **0.0015** |
| mk-40 | 0.645305 | 0.645605 | 0.644905 | **0.0007** |

**Flat, in both shards, at the same assays and the same folds.** If the cost of estimating were the cost of searching — the argmax of
a noisy inner criterion over a candidate set — tripling the candidate set would have moved the score. **It moves by less than two
thousandths.**

**This is a clean negative on a mechanism the paper was going to propose**, and it is worth as much as a positive: it removes the
explanation the retracted section was built on.

## The capacity sweep, and why its first version was uninterpretable

**The first capacity sweep silently changed the assay panel.** Label counts of 800, 1,600 and 3,200 were applied to every fold that
could support them, so the 3,200 point was computed on 60–90 folds — **only the largest assays** — while the 800 point had 244–251.
**Comparing them is comparing different panels.**

**Fixed version running**: the capacity sweep is now gated so that a fold contributes to **every** label count or to none, which
makes the comparison within-assay.

**That is the fifth distinct confound this project has had to remove** — after the ÷4 normalisation, the cross-script baseline, the
selection-versus-forcing gap, and the empty groups. **The pattern is consistent: the analysis is usually right about the numbers it
is given, and the failure is in what the numbers are.**

## What the paper can carry today

**Two measured facts and one open question:**

1. **Estimating continuous block weights costs score monotonically, −0.037 from none to thirty-two, on 189 assays.**
2. **The cost is not the search over candidates** — tripling the set moves the score by under 0.002.
3. **Whether it is estimation noise from too few labels per weight is unresolved**, and the measurement that would settle it is
   running on a design that holds the assay panel fixed.

**A paper that can say those three things is stronger than one that claimed a closed form**: it has a curve, a mechanism ruled out,
and a named experiment for the mechanism that is left.
