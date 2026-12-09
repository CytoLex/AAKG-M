# Averaging the kernels and fitting once matches averaging the predictions

The reviewer's most direct question: **if the lead comes from combining five separately fitted models, does it survive when the
combination happens before the fit?** A single jointly fitted readout on an averaged kernel is a single predictor in the ordinary
sense; averaging five fitted predictions is not.

## Measured, on identical folds

| configuration | final read-out | official aggregation | vs the reported method |
|---|---|---:|---:|
| `all` | one | 0.634390 | |
| `selected` | one | 0.654659 | |
| **`kavg_joint`** | **one, on the averaged kernel** | **0.659585** | **$+0.000757$** |
| `top3_avg` | five, averaged | 0.659549 | |
| `top5_avg` (reported) | five, averaged | 0.658466 | — |
| `two` (two-block base) | one | 0.639421 | |

**Paired comparisons on 217 assays:**

| comparison | mean difference | assays won | sd |
|---|---:|---:|---:|
| `kavg_joint` − `top5_avg` | **$+0.000757$** | 105 / 217 | 0.0102 |
| `kavg_joint` − `selected` | **$+0.004000$** | **163 / 217** | 0.0160 |
| `top5_avg` − `two` | $+0.018772$ | 191 / 217 | 0.0278 |

## What it establishes

**The gain survives the reduction to a single readout.** Averaging the selected kernels and fitting once reaches $0.659585$ against
$0.658466$ for averaging five fitted predictions --- **a difference of $0.0008$ with 105 wins of 217, which is a tie, not a loss.**

**And it is a clear gain over picking one configuration**: $+0.004000$ with **163 of 217 assays won**, three quarters. So the method
does not need several fitted models to beat a single choice; **a single model on a combined similarity does it**, and slightly better.

**That is the answer the paper needs**, because it means the reported advantage can be carried by a predictor that fits one read-out.
The ensemble framing in the current draft is therefore **too pessimistic about the method**, not too generous.

## The caveat that must travel

**These runs used the five-candidate set, not the twenty-nine.** The pairwise comparisons are internally consistent --- all six
configurations come from the same folds and the same runs --- but the absolute numbers are on a restricted candidate space, which is
why $0.6596$ here is below the $0.6632$ headline. **The comparison is valid; the level is not the reported level.**

**A confirmation on the full candidate set is running and was killed for queue reasons**, so this is currently one measurement on a
restricted set. **It is enough to justify building the single-predictor version; it is not enough to replace the headline.**

## What changes in the paper if this confirms at full width

**The method becomes a single predictor and the paper gets stronger, not weaker.** The honest statement would be:

> The prediction is taken from one kernel-ridge fit on a similarity obtained by averaging the kernels of the five best-supported block
> subsets. Separate fits per subset are a variant that performs no better; the single fit is what the paper reports.

**That removes the ensemble objection entirely and makes the "single model" framing the user wants true by construction rather than by
argument.**

## What must be checked before that statement is written

**One measurement on a restricted candidate set is not the basis for changing the headline.** The confirmation needs the full
twenty-nine-candidate set, the same three seeds, and the same paired statistics. **Until then this is recorded as a strong preliminary
that changes what the paper should claim, not as the claim itself.**
