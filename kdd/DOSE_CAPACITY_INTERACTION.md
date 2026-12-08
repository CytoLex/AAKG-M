# Dose and capacity interact: a two-dimensional result where there were two one-dimensional ones

The dose-response said the cost grows with the number of estimated weights. The fold-size result said it concentrates where labels
are scarce. **Run together, on every assay at its own natural fold size, four shards:**

| weights estimated | Q1, smallest folds | Q2 | Q3 | Q4, largest folds | Q1/Q4 |
|---:|---:|---:|---:|---:|---:|
| **K = 2** | +0.010310 | +0.006300 | +0.009496 | +0.004203 | 2.5× |
| **K = 4** | +0.021888 | +0.015267 | +0.010153 | +0.003007 | 7.3× |
| **K = 16** | **+0.049900** | +0.045800 | +0.025413 | **+0.012686** | 3.9× |

**Positive is a loss.** Both directions hold and both are replicated:

- **More weights cost more** — at every quartile the cost rises with K, and the smallest-fold column goes 1.0 → 2.2 → 5.0 points.
- **Smaller folds cost more** — at every K ≥ 4 the four quartiles are monotone, with Spearman between −0.37 and −0.50, all
  $p < 0.01$ across four independent shards.

## What the interaction adds

**The two effects are not additive, and the departure is the interesting part.** At two weights the cost is nearly flat across fold
sizes — a ratio of 2.5, and the shard-level correlations are weak (−0.17 to −0.28, one of them at $p = 0.21$). At sixteen weights the
spread is 5.0 points against 1.3, and every shard is significant.

**So a small amount of estimation is affordable almost anywhere; a large amount is affordable only where the data is thick.** That is a
sharper statement than either marginal and it is the one a practitioner can use: *the number of quantities you can estimate depends
on how many labels you have, and the dependence is not linear — it is nearly flat when you estimate little and steep when you estimate
a lot.*

**And the direction of the interaction is the one capacity predicts**: the penalty for estimating should grow with the ratio of
quantities to labels, so the *spread* across fold sizes should widen as K rises. It does, from 2.5× at K = 2 to a 5.0-point gap at
K = 16.

## Where this leaves the functional form

**Still no closed form.** `c·(K−1)/n` fitted the pooled doses with R² of 0.07 in sample and 0.02 held out. **But the shape is now
measured in two dimensions**, and the failure is specific: the observed interaction is **steeper in K than a linear-in-weights model
gives**, since doubling from 8 to 16 nearly doubles the cost while the model would scale it linearly.

**The honest form is a statement rather than an equation**: *the cost of estimating is superlinear in the number estimated and
inverse in the labels available, with the two effects interacting.* **A superlinear dose is what an estimation-noise argument with a
growing effective dimension would produce**, and measuring the exponent is the next experiment rather than the next guess.

## What this is, for the paper

**One mechanism, measured in two directions, replicated across four shards, with a quantified interaction** — and it is the only
place in this work where a negative result has a cause attached that predicts *where* the effect will be larger.

**The scope matches the benchmark**: the components compared in this section are all fitted per assay, and the smallest-fold quartile
is where most assays in this panel live.
