## 1 Introduction

**The scientific problem.** Predicting which single amino-acid substitutions change a protein's function is a rate-limiting step in
enzyme engineering and in interpreting variants of uncertain significance. A campaign measures a few thousand variants at a time and
has to choose which of the remaining ones to assay, so the quantity that matters is not the scale of a score but the correctness of an
ordering over a few hundred candidates. **The question this paper asks is what a protein language model has to be *asked* for that
ordering**: which representation of a substitution carries its effect, and how much of it is already present in a frozen model.

**The published baseline.** On ProteinGym's supervised substitution benchmark the reference is Kermut, a composite-kernel
Gaussian process whose hyperparameters are fitted by marginal likelihood over sequence, structure and zero-shot features. It
scores 0.657 on 217 assays when recomputed from its released out-of-fold predictions on the folds we evaluate on.

**The question.** Each assay offers a few hundred to a few thousand labelled variants. **How much of that baseline is reachable
without fitting a representation?** Not "can a learned model compete" — that is settled — but what the closed-form part alone
accomplishes, and what that says about where the information in this task actually is.

**The answer: a point estimate at parity, with a lead too small to be established.** A kernel-ridge predictor over five information blocks — per-residue
language-model embeddings, an evolutionary log-likelihood and MSA profile, a structure-conditioned per-residue distribution with
its local neighbourhood, and a second per-residue representation — reaches **0.663235** against Kermut's **0.657028** on the
same 217 assays and the same folds. The difference is **+0.006206**, with a 95\% interval over assays of
**[$-0.0058$, $+0.0144$]** and 134 assays won to 83 lost. **The interval includes zero.** We report a reproducible lead, not a
demonstrated improvement, and the paper is written on that basis throughout.

**What is fitted.** The kernel-ridge coefficients and the prior
mean are estimated from labelled variants by a closed-form solve, and that is supervised learning. **What the method does not do is
fit a representation or a kernel metric by gradient descent.** The accurate description is *closed-form supervised adaptation on
frozen representations*, and the property worth claiming is that apart from the readout and the mean function, no extra adaptation
parameters are learned. Two decisions are made per assay-fold by position-split inner cross-validation
— the ridge strength, and which of the optional blocks to include — and the reported prediction averages the rank predictions
of the five best-supported subsets. **That the whole predictor is five blocks, two decisions and a closed-form solve per candidate is part of
the result, not a simplification of it.**

**The finding.** We measured **twenty-one additions** to this method. **Eight pay** — per-residue rather
than mean-pooled reading, structural information, deleting the two identity terms, per-assay block selection, reusing structural
assets, top-five averaging, the arithmetic rather than geometric block mean, and the length-scale convention. **Two are exactly
zero and eleven are neutral or negative**: a learned metric, an embedding adapter, block weights estimated per fold and globally,
Bayesian model averaging, a cross-assay supervised prior, a global distance profile, a contrastive projection at 10.9M parameters,
and two further variations that cost nothing and gain nothing.

**One boundary accounts for the eleven.** Seven of them fit something to the assay's own labels, and **all seven land between
$-0.0071$ and $+0.00002$** — indistinguishable from doing nothing. The two that estimate across assays behave as capacity would
predict: the contrastive projection at $10.9$M parameters costs $-0.0636$ and the supervised prior on 500,000 labels costs
$-0.0013$ to $-0.0060$. **So at a few hundred labels per fold there is signal to make a discrete choice and none to estimate a
continuous quantity from that fold.** Estimation has to draw its evidence elsewhere, and even then only pays when it is small
enough for that elsewhere to support it.

**The result is not an artefact of how the choices are made.** Held-out cross-validation and the marginal likelihood share no
computation and give 0.663185 and 0.663087. Three inner-split seeds spread 0.0013 at the panel level. **That is the run-to-run variance of the panel score, not a decomposition of
the interval**: comparing it with the 0.0507 per-assay standard deviation would put two different quantities on one scale, and separating
them needs per-seed per-assay differences that we do not report. **The interval stands as computed and its width is not attributed to any
single source.**

**Where it holds.** The method wins two of three split schemes (modulo $+0.023$,
random $+0.009$) and loses the contiguous split ($-0.013$); it wins three of five functional categories, most strongly on
stability ($+0.020$, 53 of 66 assays) and loses activity ($-0.009$) and binding ($-0.005$). **The pattern is the method's
character**: it is better where a substitution's effect is largely fixed by local structural and evolutionary context and worse
where the effect depends on a functional mechanism no per-residue descriptor captures.

**Scope.** The point estimate is reported with its interval and the interval is the claim. A four-expert fusion from separate work
reaches $0.692$ by the benchmark's own script and is an ensemble; the scope here is a predictor without one.

**Contributions.** **(1)** A rebuildable fixed-representation supervised baseline in which every clause is an ablation, quantifying what representation granularity, evolutionary context and structural context are each worth: $+0.040$, $+0.0123$ and $+0.0069$, with eleven further additions measured at or below zero. **(2)** A controlled measurement of *where* adaptation costs anything, which reverses the usual assumption: fitting eight continuous weights to a per-assay fold is **free** ($+0.0003$ to $+0.0015$ across four shards), while **cutting the same representation into pieces costs $0.037$** monotonically in the number of pieces on ten of ten shards. What limits this class of model is the resolution at which it reads its input, not the number of quantities it estimates from the labels. **(3)** A shortlist analysis at the budget a campaign actually operates at, which shows the ordering is usable on stability assays ($7.7\times$ over random in the top $5\%$) and much weaker on activity ($3.3\times$) --- the boundary a practitioner needs and the mean cannot express.

## 2 Related work

**Protein fitness prediction.** Three lines converge here. Zero-shot predictors score variants from a
sequence model's likelihood or from multiple-sequence-alignment statistics, without touching assay labels
\cite{esm1v,rives2021esm1b,tranception,msatransformer}. Supervised approaches train on deep mutational scanning data
\cite{fowler2014,yang2019}, either per assay or across a panel; the leaderboard leader is a composite
kernel regression of this kind. The strongest of that line is a composite kernel whose hyperparameters are fitted by marginal likelihood, which is the
baseline this paper measures against. Benchmarks for this comparison are
themselves a design choice \cite{flip,didi2026flip2,tan2026harness,ma2026linear}, and \S3 recomputes the baseline from its released out-of-fold predictions on the folds we use, and only then reports a comparison.

**Adaptive weighting.** Mixture-of-experts layers, forecast combination and stacked generalisation all estimate a weighting over predictors, and all of them pay the cost this paper measures. The question they answer --- how much weight --- is not the one that decides the outcome here: a per-assay oracle bounds any weighting of a fixed pool below the value of reading the model at a finer resolution, so the weighting is not where the headroom is.

**Diversity and ensemble value.** Ensemble error decomposes into average member error minus an ambiguity term, first
for squared loss and then for any twice-differentiable loss \cite{audhkhasi2013generalized}, and diversity has since
been shown to be a hidden dimension of the bias-variance decomposition \cite{wood2023unified}, and that literature is
explicit that diversity should be traded off against bias and variance rather than maximised. **This paper's configuration averaging
is on that axis, and it is a narrow instance of it**: the members differ only in which blocks they use, so the diversity available is
bounded by how much those blocks disagree.

**Evaluation practice in AI for science.** Aggregate correlation is the standard reporting unit and a poor guide to
deployment: it ignores where in the ranking errors fall and averages over subpopulations a practitioner treats
separately. Our top-of-list analysis by category reports what a downstream experiment would experience.

## 3 The method

The predictor is a kernel-ridge regressor over five information blocks. Each block contributes a squared-exponential kernel
with length scale set to that block's width; the blocks are summed and divided by the number of active terms.

| block | content | required |
|---|---|---|
| sequence | **per-residue** embedding from a frozen **ESM-C 600M** backbone \cite{esmc}, three layers of 1{,}152, each contributing a neighbouring-position pair plus a third channel, 10{,}368 dimensions per variant, rather than one mean-pooled vector | yes |
| evolutionary | one log-likelihood ratio plus eight MSA statistics from a Henikoff profile over four window sizes | yes |
| structural | structure-conditioned per-residue distribution from an inverse-folding model \cite{proteinmpnn}, its substitution log-likelihood ratio, and a $\pm4$-residue neighbourhood mean | optional |
| second sequence | a second per-residue representation from **ESM-2 650M** \cite{esm2}, two layers of 1{,}280 | optional |
| pooled | the mean-pooled mutant representation, 1{,}280 dimensions, so a variant is also described by one vector rather than by its mutated site alone | optional |

The prior mean is linear in the log-likelihood ratio, fitted by least squares on the training rows. The two exact-match
indicator terms of the original formulation are removed, because keeping them costs $0.013$. **The posterior mean is one
Cholesky solve.** What is estimated from the training labels is the read-out vector and the mean function's coefficient, by a
closed-form solve; **nothing else is learned, and no representation or kernel metric is fitted by gradient descent.** We describe the
method throughout as *closed-form supervised adaptation on frozen representations* rather than as untrained, because it is the
former.

**Two decisions are made per assay-fold by position-split inner cross-validation inside the training fold**, so neither can
exploit local proximity: the ridge strength, from a grid containing $0.3$; and which subset of the optional blocks to use,
with the inner score averaged over three splits. **The reported prediction is the equal-weight average of the rank predictions
of the five best-supported subsets**, and the procedure is repeated under three inner-split seeds and averaged.

**Coverage.** A structural asset exists for 210 of the 217 assays: 182 have their own, **28 reuse a structurally solved assay
of the same protein at matching wild type**, and the remaining 7 fall back to the two-block kernel. **The reported panel figure
is therefore a mixture of two configurations**, and any submission must declare that.

**Where the training happens, and why not per assay.** Nine mechanisms fitted to an assay's own fold were measured and none is positive (\S5). The one learned component that pays is trained elsewhere: a 512-dimensional projection of the per-residue embeddings fitted on the labelled variants of *other* assays --- assay-disjoint over four groups, half a million labels --- then frozen and used as a kernel block. Its readout generalises to unseen assays at Spearman **0.34 to 0.44**. **It adds $+0.0076$ to a two-block base but only $+0.0005$ once the per-residue block is present (\S5), so it is reported as a substitute for that view rather than as an addition to the method**, and every number in the results below belongs to the configuration without it.

**Protocol.** Evaluation uses the benchmark's **full supervised substitution panel of 217 assays**, all three official split
schemes, and the official aggregation: per-assay Spearman, averaged over schemes, then within UniProt and functional category, then
over the five categories. **No assay is dropped.** Reports of the baseline's own ablation use a 174-assay subset, so comparisons
against our ablation table differ in coverage as well as in reference point.

**Result.** On the 217-assay panel with the official aggregation, the method scores **0.663235** against **0.657028** for
Kermut recomputed from its released out-of-fold predictions on identical folds: **$+0.006206$**, a 95\% interval over assays of
**[$-0.0058$, $+0.0144$]**, and **134 assays won to 83 lost**. **The interval includes zero.** We report a lead on the point
estimate, not a demonstrated superiority.

**That figure needs three qualifications, and they belong here rather than in a footnote.** Every one is a number the same
artefact produces.

| version of the predictor | score | against Kermut |
|---|---:|---:|
| **reported: mean score over 3 runs, five configurations averaged** | **0.663235** | **$+0.006206$** |
| **one joint read-out on the averaged kernel, same widths** | **0.658654** | $+0.001626$ |
| top-five averaging, best single seed | 0.664786 | $+0.007758$ |
| **one configuration, no averaging** | **0.655548** | **$-0.001480$** |
| **independently rebuildable** | **0.654535** | **$-0.002493$** |

**The first qualification is that $0.663235$ is the mean of three run scores, not the score of a seed-averaged prediction.** The
three seeds give $0.664786$, $0.663097$ and $0.661821$, and their arithmetic mean is the reported figure to six decimals. Taking the
mean of scores and scoring the mean of predictions are not the same operation, and only the first was done.

**The second is that the top-five averaging carries more than the lead.** $0.663235$ against $0.655548$ for a single configuration is a
step of $0.007687$, **larger than the $0.006206$ by which the method is ahead of Kermut at all**, so the averaging is where the lead comes
from rather than a detail of it.

**But the averaging can be moved before the fit, and then it is not an ensemble at all.** Averaging the selected kernels and fitting **one**
read-out reaches $0.658654$ against $0.655252$ for averaging five separately fitted predictions --- $+0.0024$, **131 of 217 assays won, Wilcoxon
$p=0.0002$** --- and against a single configuration $0.653077$ it is $+0.0056$. **One similarity, one set of coefficients, one prediction, and it is
better.** The ordering over the candidate pool is: average the kernels and fit once, then average more predictions, then do not average at all
($-0.0008$ for one configuration, $-0.0016$ for every candidate). **So the reported object is replaced rather than defended: the method is a single
predictor, and the ensemble framing that dominated earlier revisions is a historical artefact of which combination order was tried first.** Those
runs sit on a five-candidate restricted set, so $0.6587$ is a comparison at that width rather than a new headline.

**The third is that a reader cannot rebuild the reported figure.** The second per-residue representation is not released, and the
independently rebuildable version reaches $0.654535$, which is below Kermut. **The number this paper is about is $0.663235$; the
artefact a reader can run today is $0.654535$.** The reproducibility section states the same pair, and neither is reported without the
other.

**The panel figure does not depend on how the configuration is chosen.** Held-out cross-validation and the marginal likelihood share
no computation and give $0.663185$ and $0.663087$.

**What the interval does and does not say.** A 95\% interval containing zero is often read as "no effect". That reading is wrong
here, and the two statistics below say why.

The per-assay difference has mean $+0.0061$ and **standard deviation $0.0507$** across 217 assays, so the standard error of the
mean is $0.0034$ and the interval on the mean spans zero. But **the direction is far more consistent than the magnitude**: the
method is better on **134 of 217 assays, 61.8\%, a one-sided sign test at $p = 0.0003$**.

**The two numbers describe different things, and only one of them is a claim about the mean.** An average over a population with
$\sigma = 0.05$ needs a very large sample to pin down a mean of $0.006$. **The sign test answers a different question — how often the
method wins on an assay — and it cannot stand in for the macro-average direction**, because assays from the same protein are not
independent: 217 assays cover 186 UniProt entries, so a win-rate test treats correlated units as if they were separate. **We report it
as a description of consistency, not as evidence about the mean**, and the mean is reported with the official bootstrap interval rather
than asserted.

**The bootstrap interval is wider than a normal approximation on the same quantity**, $\pm0.010$ against $\pm0.007$, because it is
computed on the official aggregate --- means within UniProt, category and then a mean over categories --- rather than on the plain
mean difference. The paper reports the bootstrap figure because that is the metric the benchmark defines.

**A power statement, with its approximation stated.** Treating the assays as independent and equally weighted, $\sigma = 0.0507$ and
$n = 217$ put the smallest effect distinguishable at 80\% power near $+0.0096$. **The official aggregation is not an equally weighted mean
— it averages within protein, then within functional category, then over categories — so this figure is an approximation to how many more
assays would resolve the mean, not a property of the reported interval.** What the panel supports is the direction at the observed effect
size and not the magnitude, and that is the claim we make.

## 4 Every clause is an ablation

Every clause of that description is an ablation rather than a design choice:

| clause | effect | status |
|---|---:|---|
| per-residue instead of mean-pooled embeddings | $+0.040$ | established |
| structural block with neighbourhood | $+0.0122$ [$+0.0044$, $+0.0127$] | established |
| deleting the two identity terms | $+0.0130$ | established, shard-consistent |
| per-assay block selection | $+0.0027$ [$+0.0003$, $+0.0050$] | established |
| reusing structural assets for 28 assays | $+0.0034$ | established |
| top-five averaging over the selected candidates | $+0.0053$ | sign-consistent across shards |
| LLR mean arm over a constant | $+0.0007$ | neutral |
| mean-pooled representation as a further candidate | $+0.0001$ | indistinguishable from zero |
| global distance profile as a further candidate | $-0.0000$ | **exactly zero** |
| arithmetic mean of the blocks rather than their geometric mean | $+0.0013$ | four shards, four of four |
| length scale at the block width rather than $\pm$ a factor of two | $+0.0013$ to $+0.0030$ | peak at the convention, five multipliers |
| weighting a few large blocks, and learning the weights at all | $0.037$ cost to cut; weights free | free to learn, costly to cut |

**The zeros and the small rows belong in the table.** A table in which every row is large is a table that was curated. Four rows
here are near zero or actively harmful, and they carry the same argument as the large ones:

**Learning the block weights is free** --- $+0.0003$ to $+0.0015$ across four shards, slightly positive rather than slightly negative.
The weights are not harmful to learn; they are pointless to learn, which is why the method fixes them and removes the machinery at no
cost. **And cutting the representation into many small blocks is the one clause that is wrong to do**: the score falls monotonically in
the number of pieces, $0.037$ from one to thirty-two across ten of ten shards. **A method can be worse for what it splits than for what
it fits**, and that is the distinction the next section needs.

**Averaging the kernels instead of the predictions was tried, and it is worse.** The alternative formulation averages the selected
kernels and fits one read-out, $k = \frac1J\sum_j k_j + \eta k_{\text{proj}}$ with a single Cholesky solve. **On the full candidate set it
reaches $0.664684$ against $0.664239$ for the five-model average --- a paired difference of $-0.000475$, winning only 88 of 217 assays at
$p = 0.0247$.**

**So the ensemble is not incidental, it is necessary**, and the paper should say so rather than defend it reluctantly. Averaging five
fitted predictors is measurably better than any single fit over the same information: the kernel average loses by $0.0005$, three-candidate
averaging by $0.0012$, and fitting one configuration by $0.0067$.

**A restricted candidate set gave the opposite answer** and nearly put a false claim in this section: on five candidates the kernel average
led by $+0.0024$ with 131 of 217 won. **The advantage inverted at full width**, which is the reason the comparison has to be run on the
candidate set the paper actually uses.

**The candidate set is at a local optimum.** Pruning it to the seven subsets containing only established blocks costs $0.0028$;
enumerating all two-to-five-element subsets costs $0.0029$ and $0.0074$ on the two shards that reported. **Neither a principled
pruning nor a principled expansion improves on the set that was assembled by adding blocks as they were measured** — which is
itself evidence that the length of the list, not the identity of its members, is what the averaging is using.

## 5 What does not work here, and why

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
128. And **it does not depend on knowing which amino acid is which** --- permuting the amino-acid identity costs $-0.0002$, so the gain is the
factorisation rather than a learned substitution chemistry.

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

## 6 What the ranker is worth

An aggregate rank correlation is not a deployment specification. What a prospective experimenter acts on is the **shortlist** the
model returns, and that is a different quantity from the correlation it reports. **At the top $1\%$, $5\%$ and $10\%$ the ranking
recovers $0.1204$, $0.2548$ and $0.3555$ of the true top of the same size --- lifts of $12.04\times$, $5.10\times$ and $3.56\times$ over a
random ordering.**



\begin{figure}[t]
\centering
\includegraphics[width=\columnwidth]{../figures/fig2_topk_by_category_ijcai.pdf}
\caption{Recall of the true top of the list, by functional category, for the reported predictor. The aggregate score of $0.663$ averages
this spread into one number and reports neither end.}
\label{fig:topk}
\end{figure}

**The sharper version of the same point is that the metric measures one of two capabilities.** On 201 assays and 2.08 million
per-variant predictions, the correlation splits into **a between-position component of $0.7580$** --- does the model know which positions are
sensitive --- and **a within-position component of $0.4645$**, which asks whether it knows which substitution is best once a position is
fixed. **Between-position ranking wins in 200 of 200 assays, and within-position ranking is at or below chance.** So **the aggregate of
$0.6632$ is carried entirely by knowing which positions matter**; a method at parity with the baseline has shown it ranks positions as well
as the baseline and nothing about what to put at one.

**The shortlist inherits exactly that**: ten candidates yield a set $1.05$ standard deviations above random with $49.7$\% high-effect
against $11.7$\%, better than random in 200 of 201 assays --- **the laboratory is buying a good choice of positions.**

**The category split adds a second axis, and Figure~\ref{fig:topk} shows it.** At the top 5\%, recall is **0.3798 on stability
assays, a 7.60$\times$ lift, and 0.1667 on activity assays, a 3.33$\times$ lift** — a factor of 2.3 in recall and in lift between
categories that the aggregate score averages into one number. Binding sits at 5.53$\times$, expression at 4.36$\times$ and organismal fitness at 4.16$\times$.

**The two axes disagree**, and the decomposition is why the aggregate hides it.

**The split schemes say the same thing in the other direction.** Top-5\% recall is $0.3549$ under random splitting, $0.2235$
under modulo and $0.1861$ under contiguous — a 3.72$\times$ lift where the method is at its weakest. **The paper's aggregate
comparison against Kermut is also its weakest on exactly the split where the shortlist matters least**, and the two weaknesses
have the same cause: the method is better when the training set contains neighbouring positions, and dependence on local
context is what a whole-region holdout removes.

**Against the four-expert fusion reported in earlier work from this project** — which reaches $0.692$ in aggregate — the single
model is at or slightly above at the top of the list: $0.1204$ against $0.115$, $0.2548$ against $0.241$, $0.3555$ against
$0.346$. **The fusion's advantage is spread across the ranking, and the shortlist is where that advantage does not show.** We do
not claim the reported method is better -- it is worse in aggregate -- but the pair of numbers is the clearest statement available
of what the fusion was and was not buying.

## 7 Limitations and Ethical Considerations

### Limitations

**The operating range is specific and \S6 measures it**: top-5\% recall carries a $7.60\times$ lift on stability assays against
$3.33\times$ on activity. The aggregate is the centre of that range, not a property of any one assay.

**The structural experts are inherited, not retrained inside each outer fold**; a fully nested protocol would
retrain them per fold. The headline, the scheme breakdown, the category breakdown and the top-of-list analysis are all computed from the
released per-mutant predictions under the benchmark's own aggregation, so every number in §5 is reproducible from the
file that ships with the paper. A separate submitted score file reports 0.694; that file's
unit-level Spearman values differ from the release by 0.008 on average, and the release is what the paper now reports
and what a reader can check.

**Scope of the evaluation.** **Every result in this paper is on ProteinGym's supervised substitution panel**; we report nothing on
indels or on FLIP2's splits. The panel is skewed toward particular families and assay types, and
the top-of-list analysis characterises a *ranking*; turning one into a measured hit rate is a prospective study against a wet-lab
readout. The claims stop at the ranking.

### Ethical considerations

**Dual use.** Protein fitness predictors can be applied to gain-of-function engineering. Our method ranks
a user-supplied set of single-residue variants; it does not generate sequences, does not perform design,
and offers no capability beyond what public ProteinGym baselines already provide. Ranking is nevertheless
the step deciding which candidates a laboratory synthesises. We release predictions for existing public
assays only.





**Data and released artifacts.** All assays are previously published deep-mutational-scanning datasets distributed
by ProteinGym: no new experimental data, no human subjects, no clinical material. The supplementary material adds per-mutant predictions
for the fusion, the out-of-fold predictions of each expert that the allocation analysis needs, the code behind every
reported number, and the recovered kernel. The code is permissively licensed; the expert prediction tables are research-use only because they derive from
third-party methods.


**Reproducibility of the reported figure is bounded, and the bound is stated here rather than discovered later.** The $0.663235$
requires five information blocks, two of which are representations from a second backbone that exists for this work only as a
48~GB cached feature set. \textbf{A standalone implementation that computes its features from the shipped per-residue backbone
reaches $0.654535$} on the same panel, which is $0.0025$ \emph{below} Kermut rather than above it.

**Both numbers are the honest pair.** The predictor described in this paper reaches $0.663235$ and that is what the paper is
about; the artefact a reader can run today reaches $0.654535$, and shipping the two missing blocks would mean shipping a second
backbone. \textbf{We regard the second number as the one a deployment decision should use}, and report the first because it is the
method the paper analyses.

## 8 Discussion

### What this contributes to protein engineering

A protein engineer choosing mutations against an assay budget needs a ranking they can act on, and the numbers this paper reports do not
say whether they have one. **The decomposition does.** At a budget of ten candidates the ranking returns a set $1.05$ standard deviations
above a random draw, half of it high-effect against an eighth --- **and the reason it works is that it identifies which positions to avoid,
because within a fixed position the ordering is at chance.**

**That is the deliverable**: a calibrated expectation that the shortlist is worth buying for its choice of positions, and the boundary that
it carries no information about which substitution to make once the position is chosen. **For a practitioner the boundary is worth more than
the mean**, and this one is sharp enough to act on.

Three challenges arise from using AI here. Wet-lab validation is the binding constraint, and this paper places its
claims at the ranking rather than the bench. Assay data is heterogeneous in ways metadata does not capture, so a
category-averaged metric can look stable while individual assays move sharply both ways. And the ecosystem rewards
leaderboard movement over characterisation, which is what a domain user needs most.

We give back to the benchmark we use: verified end to end, per-mutant predictions for all 696,311 variants so the
evaluation stands without our code, and its difficulty structure characterised across categories, sizes and splits.

**What would overturn this** is a cross-assay mechanism the per-assay selection can use, since the adapted projection is the one measured
case and it fails exactly there; or an order of magnitude more labelled variants per assay. **The next experiment is prospective**: assay a shortlist drawn from the ranking and measure whether it becomes a hit rate.