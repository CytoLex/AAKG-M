# The two mean arms, and the identity indicators turn out to hurt

Full AMK-style fit, four H100 shards, 217-assay panel, 209 assays covered, ridge swept per configuration. Every number is
lambda 0.1, which is where all configurations peak.

## The mean arms land the reimplementation on AMK's scale

| mean arm | identity indicators | score |
|---|---|---:|
| constant (`K-feature`) | both | 0.6466 |
| constant (`K-feature`) | **none** | 0.6591 |
| llr-linear (`K-explicit-mean`) | both | 0.6483 |
| **llr-linear (`K-explicit-mean`)** | **none** | **0.6602** |
| AMK as recorded in the paper | (unknown) | 0.66203 |

Adding the mean arms brings a kernel-alone fit of 0.6466 up to **0.6602**, which is **0.0018 from AMK's recorded 0.66203**
on a panel that differs by eight assays. That is the first time this reimplementation has matched the method it is
reimplementing, and it means the fitting procedure is now reproduced rather than approximated.

The llr arm beats a constant mean by **+0.0010**, so `K-explicit-mean` is the arm to keep — consistent with the idea that
the LLR carries a usable prior, which is what the arm is for.

`zero` and `constant` produce identical scores, which is expected: the target is already z-scored per assay, so subtracting
its own mean is a no-op and the two are the same estimator.

## The identity indicators hurt

| change | effect |
|---|---:|
| remove both indicators, constant mean | **+0.0125** |
| remove both indicators, llr mean | **+0.0118** |

**The two terms that Kermut does not have make this kernel worse by about +0.012.** They are not a differentiator; they
are a defect.

The likely reason is structural. An exact-match indicator on `mut` says "these two variants carry the same substitution
identity, so their effects should be identical" — but a substitution's effect is exactly what varies between sites, so the
indicator asserts the opposite of the thing the model is trying to learn. The same applies to `1[wt equal]`: variants
sharing a wild-type background are the *majority* of an assay, so that term is close to a constant block and mostly adds
rank-one noise to an otherwise well-conditioned Gram matrix.

**That is a testable reading and it should be tested rather than asserted** — an indicator that is near-constant across an
assay would show up as a small singular value and a small gain when removed, whereas one that conflicts with the target
would show up as a large gain when removed. Both are recoverable from the stored Gram matrices.

## What this changes about the Kermut comparison

The earlier contrast table listed the identity indicators as "Kermut does not have this, and we do" — the one line with a
function-class consequence. **That line is now closed**: the terms are harmful, so they cannot be the contribution, and a
reviewer who asked why they are there would get an answer that does not favour the method.

What survives is the other line: **per-site versus pooled granularity, worth +0.0373** in a kernel that is otherwise
identical. That is now the only measured difference between the sequence part of this method and Kermut's, and it is
positive.

So the accurate description of AMK is narrower and cleaner than the repository's: **a kernel-ridge predictor whose
sequence block is residue-level rather than mean-pooled, fitted with an LLR-linear mean arm.** The "mixed structure
kernel" framing has no support — the side block is evolutionary and the identity terms are harmful.

## Panel coverage

209 of 217 assays. Nine were assigned but produced no rows: four were reported with fewer than 100 joined rows, five
produced no qualifying fold. That is a coverage gap to close before any of these numbers is quoted as a panel score —
**the honest label for the table above is "209 assays", not "217"**, and the fix is in the join, not in the model.

## What runs next

1. **Structure-conditioned metric adapter**, on the per-site block, llr mean arm, no indicators, at λ = 0.1. This is the
   proposal's method work and it now has a clean baseline at 0.6602 to beat.
2. Close the eight-assay coverage gap so the baseline is a panel number.
3. Re-state AMK's description from what is measured rather than from the repository's label.
