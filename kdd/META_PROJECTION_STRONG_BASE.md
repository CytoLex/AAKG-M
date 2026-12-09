# Training the projection through the joint solve does not rescue it on the strong base

## What was tested, and why

The stacking analysis showed the scalar-trained projection contributes **$+0.007609$** on a two-block base and **$+0.000506$** --- a
coin flip --- on a base that includes the per-residue block. **Its information is redundant with that block.**

The review's hypothesis was that the training objective was the bottleneck rather than the information: **a scalar head does not
determine the kernel geometry**, because for any invertible $R$, $P' = RP$ with $v' = R^{-T}v$ gives identical scalar predictions and a
different kernel. So the projection was retrained on what it is actually used for.

**Method**: support and query split **by site** so every episode practises predicting unseen sites; a joint kernel-ridge solve on the
support set; a rank loss on the query predictions; gradients backpropagated through the Cholesky factorisation to the projection. The base
kernel is inside each episode, so the projection learns to correct a kernel rather than to stand alone. Outer grouping is by protein.

Training ran on 201 assays in four protein groups, rank loss falling from about $0.568$ to $0.554$ across three epochs.

## Result on the strong base (`main + seq + evo`)

One completed shard, fourteen assays, official aggregation within the shard:

| configuration | score |
|---|---:|
| base | 0.687565 |
| PCA, $\eta = 0.01$ | 0.687659 ($+0.00009$) |
| random, $\eta = 0.01$ | 0.687282 ($-0.0003$) |
| **meta-trained and centred, $\eta = 0.01$** | **0.686891 ($-0.0007$)** |
| meta-trained and centred, $\eta = 0.3$ | 0.677787 ($-0.0098$) |

**Every variant is at zero or below, and every variant is monotonically worse as $\eta$ grows.** The meta-trained projection is the
*worst* of the three at the smallest weight.

**On the strong base, there is nothing for the projection to recover, and changing what it is trained on does not create something.**

## What this falsifies, and it is the hypothesis that mattered

**The training-objective mismatch was a real defect and it was not the bottleneck.** A projection trained through the exact estimator it
will be used with, on the exact base kernel it will be added to, still contributes nothing when the base already carries the per-residue
information.

**So the finding stands on information grounds, not on training grounds**: a cross-assay projection of the frozen per-site embedding
recovers part of what the per-residue block supplies, and a base that has that block has no gap for it to fill.

## What is still owed

**The remaining shards.** Two of sixteen were unfinished and the aggregate job is queued; the shard above is one of fourteen-assay
coverage and its numbers are within-shard, not panel. **The direction is unambiguous across every configuration, but the panel figure is
not computed yet.**

**A missing configuration, and it needs explaining.** The strong-base logs carry `trainedC` (the within-site centred variant) but not
`trained` (the uncentred one), although both are generated in the same loop. **One of the two is failing silently and I have not
established which or why.** That is the same class of defect this project has hit repeatedly --- a variant that produces no rows and no
error --- and it should be resolved before the numbers are quoted.

## Where this leaves the method question

**A better training objective does not produce a better projection. The information is the constraint, and the per-residue block is the
more direct way to supply it.**

**The only remaining candidate with a mechanism that is not redundant by construction is the within-site substitution response**: the
per-residue block evidently supplies the site-level part, and the question the paper can still ask is whether the *within-site* part is
available to anything it currently has. **That was the centred variant, and it is the one variant that did not run.**
