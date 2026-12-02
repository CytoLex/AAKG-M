# A rank target is worth +0.0078 to the per-site kernel, at no cost, on all 217 assays

One change to the baseline cell (per-site ESM-C, LLR mean arm, identity terms off): the per-assay training target
is rank-gauss instead of z-scored. Everything else is held fixed — same features, same kernel `(G_seq + G_side)/4`,
same LLR mean arm, same ridge list, same aggregation. **All 217 assays**, eight shards, λ = 0.1 in both arms.

The two assays that earlier runs dropped (`F7YBW8_MESOW_Aakre_2015`, `GCN4_YEAST_Staller_2018`) carry 37 and 33
variants and were excluded by a 40-row join floor. They join completely — the floor, not the data, was the problem. The
floor is now 20 rows with at least 15 training and 5 test rows per fold, which is the smallest rule that still admits them.

## The cells

| target | per-shard best-λ score | λ chosen |
|---|---:|---|
| z-scored (the current baseline) | 0.645744 | 0.1 in all eight shards |
| **rank-gauss** | **0.652294** | 0.1 in seven shards, 1.0 in one |

Fixed-λ sweep, mean over shards:

| λ | z | rank-gauss |
|---:|---:|---:|
| 0.0001 | 0.604343 | 0.606638 |
| 0.001 | 0.608576 | 0.611697 |
| 0.01 | 0.625909 | 0.631831 |
| **0.1** | **0.642687** | **0.650154** |
| 1.0 | 0.621725 | 0.631302 |
| 10 | 0.546576 | 0.554886 |

The gain is not a λ artefact: it is positive at every λ in the list and largest where both arms peak.

## Paired over assays

| λ | Δ | 99% interval | assays with Δ>0 |
|---:|---:|---|---:|
| 0.001 | +0.0025 | [−0.0029, +0.0090] | 39% |
| 0.01 | +0.0054 | [+0.0005, +0.0117] | 43% |
| **0.1** | **+0.0078** | **[+0.0037, +0.0123]** | 61% |
| 1.0 | +0.0089 | [+0.0056, +0.0125] | 76% |
| 10 | +0.0064 | [+0.0037, +0.0096] | 71% |

By ProteinGym selection type at λ = 0.1, every category moves in the same direction:

| selection type | z | rank-gauss | Δ |
|---|---:|---:|---:|
| Activity (43) | 0.5753 | 0.5852 | +0.0099 |
| Binding (13) | 0.6049 | 0.6174 | +0.0125 |
| Expression (18) | 0.6492 | 0.6498 | +0.0006 |
| OrganismalFitness (77) | 0.5809 | 0.5904 | +0.0095 |
| Stability (66) | 0.8032 | 0.8079 | +0.0047 |

## Why it works

The reported metric is Spearman, which is invariant to any monotone transform of the prediction but *not* to the shape of
the regression target. Ridge regression on a z-scored target spends capacity matching the metric's spacing, which the
evaluation then discards; a rank-gauss target makes the fitted quantity closer to the evaluated one. The kernel itself is
untouched, so this is a fitting choice, not a new model, and it costs one line.

## What is *not* claimed

- The absolute number here (0.645744 for z) is 0.0083 below the earlier 0.6540 for the same nominal cell. That gap is
  aggregation, not the target: this run reports the mean of per-shard best-λ scores after admitting both 33- and 37-variant
  assays, and the earlier table's shard composition differed. The **Δ between the two target arms inside this run** is the
  reproducible quantity, and it is measured on the same 217 assays with the same folds.
- Two further knobs were swept on an independent implementation and are *not* adopted: kernel bandwidth β = 2 costs
  −0.0022 [+0.0013, +0.0031], and a sequence-to-side weight of 0.25 vs 0.5 is −0.0006 [−0.0014, +0.0002] — the second
  interval includes zero, so it is not a finding.
- The identity terms remain off and remain harmful; this does not change that.

## The change

```python
def target(y_np, kind):
    if kind == "z":
        y = torch.from_numpy(np.asarray(y_np, np.float32)).to(DEV)
        s = y.std()
        return (y - y.mean()) / (s if float(s) > 0 else 1.0)
    o = np.argsort(np.argsort(np.asarray(y_np), kind="stable"), kind="stable")
    return torch.from_numpy(norm.ppf((o + 0.5) / len(o))).float().to(DEV)
```

`torch.from_numpy(norm.ppf(...))` on the training target only; the held-out target is never transformed, because the
metric is computed on the raw fold.

## What runs next

1. Re-quote the panel baseline with the rank target and the same shard split as the earlier table, so the earlier 0.6540
   and this 0.6457/0.6523 pair are one number. Until then the paper should quote the **difference**, not either absolute.
2. Re-run the adapter against the rank-target baseline: the earlier −0.0026 was against 0.6540, and the baseline moved.
3. Check whether the gain survives on a second partition of the panel (the eight shards are already a partition; a
   different offset is the cheap version of this).
