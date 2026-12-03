# Step 1: the mean-pooled ESM-2 block does not help — saturation, not starvation

The first of the three information experiments: add the mean-pooled ESM-2 650M view (1280 dims per variant, already on
disk) as an **additional** kernel block, not as the replacement it had been tested as before.

216 assays, λ 0.3, same closed-form fit:

| configuration | blocks | score | vs best |
|---|---|---:|---:|
| **`plus_both`** (current best) | main, side, struct, site650, delta650 | **0.655022** | — |
| `plus_both_emb` (+ pooled) | the above + pooled | 0.652304 | **−0.002718** |
| `plus_emb` (sparse base + pooled) | main, side, struct, pooled | 0.650682 | +0.001632 vs `base` |
| `base` | main, side, struct | 0.649050 | — |

## What this says

**The pooled view adds +0.0016 to the sparse configuration and subtracts 0.0027 from the rich one.** The same block, same
folds, same fit — its value depends entirely on what it is added to.

That is **saturation, not starvation**. Once the model already sees a per-residue ESM-C view, a per-site ESM-2 650 view,
and the mutant-minus-WT difference at the site, the whole-sequence mean-pooled vector is a coarser view of information
already present, and it dilutes rather than adds.

**So the "every block adds" pattern from last round was over-read.** What the record actually shows is a refinement:

> A block adds in proportion to how much information it carries **that the model does not already imply**. Sequence views
> saturate quickly — three of them is enough. Structures, which the model sees only as a distribution summary, have not
> been sampled at all.

That is also why the representation comparison was worth +0.040 while every subsequent sequence block was worth +0.002 to
+0.006: the first view was the one that mattered, and the marginal value of another sequence view falls fast.

## The consequence for step 2

The remaining information experiments should be chosen for **what is absent**, not for what is merely available. The
structural block currently contains `logq[mutated position]` (20 numbers), a log-likelihood ratio, and a ±4 neighbourhood
sum — all drawn from the inverse-folding distribution, **none of it geometry**. There is no burial, no distance, no
contact count, and for a multi-mutant there is no representation of how far apart the mutated sites are.

**A distribution summary and a geometry are not the same information**, so that is the block with the best chance of
adding rather than diluting. It is also the one relationship Kermut models explicitly and this model cannot express at
all.

## Step 1 verdict

**Negative, and recorded as such.** The mean-pooled ESM-2 view is not an information gap, and adding it to the best
configuration costs 0.0027. It should not be added.
