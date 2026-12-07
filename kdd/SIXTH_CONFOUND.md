# The sixth confound: cutting the block finer was sharpening the kernel

The dose-response measured −0.037 from K = 1 to K = 32, replicated in ten of ten shards. **It was measuring two things at once.**

## The confound

The kernel's length scale is proportional to **block width**. When the block is cut into K groups, each group is `9128/K`
dimensions wide, and the code gave each group its own width as its length scale:

| K | group width | length scale used |
|---:|---:|---:|
| 1 | 9,128 | 9,128 |
| 8 | 1,141 | 1,141 |
| 32 | 285 | **285** |

**So at K = 32 every sub-kernel was thirty-two times sharper than the K = 1 kernel.** A kernel that sharp is a different
estimator, not the same estimator with more weights fitted.

**The sweep therefore measured "divide the representation into 32 pieces and sharpen each kernel" as if it were "estimate 32
weights".** Fixing the length scale to the full block width at every K — which is what "same model, more weights" requires —
changes what the experiment is.

## The evidence that exposed it

The two-arm capacity sweep measured the harm of estimating **at K = 8, where the length-scale distortion is only eightfold**:

| shard | 800 labels | 1,600 | 3,200 |
|---|---:|---:|---:|
| m3-20 | −0.003014 | −0.004341 | +0.002326 |
| m3-40 | +0.005440 | +0.004383 | +0.007235 |
| m3-100 | −0.003314 | −0.004762 | −0.004683 |

**The harm at K = 8 is between −0.005 and +0.007 — indistinguishable from zero, and it does not shrink with labels.**

**That is incompatible with a smooth cost curve reaching −0.037 at K = 32.** If estimating weights cost anything like what the
dose-response suggested, eight of them would cost a fraction of that fraction, not nothing. **The curve's steep part was the length
scale.**

## What this is the sixth instance of

This project has now removed six confounds, and the pattern is uniform:

| # | confound | what it was measuring instead |
|---:|---|---|
| 1 | ÷4 normalisation | effective ridge strength |
| 2 | ÷4 vs ÷2 baselines | scripting convention |
| 3 | forced versus selected | selection bias |
| 4 | **seven empty groups** | **adding constant kernels** |
| 5 | changing assay panel across label counts | which assays were large |
| 6 | **length scale proportional to group width** | **how finely the kernel was cut** |

**Every one was in what the numbers were, never in the analysis performed on them.** And every one was caught by a *different*
experiment disagreeing, never by the experiment that had the confound.

## What is now running

**The full dose-response again, on eleven shards, with the length scale pinned to the full block width at every K.** That is the
version in which "more weights" is the only thing changing.

**The prediction, and it is worth stating so it can fail**: if the cost of estimating is real, the corrected curve still falls with
K, but by less than −0.037. **If it comes back flat, the entire dose-response was the length scale, and the section is not
recoverable** — which would be the honest outcome and should be written as such.

## What should not be claimed in the meantime

**Nothing.** The −0.037, the ten-of-ten replication, the monotone shape from K = 4 — **all of it depends on the confound being
harmless, and the K = 8 evidence says it is not.** The curve stays out of the paper until the pinned version lands.

**The search negative survives**: that experiment held K = 8 and varied only the candidate count, so the length scale was constant
by construction. **Flat at 0.0015 and 0.0007 across a threefold candidate range is still a clean result.**
