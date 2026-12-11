The two zeros above were the first sign of something. **Eleven further additions were measured, and none of the eleven is
positive.** Nine are mechanisms a method of this kind would plausibly use; the other two are variations that cost nothing and gain
nothing.

| mechanism | source of the idea | effect |
|---|---|---:|
| learned low-rank metric (four implementation defects fixed) | deep kernel learning | $-0.0016$, 8 of 8 configurations negative |
| block weights estimated per fold | ensemble selection | $-0.0016$ |
| cross-assay supervised prior on 500{,}000 labels | meta-learning across tasks | $-0.0013$ to $-0.0060$ |
| spatial distance kernel | Kermut's own ablation | $-0.0016$ |

First, **the principled versions lose to the naive ones every time**: Bayesian model averaging over configurations lands
$0.0071$ *below* equal weighting of the top five, and the marginal-likelihood-selected configuration lands $0.0016$ below the
cross-validation-selected one. The extra machinery in each principled version must itself be estimated from the same small
sample.

Second, **the one mechanism that helped is the only one estimated outside the folds.** We trained a projection of the cached
per-site embeddings on the labelled variants of other assays — assay-disjoint over four groups, half a million labels,
per-assay-standardised targets — and froze it. Its scalar readout generalises to assays it never saw at Spearman $0.34$ to
$0.44$ across the four groups. **As a fixed extra kernel term on a two-block base --- sequence and evolutionary --- it adds
$+0.007{609}$ over 212 assays $[+0.006{626}, +0.008{592}]$, winning 189 of them** under equal weighting; the tabulated sweep below uses the
weighted form and gives $+0.007{405}$ at the same point, the difference being the denominator rather than the effect.

**Three controls decide what that number is worth, and all three were run**, on both a two-block base and one that includes the
per-residue view.

| $\eta$ | on `seq+evo`, trained | untrained | on `main+seq+evo`, trained | untrained |
|---:|---:|---:|---:|---:|
| 0.05 | $+0.001242$ | $+0.000386$ | $+0.000208$ | $+0.000033$ |
| 0.1 | $+0.002195$ | $+0.000679$ | $+0.000333$ | $-0.000006$ |
| 0.2 | $+0.003598$ | $+0.001139$ | $\mathbf{+0.000463}$ | $-0.000118$ |
| 1.0 | $+0.007405$ | $+0.002380$ | $+0.000214$ | $-0.001342$ |

**The trained projection is positive at every weight and the untrained one is negative at every weight above $0.05$ on the strong base**, and the
supervision gap grows monotonically with the weight on both. **So the effect is supervision and not the added distance geometry** --- at full
weight on the weak base, **68\%** of the gain is supervision.

**The weight is defined as $K_\eta=(K_{\mathrm{main}}+K_{\mathrm{seq}}+K_{\mathrm{evo}}+\eta K_P)/(3+\eta)$, so a coefficient of $0.2$ gives
the added block $6.25\%$ of the kernel and a coefficient of $1$ gives it $25\%$.**

**A block at a quarter of the kernel competes with the base and one at a sixteenth corrects it**, which is why the optimal coefficient is full
on a weak base and near $0.2$ on a strong one, and why the effect where the information already is comes to only $+0.000463$, just over one per cent
of what the per-residue view is worth.

**But offered to the per-assay selection as one more candidate, it gives $-0.0006$ and $-0.0009$ on the two shards measured.**

**A factored substitution term does not substitute, it adds.** The same ladder run again with a learned representation of the form
$u=q(t)\odot(v_b-v_a)$ --- the substitution entering only as a difference of amino-acid response vectors, modulated per coordinate by the frozen
site context --- against an ordinary linear projection of the same inputs, same kernel, same supervision, same folds:

| base | two blocks | $+$seq | $+$struct |
|---|---:|---:|---:|
| factored term minus ordinary projection | $+0.003987$ | $+0.004045$ | $+0.004248$ |

**The ordinary projection collapses across that ladder and this one does not** --- the first loses its gain when the base gains a block, the second
keeps it. On the 155-assay panel the factored term is **$+0.003744$ with a protein-clustered interval of $[+0.001615,+0.005786]$**, positive in
$99.9\%$ of resamples.

**Three controls fix what the gain is.** It is **$3.6\times$ larger within a position ($+0.0147$) than between positions ($+0.0041$)**, the
component this class of model is worst at. It **needs labels and position coverage**: $+0.0043$ at the full fold, $+0.0007$ at 512, $+0.00005$ at
128. **No claim is made about whether the amino-acid identity is used**: a global permutation of a learnable table is a relabelling rather than a control,
and the frozen-table and in-data-permutation variants that would settle it have not been run.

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

**Positive is a loss.** On the smallest folds estimating costs three points; on the largest the sign reverses and it is worth **$0.0095$**. Rank correlation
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

**And nineteen kernel weights learned through the exact predictor are worth a small positive point estimate with no established gain.** Nineteen parameters, one non-negative weight per block,
applied to the block's kernel; the gradient of a held-out ranking loss flows through the Cholesky solve of the deployed predictor itself
rather than through a proxy. Over six shards and 55 held-out assays the change is **$+0.0017$ with a standard error of $0.0008$**, four of six shards
positive, and a sign test on four of six gives $p=0.34$ --- **a small positive point estimate with no established cross-protein
gain, not a measured zero and not reported as a gain.** It is, however, the only learned component in this work
that is not negative, and the reason is that the others learned a representation *alongside* the predictor while this one is trained
*through* it, and that is the difference worth noting: the question is not whether to train but what the training target is.
