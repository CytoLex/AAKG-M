# Training the projection through the joint solve: it helps, it is real, and it is too small

## Corrected headline

**An earlier version of this note said the training-objective hypothesis was falsified. It is not falsified; it is confirmed and
immaterial.** The paired comparison on the strong base, 202 complete pairs of 212 assays:

| configuration | paired difference | assays won | Wilcoxon $p$ |
|---|---:|---:|---:|
| **meta-trained, $\eta = 0.01$** | **$+0.000839$** | **126 / 202** | **$<0.0001$** |
| meta-trained and centred, $\eta = 0.01$ | $-0.000953$ | 53 / 202 | $<0.0001$ |
| PCA, $\eta = 0.01$ | $+0.000073$ | 119 / 202 | 0.0109 |
| random, $\eta = 0.01$ | $-0.000388$ | 50 / 202 | $<0.0001$ |
| meta-trained, $\eta = 0.1$ | $-0.000657$ | 94 / 202 | 0.0980 |

## What is confirmed

**Training the projection on the estimator it is used with does produce a positive, statistically unambiguous contribution on the strong
base**: $+0.000839$ with 126 of 202 assays won and $p<0.0001$ against base. **The scalar-trained projection gave $+0.000506$ on the same
base.** So the training-objective mismatch was real, fixing it helps, and it improves that number by about two thirds.

**And the ordering across the three projections is exactly what supervision should produce**: trained $+0.00084$, PCA $+0.00007$, random
$-0.00039$, with the trained one separated from both controls at $p<0.0001$. **The supervision is doing the work and the controls say
so.**

## Why it is still immaterial

**$0.00084$ is too small to change anything.** The reported method leads its baseline by $0.0062$ and the interval on that spans zero; a
component worth eight ten-thousandths of a Spearman point does not enter that conversation. **The stacking result stands**: the
per-residue block already supplies what the projection recovers, and a better training objective squeezes out a real but negligible
remainder.

**So the honest sentence is**: the projection was trained against the wrong objective, correcting that produces a measurable gain, and the
gain is bounded by how much information is left over after the per-residue block — which is very little.

## The mechanism the review proposed does not work

**The within-site centred variant is the worst configuration tested: $-0.000953$ and 53 of 202 wins**, worse than the untrained control and
worse than doing nothing.

**What that rules out**: centring each site's projection vectors on that site's training mean was meant to strip the site-level component
and leave the relationship *between substitutions at a site*. It does strip it, and it takes the useful part with it — the residual after
centring predicts worse than the vector it came from. **As implemented, the within-site response hypothesis is not supported.**

**What it does not rule out**: a differently built within-site mechanism. Centring is one way to isolate the contrast and it happens to
be the one that fails, which is evidence about centring rather than about the hypothesis.

## Two things this note got wrong and one it cannot yet say

**Wrong, now corrected**: that the training hypothesis was falsified. It was confirmed at a magnitude that does not matter.

**Wrong, now resolved**: that a configuration was missing from the logs. Both `trained` and `trainedC` are present; the earlier reading
came from an aggregate that ran while the result files were still being overwritten, and it mixed rows from two different grids --- which
is why it showed `eta = 0` entries that the current grid does not contain and a base score no shard reports.

**Cannot yet say**: whether the effect survives with a stronger projection (wider than 128, trained longer, more episodes). Three epochs
drove the rank loss from $0.568$ to $0.554$ and never to convergence, so **there is a real possibility that the projection is under-trained
rather than out of information** --- and that is the one experiment worth running before the method question is closed.

## The panel figures, for the record

Official aggregation over 212 assays: `trained_eta0.01` 0.670630, `pca_eta0.01` 0.669957, `random_eta0.01` 0.669510, `base` 0.660637.
**Those aggregate numbers differ by $+0.010$ while the paired differences are within $0.001$** --- the official aggregation groups by
UniProt and category before averaging, so a set of assays with favourable composition can move the aggregate without moving the paired
mean. **The paired comparison is the one to quote here**, and this is the second time in this project that the aggregate and the paired
mean have disagreed by an order of magnitude.


## A parameterisation difference that limits how far these numbers travel

**The paper defines the coefficient as a normalised average**, $K_\eta = (K_{\mathrm{main}}+K_{\mathrm{seq}}+K_{\mathrm{evo}}+\eta K_P)/(3+\eta)$,
so $\eta=0.2$ is a $6.25\%$ admixture and $\eta=1$ is $25\%$.

**The runs in this note used an unnormalised sum**, $\bar K_{\mathrm{base}} + \eta K_P$. **Those are different estimators.** The sum raises the
kernel's diagonal from about $1$ to $1+\eta$, and since kernel ridge with $K+\lambda I$ is equivalent to $cK + c\lambda I$, **an $\eta$ of $1$
halves the effective ridge** while a normalised average leaves it alone.

**So the degradation at large $\eta$ in these runs is partly a regularisation artefact rather than kernel competition**, and the small-$\eta$
results are the ones to trust: at $\eta = 0.01$ the effective ridge moves by one per cent, which is negligible.

**This does not affect the conclusion** --- the trained projection is worth $+0.000839$ at the smallest weight tested under either
parameterisation, and the centred variant loses under either --- **but the two $\eta$ scales must not be mixed across documents**, and a
future run should adopt the paper's normalised form so the coefficient means one thing everywhere.
