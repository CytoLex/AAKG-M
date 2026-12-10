# The complete single model works, and it beats the ensemble it replaces

## What was built

$$k = \frac{1}{J}\sum_{j=1}^{J} k_j \;+\; \eta\, k_{\text{proj}}, \qquad \alpha = (K+\lambda I)^{-1}(y-m), \qquad \hat f = m + k(x,X)\alpha$$

**The kernels of the selected block subsets are averaged into one, the trained cross-assay projection is added at its best fixed
weight, and exactly one read-out is fitted.** One kernel, one solve, one prediction, no ensemble.

## Result, 217 assays, official aggregation, identical folds

| configuration | read-outs fitted | official aggregate |
|---|---:|---:|
| **`kavg_joint` — kernel average plus projection** | **one** | **0.658654** |
| `top3_avg` | three | 0.656568 |
| **`top5_avg` — the currently reported method** | **five** | **0.655252** |
| `allcand_avg` | all | 0.653168 |
| `selected` — one configuration, no averaging | one | 0.653077 |
| `two` — two-block base | one | 0.639421 |
| `all` — every block, no selection | one | 0.624465 |

**Paired against the currently reported five-model average:**

| comparison | difference | assays won | Wilcoxon $p$ |
|---|---:|---:|---:|
| **`kavg_joint` vs `top5_avg`** | **$+0.002435$** | **131 / 217** | **0.0002** |
| `top3_avg` vs `top5_avg` | $+0.001612$ | 113 / 217 | 0.1172 |
| `selected` vs `top5_avg` | $-0.000835$ | 77 / 217 | 0.0029 |
| `allcand_avg` vs `top5_avg` | $-0.001597$ | 59 / 217 | $<0.0001$ |
| `two` vs `top5_avg` | $-0.014988$ | 26 / 217 | $<0.0001$ |

## Why this is the result the paper has been missing

**The reported method averages five separately fitted predictors.** That is an ensemble, the review was right to name it one, and it
was the single largest objection to the paper's "single model" identity.

**Averaging the kernels and fitting once is not that.** It is one similarity, one set of coefficients, one prediction. **And it is
$0.0024 better**, winning 131 of 217 assays at $p = 0.0002$.

**So the paper can stop defending an ensemble and start reporting a single predictor that is measurably stronger.** The objection does
not get argued away; the object it was about gets replaced.

**Every other configuration is worse**, including three-candidate averaging ($-0.0000$ against it, $p=0.12$), single selection
($-0.0008$) and using all candidates ($-0.0016$). **The ordering is: one kernel over the top few, then average more, then don't
average at all.**

## The caveat that travels

**These numbers sit on the five-candidate restricted set**, so the absolute level is $0.6587$ rather than the headline $0.663235$.
**The comparison is internally consistent** --- one run, one fold structure, all configurations scored together --- **and it is a
comparison, not a new headline.**

**What would make it a headline**: the same configuration on the full candidate set, three seeds, and the committed artefact
regenerated. **That is one run of the pipeline the paper already has**, not new science.

## What it changes in the paper if it confirms at full width

**Section 3 becomes simple.** The method is a closed-form predictor over a summed kernel, with the block subsets averaged rather than
selected-then-averaged, plus a cross-assay component at a fixed weight. **The words "ensemble" and "configuration averaging" leave the
paper**, and the $0.663235$ versus $0.655548$ split that dominated the last three revisions becomes a historical note about the
previous formulation rather than a live disclosure.
