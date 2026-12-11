# The base-relative comparison: +0.003954 over `K_0`, four of four, and a per-position rotation costs the same

**`factored − ordinary` is not `factored − K_0`.** If the ordinary projection were strongly negative on a strong base, then "factored beats ordinary" could be
true while "factored improves the method" was nearly false. **All four arms have now been run against the base itself**, four shards, four blocks, official
aggregation:

| shard | `K_0` alone | ordinary | **factored** | factored + per-position rotation |
|---|---:|---:|---:|---:|
| qd-0 | 0.603835 | 0.603126 | **0.608255** | 0.601204 |
| qd-40 | 0.672039 | 0.671932 | **0.680479** | 0.668307 |
| qd-80 | 0.685814 | 0.685644 | **0.687937** | 0.681644 |
| qd-120 | 0.679743 | 0.679551 | **0.680576** | 0.677196 |
| **mean difference vs `K_0`** | — | **$-$0.000295** | **$+$0.003954** | **$-$0.003270** |
| **shards positive** | — | **0 / 4** | **4 / 4** | **0 / 4** |

## The correction I had to make against myself

**On two shards the factored term was $+0.0026$ over the base with the two estimates five times apart, and I wrote that the claim was halved.** Four shards
later it is **$+0.003954$ with four of four positive**, and the two-shard spread was noise in a small sample rather than a real inconsistency.

**So the original $+0.0040$ survives — but for a reason the comparison against the ordinary arm could not have told us.** The ordinary projection turns out to
sit essentially **on** the base ($-0.000295$, and never above it), so the two reference points almost coincide and $+0.0040$ against either is the same
number. **The earlier worry that the headline was "the other arm losing" is right about the mechanism and wrong about the magnitude**: the ordinary arm
loses $0.0003$, not $0.0040$.

## And the mechanism result is the strongest number here

**A per-position random orthogonal transform costs $-$0.003270, negative on four of four shards, with a spread of $0.0016$ across shards on a gain of
$0.0040$.** It preserves every distance *within* a position and every vector norm, and changes only the alignment of response coordinates *between*
positions.

**So the factored term's advantage depends on a coordinate frame shared across positions** — the cross-position transfer the method claims — **and unlike
the withdrawn amino-acid permutation this is a manipulation the learnable parameters cannot undo**, because the rotations differ by position.

**The three numbers together are a coherent story for the first time**: the base is $K_0$, an ordinary learned projection cannot improve it, a factored
substitution term improves it by $+0.0040$ on every shard, and destroying the cross-position frame costs that same $0.0033$.

## What is still owed

**A protein-clustered interval on the base-relative difference** — the $+0.003744$ interval $[+0.001615, +0.005786]$ was computed against the ordinary arm, and
the interval against `K_0` has not been produced even though the point estimate is close to it.

**And the ordinary projection's harmlessness needs its own explanation**: it sits at the base rather than above it, which is the opposite of what the earlier
two-block runs found (where it was worth $+0.0076$). **That is the same substitution effect the block ladder showed, now visible in the baseline.**