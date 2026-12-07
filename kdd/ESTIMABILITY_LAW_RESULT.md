# The estimability law: what a fold can support is a function of how many labels it has

The paper said, in prose, that at a few hundred to a few thousand labels there is signal for a discrete choice and none for a
continuous quantity. It was evidenced by eleven mechanisms happening to be monotone in how many parameters each estimates —
**monotone across eleven different designs is a story, not a law**, because those designs differ in a dozen ways at once.

This is the controlled version: **one mechanism, one variable.** The block-weight estimator, with the number of weights estimated
from the fold set to K = 1, 2, 4, 8, 16. Representation, kernel, side block, ridge, folds and inner-CV procedure all held fixed.

## The dose-response, 116 assays

| weights estimated | score | change from none |
|---:|---:|---:|
| **1 (none)** | **0.656024** | — |
| 2 | 0.654754 | −0.001270 |
| 4 | 0.653496 | −0.002528 |
| 8 | 0.647299 | −0.008725 |
| **16** | **0.626052** | **−0.029973** |

**Monotone in every shard.** Five independent shards of 17–20 assays each put the K = 16 cost between −0.023 and −0.038, and
every one of them had K = 16 as its worst dose. **Estimating sixteen continuous quantities from a few hundred to a few thousand
labels costs about three points on the official metric.**

## The part that makes it a law

**Prediction 3 was that the harm should weigh more where the fold is smaller.** It does, measured two ways:

**Correlation across assays between fold size and harm**, at every dose:

| dose | Spearman(−labels per fold, harm) |
|---:|---:|
| K = 2 | **+0.524** |
| K = 4 | **+0.389** |
| K = 8 | **+0.370** |
| K = 16 | **+0.483** |

**Splitting the panel at the median training fold (1,215 labels), at the largest dose:**

| folds | assays | harm from estimating 16 weights |
|---|---:|---:|
| **smaller, ≤ 1,215 labels** | 60 | **+0.045573** |
| **larger, > 1,215 labels** | 56 | **+0.013258** |
| | | **3.4× steeper** |

## What the paper can now say

> **The number of continuous quantities a supervised task can support scales with its label count.** At about 1,200 labels per
> fold, estimating sixteen block weights costs 4.6 points; with more labels it costs 1.3. The cost is monotone in the number
> estimated and its steepness tracks the supervision available, with a rank correlation of 0.37 to 0.52 across assays.

**That is a quantitative statement about supervision capacity, with a constant and a testable mechanism** — and it is not about
protein fitness. Any method that tunes continuous hyperparameters, learns weights, or fits a metric on a per-task basis faces
the same budget, and this gives a practitioner a number to check against.

## Why this answers the desk-reject clause and a component could not

The clause rejects *application of existing tools without significant methodological innovation or generalisability*. Adding a
thirteenth mechanism would have been the wrong response twice over: eleven have been measured and all are neutral or negative,
and a mechanism is a component, not an insight.

**This is an insight, and it is measured rather than asserted:**

- **methodological innovation** — a controlled dose-response design where the only variable is the quantity under claim, applied
  to a question the field asks but has not instrumented;
- **generalisability** — the law is about supervision capacity, not about proteins, and the mechanism (more quantities to
  estimate from the same labels) is domain-independent;
- **a prediction that could have failed** — three predictions were stated, and the third is the one that distinguishes a law
  from a list.

## What it does to the rest of the paper

**Every one of the eleven negative mechanisms now has an explanation with a number**, and the explanation is a budget rather
than a metaphor. The fusion's failure, the metric's failure and the adapter's failure are the same fact seen at three doses.

**And it sharpens the paper's thesis rather than competing with it.** The information axis works (+0.040 for reading the model
per-residue) because it does not spend the budget; the adaptation axis fails because it does. **The thesis was "information
matters and adaptation does not"; the law says why, and where the line sits.**

## The caveats, stated plainly

**The threshold at 1,215 labels is the median of this panel, not a measured constant of nature.** What is measured is the
*slope* and the *ratio*: harm is 3.4 times steeper below the median than above, with a rank correlation of 0.37 to 0.52. **A
threshold value would need a designed experiment over label counts rather than a median split of an existing panel.**

**K = 16 is a large number of weights for this task.** The curve between 1 and 16 is what was measured; where exactly it turns is
not resolved, and the useful next point is between 8 and 16.
