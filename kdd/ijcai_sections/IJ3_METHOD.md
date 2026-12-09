The predictor is a kernel-ridge regressor over four information blocks. Each block contributes a squared-exponential kernel
with length scale set to that block's width; the blocks are summed and divided by the number of active terms.

| block | content | required |
|---|---|---|
| sequence | **per-residue** embedding from a frozen **ESM-C 600M** backbone, three layers of 1{,}152, each contributing a neighbouring-position pair plus a third channel, 10{,}368 dimensions per variant, rather than one mean-pooled vector | yes |
| evolutionary | one log-likelihood ratio plus eight MSA statistics from a Henikoff profile over four window sizes | yes |
| structural | structure-conditioned per-residue distribution, its substitution log-likelihood ratio, and a $\pm4$-residue neighbourhood mean | optional |
| second sequence | a second per-residue representation from **ESM-2 650M**, two layers of 1{,}280 | optional |

The prior mean is linear in the log-likelihood ratio, fitted by least squares on the training rows. The two exact-match
indicator terms of the original formulation are removed, because keeping them costs $0.013$. **The posterior mean is one
Cholesky solve and no parameter is learned anywhere.**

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
**[$-0.0058$, $+0.0144$]**, and **134 assays won to 83 lost**. **The interval includes zero.** We report a reproducible lead.

**The figure does not depend on how the configuration is chosen.** Held-out cross-validation and the marginal likelihood share
no computation and give $0.663185$ and $0.663087$. It does not depend on the split either: three inner-split seeds give
$0.664786$, $0.663097$ and $0.661821$, a panel spread of $0.0013$ against a per-assay standard deviation of $0.0507$ in the per-assay
difference. **The interval width is heterogeneity between assays, not estimation noise**, and cannot be narrowed by more seeds.

**What the interval does and does not say.** A 95\% interval containing zero is often read as "no effect". That reading is wrong
here, and the two statistics below say why.

The per-assay difference has mean $+0.0061$ and **standard deviation $0.0507$** across 217 assays, so the standard error of the
mean is $0.0034$ and the interval on the mean spans zero. But **the direction is far more consistent than the magnitude**: the
method is better on **134 of 217 assays, 61.8\%, a one-sided sign test at $p = 0.0003$**.

**The two numbers describe different things and both are true.** An average over a population with $\sigma = 0.05$ needs a very
large sample to pin down a mean of $0.006$; the same data can still show that the sign is overwhelmingly in one direction. **What
this paper claims is the sign, and the mean is reported with its interval rather than asserted.**

**The bootstrap interval is wider than a normal approximation on the same quantity**, $\pm0.010$ against $\pm0.007$, because it is
computed on the official aggregate --- means within UniProt, category and then a mean over categories --- rather than on the plain
mean difference. The paper reports the bootstrap figure because that is the metric the benchmark defines.

**The power calculation is worth stating because it bounds what more of this work could buy.** With $\sigma = 0.0507$ and
$n = 217$, the smallest effect distinguishable at 80\% power is $+0.0096$; excluding zero at the observed effect size would need
**about 538 assays, two and a half times the benchmark**. So the honest description of the situation is that **the panel is
adequate to establish the direction and too small to establish the magnitude** — and running the same method on more assays is
the only thing that would change that, not a better method.
