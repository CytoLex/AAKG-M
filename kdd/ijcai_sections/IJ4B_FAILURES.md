The two zeros above were the first sign of something. **Eleven further additions were measured, and none of the eleven is
positive.** Nine are mechanisms a method of this kind would plausibly use; the other two are variations that cost nothing and gain
nothing.

| mechanism | source of the idea | effect |
|---|---|---:|
| marginal likelihood for configuration selection | GP regression theory | $-0.0001$ |
| Bayesian model averaging over configurations | Bayesian model selection | $-0.0071$ |
| learned low-rank metric (four implementation defects fixed) | deep kernel learning | $-0.0016$, 8 of 8 configurations negative |
| embedding-level adapter, zero-initialised | residual adapters | $+0.00002$ |
| block weights estimated per fold | ensemble selection | $-0.0016$ |
| block weights estimated globally | hierarchical shrinkage | $-0.0014$ |
| cross-assay supervised prior on 500{,}000 labels | meta-learning across tasks | $-0.0013$ to $-0.0060$ |
| spatial distance kernel | Kermut's own ablation | $-0.0016$ |
| contrastive projection across assays, 10.9M parameters | cross-assay representation learning | $-0.0636$ |

**The pattern is not monotone in parameter count, and pretending otherwise would be easy and wrong.** The adapter at $10^4$
parameters lands at $+0.00002$, which is better than the three-parameter block weights at $-0.0016$; the ordering by capacity is
not the ordering by cost.

**What does separate the table is where each mechanism estimates from.** Seven of the nine fit something to the assay's own labels,
and **all seven land between $-0.0071$ and $+0.00002$** --- indistinguishable from doing nothing. The two that estimate across
assays behave as capacity would predict: the contrastive projection at $10.9$M parameters costs $-0.0636$, and the supervised
prior on 500{,}000 labels costs $-0.0013$ to $-0.0060$.

**So the defensible statement is narrower than "monotone in capacity" and it is the one the data support**: at a few hundred to a
few thousand labelled variants per fold there is signal to make a discrete choice and none to estimate a continuous quantity
**from that fold**. Estimation has to draw its evidence from elsewhere, and even then it only pays if it is small enough to be
supported by what "elsewhere" provides --- which is what the $10.9$M contrastive result shows failing.

**Two results make that more than a narrative.**

First, **the principled versions lose to the naive ones every time**: Bayesian model averaging over configurations lands
$0.0071$ *below* equal weighting of the top five, and the marginal-likelihood-selected configuration lands $0.0016$ below the
cross-validation-selected one. The extra machinery in each principled version must itself be estimated from the same small
sample.

Second, **the one mechanism that helped is the only one estimated outside the folds.** We trained a projection of the cached
per-site embeddings on the labelled variants of other assays — assay-disjoint over four groups, half a million labels,
per-assay-standardised targets — and froze it. Its scalar readout generalises to assays it never saw at Spearman $0.34$ to
$0.44$ across the four groups, and as a fixed extra kernel term it adds **$+0.0071$** on the method's own blocks over 208
assays.

**But offered to the per-assay selection as one more candidate, it gives $-0.0006$ and $-0.0009$ on the two shards measured.**
The block carries transferable information and **this method's decision machinery cannot identify it**, because the inner split
over a few hundred variants is exactly the judgement that failed for three block weights. **Forcing it on is a constant rather
than a method**, and the category decomposition shows these blocks help unevenly, so a constant would cost where it does not
help.

**That is the paper's finding.** It is not that these mechanisms are wrong; several are standard and well motivated. It is that
a supervised protein-fitness task with a few hundred labels per assay supports a discrete choice and not an estimate, and the
one positive exception is the one that respects that boundary by learning elsewhere.

The one capacity increase that is not negative is on the other side of the ledger. **Replacing the frozen 600M backbone with a
6B one — ten times the parameters in the same position, same recipe — is worth $+0.005$ over 73 assays**, and the sign is
stable at three of four matched kernel length scales, so it is not a smoothing artefact. **Ten times the parameters is worth
less than the side block ($+0.0123$), less than the structural context ($+0.0069$), and an eighth of reading the model
per-residue ($+0.040$).** A larger *model* is not a larger *idea*.

**Does the value of a component scale with the label budget?** The bias-variance account above makes a prediction: if a component's
cost is a variance growing as $k/n$, then **more labels should make components more valuable**, and the same account predicts that
the number a method can support grows too. We can test the second half. Across the panel the per-assay selection chooses more
blocks as the training fold grows (2.51, 2.76, 3.30, 3.66 across quartiles), which is the predicted direction.

The first half does not come out as predicted, and the way it fails is more informative than a confirmation. Comparing the best
configuration against the two-block base across 217 assays, the advantage **falls** with assay size ($\rho=-0.204$, and $-0.207$
after collapsing to one row per UniProt over 186 units). The reason is that the base model's strength is not held constant: with
few labels it is weak and there is more for additional blocks to repair.

**But that pooled figure is a mixture, and reporting it alone would be the mistake this paper is about.** By functional category
the correlation runs both ways: $-0.323$ on activity ($n=43$) and $-0.253$ on expression ($n=18$), against $+0.189$ on
organisational fitness ($n=77$) and $+0.145$ on stability ($n=66$).

**So the relation between a component's value and the label budget is not a property of the component either** --- and that is the
sharpest form of the finding this paper reports. A component's value is assay-specific, which is why per-assay selection beats
global weights ($+0.0027$ against $-0.0014$), why cross-assay shrinkage of the selection statistic has nothing to stand on, and
why a method that decides rather than estimates is the right shape for this problem. **We report the negative and the
heterogeneity together, because the heterogeneity is the result.**

**One part of the budget is not heterogeneous, and it is the part that pays.** Measure a single mechanism at every assay's own fold
size, against the identical model with no weight estimated, and the cost of estimating **eight** block weights is monotone in the
labels available:

| fold size | labels, median | cost of estimating eight weights |
|---|---:|---:|
| smallest quartile | 712 | **$+0.0308$** |
| second | 1,072 | $+0.0195$ |
| third | 1,899 | $+0.0093$ |
| largest quartile | 6,367 | $-0.0095$ |

**Positive is a loss.** On the smallest folds, estimating costs three points; on the largest it costs nothing. Rank correlation
between label count and cost is $-0.572$, $-0.512$, $-0.533$ and $-0.501$ across four independent shards, all $p<0.001$, and the
ordering is monotone in every one of them. **And the cost grows with the number estimated**: from a single weight to thirty-two, the
same panel loses $0.037$ in every one of ten shards.

**This is the paper's one mechanism, and its scope is exactly the benchmark's regime.** The components compared above are all fitted
per assay, and most assays here carry a few hundred to a few thousand labels --- the quartile where estimating is most expensive.
**They were not badly designed; they were paid for in the currency that was scarcest.**
