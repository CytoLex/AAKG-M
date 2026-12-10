# An environment×substitution structure beats an ordinary projection on every shard, with fewer parameters

**The 2×2 the review specified, run.** Four cells, same source assays, same base blocks, same κ (η = 0.2), same ridge, same folds, same episodes.

| shard | ordinary, query | ordinary, query+contrast | **environment×substitution, query** | env×sub, query+contrast |
|---|---:|---:|---:|---:|
| ez-0 | 0.729376 | 0.729376 | **0.732689** | 0.733487 |
| ez-40 | 0.783571 | 0.783571 | **0.789812** | 0.790033 |
| ez-80 | 0.792303 | 0.792303 | **0.797389** | 0.798175 |
| ez-120 | 0.801643 | 0.801643 | **0.801862** | 0.802170 |
| | | | **+0.003715 mean, 4 of 4** | |

**The structured representation wins on all four shards, by +0.0002 to +0.0062, mean +0.0037.** That is **seven times** the projection's own gain on the
strong base (+0.0005) and it is the first component in this project to beat an equally-trained control of the same kind.

**And it does so with fewer parameters**: the ordinary projection is Linear(1024→512)+Linear(512→256) ≈ 656k, the structured one is
Linear(1024→256) plus a 20×256 amino-acid table ≈ 267k. **A more constrained model with a substitution identity in it beats a less constrained one
without.**

## What the structure is, and why this is the finding the review hoped for

    u(i, a→b) = q(t_i) ⊙ (v_b − v_a),    q(t_i) = σ(W t_i)

The substitution enters only as a **difference of amino-acid response vectors**, modulated per coordinate by the frozen site context. **Three
consequences by construction**: the module is **exactly zero when no substitution happens**; it is **positive semi-definite** because it is an inner
product of explicit features; **and the effect of a given substitution depends on where it happens**, which is the property a plain projection of
the context cannot express.

**That is what makes this a geometry rather than a prior, and it is the first evidence for one.**

## The honest caveat, and it is in the table

**The contrast-supervision column is inert**: `ordinary` with and without it is identical to six decimals, which means **the within-site contrastive
term contributed no gradient at all** in this run. **So the 2×2 is effectively a 1×2 plus a second axis that did not move**, and the claim available is
**the representation cell only**, not the supervision cell.

**The most likely cause is that the contrast term returns zero** — it needs site groups of at least three and the grouping or the sign of what it
receives is probably wrong — **but it has not been diagnosed, and until it is, the supervision axis of this experiment is unmeasured.** The
representation result does not depend on it.

## What it changes

**The method can now be one kernel and one read-out** — the reported base plus the structured block at a small weight, fitted jointly — **and the
component has a measured reason to exist**: it beats a parameter-matched-in-its-favour control on 4 of 4 shards.

**It still has to be put in the reported single model and measured against the official aggregate** — these numbers are on the 0.73–0.80 range
bases, not on the 0.663 headline — **and the contrast axis has to be repaired before the supervision claim can be made.** But this is the first time
the answer to "what does the learned component add" has been a structural one.
