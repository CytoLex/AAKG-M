# AMK's fit, reimplemented from scratch

Status of the two blockers named in `CONDITIONED_TRANSFORM_FEASIBILITY.md`, and what is measured so far.

## Blocker 1 resolved: the original fitting code was found and read

`/inspire/hdd/global_user/tangkezheng-253108540239/cytolex-mutation-context-v02-preparation-20260930/kernel_readout_v1.py`
— 483 lines, and it answers every open question about how AMK is fitted.

What it does, in full:

| stage | code | behaviour |
|---|---|---|
| transform | `fit_transform` / `transform` | per-block mean and std from the **training rows only**; inactive coordinates zeroed |
| kernel | `kernel` | `[G(main) + G(side) + 1[wt equal] + 1[mut equal]] / 4`, length scale = block dimension |
| means | `mean_models` | **two arms.** `K-feature`: constant `b`. `K-explicit-mean`: `a·llr + (b − a·llr_mean)` |
| solve | `solve_pair` | `alpha = cholesky_solve(K_tt + λI, residual)`, float64, `optimizer_steps = 0` |
| λ | `LAMBDAS` | `(1e-4, 1e-3, 1e-2, 1e-1, 1.0, 10.0)`, chosen by inner CV |

The two arms explain the `alpha` tensor's shape `(n_train, 2)`: **one column per arm**, and `mean_coefficients` is their
`(2, 2)` coefficient matrix.

## What was verified

`headroom/../amk/reimplement_fit.py` rebuilds the fit from scratch. On three assays × five folds:

| check | result |
|---|---|
| transform rebuilt from training rows vs stored state | **max abs difference ≤ 2.7e-15** in both mean and std |
| Gram matrix rebuilt at full training size | constructs cleanly, 531–1,270 rows per fold |
| scheme recorded in `summary.json` | `fold_modulo_5` for every fold in this directory |

The transform agreement to machine precision means the standardisation — which is where "assay-adaptive" actually lives —
is reproduced exactly. The kernel was already verified separately against stored predictions at 2.4e-14
(`submission/KERNEL_RECONSTRUCTION.md`).

## What is not yet verified, and why it matters

**The full `alpha` was not compared against the stored one**, because the target vector was not available in this job:
`side/<assay>.pt` records `target_access: false`, and the labels live in the full-217 output tree and the OOF bundle.
Joining them and comparing `alpha` (and the predictions) is the remaining piece of a complete step-0 check.

Two layout facts found along the way, both needed for the refit:

- `cytolex-kernel-readout-20261003-v1/` holds **six assays, one scheme (`fold_modulo_5`), five folds each** — it is a
  validation subset, not the panel. The 217-assay per-scheme outputs are in `cytolex-kernel-full217-20261003-v1/output/`.
- Per-arm predictions live in `fold<k>/K-feature/` and `fold<k>/K-explicit-mean/`, not in a single `predictions.csv`, so
  a verifier has to read both arm directories.

## What this means for the proposed route

The proposal assumed reproducing AMK's fitting was the first job. Measured status:

| item | status |
|---|---|
| kernel recovered | ✅ verified to 2.4e-14 against stored predictions |
| fitting procedure recovered | ✅ read in full from the original source |
| transform reimplemented | ✅ matches stored state to 1e-15 |
| Gram matrix rebuildable at training size | ✅ |
| `alpha` and predictions verified on the panel | ⬜ blocked on the label join and the arm-directory layout |
| adapter inserted at B = 0, identity checked | ⬜ next |
| per-fold ridge vs joint posterior compared | ⬜ next |

**So the route is a modification of working code, as hoped, and the remaining step-0 gap is a data-plumbing task rather
than a modelling one.**

## The two fitting targets, when they run

The proposal asked for both, and they are genuinely different objects:

- **Per-fold ridge** (what AMK does): λ chosen per assay-fold by inner CV over six values; the identity at `B = 0`
  holds exactly.
- **Joint posterior** (what the proposal describes): one fit over all training labels of the fold, sharing a single
  λ. The `B = 0` identity holds here too, but the resulting `ŷ_A` is *not* AMK's — it is a different estimator — so the
  comparison between the two has to be run before either is used as the baseline that later numbers are measured
  against.

That distinction is the thing to settle first: a "step 0 equals AMK" claim is only true under the per-fold ridge target.

## Cost of the remaining work

- Label join and arm-directory reader: small, one script.
- Full step-0 verification on 217 assays × 3 schemes × 5 folds: the transform and Gram matrices are cheap; the cost is
  I/O over the cached blocks, order of a few hours of wall clock for the whole panel.
- The adapter itself: the metric perturbation is a rank-16 update to the 10,368-dim main block, refitted by Cholesky in
  seconds per fold.
