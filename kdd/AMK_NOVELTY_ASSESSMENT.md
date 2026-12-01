# Is the AMK design our own methodological innovation?

Short answer: **no, not as an architecture.** It sits in Kermut's family with a different featurization. The claim
should be narrower and needs ablations we do not have. Below is the element-by-element comparison the judgement rests on,
taken from Kermut's published equations and our recovered implementation.

## The two designs, side by side

**Kermut (Groth et al., NeurIPS 2024)**, equations 3–4 of the paper:

```
k(x, x′) = π · k_struct(x, x′) + (1 − π) · k_seq(x, x′)
k_seq(z, z′) = exp( −‖z − z′‖² / (2σ²) )        z ∈ R^1280, mean-pooled ESM-2 over the sequence
k_struct     = Hellinger kernel on ProteinMPNN inverse-folding distributions,
               combined with mutation-probability similarity and spatial distance
+ ESM-2 zero-shot mean function as the prior
+ hyperparameters fitted by Type II maximum likelihood
```

**AMK**, recovered from `kernel_readout_v1.py` and verified to 2.4e-14 against the saved artifacts:

```
k(x, y) = [ exp(−0.5·‖x_main − y_main‖² / 10368)     main  = ESM-C per-site features, 10368 dims
          + exp(−0.5·‖x_side − y_side‖² / 9)         side  = 9 structural features
          + 1[wt_x == wt_y] + 1[mut_x == mut_y] ] / 4
+ two mean models, run as two arms: K-feature and K-explicit-mean
+ per-assay standardisation (mean, std, active mask) and a per-fold λ by inner cross-validation
+ kernel ridge, Cholesky, no gradient training (optimizer_steps = 0), no uncertainty estimate
```

## Element by element

| element | Kermut | AMK | verdict |
|---|---|---|---|
| construction | weighted sum of kernels | equal-weight average of four terms | **the same construction**; theirs learns the mixture weight, ours fixes it |
| representation kernel | squared-exponential on mean-pooled ESM-2, 1280 dims | squared-exponential on **per-site** ESM-C, 10368 dims | same kernel form; **the featurization genuinely differs** |
| structural kernel | Hellinger on inverse-folding distributions plus probability similarity plus distance | squared-exponential on 9 side features | same role, **much simpler featurization**, and we cannot yet say what the 9 features are from the artifacts |
| prior mean | ESM-2 zero-shot scores | the `K-explicit-mean` arm | **the same idea**, delivered as an arm rather than a fixed choice |
| identity indicators | absent from the equation | `1[wt==wt]` and `1[mut==mut]` | **a design element Kermut does not have** |
| adaptation | hyperparameters by marginal likelihood | per-assay standardisation + per-fold λ by inner CV | **a different mechanism**, though standard ridge practice |
| uncertainty | GP posterior | none | ours is strictly weaker |

## What can honestly be claimed, and what cannot

**Cannot be claimed.** That this is a new method or a new architecture. It is a composite-kernel kernel-ridge regressor
with a prior mean, which is exactly what Kermut is. Anyone who has read Kermut will see that in one pass, and a
submission that presents it as novel invites the comparison that ends it.

**Can be claimed, with evidence we do not currently have.**

1. **Per-site rather than sequence-mean representation.** Kermut pools ESM-2 across the whole sequence to get one
   1280-d vector per variant; AMK uses 10368-d per-site ESM-C features. That is a real difference in what the kernel can
   see, and it is the strongest candidate for a contribution — but it needs a controlled ablation (same kernel, both
   featurizations) that nobody has run.
2. **The identity indicators.** Not in Kermut's kernel. Whether combining exact-match indicator kernels with RBF blocks
   is novel relative to the wider GP literature on categorical and string kernels is **unverified**; I can say it is
   absent from Kermut and nothing stronger.
3. **The adaptation protocol.** Per-assay standardisation with an active mask plus per-fold λ by inner CV. Defensible as
   engineering; not a method contribution.
4. **The two-arm comparison.** `K-feature` against `K-explicit-mean` is an ablation, and its value is the measurement —
   which mean model wins, and on which assays — not the machinery that runs it.

**The uncomfortable part.** The `K-explicit-mean` arm almost certainly embodies a zero-shot-initialised prior, which is
Kermut's own device, and the composite-kernel-plus-prior-mean structure is the thing Kermut's paper claims as its
novelty. So the two elements most responsible for AMK's performance are the two most likely to be recognised as Kermut's.

## What this means for the proposed route

The proposal treats AMK as the method to be submitted. **On this evidence it is the starting point, not the
contribution** — and the proposal itself says as much when it calls step 0 a reproduction.

The contribution it proposes next is a different object: **learning a structure-conditioned transform of the mutation
representation inside a fixed kernel.** Relative to Kermut that is genuinely new, and because the fit is closed-form,
changing the metric is a Gram-matrix recomputation rather than a training campaign.

So the accurate framing is:

> Kermut established the composite-kernel GP with a prior mean. AMK re-expresses it with per-site ESM-C features and an
> explicit adaptation protocol. **The contribution is that the metric itself is learned** — which mutations should be
> treated as similar — conditioned on structure and substitution, fitted by the same closed-form solve and reducing
> exactly to AMK at zero initialisation.

That sentence is defensible. "A novel structural kernel" is not.

## What would settle the remaining uncertainty

1. **Feature ablation**: same kernel, mean-pooled ESM-2 versus per-site ESM-C versus both. Without it, claim 1 is
   unsupported.
2. **Indicator ablation**: drop `1[wt]`, drop `1[mut]`, drop both. Without it, claim 2 is unsupported.
3. **Side-feature identity**: the nine dimensions are unnamed in every artifact I have read. Until they are documented,
   the structure kernel cannot be described at all.
4. **A literature check on identity-match kernels** in kernel-ridge protein prediction, which I have not done and should
   not be assumed.
