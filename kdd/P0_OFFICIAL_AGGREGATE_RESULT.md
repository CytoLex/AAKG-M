# P0: the structured block gains on the official aggregate, at the reported score's own magnitude

**Every positive result in the last two weeks came from a base at 0.73–0.80, and the paper's headline is 0.663. That gap was the main hole. It is now
measured on the official metric**, with all three schemes and the panel aggregation — per-assay Spearman, mean over schemes, within UniProt and
functional category, then over the five categories.

| shard | ordinary projection | **environment×substitution** | difference | + within-site supervision |
|---|---:|---:|---:|---:|
| p0-0 | 0.613076 | **0.617207** | **+0.004131** | 0.617769 (**+0.004693**) |
| p0-40 | 0.664573 | **0.672598** | **+0.008025** | 0.672680 (**+0.008107**) |
| p0-80 | 0.684874 | **0.687063** | **+0.002189** | 0.687973 (**+0.003099**) |
| p0-120 | 0.669176 | **0.670779** | **+0.001603** | 0.670577 (**+0.001401**) |
| **mean** | | | **+0.003987, 4 of 4** | |

**The bases span 0.613 to 0.685 official, which straddles the reported 0.663235.** So this is not a small-base artefact: **on the metric the paper
reports, an environment-conditioned substitution block beats an ordinary projection of the same kind on all four shards, by +0.0016 to +0.0080,
mean +0.0040.**

## Why this is the strongest positive in the project

**① It is on the official aggregation**, not a per-assay mean, so it is comparable to the headline rather than to a diagnostic.

**② It beats a matched control.** The ordinary projection is the same architecture family trained the same way on the same episodes; the difference
is only that the structured one carries `v_b − v_a` modulated by the site context.

**③ It does it with fewer parameters** — about 267k against 656k, since the structured model is one linear layer plus a 20×256 amino-acid table
while the ordinary one has two linear layers.

**④ And within-site supervision adds on top of it** — +0.00056, +0.00008, +0.00091 and −0.00020, which is small but positive in three of four, and
**it only moves the structured cell at all**, because the ordinary representation has no substitution input for a within-site term to act on.

## What it does not yet establish

**The base is my three-block reconstruction (`main + seq + evo`), not the reported four-block configuration with configuration averaging.** The
official aggregate here is therefore a comparable scale, not the same estimator.

**So the claim available is: a structured substitution block improves the official metric by +0.004 over its own control on the same base.** The
claim that it improves **0.663235** requires plugging it into that pipeline, which is the remaining step.

**And the confidence interval is not computed** — four shards, 152 assays of 217. A protein-clustered interval is the next thing this number needs
before it appears in a paper.
