# The supervised method: train the representation through the predictor

**A method that trains nothing is a weak contribution, and the objection is correct.** The response is not to add a trainable component
and hope — four were tried and all failed — **but to train the thing that is actually deployed, with an objective that is the deployed
predictor.**

## Why the four previous attempts failed, each for a different and diagnosable reason

| attempt | supervision | objective | failure |
|---|---|---|---|
| per-assay adapter | a few thousand variants, one assay | fit this assay | overfits before it learns |
| cross-assay linear probe | ~580,000 variants | predict a fitness direction | the direction duplicates what the per-assay ridge fits for itself |
| cross-assay contrastive projection | 123,114 variants | learn a similarity geometry in 256 dims | a 40-fold compression destroys the distances the kernel needs |
| low-rank metric | per fold | fit this fold | too few labels, same overfitting |

**The common defect is not the size of the model or the amount of supervision. It is that none of them trained the predictor.** Each
learned a representation or a direction *alongside* the kernel and hoped the kernel would use it.

## The method

**The predictor is a closed-form kernel-ridge solve, and that solve is differentiable.** So the representation can be trained *through* it:

```
inner   for each assay and fold:   alpha = (K + lambda I)^{-1} y
                                   where K = exp(-||f(x_i) - f(x_j)||^2 / 2L)
outer   across assays and folds:   minimise a pairwise ranking loss on held-out predictions
```

**The outer gradient flows through the Cholesky solve into the encoder `f`.** This is a bilevel objective whose inner problem is the exact
deployed predictor rather than a proxy — **the representation is trained to be a good input to the kernel, not to be a good regressor.**

**Encoder**: a per-block gating and rescaling over the nine 1,152-dimension views — **19 parameters**, 10,368 → 10,368. The capacity is
deliberately tiny relative to the supervision available, because the failure mode of the earlier attempts was a large head on a small fold
and that failure is simply not available to a 19-parameter encoder trained on cross-assay folds.

**Ranking loss, not regression**, because the benchmark scores Spearman and a regression loss spends capacity on the scale of the scores
rather than their order.

## Why this is the innovation, stated for the desk-reject clause

**① It trains the metric through the predictor, not alongside it.** Deep kernel learning exists, but it is trained on the marginal
likelihood of a GP with a *trained* kernel. **Here the entire predictor is a closed-form solve with a fixed kernel form, and the only
learned object is a 19-parameter reweighting — so the outer objective is the scored metric on held-out assays rather than a likelihood
proxy.** The contribution is the formulation and the demonstration that at this supervision scale it is what a 19-parameter encoder can
and cannot learn.

**② It is a method, not a table.** The paper currently argues that adaptation does not pay. **This determines *which* adaptation pays**,
at a capacity where the answer is not confounded by overfitting — the thing every previous attempt got wrong.

**③ It gives the paper a trained model with an auditable parameter count.** 19 parameters, cross-assay supervision, a closed-form inner
solve: **a reviewer can check every number.**

## What it will produce, and the prediction is on record

**The encoder is initialized at the identity (all gates zero, scales one), so the frozen model is the starting point of training.** The
question is whether the outer loss moves it.

**If the trained encoder beats frozen**, the method is a supervised one and the paper's claim becomes constructive rather than
restrictive: *the representation should be trained, and 19 parameters of reweighting is what it takes.*

**If the trained encoder does not beat frozen**, that is the strongest possible version of the existing argument — **the representation is
already at its optimum for this supervision scale, and even 19 parameters trained through the exact predictor cannot improve it.** That
would be a much better negative than "eleven mechanisms failed", because it is a negative about the *optimal* capacity rather than about
eleven arbitrary designs.

**Either outcome is publishable and the second is more likely.** Stating that in advance is what separates a measurement from a search.

## Status

**Written and committed** as `kdd/amk/bilevel_train.py`. **Not yet run: the Inspire session expired** (`oauth: expired, refresh 0s`) and
the account backups are legacy and need re-authentication. **`inspire login` is required before any further experiment can be submitted.**
