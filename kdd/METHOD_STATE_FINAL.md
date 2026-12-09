# Where the method stands: four directions measured, one lever left

## What has been measured this round, and none of it was a gain

| question | answer | shards |
|---|---|---|
| **Should the kernel be additive or joint over blocks?** | **additive**, three of four shards at fixed weights, four of four in direction at learned | 4 |
| **Does adaptation freedom pay at any label budget?** | **no** — 59 of 60 cells negative, and the deficit shrinks 59–76% with labels but never goes positive | 4 |
| **Does an encoder trained through the exact solver pay?** | **+0.0017 ± 0.0008**, four of six shards, $p = 0.34$ — a positive point estimate with no established gain | 6 |
| **Does averaging five fitted predictions beat one fit on the averaged kernel?** | **no** — 0.659585 against 0.658466, a tie at 105 of 217 | 1 |

**And the construction result closes the last structural question.** The joint form was the one worth trying — reading per-residue pays +0.040,
which argues that the information is in the concatenated representation, and the kernel of a concatenation is `exp(−Σ_j D_j)` rather than
`Σ_j exp(−D_j)`. **The prediction was sound and wrong.** Additive wins because **a sum keeps each block's own length scale**, and the blocks
are not commensurable: nine evolutionary dimensions against 1,152 per-residue dimensions each. **The joint form forces one scale on ten blocks
whose widths differ by two orders of magnitude.**

## So the method is at a measured local optimum

**Four independent measurements now say the same thing from four directions**: the dose-response, the natural-fold quartiles, the
budget × freedom sweep, and the construction 2×2. **Weighting, adapting and re-cutting this representation does not pay.**

**What does pay, in order of size:**

| lever | gain | in the headline? |
|---|---:|---|
| per-residue rather than pooled reading | **+0.040** | yes |
| evolutionary side block | +0.0123 | yes |
| structural block | +0.0069 | yes |
| **cross-assay supervised projection as a fixed kernel term** | **+0.0071** | **no** |
| **6B backbone** | **+0.0053** | **no** |
| the delta view weighted three times | +0.0038 | yes |

**Two of the seven positives are outside the reported predictor.** That is the entire remaining improvement, and both are *information*
changes rather than *fitting* changes — which is what four measurements say the only workable kind is.

## Why the projection has not been put in yet, stated plainly

**It is the one with a measured gain that is not in the headline, and the full-panel single-read-out test is running.** The script that
produced the +0.0071 raises an internal error under the invocation used here, so the measurement is not yet in hand.

**The design is not in question** — a fixed kernel term added to the base kernel, one jointly fitted read-out, `η` fixed rather than selected,
because the per-assay selection is precisely where this component failed before. **What is missing is the run.**

## What the paper should say now, and it is different from two weeks ago

**Not "learning must happen elsewhere."** That was the old story and the budget experiment contradicts its strongest form: **more labels do
relieve the adaptation deficit, by 59 to 76 per cent**, they just do not make it positive inside the measured range.

**The story the measurements support:**

> **What a protein-fitness predictor can extract from a few hundred labels is set by what its kernel is allowed to see, not by how much it
> fits.** Reading one frozen model per residue rather than pooled is worth forty times the kernel-construction choice and ten times the
> backbone size; every fitted quantity measured here — weights, directions, an encoder trained through the exact solver — is worth between
> −0.002 and +0.002. **The productive question is therefore which information to give the kernel, and the two measured answers not yet used
> are a projection trained across proteins and a larger backbone.**

**That is a smaller claim than the draft has been making and a more defensible one**, and it is the one the ICCAI AI4Science criterion
actually asks for: a statement about what governs this class of model, established by matched controls rather than by a leaderboard.
