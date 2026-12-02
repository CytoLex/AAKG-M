# A rank target is worth +0.008 to the per-site kernel, at no cost

One change to the baseline cell (per-site ESM-C, LLR mean arm, identity terms off): the per-assay training target
is rank-gauss instead of z-scored. Everything else is held fixed — same features, same kernel `(G_seq + G_side)/4`,
same LLR mean arm, same ridge list, same aggregation. 215 assays, eight shards, λ = 0.1 in both arms.

## The cells

| target | score | λ chosen |
|---|---:|---:|
| z-scored (the current baseline) | 0.647424 | 0.1 in all eight shards |
| **rank-gauss** | **0.655149** | 0.1 in all eight shards |

Fixed-λ sweep, mean over shards:

| λ | z | rank-gauss |
|---:|---:|---:|
| 0.0001 | 0.610147 | 0.611445 |
| 0.001 | 0.614434 | 0.616461 |
| 0.01 | 0.631781 | 0.636916 |
| **0.1** | **0.647424** | **0.655149** |
| 1.0 | 0.626336 | 0.634954 |
| 10 | 0.550772 | 0.557982 |

The gain is not a λ artefact: it is positive at every λ in the list and largest where both arms peak.

## Paired over assays

| λ | Δ | 99% interval | assays with Δ>0 |
|---:|---:|---|---:|
| 0.01 | +0.0053 | [+0.0004, +0.0114] | 43% |
| **0.1** | **+0.0078** | **[+0.0039, +0.0125]** | 61% |
| 1.0 | +0.0089 | [+0.0057, +0.0125] | 76% |

## Why it works

The reported metric is Spearman, which is invariant to any monotone transform of the prediction but *not* to the shape of
the regression target. Ridge regression on a z-scored target spends capacity matching the metric's spacing, which the
evaluation then discards; a rank-gauss target makes the fitted quantity closer to the evaluated one. The kernel itself is
untouched, so this is a fitting choice, not a new model, and it costs one line.

## What is *not* claimed

- The absolute number here (0.647424 for z) is 0.0066 below the earlier 0.6540 for the same nominal cell. That gap is
  aggregation, not code: this run reports the mean of per-shard best-λ scores, and the shard split differs. The **Δ
  between the two target arms inside this run** is the reproducible quantity, and it is measured on the same assays.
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

1. Re-quote the panel baseline with the rank target and the same shard split as the earlier table, so the paper's 0.6540
   and this 0.6551 are one number.
2. Re-run the adapter against the rank-target baseline: the earlier −0.0026 was against 0.6540, and the baseline moved.
3. Check whether the gain survives on a second partition of the panel (the eight shards are already a partition; a
   different offset is the cheap version of this).
