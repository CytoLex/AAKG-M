# Sequence enrichment: a second per-site representation helps a little, the difference does not

The current method's blocks are ESM-C per-site embeddings, an LLR + MSA side block, and a structure block with a ±4
neighbourhood. `emb650_site217` holds a second per-site representation (ESM-2 650M, 2560 dims) **and the wild-type
embedding at the same site**, which makes a mutant-minus-WT difference block available. The difference matters because it
is what the encoder `X` was trained to approximate, so it was the natural candidate.

## Result

Four shards, 217 assays, ridge 0.1, LLR mean arm, no identity terms:

| configuration | shard 0 | 55 | 110 | 165 | mean |
|---|---:|---:|---:|---:|---:|
| base (current method) | 0.649748 | 0.609686 | 0.682896 | 0.665247 | 0.651894 |
| **+ second per-site block** | 0.651137 | **0.618933** | 0.689088 | 0.664273 | **0.655858** |
| + both | 0.653880 | 0.603345 | 0.689975 | 0.665890 | 0.653273 |
| **+ difference (mut − WT)** | 0.653355 | **0.597294** | 0.684836 | 0.665851 | 0.650834 |
| second block **instead of** ESM-C | 0.606705 | 0.579576 | 0.640026 | 0.602911 | 0.607305 |

| change | effect |
|---|---:|
| add the second per-site block | **+0.0040** |
| add both blocks | +0.0014 |
| add the difference block | **−0.0011** |
| replace ESM-C with the second block | **−0.0446** |

**Three findings.**

1. **A second per-site representation is worth about +0.004.** Small, and 3 of 4 shards positive, but it is the same
   direction as every other "more information" change and the same direction as nothing else in this project's learning
   attempts.
2. **The mutant-minus-WT difference does not help, and on one shard actively hurts** (−0.0124 on shard 55). This is the
   representation `X` was distilled toward, and the earlier campaign had already found that X's marginal value was the
   smallest of any expert. Two independent measurements now agree that the difference form is not where the value is.
3. **ESM-C cannot be replaced.** Substituting the 2560-dim block for the 10368-dim one costs 0.045. The two are not
   interchangeable views of the same information; the ESM-C block carries something the other does not.

## What this means for the method

Adding it would take the panel figure from 0.6481 to roughly 0.652 — inside the noise of a single configuration and
**not yet bootstrapped**. The honest reading is that this is a marginal lever, unlike the structure block whose interval
excludes zero.

The more informative part is the negative: **the difference representation, which is what the distilled encoder was built
to approximate, does not add information to the kernel.** That further undercuts the case for distillation in this project
and is consistent with the failure of every learned component tried.

## Status of the interval, and why

The paired bootstrap for `+second per-site block` against `base` **has not been run**. The job could not be created
because `qz.sii.edu.cn` stopped resolving partway through. The point estimates above are from four independent shards and
are consistent in sign on three of them, but **no interval exists and the result should not be quoted as established.**

That is the first item to run when the platform is reachable again:

```
python3 kdd/amk/enrich_boot.py <kdd_out dir> 1000
```

The per-assay results are already written to `cytolex-aakg-.../kdd_out/enrich_{0,55,110,165}.csv`, so it is a one-job
computation with no re-training.

## Cumulative method state

| configuration | score | interval |
|---|---:|---|
| two-block kernel | 0.6395 | — |
| **+ structure + neighbourhood** | **0.6481** | **[+0.0044, +0.0127]**, n=217 |
| + second per-site block | ~0.652 | **pending bootstrap** |

Everything above is at ridge 0.1, one seed, LLR mean arm, no identity terms.
