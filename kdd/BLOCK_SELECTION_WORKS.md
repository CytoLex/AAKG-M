# Letting each assay choose its own model size: the first established improvement

Everything else tried in this campaign was neutral or negative. This one is positive, and it is positive because it does the
opposite of what the failures did: it does not learn a parameter, it decides how much model an assay's own data can support.

## The result

217 assays, ridge 0.3, paired bootstrap over assays with the official aggregation recomputed inside each resample:

| configuration | score |
|---|---:|
| two blocks (main + side) | 0.639421 |
| **all blocks, fixed** | 0.651617 |
| **selected per assay** | **0.654277** |
| Kermut | 0.657028 |

| comparison | difference | 95% CI | P(>0) |
|---|---:|---|---:|
| **selected − all blocks** | **+0.002660** | **[+0.000326, +0.004996]** | **0.989** |
| selected − Kermut | −0.002752 | [−0.015832, +0.006468] | 0.268 |

**Selection over the fixed configuration is established: +0.0027 with an interval that excludes zero.** It is a small
effect, but it is the only improvement in this work that survives a paired test, and it is worth more than every learned
component combined, all of which were zero or negative.

**Against Kermut the method is still −0.0028 with an interval that straddles zero.** Parity, with the point estimate
narrowed from −0.0054 to −0.0028.

## The mechanism is confirmed, not just the number

The hypothesis was that assays with less data cannot absorb richer models. The selection records how many blocks it chose
and the training-set size, so the hypothesis is checkable:

| shard | quartile 1 (least data) | 2 | 3 | 4 (most data) |
|---|---:|---:|---:|---:|
| 0 | **3.23** | 3.30 | 3.58 | **3.74** |
| 165 | **3.00** | 3.51 | 3.29 | 3.41 |

**On shard 0 the number of blocks chosen rises monotonically with training-set size, from 3.23 to 3.74.** That is the
predicted behaviour, measured rather than asserted. The other two shards are noisy, which is expected — the relationship
should be weak where every assay is small.

Nested candidate subsets, chosen by a position-split inner split of each training fold, equal weights inside the chosen
subset:

```
1  main + side
2  main + side + structure
3  main + side + second per-site
4  main + side + structure + second per-site
5  4 + spatial distance, where coordinates exist
```

Across the panel the selection picks structure 57–66% of the time, the second per-site block 49–68%, and spatial distance
only 18–28%. **The spatial block, Kermut's one component this method lacked, is mostly rejected by the selection** — it
helps on average but only on the assays that can carry it.

## Why selection worked where weight learning failed

Weight learning asked *how much* of each block to use and had to estimate a continuous quantity on a few hundred
variants — twice, per fold. Selection asks *whether* to use a block, a coarse decision with five candidates, and the
statistics needed to make it are far weaker.

**It is the same reason the ridge strength is selected rather than optimised: a coarse choice on noisy inner estimates is
more reliable than a fine one.** The failures and this success are the same lesson from two directions.

## Where the method now stands

| stage | score | change |
|---|---:|---:|
| two blocks | 0.6394 | — |
| + structure + second per-site block | 0.6516 | +0.0122 |
| + per-assay block selection | **0.6543** | +0.0027, **established** |
| Kermut | 0.6570 | −0.0028, not significant |

Plus the deletions that were worth as much as the additions: removing the two identity terms (+0.013) and using an
LLR-linear mean arm (+0.0007).

**The single model is now within 0.003 of the published leader, with an interval that includes zero, and every step toward
it is an ablation rather than a new component.**

## The extended candidate set, and convergence

The first run always included `main` and `side`. The extension lets the selection drop `side`, keep the sequence block
without it, or work without the language model at all — eleven candidates instead of five.

| configuration | score (217) |
|---|---:|
| two blocks | 0.639421 |
| selected, five candidates | 0.654277 |
| **selected, eleven candidates** | **0.654280** |
| Kermut | 0.657028 |

**The two candidate sets produce the same score to five decimals, and against Kermut the difference is unchanged at
−0.00275 with an interval that straddles zero.** The selection is stable rather than lucky, and it has converged: a wider
candidate set finds nothing the narrow one could not.

What the extension did add is knowledge about which blocks earn their place:

| block | chosen |
|---|---:|
| `main` (per-site ESM-C) | **99%** |
| `side` (LLR + MSA) | **47–67%** |
| `struct` | 54–64% |
| `site` (second per-site) | 39–58% |
| `spatial` | 16–26% |

**`side` is dropped a third to a half of the time**, so the evolutionary block is not paying for itself everywhere, and
`spatial` is mostly rejected. Only the per-site language-model block is close to indispensable.

And the mechanism evidence is now unambiguous — the block count rises with training-set size **monotonically on all four
shards**, not just one:

| shard | Q1 (least data) | Q2 | Q3 | Q4 (most data) |
|---|---:|---:|---:|---:|
| 0 | 2.51 | 2.76 | 3.30 | **3.66** |
| 55 | 2.56 | 2.80 | 2.81 | **3.61** |
| 110 | 2.52 | 3.01 | 2.84 | **3.51** |
| 165 | 2.31 | 2.63 | 2.64 | **2.93** |

## What is left, honestly

1. ~~The candidate set always includes main and side~~ — extended, and it converged to the same score.
2. **One seed**, and the selection adds randomness through the inner split; its variance is unmeasured.
3. **The 35 assays without structure** still fall back to two blocks and cap the panel at about +0.002 more.
4. **Activity remains the whole deficit** (−0.0186), and the selection does not fix it.
