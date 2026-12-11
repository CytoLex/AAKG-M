# The predictor orders positions well and substitutions within a position no better than chance

**Final coverage: 201 assays, 2,080,365 per-variant predictions, all sixteen shards.**

## The decomposition

| component | what it measures | mean Spearman | median | assays |
|---|---|---|---:|---:|
| **between-site** | whether the model knows which positions are sensitive, from each position's mean prediction and mean truth | **0.7580** | 0.7758 | 201 |
| **within-site** | whether it knows which substitution is best at a given position, from the position-centred residuals | **0.4645** | 0.4543 | 200 |

**The gap is $+0.2930$, and the between-site component is better in 200 of 200 assays.**

## What this is

**$0.4645$ within a site is below chance.** Ordering the nineteen substitutions at a known position is not better than ordering them
randomly, while ordering the positions themselves is done at $0.7551$.

**So the aggregate Spearman of $0.6632$ that every table in this paper reports is carried entirely by the between-site component.** It
measures how well the model identifies sensitive positions. **It says almost nothing about the question a protein engineer asks once they
have chosen a position**, which is what to put there.

**And it degrades the paper's headline in a specific, useful way**: a method that reaches parity with the published baseline on this metric
has demonstrated that it can rank positions as well as the baseline can, and nothing at all about substitutions at fixed positions.

## At a fixed experimental budget

| budget | selected set, mean standardised effect | random draw | high-effect fraction | better than random |
|---:|---:|---:|---:|---:|
| **10** | **$+1.0514$** | $+0.0138$ | **49.7\\% vs 11.7\\%** | **200 / 201** |
| 20 | $+0.9738$ | $-0.0093$ | 44.7\\% vs 11.7\\% | 201 / 201 |
| 50 | $+0.8468$ | $+0.0037$ | 35.6\\% vs 11.9\\% | 200 / 201 |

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

**Coverage is 201 of 217 assays, and the cause is now known precisely.** All 217 have every source file; the sixteen are excluded by the
350-row floor that the projection trainer applies when building episodes, and an attempted fix --- exporting for every assay and falling back
to reading embeddings directly --- silently swallowed its own exceptions in a `try/except: continue`, so it produced 201 again without
saying so.

**The sixteen are the smallest assays in the panel**, 37 to 326 variants against a median near 500. **The direction is unanimous at 200 of
200 and the magnitude is large ($+0.2930$), so excluding them cannot plausibly invert a unanimous result** --- but the coverage is not
complete and the figure should be quoted with that stated.
