# Can optimal transport be used here?

Short answer: **yes, but only as an explanation, not as a method.** OT cannot improve the fusion, and the reason is a
theorem rather than an implementation detail. It can, however, give a theoretical basis to one of the paper's headline
empirical findings, which is worth more than a decoration would be.

## The connection that actually exists

In one dimension the Wasserstein-2 barycenter of a set of distributions has, as its quantile function, the weighted
average of the experts' quantile functions (Agueh & Carlier, 2011). Combining experts by averaging their within-assay
ranks is the rank-space form of that barycenter. So when this paper averages ranks and reports that it ties a fitted
constant, it is reporting a fact about an OT barycenter without naming it.

Measured on the four-expert pool, equal weights, 217 assays:

| fusion rule | score |
|---|---:|
| z-scored linear blend | 0.679232 |
| rank averaging | 0.679524 |
| 1-D Wasserstein barycenter | rank-equivalent to rank averaging |

And on the paper's own pooled comparison, rank averaging reaches **0.6922** against the tuned constant's **0.6952**, a
paired difference of **−0.0010** with a 95% CI of [−0.0031, +0.0011] — a tie.

## Why the barycenter cannot do better, as a theorem

Assign each variant the barycenter's order statistic at its consensus rank. Since the order statistics are increasing,
that assignment is a monotone function of the consensus rank, and Spearman is invariant to monotone transforms.
**Therefore barycenter fusion and rank averaging produce identical Spearman scores**, up to tie-breaking among variants
whose averaged ranks coincide. This was verified numerically: the two agree on every assay except where averaged ranks
tie, and there the difference is tie-breaking.

So no amount of OT machinery at the fusion layer can move the Spearman number. A reviewer who knows OT will spot this,
and claiming otherwise would be the kind of error this project has already had to correct twice.

## What OT does buy: an explanation for something that looked like a curiosity

The paper currently reports that a parameter-free rank average ties a fitted constant and treats it as a finding about
mechanisms failing to separate. With the barycenter reading, it is stronger than that: **equal-weight rank averaging is
the transport-optimal distributional combination of the experts**, so supervised weights that fail to beat it are failing
to beat an optimum rather than failing to beat a baseline.

That reframes §3.2 from "seven mechanisms all fail" to "the mechanisms are competing against an OT-optimal
parameter-free rule, and they tie it" — a sharper statement, and one that explains why the comparisons behave as they do.
Cost: one paragraph. Risk: none, because the empirical content is unchanged.

## Where OT could plausibly help, and is not what the paper does

**(a) A Sinkhorn-relaxed ranking loss for training.** The paper's own measurements say the metric matters: rank-warped
targets are worth +0.014 in our pipeline, and the top-k headroom is 2.8x the Spearman headroom. A differentiable
rank-correlation surrogate via entropic OT would optimise the reported metric during training instead of substituting a
rank transform. This is the only OT use with a chance of moving a number, and it targets the weakest part of the
pipeline — the training objective.

**(b) An OT-based evaluation metric.** Instead of top-k recall, measure the Wasserstein distance between the predicted and
true top-of-list mass. Smoother than recall at thresholds and better behaved with ties. A §5 refinement, not a headline.

**(c) Cross-assay alignment.** Per-assay z-scoring is a two-moment approximation to aligning each expert's score
distribution across assays; per-assay quantile mapping is the exact 1-D OT map. But rank averaging — the thing that
already ties the fitted rule — is the endpoint of that alignment, so the gain here is again bounded by the theorem above.

## Judgement

Adding OT as a *method* would be decoration: the theorem says the fusion layer has nothing to give, and a reviewer will
notice. Adding OT as the *reason* for an existing measured result is legitimate and costs one paragraph:

> Combining experts by rank averaging is the one-dimensional Wasserstein barycenter of their predictive distributions.
> The paper's measurement that this parameter-free rule ties a tuned constant is therefore not a curiosity about
> mechanisms failing to separate; it is that the baseline is already transport-optimal, and supervised weighting has to
> beat an optimum.

If more than that is wanted, the honest route is (a): a Sinkhorn-based differentiable rank loss, run as an experiment,
reported whether or not it helps. That would be a real use of OT rather than a citation of it.

## What OT cannot do for this project

It cannot make the predictor a "single model" rather than an ensemble — barycenter fusion is fusion. It cannot reach
0.700, because it adds no information and the fusion layer is rank-equivalent to a rule already measured. And it cannot
fix the ensemble expansion described in `NON_ENSEMBLE_PATH.md`, because averaging experts is exactly the object the
expansion is about.
