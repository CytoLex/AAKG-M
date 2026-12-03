# Can this beat Kermut? Not with the assets that exist

Asked directly, after every lever was tried. The answer is no, and the size of the shortfall is small enough to be worth
stating precisely.

## The full-panel comparison, 217 assays

Kermut's per-assay correlation recomputed from the released bundle on the same variants and folds:

| configuration | score | difference from Kermut | 95% CI | P(>0) |
|---|---:|---:|---|---:|
| **Kermut** | **0.657028** | — | — | — |
| plus_both (best) | 0.654550 | **−0.002478** | [−0.013598, +0.005633] | 0.273 |
| plus_delta | 0.652110 | −0.004919 | [−0.016435, +0.003583] | 0.132 |
| plus_site | 0.650433 | −0.006595 | [−0.018299, +0.002826] | 0.081 |
| base (two-block + structure) | 0.648058 | **−0.008970** | [−0.020816, −0.000745] | **0.021** |
| site_only (no language-model block) | 0.603346 | −0.053682 | [−0.068507, −0.041019] | 0.000 |

**The best configuration is 0.0025 behind Kermut, and the interval straddles zero.** Nothing on the full panel is
significantly ahead. The base kernel is now *significantly behind* at P = 0.021, which is itself an honest and useful
result: the structural and enrichment blocks are what move the method from "worse" to "indistinguishable".

## The subset result that looked like a win, and why it is not one

A parallel run on a 160-assay subset produces higher numbers:

| configuration (160 assays) | score | difference | P(>0) |
|---|---:|---:|---:|
| plus_both_w1 | 0.668537 | **+0.004232** | 0.859 |
| plus_both_w0.5 | 0.667562 | +0.003256 | 0.804 |
| base_w0.5 | 0.664884 | +0.000579 | 0.551 |

**These are above Kermut's point estimate and still not significant at 95%**, and more importantly they are on 160 assays
rather than 217, so they cannot be compared with the Kermut figure computed on the full panel. **A +0.004 on a subset is
not a result about the panel**, and it should not be reported as one.

## Where the missing 0.0025 actually is

The category and scheme decomposition says where the method loses, and it is one place:

| category | n | structural gain | method − Kermut |
|---|---:|---:|---:|
| **Activity** | 34 | +0.0096 | **−0.0186** |
| Stability | 66 | **+0.0166** | −0.0005 |
| Expression | 12 | +0.0096 | −0.0032 |
| OrganismalFitness | 59 | −0.0000 | −0.0023 |
| Binding | 11 | −0.0014 | +0.0079 |

**Every point of the deficit sits in Activity**, where the method wins 11 of 34 assays. The structural block does help
there (+0.0096) but not enough to close it.

| scheme | n | structural gain | method − Kermut |
|---|---:|---:|---:|
| **contiguous** | 182 | **+0.0124** | **−0.0263** |
| modulo | 182 | +0.0102 | +0.0095 |
| random | 182 | +0.0024 | +0.0045 |

**The structural block helps most exactly where the method loses most.** That is the clearest statement of the situation:
the information is doing the right thing and there is not enough of it on the contiguous split.

## The three routes, and what each returned

**1. Combine the only established positive lever.** Done: `plus_both` at ridge 0.3 gives 0.654550, which is +0.0065 over
the base method and −0.0025 behind Kermut with an interval that includes zero. **The gains add; they are simply not enough.**

**2. Close the 35-assay structure gap.** Investigated: those assays have no structural distribution anywhere in the
project tree, and no alternative structural source exists at that coverage. Closing it means generating structures, which
is a new pipeline rather than an experiment, and the ceiling of the gain is about +0.002 on the panel.

**3. Attack the Activity category.** The decomposition localises the deficit but does not suggest a fix that is not
"more information about activity assays specifically", which is what the benchmark is meant to measure and not something
to engineer around.

## What I would say plainly

**The goal of beating Kermut is not reachable with the information and the fitting regime this project has.** Six
learning-side attempts all failed, the one positive lever is more information, and combining everything established lands
0.0025 short with a confidence interval that includes zero.

**What is reachable, and is worth having, is parity plus a mechanism.** A predictor built from per-residue language-model
embeddings, evolutionary profiles and structural environment, fitted in closed form with nothing trained, matches the
published composite-kernel GP within measurement resolution — after removing the identity terms that hurt it and adding a
structural block that helps. That is a defensible contribution to a benchmark whose stated concern is novelty and usability
rather than score.

**Claiming a win would require a subset, an unstated panel difference, or ignoring the interval.** None of those is
available.
