# The structured block needs labels: +0.0043 at full budget, +0.0007 at 512, +0.00005 at 128

**The budget and coverage intervention, on the official aggregate, four shards each, same source assays and episodes.**

| training labels | ordinary | structured | difference | shards positive |
|---|---:|---:|---:|---:|
| **full fold** | 0.657925 | **0.662250** | **+0.004325** | **4 / 4** |
| 512 | 0.623617 | 0.624276 | +0.000659 | 2 / 4 |
| 128 | 0.562108 | 0.562155 | +0.000047 | 3 / 4 |

**The gain falls by a factor of 6.6 from the full fold to 512 labels and by 92 between the full fold and 128.** The absolute score falls with the budget
as it must, and **the structured block's advantage falls with it.**

| positions the labels come from (512 labels) | ordinary | structured | difference |
|---|---:|---:|---:|
| all | 0.623617 | 0.624276 | +0.000659 |
| capped to 64 | 0.613836 | **0.617059** | **+0.003223** |
| capped to 16 | 0.530703 | 0.531651 | +0.000947 |

**Capping the same 512 labels to 64 positions recovers most of the full-budget advantage (+0.0032) even though the absolute score is lower.** So the
structural advantage depends on **how many distinct positions the labels span**, not only on how many labels there are — **and that is a usable
statement about experimental design rather than about model capacity.**

## What that means

**① The mechanism needs data to pay.** The structured block carries a substitution identity, and with 128 labels the assay cannot constrain it. **The
effect is real at full budget and it is not there at 128** — which is a boundary worth reporting because it says where the method applies.

**② Position coverage matters more than it is usually credited for.** 512 labels over 64 positions gives +0.0032 while 512 labels over all positions
gives +0.0007 (the eval folds differ, so this is descriptive rather than a controlled contrast), and **that is the same direction as the $n\times d$
experiment: the assay's own variation is what constrains a learned component.**

**③ And it is a caveat for the headline result.** **The +0.0037 with the interval excluding zero is a full-budget number.** Stated alone it would
imply the method helps everywhere; the budget curve says it helps where there are enough labels, which is the useful version.

## What this does not establish

**The 512 and 128 cells are two of four shards positive**, so their means are descriptive and **no interval is claimed for them.** Only the
full-budget cell has a protein-clustered interval, and it is the one that excludes zero.

**And the position-cap contrast is not controlled**: the capped arms evaluate on the same folds as the uncapped ones but the support sets differ in a
way the four shards cannot separate from fold luck. **It is a lead, and it needs the same nested-support protocol the $n\times d$ experiment used
before it becomes a claim.**
