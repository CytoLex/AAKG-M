# The method reaches statistical parity with Kermut, and that is the strongest claim available

Kermut's per-assay rank correlation was **recomputed from the released out-of-fold bundle**, so the comparison uses the
same variants, the same folds and the same official aggregation as this method's numbers. Comparing a number from one
pipeline against a number from another would not have been a comparison.

217 assays, paired bootstrap over assays, 1000 resamples:

| model | score |
|---|---:|
| **Kermut** (recomputed here, same folds) | **0.657028** |
| method (per-residue + MSA + structure + neighbourhood) | 0.651772 |
| two-block kernel (per-residue + MSA only) | 0.642200 |

| comparison | difference | 95% CI | P(>0) |
|---|---:|---|---:|
| **two-block kernel − Kermut** | **−0.014828** | **[−0.028796, −0.004578]** | **0.001** |
| **method − Kermut** | **−0.005257** | **[−0.020811, +0.005736]** | **0.156** |

## What this establishes

**The two-block kernel is significantly worse than Kermut.** Its interval lies entirely below zero and only one resample in
a thousand reverses the sign. That is the honest starting position and it should be stated: per-residue features with an
evolutionary side block, on their own, do not match the published leader.

**Adding the structural block and its neighbourhood moves the method into statistical parity.** The point estimate is still
below Kermut (−0.0053) but the interval straddles zero, so **the data cannot distinguish them**. The gap narrows from
−0.0148 to −0.0053, and only the second of those is inside the measurement's resolution.

**So the contribution is not "a better model". It is: a model built from different information — residue-level sequence,
evolutionary profiles, structural environment — reaches the same measured performance as the published composite-kernel GP,
and the structural block is what carries it there.**

That is a claim a reviewer can check, it is consistent with every ablation in this work, and it does not require claiming a
new best.

## What must not be claimed

- **Not "outperforms Kermut".** The point estimate is negative and the honest interval includes it.
- **Not "matches Kermut with the two-block kernel".** That variant is significantly worse.
- **Not "a new kernel".** The construction is Kermut's family; the difference is what it is fed.

## How this changes the framing

The method section should lead with the parity result rather than with the internal ablation, because parity against a
published system is the only external anchor this work has. The ablation then explains *how* parity is reached: residue
level rather than pooled (+0.040), structure and neighbourhood (+0.0069, interval excluding zero), identity terms deleted
(+0.013), and nothing learned on top (−0.0016 if attempted).

## Caveats

- **One seed** for the method, and Kermut's number is from the released predictions rather than a fresh fit — the folds are
  identical, so the pairing is sound, but Kermut's own seed variance is unmeasured here.
- **λ = 0.3** for both method configurations; Kermut has no equivalent knob in this comparison.
- **The method uses structural features on 182 of 217 assays** and falls back to two blocks on the other 35, so the parity
  is achieved with a declared mixture, not uniformly.
- **The parity is at the level of the official aggregate**, not per assay. Per-assay wins and losses are available from the
  same CSVs and would show where the exchange happens.
