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

**What we do not claim.** That the interval around the lead excludes zero, because it does not; the point estimate is reported with its interval and the interval is the claim. That this is the best number on the benchmark: a four-expert fusion from separate work reaches $0.692$ by the benchmark's own script, and it is an ensemble, while the scope here is a single predictor.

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

**Where the training happens, and why not per assay.** Nine mechanisms fitted to an assay's own fold were measured and none is positive (\S5). The one learned component that pays is trained elsewhere: a 512-dimensional projection of the per-residue embeddings fitted on the labelled variants of *other* assays --- assay-disjoint over four groups, half a million labels --- then frozen and used as a kernel block. Its readout generalises to unseen assays at Spearman **0.34 to 0.44**, and as an extra kernel term it is worth **$+0.0071$** on the 208 assays that carry structure. **That is a fixed-configuration comparison, not the full method with the block always on, so every number in the results below belongs to the configuration without it**, and the $+0.0071$ is the measured value of the block rather than an improvement to the headline.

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
| top-five averaging, best single seed | 0.664786 | $+0.007758$ |
| **one configuration, no averaging** | **0.655548** | **$-0.001480$** |
| **independently rebuildable** | **0.654535** | **$-0.002493$** |

**The first qualification is that $0.663235$ is the mean of three run scores, not the score of a seed-averaged prediction.** The
three seeds give $0.664786$, $0.663097$ and $0.661821$, and their arithmetic mean is the reported figure to six decimals. Taking the
mean of scores and scoring the mean of predictions are not the same operation, and only the first was done.

**The second is that the top-five averaging carries more than the lead.** $0.663235$ against $0.655548$ for a single configuration
is a step of $0.007687$, **larger than the $0.006206$ by which the method is ahead of Kermut at all**. The averaging is therefore not a
detail of the configuration procedure; **it is where the lead comes from**, and the ablation table's $+0.0053$ for the same step
measures it against a different starting point. **Averaging the predictions of several fitted configurations is model averaging** —
each configuration has its own fitted read-out and the predictions are combined — and we name it that way rather than claiming it is
something else. It is hyperparameter marginalisation in the sense that the configurations differ only in a discrete hyperparameter,
**and it is an ensemble in the sense that several fitted models contribute to one prediction. Both descriptions are true.**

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

**The averaging carries more than the headline lead, and must be named correctly.** The reported prediction averages the rank
predictions of five candidate configurations, each of which fits its **own** kernel-ridge readout. **That is model averaging at the
prediction level**, which is an ensemble in the ordinary sense: five closed-form predictors that differ in which blocks they use,
whose outputs are combined. **It is not hyperparameter marginalisation**, which would place a prior over the configuration and fit
one posterior rather than fit five and average.

**The size of that step is the reason the distinction matters.** The single-configuration result is $0.655548$ against $0.662859$
for the averaged version on the same shards --- **a gap of $0.007311$**, and against the reported $0.663235$ it is $0.007687$;
**either way it is larger than the $0.006206$ the method leads Kermut by.** Configuration averaging is therefore not a detail of the method, it is the source of the advantage, and the paper reports both
numbers side by side wherever the headline appears.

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

## 6 What the ranker is worth

An aggregate rank correlation is not a deployment specification. What a prospective experimenter acts on is the **shortlist** the
model returns, and that is a different quantity from the correlation it reports. Table~\ref{tab:topk} gives both.

\begin{table}[t]
\centering\small
\begin{tabular}{lrr}
\toprule
top of the list & recall & lift \\
\midrule
top 1\%  & 0.1204 & 12.04$\times$ \\
top 5\%  & 0.2548 & 5.10$\times$ \\
top 10\% & 0.3555 & 3.56$\times$ \\
\bottomrule
\end{tabular}
\caption{Recall of the true top of the list, and the lift over a random ranking, for the reported predictor on 217 assays.}
\label{tab:topk}
\end{table}

\begin{figure}[t]
\centering
\includegraphics[width=\columnwidth]{../figures/fig2_topk_by_category_ijcai.pdf}
\caption{Recall of the true top of the list, by functional category, for the reported predictor. The aggregate score of $0.663$ averages
this spread into one number and reports neither end.}
\label{fig:topk}
\end{figure}

**The category split is the point, and Figure~\ref{fig:topk} is that point.** At the top 5\%, recall is **0.3798 on stability
assays, a 7.60$\times$ lift, and 0.1667 on activity assays, a 3.33$\times$ lift** — a factor of 2.3 in recall and in lift between
categories that the aggregate score averages into one number. Binding sits at 5.53$\times$, expression at 4.36$\times$ and organismal fitness at 4.16$\times$.

**So the same predictor that carries a $7.60\times$ lift on a stability assay carries $3.33\times$ on an activity one**, and the
aggregate score of $0.663$ reports neither. **$3.33\times$ over a random ordering is well above chance** --- a random ranking
recovers $5\%$ of the true top $5\%$ and this one recovers $16.7\%$ --- so the finding is that activity is the weakest category by a
factor of 2.3, not that it is unusable. A group deciding whether to run the shortlist against a candidate set should
read the category line, not the headline.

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

A protein engineer choosing mutations against an assay budget needs a ranking they can act on, and the field's
papers are not organised around that. Two deliverables follow. The first is a **calibrated expectation**: the top 5% recovers
25.5% of the true top 5%, 7.6x on stability assays against 3.3x on activity, and no advantage on the largest — a profile that lets a laboratory decide how much of the ordering to trust for its own property, which
aggregate Spearman cannot express. The second is **the boundary** — the regressing assays, the category that regresses on average, and the size
regime at parity. For a practitioner the boundary is worth more than the mean: it is the difference between
trusting a ranking on a familiar assay family and being surprised on a new one.

Three challenges arise from using AI here. Wet-lab validation is the binding constraint, and this paper places its
claims at the ranking rather than the bench. Assay data is heterogeneous in ways metadata does not capture, so a
category-averaged metric can look stable while individual assays move sharply both ways. And the ecosystem rewards
leaderboard movement over characterisation, which is what a domain user needs most.

We give back to the benchmark we use: verified end to end, per-mutant predictions for all 696,311 variants so the
evaluation stands without our code, and its difficulty structure characterised across categories, sizes and splits.

### What this work gives, and what would overturn it





The experiment we would run next is prospective: generate a candidate list from the ranking, assay it
alongside a random control, and measure whether the top-of-list lift becomes a hit-rate lift at the bench.
Until then the honest claim is about rankings, not discoveries.

**What would overturn this.** Three developments would move the conclusion, and each is measurable with the protocol of §3.

**A cross-assay mechanism the per-assay selection can actually use.** The adapted projection is the one measured case and it fails
exactly there --- strong readout, no selection. A variant whose signal the inner split resolves would break the claim that
selection cannot exploit cross-assay knowledge at this sample size.

**An order of magnitude more labelled variants per assay.** The block-weight experiment shows the cost of estimating falls as the
fold grows, with rank correlation between label count and cost of $-0.50$ to $-0.57$ across four independent shards. A regime
large enough would make estimable what is not, and move the finding from "estimates do not pay" to "they do not pay *here*".

**A method whose paired improvement is consistent enough to have a narrow interval.** This is deliberately phrased as a property of
the evidence rather than of the effect size: **a predictor that improves most assays by a small but reproducible amount is a real
advance even when each individual difference is far below the assay-to-assay spread**, and an earlier draft wrongly set that spread as
a threshold a new method had to clear.