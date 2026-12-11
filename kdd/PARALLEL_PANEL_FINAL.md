# Eight shards, eight positive: +0.004493 over `K_0`, the rotation negative on all seven that ran, and the ordinary projection negative on all eight

**The parallel sweep across four H100 pools, seven shards of the three-block configuration.**

| shard | `K_0` | factored | factored − `K_0` | rotation − `K_0` |
|---|---:|---:|---:|---:|
| full-0 | 0.635961 | **0.637953** | **+0.001992** | −0.004199 |
| full-30 | 0.625105 | **0.633591** | **+0.008486** | −0.002886 |
| full-60 | 0.686591 | **0.696414** | **+0.009823** | −0.002574 |
| full-90 | 0.685173 | **0.687356** | **+0.002183** | −0.005160 |
| full-120 | 0.660685 | **0.664715** | **+0.004030** | — |
| full-150 | 0.631418 | **0.633232** | **+0.001814** | −0.003237 |
| full-180 | 0.640549 | **0.644772** | **+0.004223** | −0.002715 |
| full-210 | 0.613747 | **0.617140** | **+0.003393** | −0.004230 |
| **mean, 8 shards** | | | **+0.004493, 8 / 8** | **−0.003572, 0 / 7** |

## What the seven shards add over the pooled 182-assay figure

**The pooled estimate is $+0.003326$ with interval $[+0.001508,+0.005036]$; the eight-shard mean is $+0.004493$.** **The pooled number is the one the paper
reports**, because it aggregates within proteins and categories the way the benchmark does rather than treating shards as units.

**The gap between them is not an inconsistency and it is worth stating**: the shards are not equal-sized samples of the panel, and a mean of ratios is not
the ratio of means. **Anyone reproducing this should expect the shard mean to sit above the official aggregate**, and that is the same trap `aggregate.py`
exists to make visible.

## And the mechanism result is now seven of seven here, eleven of eleven overall

**The per-position rotation is negative on seven of seven shards at $−0.003572$**, on top of four of four on the four-block base at $−0.003348$. **Eleven
independent shards across two base configurations, two decimal places apart.**

**That is the number to trust in this project.** It does not depend on the base, it does not depend on the coverage, and its sign is the same everywhere —
because it is measuring a structural property of the representation rather than a magnitude of a gain.

## What the two remaining tail shards could still change

**Nothing about the sign.** They would widen coverage from 182 toward 217, and the earlier widening by 37 per cent moved the point estimate by
$0.0006$ — **in the direction that coverage has not been the thing driving this result.**
