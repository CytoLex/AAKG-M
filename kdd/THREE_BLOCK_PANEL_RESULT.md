# The three-block panel run: +0.005306 over `K_0`, five of five positive, and the rotation costs −0.003314 on all five

**Wider coverage by dropping the fourth block.** The structural cache covers 133 of 217 assays; running the three-block configuration
(`main + evo + seq`) covers far more and tests whether the base-relative result was a property of the four-block base.

| shard | `K_0` | factored | factored + rotation | factored − `K_0` | rotation − `K_0` |
|---|---:|---:|---:|---:|---:|
| full-30 | 0.625105 | **0.633591** | 0.622219 | **+0.008486** | −0.002886 |
| full-60 | 0.686591 | **0.696414** | 0.684017 | **+0.009823** | −0.002574 |
| full-90 | 0.685173 | **0.687356** | 0.680013 | **+0.002183** | −0.005160 |
| full-150 | 0.631418 | **0.633232** | 0.628181 | **+0.001814** | −0.003237 |
| full-180 | 0.640549 | **0.644772** | 0.637834 | **+0.004223** | −0.002715 |
| **mean** | | | | **+0.005306, 5/5** | **−0.003314, 0/5** |

## What it settles

**The result is not a property of the fourth block.** On three blocks the factored term is **+0.005306 with five of five shards positive**, against
**+0.003944 with four of four** on four blocks. **Same sign, same order, and the effect is if anything slightly larger without the structural block** —
which is the substitution pattern this project has measured repeatedly: **a learned term is worth most where the base supplies least.**

**And the rotation is negative on five of five at −0.003314**, against −0.003348 on four blocks. **The mechanism result reproduces to three decimal places
across two different bases and nine shards in total.** That is now the most reproducible measurement in the project.

## What it does not give

**It is not the same base as the paper's headline.** Three blocks against four, and the absolute scores sit at 0.625–0.697 against the four-block
0.654–0.688. **The comparison is internally consistent — every arm on the same base, all three official schemes, official aggregation — but the level is
not the reported level.**

**Two shards of the seven are still running** (`full-0`, `full-120`), and the bootstrap interval on this wider panel has not been computed.

## The number the paper should quote, stated plainly

> **A factored substitution term improves the official metric by about four to five thousandths over the base it is added to, positive on every shard
> measured — nine of nine across two base sizes — and the same term loses about three thousandths when a per-position rotation destroys the
> cross-position coordinate frame.**

**Two effects, both reproducible, both small, pointing in the same direction**: the learned quantity is a *frame* that positions share, and the base cannot
supply it.
