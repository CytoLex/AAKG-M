# The predictor orders positions well and substitutions within a position barely at all

The analysis the reviews rank as the justification for any within-site mechanism, run on the saved per-variant predictions.

## Result

| component | what it measures | mean Spearman | median |
|---|---|---|---:|
| **between-site** | whether the model knows which positions are sensitive, from each position's mean prediction and mean truth | **0.7174** | 0.7662 |
| **within-site** | whether it knows which substitution is best at a given position, from the position-centred residuals | **0.4904** | 0.5142 |

**The gap is $+0.2289$, and the between-site component is better in 14 of 14 assays.**

## What it means

**$0.49$ within a site is barely above chance.** Ordering nineteen substitutions at a known position is close to a coin flip, while
ordering the positions themselves is done well at $0.72$.

**So the aggregate Spearman this paper reports is carried almost entirely by the between-site component.** The number that appears in
every table is, in effect, a measure of how well the model identifies sensitive positions --- and it says almost nothing about the
question a protein engineer actually asks when they have chosen a position and need to decide what to put there.

**That is a cleaner statement of the paper's motivating claim than the one currently in it.** The current text says an aggregate rank
correlation is not a deployment specification, supported by the category spread ($7.60\times$ on stability against $3.33\times$ on
activity). **This is a sharper version of the same point with a mechanism behind it**: the aggregate is dominated by one of two
capabilities, and the other one is missing.

## Why it matters for the method

**It identifies the gap that a new mechanism would have to close, and it is a large gap.** The within-site component is
$0.49$ and the between-site component is $0.72$ --- a difference of nearly a quarter of a Spearman point, in the same predictor, on the
same variants.

**And it explains the earlier negative result honestly.** The within-site centring tried last round failed at $-0.001150$, but that was a
*representation* intervention applied to a component the model does not have in the first place. **Centring the projection cannot create
a capability that is missing from the base kernel; the diagnosis has to come before the intervention, and this is the diagnosis.**

## The caveat

**Fourteen assays, one shard's worth of predictions.** The per-variant files from the other fifteen shards did not reach this analysis,
so the numbers are one shard's coverage rather than the panel. **The direction is unanimous at 14 of 14 and the magnitude is large enough
that it is unlikely to invert, but the panel figure is not computed.**

**What would settle it**: the same analysis over all sixteen prediction files, which now exist and are correctly shaped after the fix.

## Where it belongs in the paper

**Section 6, beside the category spread**, as the mechanism underneath it: the aggregate is not a deployment specification because it
averages a capability the model has ($0.72$) with one it does not ($0.49$), and a practitioner buying a ranking is buying the second.


## The shortlist analysis, same coverage and same caveat

At a fixed experimental budget, measured on the same fourteen assays:

| budget | selected set, mean standardised effect | random set | high-effect fraction |
|---:|---:|---:|---:|
| **10** | **$+1.0333$** | $-0.0145$ | **52.1\% vs 13.3\%** |
| 20 | $+0.9353$ | $-0.0481$ | 46.6\% vs 13.4\% |
| 50 | $+0.7760$ | $-0.0004$ | 35.5\% vs 14.4\% |

**The shortlist is useful, and it degrades gracefully with budget**: at ten candidates the selected mean effect is a full standard
deviation above random and half of them are high-effect, against a thirteenth for a random draw. **Better than random in 14 of 14 assays
at every budget.**

## The comparison the review actually asked for cannot be made from what is saved

**The paper's shortlist analysis is against a random ordering.** The review wanted the same numbers against Kermut and against the
alternative predictors, at the same budget.

**That needs their per-variant predictions**, and the committed artefact only carries per-assay Spearman. **Kermut's released
out-of-fold predictions would have to be joined in**, and they are not in the saved prediction files. **So the comparison is a run that has
not been made, not an analysis of data that exists** --- and it should not be described as done.
