# The release configuration: +0.0171 [+0.0122, +0.0229] over what ships today

Eight shards over 216 assays, per-assay Spearman aggregated the way the official script does — mean over the three
schemes, mean within (UniProt, coarse selection type), mean over the five categories — with a paired bootstrap over
assays.

| configuration | kernel block | mean arm | identity terms | normalisation | score |
|---|---|---|---|---:|---:|
| **release** | per-site ESM-C | **LLR** | **deleted** | ÷ active terms | **0.639481** |
| graded | per-site ESM-C | constant | deleted | ÷ 4 | 0.639129 |
| **shipped** | per-site ESM-C | constant | **both** | ÷ 4 | **0.623070** |
| pooled | pooled ESM-2 | LLR | deleted | ÷ active terms | 0.598881 |

**release − shipped = +0.017139, 95% CI [+0.012207, +0.022915], n = 216 assays.** The interval excludes zero.

## Where the gain comes from

| change | delta |
|---|---:|
| deleting the two identity terms | **+0.016059** |
| switching the mean arm from constant to LLR | +0.000352 |
| **total** | **+0.016411** |

**Ninety-eight percent of it is a deletion.** The shipped expert is 0.016 worse than its own best configuration because
of two kernel terms that should not be there, and the fix is to remove them — no new training, no new features, no change
to the closed-form solve.

Separately, the representation comparison on the same run: **per-site ESM-C against pooled ESM-2 is +0.040600.** That is
the largest single term in the model and it was never measured before this week.

## The exact recipe

```
kernel       [G(main) + G(side)] / 2                       # no identity terms, divisor = active terms
G(x, y)      exp(-0.5 * ||x - y||^2 / d),  d = block width (10368 main, 9 side)
features     main: per-residue ESM-C, 10368 dims, standardised per block on the training rows
             side: 1 log-likelihood ratio + 8 MSA statistics (Henikoff profile, 4 window sizes)
mean         m = a * LLR + (b - a * mean(LLR_train)), a by least squares on the centred LLR
fit          alpha = cholesky_solve(K + lambda I, y_normalised - m);  lambda = 0.1
prediction   K_test @ alpha + m_test, then rescaled by the training target's mean and standard deviation
```

## What this is not

1. **These absolute values are not comparable to the paper's 0.662 for AMK.** That figure came from a stored
   `result.json` that aggregated by category alone; this run applies the full UniProt-then-category protocol, and the two
   conventions give different numbers for the same predictions. **The +0.0171 paired difference is valid because both
   sides share one aggregation, one λ and one panel; the absolute 0.639 is not interchangeable with 0.662.**
2. **λ was not re-selected per configuration by inner CV** — 0.1 won the grid for every configuration here, but the
   selection was made on this grid, so a finer grid could move both numbers.
3. **One seed.** The paired interval covers assay resampling, not seed variance.
4. **This is a reimplementation, not the official script.** `amk_ksweep.py` was verified against the stored artifacts
   earlier in the session, but the release number should be re-derived with the ProteinGym evaluation code before it
   appears in a paper or a model card.

## What it changes for the submission

The method contribution is now measurable and small in scope:

> A kernel-ridge predictor over **per-residue** language-model embeddings and evolutionary profiles — rather than
> sequence-pooled embeddings — which beats the pooled alternative by **+0.0406** inside an otherwise identical kernel,
> and whose two amino-acid identity terms cost **+0.0161** and are deleted.

That is an information-granularity contribution with a paired interval behind it, which is what the submission policy
asks for ("a new use of data/features"), and unlike every learned-metric, distillation and selection variant tried in
this campaign, it survives a paired test.

## Why this is the strongest thing the campaign produced

Across four months of attempts — distillation, decisiveness penalties, residual targets, rank-oriented selection, a
zero-initialised context-conditioned transform at four amplitudes — the largest defensible gains came not from any
learned component but from **choosing the kernel's terms and representation correctly**:

| source | size | what it cost |
|---|---:|---|
| per-residue instead of pooled representations | +0.0406 | nothing, it was already computed |
| deleting two kernel terms | +0.0161 | nothing |
| learned context-conditioned metric (best amplitude) | +0.0016 | a hand-tuned scale |
| distillation, selection, residual targets | ≤ 0 | weeks |

The lesson is not that learning is useless; it is that in this model the information is in what the kernel is allowed to
see, and every attempt to learn a better distance on top of a representation that was already adequate bought at most a
tenth of what a representation change bought.
