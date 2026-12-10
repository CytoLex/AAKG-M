# Fixed-budget selection: the structured block helps at the tightest budget and nowhere else

**289 assay-fold cells, per-variant predictions, top-k recovered against the true top-k at three budgets.**

| budget | structured | structured + within-site | ordinary | structured − ordinary | random | lift |
|---|---:|---:|---:|---:|---:|---:|
| **1%** | **0.1593** | 0.1574 | 0.1518 | **+0.0075** | 0.01 | **15.9×** |
| 5% | 0.3046 | 0.3062 | **0.3084** | −0.0038 | 0.05 | 6.1× |
| 10% | 0.4035 | **0.4059** | 0.4023 | +0.0012 | 0.10 | 4.0× |

**The selection advantage is +0.0075 at the 1% budget — a 5% relative improvement — and it reverses at 5% and is a rounding difference at 10%.**

## What that says

**The structure helps where the decision is hardest.** A 1% budget on a few thousand variants is a few dozen picks, and that is the regime where a
better ordering is worth having; at 10% almost any informative ranker recovers two fifths of the truth and the differences wash out — **ordinary reaches
0.4023 and the lift is 4.0× either way.**

**And it is a smaller effect than the aggregate number suggests.** **+0.0040 on the official aggregate does not translate into a uniform selection
advantage**; it concentrates at the tightest budget, which is a more useful and more honest statement than a lift over random.

**Both models are far above random at every budget** — 15.9× and 15.2× at 1% — **so the comparison that matters is the 0.0075 between them, not either
one against a random ordering.**

## What it does not establish

**The 5% cell is negative**, so this is not a monotone selection benefit and it should not be described as one. **One budget out of three being
positive is a thin basis for a decision-relevance claim**, and the review's own recommendation applies: the claim worth making is that the structured
block is **no worse and better at the tightest budget**, which is what a practitioner choosing between them would need.

**And these are single-fold cells** — `fold_random_5` fold 0 only, 289 cells over 155 assays — **not the official three-scheme protocol**, so the
numbers here are comparable across the two arms but not to the aggregate table.
