# At a fixed experimental budget, the shortlist beats the baseline's, consistently

The comparison the paper did not have: not the aggregate Spearman, but the quality of the candidate set a laboratory actually buys.

## Result

Same folds, same variants, same budgets, joined on assay, scheme, variant and fold across 201 assays and 2.08 million predictions.

| budget | ours | Kermut | difference | assays better | Wilcoxon $p$ | high-effect, ours vs Kermut |
|---:|---:|---:|---:|---:|---:|---:|
| **10** | $+1.0514$ | $+1.0265$ | **$+0.0249$** | **120 / 201** | **0.0059** | $49.7\\%$ vs $48.0\\%$ |
| **20** | $+0.9738$ | $+0.9541$ | **$+0.0197$** | **118 / 201** | **0.0020** | $44.7\\%$ vs $43.3\\%$ |
| **50** | $+0.8468$ | $+0.8335$ | **$+0.0134$** | **122 / 201** | **0.0013** | $35.6\\%$ vs $35.0\\%$ |

Against the second model in the same released file (the structural kernel, `D_raw`):

| budget | ours | D | difference | assays better | $p$ |
|---:|---:|---:|---:|---:|---:|
| 10 | $+1.0514$ | $+1.0176$ | $+0.0338$ | 142 / 201 | $<0.0001$ |
| 20 | $+0.9738$ | $+0.9485$ | $+0.0252$ | 145 / 201 | $<0.0001$ |
| 50 | $+0.8468$ | $+0.8308$ | $+0.0161$ | 140 / 201 | $<0.0001$ |

**The values are mean standardised effect of the selected set**, so $+1.05$ means the ten candidates a laboratory buys average about a standard
deviation above the assay mean, against $+1.03$ for the candidates Kermut's ranking would pick.

## Why this result matters more than the aggregate

**Every other comparison in this paper is on Spearman, where the lead is $+0.0062$ with an interval that spans zero.** **This one is on the
quantity a laboratory spends money on, it is positive at every budget, and it is significant at $p<0.01$ at every budget.**

**The reason it can be positive while the aggregate is marginal is the decomposition**: the aggregate is carried by ranking positions, and
both models rank positions well. **The shortlist asks a slightly different question --- which candidates survive into the top few --- and there
our ranking is genuinely better at every set size.**

## The honest limits

**The effects are small.** $+0.025$ standard deviations on a $+1.05$ baseline is a two per cent relative improvement in the quality of a
purchased set. **It is real and consistent, and it is not a transformation.**

**The win rate is 60 per cent.** 120 of 201 assays favour our ranking, and 81 do not. **That is a consistent edge, not a uniform one.**

**This configuration is not the paper's headline.** The predictions compared here come from the joint single model on the strong base, not from
the five-configuration average that produces $0.663235$. **So this establishes that some configuration of this method buys better candidates
than the baseline; it does not establish that the reported configuration does.**

**That gap should be closed before the claim is made**: regenerate the predictions for the reported configuration and rerun this comparison.

## What it changes in the paper

**Section 6 should lead with this rather than with a lift over random.** The paper currently reports that its ranking carries information; this
reports that switching to it improves the set a laboratory buys, at three budgets, against two baselines. **A reader deciding whether to adopt
it is answered, and the previous version did not answer them.**
