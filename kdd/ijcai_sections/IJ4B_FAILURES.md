The two zeros above were the first sign of something. We measured six further mechanisms that a method of this kind would
plausibly use. **All six are neutral or negative.**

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

**One explanation covers all eight, and the pattern that supports it is monotone in capacity.** Three block weights are already
too many; a rank-16 metric perturbation is worse; half a million parameters would not be different in kind. **At a few hundred
to a few thousand labelled variants per fold there is signal to make a discrete choice and none to estimate a continuous
quantity.** Every mechanism that tried to estimate was estimating from the same small sample the prediction then had to
generalise from.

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
