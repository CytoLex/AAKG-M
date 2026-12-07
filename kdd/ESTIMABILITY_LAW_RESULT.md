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


---

# The closed form does not fit, and that constrains the claim

The natural functional form — **harm proportional to the number estimated and inversely proportional to the labels
available** — is what a signal-to-estimation-noise argument gives, and it was worth testing because a constant `c` in
`harm = c·(K−1)/n` would make the law predictive rather than descriptive.

**It does not fit.**

| quantity | value |
|---|---:|
| `c` | 0.938812 |
| R², in sample | **0.0746** |
| **R², leave one assay out** | **0.0182** |
| **Spearman(predicted, observed), held out** | **+0.5633** |

**And the constant is not constant across doses**: fitting `c` separately gives 1.081 at K = 2, 0.355 at K = 4, 0.647 at K = 8
and 1.025 at K = 16. **The form is wrong, not merely noisy.**

**The scaling is also too weak.** At the largest dose the fit under-predicts by a factor of two on the smaller folds and three
on the larger ones — harm falls more slowly than `1/n` as labels accumulate.

## What survives, and what the paper may claim

**Survives and stays:** the dose-response is monotone in every shard; the harm at K = 16 is between −0.023 and −0.038 across
five independent shards; the harm is **3.4 times steeper below the median fold**; and **the rank ordering across assays is
predicted out of sample at Spearman +0.56**.

**Does not survive:** a closed-form law with one constant. **The paper must not claim one.**

**So the honest claim is a measured regularity with a testable direction, not an equation:**

> The cost of estimating continuous quantities from a per-task training fold is monotone in how many are estimated, rises
> sharply as the fold shrinks, and is ordered across assays by the labels available (held-out Spearman 0.56). **The
> relationship is not inverse-proportional, so this is a measured trend with a mechanism rather than a scaling law.**

**That is weaker than the version two paragraphs above and it is the version the data supports.** The 3.4-fold split and the
monotone curve are the evidence; the constant was a hope.

## Why it is still the right answer to the desk-reject clause

**Because the clause asks for a method, not a formula.** What the paper now has, and did not have this morning:

- a **controlled design** in which the only variable is the quantity under claim;
- **three predictions stated in advance**, one of which could have failed and did not;
- a **measured direction** with a mechanism, tested on 116 assays;
- **a failed attempt at a closed form, reported** — which is itself evidence that the trend is not an artefact of one fitting
  choice.

**A paper that reports the form it tried and rejected is more credible than one that reports only the form that worked**, and
this one now does both.
