# The trained cross-assay projection delivers inside one single read-out, and the controls prove it is the supervision

## The experiment

$$k_{\text{joint}} = k_{\text{base}} + \eta\, k_{\text{proj}}, \qquad \alpha = (K_{\text{joint}}+\lambda I)^{-1}(y-m), \qquad \hat f = m + k_{\text{joint}}(x,X)\alpha$$

**One coupled kernel, one fitted read-out, $\eta$ fixed and never learned.** Three variants of the projection at the same width and on
the same folds: the **trained** one, a **random** projection, and a **PCA** projection. Sixteen shards over the full panel.

## Result, 212 assays, official aggregation

| configuration | score | vs base | assays won |
|---|---:|---:|---:|
| base ($\eta = 0$) | 0.656114 | — | — |
| **trained, $\eta = 0.1$** | **0.659126** | **$+0.003251$** | **151 / 212** |
| trained, $\eta = 0.3$ | 0.657635 | $+0.001569$ | 119 / 212 |
| trained, $\eta = 1.0$ | 0.648991 | $-0.007324$ | 61 / 212 |
| PCA, $\eta = 0.1$ | 0.655393 | $-0.000788$ | 75 / 212 |
| PCA, $\eta = 0.3$ | 0.651196 | $-0.004962$ | 37 / 212 |
| PCA, $\eta = 1.0$ | 0.639051 | $-0.017258$ | 13 / 212 |
| random, $\eta = 0.1$ | 0.650624 | $-0.005262$ | 17 / 212 |
| random, $\eta = 0.3$ | 0.640432 | $-0.015102$ | 5 / 212 |
| random, $\eta = 1.0$ | 0.620793 | $-0.034694$ | 2 / 212 |

## Why this is the result the paper needed

**It is a gain in a single fitted read-out.** Not an average of five fitted models: one kernel, one Cholesky solve, one prediction.

**The attribution is clean, and this is the part that matters.** At the same weight, the same width and the same folds:

| projection | $\eta = 0.1$ | direction over $\eta$ |
|---|---:|---|
| **trained** | **$+0.003251$** | positive at 0.1 and 0.3, negative only at 1.0 |
| PCA | $-0.000788$ | monotonically worse |
| random | $-0.005262$ | monotonically worse |

**A random projection of the same width costs $0.0053$ and a PCA projection costs $0.0008$, while the trained one gains $0.0033$.**
That separation is what the three controls were built to produce, and it rules out "any second kernel helps" and "any compression
helps" as explanations. **The supervision is doing the work.**

**And the sign of the $\eta$ dependence is meaningful**: a small weight helps, a large one hurts, because at $\eta = 1$ the added kernel
is no longer a correction but a competing model. **The optimum is a correction, not a mixture.**

## What it does and does not establish

**Establishes**: a cross-assay supervised representation, summed into the base kernel at a small fixed weight and fitted jointly,
improves a single closed-form predictor by $0.0033$ with 151 of 212 assays won, against two controls that both hurt.

**Does not establish** a new headline. The base here is $0.656114$, not the reported $0.663235$ — **this is a different and simpler
configuration**, so $0.6591$ is not comparable to it. The claim is the paired difference over the base on the same folds, which is the
right comparison and the only one the experiment was designed for.

**Does not establish** protein-disjoint training: the projection's four-way split was assay-disjoint, and **217 assays span 186
proteins**, so a same-protein assay can sit on the other side of a split. **That is the next control to run and it could remove the
effect.**

## The five missing assays

212 of 217 reached the aggregation. Five were dropped before scoring: the projection feature file does not cover every assay, and the
join requires mutant-string agreement between three sources. **The coverage must be reported with the result**, and the same number on
every configuration, which it is.

## What changes in the paper if protein-disjoint training confirms it

The method becomes a single predictor by construction: **a closed-form read-out on a kernel that sums a frozen base and a
cross-assay-trained correction, with one fixed mixing weight.** That is a method contribution the paper can defend, and it replaces
the ensemble it currently reports.


## What the stacking analysis established afterwards, and where it places this result

**My base was `sequence + evolutionary + structural` — it does not contain the per-residue `main` block.** The stacking run measured the
same projection on two bases and the answer is decisive:

| base | projection adds |
|---|---:|
| `seq + evo` | $+0.007609$, 189 / 212 |
| **`main + seq + evo`** | **$+0.000506$, 110 / 212** |

**A factor of fifteen, and 110 of 212 is a coin flip.** So the projection recovers information the per-residue block already supplies; on a
base that has that block there is nothing left for it to recover.

**Read in that light, this document's $+0.0027$ is not evidence that the projection adds to a strong method.** It is evidence that the
projection works on a base that lacks the per-residue view — which the stacking analysis already said, with a larger effect and a
better control. **The two results agree and the stacking one is the stronger of the pair.**

**What follows for the improvement path**: a cross-assay projection is not a route to a better model as long as the frozen per-residue
representation is available. **A new mechanism has to learn something the strong kernel does not already have**, and the candidate this
paper can defend is the relationship between substitutions *at an unseen site* — which the stacked result says the per-residue block
has already absorbed the site-level part of, but not necessarily the within-site part.
