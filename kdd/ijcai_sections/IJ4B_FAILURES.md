The two zeros above were the first sign of something. **Eleven further additions were measured, and none of the eleven is
positive.** Nine are mechanisms a method of this kind would plausibly use; the other two are variations that cost nothing and gain
nothing.

| mechanism | source of the idea | effect |
|---|---|---:|
| learned low-rank metric (four implementation defects fixed) | deep kernel learning | $-0.0016$, 8 of 8 configurations negative |
| block weights estimated per fold | ensemble selection | $-0.0016$ |
| cross-assay supervised prior on 500{,}000 labels | meta-learning across tasks | $-0.0013$ to $-0.0060$ |
| spatial distance kernel | Kermut's own ablation | $-0.0016$ |

**The pattern is not monotone in parameter count, and pretending otherwise would be easy and wrong.** The adapter at $10^4$
parameters lands at $+0.00002$, which is better than the three-parameter block weights at $-0.0016$; the ordering by capacity is
not the ordering by cost. **What does separate the table is where each mechanism estimates from.** Seven of the nine fit something to the assay's own labels,
and **all seven land between $-0.0071$ and $+0.00002$** --- indistinguishable from doing nothing. The two that estimate across
assays behave as capacity would predict: the contrastive projection at $10.9$M parameters costs $-0.0636$, and the supervised
prior on 500{,}000 labels costs $-0.0013$ to $-0.0060$. **So the defensible statement is narrower than "monotone in capacity" and it is the one the data support**: at a few hundred to a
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
$0.44$ across the four groups. **As a fixed extra kernel term on a two-block base --- sequence and evolutionary --- it adds
$+0.007609$ over 212 assays $[+0.006626, +0.008592]$, winning 189 of them.**

**Two controls decide what that number is worth, and both were run.** An **untrained** projection of the same width and architecture adds
**$+0.002173$** $[+0.001635, +0.002711]$: part of the gain is the added distance geometry, and **71\% of it is supervision.** And
**adding the per-residue block collapses it to $+0.000506$, $[-0.000006, +0.001017]$, 110 of 212** --- a factor of fifteen. **The
projection is not an addition to this method; it is a substitute for what the per-residue block already supplies**, which is why it pays on
a base that lacks that view and not on a base that has it.

**But offered to the per-assay selection as one more candidate, it gives $-0.0006$ and $-0.0009$ on the two shards measured.**
The block carries transferable information and **this method's decision machinery cannot identify it**, because the inner split
over a few hundred variants is exactly the judgement that failed for three block weights. **Forcing it on is a constant rather
than a method**, and the category decomposition shows these blocks help unevenly, so a constant would cost where it does not
help. It is not that these mechanisms are wrong; several are standard and well motivated. It is that
a supervised protein-fitness task with a few hundred labels per assay supports a discrete choice and not an estimate, and the
one positive exception is the one that respects that boundary by learning elsewhere.

The one capacity increase that is not negative is on the other side of the ledger. **Replacing the frozen 600M backbone with a
6B one — ten times the parameters in the same position, same recipe — is worth $+0.005$ over 73 assays**, and the sign is
stable at three of four matched kernel length scales, so it is not a smoothing artefact. **Ten times the parameters is worth
less than the side block ($+0.0123$), less than the structural context ($+0.0069$), and an eighth of reading the model
per-residue ($+0.040$).** A larger *model* is not a larger *idea*.

**The same panel then says where the budget is paid.** The mechanisms above were all fitted per assay, and most assays here carry a few
hundred to a few thousand labels --- so the question is not whether fitting is accurate but whether it can be afforded at that size.
Measuring a single mechanism at **every assay's own fold size**, against the identical model with no weight estimated, the cost of
estimating **eight** block weights is monotone in the labels available:

| fold size | labels, median | cost of 8 weights |
|---|---:|---:|
| smallest quartile | 712 | **$+0.0308$** |
| second | 1,072 | $+0.0195$ |
| third | 1,899 | $+0.0093$ |
| largest quartile | 6,367 | $-0.0095$ |

**Positive is a loss.** On the smallest folds, estimating costs three points; on the largest it costs nothing. Rank correlation
between label count and cost is $-0.572$, $-0.512$, $-0.533$ and $-0.501$ across four independent shards, all $p<0.001$, and the
ordering is monotone in every one of them. **And the cost grows with the number estimated**: from a single weight to thirty-two, the
same panel loses $0.037$ in every one of ten shards.

**The components compared above are all fitted per assay, and most assays here carry a few hundred to a few thousand labels --- the
quartile where that cost is highest.**

**A controlled version of that test, with the base kernel held fixed, revises what the comparison above can claim.** It does not
isolate adaptation freedom from geometry: cutting a representation into pieces changes the *kernel*, not merely how many weights are
fitted to it, and most of the $0.037$ is that change. So the question was asked again with ten base kernels built once and adaptation a
weighting $w_j(\theta)=\mathrm{softmax}(w_{0j}\exp((B_d\theta)_j))$ over a **fixed nested basis**, chosen so that $\theta=0$ returns the
uniform kernel exactly for every $d$ --- $d$ changes how many directions adaptation may move in and nothing else, and $d=0$ is no
adaptation.

| training labels | $d=1$ | $d=2$ | $d=4$ |
|---:|---:|---:|---:|
| 128 | $-0.00063$ | $-0.00132$ | $-0.00180$ |
| 512 | $-0.00045$ | $-0.00059$ | $-0.00135$ |
| **full fold** | $-0.00015$ | $-0.00032$ | $-0.00074$ |

**Across 60 cells --- four shards, five budgets, three direction counts --- 59 are negative and one is $+0.00007$.** **The deficit is
small at every budget and it shrinks as the budget grows**: from 128 labels to the full fold it narrows by **$+0.00048$, $+0.00100$ and
$+0.00106$** at $d = 1, 2, 4$ --- **76\%, 76\% and 59\% of the original loss.** **So more labels do relieve it**, consistently in
direction across all three freedom settings, and two of the three lose three quarters of the deficit. What they do not do, inside the
range measured, is make it **positive**: every full-fold estimate is still below zero. **And the direction count moves monotonically in
the wrong direction** --- $d = 4$ worse than $d = 2$ worse than $d = 1$ at every budget, which says the extra freedom is not being used
well rather than not being affordable.

**And a supervised encoder trained through the exact predictor lands at zero.** Nineteen parameters, one non-negative weight per block,
applied to the block's kernel; the gradient of a held-out ranking loss flows through the Cholesky solve of the deployed predictor itself
rather than through a proxy. Over six shards and 55 held-out assays the change is **$+0.0017$ with a standard error of $0.0008$**, four of six shards
positive, and a sign test on four of six gives $p=0.34$ --- **a small positive point estimate with no established cross-protein
gain, not a measured zero and not reported as a gain.** It is, however, the only learned component in this work
that is not negative, and the reason is that the others learned a representation *alongside* the predictor while this one is trained
*through* it, and that is the difference worth noting: the question is not whether to train but what the training target is.
