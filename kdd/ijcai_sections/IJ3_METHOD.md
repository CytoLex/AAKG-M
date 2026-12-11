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
