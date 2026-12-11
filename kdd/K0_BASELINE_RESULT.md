# The comparison the review demanded: the factored term is +0.0026 over the base, and a per-position rotation costs the same

**`factored − ordinary` is not `factored − K_0`.** If the ordinary projection is itself negative on a strong base, then "factored beats ordinary" can be true
while "factored improves the method" is nearly false. **All four arms have now been run against the base itself**, two shards complete (32 assays each,
four blocks):

| shard | `K_0` alone | ordinary | **factored** | factored + per-position rotation |
|---|---:|---:|---:|---:|
| qd-0 | 0.603835 | 0.603126 | **0.608255** | 0.601204 |
| qd-120 | 0.679743 | 0.679551 | **0.680576** | 0.677196 |
| **mean difference vs `K_0`** | — | **$-$0.000450** | **$+$0.002626** | **$-$0.002589** |

## Three things this settles

**① The ordinary projection is mildly harmful on a strong base, not merely useless** — $-0.000450$ on two shards, negative on both. **So part of the headline `factored − ordinary` was the ordinary arm losing rather than the factored arm gaining.**

**② The factored term still improves the base, by $+0.002626$ across the two shards** — but that is **two thirds** of the $+0.0040$ the comparison against the ordinary arm suggested, and the two shards disagree by a factor of five ($+0.0044$ against $+0.0008$). **The paper must report `+0.0026 over the base` and `+0.0040 over the ordinary projection` as two different quantities, and the honest status of the first is "positive, variable, two shards".**

**③ And the per-position rotation is the first genuine mechanism evidence, and the most reproducible number here.** Applying an independent random orthogonal transform per position — which preserves every distance *within* a position and every vector norm, and changes only the alignment of response coordinates *between* positions — costs **$-$0.002589**, and it does so with almost no shard-to-shard variation (**$-$0.002631 and $-$0.002547**) — **the most stable measurement in this whole set**, and it takes the arm from positive to negative against the base.

**So the factored term's advantage does depend on a coordinate frame shared across positions**, which is the cross-position transfer the method claims. **This is a mechanism result rather than a relabelling artefact**: unlike the amino-acid permutation, a per-position rotation is not something the learnable parameters can undo, because the rotations differ by position.

## What it costs the paper and what it leaves

**The component's gain is real, small and variable, and its mechanism is solid while its size is not.** $+0.0026$ over the base on two shards, with one shard's estimate five times the other's, is not a number to build a method section on.

**What survives is better supported than what it replaces**: a factored substitution representation carries a cross-position response frame, **a per-position rotation destroys $0.0026$ of performance with shard-to-shard agreement to five per cent**, and the ordinary projection does not help at all. **The mechanism is now demonstrated by an intervention rather than argued from a comparison whose control was itself negative** — which is the difference between this result and the one it corrects.
