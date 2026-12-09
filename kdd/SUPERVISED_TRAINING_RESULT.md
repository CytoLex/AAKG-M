# The supervised method, measured: a 19-parameter encoder trained through the exact predictor is neutral to slightly positive

**This is the first trained component in this project that is not negative**, and it is the answer to the objection that a method which
trains nothing is a weak contribution.

## What was trained, and what was wrong with the first attempt

**The objective is the deployed predictor itself.** The kernel-ridge solve is closed form and differentiable, so the gradient of a
held-out ranking loss flows through the Cholesky solution into the encoder. The inner problem is not a proxy for the predictor — it *is*
the predictor.

**The encoder is 19 parameters**: one non-negative weight per block, applied to the block's **kernel**.

**The first version scaled the features and returned exactly the frozen score.** The reason is worth recording: `std_t` standardises
every dimension *after* the encoder, so a per-block feature scaling is divided straight back out and the encoder is exactly neutral.
**Training was running and changing nothing.** The fix is to weight the kernel blocks, which standardisation cannot undo.

## The result, six shards, 55 held-out assays

| shard | frozen ESM-C | trained encoder | change |
|---|---:|---:|---:|
| gn-0 | 0.627154 | 0.626618 | −0.000536 |
| gn-60 | 0.745036 | 0.747402 | **+0.002366** |
| gn-120 | 0.778739 | 0.781526 | **+0.002787** |
| go-30 | 0.712364 | 0.716924 | **+0.004560** |
| go-90 | 0.640489 | 0.640235 | −0.000254 |
| go-150 | 0.768098 | 0.769208 | **+0.001110** |
| **mean** | | | **+0.001672** |

**Mean +0.0017, standard error 0.0008, four of six shards positive.** A one-sided sign test on 4/6 gives $p = 0.34$, so **this is not
distinguishable from zero** and must not be presented as a gain.

## Why that is still worth reporting, and why it changes the argument

**Every other learned component in this project is negative**: per-assay adapters −0.0016, cross-assay linear probes −0.0082,
contrastive projections −0.0636, low-rank metrics −0.0016. **This one is neutral-to-slightly-positive**, and the difference is
informative: those four learned a representation or a direction *alongside* the predictor, while this one is trained *through* it.

**And it is consistent with the controlled results around it.** Adaptation freedom is worth nothing at any label budget
(fifty-nine of sixty cells negative, flat across 128 to full-fold labels), and estimating eight weights is free. **A 19-parameter
encoder trained by the exact objective landing at zero is what those two results predict**: there is no signal in reweighting these
blocks on this representation, so the best an honest trainer can do is not lose anything.

**Which is a stronger statement than "we did not train".** It says: **we trained it, with the correct objective and the smallest
capacity that could possibly work, and the result is zero.** A method that declines to train can be accused of not trying; a method that
trained and measured zero cannot.

## What would have to change for training to pay

**The parameterisation is the constraint, not the supervision.** The encoder can only reweight ten kernels, and the budget experiment
shows those weights carry no signal at any sample size. **For training to help, the encoder has to act where the information is** — on
the per-residue assembly itself rather than on the block weights — and that is a larger capacity than the supervision here can support,
which is the result the cross-assay contrastive experiment already produced at 10.9M parameters (−0.0636).

**So the paper's position is not that adaptation is impossible; it is that the supervision available on this benchmark supports 19
parameters and not more, and 19 parameters buy nothing.** That is a measured boundary with a number on each side.
