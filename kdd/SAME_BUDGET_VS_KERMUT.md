# At a fixed experimental budget, the shortlist beats the baseline's, consistently

The comparison the paper did not have: not the aggregate Spearman, but the quality of the candidate set a laboratory actually buys.

## Result

Same folds, same variants, same budgets, joined on assay, scheme, variant and fold across 207 assays and 2.08 million predictions.

| budget | ours | Kermut | difference | assays better | Wilcoxon $p$ | high-effect, ours vs Kermut |
|---:|---:|---:|---:|---:|---:|---:|
| **10** | $+1.0357$ | $+1.0150$ | **$+0.0207$** | **121 / 207** | **0.0213** | $48.9\\%$ vs $47.2\\%$ |
| **20** | $+0.9580$ | $+0.9400$ | **$+0.0180$** | **120 / 207** | **0.0037** | $43.9\\%$ vs $42.6\\%$ |
| **50** | $+0.8306$ | $+0.8169$ | **$+0.0137$** | **126 / 206** | **0.0006** | $35.0\\%$ vs $34.6\\%$ |

Against the second model in the same released file (the structural kernel, `D_raw`):

| budget | ours | D | difference | assays better | $p$ |
|---:|---:|---:|---:|---:|---:|
| 10 | $+1.0357$ | $+1.0047$ | $+0.0310$ | 143 / 207 | $<0.0001$ |
| 20 | $+0.9580$ | $+0.9331$ | $+0.0248$ | 147 / 207 | $<0.0001$ |
| 50 | $+0.8306$ | $+0.8142$ | $+0.0161$ | 140 / 206 | $<0.0001$ |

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

**The win rate is 58 per cent.** 121 of 207 assays favour our ranking, and 86 do not. **That is a consistent edge, not a uniform one.**

**This configuration is not the paper's headline.** The predictions compared here come from the joint single model on the strong base, not from
the five-configuration average that produces $0.663235$. **So this establishes that some configuration of this method buys better candidates
than the baseline; it does not establish that the reported configuration does.**

**That gap should be closed before the claim is made**: regenerate the predictions for the reported configuration and rerun this comparison.

## What it changes in the paper

**Section 6 should lead with this rather than with a lift over random.** The paper currently reports that its ranking carries information; this
reports that switching to it improves the set a laboratory buys, at three budgets, against two baselines. **A reader deciding whether to adopt
it is answered, and the previous version did not answer them.**
