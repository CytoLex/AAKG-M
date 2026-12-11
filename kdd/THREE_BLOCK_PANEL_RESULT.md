# The three-block panel: 182 assays, +0.003326 over `K_0`, interval [+0.001508, +0.005036], 100% of resamples positive

**The widest coverage of any result in this project, and the definitive version of the base-relative number.** Six shards, three blocks
(`main + evo + seq`), all three official schemes, official aggregation, **182 assays over 157 proteins, 27840 per-assay-scheme rows**, protein-clustered
bootstrap over 3000 resamples.

| arm | official aggregate | vs `K_0` |
|---|---:|---:|
| **`K_0` alone** | **0.646087** | — |
| $+$ ordinary learned projection | 0.645808 | $-0.000279$ |
| **$+$ factored substitution term** | **0.649438** | **$+0.003326$** |
| $+$ factored, per-position rotation | 0.642420 | $-0.003667$ |

| | |
|---|---:|
| **factored − `K_0`** | **$+0.003326$** |
| **95\% interval, resampling proteins and rebuilding the aggregation** | **$[+0.001508, +0.005036]$** |
| resamples positive | **100.0\%** |

## The three numbers and what they mean together

**① An ordinary learned projection is worth $-0.000279$** — it sits exactly on the base, on 182 assays. **The "learning helps" hypothesis is dead on this
data.**

**② A factored substitution term is worth $+0.003326$ with an interval that excludes zero and never a single negative resample.** Small, real, and now
measured on 84 per cent of the benchmark.

**③ Destroying the cross-position coordinate frame costs $-0.003667$** — more than the term gains. **What the parameters learn is a coordinate frame that
positions share, and the frame is worth as much as the gain.**

## Why this is now the more useful of the two numbers

**On four blocks the interval was $[+0.001603, +0.006335]$ over 133 assays; here it is $[+0.001508, +0.005036]$ over 182.** The intervals are nearly the
same and the point estimate moved from $+0.003944$ to $+0.003326$ — **so widening coverage by 37 per cent left the result alone**, which is what a real
effect does and what a coverage artefact would not.

**The shard-by-shard spread was $+0.0018$ to $+0.0098$** and the panel-wide estimate lands at $+0.0033$, **below the mean of the shard point estimates** —
the hierarchical aggregation weights proteins and categories rather than shards, and that difference is exactly the thing `aggregate.py` exists to keep
visible.

## The honest size, stated once

**Three thousandths of a Spearman point on a base of 0.646 is half a per cent relative**, and about a tenth of what the per-residue representation alone is
worth. **It is a real effect, reproducibly positive, and small.** The paper says both halves or it is overclaiming.
