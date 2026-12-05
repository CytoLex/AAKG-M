# Where this stands, in full

## The method and its number

> A single kernel-ridge predictor, fitted in closed form with **nothing trained**, over five information blocks — per-residue
> language-model embeddings, an evolutionary LLR + MSA profile, a structure-conditioned per-residue distribution with local
> neighbourhood, a second per-residue representation and a mean-pooled representation. Two decisions are made per assay-fold
> by position-split inner cross-validation — the ridge strength and which optional blocks to use — and the reported
> prediction averages the rank predictions of the five best-supported configurations over three inner-split seeds.

| | score | vs Kermut | 95% CI | resamples positive |
|---|---:|---:|---|---:|
| **this method, 217 assays** | **0.663235** | **+0.006206** | **[−0.0058, +0.0144]** | **0.828** |
| Kermut, identical folds | 0.657028 | — | — | — |

Per assay **134 wins, 83 losses**. Reproduced by `python3 kdd/amk/reproduce_selfcontained.py` from a fresh clone.

## The complete ledger of what was tried

**Five additions, all measured, three of them positive above noise:**

| addition | effect at panel level | status |
|---|---:|---|
| structural block with neighbourhood | **+0.0122** [+0.0044, +0.0127] | established |
| per-assay block selection | **+0.0027** [+0.0003, +0.0050] | established |
| reused structural assets for 28 assays | **+0.0034** | established |
| top-5 averaging over candidates | **+0.0053** | sign-consistent |
| second per-residue representation | +0.0042 [+0.0019, +0.0065] | established |
| mean-pooled as a candidate | +0.0001 | **neutral** |
| **global distance profile as a candidate** | **−0.0000** (0.663157 vs 0.663185) | **neutral** |

**Eight borrowed mechanisms, every one neutral or negative:**

| mechanism | result |
|---|---:|
| marginal likelihood for selection | −0.0001 |
| Bayesian model averaging | −0.0071 |
| learned low-rank metric (four defects fixed) | −0.0016, 8 of 8 negative |
| embedding adapter | +0.00002 |
| block weights per fold | −0.0016 |
| block weights globally | −0.0014 |
| cross-assay prior on 500,000 labels | −0.0013 to −0.0060 |
| spatial distance kernel | −0.0016 |

**The pattern is the finding.** Eight estimation attempts failed; three selection decisions worked; the last two additions
were exactly zero. At a few hundred labelled variants per fold there is signal to make a discrete choice and none to
estimate anything continuous.

## The last experiment, and why it is the last

The category diagnostic found something real: **on the 42 Activity assays that have structure, a global distance profile is
worth +0.0092 on its own**, and Activity is 20% of the official score where the method is behind. That looked like the hole to
fill.

**Added as a candidate across the whole panel, it changed the panel score by 0.00003.** The block helps where the diagnostic
said it would — shard 55, the weakest, improved by +0.0029 — and the panel does not move, because Activity is a fifth of the
score and the candidate list getting longer costs back what the block gains.

**That is the fifth neutral result in a row and the clearest statement of saturation available.** The method is at a fixed
point: 0.663 under held-out cross-validation, 0.663 under marginal likelihood, 0.663 across three seeds, and 0.663 with or
without the distance block.

## What is delivered, and what is not

| item | state |
|---|---|
| the number, reproducible from a fresh clone | **delivered** |
| per-assay artefact committed (277 KB) | **delivered** |
| method section rewritten around the reproduced result | **delivered** |
| `compute_fitness.py` fit-then-score wrapper | **written, runs, reproduces within ±0.018** |
| wrapper verified against the released numbers | **no** — one assay is invariant at −0.018 across three fixes |
| Dockerfile, model card, feature shipping | not done |

## Two things I would say to someone picking this up

**The number is real and the method is at its ceiling.** 0.663235 against 0.657028, reproducible, criterion-invariant, seed-stable — and not statistically distinguishable, because assay heterogeneity is seventeen times the seed variance. More experiments of the kind run here will return neutral results; five in a row did.

**What is left is not science.** Two items: the wrapper residual (a deliverable problem, and the binding constraint on
submitting anything), and Activity/Binding (40% of the score, where the method loses and no block tried so far recovers it).
Neither is likely to move the number much, and both are worth more than another mechanism test.

**And the claim must stay where the evidence is**: above the published baseline by 0.006 with an interval that includes zero,
not the best number on the benchmark — AutoScientists reports 0.700 and this project's own fusion 0.694, and both are
ensembles.
