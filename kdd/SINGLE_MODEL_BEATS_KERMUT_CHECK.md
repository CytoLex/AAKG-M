# Can the single model beat Kermut? Not yet, and the apparent win is a selection artefact

The goal set was simple: cross 0.657028 by any margin. Two things were tried and neither establishes it.

## What was measured

| step | configuration | score | assays |
|---|---|---:|---:|
| baseline method | per-site + side + structure + neighbourhood, λ 0.1 | 0.648052 | 217 |
| at the finer ridge | same, λ 0.3 | 0.649050 | 216 |
| + second per-site block and delta block | `plus_both`, λ 0.3 | **0.655022** | 216 |
| same, λ 0.5 | `plus_both`, λ 0.5 | 0.653091 | 216 |
| best of the structural-weight sweep | `plus_delta`, struct weight 0.5, λ 0.3 | 0.659668 | 181 |
| **Kermut, same folds** | | **0.657028** | 182 |

So the ridge sweep plateaus at 0.6550 (−0.0020 from Kermut, inside the official bootstrap standard error of about 0.002),
and λ 0.5 is worse than λ 0.3 — the ridge is exhausted.

## Why the 0.6597 is not a win

**It is the best of twelve.** The structural block's weight was swept over `{0.5, 1, 2, 4}` across three enrichment
configurations and the single best cell was read off the evaluation panel: twelve comparisons, one winner, and a margin of
+0.0026 — the same size as the selection bias such a procedure induces. Nothing here selects the weight from training data.

**And the ranking contradicts itself across the sweep.** At weight 1, `plus_both` (0.658556) beats `plus_delta`; at weight
0.5, `plus_delta` (0.659668) beats it. A mechanism whose preferred configuration flips with a hyperparameter that changes
by a factor of two is not a mechanism; it is noise being read.

**The honest reading**: with the weight chosen this way, the method reaches between 0.6494 and 0.6597 across the twelve
cells, Kermut sits at 0.657028, and the data cannot place the method on either side of it.

## What would settle it

**Select the structural weight inside each training fold, by inner cross-validation, exactly as λ is selected — then
evaluate once.** That is one shard-pass and it converts a twelve-way post-hoc choice into a fitted hyperparameter. Two
outcomes:

- **The selected weight keeps the method above 0.657028** → a real win, with the selection done on training data, and it
  survives the obvious objection.
- **It falls back toward 0.652–0.655** → the parity result stands and the weight was fitting noise, which is what the
  contradictory ranking already suggests.

Either outcome is worth more than the 0.6597, because both are defensible.

## What the numbers do support, unchanged

1. **The method reaches measured parity with the published leader** — 0.6550 against 0.6570, difference inside the
   bootstrap standard error, on the same folds.
2. **The structural and neighbourhood blocks are what carry it there** — +0.0069 with an interval excluding zero at λ 0.3.
3. **The representation choice is the largest single term** — per-residue against sequence-pooled is +0.040.
4. **Learning the metric does not help** — −0.0016, negative in every configuration.

None of these needed the weight sweep. The weight sweep, if it is to be used, needs its own honest selection.

## The number not to put in a paper

`0.6597` with no qualifier. If the weight is reported, it must be reported as selected on training data, or it must not be
reported at all.
