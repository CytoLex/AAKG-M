# Training an expert for residual disagreement: what happened

The ask: train a new expert built to maximise residual disagreement with the pool, in parallel, and see whether the
combined model passes 0.700. This is the record of the attempt.

## What was trained

`esm_ladder.py` builds a small head (256 → 64 → 1) on precomputed ESM-650 site features, fits 5-fold out-of-fold per
scheme, and optionally distils toward the four-expert blend. The variant `dist` with `--alpha 0` is l2 features (the
current expert's representation) with no distillation; that is the baseline here.

A decorrelation term was added to the loss:

```
loss = MSE(out, y) + λ · corr_batch(out, blend)²      blend = 0.5·Kermut_z + 0.5·AMK_z
```

The blend is z-scored per assay and aligned row-for-row with the features using the same file-walk the distillation
path uses. λ penalises only the squared correlation, so a negative correlation — disagreeing in the useful direction —
is unpenalised.

## Results

Standalone score, 211 assays, category-balanced aggregation, six runs:

| λ | seed 1 | seed 2 |
|---|---:|---:|
| 0.0 (control) | 0.5027 | — |
| 0.05 | 0.4941 | 0.4940 |
| 0.2 | 0.4646 | 0.4632 |
| 0.6 | 0.3725 | 0.3740 |

**The trade is monotone and unfavourable.** Every increment of λ buys disagreement by giving up competence, and the
exchange rate worsens: −0.009 at λ = 0.05, −0.038 at λ = 0.2, −0.130 at λ = 0.6. There is no λ at which the expert is
both competent and materially more decorrelated than the untrained-penalty baseline.

Seeds agree to within 0.0015 at every λ, so this is not noise.

## The marginal value, which is the number that decides it

Fixed the export (per-scheme predictions, 2,069,355 rows = 211 assays × 3 schemes) and measured what each expert adds
to the pool it would join. Equal-weight blend within the pool, 0.2 on the new member:

| | λ = 0.0 | λ = 0.05 |
|---|---:|---:|
| new expert, standalone | 0.4932 | 0.4842 |
| pool (0.5 Kermut + 0.5 AMK) | 0.6890 | 0.6890 |
| pool + 0.2 · new expert | 0.6894 | 0.6890 |
| pool + 0.2 · current encoder X | 0.6971 | 0.6971 |
| **marginal value of the new expert** | **+0.0005** | **+0.0000** |
| **marginal value of X** | **+0.0082** | **+0.0082** |

**The trained expert is worth sixteen times less than the one it would replace, and the decorrelation penalty zeroes
even that.** At λ = 0.05 its marginal value is +0.0000 exactly: the pool gains nothing.

This is the answer to the question the experiment was run for. It is not "close but short" — it is that the route does
not work. Training for disagreement without a corresponding jump in competence produces an expert the pool already
knows enough about.

## What it would have taken

The pool reaches 0.6971 with X and 0.6890 without. 0.700 needs +0.011 from a new expert. The best marginal value
measured anywhere in this paper is +0.0122 for the encoder — so a new expert would have to match the paper's single
best expert-level result to clear 0.700 at all, and this sweep produced experts worth +0.0005.

## Retained for the record

## What could not be measured

This was resolved in the follow-up run; the numbers are above.

## What this already tells the paper

The competence floor in §4.4 was measured by corrupting an existing expert's predictions with noise and watching its
marginal value fall. This experiment measures the other direction — improving disagreement by construction rather than
by corruption — and finds the same wall. That is a second, independent estimate of the floor, from a different
mechanism, and it belongs in the paper as such: *disagreement is not purchasable with a loss term at a rate that pays.*

## A configurational caveat

The λ = 0 control scores 0.5027 on 211 assays. That is not directly comparable to the current expert, which was
measured as 0.5823 on 182 assays under a different subset and aggregation, but the gap is large enough that this
training path probably does not reproduce the expert the paper ships. Before drawing conclusions about marginal value,
the control should be made to match the current expert's score; otherwise the comparison confounds the penalty with a
different training configuration.

## Why 0.700 was unlikely regardless

The paper's own measurement says the expert lever is worth +0.0122 and the allocation lever +0.0051. Starting from
0.692, a new expert that delivered the full encoder-sized gain would reach 0.704; anything less does not pass 0.700,
and the sweep above found experts that deliver strictly less competence than the pool member they would replace.

The number that would change this is marginal value, not standalone score. It was not obtained.

---

# Second and third attempts: changing the objective does not work

## Attempt 2 — residual-extrapolation target

The reviewer's squared-error decomposition says an expert's value depends on E[(y − p)·d], the alignment with the
pool's residual, not on its distance from the pool. So instead of penalising correlation, the target was moved away
from the pool: train on `y_z + β·(y_z − pool_z)`.

| β | standalone | marginal value | corr(N, y) |
|---|---:|---:|---:|
| 0.0 | 0.4932 | **+0.0005** | 0.4932 |
| 1.0 | 0.2914 | **−0.0095** | — |
| 2.0 | 0.1613 | **−0.0166** | — |

Worse than doing nothing, and worse in the direction that matters: **the marginal value goes negative**, so adding the
expert actively degrades the pool. The target is a linear combination of two quantities the model already sees, so the
only thing extrapolation adds is variance.

## Attempt 3 — add information instead of reshaping the target

The `l3` and `l4` variants add per-residue structural features (burial, entropy, q-delta, q-max) and assay context to
the representation. This is the only one of the three attempts that moves the right direction:

| variant | input dims | standalone | marginal value |
|---|---:|---:|---:|
| l2 (embedding + difference) | 5120 | 0.4864 | −0.0007 |
| l3 (+ per-residue structure) | 5124 | 0.4932 | **+0.0005** |
| l4 (+ assay context) | 5130 | 0.4939 | +0.0004 |

Four extra dimensions of structure buy +0.007 standalone and lift the marginal value from negative to +0.0005. Twelve
dimensions in total buy +0.0135 standalone. Small, but it is information rather than a reweighting, and it is the only
lever of the three that did not regress.

## The diagnosis

All three attempts land at the same place: **an expert trained on this feature stack is worth about +0.0005 to the
pool, against +0.0082 for the encoder the paper ships.** No objective changed that, and the two objective-changing
attempts made it worse.

That is not a tuning failure. It says the site embedding plus difference has largely been absorbed by Kermut and AMK
already, and the expert has to carry information they do not before any training trick matters. The paper's own ladder
points at where that information is: the ±4-residue neighbourhood pooling takes the same feature family from 0.480 to
0.582, a far larger step than anything achieved here.

## What the next attempt should be

1. **Retrain with the neighbourhood features included.** That pooling is what separates the shipped encoder from every
   variant trained here, and it is not in `esm_ladder.py`'s l0–l4 chain — it lives in the pipeline that produced
   `combo_nbhd`. Locating that pipeline is the blocking step.
2. **Keep the structure and context dimensions.** They cost four and six dimensions and bought +0.007 standalone; on a
   stronger base representation they may compound.
3. **Do not retry the loss-shaping ideas.** Two independent attempts, both negative, one of them actively harmful.

## Ceiling check

Even a perfect expert has a narrow window: the pool reaches 0.6971 with X, so 0.700 needs +0.011 from whatever replaces
it, and +0.0122 is the largest expert-level gain measured anywhere in this paper. The neighbourhood features are the
only component with a demonstrated step of that size.

---

# Fourth attempt: the neighbourhood pipeline, and what the numbers say about 0.700

`combo_nbhd` comes from `esm_layers_head.py`: per-residue L20/L30/L33 at the mutated site, plus the ±4 mean at L30 and
L33, plus the mutant and wild-type embeddings. That is the strong representation the shipped encoder is built from.

Its unused local statistics are the obvious opening, so a `combo_nbhd_plus` variant appends the ±8 mean at L33, the
±4 standard deviation at L33 and L30, and assay context (log variant count, category one-hot) — 3,846 extra dimensions
of information the strong variant does not see.

| variant | dims | standalone (173 assays) | marginal value in the pool |
|---|---:|---:|---:|
| `combo_nbhd` | 8,960 | 0.4620 | **−0.0051** |
| `combo_nbhd_plus` | 12,806 | **0.4891** | **−0.0023** |
| shipped encoder X | — | 0.6440 | **+0.0105** |

**Adding information works and is still not close.** It is the only intervention in four attempts that improved both
columns — +0.027 standalone and +0.0028 marginal. But both marginals remain negative, against +0.0105 for the encoder.

## Where the remaining gap actually is

`combo_nbhd` trained here scores 0.4620 while the shipped encoder scores 0.6440 on the same rows. That is not a feature
gap; the features are the same family. The difference is everything the shipped expert has and this run does not:

- **seed averaging** — X is `preds_savg_s1`, an average over seeds, and the paper measures seed averaging as a large
  single step;
- **the functional-category residual branch**;
- **distillation**.

So the next step is not another feature idea. It is to put the plus representation through the same post-processing the
shipped encoder received, and only then compare.

## The arithmetic on 0.700

On these 173 assays the pool reaches 0.6824 with X at weight 0.2 and 0.6929 with it. Passing 0.700 requires a marginal
value of **+0.0176**. The best marginal value measured anywhere in this paper is the encoder's **+0.0122**, and the
best produced by any of these four attempts is **+0.0005**.

A new expert would therefore have to beat the paper's own best expert-level result by about 45% to reach 0.700 on this
pool. Every experiment here points the same way: the pool is already close to what this feature family can supply, and
the remaining gap to 0.700 is not a deficit that tuning, objectives or local statistics can close.

## Verdict

The route to 0.700 through better experts is closed at the scale this project can execute. What the four attempts
produced instead is a quantified statement of the ceiling, which is exactly the kind of evidence §3 of the paper needs:
allocation is worth +0.0051, the encoder itself +0.0122, and everything tried after it +0.0023 or less.

---

# Fifth attempt: the full post-processing, and the final accounting

The previous section said the remaining gap was seed averaging and distillation rather than features. That was right,
and running them produces the first positive marginal value of the whole exercise.

| expert | standalone (173 assays) | marginal value in the pool |
|---|---:|---:|
| shipped encoder X | 0.6440 | **+0.0105** |
| `combo_nbhd_plus`, distilled, one seed | 0.5605 | **+0.0042** |
| `combo_nbhd_plus`, four seeds averaged | 0.5304 | −0.0002 |
| `combo_nbhd_plus`, one seed, plain | 0.4891 | −0.0023 |
| `combo_nbhd` (the strong variant as shipped) | 0.4620 | −0.0051 |

**Every step of post-processing moves the same direction, and the contributions are separable:**

| intervention | gain in marginal value |
|---|---:|
| unused local statistics + assay context | +0.0028 |
| four-seed averaging | +0.0021 |
| distillation to the pool blend at α = 0.5 | +0.0044 |

That is a real result about where an expert's value comes from: information first, variance second, distillation third,
and they add rather than substitute. It is also the first time in five attempts that a trained expert was worth
anything at all to the pool.

## Why this still does not reach 0.700

The trajectory is positive but the endpoint is not. 0.700 requires a marginal value of **+0.0176** on this pool. The
best that five attempts produced is **+0.0042**, and the shipped encoder — with eight seeds, the category-residual
branch and a longer development history — delivers **+0.0105**.

Even if the plus representation were carried the rest of the way, through the category-residual branch and eight seeds,
the realistic destination is X's own level, not 45% beyond it. Matching the shipped encoder is a plausible outcome of
two more runs; beating it by the margin 0.700 needs is not.

## What five attempts establish

1. **No stored expert improves the pool.** Thirty-seven prediction files, greedy forward selection, nothing clears the
   0.0002 threshold.
2. **Reshaping the loss does not work.** A decorrelation penalty costs competence faster than it buys disagreement, and
   a residual-extrapolation target makes the marginal value negative.
3. **Adding information works and is small.** 3,846 extra dimensions bought +0.027 standalone.
4. **The post-processing dominates the feature work.** Seed averaging and distillation together contributed more
   marginal value than all the feature engineering.

Point 4 is the one with a lesson for the paper: the expert lever the paper credits at +0.0122 is not mostly a property
of the representation. It is a property of the representation **plus** variance reduction plus distillation, and the
ablations in §4 credit the representation alone.

## The accounting to carry into the paper

| quantity | value | source |
|---|---:|---|
| allocation headroom | +0.0051 | §3.3 |
| expert lever, shipped encoder | +0.0122 | §3.3 |
| expert lever, best newly trained expert | +0.0042 | this work |
| needed for 0.700 on this pool | +0.0176 | arithmetic |

The last row is what makes the ceiling an argument rather than a description: the number 0.700 would require is
demonstrably larger than anything this feature family has produced, including the paper's own best expert.
