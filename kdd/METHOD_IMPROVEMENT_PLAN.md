# How to improve the method: three measured positives that have never been combined, and one construction never chosen

**Every mechanism has been measured. What has not been measured is the combinations**, and one structural choice in the kernel has never
been made deliberately.

## The three positives that are not in the headline

| measured gain | value | in the headline? |
|---|---:|---|
| per-residue rather than pooled reading | **+0.040** | yes |
| **kernel averaging, then one fit** | ties the five-model average, beats a single configuration by +0.004 | **no** |
| **cross-assay supervised projection as a fixed kernel term** | **+0.0071** on 208 assays | **no** |
| **ESM-C 6B backbone** | **+0.0053** on 73 assays | **no** |

**Three of the four positives are not in the reported predictor.** They are independent — one is structural, one an added kernel term, one a
different backbone — and **their combination has never been run**. A linear stack would put the method near **0.676**.

**The projection's status has to be settled first**, because it is the one that failed before: it pays **+0.0071 when forced into the
configuration** and returns **nothing when offered to the per-assay selection**. That is not a reason to drop it — **it is a reason to force
it**, which is what a single jointly fitted read-out on a combined kernel does. The review's formulation is the right one:

  k_new = (1 − β)·k_base + β·k_projection,   one read-out, β fixed rather than selected

**That is the only method candidate that has any measured support behind it**, and it is exactly the shape the rest of the evidence
endorses: the information axis pays, the selection axis does not.

## The construction choice the method has never made

**Every kernel in this project is a sum of per-block squared-exponentials.** Nothing forced that either. The alternative is to sum the
block distances and exponentiate once:

  additive   k_add   = (1/J) Σ_j exp( −D_j / 2L_j )
  joint      k_joint = exp( −Σ_j D_j / 2L_j )

**k_joint is exactly the kernel of the concatenated blocks.** By AM-GM, k_add ≥ k_joint pointwise whenever the blocks disagree.

**The per-residue result argues for joint**: reading one frozen model per-residue rather than pooled is worth +0.040, which says the
information is in the concatenated high-resolution representation — and **the kernel of that representation is k_joint**. The method has been
using k_add throughout.

**The 2×2 is running now**: construction (additive / joint) × weights (fixed / learned), all four cells sharing inputs, labels,
normalisation, ridge grid and folds. **If joint wins, that is a method improvement that costs nothing** — no new data, no training, a
one-line change to the kernel definition.

## What the improvement path is, in order

| step | change | expected | cost |
|---|---|---|---|
| 1 | **kernel averaging + one read-out** | ties the ensemble, makes the method a single predictor by construction | already measured |
| 2 | **joint rather than additive construction** | unknown; the per-residue result argues for it | running, one line |
| 3 | **force the cross-assay projection into the combined kernel** | ~+0.007 if it stacks | one run |
| 4 | **6B backbone** | ~+0.005 | extraction, storage |
| 5 | confirm all of it on the full 29-candidate set | — | the owed run |

**Steps 1–3 make the method one kernel and one fit, which is what the project requires and what the evidence supports.** Step 4 is a
backbone swap and orthogonal to the rest.

## What would not improve it, and is now measured

**Any further adaptation.** Reweighting ten base kernels is worth −0.0008 to −0.0018 at every budget from 128 labels to the full fold; a
19-parameter encoder trained through the exact solver gives +0.0017 with a standard error of 0.0008 and no established gain; and the
direction count is monotonically harmful. **Three independent measurements now say the same thing**, so the improvement cannot come from
fitting more.

**Estimating weights at all.** Free ($+0.0003$ to $+0.0015$), so a method that learns them is the same method with more machinery.

**Cutting the representation into more pieces.** −0.037, monotone, ten of ten shards.

## The honest summary

**The method is within about 0.01 of what this representation and this supervision can give, and three of the four measured positives are
sitting unused.** The improvement is not a new idea — it is **combining what already worked and choosing the construction deliberately**.
