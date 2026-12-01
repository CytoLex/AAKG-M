# Feasibility of the proposed route: structure-conditioned representation transform inside AMK

Response to the external proposal: keep AMK as an exactly-reproducible step 0, learn a structure-conditioned transform
of the mutation representation, and refit the same kernel. Three arithmetic corrections accepted, and one finding that
makes the route much cheaper than the proposal assumes.

## 1. The corrections, verified

| claim | arithmetic | verdict |
|---|---:|---|
| `0.5D + 0.5K` − Kermut | **+0.020653** | D supplements Kermut substantially |
| Kermut+D gated − Kermut | **+0.020309** | the gate keeps most of that gain |
| Kermut+D gated − `0.5D+0.5K` | **−0.000344** | the gate adds nothing over the equal blend |
| AMK+D linear gated − AMK | **+0.002503** | little left for AMK↔D to give each other |

**My earlier statement "D adds nothing on top of Kermut" was wrong.** I compared the two gated models to each other
(0.68797 vs 0.68285) and read the gap as D's value, when D's value against Kermut is +0.0203. The correct reading is the
proposal's: **both AMK and D supplement Kermut, and what is small is what AMK and D add to each other.**

Also accepted: `z(A) + g·[z(D) − z(A)] = [1−g]·z(A) + g·z(D)`. Whatever the gate does, the AMK+D model is a convex
combination of two separately fitted predictors. It is a control, not the target.

## 2. The finding: step 0 is already built and verified

The proposal assumes the first job is to reproduce AMK's own fitting from raw inputs. **That is already done and
committed:**

`submission/kernel.py` (47 lines) implements the AMK kernel, recovered from the original fitting code
(`kernel_readout_v1.py`), and verified against every saved artifact — reproducing `model.pt`'s stored predictions with
correlation 1.0, RMSE 2.4e-14, max |diff| 8.2e-14.

```python
k(x, y) = [ exp(−0.5·‖x_main − y_main‖²/d_main)      # d_main = 10368
          + exp(−0.5·‖x_side − y_side‖²/d_side)      # d_side = 9
          + 1[wt_x == wt_y] + 1[mut_x == mut_y] ] / 4
```

and the fit is **closed form**: `summary.json` records solver `Cholesky`, precision `float64`,
**`optimizer_steps = 0`** — there is no gradient training anywhere in AMK. The readout is
`predict = K(test, train) @ alpha`.

**Three consequences that make the proposal cheap:**

1. **The zero-initialised identity is exact by construction, not by training.** If the adapter's last matrix `B` starts at
   zero, the transformed features equal the originals bit for bit, the Gram matrix is unchanged, so `ŷ(B=0) = ŷ_A`
   identically. No warm-start is needed and no behaviour is lost.
2. **Refitting is a Cholesky solve, not an optimisation campaign.** Inserting a transform means recomputing the Gram
   matrix and solving again — seconds per assay-fold, thousands of times over the panel. The 3,255 in-fold fits the
   proposal budgets for are affordable.
3. **The adapter enters the metric, which is exactly where the proposal wants it.** Both Gaussian blocks use squared
   Euclidean distance on standardised features with length scale equal to the block dimension, so the kernel is a
   similarity in that feature space. A low-rank update `main → main + P·B·h(side, a→b)` perturbs the Gram matrix in a
   controlled low-rank subspace — literally learning which mutations should be treated as similar.

**Artifacts available for it:** `model.pt` (alpha, per-block transform state with mean/std/active, train/test indices),
`inner_selection.pt` (λ = 1e-4 selected by inner CV over six candidates), `features/esmc/<assay>/block_*.pt` (main
features, 12 blocks of 64 × 10368 float32, ESM-C), `side/<assay>.pt` (9 side features plus `wt` and `mut`).

## 3. What "assay-adaptive" actually is, stated precisely

The recovered kernel has no per-assay adaptation inside the kernel function. What varies per assay is:

- the **standardisation state** (`transforms`: per-block mean, std and an active mask), fitted on that assay's training
  features, and
- the **ridge strength** λ, chosen per assay-fold by inner cross-validation (the saved value is 1e-4).

So "assay-adaptive mixed structure kernel" means: **a fixed mixed kernel, standardised per assay, with a per-fold
regularisation strength chosen by inner CV.** That is a modest and entirely defensible form of adaptation, and it should
be described in those words rather than left to the reader's imagination.

## 4. The first experiment, concretely

**Step 0 check on the full panel.** Load each `model.pt`, recompute predictions with `kernel.py` from the cached
features, and confirm agreement with `predictions.csv` on all 217 assays × 3 schemes × 5 folds. This both validates the
starting point and gives the exact `ŷ_A` baseline every later number is a difference from.

**Step 1, the cheapest informative version of the adapter.** Before any support/query machinery:

- input to the adapter: `side` features (9 dims, already present), the substitution identity `a→b` (one-hot, 20×20 or
  400), and the local sequence context the proposal lists;
- hidden width 64, rank 16, `P` a fixed random projection back to 10368;
- `B` initialised to zero;
- loss: plain kernel-ridge on the transformed features, no support/query tasks yet;
- one comparison against the same parameter count appended as extra `main` dimensions rather than a multiplicative
  interaction.

That isolates "does transforming the metric help at all" from "does the support/query training regime help", which is
the proposal's own second round and should not be run before the first question is answered.

## 5. Two things I need before building

1. **Confirm the original fitting code is retrievable.** The reconstruction names it —
   `cytolex-mutation-context-v02-preparation-20260930/kernel_readout_v1.py`, under `/inspire/hdd/global_user/`.
   `submission/kernel.py` is a verified reimplementation of the kernel, but the *fitting wrapper* (feature loading,
   standardisation, inner λ selection, output writing) is what a refit needs to match. If that path is reachable, the
   whole route is a modification of existing code rather than a rewrite.
2. **Decide whether the target stays per-fold ridge or becomes a joint posterior.** The proposal describes one joint
   fit over all training labels. AMK currently fits per assay-fold with a fixed λ from inner CV. Those are different
   objects and the step-0 identity only holds for the first.

## 6. Assessment of the proposal as a whole

**Sound, and cheaper than it estimates.** Its central claim — that the valuable thing to learn is *which mutations should
be treated as similar*, conditioned on structure and substitution — lands exactly on the object the kernel already
parameterises, and the closed-form fit makes iterating on it practical rather than a research campaign.

**The risks it correctly identifies** (plain-concat control, structure-shuffled control, site-isolated tasks) are all
cheap in this setting and should be run as it specifies.

**One caution.** Its recovery ladder (`R_recover`) uses AMK = 0.66203 and the Kermut+AMK gated model = 0.68797 as
endpoints. Both are measured with the earlier aggregation. Before any target is set, the step-0 check above should be
run under the current protocol so the endpoints are on one footing.
