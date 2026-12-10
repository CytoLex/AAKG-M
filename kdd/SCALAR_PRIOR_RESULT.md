# The 512-dimension projection is a scalar prior: a one-dimensional kernel on it does as well

**The review's decisive diagnostic, run.** The projection's scalar readout is the mean over its output coordinates, so with `s = sum(z)/√512` and
`r = z − mean(z)`, the squared distances split exactly — `‖z−z′‖² = |s−s′|² + ‖r−r′‖²` — and the three views can be scored separately from one
trained projection, each with its own length-scale grid so the one-dimensional view is not decided by an inherited scale.

| shard | scalar, 1-D | residual, 512-D centred | full, 512-D |
|---|---:|---:|---:|
| sw-0 | **0.729825** | 0.728843 | 0.729668 |
| sw-40 | **0.783307** | 0.782776 | 0.782573 |
| sw-80 | 0.791928 | **0.792098** | 0.791468 |
| **mean** | **0.768353** | 0.767906 | 0.767903 |

**The one-dimensional scalar kernel matches the full 512-dimension kernel** — +0.00045 on the mean, and it wins on two of three shards. **The residual
adds nothing measurable** (+0.000003).

## What that means, and it is the largest simplification available

**The learned projection's value is a cross-assay fitness score, not a high-dimensional relation between substitutions.** Everything the 512
coordinates express about this task is already in their mean.

**Three consequences.**

**① The method can get simpler by a factor of 512.** A one-dimensional kernel on a scalar cross-assay prediction reproduces the gain. **No learned
geometry is needed for the effect that has been measured.**

**② The method contribution narrows to a prior, and must be described as one.** A cross-assay scalar score entering the kernel as a one-dimensional
term is a *ridge on a transferred prior*, not a learned mutation relation. **That is close to what CLOCK's one-dimensional RBF on a neural scalar
prediction does**, and the paper cannot present it as a new high-dimensional geometry.

**③ And it explains why every attempt to train the projection better failed.** If the useful content is one scalar per variant, then the objective,
the architecture and the query-loss variant of the last two rounds were all fitting more freedom than the task supports — **the same conclusion the
budget sweep reached from a different direction.**

## What remains genuinely open

**The environment-conditioned substitution mechanism is now the only thing that could make the contribution a geometry rather than a prior**, and
its test is the 2×2 the review specifies: ordinary projection against an environment×substitution structure, crossed with ordinary query loss
against a within-site contrastive term. **Until that is run, the honest claim about this component is that it transfers a scalar prior worth +0.0005
on a strong base — and that its 512 dimensions are decoration.**
