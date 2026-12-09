The predictor is a kernel-ridge regressor over four information blocks. Each block contributes a squared-exponential kernel
with length scale set to that block's width; the blocks are summed and divided by the number of active terms.

| block | content | required |
|---|---|---|
| sequence | **per-residue** embedding from a frozen **ESM-C 600M** backbone \cite{esmc} \cite{esmc}, three layers of 1{,}152, each contributing a neighbouring-position pair plus a third channel, 10{,}368 dimensions per variant, rather than one mean-pooled vector | yes |
| evolutionary | one log-likelihood ratio plus eight MSA statistics from a Henikoff profile over four window sizes | yes |
| structural | structure-conditioned per-residue distribution from an inverse-folding model \cite{proteinmpnn}, its substitution log-likelihood ratio, and a $\pm4$-residue neighbourhood mean | optional |
| second sequence | a second per-residue representation from **ESM-2 650M** \cite{esm2}, two layers of 1{,}280 | optional |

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

Nothing about that construction is novel, and the paper does not claim it is. The question is what it reaches.

**Coverage.** A structural asset exists for 210 of the 217 assays: 182 have their own, **28 reuse a structurally solved assay
of the same protein at matching wild type**, and the remaining 7 fall back to the two-block kernel. **The reported panel figure
is therefore a mixture of two configurations**, and any submission must declare that.

**Where the training happens, and why not per assay.** Nine mechanisms that fit something to the assay's own fold were measured
and none is positive (\S5). The one learned component that pays is trained elsewhere: a 512-dimensional projection of the
per-residue embeddings, fitted on the labelled variants of \emph{other} assays --- assay-disjoint over four groups, half a million
labels, per-assay-standardised targets --- then frozen and used as a kernel block. Its scalar readout generalises to assays it never
saw at Spearman **0.34 to 0.44** across four independent groups, and as an extra kernel term it is worth **$+0.0071$** over the
method's own blocks on the 208 assays that carry structure.

**That measurement is a fixed-configuration comparison** --- sequence, evolutionary and structural blocks plus the adapted term ---
and **not yet the full method with the block always on**. **We state the boundary rather than the aspiration**: the component is
trained and it pays at that configuration, and how much it pays inside the complete method is a measurement this paper does not
report. **Every number in the results below therefore belongs to the configuration without the trained block**, and the
$+0.0071$ is reported as the measured value of the block itself, not as an improvement to the headline.

**Result.** On the 217-assay panel with the official aggregation, the method scores **0.663235** against **0.657028** for
Kermut recomputed from its released out-of-fold predictions on identical folds: **$+0.006206$**, a 95\% interval over assays of
**[$-0.0058$, $+0.0144$]**, and **134 assays won to 83 lost**. **The interval includes zero.** We report a lead on the point
estimate, not a demonstrated superiority.

**That figure needs three qualifications, and they belong here rather than in a footnote.** Every one is a number the same
artefact produces.

| version of the predictor | score | against Kermut |
|---|---:|---:|
| **reported: three inner-split seeds averaged, top-five configuration averaging** | **0.663235** | **$+0.006206$** |
| top-five averaging, the best single inner-split seed | 0.664786 | $+0.007758$ |
| **one configuration, no averaging** | **0.655548** | **$-0.001480$** |
| **independently rebuildable from released artefacts** | **0.654535** | **$-0.002493$** |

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
