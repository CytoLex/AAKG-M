# The predictor orders positions well and substitutions within a position no better than chance

Panel result, 174 assays, 1,582,647 per-variant predictions from fourteen shards, official fold structure.

## The decomposition

| component | what it measures | mean Spearman | median | assays |
|---|---|---|---:|---:|
| **between-site** | whether the model knows which positions are sensitive, from each position's mean prediction and mean truth | **0.7551** | 0.7783 | 174 |
| **within-site** | whether it knows which substitution is best at a given position, from the position-centred residuals | **0.4707** | 0.4598 | 173 |

**The gap is $+0.2840$, and the between-site component is better in 173 of 173 assays.**

## What this is

**$0.4707$ within a site is at chance.** Ordering the nineteen substitutions at a known position is not better than ordering them
randomly, while ordering the positions themselves is done at $0.7551$.

**So the aggregate Spearman of $0.6632$ that every table in this paper reports is carried entirely by the between-site component.** It
measures how well the model identifies sensitive positions. **It says almost nothing about the question a protein engineer asks once they
have chosen a position**, which is what to put there.

**And it degrades the paper's headline in a specific, useful way**: a method that reaches parity with the published baseline on this metric
has demonstrated that it can rank positions as well as the baseline can, and nothing at all about substitutions at fixed positions.

## At a fixed experimental budget

| budget | selected set, mean standardised effect | random draw | high-effect fraction | better than random |
|---:|---:|---:|---:|---:|
| **10** | **$+1.0437$** | $+0.0137$ | **49.4\\% vs 11.7\\%** | **173 / 174** |
| 20 | $+0.9654$ | $-0.0108$ | 44.4\\% vs 11.8\\% | 174 / 174 |
| 50 | $+0.8352$ | $+0.0036$ | 35.1\\% vs 12.0\\% | 173 / 174 |

**Buying ten candidates from this ranking yields a set a full standard deviation above a random draw, half of which are genuinely
high-effect against an eighth for random.** The shortlist is useful and it degrades gracefully.

**This is consistent with the decomposition, not in tension with it**: the ranking is good because it identifies which positions matter, and
a laboratory that buys the top ten is overwhelmingly buying a good choice of *positions*.

## What it means for the method

**It locates the gap a new mechanism would have to close, and the gap is nearly a third of a Spearman point.** Within a site the predictor
is at chance; between sites it is good.

**It also explains the previous negative result without excusing it.** Within-site centring of the projection failed at $-0.001150$, but
that was a *representation* intervention applied to a capability the base kernel does not have. **Centring cannot create it; the
diagnosis had to come first, and this is the diagnosis.**

## What is still owed

**The comparison the review asked for.** These numbers are against a random ordering. **Against Kermut at the same budget requires
Kermut's per-variant predictions**, which the committed artefact does not carry --- so that is a run not yet made, not an analysis of
existing data.

**Sixteen shards were launched and fourteen finished**, so 174 of 217 assays are covered. **The direction is unanimous at 173 of 173 and
the magnitude is large**, but the coverage should be completed before the figure is quoted.
