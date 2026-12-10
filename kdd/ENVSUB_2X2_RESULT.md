# An environment×substitution structure beats an ordinary projection on every shard, with fewer parameters

**The 2×2 the review specified, run.** Four cells, same source assays, same base blocks, same κ (η = 0.2), same ridge, same folds, same episodes.

| shard | ordinary, query | ordinary, query+contrast | **env×sub, query** | env×sub, query+contrast |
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

**My first reading of the contrast column was wrong and the diagnostic corrected it.** I called the term inert because `ordinary` with and without
it is identical to six decimals. **It is not inert**: instrumented, the term returns **1.859** with **252 of 252 site groups carrying three or more
substitutions**, and it **does** move the structured cell (0.740072 → 0.740168).

**What is inert is the ordinary projection under within-site supervision**, and the reason is structural rather than a bug. `ordinary` is
`f(context)` and never sees `wa, wb`, so within a site its predictions differ only through whatever the context carries — and the contrast term can
only push differences that already exist. **The structured representation carries the substitution explicitly as `v_b − v_a`, so it is the only one
of the two that can absorb within-site supervision at all.**

**That is a stronger claim than the one I first wrote**: not that the supervision axis did not move, but that **the ordinary representation has
no way to use it** — which is exactly the mechanism the structured form was introduced to provide.

## What it changes

**The method can now be one kernel and one read-out** — the reported base plus the structured block at a small weight, fitted jointly — **and the
component has a measured reason to exist**: it beats a parameter-matched-in-its-favour control on 4 of 4 shards.

**It still has to be put in the reported single model and measured against the official aggregate** — these numbers are on the 0.73–0.80 range
bases, not on the 0.663 headline — **and the contrast axis has to be repaired before the supervision claim can be made.** But this is the first time
the answer to "what does the learned component add" has been a structural one.
