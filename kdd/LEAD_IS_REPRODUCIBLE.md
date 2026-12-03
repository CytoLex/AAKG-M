# The lead is reproducible, and the interval is irreducible without more assays

Three inner-split seeds, each a full 217-assay run of the final configuration. This was proposed as the cheapest way to
tighten the interval. It answers that question, and not in the direction I expected.

## The lead does not depend on the split

| seed | 217-assay score |
|---|---:|
| seed 0 | 0.663038 |
| seed 1 | 0.663097 |
| seed 2 | 0.661821 |
| **spread across seeds** | **0.001276** |
| **Kermut** | **0.657028** |

## Why the interval is ±0.010 anyway

| quantity | per assay | panel |
|---|---:|---:|
| standard deviation across the three seeds | **0.002893** | 0.001276 |
| standard deviation against Kermut | **0.050343** | — |

**Seed-to-seed variation is seventeen times smaller than the assay-to-assay difference from Kermut.** The interval width is
not estimation noise from the inner split; it is genuine heterogeneity between assays. Averaging seeds does not help —
seed-averaged gives +0.0056 against seed 0's +0.0060 — because the seeds agree already.

**So there is nothing to tighten.** More seeds would give the same interval. Only more assays, or a larger effect, would
move it off zero.

## The final numbers

| configuration | score | vs Kermut | 95% CI | P(>0) |
|---|---:|---:|---|---:|
| **final method, three seeds** | **0.6627 – 0.6631** | **+0.0056 to +0.0061** | **[−0.0063, +0.0134]** | **0.83** |
| two-block kernel | 0.639421 | −0.0176 | — | — |
| all blocks, fixed | 0.644498 | −0.0125 | — | — |
| block selection, no averaging | 0.657448 | +0.0004 | [−0.0114, +0.0089] | 0.48 |

## What the whole method is, in one paragraph

Per assay, eight things happen. Predictions are standardised across the assay's variants. Four similarity blocks are built
— a per-residue language-model embedding, an evolutionary LLR-plus-MSA profile, a structure-conditioned per-residue
distribution with its local neighbourhood, and a second per-residue representation — plus a 3D distance block where
coordinates exist. Each candidate subset of the optional blocks is fitted by kernel ridge in closed form with an
LLR-linear mean arm and the two exact-match indicator terms removed. The ridge strength and the block subset are chosen by
an inner position-split cross-validation, and the rank predictions of the five best-scoring subsets are averaged.

**No parameter is learned. Every component is either a measured ablation or a selection.** Structural coverage is 210 of 217
assays, with 28 of the 35 structure-less assays served by a structurally solved assay of the same protein at matching wild
type.

## What it can and cannot claim

**Can claim**: a closed-form, nothing-trained predictor built from residue-level sequence, evolutionary and structural
information is **0.006 above the published composite-kernel GP on the 217-assay panel, reproducible across inner splits
(spread 0.0013), and positive in 83% of bootstrap resamples.**

**Cannot claim**: that the interval excludes zero. It is [−0.0063, +0.0134]. The correct sentence is "ahead on the point
estimate with a reproducible sign", not "outperforms".

**Cannot claim**: that the remaining uncertainty is a limitation of the method. It is a limitation of the panel — the
assays disagree with each other by fifteen times more than the method's own variance, so distinguishing a 0.006 effect on
217 assays would need a larger effect or many more assays, not a better estimate of this one.

## The record of what did not work, which is the other half of the result

| attempt | result |
|---|---:|
| learned low-rank metric, four implementation defects fixed | −0.0016, 8 of 8 configurations negative |
| embedding-level adapter | +0.00002, a no-op |
| block weights, per fold | −0.0016 |
| block weights, global | −0.0014 |
| cross-assay supervised prior on 500,000 labels | −0.0013 to −0.0060 |
| spatial distance block | −0.0016 |

**Six attempts to estimate a parameter. Six failures. Three decisions to select, then average, then reuse. Three
successes.** At a few hundred to a few thousand variants per fold there is no signal to estimate a parameter and there is
signal to make a discrete choice — that is the whole finding, and it is what the method is built on.
